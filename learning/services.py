"""Evaluation boundary: replace evaluate_demo later without changing views."""
import logging
from datetime import timedelta
import httpx
from django.db.models import Q
from django.utils import timezone
from django.db import transaction
from .models import Attempt, Evaluation, Misconception
from ai.provider import evaluate_live, LiveUnavailable
from ai.schemas import InvalidOutput
from ai.rubrics import RUBRICS
from ai.retrieval import retrieve, RetrievalUnavailable

logger = logging.getLogger(__name__)


def normalize(text):
    return ' '.join(text.casefold().split()).rstrip('.!?')


def evaluate_demo(question, answer, reasoning):
    rubric = question.rubric
    answer_label = rubric['answers'].get(normalize(answer), 'Ungradable')
    result = dict(evaluator_version='deterministic-demo-v1', answer_label=answer_label,
                  reasoning_label='Ungradable', evidence_quote='', misconception=None,
                  feedback='This response is outside the reviewed demo examples. Ungradable does not mean incorrect.',
                  counterexample=question.counterexample)
    for example in rubric['reasoning_examples']:
        if normalize(reasoning) in [normalize(text) for text in example['accepted']]:
            result['reasoning_label'] = example['label']
            result['feedback'] = example['feedback']
            if example.get('evidence'):
                # Match only a complete reviewed response, never keyword presence.
                import re
                pattern = r'\s+'.join(re.escape(word) for word in example['evidence'].split())
                match = re.search(pattern, reasoning, re.IGNORECASE)
                if match:
                    result['evidence_quote'] = match.group()
                    result['misconception'] = question.misconception
            break
    return result


def evaluate_attempt(attempt):
    """Input already committed. Save result atomically; failures never erase input."""
    if Evaluation.objects.filter(attempt=attempt).exists():
        return
    claimed = Attempt.objects.filter(pk=attempt.pk).exclude(status='complete').filter(
        Q(processing_since__isnull=True) | Q(processing_since__lt=timezone.now() - timedelta(minutes=2))
    ).update(processing_since=timezone.now())
    if not claimed:
        return
    try:
        if attempt.demo_session_id and attempt.evaluation_mode != 'offline':
            raise LiveUnavailable('demo_must_be_offline')
        if attempt.evaluation_mode == 'live':
            version = attempt.prompt_version
            passages = []
            retrieval = {'status': 'not_requested'}
            if version == 'v2-rag':
                try:
                    passages, retrieval = retrieve(attempt.question.text)
                    if not passages:
                        raise RetrievalUnavailable('No passages retrieved')
                except RetrievalUnavailable:
                    version = 'v2-baseline'
                    retrieval = {'status': 'fallback', 'reason': 'local_retrieval_unavailable'}
            arguments = (attempt.question.text, RUBRICS[attempt.question.slug],
                attempt.answer, attempt.reasoning, version, attempt.model_id)
            result, provenance = evaluate_live(*arguments, provider=attempt.provider, **({'passages': passages} if version == 'v2-rag' else {}))
            provenance['retrieval'] = retrieval
            provenance['requested_prompt_version'] = attempt.prompt_version
            misconception = None
            if result.misconception_id:
                misconception = Misconception.objects.get(code=result.misconception_id)
            payload = dict(evaluator_version=f'{attempt.provider}-{version}',
                answer_label=result.answer_label, reasoning_label=result.reasoning_label,
                evidence_quote=result.evidence_quote, feedback=result.feedback, misconception=misconception,
                counterexample=attempt.question.counterexample, provenance=provenance)
        elif attempt.evaluation_mode == 'offline':
            payload = evaluate_demo(attempt.question, attempt.answer, attempt.reasoning)
        else:
            raise LiveUnavailable('invalid_evaluator_mode')
        with transaction.atomic():
            Evaluation.objects.get_or_create(attempt=attempt, defaults=payload)
            Attempt.objects.filter(pk=attempt.pk).update(status='complete', failure_code='', processing_since=None)
    except Exception as exc:
        # Do not log provider payloads, request headers, API keys, or student text.
        if isinstance(exc, (TimeoutError, httpx.TimeoutException)):
            code = 'timeout'
        elif isinstance(exc, httpx.HTTPStatusError):
            status = exc.response.status_code
            code = 'rate_limited' if status == 429 else ('provider_auth' if status in (401, 403) else ('provider_unavailable' if status >= 500 else 'provider_request'))
            logger.error('Provider HTTP status for attempt %s: %s', attempt.pk, status)
        elif isinstance(exc, InvalidOutput):
            code = 'invalid_output'
            # Validation errors contain only fixed reason codes, never response text.
            logger.error('Validation category for attempt %s: %s', attempt.pk, str(exc))
        elif isinstance(exc, LiveUnavailable):
            code = 'live_unavailable'
        else:
            code = 'evaluation_error'
        logger.error('Evaluation failed for attempt %s: %s', attempt.pk, code)
        Attempt.objects.filter(pk=attempt.pk).exclude(status='complete').update(status='failed', failure_code=code, processing_since=None)

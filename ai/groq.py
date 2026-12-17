"""Small REST adapter; no retries, tools, retrieval, or silent demo fallback."""
import asyncio
import hashlib
import json
import re
import time
from pathlib import Path
import httpx
from django.conf import settings
from django.db.models import F
from learning.models import LiveCallBudget
from .schemas import Judgment, CitedJudgment, InvalidOutput, validate_judgment

PROMPTS = Path(__file__).parent / 'prompts'
GENERATION = {'temperature': 0, 'maxOutputTokens': 2048, 'candidateCount': 1}


from .gemini import LiveUnavailable


def digest(value):
    return hashlib.sha256(value.encode('utf-8')).hexdigest()


def prompt_text(version):
    if version not in ('v1', 'v2', 'v2-baseline', 'v2-rag'):
        raise ValueError('Unknown prompt version')
    return (PROMPTS / f'{version}.txt').read_text(encoding='utf-8')


def availability(model_id):
    if not settings.GROQ_API_KEY or not model_id:
        return 'credentials_or_model_missing'
    if settings.CONCEPTLENS_LIVE_CALL_BUDGET <= 0:
        return 'call_budget_not_approved'
    return ''


def reserve_call(model_id):
    reason = availability(model_id)
    if reason:
        raise LiveUnavailable(reason)
    LiveCallBudget.objects.get_or_create(pk=1)
    reserved = LiveCallBudget.objects.filter(pk=1, used__lt=settings.CONCEPTLENS_LIVE_CALL_BUDGET).update(used=F('used') + 1)
    if not reserved:
        raise LiveUnavailable('call_budget_exhausted')


async def request_json(model_id, payload):
    async with httpx.AsyncClient(timeout=25, trust_env=False) as client:
        response = await client.post(
            'https://api.groq.com/openai/v1/chat/completions',
            headers={'Authorization': f'Bearer {settings.GROQ_API_KEY}'}, json=payload)
        response.raise_for_status()
        return response.json()


async def bounded_request(model_id, payload):
    return await asyncio.wait_for(request_json(model_id, payload), timeout=30)


def evaluate_live(question, rubric, answer, reasoning, version, model_id, *, passages=None):
    if not re.fullmatch(r'[A-Za-z0-9._/-]+', model_id or ''):
        raise LiveUnavailable('missing_or_invalid_model')
    instructions = prompt_text(version)
    citation_mode = version in ('v2-baseline', 'v2-rag')
    passages = passages or []
    if passages and version != 'v2-rag':
        raise ValueError('Passages can only be supplied to the RAG variant')
    schema = CitedJudgment if citation_mode else Judgment
    student_input = {'question': question, 'rubric': rubric, 'student_answer': answer, 'student_reasoning': reasoning}
    if citation_mode:
        student_input['retrieved_passages'] = [{k: p[k] for k in ('id', 'topic', 'version', 'source_url', 'text')} for p in passages]
    if citation_mode:
        instructions += '\nCitation formatting: use one separate bracket pair per source, e.g. [cl-imbalance-v1] [cl-recall-v1]. Never group IDs in one bracket. Every cited_passage_ids entry must appear verbatim inside its own brackets in feedback, and every bracketed ID must be listed. If you cite no source, return an empty list.'
    instructions += '\nUncertainty rule: an explicit uncertain answer such as Maybe or I do not know is Ungradable, not Incorrect. An explanation stating only uncertainty such as I am not sure is Ungradable, not Incorrect. Missing explanation is not a conceptual error. Judge each field independently. Before returning, ensure citation markers and cited_passage_ids match exactly.'
    instructions += '\nReturn only JSON matching this schema: ' + json.dumps(schema.model_json_schema())
    payload = {
        'model': model_id,
        'messages': [
            {'role': 'system', 'content': instructions},
            {'role': 'user', 'content': json.dumps(student_input, ensure_ascii=False)}],
        'temperature': 0, 'max_completion_tokens': 2048, 'n': 1,
        'response_format': {'type': 'json_schema', 'json_schema': {'name': 'assessment', 'strict': True, 'schema': schema.model_json_schema()}},
    }
    reserve_call(model_id)
    started = time.perf_counter()
    response = asyncio.run(bounded_request(model_id, payload))
    try:
        candidate = response['choices'][0]
        if candidate.get('finish_reason') != 'stop':
            raise InvalidOutput('incomplete_or_blocked')
        raw = candidate['message']['content']
        if not isinstance(raw, str):
            raise InvalidOutput('missing_content')
    except (KeyError, IndexError, TypeError) as exc:
        raise InvalidOutput('missing_candidate') from exc
    try:
        result = validate_judgment(raw, reasoning, rubric, [p['id'] for p in passages] if citation_mode else None)
    except InvalidOutput as exc:
        # The benchmark runner may retain synthetic-case failure output. Student services never log it.
        exc.raw_output = raw[:4000]
        raise
    return result, {
        'prompt_hash': digest(instructions), 'rubric_hash': digest(json.dumps(rubric, sort_keys=True)),
        'schema_hash': digest(json.dumps(schema.model_json_schema(), sort_keys=True)),
        'provider': 'groq', 'model_id': model_id, 'model_version': response.get('system_fingerprint') or '',
        'generation_settings': {k: payload[k] for k in ('temperature', 'max_completion_tokens', 'n', 'response_format')}, 'latency_ms': round((time.perf_counter() - started) * 1000, 2),
        'usage': response.get('usage', {}),
        'effective_prompt_version': version,
        'retrieved_passages': passages,
        'sources_used': [p for p in passages if p['id'] in getattr(result, 'cited_passage_ids', [])],
    }

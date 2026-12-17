from ai.provider import model_id
import json
import statistics
import time
from pathlib import Path
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone
from ai.provider import evaluate_live, availability, digest, prompt_text, GENERATION
from ai.schemas import InvalidOutput, Judgment
from ai.rubrics import RUBRICS
from learning.models import Question, LiveCallBudget


class Command(BaseCommand):
    help = 'Pilot V1/V2 on a fixed development set only. Default is a no-call pending report; --live opts in.'

    def add_arguments(self, parser):
        parser.add_argument('--live', action='store_true')
        parser.add_argument('--output', default='artifacts/prompt_pilot.json')

    def handle(self, *args, **options):
        path = Path(settings.BASE_DIR) / 'ai/dev_cases.json'
        raw = path.read_text(encoding='utf-8')
        cases = json.loads(raw)
        count = len(cases)
        report = {'status': 'pending', 'kind': 'development pilot; not held-out evaluation',
            'created_at': timezone.now().isoformat(), 'case_count': count, 'planned_calls': count * 2,
            'dataset_hash': digest(raw), 'model_id': model_id(), 'generation_settings': GENERATION,
            'schema_hash': digest(json.dumps(Judgment.model_json_schema(), sort_keys=True)),
            'rubric_hash': digest(json.dumps(RUBRICS, sort_keys=True)),
            'prompt_hashes': {v: digest(prompt_text(v)) for v in ('v1', 'v2')}, 'results': {}}
        reason = availability(model_id())
        used = LiveCallBudget.objects.filter(pk=1).values_list('used', flat=True).first() or 0
        if not options['live']:
            reason = reason or 'live_not_requested'
        elif not reason and settings.CONCEPTLENS_LIVE_CALL_BUDGET - used < count * 2:
            reason = 'insufficient_remaining_call_budget'
        if reason:
            report['reason'] = reason
        else:
            questions = {q.slug: q for q in Question.objects.filter(slug__in={c['question_slug'] for c in cases})}
            if any(c['question_slug'] not in questions for c in cases):
                raise CommandError('Run seed_live first.')
            rows = {v: [] for v in ('v1', 'v2')}
            # Alternate ordering to reduce systematic time/order effects.
            for index, case in enumerate(cases):
                for version in (('v1', 'v2') if index % 2 == 0 else ('v2', 'v1')):
                    started = time.perf_counter()
                    row = {'case_id': case['id'], 'expected': {k: case[k] for k in ('answer_label', 'reasoning_label', 'misconception_id')}}
                    try:
                        output, provenance = evaluate_live(questions[case['question_slug']].text, RUBRICS[case['question_slug']],
                            case['answer'], case['reasoning'], version, model_id())
                        row.update(prediction=output.model_dump(), provenance=provenance)
                    except Exception as exc:
                        row['error'] = 'schema_or_semantic_validation' if isinstance(exc, InvalidOutput) else type(exc).__name__
                    row['latency_ms'] = round((time.perf_counter() - started) * 1000, 2)
                    rows[version].append(row)
            for version, predictions in rows.items():
                failures = [r for r in predictions if 'error' in r or any(r['prediction'][k] != r['expected'][k] for k in ('answer_label', 'reasoning_label', 'misconception_id'))]
                report['results'][version] = {
                    'case_count': count,
                    'answer_accuracy': sum(r.get('prediction', {}).get('answer_label') == r['expected']['answer_label'] for r in predictions) / count,
                    'reasoning_accuracy': sum(r.get('prediction', {}).get('reasoning_label') == r['expected']['reasoning_label'] for r in predictions) / count,
                    'schema_failures': sum(r.get('error') == 'schema_or_semantic_validation' for r in predictions),
                    'request_failures': sum('error' in r and r['error'] != 'schema_or_semantic_validation' for r in predictions),
                    'mean_latency_ms': statistics.mean(r['latency_ms'] for r in predictions),
                    'median_latency_ms': statistics.median(r['latency_ms'] for r in predictions),
                    'failure_example': failures[0] if failures else None, 'cases': predictions}
            report['status'] = 'completed'
        output_path = Path(options['output'])
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(report, indent=2), encoding='utf-8')
        self.stdout.write(json.dumps(report, indent=2))

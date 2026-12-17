from ai.provider import model_id
import json
import time
from pathlib import Path
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone
from ai.provider import evaluate_live, availability, digest, prompt_text, GENERATION
from ai.schemas import CitedJudgment, InvalidOutput
from ai.rubrics import RUBRICS
from ai.retrieval import retrieve, RetrievalUnavailable
from ai.metrics import summarize, paired_observation
from learning.models import Question, LiveCallBudget
from .check_retrieval import retrieval_report


class Command(BaseCommand):
    help = 'Compare citation-capable V2 baseline vs V2 RAG on development cases; live opt-in, no held-out access.'

    def add_arguments(self, parser):
        parser.add_argument('--live', action='store_true')
        parser.add_argument('--output', default='artifacts/rag_pilot.json')
        parser.add_argument('--audit', action='store_true', help='Audit the versioned family split and corpus.')
        parser.add_argument('--benchmark', choices=['development', 'heldout'], help='Use the audited, recorded Phase 6 runner.')
        parser.add_argument('--fixture', action='store_true', help='Use explicitly labeled development fixtures only; no provider calls.')
        parser.add_argument('--freeze-from', help='Freeze selection from a completed real development run UUID.')
        parser.add_argument('--frozen', help='Frozen comparison UUID required for held-out runs.')

    def handle(self, *args, **options):
        if options['audit'] or options['benchmark'] or options['freeze_from']:
            from ai.benchmark_data import audit
            from ai.benchmark_runner import run_benchmark, select_and_freeze
            from learning.models import BenchmarkRun, FrozenComparison
            if options['fixture'] and options['live']:
                raise CommandError('Fixtures and live calls are mutually exclusive.')
            try:
                if options['audit']:
                    report = audit()
                    if not report['passed']:
                        raise ValueError('; '.join(report['errors']))
                elif options['freeze_from']:
                    frozen = select_and_freeze(BenchmarkRun.objects.get(pk=options['freeze_from']))
                    report = {'freeze_id': str(frozen.pk), 'payload_hash': frozen.payload_hash, 'payload': frozen.payload}
                else:
                    frozen = FrozenComparison.objects.get(pk=options['frozen']) if options['frozen'] else None
                    run = run_benchmark(options['benchmark'], fixture=options['fixture'], live=options['live'], frozen=frozen)
                    report = run.report
            except (ValueError, BenchmarkRun.DoesNotExist, FrozenComparison.DoesNotExist) as exc:
                raise CommandError(str(exc)) from exc
            path = Path(options['output'])
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(report, indent=2), encoding='utf-8')
            self.stdout.write(json.dumps(report, indent=2))
            return
        if options['fixture'] or options['frozen']:
            raise CommandError('--fixture/--frozen require --benchmark.')
        raw = (Path(settings.BASE_DIR) / 'ai/dev_cases.json').read_text(encoding='utf-8')
        cases = json.loads(raw)
        report = {'status': 'pending', 'kind': 'development pilot, not held-out evaluation',
            'created_at': timezone.now().isoformat(), 'case_count': len(cases), 'planned_calls': 2 * len(cases),
            'dataset_hash': digest(raw), 'model_id': model_id(), 'generation_settings': GENERATION,
            'schema_hash': digest(json.dumps(CitedJudgment.model_json_schema(), sort_keys=True)),
            'rubric_hash': digest(json.dumps(RUBRICS, sort_keys=True)),
            'prompt_hashes': {v: digest(prompt_text(v)) for v in ('v2-baseline', 'v2-rag')},
            'results': {}, 'observed_case': None}
        try:
            report['retrieval'] = retrieval_report(k=4)
        except RetrievalUnavailable:
            report['retrieval'] = {'status': 'unavailable', 'reason': 'build_or_repair_local_index'}
        reason = availability(model_id())
        used = LiveCallBudget.objects.filter(pk=1).values_list('used', flat=True).first() or 0
        if not reason and not options['live']:
            reason = 'live_not_requested'
        if not reason and settings.CONCEPTLENS_LIVE_CALL_BUDGET - used < len(cases) * 2:
            reason = 'insufficient_remaining_call_budget'
        if report['retrieval']['status'] != 'measured_locally':
            reason = reason or 'retrieval_unavailable'
        if reason:
            report['reason'] = reason
        else:
            questions = {q.slug: q for q in Question.objects.filter(slug__in={c['question_slug'] for c in cases})}
            if any(c['question_slug'] not in questions for c in cases):
                raise CommandError('Run seed_live first.')
            rows = {'baseline': [], 'rag': []}
            for index, case in enumerate(cases):
                for mode in (('baseline', 'rag') if index % 2 == 0 else ('rag', 'baseline')):
                    started = time.perf_counter()
                    row = {'case_id': case['id'], 'expected': {k: case[k] for k in ('answer_label', 'reasoning_label', 'misconception_id')}}
                    question = questions[case['question_slug']].text
                    try:
                        passages = []
                        if mode == 'rag':
                            passages, retrieval = retrieve(question, k=4)
                            if not passages:
                                raise RetrievalUnavailable('Empty retrieval')
                            row['retrieval'] = retrieval
                        # Unlike the product, a failed retrieval in an experiment is a failed RAG case, not baseline.
                        output, provenance = evaluate_live(question, RUBRICS[case['question_slug']], case['answer'], case['reasoning'],
                            'v2-rag' if mode == 'rag' else 'v2-baseline', model_id(), passages=passages)
                        row.update(prediction=output.model_dump(), provenance=provenance)
                    except Exception as exc:
                        row['error'] = 'schema_or_semantic_validation' if isinstance(exc, InvalidOutput) else type(exc).__name__
                    row['latency_ms'] = round((time.perf_counter() - started) * 1000, 2)
                    rows[mode].append(row)
            report['results'] = {mode: {**summarize(items), 'cases': items} for mode, items in rows.items()}
            observations = [paired_observation(before, after) for before, after in zip(rows['baseline'], rows['rag'])]
            comparable = next((o for o in observations if o['outcome'] == 'no_difference_in_label_accuracy'), observations[0])
            report['observed_case'] = next((o for o in observations if o['outcome'] in ('helped', 'introduced_error')), comparable)
            report['paired_observations'] = observations
            report['status'] = 'completed'
        path = Path(options['output'])
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(report, indent=2), encoding='utf-8')
        self.stdout.write(json.dumps(report, indent=2))

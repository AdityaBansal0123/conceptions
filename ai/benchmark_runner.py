from ai.provider import model_id
"""Audited comparisons and a fail-closed, development-only selection/freeze workflow."""
import hashlib
import json
import platform
import time
from pathlib import Path
import django
from importlib.metadata import version as package_version, PackageNotFoundError
from django.conf import settings
from django.db import transaction
from django.utils import timezone
from learning.models import BenchmarkRun, FrozenComparison, LiveCallBudget
from .benchmark_data import audit, dataset, read
from .provider import evaluate_live, availability, prompt_text, GENERATION
from .metrics import summarize
from .retrieval import corpus, retrieve, RetrievalUnavailable, QUERY_POLICY, root_path, contained
from .schemas import CitedJudgment, validate_judgment, InvalidOutput

BASELINE = 'v2-baseline'
CANDIDATE = 'v2-rag'


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def index_snapshot():
    try:
        root = root_path()
        pointer = json.loads((root / 'current.json').read_text())
        build = contained(root, pointer['build'])
        manifest = json.loads((build / 'manifest.json').read_text())
        if file_hash(build / 'manifest.json') != pointer['manifest_hash']:
            raise ValueError('Manifest changed')
        actual = file_hash(build / 'index.faiss')
        if actual != manifest['index_hash'] or manifest['corpus_hash'] != corpus()[1]:
            raise ValueError('Index changed or stale')
        return {'status': 'available', 'pointer': pointer, 'index_hash': actual,
                'corpus_hash': manifest['corpus_hash'], 'model_id': manifest['model_id'],
                'model_revision': manifest['model_revision'], 'dimension': manifest['dimension'],
                'model_files': manifest['model_files'], 'query_policy': QUERY_POLICY, 'k': 4}
    except (OSError, ValueError, KeyError):
        return {'status': 'unavailable'}


def snapshot():
    paths = [
        'ai/dev_cases.json', 'ai/benchmarks/heldout_v1.json', 'ai/benchmarks/families_v1.json',
        'ai/rubrics.py', 'ai/benchmark_data.py', 'ai/benchmark_runner.py', 'ai/metrics.py',
        'ai/gemini.py', 'ai/groq.py', 'ai/provider.py', 'ai/schemas.py', 'ai/retrieval.py', 'knowledge/passages.json',
        'ai/prompts/v2_examples.json', 'ai/prompts/v2-baseline.txt', 'ai/prompts/v2-rag.txt',
        'requirements.txt', 'requirements-retrieval.txt',
    ]
    packages = {}
    for name in ('pydantic', 'httpx', 'sentence-transformers', 'faiss-cpu', 'torch', 'numpy', 'transformers', 'huggingface-hub'):
        try:
            packages[name] = package_version(name)
        except PackageNotFoundError:
            packages[name] = None
    return {'files': {p: file_hash(Path(settings.BASE_DIR) / p) for p in paths}, 'packages': packages,
            'dataset_version': read('ai/benchmarks/families_v1.json')['dataset_version'],
            'provider': settings.CONCEPTLENS_PROVIDER, 'model_id': model_id(), 'settings': ({'temperature': 0, 'max_completion_tokens': 2048, 'n': 1, 'response_format': {'type': 'json_schema', 'json_schema': {'name': 'assessment', 'strict': True, 'schema': CitedJudgment.model_json_schema()}}} if settings.CONCEPTLENS_PROVIDER == 'groq' else dict(GENERATION)),
            'schema': CitedJudgment.model_json_schema(), 'index': index_snapshot(),
            'python': platform.python_version(), 'django': django.get_version(),
            'configs': {'baseline': BASELINE, 'candidate': CANDIDATE},
            'attribution': 'RAG-only contrast: identical examples, rubric, model settings, schema and instruction text; only retrieved_passages differs.'}


def verify_controlled_pair():
    if prompt_text(BASELINE) != prompt_text(CANDIDATE):
        raise ValueError('Prompt instructions differ. This runner permits only the controlled RAG pair; use a new complete-configuration study for other changes.')


def verify_frozen(frozen):
    if fingerprint(frozen.payload) != frozen.payload_hash:
        raise ValueError('Frozen record was modified')
    if frozen.payload['snapshot'] != snapshot():
        raise ValueError('Frozen configuration drift: dataset, prompt, model, settings, code, environment or index changed. No held-out calls permitted.')


def select_and_freeze(run):
    if run.origin != 'live' or run.split != 'development' or run.status != 'completed':
        raise ValueError('Selection requires a completed real development run; fixtures, pending and held-out runs cannot select a prompt.')
    if FrozenComparison.objects.filter(payload__selection_run_id=str(run.pk)).exists():
        raise ValueError('This development run already has a frozen selection; reuse it.')
    report = run.report
    clean = {k: v for k, v in report.items() if k != 'report_hash'}
    if fingerprint(clean) != report.get('report_hash'):
        raise ValueError('Development report integrity check failed')
    if report['metadata'] != snapshot():
        raise ValueError('Development configuration changed; run development again before freezing')
    heldout_hash = report['metadata']['files']['ai/benchmarks/heldout_v1.json']
    for prior in BenchmarkRun.objects.filter(split='heldout').exclude(status='pending'):
        if prior.report.get('metadata', {}).get('files', {}).get('ai/benchmarks/heldout_v1.json') == heldout_hash:
            raise ValueError('This held-out dataset has already been exposed. Do not select another configuration against it.')
    arms = report['results']
    if any(arms[name]['successful_predictions'] == 0 for name in ('baseline', 'selected')):
        raise ValueError('Both development arms need valid predictions before selection')
    score = lambda name: (arms[name]['answer_macro_f1'] + arms[name]['reasoning_macro_f1']) / 2
    selected = CANDIDATE if score('selected') > score('baseline') else BASELINE
    versions = {row.get('provenance', {}).get('model_version') for name in arms for row in arms[name]['cases'] if 'prediction' in row}
    if len(versions) != 1 or not next(iter(versions), None):
        raise ValueError('Cannot freeze without one consistent provider-returned model version')
    payload = {'selection_run_id': str(run.pk), 'selection_report_hash': report['report_hash'],
        'selection_rule': read('ai/benchmarks/families_v1.json')['selection_rule'],
        'development_scores': {name: score(name) for name in arms},
        'baseline': BASELINE, 'selected': selected, 'provider_model_version': versions.pop(),
        'snapshot': report['metadata'], 'frozen_at': timezone.now().isoformat()}
    return FrozenComparison.objects.create(payload=payload, payload_hash=fingerprint(payload))


def fixture_prediction(case, arm, passages):
    record = read('ai/benchmarks/fixture_outputs_v1.json')['cases'][case['id']][arm]
    if 'fixture_error' in record:
        raise TimeoutError('Intentional fixture timeout')
    raw = record.get('fixture_invalid_raw', json.dumps(record))
    try:
        result = validate_judgment(raw, case['reasoning'], case['rubric'], [p['id'] for p in passages])
    except InvalidOutput as exc:
        exc.raw_output = raw
        raise
    return result, {'origin': 'fixture', 'model_version': 'not-a-model', 'latency_kind': 'local fixture validation'}


def run_benchmark(split='development', fixture=False, live=False, frozen=None):
    if split == 'heldout' and (fixture or frozen is None):
        raise ValueError('Held-out evaluation requires a frozen real-development selection; fixtures run on development only.')
    verify_controlled_pair()
    audit_result = audit()
    if not audit_result['passed']:
        raise ValueError('Dataset audit failed: ' + '; '.join(audit_result['errors']))
    if frozen:
        if split != 'heldout':
            raise ValueError('Frozen selections are only used by held-out runs')
        verify_frozen(frozen)
    metadata = snapshot()
    cases = dataset(split)
    report = {'origin': 'fixture' if fixture else 'live', 'split': split, 'status': 'pending',
        'created_at': timezone.now().isoformat(), 'metadata': metadata, 'audit': audit_result,
        'case_count': len(cases), 'planned_calls': 0 if fixture else 2 * len(cases),
        'configs': {'baseline': BASELINE, 'selected': frozen.payload['selected'] if frozen else CANDIDATE},
        'selection_status': 'not eligible: fixtures' if fixture else 'frozen' if frozen else 'candidate comparison, not a final selection',
        'latency_kind': 'local fixture processing, not API latency' if fixture else 'request plus retrieval latency',
        'results': {}, 'sample_failure': None, 'rows': {'baseline': [], 'selected': []}}
    if fixture:
        report['fixture_hash'] = file_hash(Path(settings.BASE_DIR) / 'ai/benchmarks/fixture_outputs_v1.json')
        report['retrieval_kind'] = 'Synthetic passage selection for fixture validation; not measured retrieval'
    reason = ''
    if not fixture:
        reason = availability(model_id()) or ('' if live else 'live_not_requested')
        used = LiveCallBudget.objects.filter(pk=1).values_list('used', flat=True).first() or 0
        if not reason and settings.CONCEPTLENS_LIVE_CALL_BUDGET - used < 2 * len(cases):
            reason = 'insufficient_remaining_call_budget'
        if not reason and metadata['index']['status'] != 'available':
            reason = 'retrieval_index_unavailable'
    with transaction.atomic():
        if frozen:
            run, created = BenchmarkRun.objects.get_or_create(frozen=frozen, defaults={
                'origin': 'live', 'split': split, 'status': 'preparing', 'report': report})
            if not created:
                # A pending prerequisite check can be resumed, but started test results are never rerun/overwritten.
                claimed = BenchmarkRun.objects.filter(pk=run.pk, status='pending').update(status='preparing')
                if not claimed:
                    raise ValueError('This frozen held-out comparison has already started; do not repeatedly tune on test results.')
        else:
            run = BenchmarkRun.objects.create(origin=report['origin'], split=split, report=report)
    report['run_id'] = str(run.pk)
    report['freeze_id'] = str(frozen.pk) if frozen else None
    report['comparison_design'] = ('Identical-configuration reference: development selected the baseline. Do not attribute differences to RAG.'
        if report['configs']['selected'] == BASELINE else metadata['attribution'])
    if reason:
        report['reason'] = reason
        run.status, run.report = 'pending', report
        run.save(update_fields=['status', 'report'])
        return run
    run.status = 'running'
    report['status'] = 'running'
    run.report = report
    run.save(update_fields=['status', 'report'])
    try:
        for index, case in enumerate(cases):
            for arm in (('baseline', 'selected') if index % 2 == 0 else ('selected', 'baseline')):
                if not fixture and snapshot() != metadata:
                    raise ValueError('Configuration changed during run; remaining calls stopped')
                started = time.perf_counter()
                row = {'case_id': case['id'], 'family': case['family'], 'question': case['question'],
                       'answer': case['answer'], 'reasoning': case['reasoning'],
                       'expected': {k: case[k] for k in ('answer_label', 'reasoning_label', 'misconception_id')}}
                version = report['configs'][arm]
                try:
                    passages = []
                    if version == CANDIDATE:
                        if fixture:
                            passages = corpus()[0][:4]
                        else:
                            passages, retrieval = retrieve(case['question'], k=4)
                            row['retrieval'] = retrieval
                            if not passages:
                                raise RetrievalUnavailable('No passages')
                    if fixture:
                        output, provenance = fixture_prediction(case, arm, passages)
                    else:
                        output, provenance = evaluate_live(case['question'], case['rubric'], case['answer'], case['reasoning'],
                            version, model_id(), passages=passages)
                    if frozen and provenance.get('model_version') != frozen.payload['provider_model_version']:
                        row['actual_model_version'] = provenance.get('model_version')
                        row['error'] = 'provider_model_version_drift'
                        row['latency_ms'] = round((time.perf_counter() - started) * 1000, 2)
                        report['rows'][arm].append(row)
                        raise FrozenModelDrift('Provider returned a different model version')
                    row.update(prediction=output.model_dump(), provenance=provenance)
                except Exception as exc:
                    if isinstance(exc, FrozenModelDrift):
                        raise
                    row['error'] = 'schema_or_semantic_validation' if isinstance(exc, InvalidOutput) else type(exc).__name__
                    row['actual_output'] = getattr(exc, 'raw_output', '')[:4000]
                row['latency_ms'] = round((time.perf_counter() - started) * 1000, 2)
                report['rows'][arm].append(row)
                run.report = report
                run.save(update_fields=['report'])
        for arm, rows in report['rows'].items():
            report['results'][arm] = {**summarize(rows), 'cases': rows}
        for before, after in zip(report['rows']['baseline'], report['rows']['selected']):
            differs = before.get('prediction') != after.get('prediction')
            failed = any('error' in row or any(row['prediction'][k] != row['expected'][k]
                for k in ('answer_label', 'reasoning_label', 'misconception_id')) for row in (before, after))
            if differs or failed:
                report['sample_failure'] = {'baseline': before, 'selected': after}
                break
        report['status'] = run.status = 'completed'
    except Exception as exc:
        report['status'] = run.status = 'interrupted'
        report['reason'] = type(exc).__name__
    report['completed_at'] = timezone.now().isoformat()
    report['report_hash'] = fingerprint(report)
    run.report = report
    run.save(update_fields=['status', 'report'])
    return run


class FrozenModelDrift(RuntimeError):
    pass

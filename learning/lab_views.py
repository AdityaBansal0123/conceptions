import json
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.http import Http404
from django.shortcuts import render
from django.views.decorators.http import require_GET
from .models import BenchmarkRun


@login_required
@require_GET
def prompt_lab(request):
    if not request.user.is_active or not request.user.is_staff:
        raise PermissionDenied
    runs = BenchmarkRun.objects.order_by('-created_at')
    if request.GET.get('run'):
        try:
            run = runs.get(pk=request.GET['run'])
        except (BenchmarkRun.DoesNotExist, ValidationError, ValueError):
            raise Http404
    else:
        run = (runs.filter(origin='live', split='heldout', status='completed').first()
               or runs.filter(origin='live', split='development', status='completed').first()
               or runs.filter(origin='fixture', status='completed').first()
               or runs.first())
    report = run.report if run else {}
    arms = report.get('results', {})
    metrics = []
    for label, key in [('Cases', 'case_count'), ('Successful predictions', 'successful_predictions'),
                       ('Answer macro F1', 'answer_macro_f1'), ('Reasoning macro F1', 'reasoning_macro_f1'),
                       ('Answer accuracy', 'answer_accuracy'), ('Reasoning accuracy', 'reasoning_accuracy'),
                       ('Failed requests (all)', 'failed_requests'), ('Schema/semantic failures', 'schema_failures'),
                       ('Other request failures', 'request_failures'), ('Answer abstentions', 'answer_abstentions'),
                       ('Reasoning abstentions', 'reasoning_abstentions'), ('Mean latency (ms)', 'mean_latency_ms'),
                       ('Median latency (ms)', 'median_latency_ms')]:
        metrics.append({'label': label, 'values': [arms.get(arm, {}).get(key) for arm in ('baseline', 'selected')]})
    for label, key in [('Correct answer/wrong reasoning precision', 'precision'), ('Correct answer/wrong reasoning recall', 'recall'),
                       ('True positives', 'tp'), ('False positives', 'fp'), ('False negatives', 'fn'),
                       ('True negatives', 'tn'),
                       ('Gold positive cases', 'positive_case_count'), ('Predicted positive cases', 'predicted_positive_count')]:
        metrics.append({'label': label, 'values': [arms.get(arm, {}).get('correct_answer_wrong_reasoning', {}).get(key) for arm in ('baseline', 'selected')]})
    sample = report.get('sample_failure')
    example = None
    if sample:
        example = {'case_id': sample['baseline']['case_id'], 'question': sample['baseline']['question'],
                   'answer': sample['baseline']['answer'], 'reasoning': sample['baseline']['reasoning'],
                   'expected': json.dumps(sample['baseline']['expected'], indent=2),
                   'outputs': [{'arm': arm, 'value': json.dumps(sample[arm].get('prediction', {
                       'error': sample[arm].get('error'), 'actual_output': sample[arm].get('actual_output', '')}), indent=2)}
                       for arm in ('baseline', 'selected')]}
    return render(request, 'learning/prompt_lab.html', {
        'suppress_evaluation_notice': True,
        'run': run, 'report': report, 'metrics': metrics, 'example': example,
        'live_pending': not runs.filter(origin='live', split='heldout', status='completed').exists(),
        'metadata_json': json.dumps(report.get('metadata', {}), indent=2)})

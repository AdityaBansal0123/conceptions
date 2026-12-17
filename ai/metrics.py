"""Pilot metrics keep failed predictions in the denominator."""
import statistics

LABELS = ('Correct', 'Incorrect', 'Ungradable')


def macro_f1(rows, field):
    """Average over all three declared labels; failures are a non-gold sentinel, never dropped."""
    scores = []
    counts = {}
    for label in LABELS:
        tp = sum(r['expected'][field] == label and r.get('prediction', {}).get(field) == label for r in rows)
        fp = sum(r['expected'][field] != label and r.get('prediction', {}).get(field) == label for r in rows)
        fn = sum(r['expected'][field] == label and r.get('prediction', {}).get(field) != label for r in rows)
        denominator = 2 * tp + fp + fn
        scores.append(2 * tp / denominator if denominator else 0.0)
        counts[label] = {'tp': tp, 'fp': fp, 'fn': fn, 'support': tp + fn}
    return sum(scores) / len(LABELS), counts


def disagreement(labels):
    return labels.get('answer_label') == 'Correct' and labels.get('reasoning_label') == 'Incorrect'


def summarize(rows):
    count = len(rows)
    if not count:
        raise ValueError('Cannot summarize an empty comparison')
    tp = fp = fn = 0
    for row in rows:
        expected = disagreement(row['expected'])
        predicted = disagreement(row.get('prediction', {}))
        tp += expected and predicted
        fp += not expected and predicted
        fn += expected and not predicted
    answer_f1, answer_counts = macro_f1(rows, 'answer_label')
    reasoning_f1, reasoning_counts = macro_f1(rows, 'reasoning_label')
    return {
        'answer_macro_f1': answer_f1, 'reasoning_macro_f1': reasoning_f1,
        'answer_class_counts': answer_counts, 'reasoning_class_counts': reasoning_counts,
        'failed_requests': sum('error' in r for r in rows),
        'answer_abstentions': sum(r.get('prediction', {}).get('answer_label') == 'Ungradable' for r in rows),
        'reasoning_abstentions': sum(r.get('prediction', {}).get('reasoning_label') == 'Ungradable' for r in rows),
        'case_count': count, 'successful_predictions': sum('prediction' in r for r in rows),
        'answer_accuracy': sum(r.get('prediction', {}).get('answer_label') == r['expected']['answer_label'] for r in rows) / count,
        'reasoning_accuracy': sum(r.get('prediction', {}).get('reasoning_label') == r['expected']['reasoning_label'] for r in rows) / count,
        'correct_answer_wrong_reasoning': {'tp': tp, 'fp': fp, 'fn': fn,
            'tn': count - tp - fp - fn,
            'positive_case_count': tp + fn, 'predicted_positive_count': tp + fp,
            'precision': tp / (tp + fp) if tp + fp else None,
            'recall': tp / (tp + fn) if tp + fn else None},
        'schema_failures': sum(r.get('error') == 'schema_or_semantic_validation' for r in rows),
        'request_failures': sum('error' in r and r['error'] != 'schema_or_semantic_validation' for r in rows),
        'mean_latency_ms': statistics.mean(r['latency_ms'] for r in rows),
        'median_latency_ms': statistics.median(r['latency_ms'] for r in rows),
    }


def paired_observation(baseline, rag):
    if 'prediction' not in baseline or 'prediction' not in rag:
        return {'case_id': baseline['case_id'], 'outcome': 'unavailable_due_to_request_or_validation_failure'}
    correct = lambda row: sum(row['prediction'][key] == row['expected'][key] for key in ('answer_label', 'reasoning_label'))
    before, after = correct(baseline), correct(rag)
    outcome = 'helped' if after > before else 'introduced_error' if after < before else 'no_difference_in_label_accuracy'
    return {'case_id': baseline['case_id'], 'outcome': outcome,
            'correct_labels_before': before, 'correct_labels_after': after,
            'baseline': baseline, 'rag': rag}

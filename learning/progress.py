"""Evidence summaries, never mastery scores. All inputs must be owner-scoped."""
from django.urls import reverse

INSUFFICIENT = 'Insufficient evidence'
PRACTICE = 'Needs practice'
FOLLOWUP = 'Showed understanding on the follow-up'


def evidence_status(attempts):
    status, support = INSUFFICIENT, None
    for attempt in sorted(attempts, key=lambda a: (a.created_at, a.pk)):
        if attempt.status != 'complete' or not hasattr(attempt, 'evaluation'):
            continue
        evaluation = attempt.evaluation
        labels = evaluation.answer_label, evaluation.reasoning_label
        if 'Incorrect' in labels:
            status, support = PRACTICE, attempt
        elif labels == ('Correct', 'Correct') and attempt.parent_id:
            status, support = FOLLOWUP, attempt
        elif support is None:
            # A sound initial answer or an ungradable response alone does not establish transfer.
            status, support = INSUFFICIENT, attempt
    return status, support


def progress_context(queryset, demo=False):
    attempts = list(queryset.select_related('question__concept', 'evaluation', 'parent'))
    by_id = {a.pk: a for a in attempts}
    children = {a.parent_id: a for a in attempts if a.parent_id}
    groups = {}
    for attempt in attempts:
        if attempt.question.concept_id:
            groups.setdefault(attempt.question.concept, []).append(attempt)
    rows = []
    for concept, items in groups.items():
        status, support = evidence_status(items)
        rows.append({'concept': concept, 'status': status, 'support': support})
    rows.sort(key=lambda r: r['concept'].name)
    pairs = []
    for initial in attempts:
        if initial.parent_id:
            continue
        followup = children.get(initial.pk)
        status, support = evidence_status([initial] + ([followup] if followup else []))
        pairs.append({'initial': initial, 'followup': followup, 'status': status, 'support': support})
    prefix = 'demo_' if demo else ''
    action = {'label': 'Start a new practice attempt', 'url': reverse(prefix + 'practice')}
    # Prioritize unfinished evidence collection without offering more than one action.
    for row in rows:
        if row['status'] != PRACTICE:
            continue
        support = row['support']
        initial = by_id.get(support.parent_id) if support.parent_id else support
        if initial and initial.pk not in children and initial.status == 'complete' and initial.question.followup_id:
            action = {'label': 'Try the reviewed follow-up', 'url': reverse(prefix + 'followup', args=[initial.pk])}
            break
    failed = next((a for a in attempts if a.status != 'complete'), None)
    if failed:
        action = {'label': 'Review your saved attempt and retry evaluation', 'url': reverse(prefix + 'result', args=[failed.pk])}
    return {'concept_rows': rows, 'attempt_pairs': pairs, 'recent_attempts': attempts[:5],
            'needs_practice': [r for r in rows if r['status'] == PRACTICE], 'next_action': action}

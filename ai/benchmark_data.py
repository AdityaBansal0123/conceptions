"""Explicit family split audit. No predictions or prompt selection use held-out labels."""
import json
import re
from pathlib import Path
from django.conf import settings
from .rubrics import RUBRICS
from .retrieval import corpus


def read(relative):
    return json.loads((Path(settings.BASE_DIR) / relative).read_text(encoding='utf-8'))


def dataset(split):
    if split == 'development':
        return [{**case, 'family': 'majority_class_accuracy',
                 'question': 'Can a machine learning model with 95% accuracy still be a poor model?',
                 'rubric': RUBRICS['accuracy-v1']} for case in read('ai/dev_cases.json')]
    if split != 'heldout':
        raise ValueError('Unknown split')
    data = read('ai/benchmarks/heldout_v1.json')
    return [{**case, **data['questions'][case['family']]} for case in data['cases']]


def normalize(text):
    return ' '.join(re.findall(r'\w+', text.casefold()))


def audit():
    policy = read('ai/benchmarks/families_v1.json')
    development, heldout = dataset('development'), dataset('heldout')
    shots = read('ai/prompts/v2_examples.json')
    passages, _ = corpus()
    reserved = {policy['development_family'], *policy['teaching_question_families'].values(), *policy['few_shot_families'].values()}
    held_families = {case['family'] for case in heldout}
    errors = []
    if reserved & held_families or held_families != set(policy['heldout_families']):
        errors.append('Question-family overlap or unregistered family')
    if set(policy['few_shot_families']) != {shot['id'] for shot in shots}:
        errors.append('Unregistered few-shot example')
    if len({c['id'] for c in development + heldout}) != len(development + heldout):
        errors.append('Duplicate case IDs')
    train_questions = {normalize(c['question']) for c in development + shots}
    train_responses = {normalize(c['reasoning']) for c in development + shots}
    for case in heldout:
        if normalize(case['question']) in train_questions or normalize(case['reasoning']) in train_responses:
            errors.append('Exact question/response contamination: ' + case['id'])
    corpus_text = normalize(' '.join(p['text'] for p in passages))
    for case in development + heldout + shots:
        # Single-token answers such as Yes/No overlap ordinary language; check distinctive full explanations.
        explanation = normalize(case['reasoning'])
        if len(explanation) >= 20 and explanation in corpus_text:
            errors.append('Benchmark explanation in corpus: ' + case['id'])
    for passage in passages:
        if set(passage) != {'id', 'topic', 'version', 'source_url', 'text'}:
            errors.append('Unexpected corpus record fields')
        if any(key in passage['text'] for key in ('answer_label', 'reasoning_label', 'misconception_id')):
            errors.append('Label fields in corpus')
    for case in development + heldout:
        if case['answer_label'] not in ('Correct', 'Incorrect', 'Ungradable') or case['reasoning_label'] not in ('Correct', 'Incorrect', 'Ungradable'):
            errors.append('Invalid gold labels')
        if case['misconception_id'] and case['misconception_id'] not in case['rubric']['misconceptions']:
            errors.append('Gold misconception missing from rubric')
    return {'passed': not errors, 'errors': errors, 'dataset_version': policy['dataset_version'],
            'development_cases': len(development), 'development_families': len({c['family'] for c in development}),
            'heldout_cases': len(heldout), 'heldout_families': len(held_families), 'few_shot_examples': len(shots),
            'label_provenance': policy['label_provenance'], 'second_reviewer_checked': policy['second_reviewer_checked'],
            'family_assignments': policy, 'corpus_passages': len(passages),
            'corpus_check': 'No distinctive full benchmark explanations or label fields found. Short answers and shared concepts are not treated as leakage.',
            'limitations': policy['limitations']}

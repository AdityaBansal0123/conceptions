"""Live rubrics contain no labeled comparison answers or offline matching fixtures."""
RUBRICS = {
    'accuracy-v1': {
        'version': 'accuracy-live-v1',
        'expected_answer': 'Yes. High accuracy alone does not ensure useful performance.',
        'reasoning_criteria': 'Accept class imbalance, inappropriate metrics, leakage, poor generalization, or costly minority-class errors as valid explanations. A brief valid reason is enough. High accuracy alone does not establish overfitting. Accuracy and recall measure different quantities.',
        'misconceptions': {
            'high-accuracy-overfitting-v1': 'High accuracy necessarily implies overfitting.',
            'accuracy-equals-recall-v1': 'Overall accuracy necessarily equals positive-class recall.',
        },
    },
    'positive-recall-v1': {
        'version': 'recall-live-v1',
        'expected_answer': 'Positive-class recall is zero: TP/(TP+FN) = 0/5 = 0%.',
        'reasoning_criteria': 'Accuracy is 95% because all negatives are correct, but none of the five positives is detected. A concise statement that all positives are missed suffices.',
        'misconceptions': {'accuracy-equals-recall-v1': 'Overall accuracy necessarily equals positive-class recall.'},
    },
}

# Versioned transfer content. Existing experiment rubrics and cases remain unchanged.
RUBRICS['accuracy-v2'] = RUBRICS['accuracy-v1']
RUBRICS['factory-recall-v1'] = {
    'version': 'factory-recall-live-v1',
    'expected_answer': 'Faulty-class recall is zero: no faulty item is detected out of twenty.',
    'reasoning_criteria': 'The detector misses all faulty items while correctly labeling the majority normal class. Accuracy alone does not establish overfitting; training versus unseen-data performance provides relevant evidence. Both points are needed to judge the explanation correct. An omitted point without an explicit error is Ungradable, not a diagnosed misconception.',
    'misconceptions': {
        'high-accuracy-overfitting-v1': 'High accuracy necessarily implies overfitting.',
        'accuracy-equals-recall-v1': 'Overall accuracy necessarily equals positive-class recall.',
    },
}

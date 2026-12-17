# Evaluation strategy

No experiment has run. All counts and thresholds below are proposed plans or acceptance targets, not measured results.

## Data and knowledge sources

Start with 12 base question families and 8 answer/reasoning variants per family (96 synthetic annotated cases), plus 12 separately reviewed follow-up items. Cover correct/sound, correct/incorrect, incorrect/incorrect, incorrect/partially sound, partial, insufficient, ambiguous and injection cases. Maintain realistic class counts rather than claim the synthetic mix represents classrooms. Include negation, concise valid alternatives, verbosity, grammar variation and misleading accuracy examples.

Author original questions grounded in sources; do not copy restricted datasets. Candidate knowledge sources are [scikit-learn model evaluation guide](https://scikit-learn.org/stable/modules/model_evaluation.html), [cross-validation guide](https://scikit-learn.org/stable/modules/cross_validation.html), [Google ML Crash Course](https://developers.google.com/machine-learning/crash-course) and [An Introduction to Statistical Learning](https://www.statlearning.com/). The evaluation guide was inspected in planning; other links are candidates requiring content and reuse checks during curation. Public access is not permission to redistribute. Prefer original summaries with citations and explicitly licensed passages; store license notes per document. No external benchmark has yet been downloaded or vetted.

Each case needs question/rubric version, answer, explanation, answer label, reasoning label, misconception IDs, evidence spans, relevant chunk IDs, family, split, provenance and annotator notes. A second reviewer independently labels at least 24 cases including all positive disagreement cases if feasible. Report agreement and disagreements before adjudication; if no second reviewer is available, disclose single-author labels and weaker validity.

Split by question family before prompt design: 6 families development, 3 validation, 3 locked test (48/24/24 cases). Ensure target positives exist in each split. Related paraphrases, examples and follow-up variants stay in the same split. Small held-out family counts limit generalization; later collect a broader independently authored benchmark. RAG may contain topic explanations but must exclude benchmark answers, annotations and few-shot fixtures.

## Metrics

| Layer | Measurement |
|---|---|
| Answer and reasoning | Separate macro-F1, per-class precision/recall and confusion matrices |
| Correct-answer/wrong-reasoning | Positive-class precision, recall and F1; display TP/FP/FN and support |
| Misconceptions | Multilabel micro/macro F1 and per-code support; report unknown or abstained cases |
| Retrieval | Recall@4 and reciprocal rank on human-labeled relevant chunks; TF-IDF baseline |
| Grounding | Citation ID validity, reviewer-rated support for factual claims, unsupported claims per reviewed response |
| Feedback | Human 0–2 rubric for correctness, relevance, actionability and clarity; track harmful contradictions separately |
| Operations | First-pass schema validity, repaired validity, failure/abstention rate, coverage, p50/p95 latency, token usage and cost when rate is known |
| Learning | New-family pre/post correctness and reasoning scores, paired counts; delayed transfer in a later pilot |

Use scikit-learn metrics with explicit label sets and undefined-metric handling; [metric documentation](https://scikit-learn.org/stable/modules/model_evaluation.html) is the reference. Report abstentions as failures for full-set correctness and also report performance conditional on answered cases. Never silently drop failed requests. Bootstrap by question family for exploratory uncertainty; warn that three test families give unstable intervals.

## Experiment protocol

Record dataset/prompt/index hashes, code revision, model/configuration, date, retrieval parameters and raw validated predictions. Run P0–P4 on the same development cases; use validation to select, and run selected plus baseline once on locked test. Run chaining and format ablations on a bounded development subset. Repeat selected configurations three times on a fixed 12-case development subset to examine instability. A single-model comparison is sufficient; model comparisons use the same cases and prompts when API access permits. Estimate request/token budget before executing; stop at the configured cap.

Compare answer-only scoring against reasoning-aware scoring specifically on disagreement cases. Do not use the evaluated Gemini model as the sole judge of its own feedback. Report all experiments attempted, not just the winning version. Model changes after testing require a new run version.

## Proposed gates

For a live demonstration candidate: held-out disagreement precision >=0.85 and recall >=0.75, reasoning macro-F1 >=0.75, first-pass schema validity >=0.95, citation ID validity 100%, and no unsupported critical claim in the manually reviewed showcase set. Always show small-sample support. These are engineering targets, not evidence of educational validity. If unmet, retain visible experimental status, educator review and recorded demonstrations; do not relabel failure as success.

Learning improvements require real consented participants, parallel pre/post question families, a comparison condition and delayed testing. The seven-day synthetic benchmark cannot establish causal learning benefit, fairness across populations or durable mastery.

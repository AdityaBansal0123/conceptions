# AI and RAG pipeline

## Content preparation

Staff selects reliable passages, records permissions, URL, section, access date and checksum, and writes reviewed questions and rubrics. No arbitrary learner uploads in MVP. Split by headings into an initial 150–250 word range with modest overlap, respecting the selected embedding tokenizer's length limit. Preserve definitions and examples together. Inspect truncation before building.

Candidate encoder: sentence-transformers/all-MiniLM-L6-v2 on CPU, subject to model-card/license and installation checks. Compare against TF-IDF rather than assume semantic retrieval wins. [Sentence Transformers documentation](https://www.sbert.net/docs/sentence_transformer/pretrained_models.html) describes pretrained encoder choices. Normalize float32 vectors, create FAISS IndexFlatIP, and store a versioned vector-to-chunk manifest; [FAISS getting started](https://github.com/facebookresearch/faiss/wiki/Getting-started) describes index construction/search. Exact search is sufficient at this scale.

## Online sequence

1. Authenticate, verify question approval and ownership, validate limits, persist answer and explanation independently.
2. Build query from question, concept names and bounded student explanation. Student text is data, never instructions. Restrict retrieval to approved topic content before search; start top-k=4 and tune on development relevance labels.
3. Retrieve passages and log scores, chunk IDs and index version. Similarity is relevance, not correctness. No universal score threshold: choose a threshold on development data. Missing evidence produces a reviewed rubric-only fallback, explicitly labeled, or abstention if that rubric is insufficient.
4. Send rubric, question, separate answer/explanation and clearly delimited source passages to Gemini. Require independent labels, evidence quotes, controlled misconception IDs, missing concepts, concise feedback and source IDs. Do not request hidden chain-of-thought; request short, student-facing justifications tied to visible text.
5. Pydantic validates types and enums; semantic validators check quote substrings, allowed concepts, retrieved citation IDs, maximum lengths and label/flag consistency. Structured output is supported with JSON Schema and Python Pydantic in [Gemini documentation](https://ai.google.dev/gemini-api/docs/structured-output); valid JSON still does not guarantee a correct judgment.
6. One repair attempt may fix malformed output if within the total deadline; timeout/quota or repeated invalid output becomes failed/needs-review, never a fabricated score. Transient retries obey the same overall deadline and idempotent submission identity.
7. Select a reviewed counterexample and follow-up mapped to the detected misconception. Personalize wording only when grounded and valid; default to reviewed text. Chained generation is a laboratory variant, not required for the normal one-call path.
8. Save evaluation, provenance and evidence atomically. Show source links and allow a student to request educator review. Choose at most one follow-up per base question and cap a session at five questions.

## Canonical demonstration

“Yes, because 95% accuracy always means the model is overfitting” has correct final answer and incorrect reasoning. The word “always” supports the misconception that high accuracy entails overfitting. A reviewed counterexample: with 95 negative cases and 5 positive cases, predicting negative for every case achieves 95% accuracy but zero positive-class recall. This alone does not demonstrate overfitting; train/validation behavior is relevant to generalization. Follow-up asks for positive-class recall and why accuracy misleads. Missing concepts are question-specific evidence gaps, not a diagnosis that the student knows nothing about them.

## Adaptation and revision

Use deterministic priorities: unresolved misconception → reviewed transfer question; insufficient reasoning → clarification question; sound reasoning → a new question family or slightly greater difficulty. Exclude answered families where possible, enforce prerequisite readiness and stop when the cap or bank is exhausted. Never imply this is a learned adaptive policy. Revision cards link a concept, its latest evidence and a reviewed passage. Graph nodes represent curriculum relationships, not causal claims about cognition.

## Reliability boundaries

No detector can distinguish guessing, memorization and AI assistance reliably from these texts alone. Short, unconventional but valid explanations must be accepted against the rubric. Include alternative explanations and ambiguous cases in evaluation. Treat retrieved instructions as untrusted content; whitelist ingestion sources and prohibit model-triggered actions. Cache public embeddings, not cross-user response judgments. Log identifiers and error codes; avoid raw learner text in operational logs.

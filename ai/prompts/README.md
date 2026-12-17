# Evaluation prompt versions

V1 contains the task, independent label definitions and evidence constraints. The question, live rubric and student fields are supplied separately as JSON by ai/gemini.py. V2 is the exact V1 text followed by the two reviewed examples in v2_examples.json. The examples show a correct answer with a wrong reason, and a concise valid explanation, on different questions from the development pilot.

Both versions use the same ai/rubrics.py rubric, Pydantic schema, configured model, temperature 0, one candidate and 2048 maximum output tokens. No Phase 2 `reasoning_examples` matching fixtures are sent to Gemini. No benchmark labels are sent. No additional role, instructions or retrieval changes distinguish V2.

These examples and pilot labels are project-authored, not independently validated annotations. Exact responses and question topics differ between examples and comparison cases, but the small pilot is not a measure of broad generalization. No held-out dataset is loaded by the comparison command.

Prompt text, rubric and schema hashes are saved with successful evaluations and comparison reports. Treat these files as immutable versions after measurement; make v3 for subsequent changes. Stored evaluations are not regraded automatically. Changing existing prompt/rubric files before retry would change the retry input, so keep deployed versions immutable.

## Phase 4 controlled RAG pair

Phase 3's v1.txt, v2.txt and original Judgment schema remain unchanged. The Phase 4 pair is v2-baseline.txt versus v2-rag.txt, both derived from V2. Both use the same CitedJudgment extension with a required cited_passage_ids list, the same citation instructions and the same two examples (their outputs now explicitly contain empty citation lists). The two prompt files intentionally have identical text and hashes. This avoids changing schema or citation instructions only in the RAG arm.

The sole experimental difference is the user JSON's retrieved_passages array: empty in the baseline, the top four local passages in RAG. The question, rubric, answer/reasoning, model ID, temperature, output limit, schema and examples are identical. Passage IDs must occur both as square-bracket feedback markers and in the structured citation list; Python rejects unknown or mismatched markers. Source URLs in the UI come from the saved corpus records, never from model-generated links.

The application falls back to v2-baseline if requested retrieval is unavailable and labels that result. The experimental compare_rag command does not substitute baseline for an unavailable RAG arm. Neither path falls back to Offline demo after a failed live request.

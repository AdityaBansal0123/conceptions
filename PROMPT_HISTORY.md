# Prompt history

Maintain this append-only file whenever the user supplies development instructions. Record the instruction, scope changes, decisions, artifacts and remaining questions. Do not treat a roadmap as permission to implement.

## Entry 001 — 2026-12-16 — Planning only

### Original development prompt

The original text is preserved below with transport escape characters removed and Markdown whitespace normalized; wording and requirements are retained.

> Act as a senior AI/ML engineer, Python developer, Django architect and product designer.
>
> I am participating in the ATRISI Builder Challenge as part of my selection process for an ML/AI Intern position.
>
> I want to build a real-world AI-powered application called ConceptLens.
>
> Tagline: Measuring understanding beyond correct answers.
>
> PROJECT CONTEXT
>
> ATRISI works on applied AI research, education technology, institutional intelligence and evidence-based learning.
>
> Research the following websites to understand the organization and its work:
>
> https://atrisi.org/
> https://atrisi.org/platforms
> https://atrisi.org/ecosystem
> https://atrisi.org/collaborate/ml-ai-intern
>
> PROBLEM STATEMENT
>
> Students often answer questions correctly through memorization, guessing or AI assistance without understanding the underlying concepts.
>
> Traditional assessment systems primarily evaluate final answers and struggle to identify incorrect reasoning, conceptual misunderstandings and individual knowledge gaps.
>
> Educators also lack sufficient information about why students make mistakes and whether their understanding has actually improved.
>
> PROPOSED SOLUTION
>
> ConceptLens will be an AI-powered adaptive assessment platform that evaluates both student answers and their reasoning.
>
> The application will identify misconceptions, generate personalized counterexamples, ask adaptive follow-up questions and track conceptual understanding over time.
>
> The primary differentiating feature is:
>
> "Correct Answer, Wrong Reasoning Detection"
>
> Example:
>
> Question:
> Can a machine learning model with 95% accuracy still be a poor model?
>
> Student answer:
> Yes, because 95% accuracy always means the model is overfitting.
>
> Expected evaluation:
>
> - Final answer: Correct
> - Reasoning: Incorrect
> - Misconception: High accuracy necessarily implies overfitting.
> - Missing concepts: Class imbalance, generalization and evaluation metrics.
> - Personalized feedback explaining the misunderstanding.
> - Follow-up question to verify understanding.
>
> CORE FEATURES
>
> 1. Student authentication and profile management.
> 2. AI-powered adaptive assessments.
> 3. Misconception detection.
> 4. Correct answer and incorrect reasoning detection.
> 5. Retrieval-Augmented Generation (RAG).
> 6. Personalized feedback and counterexamples.
> 7. Interactive knowledge graph.
> 8. Personalized revision recommendations.
> 9. Student learning dashboard.
> 10. Educator analytics dashboard.
> 11. Learning history.
> 12. AI model evaluation laboratory.
> 13. Prompt engineering laboratory.
> 14. Recruiter demonstration mode.
>
> TECHNOLOGY REQUIREMENTS
>
> - Python
> - Django
> - Django Templates
> - HTML and CSS
> - SQLite for development
> - PostgreSQL for production
> - Gemini API
> - Sentence Transformers
> - FAISS
> - Scikit-learn
> - Pandas
> - NumPy
> - NetworkX
> - Plotly
> - Pydantic
>
> Do not use FastAPI, React, Next.js, Node.js, TypeScript or separate frontend and backend servers.
>
> Keep the application Python-centric and avoid unnecessary JavaScript.
>
> UI REQUIREMENTS
>
> The interface must be simple, professional, responsive and easy to understand.
>
> Keep navigation intuitive, use meaningful visualizations and avoid excessive features or complicated layouts.
>
> I should be able to explain every page, function, graph and technical decision during an interview.
>
> PROMPT ENGINEERING REQUIREMENTS
>
> I want to demonstrate the practical implementation and evaluation of:
>
> - Zero-shot prompting
> - Few-shot prompting
> - Role-based prompting
> - Contextual prompting
> - RAG-enhanced prompting
> - Structured output prompting
> - Prompt chaining
> - Prompt versioning
> - Prompt optimization
> - Prompt evaluation
>
> The application should experimentally compare different prompting approaches using actual evaluation metrics.
>
> DEVELOPMENT APPROACH
>
> We will develop this application incrementally through multiple phases.
>
> For this first phase, focus ONLY on requirement analysis, research, architecture and planning.
>
> Do not start application implementation yet.
>
> YOUR CURRENT TASK
>
> 1. Understand the problem statement and proposed solution.
> 2. Research ATRISI and identify how this project aligns with its work.
> 3. Evaluate the technical feasibility of the project.
> 4. Identify potential improvements and unnecessary features.
> 5. Design the complete system architecture.
> 6. Design the database schema and relationships.
> 7. Design the AI and RAG pipeline.
> 8. Design the prompt engineering strategy.
> 9. Design the model evaluation methodology.
> 10. Design the application page structure and user journeys.
> 11. Propose a clean Django folder structure.
> 12. Identify technical challenges and possible solutions.
> 13. Identify dataset requirements and reliable knowledge sources.
> 14. Explain how every major feature will work internally.
> 15. Create a realistic seven-day implementation roadmap.
> 16. Define acceptance criteria for each development phase.
>
> DOCUMENTATION
>
> Create the following files inside a docs folder:
>
> - PROJECT_OVERVIEW.md
> - REQUIREMENTS.md
> - SYSTEM_ARCHITECTURE.md
> - DATABASE_DESIGN.md
> - AI_PIPELINE.md
> - PROMPT_ENGINEERING_STRATEGY.md
> - EVALUATION_STRATEGY.md
> - UI_UX_PLAN.md
> - DEVELOPMENT_ROADMAP.md
>
> Additionally, create a PROMPT_HISTORY.md file.
>
> Record this original development prompt, its objectives, constraints and the decisions made during this phase.
>
> Maintain this file throughout development whenever I provide new instructions.
>
> IMPORTANT CONSTRAINTS
>
> - Keep the architecture simple and maintainable.
> - Prioritize real-world functionality.
> - Avoid unnecessary technologies and overengineering.
> - Prefer free and open-source resources.
> - Ensure the application can run on a normal laptop.
> - Do not fabricate research findings or performance metrics.
> - Explain technical decisions in simple English.
> - Challenge my assumptions if there is a better technical approach.
> - Clearly separate essential features from optional enhancements.
>
> At the end of this phase, provide a concise summary of the architecture, recommended improvements, implementation roadmap and any important decisions that require my attention.
>
> Stop after completing the planning and documentation phase. Wait for my next development prompt before writing application code.

### Objectives and constraints

Research organizational fit; design an explainable Python/Django assessment MVP; define data, AI, prompt and evaluation pipelines; plan a realistic seven-day build. Only documentation is authorized. All requested technologies retained in the plan; no prohibited frontend stack, fabricated evidence, external communications or deployment.

### Decisions made in planning

1. Propose a single Django monolith and small CPU retrieval index; management commands for batch work.
2. Propose introductory ML evaluation as the first domain, with reviewed questions and explicit adaptation rules.
3. Separate answer and reasoning judgments; derive the disagreement flag in application logic.
4. Treat judgments as evidence, not proof of understanding or AI-authorship detection.
5. Combine prompt/model laboratories; use immutable versions and family-separated benchmark splits.
6. Keep reviewed counterexamples and follow-ups as the default; defer unrestricted generation.
7. Show concept evidence, support counts and uncertainty instead of invented mastery probabilities.
8. Isolate and label synthetic/recorded demonstrations; preserve failed runs in metrics.
9. Treat thresholds as targets only. No model experiments, performance measurements or learning studies were performed.
10. Do not implement until the next development prompt.

### Artifacts and open decisions

Created the nine requested docs in docs/. Sources and retrieval limitations appear in PROJECT_OVERVIEW.md; implementation gates appear in DEVELOPMENT_ROADMAP.md. The workspace was initially empty in the inspection. No application files were created.

Next phase should settle domain scope, Gemini access and budget, reviewer availability, and local versus hosted delivery. Planning defaults: local synthetic demo, no paid API usage, and transparent disclosure if labels have only one reviewer.

## Entry 002 — 2026-12-16 — Phase 2 working assessment

### User prompt

Original wording below, with transport escapes removed and whitespace normalized:

> Begin Phase 2 of ConceptLens. Read the Phase 1 documents in docs/ and PROMPT_HISTORY.md, then implement and test the first working assessment flow.
>
> Use Python, Django, Django templates, HTML, CSS, and SQLite. Keep it as one server-rendered Django application with no FastAPI, React, Node.js, or separate frontend. Make the pages simple enough that I can explain each one in an interview.
>
> Build this student journey end to end:
>
> 1. A student signs up, logs in, and opens a practice question.
> 2. The student answers “Can a machine learning model with 95% accuracy still be a poor model?” and explains their reasoning in a separate field.
> 3. For the demo response “Yes, because 95% accuracy always means the model is overfitting,” show two independent judgments: Final answer — Correct. Reasoning — Incorrect.
> 4. Show the exact phrase that supports the misconception. Explain the counterexample in simple English: with 95 negative and 5 positive cases, a model that predicts every case as negative gets 95% accuracy and zero positive-class recall.
> 5. Present one reviewed follow-up that asks for positive-class recall and why accuracy is misleading. Save both attempts and show them in the student's history.
>
> Implement the minimum Django models and migrations needed for this flow, including the custom user model before the first migration. Seed the question, rubric, misconception, and follow-up through a repeatable management command. Persist answer and reasoning before evaluation. Prevent duplicate attempts on repeat submission and enforce ownership on every attempt and history view.
>
> For this phase, use a clearly labeled deterministic demo evaluator for the reviewed examples. Include a supported correct-answer/correct-reasoning case and an ungradable outcome for unsupported responses. Put evaluation behind a small Python service so Gemini can be added later. Keep the app runnable without credentials. Defer live Gemini, FAISS, the Prompt Lab, and educator analytics to later phases.
>
> Verify the canonical example, the sound-reasoning case, the ungradable case, follow-up and history persistence, duplicate submission handling, and denial of access to another user's attempts. Run Django system checks and tests. Check the pages on desktop and mobile if a browser is available.
>
> Update the README with exact setup, seed, test, and demo instructions. Append this prompt, decisions, and actual test results to PROMPT_HISTORY.md. Report what works, what you verified, and any blockers in simple English. Start implementing now.

### Decisions and delivered scope

- Phase 2 explicitly authorizes implementation and supersedes Phase 1's stop instruction. It narrows the roadmap to a credential-free two-question flow; no Gemini, RAG libraries, lab, graph or educator features were installed in the application.
- Used CPython 3.12.12 in `.venv` via available uv because the bare `python` command resolved to a Windows Store stub. Installed and pinned Django 5.2.20 and its runtime dependencies.
- Created custom AbstractUser and initial migrations before migrating. Minimum schema: User, Question with rubric JSON, Misconception, Attempt and Evaluation. A one-to-one parent relationship links follow-ups; a separate assessment-session table is unnecessary for this slice.
- Seed command creates version-1 content idempotently without overwriting historical content or creating accounts.
- Explicit complete-response matching supports canonical incorrect reasoning, sound reasoning and a correct follow-up. Normalization handles case, whitespace and trailing sentence punctuation. Unsupported explanations remain ungradable; there is no keyword-based inference or model-accuracy claim.
- Separate answer and reasoning labels; exact evidence quoted from submitted explanation. Input is persisted before evaluation. Exceptions retain input and expose a POST retry. Successful evaluation is not overwritten.
- Signed user/question/parent-bound form tokens plus a database-unique nonce prevent duplicate original attempts. One-to-one parent prevents multiple follow-ups. New practice forms intentionally allow a new attempt.
- Ownership is checked for results, follow-ups, retry and history. Django authentication, password validation, CSRF and template escaping remain enabled. No public deployment; development settings and remaining production hardening are documented.
- Added responsive server-rendered pages and optional Python/Selenium browser checks. Selenium is a test-only extra; no frontend JavaScript or Node.js dependency was added.

### Actual verification results

Executed on 16 December 2026:

| Command/check | Actual result |
|---|---|
| `manage.py makemigrations accounts learning` | Generated both initial migrations; custom user included in accounts 0001 |
| `manage.py migrate` | All migrations applied successfully to local SQLite |
| `manage.py seed_demo` | Created two questions and one misconception; repeatability also tested |
| `manage.py check` | No issues, 0 silenced |
| `manage.py makemigrations --check --dry-run` | No changes detected |
| `manage.py test --verbosity 2` | 14 tests passed, 2.912 seconds |
| `manage.py test learning.browser_checks --verbosity 2` | 1 browser test passed, 16.642 seconds, covering both viewport sizes |

Django tests verified canonical labels and exact quote; sound labels; unsupported/negated text handling; independent labels; follow-up and history persistence; immutable repeat POST; cross-user denial on result/follow-up/retry and token reuse; anonymous denial; repeatable seeding; input present before simulated evaluator failure and successful retry; field validation and token tampering; HTML escaping; signup/login/POST logout; CSRF rejection.

Real headless Chrome exercised signup → login → practice → correct/incorrect result → correct follow-up → two-entry history → logout at 1280×1000 and 390×844. Result and history had no horizontal overflow. Screenshots saved to ignored artifacts/; desktop practice and mobile result screenshots visually inspected. Two development-server broken-pipe messages occurred during browser navigation; the complete test passed. This is viewport emulation, not physical-device testing.

README includes exact environment, migration, seed, run, test and demo instructions. No blockers remain for this local phase. No live AI accuracy, concurrency load, production deployment or learning-gain claims were tested or established.

## Entry 003 — 2026-12-16 — Phase 3 Gemini evaluation and prompt pilot

### User prompt

Original wording, with transport escaping and whitespace normalized:

> Begin Phase 3 of ConceptLens. Inspect the Phase 2 implementation and run its tests first. Then add live Gemini evaluation to the existing Django assessment flow.
>
> Keep the current Django templates and simple UI. Keep the deterministic demo working without an API key. Clearly label results as “Live Gemini” or “Offline demo.”
>
> 1. Create two versioned evaluation prompts in ai/prompts/:
> - V1 uses the question, rubric, and clear definitions for answer and reasoning labels.
> - V2 adds reviewed examples of correct answers with incorrect reasoning and concise but valid explanations. Keep the model, rubric, output schema, and settings identical so you can measure the effect of adding examples.
>
> 2. Return separate answer and reasoning labels, a misconception ID where supported, an exact quote from the student's explanation, and short feedback. Validate the response in Python. Reject quotes that do not appear in the explanation and misconception IDs outside the rubric. Calculate the “correct answer, wrong reasoning” flag in Python.
>
> 3. Continue using the existing reviewed follow-up questions. If Gemini times out or returns invalid output, preserve the student's submission and show a retry option. A failed live request must never appear as a successful demo or live result.
>
> 4. Add a Django management command to compare V1 and V2 on the same small, labeled development set. Include the 95% example, sound reasoning, ambiguous reasoning, and a correct answer with a different misconception. Keep the few-shot examples separate from the comparison cases. Report case count, answer and reasoning accuracy separately, schema failures, latency, and at least one failure case if observed. Treat this as a pilot, and keep the held-out test set untouched.
>
> 5. Read the Gemini key and model ID from environment variables. If credentials or an approved call budget are unavailable, verify the integration with mocked responses and mark the live comparison as pending. Add tests for valid output, invented evidence, timeouts, and preserved submissions.
>
> Run the tests and update the README and PROMPT_HISTORY.md with the exact commands, prompt changes, and actual results. Keep FAISS and the Prompt Lab UI for the next phase. Start implementing now.

### Decisions and implementation

- Inspected Phase 2 models, services, forms/view flow, templates, seed, tests, README and previous history. Ran all 14 Phase 2 tests before changing implementation: passed in 1.917 seconds.
- Default remains Offline demo. Live mode is explicit via environment configuration. Captured mode, model ID and prompt version in signed forms and persisted them on attempts; old attempts migrate to offline. Retrying a live failure cannot silently select the demo, even after server configuration changes.
- Added V1 and V2 prompt text files. V2 contains the exact V1 instructions followed only by two example records. Examples cover a correct answer with wrong reasoning on a training/validation question and a concise valid explanation on a test-set question. No comparison cases are included in the prompt examples.
- Added versioned live rubrics independent of Phase 2 exact-match fixtures, avoiding benchmark answer leakage via the old rubric's reasoning_examples. Both prompt variants receive the same live rubric, model, schema and generation configuration: temperature 0, one candidate, maxOutputTokens 2048.
- Added direct Gemini generateContent REST integration through httpx and Python/Pydantic validation. Official structured-output and generateContent references were checked. Model ID is configurable, not guessed; live compatibility remains unverified until credentials and an approved budget are provided.
- Validation rejects malformed/extra fields, invalid labels, invented case-sensitive quotes, out-of-rubric misconception IDs, missing evidence and inconsistent misconception/label pairs. The correct-answer/wrong-reasoning flag is a Python property. Contract validation cannot establish factual correctness of a judgment.
- Preserved the reviewed follow-up and counterexample. Live failures save no Evaluation row, retain the submission, and expose POST retry. Added an atomic processing claim to reduce duplicate live calls; interrupted claims expire after two minutes. HTTP timeout is 25 seconds with a 30-second overall asynchronous deadline; there are no automatic retries or fallback evaluations.
- Added a database-wide cumulative call reservation counter shared by assessment and comparison calls. Default cap is zero. It counts failed requests too and is not a monetary budget. Logs omit provider response bodies and request headers.
- Migration 0002 adds evaluator configuration, processing/failure state, successful-result provenance and the call budget. Successful provenance stores prompt/rubric/schema hashes, model and returned model version, settings, usage and latency. A new idempotent seed_live command adds the second misconception without changing historical demo content.
- Added six project-authored labeled development cases. Pilot command alternates prompt order, uses all six cases for each accuracy denominator, counts schema/semantic and request failures, reports mean/median latency and includes an observed failure record when present. No held-out files were read or edited; these single-author labels are not independently validated.
- Kept templates and navigation simple. Result/history badges identify Live Gemini versus Offline demo, including failed live attempts. Live submission explains that text goes to Google. FAISS and Prompt Lab UI remain deferred.

### Exact commands and actual results

| Command/check | Result |
|---|---|
| `.venv/Scripts/python.exe manage.py test --verbosity 1` before implementation | 14 tests passed, 1.917 s |
| `uv pip install --python .venv/Scripts/python.exe pydantic httpx` | Installed Pydantic 2.14.4 and httpx 0.29.0; pinned direct dependencies in requirements.txt |
| `.venv/Scripts/python.exe manage.py makemigrations learning` | Created learning migration 0002 |
| `.venv/Scripts/python.exe manage.py migrate` | Applied 0002 successfully, preserving existing data |
| `.venv/Scripts/python.exe manage.py seed_live` | Existing demo content preserved; live misconception IDs seeded |
| Initial expanded test run | 26 tests ran, one failed: stale global offline banner appeared on a live result. Fixed banner and added three more checks |
| `.venv/Scripts/python.exe manage.py test --verbosity 1` final implementation run | 29 tests passed, 3.909 s; no provider calls |
| `.venv/Scripts/python.exe manage.py check` | No issues, 0 silenced |
| `.venv/Scripts/python.exe manage.py makemigrations --check --dry-run` | No changes detected |
| `.venv/Scripts/python.exe manage.py compare_prompts --output docs/PHASE3_PILOT_REPORT.json` | Pending report: 6 cases, 12 planned calls, no measured results |
| `.venv/Scripts/python.exe manage.py test learning.browser_checks --verbosity 1` | 1 Chrome test passed at desktop/mobile viewports, 12.528 s |

Only environment presence was inspected: GEMINI_API_KEY, GEMINI_MODEL and CONCEPTLENS_LIVE_CALL_BUDGET were all absent. No keys were printed and no real Gemini request was made. The live comparison is **pending**, not successful or failed. There are no actual Gemini accuracies, latencies or model failure cases to report.

Mock tests verify successful live output and provenance, invented evidence rejection, invalid IDs and labels, concise/ambiguous output acceptance, a second misconception, timeout and preserved submission, original mode/model on retry, duplicate submission, missing credentials/budget and exhausted budget, blocked/truncated responses, HTTP request headers/URL and HTTP 429 propagation, reviewed live follow-up, equal experiment payload settings, disjoint few-shot responses, no-call pending reports, and comparison metric accounting. An intentionally invalid mocked pilot case is counted and surfaced as a failure; this is test evidence only, not a live model result.

The offline Chrome journey still passed signup/login, canonical result, follow-up and history at 1280×1000 and 390×844. Two development-server broken-pipe messages occurred during navigation, without test failure. No live-mode browser call was attempted.

README and .env.example contain exact offline/live configuration, migration, seed, comparison and test commands. Remaining external blocker: real Gemini verification and V1/V2 measurement require a configured available model/key and an explicitly approved call cap. Local implementation and mocked verification are complete. No claim that V2 outperforms V1 is made.

## Entry 004 — 2026-12-16 — Phase 4 local retrieval and controlled RAG pilot

### User prompt

Original wording, with transport escapes and whitespace normalized:

> Begin Phase 4 of ConceptLens. Inspect the existing Django assessment flow, Gemini evaluator, prompt versions, and Phase 3 test results. Run the existing tests and fix any regression in that flow before adding retrieval.
>
> 1. Build a small knowledge base with original, cited explanations of accuracy, class imbalance, precision, recall, overfitting, and generalization. Give each passage a stable ID, topic, source URL, and version. Keep benchmark answers and labels out of the corpus.
>
> 2. Add a Python management command that builds a local FAISS index using Sentence Transformers on CPU. Retrieve relevant passages for the assessment question. Verify that the 95% accuracy example retrieves the class-imbalance and recall explanations.
>
> 3. Add a RAG version of the existing Gemini prompt. Keep the rubric, model settings, output schema, and examples identical to the baseline. The only experimental change should be the addition of retrieved passages and their citation IDs. Validate citation IDs against the retrieved set in Python. If retrieval is unavailable, use the existing evaluator and label the fallback accurately.
>
> 4. In the existing Django result page, add a small “Sources used” section with clickable links for passages cited in the feedback. Keep the UI simple and the offline demo runnable without Gemini or an embedding model download.
>
> 5. Compare the baseline and RAG versions on the same labeled development cases. Report separate answer and reasoning accuracy, correct-answer/wrong-reasoning precision and recall with case counts, retrieval Recall@K where relevance labels exist, and latency. Include one case where retrieval helped, made no difference, or introduced an error, based on what actually happened. Keep the held-out set untouched for the final evaluation.
>
> Test retrieval, citation validation, fallback, and the full 95% accuracy flow. If live Gemini access is unavailable, run the local retrieval tests and mark the live comparison as pending. Update the README and PROMPT_HISTORY.md with the actual test results and any limitations. Start implementing now.

The same Phase 4 prompt was repeated while final verification/documentation was in progress. It introduced no scope change; continued the existing implementation rather than restarting or duplicating work.

### Inspection and decisions

- Inspected the existing Django views/models/services, Gemini adapter and validation, V1/V2 prompts, six development cases, comparison command, tests and Phase 3 report/history. All 29 pre-existing tests passed before retrieval changes (4.927 seconds). No baseline regression needed repair.
- Created knowledge/passages.json with six original summaries and stable version-specific IDs, topics, versions and source URLs. Consulted scikit-learn's evaluation guide and Google's classification/overfitting explanations. Source references support definitions; these project-authored summaries are not independently reviewed. Corpus contains no student examples, benchmark answers/labels, prompt examples or 95/5 worked answer. Development relevance judgments are a separate file, never indexed.
- Added optional requirements-retrieval.txt. Base requirements remain sufficient for Offline demo. Installed Sentence Transformers 6.3.0, FAISS CPU 1.16.1, NumPy 2.5.5 and their CPU runtime dependencies locally. Downloads occur only during an explicitly requested build; runtime loads the saved model with local_files_only=True.
- Added build_knowledge_index using all-MiniLM-L6-v2 on CPU and normalized float32 vectors in FAISS IndexFlatIP. Six short passages are six chunks. Build checks tokenizer limits, records model revision, corpus/index/model hashes and 384-dimensional vector metadata, then atomically switches a pointer. Builds live in ignored var/knowledge_index. No vector database/server or frontend changes were needed.
- Initial question-only retrieval missed class imbalance in the top four. Preserved that measurement, then added the documented accuracy-topics-v1 query expansion: questions containing “accuracy” append four curriculum terms (accuracy, class imbalance, precision, recall). It uses no student answers or gold labels. This is explicit development-set tuning, not held-out evidence.
- Kept Phase 3 V1/V2 files and Judgment schema unchanged. Added a controlled V2-derived pair, v2-baseline and v2-rag, sharing identical prompt text, examples, rubric, model settings and CitedJudgment schema. Both add the same citation contract and empty citation lists to examples. The only between-arm difference is the retrieved_passages array: empty in baseline and populated in RAG. Their identical prompt hashes are recorded in the report.
- Citation validation rejects unprovided IDs, duplicate IDs and mismatches between feedback markers and cited_passage_ids. Source links come from validated corpus metadata, not model-generated URLs. Successful evaluations save retrieved snapshots, cited snapshots, query, index/model provenance and retrieval timing in the existing Evaluation.provenance field. No new migration is required.
- The result page adds a small Sources used section for cited passages only, with links and an expandable saved explanation. The product falls back to Live Gemini baseline when local retrieval is unavailable and labels it explicitly. A malformed Gemini citation or provider failure does not trigger a successful fallback; the original input remains saved and retryable. Offline mode never calls retrieval even when the configured prompt is v2-rag.
- Added compare_rag over the unchanged six development cases. Both arms use the same inputs/settings and alternate order. Report includes separate accuracies, TP/FP/FN and positive support for correct-answer/wrong-reasoning precision/recall, all-case failure denominators, latency, retrieval Recall@4 and a paired observation only if results exist. Experimental retrieval failure remains a failed RAG case rather than secretly evaluating baseline.
- No held-out dataset was loaded, edited, used for query tuning or evaluated. No real Gemini calls were made: key, model ID and approved call-budget variables were absent. The live comparison remains pending; no model improvement/error observation is invented.

### Actual commands and results

| Command/check | Actual result |
|---|---|
| `.venv/Scripts/python.exe manage.py test --verbosity 1` before changes | 29 tests passed in 4.927 s |
| `uv pip install --python .venv/Scripts/python.exe sentence-transformers faiss-cpu` | Optional retrieval dependencies installed successfully; versions captured in requirements-retrieval.txt |
| `.venv/Scripts/python.exe manage.py build_knowledge_index --download-model` | Built six-passage, 384-dimensional CPU index; resolved model revision 1110a243fdf4706b3f48f1d95db1a4f5529b4d41 |
| `.venv/Scripts/python.exe manage.py check_retrieval --output docs/PHASE4_RETRIEVAL_REPORT.json` initial run | Question-only query: macro Recall@4 0.875, 5/6 relevance hits; accuracy query missed imbalance (1/2 hits). Preserved as PHASE4_RETRIEVAL_INITIAL_REPORT.json |
| `.venv/Scripts/python.exe manage.py test learning.retrieval_checks --verbosity 1` initial run | 2 of 4 failed: accuracy query missed imbalance, and the full-flow mocked citation to that non-retrieved passage was correctly rejected |
| Same retrieval measurement after documented topic expansion | Macro Recall@4 1.0, 6/6 relevance hits across four development queries; accuracy question retrieves recall, imbalance, accuracy and overfitting |
| `.venv/Scripts/python.exe manage.py test learning.retrieval_checks --verbosity 1` final run | All 4 tests passed in 13.477 s; real CPU embeddings/FAISS, Gemini mocked in the full-flow test |
| `.venv/Scripts/python.exe manage.py test --verbosity 1` final standard run | All 40 tests passed in 4.902 s |
| `uv venv --python 3.12 var/offline-check-env` then `uv pip install --python var/offline-check-env/Scripts/python.exe -r requirements.txt` | Created a separate base-only environment without Sentence Transformers, FAISS, Torch or NumPy |
| `var/offline-check-env/Scripts/python.exe manage.py test --verbosity 1` | All 40 standard tests passed in 6.694 s without embedding libraries |
| `.venv/Scripts/python.exe manage.py check` | No issues, 0 silenced |
| `.venv/Scripts/python.exe manage.py makemigrations --check --dry-run` | No changes detected |
| `.venv/Scripts/python.exe manage.py compare_rag --output docs/PHASE4_RAG_PILOT_REPORT.json` | Local retrieval measured; live comparison pending, six cases/twelve planned calls, no model results or paired observation |
| `.venv/Scripts/python.exe manage.py test learning.browser_checks --verbosity 1` | 1 Chrome journey test passed at desktop/mobile widths in 11.789 s; two harmless development-server broken-pipe messages during navigation |

The 40 standard tests include the original 29 plus corpus separation, metadata, missing-index behavior, citation validation, metric denominators, full mocked RAG follow-up/history/ownership flow, accurate retrieval fallback, invalid-citation persistence, offline mode without retrieval, experiment payload equality, pending reports and paired comparison accounting. The four optional real-index tests verify both required passages, development relevance queries, stale corpus rejection, and the complete 95% Django flow with real retrieval plus mocked Gemini.

The revised local retrieval report measured 18,004.79 ms for the first query including cold imports/model loading; subsequent queries took 14.37, 17.33 and 16.48 ms. These are four observations on this machine, not production latency guarantees. The initial model download completed despite Windows cache warnings about symlinks and unauthenticated public download rate limits; no administrator permissions or Hugging Face token were needed.

### Findings and remaining limits

The observed local retrieval improvement is specific and reproducible: class imbalance was missing from the initial top four and appears after the disclosed development query expansion, alongside recall. This does **not** establish that retrieval improved Gemini's labels or feedback. Live answer/reasoning accuracy, correct-answer/wrong-reasoning precision/recall and a live helped/no-difference/error example remain unavailable. The pending report has empty model results and a null observation rather than fabricated metrics.

Four queries over six passages with top-K=4 are a small smoke check, with substantial corpus coverage and single-author relevance labels. Citation validation guarantees membership/format only, not factual entailment. Cold CPU loading is appreciable. The existing budget and configuration are still required before an actual twelve-call comparison. Prompt Lab UI and broader retrieval evaluation remain deferred.

## Entry 005 — 2026-12-16 — Phase 5 student progress and isolated recruiter demo

### User prompt

Original wording, with transport escapes and whitespace normalized:

> Begin Phase 5 of ConceptLens. Inspect the Phase 4 completion report and run the existing tests. Verify the 95% accuracy assessment, its citations when available, and the offline demo before extending the app.
>
> Build a simple student progress page using Django templates and the existing database.
>
> 1. After a misconception is detected, show one reviewed follow-up that tests the same concept in a different scenario. Reuse the existing follow-up flow and question mappings where possible.
>
> 2. Show the initial answer and follow-up side by side, with separate judgments for answer correctness and reasoning. Use plain statuses such as “Needs practice,” “Showed understanding on the follow-up,” and “Insufficient evidence.” A single correct follow-up should never count as mastery. Failed evaluations should leave the previous progress status intact.
>
> 3. Add a small dashboard with recent attempts, concepts that need practice, and one recommended next action. Link each status to the attempt that supports it. Calculate everything from saved records. Keep the UI simple and use a table for concept progress.
>
> 4. Add an isolated, clearly labeled offline recruiter demo. Verify that a visitor can complete the 95% accuracy example, answer the follow-up, and see the progress update without signing up or configuring Gemini. Reuse the existing demo if available. Demo attempts must stay separate from real student history.
>
> Test the full journey, repeated submissions, ambiguous follow-ups, evaluator failures, and access to another student's records. Check the main pages on mobile if a browser is available. Update README.md and PROMPT_HISTORY.md with what changed, the test commands, and the actual results. Leave the held-out benchmark untouched for the next phase.

### Baseline inspection

Read Phase 4 completion/history and inspected models, views, evaluator, question seed/mappings and browser tests. Before extending the app, all 40 existing standard tests passed (2.877 seconds), covering canonical judgment, offline behavior, validation and owner isolation. All four real-index tests passed (36.166 seconds), including the 95% example retrieving imbalance/recall and saved citations in the full flow with mocked Gemini. No baseline regression was found. No real Gemini request was made.

### Decisions and delivered behavior

- Added Concept and DemoSession models and migration 0003. Questions can reference a concept; attempts must have exactly one owner: a student or a demo session. Prior attempts remain owned by their original students. No progress score/cache table was added.
- Added repeatable seed_progress. It runs existing seeds, adds the broad concept “Accuracy, recall and generalization,” then creates accuracy-v2 with the same initial question/rubric and a factory-recall-v1 follow-up. Original question text, rubrics and follow-up links remain unchanged. Older questions receive only concept metadata so saved history can appear in the table.
- The new reviewed scenario uses 180 normal and 20 faulty items, with all items predicted normal. It tests zero faulty-class recall, majority-class accuracy and the claim that accuracy proves overfitting. The supported offline explanation states that all 20 faults are missed and that unseen-data evidence is needed. Added a corresponding live rubric; older experiment question rubrics and cases remain unchanged.
- Reused the existing one-follow-up relationship, submission tokens, evaluator boundary, failure persistence and retry action. New practice prefers accuracy-v2 after seeding; older attempts continue to use their original mapped follow-up.
- Added progress.py to calculate evidence from owner-scoped saved evaluations in submission order. An explicit incorrect label yields Needs practice. Both labels correct on a follow-up yield Showed understanding on the follow-up. A sound initial answer alone or only ambiguous evidence yields Insufficient evidence. Failed/pending evaluations and later ambiguous responses never erase stronger prior evidence. A later explicit error can return a concept to Needs practice.
- Initial/follow-up pairs show their own status and separate answer/reasoning labels, side by side on desktop and stacked on mobile. Concept rows link to the supporting saved result. Empty/failed-only histories state that no evaluated evidence exists rather than inventing support. No mastery score, percentage, or durable-learning claim is presented.
- Added /dashboard/ with five recent attempts, concepts needing practice, a concept table and one next action. It prioritizes a saved attempt needing retry, then an unfinished reviewed follow-up, otherwise new practice. /progress/ shows the concept table and response comparisons. Both require authentication and query only the current student's records.
- Added /demo/ and /demo/* routes using the same question/result/history/progress helpers. Starting a demo creates a random server-side DemoSession referenced by Django's browser session, not a user account. Demo attempts have student=NULL and their own demo-session owner. The service refuses non-offline evaluation for demo records, regardless of the configured evaluator/prompt. No Gemini or retrieval call occurs.
- The recruiter initial response is visibly prefilled and labeled as a deterministic sample; the visitor submits it and answers the reviewed follow-up. Copyable examples remain available. A logged-in visitor's demo work is still separate from student history. Reset deletes only that visitor's demo session/attempts. Signed tokens are bound to the owner scope, so cross-student, cross-demo and post-reset replay are rejected. Demo sessions are limited to 20 attempts before reset; this is not a production rate limiter.
- Kept server-rendered HTML/CSS, added no JavaScript/frontend server and no new dependency. Existing source links remain on result pages and are reachable from progress evidence links. The held-out benchmark was not read, changed, tuned against or evaluated.

### Commands and actual results

| Command/check | Actual result |
|---|---|
| `.venv/Scripts/python.exe manage.py test --verbosity 1` before changes | 40 tests passed in 2.877 s |
| `.venv/Scripts/python.exe manage.py test learning.retrieval_checks --verbosity 1` before extension | 4 tests passed in 36.166 s, including citations with mocked Gemini |
| `.venv/Scripts/python.exe manage.py makemigrations learning` | Created migration 0003 for concepts and isolated demo ownership |
| `.venv/Scripts/python.exe manage.py migrate` | Applied migration 0003 successfully to local SQLite |
| `.venv/Scripts/python.exe manage.py seed_progress` | Seeded new concept/question versions; preserved existing content and attempts |
| `.venv/Scripts/python.exe manage.py test --verbosity 1` after implementation | 51 tests passed in 7.887 s |
| `var/offline-check-env/Scripts/python.exe manage.py test learning.test_progress --verbosity 1` | All 11 progress/demo tests passed in 0.748 s in the base-only environment, without embedding libraries |
| `.venv/Scripts/python.exe manage.py test learning.retrieval_checks --verbosity 1` after implementation | All 4 tests passed in 17.005 s |
| `.venv/Scripts/python.exe manage.py test learning.browser_checks --verbosity 1` | Both browser tests passed in 19.960 s |
| `.venv/Scripts/python.exe manage.py check` | No issues, 0 silenced |
| `.venv/Scripts/python.exe manage.py makemigrations --check --dry-run` | No changes detected |

The 11 new standard tests cover: complete student progress; different reviewed scenario; ambiguous and incorrect follow-ups; failed follow-up and successful retry; failed later attempt preserving prior status; no-evidence state; repeat original/follow-up submissions including multiple tabs; student record isolation; guest demo completion without accounts/APIs; cross-demo and student/demo URL/token denial; reset without student data deletion; repeatable seeding; and the exactly-one-owner database constraint. Existing 40 tests still pass.

The original Chrome journey still passes desktop and mobile. The new browser journey completes the recruiter initial/follow-up/progress update at 390×844, checks dashboard/progress for horizontal overflow, captures a desktop comparison at 1280×1000, and signs in normally to verify that student dashboard/progress remain empty and separate from demo attempts. Screenshots in ignored artifacts/ were visually inspected for mobile and desktop progress. Four development-server broken-pipe messages occurred during browser navigation; both tests completed successfully. These are browser viewport checks, not physical-device testing.

### Limitations and next phase

The status is evidence from a small question family, not a validated measure of mastery or lasting learning. The initial/follow-up content and rubric are project-authored rather than independently evaluated. Offline grading only recognizes the reviewed examples; valid unsupported paraphrases remain ungradable and do not erase prior evidence.

Demo records persist in local SQLite until reset; losing browser cookies removes access but does not automatically delete old records. Retention cleanup and deployment-grade rate limiting are deferred before public hosting. The app is still a local demonstration. Live Gemini availability/quality and the held-out benchmark remain untested in this phase. README contains the updated seed/start commands and both student and recruiter walkthroughs. No blocker remains for the local Phase 5 journey.


## Phase 6 ? 2026-12-17

### User instruction (formatting normalized; repeated request retained here once)

Begin Phase 6 of ConceptLens. Inspect the Phase 5 completion report, run the existing Django tests, and verify the offline recruiter flow. Fix any regressions before adding the evaluation page.

Reuse the existing evaluation command, prompt versions, and RAG pipeline. Keep the Prompt Lab as one simple, server-rendered Django page.

1. Audit the benchmark split by question family. Keep related questions, paraphrases, and few-shot examples out of the held-out test set. Verify that the retrieval corpus contains no benchmark responses or labels. Record the dataset size, label provenance, and whether a second reviewer checked the labels.
2. Use development or validation results to select the final prompt. Freeze the selected prompt, baseline, model settings, dataset version, and retrieval index before testing. Compare the baseline and selected configuration on the same held-out cases. If the final configuration changes both examples and retrieval, describe the result as a comparison of complete configurations. Attribute a gain to RAG only when the two configurations differ solely in retrieved context.
3. Report answer and reasoning macro F1 separately. For ?correct answer, wrong reasoning,? show precision, recall, and the underlying counts. Include failed requests, abstentions, schema failures, latency, and a sample failure with expected versus actual output. Explain the limitations of a small synthetic benchmark in plain English.
4. Build a read-only, staff-only Prompt Lab using Django templates. Show one comparison table, one example where the configurations differ or fail, and a short explanation of the prompt changes. Keep the public recruiter demo isolated. If it shows benchmark results, use a read-only summary with synthetic examples.
5. Run live experiments only when Gemini credentials and an approved call budget are available. Otherwise, test the runner and results page with labeled fixtures and show ?Live evaluation pending.? Keep fixture metrics visibly separate from real benchmark results.

Verify permissions, reproducible run metadata, metric calculations, and the full demo flow. Update README.md and PROMPT_HISTORY.md with the exact commands, actual results, and limitations. Add a three-minute demo script that starts with the student assessment and ends with the Prompt Lab. Start implementing now.

### Decisions and actual completion

Inspected Phase 5 records and implementation. Before changes, 51 Django tests passed in 4.132s and both browser checks passed in 15.963s; no baseline regression was found. Added a staff-only read-only `/lab/`, persisted BenchmarkRun/FrozenComparison records and migration 0004, audited family registry, runner fixtures, freeze gates and shared macro-F1 metrics. Reused compare_rag, existing V2 prompt pair, schema validation and retrieval. No public benchmark page or Prompt Lab editing controls were introduced.

Prior phases had reserved but not created a held-out file. Added nine new synthetic cases in three separate families; the existing six development cases, two few-shot examples and six knowledge passages remain separate. Label provenance is the coding assistant, with no second reviewer. Audit uses explicit family assignments and textual checks; independent semantic review remains a limitation. The corpus contains no detected benchmark explanations or label fields. The benchmark does not establish classroom validity.

Real development scores select by mean answer/reasoning macro F1, ties baseline. Selection/freeze cannot use fixtures; held-out tests require frozen hashes and stable provider revision. Runtime drift interrupts testing. Duplicate exposure/selection guards prevent casual reuse of an exposed held-out version. Unit tests use mocked provider responses in temporary databases; they are not real held-out experiments. No live key/model/budget was available; no live calls or real selection/freeze occurred. Live evaluation remains pending.

### Commands and observed results

- `.venv/Scripts/python.exe manage.py migrate`: applied migration 0004.
- `.venv/Scripts/python.exe manage.py compare_rag --audit --output docs/PHASE6_DATASET_AUDIT.json`: passed.
- `.venv/Scripts/python.exe manage.py compare_rag --benchmark development --fixture --output docs/PHASE6_FIXTURE_REPORT.json`: completed six cases per arm using authored fixtures, no Gemini/retrieval calls.
- `.venv/Scripts/python.exe manage.py compare_rag --benchmark development --output docs/PHASE6_LIVE_PENDING_REPORT.json`: pending; no real metrics.
- `.venv/Scripts/python.exe manage.py test --verbosity 1`: final 65 tests passed in 6.733s (earlier expanded run also passed).
- `.venv/Scripts/python.exe manage.py test learning.browser_checks --verbosity 1`: 3 passed in 18.304s. Includes desktop/mobile original assessment, isolated recruiter follow-up/progress and staff Lab. Harmless development-server broken-pipe messages occurred.
- `.venv/Scripts/python.exe manage.py check`: no issues.
- `.venv/Scripts/python.exe manage.py makemigrations --check --dry-run`: no changes.

Tests cover label metrics, evidence validation, failures, ownership, repeated submissions, demo isolation, permission denial, fixture separation, freeze tampering, configuration/provider drift and mocked runner behavior. Browser screenshots include artifacts/prompt-lab-mobile.png and prompt-lab-desktop.png.

Fixture-only macro F1: baseline answer 0.619048, reasoning 0.285714; candidate answer 0.629630, reasoning 0.822222. Binary baseline TP/FP/FN/TN 2/1/0/3 (precision 2/3, recall 1); candidate 1/1/1/3 (precision/recall 0.5). Baseline has two deliberately injected failures, including one schema failure; candidate has zero failures and answer/reasoning abstentions 1/2. These are test data, not measured model quality. Fixture latency measures local execution only. The canonical fixture deliberately makes the candidate miss the misconception to demonstrate a visible failure.

README now documents setup, audit, fixtures, pending runs, future authorized selection/freeze/test commands and metric conventions. docs/THREE_MINUTE_DEMO.md starts with the offline student journey and ends at the staff Lab. Live performance, independent label review and larger representative evaluation remain pending; no RAG improvement is claimed.


## Phase 7 ? verification and interview preparation

User requested independent clean setup, full offline recruiter journey including reopening both history records, staff-only fixture Lab, production settings and deployment checks, PostgreSQL smoke testing if available, exact interview inputs/commands, and no publication. Keep Gemini pending and synthetic labels explicitly unreviewed.

Decisions: separate production settings, optional pinned production dependencies, environment-selectable SQLite path to preserve existing data, extended browser History assertions. Updated README and demo script.

# Phase 7 independent verification — 2026-12-17

Created `.venv-phase7` with Python 3.12.12 and installed requirements.txt plus requirements-browser.txt. Set CONCEPTLENS_SQLITE_PATH to C:/ATRISI/artifacts/phase7-clean.sqlite3 to preserve the existing database. All migrations and seed_progress succeeded on this new database.

Actual commands used (each manage.py command used `.venv-phase7/Scripts/python.exe`):

- `uv venv --python 3.12 .venv-phase7`
- `uv pip install --python .venv-phase7/Scripts/python.exe -r requirements.txt -r requirements-browser.txt`
- `manage.py migrate` and `manage.py seed_progress`: succeeded.
- `manage.py test --verbosity 1`: 65 passed in 9.498 seconds.
- `manage.py test learning.browser_checks --verbosity 1`: 3 passed in 27.383 seconds.
- `manage.py check`: no issues.
- `manage.py makemigrations --check --dry-run`: no changes.
- `manage.py compare_rag --benchmark development --fixture --output artifacts/phase7-fixtures.json`: completed without Gemini.
- `manage.py runserver 127.0.0.1:8007 --noreload`: started; GET /demo/ returned HTTP 200.

Browser tests cover desktop/mobile assessments, separate judgments, follow-up, progress, staff login and fixture Lab. Extended the recruiter check to reopen BOTH attempts through History and assert Correct/Incorrect then Correct/Correct. Unit tests verify anonymous redirect, student denial, staff access, POST rejection and owner isolation. Browser logs included harmless broken pipes. These checks verify software behavior, not model quality.

Added separate production settings and installed psycopg 3.3.10 and waitress 3.0.2. With a temporary generated secret and check-only database variables, production `check --deploy` reported only security.W005 and W021: subdomain HSTS and preload intentionally await domain policy. Production collectstatic copied one CSS file. No PostgreSQL executable, Docker command or PostgreSQL Windows service was available. PostgreSQL migrations, hosting, proxy/TLS and production static delivery remain unverified. Nothing was published. Optional embedding-index tests were not rerun in this clean base environment.

Live Gemini evaluation remains pending. Synthetic labels have not been independently reviewed. Fixture results are authored examples, not measured model improvement.


## Provider change ? 2026-12-17

User: ?i want it to run fully?, followed by ?can you change the gemini to groq?.

Changed the default live provider to Groq, preserving offline demo and historical Gemini attempts. Added Groq REST adapter, shared provider routing for assessments and comparisons, provider field migration 0005, accurate UI labels, provider-aware benchmark snapshots and secure environment setup instructions. JSON object output is validated in Python; no unsupported strict-schema guarantee is claimed. Call budgets remain cumulative and explicit. Five Groq-specific mocked tests added; all 70 Django tests passed in 5.302s, system checks passed, migration drift check found no changes. Live Groq remains pending key, model and approved limit. No secrets were printed or stored. Historical Gemini reports remain unchanged; synthetic labels are not independently reviewed. API documentation consulted: https://console.groq.com/docs/openai and https://console.groq.com/docs/structured-outputs.


## Groq model selection ? 2026-12-17

User: "i want to use groq openai/gpt-oss-120b model". Set this model as the settings default and in .env.example and README. Verified Groq model documentation lists JSON-object support. Updated mocked transport tests to use the exact model ID; all five Groq tests passed in 0.128s and Django system checks passed. No live request made; explicit call budget remains pending. Removed a key from the shareable example file and advised rotation; no secret is recorded here. Environment variables override the default; .env.example is not loaded automatically.


## Approved Groq smoke check

User answered ?yes? to permission for up to 10 Groq calls. Used exactly 10 reserved calls in isolated var/groq-verification.sqlite3, with synthetic student inputs; no held-out cases were used. Key found in example configuration was moved to ignored .env without repeating it. Added run_local.py to load private environment configuration for local startup.

Initial three calls failed validation. Diagnostic calls: one HTTP error (status not captured), one feedback_citation_mismatch. Added explicit separate bracket markers to Groq system instructions; prompt hashes include the final instructions and schema. Subsequent canonical response Correct/Incorrect had validated imbalance/overfitting citations. Uncertain response incorrectly received Incorrect/Incorrect; sound reasoning still failed validation. First follow-up call failed at request layer; last approved retry succeeded Correct/Correct. Saved full observed outcomes in docs/GROQ_LIVE_SMOKE_REPORT.json. History/progress returned 200; repeated initial submissions created no duplicates. 70 Django tests passed after the instruction change; system checks passed. No model-improvement claim, independently reviewed labels or final benchmark result exists. Private local call budget set to zero after exhausting authorization; further live use needs a new allowance. Synthetic verification records are isolated from student history.


User: "now what is causing problem and fix that whatever it is".


## Groq reliability changes after smoke testing

The observed citation mismatch was a cross-field consistency failure, not an offline-demo problem. Switched the selected GPT-OSS model from JSON-object mode to strict JSON-schema output. Python still rejects invented quotes, unknown IDs and mismatched feedback citations; strict schema alone cannot guarantee these semantic properties. Added explicit instructions distinguishing uncertainty from an incorrect conceptual assertion, without hardcoding student grades. The selected model supports strict structured output according to https://console.groq.com/docs/structured-outputs.

HTTP failures now distinguish rate limits, credential/access rejection, provider server errors and other rejected requests. Logs retain HTTP status or a validation category without provider response bodies or secrets; result pages explain actionable categories. There are no automatic paid retries. Earlier request statuses were not captured, so their precise causes remain unknown.

Verification: 72 tests passed in 5.886 seconds and system checks passed. New tests cover 429 handling, preserved submissions, no hidden retries, and citation validation despite strict output. No new live calls were made: the previous ten-call allowance is exhausted. These changes address likely causes but their effect on real model grading remains unverified. Full live reliability and uncertain-response correctness must not be claimed until another authorized smoke check succeeds. Historical results are retained, and changed request settings invalidate old benchmark snapshots.


## Live retest after reliability changes

User approved up to five additional Groq calls. Used exactly five, bringing isolated verification database usage to 15 total. Strict-schema canonical response matched Correct/Incorrect with a valid source and exact quote; sound reasoning matched Correct/Correct with class-imbalance and recall citations; uncertainty matched Ungradable/Ungradable. Follow-up initially returned HTTP 429 (confirmed provider rate limit), then returned Correct/Correct after a one-minute wait. The final retry was saved as an isolated synthetic verification attempt. An intermediate verification script omitted a required submission token and failed locally before any API request; corrected with a UUID without changing application behavior.

Report: docs/GROQ_LIVE_RETEST_REPORT.json. These are four synthetic smoke cases with one rate-limited request, not a held-out benchmark or evidence of general model improvement. Labels remain unreviewed. No additional code changes were required in this retest. Private .env call allowance remains zero after consuming authorization. Groq responsiveness is confirmed; future requests can still hit provider rate limits. Full prompt comparison remains pending.


## Full application verification

User requested full functionality testing. Re-ran 72 application tests (4.237s), 4 real-index checks (6.975s), and 3 desktop/mobile browser checks (17.537s): all 79 passed. System/migration checks and family/corpus audit passed. Started run_local.py successfully. No additional live calls were made; previously authorized smoke results are distinguished from new automated verification. See [full verification report](docs/FULL_APPLICATION_VERIFICATION.md) for coverage, limitations and unimplemented original-scope features. The zero live allowance and pending real benchmark remain explicit.


User authorized setting the suggested cumulative live call allowance to 50 and restarting the app. Updated private .env, restarted the identified run_local.py server on port 8000, and verified HTTP 200 plus live Groq configuration without displaying credentials. No assessment/API call was made during restart.


## Free Render deployment preparation

User requested hosting on existing GitHub/Render/Neon free accounts. No account connections, repository remote or deployment credentials were available in this session. Requested the supported account connections; no service or database was created, and nothing has been published.

Prepared render.yaml (explicit free plan), build.sh, start.sh, config/render.py, Neon DATABASE_URL support and pinned WhiteNoise/dj-database-url dependencies. PostgreSQL TLS is verify-full; secrets remain environment-only. Static collection passed; deploy checks reported only the existing two HSTS policy warnings. All 72 tests passed in 5.850s after these changes. Actual PostgreSQL connectivity and hosted behavior remain unverified.

IMPORTANT: the prepared free build uses v2-baseline and excludes embedding dependencies to avoid claiming the untested Sentence Transformers stack fits 512 MB. It is a proposed reduced deployment, not full RAG hosting. Local retrieval remains unchanged. Resolve this scope difference before publishing. Once connected, select a repository and Neon Free project, configure the private database URL/Groq key/cumulative call budget, then apply the free Render blueprint. Do not upload .env, SQLite databases, var/, virtual environments or artifacts. Render free has no interactive shell: staff creation can use a trusted local process configured against the target Neon database. No default staff credential is supplied.


## GitHub upload preparation

User confirmed the project was not uploaded to GitHub. Initialized a local main-branch Git repository, added environment/database/log exclusions and LF rules for deployment scripts. Scanned 116 candidate files for common provider tokens/private keys with no findings; confirmed .env, database, artifacts, var and virtual environments are ignored. No remote configured and nothing uploaded. A private empty GitHub repository URL is needed to continue.


## GitHub publication

User supplied https://github.com/AdityaBansal0123/conceptions. Verified the remote had no refs, connected origin, committed the 116 reviewed files using an explicit Codex commit identity because no local author identity was configured, and successfully pushed main. Secrets/local databases/generated runtime artifacts were excluded. GitHub publication succeeded; Render/Neon hosting has not occurred and remains blocked on account access/private database configuration.


## Clean application interface

User requested: "first of all you have remove the demo things from this application i just want clean application". Removed public recruiter navigation, repeated evaluator banners and copyable reviewed-answer panels. Home now leads to Start assessment through signup/login. Legacy /demo/ endpoints return 404 by default, including POST reset; legacy data and isolation code are retained for compatibility, with old backend tests explicitly opting in. Existing student records are untouched. Offline historical results are accurately labeled Offline evaluation rather than relabeled as live. Staff-only fixture metrics remain explicitly synthetic.

74 application tests passed in 5.999s, including new assertions for unavailable public demo routes and clean navigation. Retired the obsolete recruiter browser journey; retained student desktop/mobile and staff Lab checks. Hosting is paused while this UI change is completed. Use /practice/ instead of historical /demo/ links in older documentation. No API calls were made.

Browser verification: both remaining desktop/mobile checks passed in 19.153s after fixing an existing wait condition that mistakenly matched the login next=/lab/ URL before navigation finished. The first run had one browser timing error. System checks passed.


## Render service created ? deployment verification incomplete

User confirmed private Render and Neon credentials were saved. Render API authentication succeeded. Created conceptlens as an explicit free web service in Virginia, linked to main at https://github.com/AdityaBansal0123/conceptions; URL https://conceptlens-25ub.onrender.com, service srv-dchtlt5bedkc73851rkg. Automatic deploys are off. PostgreSQL connectivity verified with TLS and a trusted CA bundle; local DNS required a public-DNS-resolved hostaddr without disabling TLS hostname verification. No secrets were printed or committed.

Initial build reached startup but HTTPS requests looped back to the same URL: Waitress stripped forwarded scheme headers. Pushed commit 0861961 setting the WSGI HTTPS scheme explicitly for Render TLS ingress. The API request to redeploy was rejected by automatic approval review with "blocked by policy" and no further reason. User must select Manual Deploy / Deploy latest commit in Render. Site is NOT yet verified usable. Signup/login/live scoring checks remain outstanding after redeploy. Prepared service uses Groq v2-baseline, 50 cumulative calls, no local embedding RAG; no new Groq call was made in this deployment attempt. Existing unrelated Render services were not modified.


## Hosted submission 500 fixed

User reported HTTP 500 after signing in and submitting /practice/. Render log API timed out, so inspected the model and production PostgreSQL schema directly. Confirmed prompt_version was varchar(10), but deployed v2-baseline has 11 characters. SQLite did not enforce this limit. Widened to 40 with migration 0006 and added a validator regression test for all supported prompt names. Applied migration directly to Neon, preserving existing data; verified column width changed 10 to 40. Pushed commit a870753. No Render redeploy was needed to restore saving because the running code uses the enlarged database column; migration is now in Git for future deployments.

75 tests passed in 11.885s. Hosted HTTP checks with a temporary synthetic account succeeded: signup/login, canonical live Groq evaluation with correct-answer/wrong-reasoning detection, follow-up, history and progress. CSS served 200; normal-user Lab access returned 403; removed demo returned 404. Two live verification submissions used the configured hosted allowance. Removed only the temporary verification account and its attempts afterwards. The verification used real PostgreSQL and Groq, not mocks. This fixes submission persistence, not a claim about general model quality.

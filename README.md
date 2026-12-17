# ConceptLens

Measuring understanding beyond correct answers.

**Current interface:** open `/` or `/practice/` and sign in. The public recruiter demo has been removed. Older phase reports and demo scripts below are historical; `/demo/` now returns 404.

## Current live provider: Groq

Groq is now the default live provider, using `openai/gpt-oss-120b` unless GROQ_MODEL overrides it. Earlier phase reports mentioning Gemini are historical. Offline mode remains the default evaluation mode, and `/demo/` always stays offline. Live Groq verification and model-quality measurements are pending credentials and an approved call limit. Synthetic benchmark labels remain unreviewed.

In PowerShell, configure the server process (do not paste your key into chat):

```powershell
.venv/Scripts/python.exe manage.py migrate
$groqSecret = Read-Host 'Groq API key' -AsSecureString
$env:GROQ_API_KEY = [System.Net.NetworkCredential]::new('', $groqSecret).Password
$env:GROQ_MODEL = 'openai/gpt-oss-120b'
$env:CONCEPTLENS_LIVE_CALL_BUDGET = Read-Host 'Approved cumulative maximum API calls'
$env:CONCEPTLENS_PROVIDER = 'groq'
$env:CONCEPTLENS_EVALUATOR = 'live'
$env:CONCEPTLENS_PROMPT_VERSION = 'v2-rag'
.venv/Scripts/python.exe manage.py runserver
```

Open `/accounts/signup/`, sign in, then `/practice/` for live scoring. `/demo/` deliberately uses reviewed offline responses. The budget is cumulative across providers, web submissions and experiments in this database; it is a call limit, not a monetary spending cap. Choose a model available in your Groq account. An invalid model or unsupported JSON mode produces a retryable failure, never a demo success. The key is held in the shell environment; `.env.example` is documentation and is not loaded automatically.

The adapter uses Groq chat completions with strict JSON-schema mode for the selected GPT-OSS model and supplies the output schema in the system instructions. Python independently validates labels, quotes, misconception IDs and citations; JSON mode alone does not guarantee schema correctness. Existing prompts, reviewed follow-ups, FAISS and the staff-only Lab are reused. Groq settings and provider/code hashes are recorded in new benchmark snapshots. A missing provider fingerprint prevents final freeze rather than claiming a pinned revision. Historical freezes must not be reused after this change.

Saved attempts pin their provider for retries and follow-ups. Existing Gemini attempts retain their original identity; selecting CONCEPTLENS_PROVIDER=gemini is supported for historical workflows. New Groq results are labeled Live Groq. Neither provider is called by the public demo.

Verified after integration: 70 Django tests passed in 5.302s; system checks passed and no migration drift. New mocked tests cover Groq request format, successful independent labels, invented evidence rejection, timeout persistence and missing credentials. No live Groq call or model-improvement claim was made. API behavior follows [Groq compatibility documentation](https://console.groq.com/docs/openai) and [structured-output documentation](https://console.groq.com/docs/structured-outputs).



Phase 5 extends the working local Django application: signup, login, one practice question, separate answer/reasoning judgments, an evidence quote, a counterexample, one follow-up, private learning history, evidence-based progress, an isolated recruiter demo and optional cited retrieval. **Offline demo remains the default and requires no credentials or embedding download. Live Gemini is opt-in**, requires an API key, a model ID and an approved cumulative call budget. Live requests send the question, rubric, answer and explanation, plus public retrieved passages in RAG mode; usernames and passwords are not sent.

## Setup (Windows PowerShell)

From `C:\ATRISI`, use Python 3.12. The following commands use the installed `uv` tool and avoid shell activation requirements:

```powershell
uv venv --python 3.12 .venv
uv pip install --python .venv/Scripts/python.exe -r requirements.txt
.venv/Scripts/python.exe manage.py migrate
.venv/Scripts/python.exe manage.py seed_progress
.venv/Scripts/python.exe manage.py runserver 127.0.0.1:8000
```

Open http://127.0.0.1:8000/. Stop the server with Ctrl+C. If Python is installed without uv, create the environment with `py -3.12 -m venv .venv` and install with `.venv/Scripts/python.exe -m pip install -r requirements.txt`; the remaining commands are identical. On Linux/macOS, use `python3.12 -m venv .venv` and `.venv/bin/python` in place of the Windows executable.

`seed_progress` is repeatable: it runs the older seeds, adds a concept and new transfer question, and creates no student accounts. Existing question text, rubrics, results and follow-up mappings are preserved. New practice uses accuracy-v2; old attempts retain their original question version. The local SQLite database is ignored by Git. To change reviewed content later, add a new content version rather than mutate existing evaluation evidence.

## Demonstration

1. Select **Sign up**, choose a username and a password accepted by Django, then log in.
2. Open **Practice**. Enter **Final answer:** `Yes` and **Your reasoning:** `95% accuracy always means the model is overfitting.`
3. Submit. The result shows **Final answer — Correct**, **Reasoning — Incorrect**, the exact phrase, and the 95-negative/5-positive counterexample. Reasoning may also contain `Because ...` or the full `Yes, because ...` canonical sentence.
4. Select **Try the follow-up** for the factory scenario. Enter **Final answer:** `0%` and **Your reasoning:** `It misses all 20 faulty items. Majority-class accuracy does not prove overfitting; we need performance on unseen data.`
5. Submit, then open **Progress** to compare the responses and see ?Showed understanding on the follow-up.? This is not mastery. **History** preserves both attempts; reopening the same follow-up returns its saved result.
6. Start a new practice attempt to try the other cases below. Each fresh practice form is intentionally a new attempt; resubmitting the same form token returns the original attempt unchanged.

| Case | Final answer | Reasoning | Expected result |
|---|---|---|---|
| Sound | Yes | Accuracy can hide class imbalance. A model can predict every case as negative and miss all positive cases. | Correct / Correct |
| Unsupported | Maybe | I am not sure. | Ungradable / Ungradable |
| Supported answer, unsupported explanation | Yes | I am not sure. | Correct / Ungradable |

Matching ignores case, repeated whitespace and trailing `.`, `!`, `?`. It requires a complete reviewed explanation; merely mentioning overfitting does not trigger a judgment. Valid paraphrases outside this small set remain ungradable. The two labels are independent, so `No` with the sound explanation yields Incorrect / Correct. This demo does not establish assessment accuracy or learning gains. Expand “Reviewed demo responses to try” on the question page for copyable examples.

## Tests

```powershell
.venv/Scripts/python.exe manage.py check
.venv/Scripts/python.exe manage.py makemigrations --check --dry-run
.venv/Scripts/python.exe manage.py test --verbosity 2
```

Optional real Chrome checks (headless, desktop 1280×1000 and mobile viewport 390×844):

```powershell
uv pip install --python .venv/Scripts/python.exe -r requirements-browser.txt
.venv/Scripts/python.exe manage.py test learning.browser_checks --verbosity 2
```

Chrome must be installed; Selenium may download its matching driver on the first run. These tests use a temporary Django test database and save screenshots in ignored `artifacts/`. Selenium is only a test dependency; the application has no JavaScript, browser automation or Node.js dependency.

## How it works

- `accounts/models.py`: custom AbstractUser established in migration 0001.
- `learning/models.py`: Concept, Question (including rubric), Misconception, Attempt, Evaluation and isolated DemoSession. A parent/child relationship connects the follow-up; every attempt belongs to exactly one student or demo session.
- `learning/management/commands/seed_demo.py`: reviewed, versioned content.
- `learning/services.py`: evaluator boundary. It accepts question, answer and reasoning; returns separate judgments. The Gemini adapter in ai/gemini.py uses the same boundary with Pydantic and evidence validation.
- `learning/views.py`: authentication and ownership, signed context-bound submission tokens, form processing, results and history.
- `templates/`, `static/style.css`: server-rendered pages, accessible labels, keyboard focus styles and mobile layout.

The input row is saved before the evaluator runs. Evaluation failure retains the attempt and permits an explicit POST retry. A unique submission token prevents duplicate rows; a one-to-one parent constraint permits only one follow-up per original attempt. Successful results are not overwritten. All attempt queries are scoped to the logged-in owner, including retry and follow-up routes. Django supplies password hashing, CSRF protection and HTML escaping.

Pages have one purpose each: home explains the app; signup/login authenticate; practice collects two fields; result separates judgments; follow-up tests transfer; history lists saved attempts; progress compares evidence; dashboard suggests a next action. Progress uses a table, not a mastery chart.

## Limits and next phases

Local demo settings intentionally use DEBUG and a development-only secret. Do not expose this development server publicly. Production configuration and staff Prompt Lab are implemented. Hosted verification, PostgreSQL smoke testing, rate limiting and educator analytics remain pending. Live Gemini wiring and local retrieval are implemented, but actual Gemini model quality and availability have not yet been measured. Browser viewport checks are not a substitute for physical-device testing. Phase 1 documents remain design references; later explicit scope takes precedence. Actual verification results are recorded in PROMPT_HISTORY.md.

The custom-user setup follows the [Django authentication documentation](https://docs.djangoproject.com/en/5.2/topics/auth/customizing/).

## Phase 3: live Gemini and prompt comparison

Upgrade the existing environment and database:

```powershell
uv pip install --python .venv/Scripts/python.exe -r requirements.txt
.venv/Scripts/python.exe manage.py migrate
.venv/Scripts/python.exe manage.py seed_live
```

`seed_live` runs the existing demo seed and adds the second allowed misconception: overall accuracy equals positive-class recall. Existing attempts, demo rubric and reviewed follow-up stay unchanged. The versioned live rubric in `ai/rubrics.py` deliberately excludes the offline response-matching examples.

Default offline startup:

```powershell
$env:CONCEPTLENS_EVALUATOR = 'offline'
.venv/Scripts/python.exe manage.py runserver 127.0.0.1:8000
```

For live use, set environment variables in the same terminal before starting Django. These are configuration instructions, not evidence that a live request has run:

```powershell
$env:GEMINI_API_KEY = Read-Host 'Gemini API key' -MaskInput
$env:GEMINI_MODEL = Read-Host 'Available Gemini model ID supporting generateContent JSON schema'
$env:CONCEPTLENS_EVALUATOR = 'live'
$env:CONCEPTLENS_PROMPT_VERSION = 'v1'
$env:CONCEPTLENS_LIVE_CALL_BUDGET = Read-Host 'Approved cumulative maximum calls for this database (0 disables calls)'
.venv/Scripts/python.exe manage.py runserver 127.0.0.1:8000
```

`-MaskInput` requires PowerShell 7.1+. In Windows PowerShell 5.1, use a secure secret manager to populate the environment variable instead of putting the key in source control or shell history. `.env.example` lists variable names; `.env` is not loaded automatically. Choose a model available to your account; the application intentionally does not guess a model or assume free-tier access. Model compatibility remains to be confirmed by a live run.

The call budget is a **cumulative call-count cap, not a currency cap**. `learning.LiveCallBudget` counts reservations across web requests, retries and comparison runs. Each request consumes one reservation even if it fails; there are no automatic HTTP or repair retries. To approve further calls, increase the cap above the existing used count. Restarting the server does not reset it. Check usage without exposing secrets:

```powershell
.venv/Scripts/python.exe manage.py shell -c "from learning.models import LiveCallBudget; print(LiveCallBudget.objects.filter(pk=1).values_list('used', flat=True).first() or 0)"
```

Switch `CONCEPTLENS_PROMPT_VERSION` to `v2` and restart for new V2 attempts. Each form captures mode/model/version in a signed token; each saved attempt retains them. Retrying a failed live attempt never switches it to offline, even after changing server configuration. Existing results show their original mode. The live mode notice explains that submission sends text to Google.

### What is validated

Gemini returns answer label, reasoning label, optional misconception ID, exact evidence quote and short feedback. Pydantic rejects extra keys, invalid labels and malformed JSON. Semantic checks reject unknown IDs, quotes absent from the explanation, empty evidence for a misconception, or a misconception paired with non-incorrect reasoning. Python derives the disagreement flag from the two labels. This checks the output contract, not whether every model judgment is true.

The adapter uses the documented [Gemini generateContent REST endpoint](https://ai.google.dev/api/generate-content) and [structured output](https://ai.google.dev/gemini-api/docs/structured-output), with a 30-second overall asynchronous deadline and a 25-second HTTP timeout. Blocked/truncated/empty responses fail. Input is already saved; failure shows a retry action and never becomes a successful demo result. Requests do not include usernames or credentials in prompts, and error logs omit provider text and headers. Successful results store prompt/rubric/schema hashes, model ID, returned model version, settings, usage and latency.

### V1 versus V2 pilot

V1 supplies label definitions and the question/rubric. V2 is exactly V1 plus two examples: a correct answer with a misconception about which models overfit, and a concise valid explanation of a test set. Model, live rubric, schema and settings are identical. See `ai/prompts/README.md`.

The six project-authored cases in `ai/dev_cases.json` cover the 95% overfitting example, sound reasoning, ambiguous reasoning, a different misconception (accuracy equals recall), an incorrect answer and an uncertain answer. Few-shot examples use different questions and responses. This is a small development pilot with single-author labels; it neither reads nor changes a held-out test set.

Create a pending report without any network calls:

```powershell
.venv/Scripts/python.exe manage.py compare_prompts --output artifacts/prompt_pilot.json
```

After credentials/model and at least **12 remaining approved calls** are configured, opt into the live run:

```powershell
.venv/Scripts/python.exe manage.py compare_prompts --live --output artifacts/prompt_pilot_live.json
```

The command alternates V1/V2 order per case and reports case count, answer accuracy and reasoning accuracy separately, schema/semantic validation failures, request failures, mean/median latency, each prediction and the first observed failure case. Both accuracies divide by all six cases, including failed requests. Missing prerequisites produce `pending` with no metrics, never demo scores. A completed run can include failures; inspect the error counts. Model randomness and this small sample limit conclusions even at temperature zero. No prompt is declared better until actual live results exist.

### Phase 3 verification

```powershell
.venv/Scripts/python.exe manage.py test --verbosity 1
.venv/Scripts/python.exe manage.py check
.venv/Scripts/python.exe manage.py makemigrations --check --dry-run
.venv/Scripts/python.exe manage.py test learning.browser_checks --verbosity 1
```

The 29 Django tests passed with mocked HTTP/model responses and no provider calls. They include the 14 original tests, evidence/ID validation, timeout and preserved input, retry mode pinning, budget enforcement, request shape, identical experiment settings, separate few-shot cases, and metric accounting with an intentionally failing mocked case. Mocked metrics are test assertions, not Gemini performance. The checked-in `docs/PHASE3_PILOT_REPORT.json` is pending because credentials/model and approved budget were unavailable. Actual run details are in PROMPT_HISTORY.md.

## Phase 4: local knowledge retrieval

`knowledge/passages.json` contains six original, cited explanations of accuracy, class imbalance, precision, recall, overfitting and generalization. Each has a stable version-specific ID, topic, HTTPS source URL and version. Benchmark answers, labels, few-shot examples and the worked 95/5 answer are excluded. Relevance labels live separately in `ai/retrieval_queries.json` and are never indexed. Sources were checked during development; the original summaries are project-authored rather than independently reviewed.

Install optional CPU retrieval dependencies and explicitly allow the first public embedding-model download:

```powershell
uv pip install --python .venv/Scripts/python.exe -r requirements-retrieval.txt
.venv/Scripts/python.exe manage.py build_knowledge_index --download-model
.venv/Scripts/python.exe manage.py check_retrieval --output artifacts/retrieval_report.json
```

Subsequent builds can use `.venv/Scripts/python.exe manage.py build_knowledge_index` with the cached model. No Gemini credentials are needed to build or search. The model is `sentence-transformers/all-MiniLM-L6-v2` on CPU. The build produces normalized 384-dimensional vectors and a FAISS IndexFlatIP index. Each original short passage is one chunk; the builder rejects passages beyond the model token limit.

`var/knowledge_index/` stores versioned index builds and a local model copy, outside Git. An atomic `current.json` pointer selects the build. Its manifest records the corpus hash, resolved Hugging Face model revision, model/index file hashes, dimensions and passage metadata. Loading checks compatibility and checksums. After corpus edits, rebuild; do not hand-edit index artifacts. Treat these as trusted local generated files, not user uploads. Runtime loads only local model files and never downloads. One process caches the loaded model/index. Offline mode never loads the retrieval libraries at all.

The retrieval query uses the assessment question only. A transparent, development-tuned rule appends `Evaluation concepts: accuracy, class imbalance, precision, recall.` when the question contains the word `accuracy`. No learner text, gold answers or labels enter the query. This `accuracy-topics-v1` policy and the expanded query are saved in provenance. Search returns the top four passages without a claimed calibrated relevance threshold; irrelevant context remains possible.

### Enable RAG in the existing flow

Keep the Gemini environment variables and approved cumulative call budget described above, then select:

```powershell
$env:CONCEPTLENS_EVALUATOR = 'live'
$env:CONCEPTLENS_PROMPT_VERSION = 'v2-rag'
.venv/Scripts/python.exe manage.py runserver 127.0.0.1:8000
```

Use `v2-baseline` for the controlled no-retrieval comparison. These two prompt files intentionally contain identical instructions, examples and citation-capable schema. Both derive from V2; examples are unchanged in meaning and receive an empty citation list. Only the supplied `retrieved_passages` array differs (empty versus retrieved text plus IDs). The Phase 3 V1/V2 files and schema remain available unchanged.

Cited IDs must be a subset of retrieved IDs, appear as `[passage-id]` in feedback, and match the structured citation list. Invalid or invented IDs cause a failed evaluation and retry, not fallback. The result page shows **Sources used** only for passages actually cited, linking the corpus URL and exposing the saved passage text/version. Sources are saved in evaluation provenance so later index changes do not rewrite history. Citation membership checks do not establish that a passage actually supports a model's claim.

If retrieval files, optional libraries or the local model are unavailable, the app runs **Live Gemini baseline without retrieved sources** and labels that fallback. It retains the originally requested RAG version in provenance. If Gemini fails as well, the submission stays failed/retryable; it never becomes an Offline demo success. Offline mode remains usable with only `requirements.txt`, no index and no model download.

### Compare baseline and RAG

Measure retrieval and write an explicitly pending live report without making Gemini calls:

```powershell
.venv/Scripts/python.exe manage.py compare_rag --output artifacts/rag_pilot.json
```

Once Gemini access is configured and at least 12 approved calls remain:

```powershell
.venv/Scripts/python.exe manage.py compare_rag --live --output artifacts/rag_pilot_live.json
```

The command uses the same six Phase 3 development cases and alternates baseline/RAG ordering. It reports separate answer and reasoning accuracy, correct-answer/wrong-reasoning precision and recall, TP/FP/FN and positive case counts, schema/request failures, successful-prediction count, per-case and mean/median latency, local retrieval Recall@4 and a paired observed case. Failures remain in accuracy denominators and count as missed positive detections; undefined precision/recall is `null`. A no-difference observation means equal answer/reasoning label accuracy, not identical feedback quality. One small stochastic paired run cannot prove causality or a general benefit.

The experimental RAG arm does **not** silently use baseline when retrieval fails. It is recorded as a failure. Missing prerequisites produce a pending report without model scores or an invented observed case. No held-out set is loaded or changed. Retrieval checks warm the local model before any live comparison, so case latency reflects warm retrieval plus provider time; cold model loading is reported separately in the local retrieval report.

### Actual local retrieval findings

- Initial question-only search missed class imbalance for the 95% question: Recall@4 was 0.5 for that query, and macro Recall@4 was 0.875 across four queries (5/6 relevant passages found). See `docs/PHASE4_RETRIEVAL_INITIAL_REPORT.json`.
- With the disclosed topic expansion, the 95% question retrieves recall, class imbalance, accuracy and overfitting. Macro Recall@4 is 1.0 on the same four development queries (6/6 relevant passages found). See `docs/PHASE4_RETRIEVAL_REPORT.json`.
- The recorded revised run took about 18.0 seconds for the first query including cold imports/model loading, and 14–18 ms for the remaining warm queries on this laptop. These are individual measurements, not a latency guarantee.
- This tuning was on a tiny corpus of six passages, with four retrieved per query. It does not measure broad generalization. The two reports preserve the initial miss rather than hide it.
- Live Gemini comparison is pending in `docs/PHASE4_RAG_PILOT_REPORT.json`. No live answer/reasoning accuracy, disagreement precision/recall, or improvement/error case is claimed. Local retrieval improved coverage; its effect on model judgments is unknown.

Run standard and real-index checks separately:

```powershell
.venv/Scripts/python.exe manage.py test --verbosity 1
.venv/Scripts/python.exe manage.py test learning.retrieval_checks --verbosity 1
.venv/Scripts/python.exe manage.py check
.venv/Scripts/python.exe manage.py makemigrations --check --dry-run
```

Standard tests use mocks and require no embedding download. Optional real-index checks use the built CPU index, verify both required 95% passages, test stale-index rejection, and exercise the full Django submission/result flow with real retrieval and mocked Gemini. Exact run outcomes are recorded in PROMPT_HISTORY.md. No new database migration is needed: source snapshots and retrieval metadata use the existing Evaluation.provenance JSON field.

Phase 4 verification completed: **40 standard tests passed**, **4 real-index tests passed**, and **1 desktop/mobile Chrome journey test passed**. The same 40 standard tests also passed in a separate environment installed from only requirements.txt, without Sentence Transformers, FAISS, Torch or NumPy. Django system checks and migration-drift checks passed. Live Gemini results are still pending.

## Phase 5: progress and recruiter demo

Upgrade and seed the new reviewed scenario:

```powershell
.venv/Scripts/python.exe manage.py migrate
.venv/Scripts/python.exe manage.py seed_progress
.venv/Scripts/python.exe manage.py runserver 127.0.0.1:8000
```

For a student, open `/dashboard/` or `/progress/` after logging in. The dashboard shows the latest five attempts, concepts needing practice, a concept table and one next action. Progress compares the initial answer and follow-up side by side on desktop and stacked on mobile. Answer and reasoning judgments remain separate; supporting links open the original owner-protected result, including its citations when available.

The first concept is deliberately broad: **Accuracy, recall and generalization**. New practice uses `accuracy-v2`, retaining the canonical 95% question and rubric but mapping it to `factory-recall-v1`. In this scenario a detector labels 180 normal and 20 faulty items as normal; the student must explain zero faulty-class recall, misleading majority-class accuracy and why accuracy alone does not prove overfitting. The reviewed offline explanation is provided in the on-page examples. Project-authored rubric review is not independent educational validation.

Older `accuracy-v1` attempts keep their existing `positive-recall-v1` follow-up. The seed adds a concept reference to those questions without editing their text, rubric or mapping. If resuming such an old attempt, its original supported follow-up explanation is still `Accuracy is misleading because the model misses all 5 positive cases.`

### How progress is calculated

There is no stored mastery score or progress counter. `learning/progress.py` reads owner-scoped saved attempts and successful evaluations in submission order, grouped by the mapped concept:

| Evidence | Status |
|---|---|
| Any evaluated answer or reasoning labeled Incorrect | Needs practice; link to that attempt |
| A follow-up with both labels Correct | Showed understanding on the follow-up; link to that follow-up |
| Only a sound initial answer or an ambiguous response, without stronger prior evidence | Insufficient evidence; link to the evaluated attempt |
| Failed/pending evaluation | Previous status and supporting attempt remain unchanged |
| Ambiguous response after stronger evidence | Previous status and support remain unchanged |

A later explicit error returns the concept to Needs practice. One successful follow-up never becomes mastery. A successfully retried attempt contributes evidence in its original submission order; it does not become a new attempt. Pairs display their own evidence alongside the current concept summary. If no successful evaluation exists, the table explicitly says there is no evaluated response yet.

The recommended action prioritizes a saved evaluation needing retry; otherwise it points to an unfinished reviewed follow-up for a concept needing practice, or a new practice attempt. This is a transparent rule over records, not a learned adaptive policy. Large histories/pagination optimization and broader concept coverage remain future work.

### Recruiter walkthrough without an account

1. Open http://127.0.0.1:8000/demo/ and choose **Start recruiter demo**.
2. Submit the prefilled `Yes` / overfitting explanation. See Correct / Incorrect, the exact quote and counterexample.
3. Open **Demo progress** to see Needs practice, then choose the reviewed follow-up.
4. Enter `0%` and `It misses all 20 faulty items. Majority-class accuracy does not prove overfitting; we need performance on unseen data.`
5. Submit and return to **Demo progress**. It now shows Showed understanding on the follow-up, with both responses and their separate judgments.
6. **Demo dashboard** and **Demo history** show only this session's demo records. **Reset demo** deletes only this demo session and its attempts.

The demo always uses the deterministic evaluator, even if the server is configured for live Gemini/RAG. It creates no user account and uses no API key or embedding model. A server-side Django session holds a random DemoSession ID. Demo attempts have no student owner; a database constraint requires exactly one owner type. All result/history/progress/follow-up/retry queries are scoped to that owner. Starting the demo while logged in does not mix demo work into the student's history. Each demo is limited to 20 attempts before reset; this is not production rate limiting.

Demo records persist in the local SQLite database until reset; losing the browser session removes access but does not automatically purge records. A retention cleanup policy is still needed before public hosting. Use synthetic responses only. Clearing cookies starts a new visitor session, not access to someone else's demo.

### Phase 5 verification

```powershell
.venv/Scripts/python.exe manage.py test --verbosity 1
.venv/Scripts/python.exe manage.py test learning.retrieval_checks --verbosity 1
.venv/Scripts/python.exe manage.py test learning.browser_checks --verbosity 1
.venv/Scripts/python.exe manage.py check
.venv/Scripts/python.exe manage.py makemigrations --check --dry-run
```

Actual results: **51 standard tests passed**, including the 11 new progress/demo tests. Both browser tests passed, covering the original desktop/mobile journey plus the recruiter progress update, mobile tables and a signed-in student's empty isolated dashboard. The 11 progress/demo tests also passed in the base-only environment with no embedding libraries. Real-index checks verify the canonical assessment and saved citations with mocked Gemini; no live provider results are claimed. Full timings and baseline/post-change results are in PROMPT_HISTORY.md. The held-out benchmark remains untouched.


## Phase 6: staff Prompt Lab

Apply migrations, prepare the demo, generate explicitly synthetic fixture results, then start Django:

```powershell
.venv/Scripts/python.exe manage.py migrate
.venv/Scripts/python.exe manage.py seed_progress
.venv/Scripts/python.exe manage.py compare_rag --audit --output docs/PHASE6_DATASET_AUDIT.json
.venv/Scripts/python.exe manage.py compare_rag --benchmark development --fixture --output docs/PHASE6_FIXTURE_REPORT.json
.venv/Scripts/python.exe manage.py compare_rag --benchmark development --output docs/PHASE6_LIVE_PENDING_REPORT.json
.venv/Scripts/python.exe manage.py createsuperuser
.venv/Scripts/python.exe manage.py runserver
```

Visit `/demo/` without an account. Visit `/lab/` as staff to see the read-only comparison table, expected versus actual failure, and reproducibility metadata. Ordinary students receive 403. The public demo has no benchmark results or staff link. Fixture results are prominently labeled **NOT real benchmark results**; fixture timings measure local validation, not Gemini. **Live evaluation pending**: no credentials or approved call budget were available, so no live calls, empirical prompt selection, or real held-out evaluation occurred.

The audit records 6 development cases in one family, 9 newly authored held-out cases across three separate families, 2 few-shot examples, and 6 corpus passages. Previous phases reserved a held-out set but had not created it. Labels are synthetic, authored by the coding assistant, and have **not** received second-reviewer approval. Family registration and exact-text/label leakage checks pass; this does not prove semantic independence. Human review and a larger, representative dataset are needed before making performance claims.

Future authorized experiments use the existing command:

```powershell
.venv/Scripts/python.exe manage.py compare_rag --benchmark development --live --output artifacts/development_live.json
.venv/Scripts/python.exe manage.py compare_rag --freeze-from <development-run-uuid> --output artifacts/frozen.json
.venv/Scripts/python.exe manage.py compare_rag --benchmark heldout --frozen <freeze-uuid> --live --output artifacts/heldout_live.json
```

Configure the existing Gemini environment variables and explicitly approved cumulative budget first: development needs 12 calls, held-out needs 18, plus any earlier usage. Selection maximizes mean answer/reasoning macro F1 on real development results, with ties choosing baseline. Fixtures cannot select or freeze a configuration. Freeze metadata includes prompt/schema/rubric/dataset/code hashes, model/settings/provider revision, dependencies, and local retrieval index/model hashes. Drift blocks testing. Started held-out runs cannot be repeated; an exposed held-out version cannot be used for further selection. Missing prerequisites produce pending status without fabricated scores.

The controlled comparison uses V2 baseline and V2 RAG with identical examples, rubric, schema, settings and instructions; only retrieved context differs. A comparison changing examples and retrieval would compare complete configurations and cannot isolate a RAG effect; this runner rejects such a pair. If baseline wins selection, the final comparison is an identical-configuration reference.

Macro F1 averages Correct, Incorrect and Ungradable equally, including zero scores for absent classes. Failed requests remain in the denominator and count as false negatives for their gold class. Ungradable predictions are also reported as abstentions. Binary correct-answer/wrong-reasoning counts treat failed requests as non-positive: positive failures are FN, negative failures TN; separate failure totals prevent this from concealing outages. Schema/semantic failures are included in all failed requests. Undefined precision/recall displays a dash. Six development examples and nine held-out examples cannot establish real classroom effectiveness; held-out topics also differ from the narrow accuracy-focused development family.

Verification (actual): 65 Django tests passed in 6.733 seconds; 3 Chrome browser checks passed in 18.304 seconds, including desktop/mobile student and recruiter journeys and staff Prompt Lab. System checks passed and migration drift check found no changes.

```powershell
.venv/Scripts/python.exe manage.py test --verbosity 1
.venv/Scripts/python.exe manage.py test learning.browser_checks --verbosity 1
.venv/Scripts/python.exe manage.py check
.venv/Scripts/python.exe manage.py makemigrations --check --dry-run
```

See [three-minute demo script](docs/THREE_MINUTE_DEMO.md). Saved fixture scores exercise the pipeline only: baseline answer/reasoning macro F1 0.619/0.286; candidate 0.630/0.822. Baseline binary TP/FP/FN/TN = 2/1/0/3; candidate = 1/1/1/3. These are deliberately authored fixture outcomes, not measured Gemini performance or evidence that RAG helps.


## Phase 7 verification

A fresh Python environment and SQLite database passed 65 Django tests (9.498s) and 3 desktop/mobile browser checks (27.383s). The recruiter check reopens both attempts from History. System and migration checks passed. See [actual results and commands](docs/PHASE7_VERIFICATION.md) and [deployment setup](docs/DEPLOYMENT.md). Production checks have two documented HSTS policy warnings; PostgreSQL and hosted TLS remain unverified. Live Gemini evaluation remains pending; synthetic labels have not been independently reviewed. Tests verify application behavior, not model improvement.

For the interview, follow Setup, generate fixtures with `.venv/Scripts/python.exe manage.py compare_rag --benchmark development --fixture --output artifacts/interview-fixtures.json`, then run `.venv/Scripts/python.exe manage.py createsuperuser`. Open http://127.0.0.1:8000/demo/ without login. Afterwards open http://127.0.0.1:8000/accounts/login/?next=/lab/ and use your locally created staff account. Ordinary students cannot open the Lab. No default staff password is supplied.

## Live Groq smoke check (10 approved calls)

Real Groq requests have now been made with openai/gpt-oss-120b and the local FAISS index. The canonical answer produced Correct/Incorrect with validated citations; the reviewed factory follow-up produced Correct/Correct after retry. History and progress returned HTTP 200 in the isolated verification database. This is a synthetic integration smoke check, NOT a benchmark comparison or a model-improvement result.

Failures remain: early outputs failed validation; a diagnostic identified mismatched citation markers. Explicit separate-marker instructions were added to the Groq adapter and included in its prompt hash. One sound explanation still failed validation, and the uncertain response was incorrectly scored Incorrect/Incorrect instead of Ungradable/Ungradable. Two requests failed at the HTTP/request layer without a captured status code. Failed submissions remained retryable. See docs/GROQ_LIVE_SMOKE_REPORT.json for actual outcomes. Synthetic labels remain independently unreviewed. Full benchmark selection/held-out comparisons remain pending.

All 10 approved calls were consumed; the private .env budget is now zero to prevent additional unapproved calls. A new call allowance is needed for further live use. No credentials appear in the report. The key was moved out of .env.example into ignored .env. Rotate it if it was exposed.

For convenient local startup, `.venv/Scripts/python.exe run_local.py` reads the private .env and starts Django at http://127.0.0.1:8000/. Existing shell variables take precedence. The loader supports plain KEY=value lines and matching outer quotes, without variable interpolation. Standard manage.py commands still do not automatically load .env. To use offline mode while the live budget is exhausted, set `$env:CONCEPTLENS_EVALUATOR='offline'` before starting, or open `/demo/` which is always offline. Post-change verification: all 70 Django tests and system checks passed.


## Groq reliability changes after smoke testing

The observed citation mismatch was a cross-field consistency failure, not an offline-demo problem. Switched the selected GPT-OSS model from JSON-object mode to strict JSON-schema output. Python still rejects invented quotes, unknown IDs and mismatched feedback citations; strict schema alone cannot guarantee these semantic properties. Added explicit instructions distinguishing uncertainty from an incorrect conceptual assertion, without hardcoding student grades. The selected model supports strict structured output according to https://console.groq.com/docs/structured-outputs.

HTTP failures now distinguish rate limits, credential/access rejection, provider server errors and other rejected requests. Logs retain HTTP status or a validation category without provider response bodies or secrets; result pages explain actionable categories. There are no automatic paid retries. Earlier request statuses were not captured, so their precise causes remain unknown.

Verification: 72 tests passed in 5.886 seconds and system checks passed. New tests cover 429 handling, preserved submissions, no hidden retries, and citation validation despite strict output. No new live calls were made: the previous ten-call allowance is exhausted. These changes address likely causes but their effect on real model grading remains unverified. Full live reliability and uncertain-response correctness must not be claimed until another authorized smoke check succeeds. Historical results are retained, and changed request settings invalidate old benchmark snapshots.


## Live retest after reliability changes

User approved up to five additional Groq calls. Used exactly five, bringing isolated verification database usage to 15 total. Strict-schema canonical response matched Correct/Incorrect with a valid source and exact quote; sound reasoning matched Correct/Correct with class-imbalance and recall citations; uncertainty matched Ungradable/Ungradable. Follow-up initially returned HTTP 429 (confirmed provider rate limit), then returned Correct/Correct after a one-minute wait. The final retry was saved as an isolated synthetic verification attempt. An intermediate verification script omitted a required submission token and failed locally before any API request; corrected with a UUID without changing application behavior.

Report: docs/GROQ_LIVE_RETEST_REPORT.json. These are four synthetic smoke cases with one rate-limited request, not a held-out benchmark or evidence of general model improvement. Labels remain unreviewed. No additional code changes were required in this retest. Private .env call allowance remains zero after consuming authorization. Groq responsiveness is confirmed; future requests can still hit provider rate limits. Full prompt comparison remains pending.


## Full application verification

User requested full functionality testing. Re-ran 72 application tests (4.237s), 4 real-index checks (6.975s), and 3 desktop/mobile browser checks (17.537s): all 79 passed. System/migration checks and family/corpus audit passed. Started run_local.py successfully. No additional live calls were made; previously authorized smoke results are distinguished from new automated verification. See [full verification report](docs/FULL_APPLICATION_VERIFICATION.md) for coverage, limitations and unimplemented original-scope features. The zero live allowance and pending real benchmark remain explicit.


## Free Render deployment preparation

User requested hosting on existing GitHub/Render/Neon free accounts. No account connections, repository remote or deployment credentials were available in this session. Requested the supported account connections; no service or database was created, and nothing has been published.

Prepared render.yaml (explicit free plan), build.sh, start.sh, config/render.py, Neon DATABASE_URL support and pinned WhiteNoise/dj-database-url dependencies. PostgreSQL TLS is verify-full; secrets remain environment-only. Static collection passed; deploy checks reported only the existing two HSTS policy warnings. All 72 tests passed in 5.850s after these changes. Actual PostgreSQL connectivity and hosted behavior remain unverified.

IMPORTANT: the prepared free build uses v2-baseline and excludes embedding dependencies to avoid claiming the untested Sentence Transformers stack fits 512 MB. It is a proposed reduced deployment, not full RAG hosting. Local retrieval remains unchanged. Resolve this scope difference before publishing. Once connected, select a repository and Neon Free project, configure the private database URL/Groq key/cumulative call budget, then apply the free Render blueprint. Do not upload .env, SQLite databases, var/, virtual environments or artifacts. Render free has no interactive shell: staff creation can use a trusted local process configured against the target Neon database. No default staff credential is supplied.


## Clean application interface

User requested: "first of all you have remove the demo things from this application i just want clean application". Removed public recruiter navigation, repeated evaluator banners and copyable reviewed-answer panels. Home now leads to Start assessment through signup/login. Legacy /demo/ endpoints return 404 by default, including POST reset; legacy data and isolation code are retained for compatibility, with old backend tests explicitly opting in. Existing student records are untouched. Offline historical results are accurately labeled Offline evaluation rather than relabeled as live. Staff-only fixture metrics remain explicitly synthetic.

74 application tests passed in 5.999s, including new assertions for unavailable public demo routes and clean navigation. Retired the obsolete recruiter browser journey; retained student desktop/mobile and staff Lab checks. Hosting is paused while this UI change is completed. Use /practice/ instead of historical /demo/ links in older documentation. No API calls were made.


## Render service created ? deployment verification incomplete

User confirmed private Render and Neon credentials were saved. Render API authentication succeeded. Created conceptlens as an explicit free web service in Virginia, linked to main at https://github.com/AdityaBansal0123/conceptions; URL https://conceptlens-25ub.onrender.com, service srv-dchtlt5bedkc73851rkg. Automatic deploys are off. PostgreSQL connectivity verified with TLS and a trusted CA bundle; local DNS required a public-DNS-resolved hostaddr without disabling TLS hostname verification. No secrets were printed or committed.

Initial build reached startup but HTTPS requests looped back to the same URL: Waitress stripped forwarded scheme headers. Pushed commit 0861961 setting the WSGI HTTPS scheme explicitly for Render TLS ingress. The API request to redeploy was rejected by automatic approval review with "blocked by policy" and no further reason. User must select Manual Deploy / Deploy latest commit in Render. Site is NOT yet verified usable. Signup/login/live scoring checks remain outstanding after redeploy. Prepared service uses Groq v2-baseline, 50 cumulative calls, no local embedding RAG; no new Groq call was made in this deployment attempt. Existing unrelated Render services were not modified.


## Hosted submission 500 fixed

User reported HTTP 500 after signing in and submitting /practice/. Render log API timed out, so inspected the model and production PostgreSQL schema directly. Confirmed prompt_version was varchar(10), but deployed v2-baseline has 11 characters. SQLite did not enforce this limit. Widened to 40 with migration 0006 and added a validator regression test for all supported prompt names. Applied migration directly to Neon, preserving existing data; verified column width changed 10 to 40. Pushed commit a870753. No Render redeploy was needed to restore saving because the running code uses the enlarged database column; migration is now in Git for future deployments.

75 tests passed in 11.885s. Hosted HTTP checks with a temporary synthetic account succeeded: signup/login, canonical live Groq evaluation with correct-answer/wrong-reasoning detection, follow-up, history and progress. CSS served 200; normal-user Lab access returned 403; removed demo returned 404. Two live verification submissions used the configured hosted allowance. Removed only the temporary verification account and its attempts afterwards. The verification used real PostgreSQL and Groq, not mocks. This fixes submission persistence, not a claim about general model quality.

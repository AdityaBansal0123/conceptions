# Full application verification ? 2026-12-17

Verdict: the implemented local MVP passes its automated and browser checks. This does not establish production readiness or general AI grading reliability. No new paid calls were made in this run.

## Fresh results

| Command (using .venv/Scripts/python.exe) | Actual result |
|---|---|
| manage.py test --verbosity 1 | 72 passed, 4.237s |
| manage.py test learning.retrieval_checks --verbosity 1 | 4 passed, 6.975s; real CPU embeddings/FAISS, mocked provider |
| manage.py test learning.browser_checks --verbosity 1 | 3 passed, 17.537s; headless Chrome desktop/mobile |
| manage.py check | No issues |
| manage.py makemigrations --check --dry-run | No changes |
| manage.py migrate --check | No unapplied migrations |
| manage.py compare_rag --audit --output artifacts/full-check-audit.json | Passed |
| run_local.py | Local Django server started on 127.0.0.1:8000 |

## Coverage

Authentication and signup/login/logout; required CSRF and escaped HTML; input persistence before evaluation; separate answer/reasoning judgments; exact evidence; follow-up and history; repeated submissions; owner isolation and access denial; failed evaluations and retry; uncertain follow-ups preserving prior progress; public demo isolation/reset; desktop/mobile layout; both History entries reopened; student dashboard and progress; staff-only read-only Lab, fixture labels, metric arithmetic and benchmark freeze integrity. Groq mocks cover transport, strict schema, fabricated evidence/citations, timeouts and 429 handling. Real-index tests verify class-imbalance and recall retrieval and stale-index rejection. Browser tests exercise offline journeys; they do not prove live model quality.

## Existing live evidence, not repeated in this run

The separately authorized retest used five Groq requests: canonical Correct/Incorrect, sound Correct/Correct, uncertainty Ungradable/Ungradable, and follow-up Correct/Correct after one HTTP 429 and a one-minute wait. These four synthetic cases are not a benchmark. See GROQ_LIVE_RETEST_REPORT.json. The call allowance remains exhausted/disabled; no hidden retries or provider calls occurred during this full suite. The model works on the reviewed smoke cases, but wider reliability is unproven.

## What is not complete

- Live web evaluation currently needs a renewed explicit call allowance; .env contains a zero cap. The public demo always remains offline.
- Prompt Lab shows fixture comparisons; real development selection and held-out comparison remain pending. Labels have not had independent review.
- PostgreSQL migration smoke testing, public HTTPS/proxy/static delivery, load testing and production operations have not been verified. Prior production checks reported two HSTS policy warnings.
- This is the implemented assessment MVP, not every original aspirational feature: interactive knowledge graph, educator analytics, full profile management, broad curriculum and a richer revision system are not implemented. Progress/dashboard provide only the reviewed concept flow.
- Groq can return wrong judgments or rate-limit requests. Validation detects contract violations, not every conceptual error.

## Start locally

Run `.venv/Scripts/python.exe run_local.py` and open http://127.0.0.1:8000/demo/. This launcher reads ignored .env with existing shell variables taking precedence. For live practice, sign up/log in and open /practice/ after approving/configuring a cumulative call allowance. Never put keys into .env.example. /lab/ requires a locally created staff user and fixture reports as documented in README. No deployment was performed.

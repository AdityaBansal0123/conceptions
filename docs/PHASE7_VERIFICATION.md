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

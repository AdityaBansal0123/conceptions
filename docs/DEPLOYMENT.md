# Deployment preparation

Install requirements-production.txt. Set DJANGO_SETTINGS_MODULE=config.production, DJANGO_SECRET_KEY to a unique random secret of at least 50 characters, DJANGO_ALLOWED_HOSTS to explicit comma-separated hosts, and PGDATABASE, PGUSER, PGPASSWORD, PGHOST. PGPORT defaults to 5432 and PGSSLMODE to verify-full; provision the database and trusted CA first. Use hosting-managed secrets, never committed credentials. .env is ignored but not automatically loaded.

Keep CONCEPTLENS_EVALUATOR=offline and CONCEPTLENS_LIVE_CALL_BUDGET=0 until live calls are authorized. Live mode requires GEMINI_API_KEY and GEMINI_MODEL; optional retrieval needs its separate dependencies and local index.

With production environment variables set:

```powershell
uv pip install --python .venv/Scripts/python.exe -r requirements-production.txt
.venv/Scripts/python.exe manage.py check --deploy
.venv/Scripts/python.exe manage.py migrate
.venv/Scripts/python.exe manage.py seed_progress
.venv/Scripts/python.exe manage.py collectstatic --noinput
.venv/Scripts/python.exe manage.py createsuperuser
.venv/Scripts/waitress-serve.exe --listen=127.0.0.1:8000 config.wsgi:application
```

On Linux use .venv/bin executables. Put Waitress behind HTTPS and serve /static/ from staticfiles/. Only enable DJANGO_TRUST_PROXY=1 when the trusted proxy strips client-supplied forwarded headers and sets its own. Check redirects, CSRF/login, cookies, staff permissions and static delivery on staging. Subdomain HSTS/preload warnings remain until the domain policy is reviewed.

PostgreSQL migration smoke testing is pending: run migrate and tests on a disposable database with a role allowed to create test databases. Before public hosting verify backups/restores, monitoring, demo retention and rate limiting. Hosting and TLS were not tested. Nothing has been published. Follow the [Django deployment checklist](https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/); passing automated checks alone does not certify deployment readiness.

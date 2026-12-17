# System architecture

One Django monolith serves HTML forms and templates. Service modules contain AI logic so views remain small. Django ORM owns durable records; local FAISS is a rebuildable search artifact, never the authoritative content store.

```mermaid
flowchart LR
 B[Browser: templates and CSS] --> D[Django views, forms, permissions]
 D --> S[Assessment service]
 S --> DB[(SQLite dev / PostgreSQL prod)]
 S --> R[Retrieval service]
 R --> F[Local FAISS and chunk manifest]
 S --> G[Gemini API]
 G --> V[Pydantic and semantic validation]
 V --> DB
 DB --> A[Analytics and Plotly views]
 C[Staff ingestion command] --> E[Sentence Transformer CPU embeddings]
 E --> F
 C --> DB
```

## Responsibilities and technical choices

Python plus Django provide authentication, forms, templates, permissions and admin in one process. SQLite simplifies local setup; PostgreSQL is the production target. Keep models portable and test migrations on both before claiming production readiness. Use a supported Django release and Python environment pinned after a day-one compatibility check; [Django documentation](https://docs.djangoproject.com/en/5.2/) describes the framework components.

Sentence Transformers embeds only the reviewed corpus and retrieval queries. FAISS IndexFlatIP searches normalized vectors; NumPy normalizes and handles arrays. Scikit-learn computes evaluation metrics and a TF-IDF retrieval baseline. Pandas prepares experiment exports, not per-request data processing. NetworkX checks prerequisite cycles and computes graph layout; Plotly renders small graphs and learning timelines from Python. Pydantic validates model responses. Gemini supplies judgments and feedback; no locally trained classifier is claimed.

## Request reliability

Persist a submission with a unique token and pending status before inference. Claim pending work atomically; do not hold a database transaction over the API call. A bounded synchronous service performs inference, then atomically writes evaluation and evidence. Refresh uses POST/redirect/GET and cannot duplicate evidence. Failure records a category and offers explicit retry; abandoned processing claims expire. Keep evaluations append-only and select an active version explicitly. Enforce ownership in database queries on every route.

Start with one local worker. Load embeddings and index lazily once per process; avoid duplicated heavyweight workers on a small laptop. Offline management commands handle ingestion and batch experiments. Add a background worker only if measured concurrent demand requires it. Production needs HTTPS, a supported WSGI server, static-file serving, database backups, DEBUG=false, host restrictions, secure cookies and secret rotation; deployment is outside this planning phase.

## Planned structure (not created yet)

```text
ConceptLens/
  manage.py
  config/                 # settings, urls, wsgi
  accounts/               # User based on AbstractUser, profile, cohort access
  learning/               # concepts, content, questions, attempts, dashboards
    services/             # assessment, adaptation, evidence, analytics
    management/commands/  # ingest_corpus, seed_demo
  ai/                     # plain Python package: client, schemas, retrieval, prompts
    prompts/              # immutable versioned prompt files and manifests
  experiments/            # benchmark models, metrics, staff result views
    management/commands/  # run_evaluation, export_results
  templates/              # base, registration, learning, experiments
  static/                 # CSS and packaged Plotly assets
  tests/                  # permissions, service contracts, retrieval, integration
  data/                   # licensed corpus manifests and synthetic fixtures
  var/                    # ignored indexes and local run artifacts
  docs/
  PROMPT_HISTORY.md
  requirements.txt
  .env.example            # names only, no credentials
```

Challenges: Windows FAISS wheel compatibility is checked first; use a compatible Python/wheel combination or document WSL setup if necessary. API rate limits require bounded backoff and run budgets. Small data makes statistical claims weak; report counts and uncertainty. Model output and source text are untrusted: no tool execution, HTML trust or dynamic SQL. Index rebuilds write a new version then switch a manifest atomically; mismatch between model, dimensions and corpus prevents loading.

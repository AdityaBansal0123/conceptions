# Seven-day implementation roadmap

This is a future plan, not authorization to start coding. Planning phase acceptance: nine requested documents plus prompt history exist, four ATRISI pages inspected with limits recorded, architecture/schema/pipeline/metrics defined, priorities and uncertainty explicit. Stop after this phase.

| Day / phase | Work and time budget | Exit criteria |
|---|---|---|
| 1: Foundation | 2h dependency spike; 3h Django/auth/schema; 2h content outline | CPU embedding + FAISS import works; one configured Gemini request validates or access limitation is documented; migrations and login work; cross-user access is denied |
| 2: Content and retrieval | 4h questions/corpus; 3h indexing and baseline | 8 concepts, 12 base questions and 12 follow-ups reviewed; source permissions recorded; versioned index loads; labeled retrieval queries produce measured Recall@4 |
| 3: Core evaluator | 4h client/schema/validation; 3h assessment UI and persistence | Canonical fixture works; live output measured; duplicate submission cannot duplicate evidence; timeout, invalid JSON and quota failure preserve input |
| 4: Adaptation and evidence | 3h follow-up rules; 3h student history/revision/graph; 1h checks | One full base→feedback→transfer journey works; session cap enforced; graph/table agree; repeated same-family answers do not count as new transfer evidence |
| 5: Experiments | 3h finish 96 labels/review; 4h runner, variants and metrics | Family-separated splits frozen; comparison exports include failures, hashes, support and latency; no fabricated results; limited reviewer availability disclosed |
| 6: Educator and polish | 3h cohort/review; 2h lab results UI; 2h demo/accessibility | Assigned-cohort isolation tested; corrections auditable; synthetic demo labeled; mobile/keyboard flows usable; empty/error states complete |
| 7: Verification and handoff | 3h integration/security tests; 2h final benchmark; 2h setup instructions and rehearsal | Clean install rehearsed; primary journey passes; benchmark targets assessed honestly; API cost/latency and limitations reported; PostgreSQL migration smoke test before any production-readiness claim |

Tests should target consequential behavior: permission boundaries, independent labels, citation validation, malformed responses, idempotency, retry behavior, evidence aggregation, split leakage and human-review precedence. Mock provider failures deterministically; maintain a separate opt-in live smoke check. Never make unit tests depend on network calls.

Critical path: environment → reviewed rubric/content → retrieval → evaluator → reliable persisted journey → benchmark → demo. Content annotation can exceed the schedule. If behind, cut second-model comparison, elaborate graph interactions and prompt editing UI first; retain a simple graph/table, command-line experiment runner and staff results view. Never cut permission checks, provenance, failure handling or honest reporting. If 96 cases cannot be reviewed, release a smaller explicitly labeled pilot benchmark and record the missed target.

Later phase gates: expanded subjects require reviewed question families and new held-out tests; a real learner pilot requires consent, retention rules and human review; production requires PostgreSQL, deployment checks, backup/restore testing and operational budget. Advanced mastery models require longitudinal data and independent validation. Public deployment and communication with ATRISI are not part of this authorization.

Next-prompt decisions: accept the proposed narrow domain; identify API key availability and maximum spend; identify a human reviewer; state whether the deliverable is local or hosted. Defaults are local demo, synthetic users, no paid usage, and transparent single-author evaluation if review is unavailable.

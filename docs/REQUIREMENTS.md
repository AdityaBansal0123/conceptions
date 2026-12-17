# Requirements

Roles: student owns attempts; educator sees only assigned cohort records; staff manages content and experiments; recruiter sees synthetic demonstration data only. Educator privileges are assigned by staff, never self-selected during signup.

| ID | Capability and internal behavior | Priority / acceptance |
|---|---|---|
| F01 | Django authentication, minimal profile, session logout | Essential: unauthorized requests cannot access another student's records |
| F02 | Start assessment, answer and reasoning fields, submit once, resume history | Essential: durable submission survives evaluator failure |
| F03 | Independent answer and reasoning labels; deterministic disagreement flag | Essential: provided 95% example yields correct answer / incorrect reasoning in the reviewed fixture; live results are measured separately |
| F04 | Map explanation evidence to a controlled misconception taxonomy | Essential: no claim from missing evidence alone; uncertain cases can abstain |
| F05 | Retrieve reviewed passages, record source IDs, ground feedback | Essential: citations resolve to retrieved chunks and source versions |
| F06 | Explain error with one concrete counterexample and select a reviewed follow-up | Essential: no unreviewed generated question enters scored progress |
| F07 | NetworkX prerequisite map colored by evidence status; Plotly hover and accessible table | Thin MVP: graph and table show identical data |
| F08 | Select revision links by unresolved misconceptions and prerequisite gaps | Essential: every recommendation exposes its evidence and source |
| F09 | Student dashboard: recent results, concepts needing practice, next step | Essential: no unsupported mastery percentage |
| F10 | Educator cohort counts, misconception frequencies and review queue | Essential: show denominators, missing evaluations and cohort scope |
| F11 | Immutable attempts, evaluation versions, sources and review trail | Essential: re-evaluation never overwrites old evidence |
| F12 | Model laboratory compares configured Gemini models when available | Optional second model; essential single-model run provenance |
| F13 | Prompt laboratory runs controlled versions on frozen cases | Essential offline command plus staff results page; no web job queue |
| F14 | Recruiter walkthrough with seeded synthetic persona and canonical example | Essential: recorded/live badges and reset isolated to demo data |

Nonfunctional acceptance: server-rendered responsive pages at 360px and desktop; keyboard navigation; text labels alongside chart colors; passwords handled by Django; CSRF protection; secrets in environment; escaped student/model text; bounded inputs (initially 500 characters answer, 3,000 reasoning); per-user submission limits; staff-only ingestion; no arbitrary URL fetching. Initial service objective is p95 evaluation under 30 seconds on a measured warm sample, a target rather than a guarantee. Set a 30-second overall inference deadline; failed requests remain retryable.

Data policy proposal for a demo: use synthetic learners; do not send names or email to Gemini. Tell learners before submission that answer text goes to an external provider. Real student pilots require an agreed retention/deletion policy and provider data-handling review first. Suggested pilot retention is 90 days, subject to institutional approval. Delete learner-linked records and derived exports on account deletion; backup expiry must be documented before deployment.

No FastAPI, React, Next.js, Node.js, TypeScript or separate frontend server. Minimal JavaScript is limited to Plotly's packaged renderer and necessary progressive enhancement. No AI-authorship judgments, automatic punitive grading or claims that a correct explanation proves understanding.

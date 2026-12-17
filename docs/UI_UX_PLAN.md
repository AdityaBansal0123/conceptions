# Pages and user journeys

Visual direction: neutral background, dark readable text, one restrained accent, generous spacing, mobile-first CSS, persistent page title and one primary action. Labels describe evidence rather than rank learners. Error messages preserve input. Charts always have an equivalent table and show sample size, dates and missing data.

| Route | Page and purpose |
|---|---|
| / | Product explanation and start/demo actions |
| /accounts/login/, /accounts/signup/ | Django-backed authentication |
| /profile/ | Minimal editable profile, account data controls |
| /dashboard/ | Next practice action, recent evidence, unresolved concepts |
| /assessments/new/ | Topic and short session introduction |
| /assessments/<id>/question/ | One question, separate answer and explanation fields |
| /attempts/<id>/ | Answer label, reasoning label, evidence quote, feedback, source and follow-up |
| /history/ | Filterable chronological attempts and immutable details |
| /concepts/ | Small prerequisite graph plus accessible concept list |
| /revision/ | At most three prioritized concept/source cards |
| /educator/ | Assigned cohort counts, frequent misconceptions, review queue |
| /educator/reviews/<id>/ | Original response, AI labels, sources and correction form |
| /lab/ | Staff-only combined prompt/model experiment results |
| /lab/runs/<id>/ | Metrics, confusion matrix, failures, prompt diff and provenance |
| /demo/ | Synthetic guided walkthrough, clearly labeled recorded or live |
| /admin/ | Staff content review and cohort management |

Student: sign in → short assessment → explain reasoning → review separate judgments → answer transfer question → see evidence history and recommended reading. First-time dashboard says “No evidence yet.” API failure says evaluation is unavailable and offers retry; it never displays a guessed result. Incomplete reasoning prompts clarification without accusation.

Educator: open assigned cohort → inspect misconception count with evaluated-student denominator → open authorized attempt → correct a judgment with explanation. Updated derived views use the correction while retaining original AI output. Cohort frequencies count unique learners; repeated attempts cannot inflate prevalence. Suppress small-group aggregates in a real pilot according to institutional policy.

Recruiter: open synthetic example → submit canonical correct-answer/wrong-reasoning response → inspect counterexample and follow-up → see concept evidence → open recorded experiment evidence. A recorded fixture must be labeled even when it matches a live response. Demo is isolated from real accounts; public demo must be rate-limited and reset only its own data.

Graph: a maximum of about eight concepts, prerequisite arrows, hover description and evidence label. NetworkX determines layout; Plotly supplies interaction with bundled JavaScript, no separate frontend build. Click-through can be ordinary links in the adjacent table. Timeline compares answer and reasoning labels by attempt; do not draw a smooth mastery curve from sparse categorical evidence.

Lab screens are not student navigation items. Navigation for students: Dashboard, Practice, Concepts, History; revision sits on dashboard/concept pages. Educators add Cohort; staff add Lab. This keeps fourteen capabilities from becoming fourteen competing menu items.

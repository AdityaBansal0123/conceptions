# ConceptLens

**Measuring understanding beyond correct answers.** Planning baseline: 16 December 2026. No application implementation is authorized in this phase.

ConceptLens evaluates a student's final answer and explanation separately, identifies supported misconceptions, provides a counterexample, and collects fresh evidence through a follow-up. Its claim is evidence about expressed reasoning, not direct access to understanding, intent, memorization, or AI use. It is formative feedback, not a high-stakes grading or cheating detector.

## ATRISI research and alignment

Sources inspected on 16 December 2026:

| Source | Observed positioning | Proposed alignment (our interpretation) |
|---|---|---|
| [ATRISI home](https://atrisi.org/) | Applied research, enablement, platforms, and evidence of capability | Demonstrate a usable assessment workflow and measured failure cases |
| [Platforms](https://atrisi.org/platforms) | Platforms support institutional transformation | Produce reusable learning records; no integration is assumed |
| [Ecosystem](https://atrisi.org/ecosystem) | TWAI covers learning, teaching, assessment and evidence; JoaLLM covers knowledge, memory and governance | ConceptLens is closest to an education assessment pilot, with traceable evidence for educators |
| [ML/AI internship](https://atrisi.org/collaborate/ml-ai-intern) | ML workflows, evaluation and AI-native features | Show retrieval, structured evaluation, controlled prompt experiments and engineering judgment |

Research limitations: the retrieved platforms page displayed “No platforms found”; the internship page exposed an introduction but no detailed role description. Do not infer specific platform APIs, hiring criteria, challenge rules, partnerships or deployment maturity from these pages. ConceptLens is an independent proposal, not an endorsed ATRISI product.

## Product hypothesis and scope

Hypothesis: evaluating reasoning separately reveals errors that answer-only scoring misses. A second hypothesis is that targeted feedback improves performance on new transfer questions. Both require testing; neither is an established result of this project.

Seven-day scope: English-language introductory ML evaluation, approximately 8 concepts, 12 reviewed base questions, 12 reviewed follow-ups, and a small cited corpus. Focus on accuracy, imbalance, precision/recall, thresholds, generalization, overfitting, leakage and validation splits. Target a solo developer working about 6–8 focused hours daily; content review and environment setup are the main schedule risks.

Essential: authentication, separate judgments, misconception feedback, grounded citations, bounded follow-ups, history, simple student/educator views, reproducible experiments, honest demo mode. Simplify graph and revision into views of the same concept evidence. Combine model and prompt laboratories in one staff-only page. Defer unrestricted question generation, multi-subject support, fine-tuning, autonomous agents, LMS integrations, complex mastery models and live institutional deployment.

## Feasibility and decisions

A CPU laptop with a planning budget of 8 GB RAM and local disk should support this small corpus; measure actual memory and latency on the user's machine. Gemini inference requires network access and a valid key. Free quotas and model availability are not guaranteed. Use configurable model IDs, no paid calls without an explicit budget, and clearly labeled recorded examples if access fails.

All requested technologies have bounded roles described in SYSTEM_ARCHITECTURE.md. No GPU, separate frontend, task broker or vector database is necessary. FAISS is educationally useful here but not required by the data scale; retain it because it is a requested technology.

Attention for the next phase: confirm the narrow ML topic scope, available API access/budget, access to a second human reviewer, and whether public deployment is required. These do not block planning. A seven-day demo cannot establish durable learning gains or broad accuracy.

## Documentation map

- REQUIREMENTS.md: scope, feature behavior and constraints.
- SYSTEM_ARCHITECTURE.md / DATABASE_DESIGN.md: components and persistence.
- AI_PIPELINE.md / PROMPT_ENGINEERING_STRATEGY.md: retrieval and inference.
- EVALUATION_STRATEGY.md: datasets, metrics and experiment rules.
- UI_UX_PLAN.md / DEVELOPMENT_ROADMAP.md: journeys and delivery gates.
- ../PROMPT_HISTORY.md: instructions and decisions across phases.

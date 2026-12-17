# Database design

Use Django migrations, integer primary keys, timezone-aware timestamps and foreign keys. Start with a minimal AbstractUser subclass before initial migrations. Tables below specify planned fields; lengths and indexes will be enforced in implementation. JSON fields hold versioned configuration and rubric payloads, not core relationships.

| Entity | Main fields and relationships |
|---|---|
| User / Profile | Django identity; Profile one-to-one user, display_name, learning_goal; roles through Groups |
| Cohort / Membership | Cohort name; Membership cohort FK, user FK, role student/educator; unique pair |
| Concept | unique slug, name, description |
| ConceptEdge | prerequisite FK Concept, dependent FK Concept; unique pair, disallow self-edge; service rejects cycles |
| Misconception | unique code, concept FK, description, distinguishing evidence |
| SourceDocument | title, URL, license/permission note, retrieval_date, version, checksum, approved status |
| Chunk | document FK, ordinal, text, heading, checksum; unique document-version ordinal |
| IndexBuild | corpus hash, embedding model/revision, dimension, normalization, index path, manifest hash, created_at |
| Question | family_id, version, text, expected_answer, rubric JSON, difficulty, kind base/followup, approved; unique family/version |
| QuestionConcept | question FK, concept FK, required boolean; unique pair |
| QuestionMisconception | question FK, misconception FK, counterexample, followup_question FK nullable; reviewed mapping |
| AssessmentSession | student FK, cohort FK nullable, started/completed timestamps, status, demo boolean |
| Attempt | session FK, question FK, parent_attempt FK nullable, answer, reasoning, submission_token unique, submitted_at, status |
| PromptVersion | unique name/version, strategy, template path, content hash, output_schema_version, example_set_hash |
| Evaluation | attempt FK, version, prompt FK, model_id, parameters JSON, answer_label, reasoning_label, disagreement flag, feedback, abstention_reason, status, latency_ms, usage JSON, index_build FK nullable; unique attempt/version |
| EvaluationMisconception | evaluation FK, misconception FK, evidence quote, short justification; unique pair |
| EvaluationCitation | evaluation FK, chunk FK, rank, similarity, used_in_feedback; unique pair |
| ConceptEvidence | evaluation FK, concept FK, demonstrated/needs_practice/insufficient, justification; unique pair |
| Review | evaluation FK, reviewer FK, corrected labels, correction explanation, created_at; append-only |
| BenchmarkCase | dataset_version, family_id, question FK, synthetic answer/reasoning, gold labels, gold misconception IDs JSON, gold chunk IDs JSON, split, annotation metadata |
| ExperimentRun | dataset hash, prompt FK, model config JSON, index build FK nullable, code revision, start/end, status, seed where supported, aggregate metrics JSON |
| ExperimentPrediction | run FK, case FK, repeat number, predicted structured payload, error, latency, usage; unique run/case/repeat |

Relationships: user → sessions → attempts → evaluations → evidence/citations/misconceptions. Questions and concepts are many-to-many. Sources own chunks; an index manifest maps stable chunk IDs to vector positions. Experiments use separate synthetic cases and never alter student history.

Indexes: Attempt(session, submitted_at), Evaluation(attempt, version), ConceptEvidence(concept, evaluation), Membership(user, cohort), BenchmarkCase(dataset_version, split), ExperimentPrediction(run, case). Query cohort authorization before aggregates as well as detail views.

Protect published questions, prompt versions, source versions and concepts referenced by evaluations from routine deletion; create new versions instead of edits. Deleting a learner cascades through sessions, attempts, evaluations and evidence; remove linked review records and learner exports too. Cohort deletion sets session cohort null after access is removed. Experiment records are synthetic and independent. An explicit retention purge must handle backups separately.

Evaluation labels: answer correct/incorrect/partially_correct/ungradable; reasoning sound/partially_sound/incorrect/insufficient. Disagreement is true only for correct plus incorrect. A partial explanation is not automatically a misconception. Active evaluation selection and educator overrides are computed with an explicit precedence rule (latest human review, otherwise designated successful evaluation); historical charts disclose re-evaluations.

Store no numeric mastery probability. Current concept status derives from latest valid evidence; “demonstrated twice” requires two distinct question families, at least one transfer question. Keep counts and dates visible. Repeated retries and re-evaluations do not count as independent observations.

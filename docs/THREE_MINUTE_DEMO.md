Current provider update: new live assessments default to Groq. Earlier Gemini references below describe the historical adapter; the same scoring and validation flow now supports Groq. Live measurements remain pending. Offline interview steps and fixture labels are unchanged. See README for secure Groq setup.

# Three-minute ConceptLens demo

Prepare: migrate, seed_progress, generate the Phase 6 fixture report, create a staff user, and start Django using the README commands. Keep staff credentials ready. No Gemini credentials are required.

**0:00?0:45 ? Student assessment.** Open `/demo/`. Explain that this visitor session is an isolated offline recruiter demo. Answer Yes and enter: ?95% accuracy always means the model is overfitting.? Submit. Point out Correct answer versus Incorrect reasoning and the exact evidence quote. Explain that predicting all 95 negative and 5 positive cases as negative gives 95% accuracy but zero positive recall.

**0:45?1:30 ? Transfer and progress.** Open the reviewed factory follow-up. Answer `0%` and explain: ?It misses all 20 faulty items. Majority-class accuracy does not prove overfitting; we need performance on unseen data.? Show the side-by-side attempts and progress status. One correct follow-up shows evidence of understanding, not mastery. Open /demo/history/ and click each question title to reopen BOTH attempts, confirming Correct/Incorrect and Correct/Correct.

**1:30?2:05 ? Explain the boundary.** Offline demo results use reviewed deterministic rules. Live Gemini validates independent labels, exact evidence and allowed misconceptions; RAG validates citations. Sources appear only when actually cited. Unsupported responses are ungradable and failed live evaluations preserve the submission. Demo records never enter real student history.

**2:05?3:00 ? Prompt Lab.** Visit `/accounts/login/?next=/lab/` and sign in as staff. Show the single comparison table and expected-versus-actual example. Emphasize ?Live evaluation pending? and ?Fixture metrics ? NOT real benchmark results.? Explain separate answer/reasoning macro F1, binary TP/FP/FN counts and failures. The experiment changes only retrieved context, freezes configurations before held-out use, and refuses fixture-based selection. End by stating that the tiny synthetic labels need independent review and no Gemini performance gain has been established.


Interview explanation: Django validates the form and owner, saves the Attempt before evaluation, calls a Python service, saves validated output and redirects to a template. Gemini receives separate answer/reasoning definitions and a rubric; Python validates evidence and misconception IDs and calculates the combined flag. FAISS searches CPU Sentence Transformer embeddings for cited passages; citations are checked against the retrieved set.

Prompt change: V2 baseline to V2 RAG adds retrieved context with identical examples and settings. Authored fixtures show reasoning macro F1 0.286 versus 0.822, NOT a measured Gemini improvement. The deliberately failing canonical fixture predicts Correct/Correct instead of Correct/Incorrect. Show this expected-versus-actual example in the Lab. Live results and independent label review remain pending. Phase 7 passed 65 tests and 3 browser checks, including reopening history; this validates software behavior, not classroom effectiveness.

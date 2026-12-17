"""Optional tests requiring a real built index/model. No downloads or Gemini calls."""
from pathlib import Path
from django.test import SimpleTestCase, TestCase, override_settings
from django.conf import settings
from ai.retrieval import retrieve, load_build, RetrievalUnavailable
from learning.management.commands.check_retrieval import retrieval_report


class LocalRetrievalTests(SimpleTestCase):
    def test_95_accuracy_retrieves_imbalance_and_recall(self):
        passages, provenance = retrieve('Can a machine learning model with 95% accuracy still be a poor model?')
        self.assertTrue({'cl-imbalance-v1', 'cl-recall-v1'} <= {p['id'] for p in passages})
        self.assertEqual(provenance['status'], 'retrieved')
        self.assertEqual(provenance['k'], 4)

    def test_local_relevance_queries(self):
        report = retrieval_report()
        self.assertEqual(report['query_count'], 4)
        self.assertGreaterEqual(report['macro_recall_at_k'], .75)

    def test_stale_corpus_fingerprint_rejected(self):
        import json
        pointer = json.loads((Path(settings.CONCEPTLENS_INDEX_DIR) / 'current.json').read_text())
        with self.assertRaises(ValueError):
            load_build(str(Path(settings.CONCEPTLENS_INDEX_DIR) / pointer['build']), pointer['manifest_hash'], 'wrong-corpus-hash')


@override_settings(CONCEPTLENS_PROVIDER='gemini', CONCEPTLENS_EVALUATOR='live', CONCEPTLENS_PROMPT_VERSION='v2-rag',
                   GEMINI_MODEL='test-model', GEMINI_API_KEY='test-key', CONCEPTLENS_LIVE_CALL_BUDGET=10)
class RealRetrievalFlowTests(TestCase):
    def test_full_flow_real_retrieval_mocked_gemini(self):
        from io import StringIO
        from unittest.mock import AsyncMock, patch
        from django.contrib.auth import get_user_model
        from django.core.management import call_command
        from learning.models import Attempt
        from learning.test_rag import cited_output, response
        from learning.demo_content import WRONG
        call_command('seed_live', stdout=StringIO())
        user = get_user_model().objects.create_user('real-retrieval-student')
        self.client.force_login(user)
        form = self.client.get('/practice/').context['form']
        with patch('ai.gemini.request_json', new_callable=AsyncMock, return_value=response(cited_output())) as request:
            result = self.client.post('/practice/', {'submission_token': form.initial['submission_token'],
                'answer': 'Yes', 'reasoning': WRONG})
        attempt = Attempt.objects.get(student=user)
        self.assertEqual(attempt.status, 'complete')
        ids = {p['id'] for p in attempt.evaluation.provenance['retrieved_passages']}
        self.assertTrue({'cl-imbalance-v1', 'cl-recall-v1'} <= ids)
        self.assertTrue(attempt.evaluation.correct_answer_wrong_reasoning)
        page = self.client.get(result.url)
        self.assertContains(page, 'Sources used')
        self.assertContains(page, 'cl-imbalance-v1')
        self.assertEqual(request.await_count, 1)

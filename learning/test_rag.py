import json
import tempfile
from io import StringIO
from pathlib import Path
from unittest.mock import AsyncMock, patch
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import SimpleTestCase, TestCase, override_settings
from ai.gemini import evaluate_live, prompt_text
from ai.metrics import summarize, paired_observation
from ai.retrieval import corpus, retrieve, RetrievalUnavailable, load_build
from ai.rubrics import RUBRICS
from ai.schemas import validate_judgment, InvalidOutput
from learning.models import Attempt, Evaluation, Question
from learning.demo_content import WRONG


def cited_output(ids=None, feedback=None):
    return json.dumps({'answer_label': 'Correct', 'reasoning_label': 'Incorrect',
        'misconception_id': 'high-accuracy-overfitting-v1', 'evidence_quote': WRONG,
        'feedback': feedback or 'Class imbalance can hide missed positives [cl-imbalance-v1].',
        'cited_passage_ids': ['cl-imbalance-v1'] if ids is None else ids})


def response(raw):
    return {'candidates': [{'finishReason': 'STOP', 'content': {'parts': [{'text': raw}]}}]}


class RetrievalContractTests(SimpleTestCase):
    def test_corpus_metadata_and_no_fixture_leakage(self):
        passages, fingerprint = corpus()
        self.assertEqual(len(passages), 6)
        self.assertEqual(len(fingerprint), 64)
        text = ' '.join(p['text'] for p in passages)
        cases = json.loads((Path(settings.BASE_DIR) / 'ai/dev_cases.json').read_text())
        for case in cases:
            self.assertNotIn(case['reasoning'], text)
        self.assertNotIn('95%', text)
        self.assertNotIn('answer_label', text)

    def test_missing_index_fails_without_loading_model(self):
        with tempfile.TemporaryDirectory() as root, override_settings(CONCEPTLENS_INDEX_DIR=root), patch('ai.retrieval.load_build') as load:
            with self.assertRaises(RetrievalUnavailable):
                retrieve('A question')
            load.assert_not_called()

    def test_citation_contract(self):
        rubric = RUBRICS['accuracy-v1']
        result = validate_judgment(cited_output(), WRONG, rubric, ['cl-imbalance-v1'])
        self.assertEqual(result.cited_passage_ids, ['cl-imbalance-v1'])
        for raw, available in [
            (cited_output(), []),
            (cited_output(['cl-imbalance-v1', 'cl-imbalance-v1']), ['cl-imbalance-v1']),
            (cited_output(['invented-id']), ['cl-imbalance-v1']),
            (cited_output(feedback='No marker here.'), ['cl-imbalance-v1']),
            (cited_output([], 'Invented marker [cl-recall-v1].'), ['cl-recall-v1']),
        ]:
            with self.subTest(raw=raw), self.assertRaises(InvalidOutput):
                validate_judgment(raw, WRONG, rubric, available)

    def test_metrics_failure_denominators_and_observation(self):
        gold = {'answer_label': 'Correct', 'reasoning_label': 'Incorrect'}
        rows = [
            {'case_id': 'a', 'expected': gold, 'prediction': gold, 'latency_ms': 2},
            {'case_id': 'b', 'expected': gold, 'error': 'TimeoutError', 'latency_ms': 3},
            {'case_id': 'c', 'expected': {'answer_label': 'Correct', 'reasoning_label': 'Correct'}, 'prediction': gold, 'latency_ms': 4},
        ]
        summary = summarize(rows)
        self.assertEqual(summary['correct_answer_wrong_reasoning']['tp'], 1)
        self.assertEqual(summary['correct_answer_wrong_reasoning']['fp'], 1)
        self.assertEqual(summary['correct_answer_wrong_reasoning']['fn'], 1)
        self.assertEqual(summary['correct_answer_wrong_reasoning']['precision'], .5)
        self.assertEqual(summary['correct_answer_wrong_reasoning']['recall'], .5)
        self.assertEqual(summary['reasoning_accuracy'], 1/3)
        self.assertEqual(paired_observation(rows[0], rows[0])['outcome'], 'no_difference_in_label_accuracy')
        self.assertEqual(paired_observation(rows[1], rows[0])['outcome'], 'unavailable_due_to_request_or_validation_failure')


@override_settings(CONCEPTLENS_PROVIDER='gemini', CONCEPTLENS_EVALUATOR='live', CONCEPTLENS_PROMPT_VERSION='v2-rag',
    GEMINI_API_KEY='test-key', GEMINI_MODEL='test-model', CONCEPTLENS_LIVE_CALL_BUDGET=30)
class RagFlowTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_live', stdout=StringIO())
        cls.student = get_user_model().objects.create_user('rag-student', password='Test-phrase-782!')

    def setUp(self):
        self.client.force_login(self.student)
        self.passages = [p for p in corpus()[0] if p['id'] in ('cl-imbalance-v1', 'cl-recall-v1')]

    def submit(self, url='/practice/', answer='Yes', reasoning=WRONG):
        page = self.client.get(url)
        data = {'submission_token': page.context['form'].initial['submission_token'], 'answer': answer, 'reasoning': reasoning}
        result = self.client.post(url, data)
        return Attempt.objects.get(pk=int(result.url.split('/')[2])), data

    @patch('ai.gemini.request_json', new_callable=AsyncMock)
    @patch('learning.services.retrieve')
    def test_full_95_flow_with_sources_history_and_followup(self, retrieval, request):
        retrieval.return_value = self.passages, {'status': 'retrieved', 'k': 4}
        request.return_value = response(cited_output())
        attempt, data = self.submit()
        self.assertTrue(attempt.evaluation.correct_answer_wrong_reasoning)
        self.assertEqual(attempt.evaluation.evidence_quote, WRONG)
        page = self.client.get(f'/attempts/{attempt.pk}/')
        self.assertContains(page, 'Sources used')
        self.assertContains(page, self.passages[0]['source_url'])
        self.assertContains(page, 'Live Gemini with retrieved knowledge')
        self.assertEqual([p['id'] for p in attempt.evaluation.provenance['sources_used']], ['cl-imbalance-v1'])
        self.client.post('/practice/', data)
        self.assertEqual(request.await_count, 1)
        correct = json.loads(cited_output([], 'All actual positives were missed.'))
        correct.update(reasoning_label='Correct', misconception_id=None, evidence_quote='')
        request.return_value = response(json.dumps(correct))
        child, _ = self.submit(f'/attempts/{attempt.pk}/follow-up/', '0%', 'All positives were missed.')
        self.assertEqual(child.parent_id, attempt.pk)
        self.assertEqual(child.question.slug, 'positive-recall-v1')
        self.assertEqual(len(self.client.get('/history/').context['page']), 2)
        other = get_user_model().objects.create_user('other-rag')
        self.client.force_login(other)
        self.assertEqual(self.client.get(f'/attempts/{attempt.pk}/').status_code, 404)

    @patch('ai.gemini.request_json', new_callable=AsyncMock)
    @patch('learning.services.retrieve', side_effect=RetrievalUnavailable('missing'))
    def test_unavailable_retrieval_accurate_live_fallback(self, retrieval, request):
        request.return_value = response(cited_output([], 'High accuracy alone does not prove overfitting.'))
        attempt, _ = self.submit()
        self.assertEqual(attempt.evaluation.evaluator_version, 'gemini-v2-baseline')
        self.assertEqual(attempt.evaluation.provenance['retrieval']['status'], 'fallback')
        self.assertEqual(attempt.prompt_version, 'v2-rag')
        self.assertContains(self.client.get(f'/attempts/{attempt.pk}/'), 'Retrieval unavailable: Live Gemini baseline')
        self.assertNotContains(self.client.get(f'/attempts/{attempt.pk}/'), 'Sources used')

    @patch('ai.gemini.request_json', new_callable=AsyncMock)
    @patch('learning.services.retrieve')
    def test_invalid_citation_is_failure_not_baseline(self, retrieval, request):
        retrieval.return_value = self.passages, {'status': 'retrieved'}
        request.return_value = response(cited_output(['cl-precision-v1'], 'Feedback [cl-precision-v1].'))
        with self.assertLogs('learning.services', level='ERROR'):
            attempt, _ = self.submit()
        self.assertEqual(attempt.status, 'failed')
        self.assertEqual(attempt.reasoning, WRONG)
        self.assertFalse(Evaluation.objects.exists())
        self.assertEqual(request.await_count, 1)
        self.assertContains(self.client.get(f'/attempts/{attempt.pk}/'), 'Retry evaluation')

    @override_settings(CONCEPTLENS_PROVIDER='gemini', CONCEPTLENS_EVALUATOR='offline', GEMINI_API_KEY='')
    @patch('learning.services.retrieve')
    @patch('ai.gemini.request_json')
    def test_offline_ignores_rag_setting_without_download(self, request, retrieval):
        attempt, _ = self.submit()
        self.assertEqual(attempt.status, 'complete')
        retrieval.assert_not_called()
        request.assert_not_called()

    @patch('ai.gemini.request_json', new_callable=AsyncMock)
    def test_only_passages_change_between_experiment_variants(self, request):
        request.return_value = response(cited_output([], 'High accuracy alone does not prove overfitting.'))
        question = Question.objects.get(slug='accuracy-v1')
        for version, passages in [('v2-baseline', []), ('v2-rag', self.passages)]:
            evaluate_live(question.text, RUBRICS[question.slug], 'Yes', WRONG, version, 'test-model', passages=passages)
        first, second = [call.args[1] for call in request.call_args_list]
        self.assertEqual(first['systemInstruction'], second['systemInstruction'])
        self.assertEqual(first['generationConfig'], second['generationConfig'])
        a = json.loads(first['contents'][0]['parts'][0]['text'])
        b = json.loads(second['contents'][0]['parts'][0]['text'])
        self.assertEqual(a.pop('retrieved_passages'), [])
        self.assertEqual(len(b.pop('retrieved_passages')), 2)
        self.assertEqual(a, b)

    @patch('learning.management.commands.compare_rag.retrieval_report', return_value={'status': 'measured_locally', 'macro_recall_at_k': 1.0})
    @patch('learning.management.commands.compare_rag.evaluate_live')
    def test_pending_rag_report_does_not_invent_observation(self, live, local):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / 'report.json'
            call_command('compare_rag', output=str(path), stdout=StringIO())
            report = json.loads(path.read_text())
        self.assertEqual(report['status'], 'pending')
        self.assertEqual(report['results'], {})
        self.assertIsNone(report['observed_case'])
        live.assert_not_called()

    @patch('learning.management.commands.compare_rag.retrieval_report', return_value={'status': 'measured_locally'})
    @patch('learning.management.commands.compare_rag.retrieve')
    @patch('learning.management.commands.compare_rag.evaluate_live')
    def test_comparison_reports_pair_and_counts(self, live, retrieval, local):
        retrieval.return_value = self.passages, {'status': 'retrieved'}
        def fake(question, rubric, answer, reasoning, version, model, **kwargs):
            raw = json.loads(cited_output([], 'Short feedback.'))
            raw.update(misconception_id=None, evidence_quote='')
            if version == 'v2-baseline':
                raw['reasoning_label'] = 'Correct'
            return validate_judgment(json.dumps(raw), reasoning, rubric, []), {}
        live.side_effect = fake
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / 'report.json'
            call_command('compare_rag', live=True, output=str(path), stdout=StringIO())
            report = json.loads(path.read_text())
        self.assertEqual(live.call_count, 12)
        self.assertEqual(report['case_count'], 6)
        self.assertEqual(report['observed_case']['outcome'], 'helped')
        self.assertEqual(report['results']['rag']['correct_answer_wrong_reasoning']['positive_case_count'], 2)
        self.assertEqual(report['results']['rag']['correct_answer_wrong_reasoning']['tp'], 2)
        self.assertEqual(report['results']['rag']['correct_answer_wrong_reasoning']['fp'], 4)

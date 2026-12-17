import json
import asyncio
import tempfile
from io import StringIO
from pathlib import Path
from unittest.mock import AsyncMock, patch
import httpx
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase, override_settings
from ai.gemini import evaluate_live, LiveUnavailable, prompt_text, request_json
from ai.rubrics import RUBRICS
from ai.schemas import validate_judgment, InvalidOutput
from .demo_content import WRONG
from .models import Attempt, Evaluation, LiveCallBudget, Question


def output(**changes):
    data = dict(answer_label='Correct', reasoning_label='Incorrect',
                misconception_id='high-accuracy-overfitting-v1', evidence_quote=WRONG,
                feedback='High accuracy alone does not establish overfitting.')
    return json.dumps({**data, **changes})


def envelope(raw=None, finish='STOP'):
    return {'candidates': [{'finishReason': finish, 'content': {'parts': [{'text': raw or output()}]}}],
            'modelVersion': 'mock-model-version', 'usageMetadata': {'totalTokenCount': 120}}


@override_settings(CONCEPTLENS_PROVIDER='gemini', CONCEPTLENS_EVALUATOR='live', GEMINI_API_KEY='fake-test-key', GEMINI_MODEL='test-model',
                   CONCEPTLENS_PROMPT_VERSION='v1', CONCEPTLENS_LIVE_CALL_BUDGET=20)
class LiveTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_live', stdout=StringIO())
        cls.user = get_user_model().objects.create_user('live-student', password='Test-phrase-782!')

    def setUp(self):
        self.client.force_login(self.user)

    def submit(self):
        page = self.client.get('/practice/')
        self.assertContains(page, 'submitting sends your answer')
        data = {'submission_token': page.context['form'].initial['submission_token'], 'answer': 'Yes', 'reasoning': WRONG}
        response = self.client.post('/practice/', data)
        return Attempt.objects.get(pk=int(response.url.split('/')[2])), data

    @patch('ai.gemini.request_json', new_callable=AsyncMock)
    def test_valid_live_result_and_duplicate(self, request):
        request.return_value = envelope()
        attempt, data = self.submit()
        self.assertEqual(attempt.status, 'complete')
        self.assertTrue(attempt.evaluation.correct_answer_wrong_reasoning)
        self.assertEqual(attempt.evaluation.evidence_quote, WRONG)
        self.assertEqual(attempt.evaluation.provenance['model_id'], 'test-model')
        self.assertEqual(attempt.evaluation.provenance['model_version'], 'mock-model-version')
        self.assertContains(self.client.get(f'/attempts/{attempt.pk}/'), 'Live Gemini')
        self.assertNotContains(self.client.get(f'/attempts/{attempt.pk}/'), 'Deterministic demo evaluator')
        self.client.post('/practice/', data)
        self.assertEqual(Attempt.objects.count(), 1)
        self.assertEqual(request.await_count, 1)
        self.assertEqual(LiveCallBudget.objects.get(pk=1).used, 1)

    @patch('ai.gemini.request_json', new_callable=AsyncMock)
    def test_invented_evidence_preserves_submission(self, request):
        request.return_value = envelope(output(evidence_quote='a sentence never submitted'))
        with self.assertLogs('learning.services', level='ERROR'):
            attempt, _ = self.submit()
        self.assertEqual(attempt.status, 'failed')
        self.assertEqual(attempt.reasoning, WRONG)
        self.assertEqual(attempt.failure_code, 'invalid_output')
        self.assertFalse(Evaluation.objects.exists())
        self.assertContains(self.client.get(f'/attempts/{attempt.pk}/'), 'Retry evaluation')

    @patch('ai.gemini.request_json', new_callable=AsyncMock)
    def test_timeout_persistence_and_retry_pins_live_mode(self, request):
        request.side_effect = TimeoutError()
        with self.assertLogs('learning.services', level='ERROR'):
            attempt, _ = self.submit()
        self.assertEqual(attempt.failure_code, 'timeout')
        self.assertEqual(attempt.reasoning, WRONG)
        request.side_effect = None
        request.return_value = envelope()
        with override_settings(CONCEPTLENS_EVALUATOR='offline', GEMINI_MODEL='changed-model'):
            self.client.post(f'/attempts/{attempt.pk}/retry/')
        attempt.refresh_from_db()
        self.assertEqual(attempt.status, 'complete')
        self.assertEqual(attempt.evaluation_mode, 'live')
        self.assertEqual(request.call_args.args[0], 'test-model')
        self.assertEqual(Attempt.objects.count(), 1)

    @patch('learning.services.evaluate_live')
    def test_submission_exists_before_live_evaluation(self, evaluate):
        def fail(*args):
            self.assertTrue(Attempt.objects.filter(reasoning=WRONG, status='pending').exists())
            raise TimeoutError()
        evaluate.side_effect = fail
        with self.assertLogs('learning.services', level='ERROR'):
            attempt, _ = self.submit()
        self.assertEqual(attempt.status, 'failed')

    @patch('ai.gemini.httpx.AsyncClient')
    def test_http_adapter_contract_and_errors(self, client):
        response = httpx.Response(200, json=envelope(), request=httpx.Request('POST', 'https://example.test'))
        connection = AsyncMock()
        connection.post.return_value = response
        client.return_value.__aenter__.return_value = connection
        result = asyncio.run(request_json('test-model', {'contents': []}))
        self.assertEqual(result['modelVersion'], 'mock-model-version')
        self.assertEqual(connection.post.call_args.kwargs['headers'], {'x-goog-api-key': 'fake-test-key'})
        self.assertTrue(connection.post.call_args.args[0].endswith('/models/test-model:generateContent'))
        connection.post.return_value = httpx.Response(429, request=httpx.Request('POST', 'https://example.test'))
        with self.assertRaises(httpx.HTTPStatusError):
            asyncio.run(request_json('test-model', {}))

    @patch('ai.gemini.request_json', new_callable=AsyncMock)
    def test_live_followup_remains_reviewed(self, request):
        request.return_value = envelope()
        parent, _ = self.submit()
        page = self.client.get(f'/attempts/{parent.pk}/follow-up/')
        self.assertEqual(page.context['question'].slug, 'positive-recall-v1')
        request.return_value = envelope(output(reasoning_label='Correct', misconception_id=None, evidence_quote=''))
        self.client.post(f'/attempts/{parent.pk}/follow-up/', {
            'submission_token': page.context['form'].initial['submission_token'],
            'answer': '0%', 'reasoning': 'None of the positives were found.'})
        child = Attempt.objects.get(parent=parent)
        self.assertEqual(child.evaluation_mode, 'live')
        self.assertEqual(child.status, 'complete')
        self.assertEqual(child.question_id, parent.question.followup_id)

    def test_validator_rejects_invalid_contracts(self):
        invalid = [output(misconception_id='unknown'), output(evidence_quote=''),
                   output(reasoning_label='Correct'), output(answer_label='Maybe'),
                   output(feedback=' '), output(extra_field=True), 'not JSON',
                   output(misconception_id=None), output(evidence_quote=WRONG.upper())]
        for raw in invalid:
            with self.subTest(raw=raw), self.assertRaises(InvalidOutput):
                validate_judgment(raw, WRONG, RUBRICS['accuracy-v1'])

    def test_valid_concise_ambiguous_and_other_misconception(self):
        for label in ['Correct', 'Ungradable']:
            result = validate_judgment(output(reasoning_label=label, misconception_id=None, evidence_quote=''),
                                       'Brief response', RUBRICS['accuracy-v1'])
            self.assertEqual(result.reasoning_label, label)
        result = validate_judgment(output(misconception_id='accuracy-equals-recall-v1', evidence_quote='accuracy equals recall'),
                                   'accuracy equals recall', RUBRICS['accuracy-v1'])
        self.assertEqual(result.misconception_id, 'accuracy-equals-recall-v1')

    @patch('ai.gemini.request_json', new_callable=AsyncMock)
    def test_missing_key_and_budget_never_fallback(self, request):
        for config in [{'GEMINI_API_KEY': ''}, {'CONCEPTLENS_LIVE_CALL_BUDGET': 0}]:
            with override_settings(**config), self.assertLogs('learning.services', level='ERROR'):
                attempt, _ = self.submit()
                self.assertEqual(attempt.status, 'failed')
                self.assertEqual(attempt.evaluation_mode, 'live')
        request.assert_not_called()
        self.assertFalse(Evaluation.objects.exists())

    @patch('ai.gemini.request_json', new_callable=AsyncMock)
    def test_budget_exhaustion(self, request):
        request.return_value = envelope()
        with override_settings(CONCEPTLENS_LIVE_CALL_BUDGET=1):
            self.submit()
            with self.assertLogs('learning.services', level='ERROR'):
                attempt, _ = self.submit()
        self.assertEqual(attempt.status, 'failed')
        self.assertEqual(request.await_count, 1)

    @patch('ai.gemini.request_json', new_callable=AsyncMock)
    def test_blocked_truncated_and_http_errors(self, request):
        for data in [{}, envelope(finish='MAX_TOKENS'), envelope(finish='SAFETY')]:
            request.return_value = data
            with self.assertLogs('learning.services', level='ERROR'):
                attempt, _ = self.submit()
            self.assertEqual(attempt.status, 'failed')
        request.side_effect = httpx.ReadTimeout('test')
        with self.assertLogs('learning.services', level='ERROR'):
            attempt, _ = self.submit()
        self.assertEqual(attempt.failure_code, 'timeout')

    @patch('ai.gemini.request_json', new_callable=AsyncMock)
    def test_prompt_experiment_only_changes_examples(self, request):
        request.return_value = envelope()
        q = Question.objects.get(slug='accuracy-v1')
        for version in ['v1', 'v2']:
            evaluate_live(q.text, RUBRICS[q.slug], 'Yes', WRONG, version, 'test-model')
        first, second = [call.args[1] for call in request.call_args_list]
        self.assertEqual(first['contents'], second['contents'])
        self.assertEqual(first['generationConfig'], second['generationConfig'])
        self.assertTrue(prompt_text('v2').startswith(prompt_text('v1')))
        cases = json.loads((Path(settings.BASE_DIR) / 'ai/dev_cases.json').read_text())
        shots = json.loads((Path(settings.BASE_DIR) / 'ai/prompts/v2_examples.json').read_text())
        self.assertFalse({c['reasoning'] for c in cases} & {c['reasoning'] for c in shots})
        self.assertNotIn(WRONG, prompt_text('v2'))
        self.assertNotIn('reasoning_examples', first['contents'][0]['parts'][0]['text'])

    def test_pending_comparison_never_calls_api(self):
        with tempfile.TemporaryDirectory() as directory, patch('ai.gemini.request_json') as request:
            path = Path(directory) / 'report.json'
            call_command('compare_prompts', output=str(path), stdout=StringIO())
            report = json.loads(path.read_text())
            self.assertEqual(report['status'], 'pending')
            self.assertEqual(report['case_count'], 6)
            self.assertEqual(report['results'], {})
            request.assert_not_called()

    @patch('learning.management.commands.compare_prompts.evaluate_live')
    def test_comparison_counts_failures_and_uses_same_cases(self, evaluate):
        def fake(question, rubric, answer, reasoning, version, model):
            if 'depends' in reasoning:
                raise InvalidOutput('schema_failure')
            return validate_judgment(output(reasoning_label='Correct', misconception_id=None, evidence_quote=''), reasoning, rubric), {}
        evaluate.side_effect = fake
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'report.json'
            call_command('compare_prompts', live=True, output=str(path), stdout=StringIO())
            report = json.loads(path.read_text())
        self.assertEqual(evaluate.call_count, 12)
        for stats in report['results'].values():
            self.assertEqual(stats['schema_failures'], 1)
            self.assertEqual(stats['case_count'], 6)
            self.assertAlmostEqual(stats['answer_accuracy'], 3/6)
            self.assertAlmostEqual(stats['reasoning_accuracy'], 1/6)
            self.assertIsNotNone(stats['failure_example'])

    @override_settings(CONCEPTLENS_PROVIDER='gemini', CONCEPTLENS_EVALUATOR='offline', GEMINI_API_KEY='')
    @patch('ai.gemini.request_json')
    def test_offline_with_no_credentials(self, request):
        page = self.client.get('/practice/')
        response = self.client.post('/practice/', {'submission_token': page.context['form'].initial['submission_token'],
                                                  'answer': 'Yes', 'reasoning': WRONG})
        self.assertContains(self.client.get(response.url), 'Offline demo')
        request.assert_not_called()

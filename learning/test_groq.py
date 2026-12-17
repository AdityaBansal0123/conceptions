import asyncio
from io import StringIO
from unittest.mock import AsyncMock, patch
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase, override_settings
from ai.groq import request_json
from .models import Attempt
from .demo_content import WRONG
from .test_live import output

@override_settings(CONCEPTLENS_PROVIDER='groq', GROQ_API_KEY='test-only', GROQ_MODEL='openai/gpt-oss-120b',
                   CONCEPTLENS_EVALUATOR='live', CONCEPTLENS_PROMPT_VERSION='v1', CONCEPTLENS_LIVE_CALL_BUDGET=10)
class GroqTests(TestCase):
    def setUp(self):
        call_command('seed_live', stdout=StringIO())
        self.client.force_login(get_user_model().objects.create_user('groq-student'))

    def submit(self):
        page = self.client.get('/practice/')
        self.assertContains(page, 'Live Groq')
        response = self.client.post('/practice/', {'submission_token': page.context['form'].initial['submission_token'],
            'answer': 'Yes', 'reasoning': WRONG})
        return Attempt.objects.get(), response

    @patch('ai.groq.request_json', new_callable=AsyncMock)
    def test_valid_result_and_pinned_provider(self, request):
        request.return_value = {'choices': [{'finish_reason': 'stop', 'message': {'content': output()}}], 'system_fingerprint': 'test-revision'}
        attempt, response = self.submit()
        self.assertEqual(attempt.status, 'complete')
        self.assertEqual(attempt.provider, 'groq')
        self.assertTrue(attempt.evaluation.correct_answer_wrong_reasoning)
        with override_settings(CONCEPTLENS_PROVIDER='gemini'):
            self.assertContains(self.client.get(response.url), 'Live Groq')
        payload = request.call_args.args[1]
        self.assertEqual(payload['model'], 'openai/gpt-oss-120b')
        self.assertEqual(payload['response_format']['type'], 'json_schema')
        self.assertTrue(payload['response_format']['json_schema']['strict'])

    @patch('ai.groq.request_json', new_callable=AsyncMock)
    def test_invented_quote_preserves_submission(self, request):
        request.return_value = {'choices': [{'finish_reason': 'stop', 'message': {'content': output(evidence_quote='invented')}}]}
        with self.assertLogs('learning.services', level='ERROR'):
            attempt, response = self.submit()
        self.assertEqual(attempt.failure_code, 'invalid_output')
        self.assertEqual(attempt.reasoning, WRONG)
        self.assertContains(self.client.get(response.url), 'Retry evaluation')

    @patch('ai.groq.request_json', new_callable=AsyncMock, side_effect=TimeoutError)
    def test_timeout(self, request):
        with self.assertLogs('learning.services', level='ERROR'):
            attempt, _ = self.submit()
        self.assertEqual(attempt.failure_code, 'timeout')
        self.assertEqual(attempt.answer, 'Yes')

    @override_settings(GROQ_API_KEY='')
    @patch('ai.groq.request_json', new_callable=AsyncMock)
    def test_no_key_no_call(self, request):
        with self.assertLogs('learning.services', level='ERROR'):
            attempt, _ = self.submit()
        self.assertEqual(attempt.failure_code, 'live_unavailable')
        request.assert_not_called()

    @patch('ai.groq.httpx.AsyncClient')
    def test_transport(self, factory):
        client = factory.return_value.__aenter__.return_value
        from unittest.mock import Mock
        response = Mock()
        response.json.return_value = {'choices': []}
        client.post = AsyncMock(return_value=response)
        asyncio.run(request_json('test', {'model': 'test'}))
        self.assertEqual(client.post.call_args.args[0], 'https://api.groq.com/openai/v1/chat/completions')
        self.assertEqual(client.post.call_args.kwargs['headers']['Authorization'], 'Bearer test-only')

    @patch('ai.groq.request_json', new_callable=AsyncMock)
    def test_rate_limit_preserves_submission_and_no_automatic_retry(self, request):
        import httpx
        request.side_effect = httpx.HTTPStatusError('rate limit', request=httpx.Request('POST', 'https://api.groq.com/'), response=httpx.Response(429))
        with self.assertLogs('learning.services', level='ERROR'):
            attempt, _ = self.submit()
        self.assertEqual(attempt.failure_code, 'rate_limited')
        self.assertEqual(attempt.reasoning, WRONG)
        self.assertEqual(request.await_count, 1)

    @patch('ai.groq.request_json', new_callable=AsyncMock)
    def test_strict_schema_does_not_bypass_citation_validation(self, request):
        from ai.groq import evaluate_live
        from ai.rubrics import RUBRICS
        from ai.schemas import InvalidOutput
        request.return_value = {'choices': [{'finish_reason': 'stop', 'message': {'content': output(cited_passage_ids=['invented'])}}]}
        with self.assertRaises(InvalidOutput):
            evaluate_live('question', RUBRICS['accuracy-v1'], 'Yes', WRONG, 'v2-rag', 'openai/gpt-oss-120b')

    def test_supported_prompt_names_fit_database_column(self):
        from ai.gemini import prompt_text
        field = Attempt._meta.get_field('prompt_version')
        for version in ['v1', 'v2', 'v2-baseline', 'v2-rag']:
            self.assertTrue(prompt_text(version))
            self.assertEqual(field.clean(version, None), version)

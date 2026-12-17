from unittest.mock import patch
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase, Client, override_settings
from django.urls import reverse
from .models import Attempt, Evaluation, Question, Misconception
from .demo_content import WRONG, SOUND, FOLLOWUP_SOUND
from .services import evaluate_demo


@override_settings(CONCEPTLENS_EVALUATOR='offline')
class AssessmentTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_demo', verbosity=0)
        cls.user = get_user_model().objects.create_user('student', password='Test-phrase-782!')
        cls.other = get_user_model().objects.create_user('other', password='Test-phrase-782!')

    def setUp(self):
        self.client.force_login(self.user)

    def submit(self, answer='Yes', reasoning=WRONG, url='/practice/'):
        page = self.client.get(url)
        token = page.context['form'].initial['submission_token']
        data = {'answer': answer, 'reasoning': reasoning, 'submission_token': token}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 302)
        attempt = Attempt.objects.get(pk=int(response.url.split('/')[2]))
        return attempt, data

    def test_canonical_and_exact_evidence(self):
        attempt, _ = self.submit(reasoning='Yes, because ' + WRONG + '.')
        self.assertEqual(attempt.evaluation.answer_label, 'Correct')
        self.assertEqual(attempt.evaluation.reasoning_label, 'Incorrect')
        self.assertEqual(attempt.evaluation.evidence_quote, WRONG)
        response = self.client.get(reverse('result', args=[attempt.pk]))
        self.assertContains(response, '0/5 = 0%')
        self.assertContains(response, 'Deterministic demo evaluator')

    def test_sound_case(self):
        attempt, _ = self.submit(reasoning=SOUND)
        self.assertEqual(attempt.evaluation.reasoning_label, 'Correct')
        self.assertEqual(attempt.evaluation.answer_label, 'Correct')
        self.assertIsNone(attempt.evaluation.misconception)

    def test_unknown_case_and_no_keyword_guessing(self):
        attempt, _ = self.submit('Maybe', 'I am not sure.')
        self.assertEqual(attempt.evaluation.answer_label, 'Ungradable')
        self.assertEqual(attempt.evaluation.reasoning_label, 'Ungradable')
        result = evaluate_demo(attempt.question, 'Yes', 'It is false that ' + WRONG)
        self.assertEqual(result['answer_label'], 'Correct')
        self.assertEqual(result['reasoning_label'], 'Ungradable')

    def test_judgments_independent(self):
        attempt, _ = self.submit('No', SOUND)
        self.assertEqual(attempt.evaluation.answer_label, 'Incorrect')
        self.assertEqual(attempt.evaluation.reasoning_label, 'Correct')

    def test_followup_and_history(self):
        parent, _ = self.submit()
        child, data = self.submit('0%', FOLLOWUP_SOUND, reverse('followup', args=[parent.pk]))
        self.assertEqual(child.parent_id, parent.pk)
        self.assertEqual(child.evaluation.reasoning_label, 'Correct')
        self.assertEqual(child.evaluation.answer_label, 'Correct')
        self.client.post(reverse('followup', args=[parent.pk]), data)
        self.assertEqual(Attempt.objects.count(), 2)
        history = self.client.get('/history/')
        self.assertContains(history, parent.question.text)
        self.assertContains(history, child.question.text)
        self.assertEqual(self.client.get(reverse('followup', args=[child.pk])).status_code, 404)

    def test_repeat_post_is_immutable(self):
        attempt, data = self.submit()
        data['reasoning'] = SOUND
        response = self.client.post('/practice/', data)
        self.assertRedirects(response, reverse('result', args=[attempt.pk]))
        self.assertEqual(Attempt.objects.count(), 1)
        self.assertEqual(Evaluation.objects.count(), 1)
        attempt.refresh_from_db()
        self.assertEqual(attempt.reasoning, WRONG)

    def test_ownership_all_routes(self):
        attempt, data = self.submit()
        self.client.force_login(self.other)
        for name in ['result', 'followup']:
            self.assertEqual(self.client.get(reverse(name, args=[attempt.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse('followup', args=[attempt.pk]), data).status_code, 404)
        self.assertEqual(self.client.post(reverse('retry', args=[attempt.pk])).status_code, 404)
        self.assertEqual(self.client.post('/practice/', data).status_code, 400)
        self.assertEqual(len(self.client.get('/history/').context['page']), 0)

    def test_anonymous_denied(self):
        attempt, _ = self.submit()
        self.client.logout()
        for url in ['/practice/', '/history/', reverse('result', args=[attempt.pk]), reverse('followup', args=[attempt.pk])]:
            self.assertEqual(self.client.get(url).status_code, 302)

    def test_seed_repeat_preserves_attempts_and_content(self):
        attempt, _ = self.submit()
        call_command('seed_demo', verbosity=0)
        self.assertEqual(Question.objects.count(), 2)
        self.assertEqual(Misconception.objects.count(), 1)
        self.assertTrue(Attempt.objects.filter(pk=attempt.pk).exists())

    def test_failure_persists_before_evaluation_and_retry(self):
        def fail(question, answer, reasoning):
            self.assertTrue(Attempt.objects.filter(answer=answer, reasoning=reasoning, status='pending').exists())
            raise RuntimeError('Simulated evaluator failure')
        with patch('learning.services.evaluate_demo', side_effect=fail), self.assertLogs('learning.services', level='ERROR'):
            attempt, _ = self.submit()
        self.assertEqual(attempt.status, 'failed')
        self.assertContains(self.client.get(reverse('result', args=[attempt.pk])), 'Your answer and reasoning are saved')
        self.client.post(reverse('retry', args=[attempt.pk]))
        attempt.refresh_from_db()
        self.assertEqual(attempt.status, 'complete')
        self.assertEqual(Attempt.objects.count(), 1)

    def test_validation_and_tampering(self):
        page = self.client.get('/practice/')
        token = page.context['form'].initial['submission_token']
        for data in [{'answer': '', 'reasoning': 'x', 'submission_token': token},
                     {'answer': 'x' * 501, 'reasoning': 'x', 'submission_token': token}]:
            self.assertEqual(self.client.post('/practice/', data).status_code, 200)
        self.assertEqual(self.client.post('/practice/', {'answer': 'Yes', 'reasoning': WRONG, 'submission_token': 'tampered'}).status_code, 400)
        self.assertEqual(Attempt.objects.count(), 0)

    def test_html_is_escaped(self):
        attempt, _ = self.submit(reasoning='<script>alert(1)</script>')
        response = self.client.get(reverse('result', args=[attempt.pk]))
        self.assertContains(response, '&lt;script&gt;')
        self.assertNotContains(response, '<script>')

    def test_signup_login_logout(self):
        self.client.logout()
        response = self.client.post('/accounts/signup/', {'username': 'newstudent', 'password1': 'New-phrase-927!', 'password2': 'New-phrase-927!'})
        self.assertRedirects(response, '/accounts/login/')
        self.assertRedirects(self.client.post('/accounts/login/', {'username': 'newstudent', 'password': 'New-phrase-927!'}), '/practice/')
        self.assertEqual(self.client.get('/accounts/logout/').status_code, 405)
        self.assertRedirects(self.client.post('/accounts/logout/'), '/')

    def test_csrf_required(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.user)
        self.assertEqual(client.post('/practice/', {'answer': 'Yes', 'reasoning': WRONG}).status_code, 403)

from io import StringIO
from unittest.mock import patch
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.db import IntegrityError, transaction
from django.test import TestCase, Client, override_settings
from learning.models import Attempt, DemoSession, Question, Concept
from learning.demo_content import WRONG, TRANSFER_SOUND, TRANSFER_WRONG
from learning.progress import PRACTICE, FOLLOWUP, INSUFFICIENT


@override_settings(CONCEPTLENS_ENABLE_LEGACY_DEMO=True, CONCEPTLENS_EVALUATOR='offline')
class ProgressTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_progress', stdout=StringIO())
        cls.student = get_user_model().objects.create_user('progress-student')
        cls.other = get_user_model().objects.create_user('progress-other')

    def setUp(self):
        self.client.force_login(self.student)

    def submit(self, client=None, url='/practice/', answer='Yes', reasoning=WRONG):
        client = client or self.client
        form = client.get(url).context['form']
        data = {'submission_token': form.initial['submission_token'], 'answer': answer, 'reasoning': reasoning}
        response = client.post(url, data)
        self.assertEqual(response.status_code, 302)
        return Attempt.objects.get(pk=int(response.url.strip('/').split('/')[-1])), data

    def progress_row(self, client=None, url='/progress/'):
        return (client or self.client).get(url).context['concept_rows'][0]

    def test_student_progress_and_reviewed_new_scenario(self):
        initial, _ = self.submit()
        self.assertEqual(initial.question.slug, 'accuracy-v2')
        self.assertEqual(initial.question.followup.slug, 'factory-recall-v1')
        row = self.progress_row()
        self.assertEqual(row['status'], PRACTICE)
        self.assertEqual(row['support'], initial)
        dashboard = self.client.get('/dashboard/')
        self.assertEqual(dashboard.context['next_action']['url'], f'/attempts/{initial.pk}/follow-up/')
        child, _ = self.submit(url=f'/attempts/{initial.pk}/follow-up/', answer='0%', reasoning=TRANSFER_SOUND)
        row = self.progress_row()
        self.assertEqual(row['status'], FOLLOWUP)
        self.assertEqual(row['support'], child)
        page = self.client.get('/progress/')
        self.assertContains(page, 'Initial answer and follow-up')
        self.assertContains(page, TRANSFER_SOUND)
        self.assertContains(page, WRONG)
        self.assertContains(page, 'not mastery')
        self.assertEqual(len(self.client.get('/dashboard/').context['needs_practice']), 0)

    def test_ambiguous_followup_preserves_prior_misconception(self):
        initial, _ = self.submit()
        child, _ = self.submit(url=f'/attempts/{initial.pk}/follow-up/', answer='0%', reasoning='Maybe somehow.')
        self.assertEqual(child.evaluation.reasoning_label, 'Ungradable')
        row = self.progress_row()
        self.assertEqual(row['status'], PRACTICE)
        self.assertEqual(row['support'], initial)

    def test_incorrect_followup_needs_practice(self):
        initial, _ = self.submit()
        child, _ = self.submit(url=f'/attempts/{initial.pk}/follow-up/', answer='0%', reasoning=TRANSFER_WRONG)
        self.assertEqual(child.evaluation.reasoning_label, 'Incorrect')
        self.assertEqual(self.progress_row()['status'], PRACTICE)
        self.assertEqual(self.progress_row()['support'], child)

    def test_failed_followup_does_not_change_status_then_retry_updates(self):
        initial, _ = self.submit()
        with patch('learning.services.evaluate_demo', side_effect=RuntimeError('test failure')), self.assertLogs('learning.services', level='ERROR'):
            child, _ = self.submit(url=f'/attempts/{initial.pk}/follow-up/', answer='0%', reasoning=TRANSFER_SOUND)
        self.assertEqual(self.progress_row()['support'], initial)
        self.assertEqual(self.progress_row()['status'], PRACTICE)
        self.assertEqual(self.client.get('/dashboard/').context['next_action']['url'], f'/attempts/{child.pk}/')
        self.client.post(f'/attempts/{child.pk}/retry/')
        self.assertEqual(self.progress_row()['status'], FOLLOWUP)
        with patch('learning.services.evaluate_demo', side_effect=RuntimeError('test failure')), self.assertLogs('learning.services', level='ERROR'):
            self.submit()
        self.assertEqual(self.progress_row()['status'], FOLLOWUP)
        self.assertEqual(self.progress_row()['support'], child)

    def test_only_ambiguous_evidence_and_empty_dashboard(self):
        self.assertEqual(self.client.get('/dashboard/').context['concept_rows'], [])
        attempt, _ = self.submit(answer='Maybe', reasoning='Not sure.')
        self.assertEqual(self.progress_row()['status'], INSUFFICIENT)
        self.assertEqual(self.progress_row()['support'], attempt)

    def test_repeat_submissions_and_multiple_followup_tabs(self):
        initial, data = self.submit()
        self.client.post('/practice/', data)
        url = f'/attempts/{initial.pk}/follow-up/'
        older_token = self.client.get(url).context['form'].initial['submission_token']
        child, data = self.submit(url=url, answer='0%', reasoning=TRANSFER_SOUND)
        self.client.post(url, data)
        self.client.post(url, {**data, 'submission_token': older_token, 'reasoning': TRANSFER_WRONG})
        self.assertEqual(Attempt.objects.count(), 2)
        self.assertEqual(self.progress_row()['support'], child)

    def test_student_ownership_and_no_demo_history(self):
        initial, _ = self.submit()
        self.client.force_login(self.other)
        self.assertEqual(self.client.get('/progress/').context['concept_rows'], [])
        self.assertEqual(self.client.get('/dashboard/').context['recent_attempts'], [])
        self.assertEqual(self.client.get(f'/attempts/{initial.pk}/').status_code, 404)
        self.assertEqual(self.client.get(f'/attempts/{initial.pk}/follow-up/').status_code, 404)
        self.assertEqual(self.client.post(f'/attempts/{initial.pk}/retry/').status_code, 404)
        self.client.logout()
        self.assertEqual(self.client.get('/progress/').status_code, 302)
        self.assertEqual(self.client.get('/dashboard/').status_code, 302)

    @override_settings(CONCEPTLENS_ENABLE_LEGACY_DEMO=True, CONCEPTLENS_EVALUATOR='live', CONCEPTLENS_PROMPT_VERSION='v2-rag')
    @patch('learning.services.evaluate_live')
    @patch('learning.services.retrieve')
    def test_guest_demo_full_journey_without_signup_or_api(self, retrieval, live):
        guest = Client()
        self.assertContains(guest.get('/demo/'), 'No account or API key')
        guest.post('/demo/')
        user_count = get_user_model().objects.count()
        initial, data = self.submit(guest, '/demo/practice/')
        self.assertIsNone(initial.student_id)
        self.assertEqual(initial.evaluation_mode, 'offline')
        self.assertEqual(self.progress_row(guest, '/demo/progress/')['status'], PRACTICE)
        guest.post('/demo/practice/', data)
        child, data = self.submit(guest, f'/demo/attempts/{initial.pk}/follow-up/', '0%', TRANSFER_SOUND)
        guest.post(f'/demo/attempts/{initial.pk}/follow-up/', data)
        self.assertEqual(self.progress_row(guest, '/demo/progress/')['status'], FOLLOWUP)
        self.assertEqual(get_user_model().objects.count(), user_count)
        self.assertEqual(len(guest.get('/demo/history/').context['page']), 2)
        self.assertContains(guest.get('/demo/dashboard/'), 'Recent attempts')
        self.assertEqual(Attempt.objects.filter(demo_session=initial.demo_session).count(), 2)
        self.assertEqual(self.client.get('/history/').context['page'].paginator.count, 0)
        live.assert_not_called()
        retrieval.assert_not_called()

    def test_demo_visitors_and_students_cannot_cross_access_or_replay(self):
        student_attempt, student_data = self.submit()
        a, b = Client(), Client()
        a.post('/demo/')
        b.post('/demo/')
        demo_attempt, demo_data = self.submit(a, '/demo/practice/')
        self.assertEqual(b.get(f'/demo/attempts/{demo_attempt.pk}/').status_code, 404)
        self.assertEqual(b.post(f'/demo/attempts/{demo_attempt.pk}/retry/').status_code, 404)
        self.assertEqual(b.get(f'/demo/attempts/{demo_attempt.pk}/follow-up/').status_code, 404)
        self.assertEqual(b.post('/demo/practice/', demo_data).status_code, 400)
        self.assertEqual(self.client.get(f'/attempts/{demo_attempt.pk}/').status_code, 404)
        self.assertEqual(a.get(f'/demo/attempts/{student_attempt.pk}/').status_code, 404)
        self.assertEqual(a.post('/demo/practice/', student_data).status_code, 400)
        self.assertEqual(self.client.post('/practice/', demo_data).status_code, 400)
        self.assertEqual(Client().get(f'/demo/attempts/{demo_attempt.pk}/').status_code, 404)

    def test_logged_in_demo_reset_does_not_delete_student_work(self):
        student_attempt, _ = self.submit()
        self.client.post('/demo/')
        demo_attempt, data = self.submit(url='/demo/practice/')
        self.assertEqual(self.client.get('/history/').context['page'].paginator.count, 1)
        self.assertEqual(self.client.get('/demo/reset/').status_code, 405)
        self.client.post('/demo/reset/')
        self.assertTrue(Attempt.objects.filter(pk=student_attempt.pk).exists())
        self.assertFalse(Attempt.objects.filter(pk=demo_attempt.pk).exists())
        self.client.post('/demo/')
        self.assertEqual(self.client.post('/demo/practice/', data).status_code, 400)
        self.assertEqual(self.client.get('/demo/progress/').context['concept_rows'], [])

    def test_repeat_seed_preserves_original_mapping_and_owner_constraint(self):
        initial, _ = self.submit()
        call_command('seed_progress', stdout=StringIO())
        self.assertEqual(Question.objects.count(), 4)
        self.assertEqual(Concept.objects.count(), 1)
        self.assertEqual(Question.objects.get(slug='accuracy-v1').followup.slug, 'positive-recall-v1')
        with self.assertRaises(IntegrityError), transaction.atomic():
            Attempt.objects.filter(pk=initial.pk).update(demo_session=DemoSession.objects.create())

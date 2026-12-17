import json
import tempfile
from copy import deepcopy
from io import StringIO
from pathlib import Path
from unittest.mock import patch
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import SimpleTestCase, TestCase, override_settings
from ai.benchmark_data import audit, dataset, read
from ai.benchmark_runner import run_benchmark, select_and_freeze, verify_frozen, fingerprint, snapshot
from ai.metrics import summarize
from ai.schemas import CitedJudgment
from ai.retrieval import corpus
from learning.models import BenchmarkRun, FrozenComparison, Attempt


class BenchmarkMetricTests(SimpleTestCase):
    def test_hand_calculated_macro_f1_and_failure_counts(self):
        rows = [
            {'expected': {'answer_label':'Correct', 'reasoning_label':'Incorrect'},
             'prediction': {'answer_label':'Correct', 'reasoning_label':'Incorrect'}, 'latency_ms':10},
            {'expected': {'answer_label':'Incorrect', 'reasoning_label':'Correct'},
             'prediction': {'answer_label':'Correct', 'reasoning_label':'Incorrect'}, 'latency_ms':20},
            {'expected': {'answer_label':'Ungradable', 'reasoning_label':'Ungradable'},
             'error':'schema_or_semantic_validation', 'latency_ms':30},
        ]
        result = summarize(rows)
        self.assertAlmostEqual(result['answer_macro_f1'], 2/9)
        self.assertAlmostEqual(result['reasoning_macro_f1'], 2/9)
        self.assertEqual(result['schema_failures'], 1)
        self.assertEqual(result['failed_requests'], 1)
        self.assertEqual(result['mean_latency_ms'], 20)
        self.assertEqual(result['correct_answer_wrong_reasoning']['tp'], 1)
        self.assertEqual(result['correct_answer_wrong_reasoning']['fp'], 1)
        self.assertEqual(result['correct_answer_wrong_reasoning']['tn'], 1)
        self.assertEqual(result['correct_answer_wrong_reasoning']['precision'], .5)
        self.assertEqual(result['correct_answer_wrong_reasoning']['recall'], 1)

    def test_abstentions_remain_a_label_and_undefined_precision_is_null(self):
        labels = {'answer_label':'Ungradable','reasoning_label':'Ungradable'}
        result = summarize([{'expected':labels, 'prediction':labels, 'latency_ms':1}])
        self.assertEqual(result['answer_abstentions'], 1)
        self.assertEqual(result['answer_accuracy'], 1)
        self.assertAlmostEqual(result['answer_macro_f1'], 1/3)  # fixed three-label average
        self.assertIsNone(result['correct_answer_wrong_reasoning']['precision'])

    def test_family_audit_and_provenance(self):
        result = audit()
        self.assertTrue(result['passed'])
        self.assertEqual((result['development_cases'], result['heldout_cases']), (6, 9))
        self.assertFalse(result['second_reviewer_checked'])
        self.assertEqual(result['heldout_families'], 3)

    def test_audit_rejects_family_and_corpus_contamination(self):
        real_read = read
        def overlap(path):
            value = deepcopy(real_read(path))
            if path.endswith('families_v1.json'):
                value['few_shot_families']['shot-split'] = 'precision_false_alarms'
            return value
        with patch('ai.benchmark_data.read', side_effect=overlap):
            self.assertFalse(audit()['passed'])
        passages = deepcopy(corpus()[0])
        passages[0]['text'] = dataset('development')[0]['reasoning']
        with patch('ai.benchmark_data.corpus', return_value=(passages, 'fake')):
            self.assertFalse(audit()['passed'])


@override_settings(CONCEPTLENS_ENABLE_LEGACY_DEMO=True, CONCEPTLENS_PROVIDER='gemini', GEMINI_API_KEY='', GEMINI_MODEL='', CONCEPTLENS_LIVE_CALL_BUDGET=0)
class LabTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.staff = get_user_model().objects.create_user('lab-staff', is_staff=True)
        cls.student = get_user_model().objects.create_user('lab-student')

    def test_staff_only_and_read_only(self):
        run = run_benchmark(fixture=True)
        self.assertEqual(self.client.get('/lab/').status_code, 302)
        self.client.force_login(self.student)
        self.assertEqual(self.client.get('/lab/').status_code, 403)
        self.assertEqual(self.client.get(f'/lab/?run={run.pk}').status_code, 403)
        self.client.force_login(self.staff)
        page = self.client.get('/lab/')
        self.assertContains(page, 'Live evaluation pending')
        self.assertContains(page, 'NOT real benchmark results')
        self.assertContains(page, 'Answer macro F1')
        self.assertContains(page, 'Expected')
        self.assertEqual(self.client.post('/lab/').status_code, 405)
        self.assertEqual(self.client.get('/lab/?run=bad-id').status_code, 404)

    @patch('ai.benchmark_runner.evaluate_live')
    @patch('ai.benchmark_runner.retrieve')
    def test_fixture_is_development_only_and_does_not_call_services(self, retrieval, live):
        run = run_benchmark(fixture=True)
        self.assertEqual(run.status, 'completed')
        self.assertEqual(run.report['results']['baseline']['case_count'], 6)
        self.assertEqual(run.report['results']['baseline']['schema_failures'], 1)
        self.assertEqual(run.report['results']['baseline']['request_failures'], 1)
        self.assertIsNotNone(run.report['sample_failure'])
        self.assertEqual(run.report['report_hash'], fingerprint({k:v for k,v in run.report.items() if k != 'report_hash'}))
        live.assert_not_called()
        retrieval.assert_not_called()
        with self.assertRaises(ValueError):
            run_benchmark(split='heldout', fixture=True)
        with self.assertRaises(ValueError):
            select_and_freeze(run)
        self.assertEqual(FrozenComparison.objects.count(), 0)

    @patch('ai.benchmark_runner.evaluate_live')
    def test_pending_no_credentials_has_no_metrics_or_selection(self, live):
        run = run_benchmark(live=True)
        self.assertEqual(run.status, 'pending')
        self.assertEqual(run.report['results'], {})
        self.assertEqual(run.report['reason'], 'credentials_or_model_missing')
        live.assert_not_called()
        with self.assertRaises(ValueError):
            select_and_freeze(run)

    def test_public_demo_does_not_expose_benchmark(self):
        run_benchmark(fixture=True)
        call_command('seed_progress', stdout=StringIO())
        self.client.post('/demo/')
        self.assertNotContains(self.client.get('/demo/dashboard/'), 'Fixture metrics')
        self.assertNotContains(self.client.get('/demo/dashboard/'), 'Prompt Lab')
        self.assertEqual(Attempt.objects.count(), 0)

    def test_commands_record_audit_and_fixture(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / 'output.json'
            call_command('compare_rag', audit=True, output=str(path), stdout=StringIO())
            self.assertTrue(json.loads(path.read_text())['passed'])
            call_command('compare_rag', benchmark='development', fixture=True, output=str(path), stdout=StringIO())
            self.assertEqual(json.loads(path.read_text())['origin'], 'fixture')
            with self.assertRaises(CommandError):
                call_command('compare_rag', benchmark='heldout', fixture=True, output=str(path), stdout=StringIO())


@override_settings(CONCEPTLENS_ENABLE_LEGACY_DEMO=True, CONCEPTLENS_PROVIDER='gemini', GEMINI_API_KEY='fake-test-key', GEMINI_MODEL='test-model', CONCEPTLENS_LIVE_CALL_BUDGET=100)
class FreezeTests(TestCase):
    def setUp(self):
        self.index = patch('ai.benchmark_runner.index_snapshot', return_value={'status':'available','manifest_hash':'test-index'})
        self.index.start()
        self.addCleanup(self.index.stop)
        self.retrieval = patch('ai.benchmark_runner.retrieve', return_value=(corpus()[0][:4], {'status':'retrieved'}))
        self.retrieval.start()
        self.addCleanup(self.retrieval.stop)
        cases = dataset('development') + dataset('heldout')
        def provider(question, rubric, answer, reasoning, version, model, **kwargs):
            case = next(c for c in cases if c['reasoning'] == reasoning)
            label = case['reasoning_label']
            if version == 'v2-baseline' and case['id'] == 'dev-sound':
                label = 'Incorrect'
            result = CitedJudgment(answer_label=case['answer_label'], reasoning_label=label,
                misconception_id=case['misconception_id'], evidence_quote=reasoning if case['misconception_id'] else '',
                feedback='Mocked test response, not benchmark evidence.', cited_passage_ids=[])
            return result, {'model_version':'mock-version-1'}
        self.provider = patch('ai.benchmark_runner.evaluate_live', side_effect=provider)
        self.mock = self.provider.start()
        self.addCleanup(self.provider.stop)

    def frozen(self):
        run = run_benchmark(live=True)
        self.assertEqual(run.status, 'completed')
        frozen = select_and_freeze(run)
        self.assertEqual(frozen.payload['selected'], 'v2-rag')
        return frozen

    def test_real_development_selection_freeze_and_single_heldout(self):
        frozen = self.frozen()
        verify_frozen(frozen)
        run = run_benchmark(split='heldout', live=True, frozen=frozen)
        self.assertEqual(run.status, 'completed')
        self.assertEqual(run.report['case_count'], 9)
        self.assertEqual(self.mock.call_count, 30)  # 12 development + 18 held-out, all mocked
        self.assertEqual(run.report['results']['selected']['answer_macro_f1'], 1)
        with self.assertRaises(ValueError):
            run_benchmark(split='heldout', live=True, frozen=frozen)

    def test_model_index_or_prompt_drift_blocks_calls(self):
        frozen = self.frozen()
        count = self.mock.call_count
        with override_settings(GEMINI_MODEL='another-model'), self.assertRaises(ValueError):
            run_benchmark(split='heldout', live=True, frozen=frozen)
        with patch('ai.benchmark_runner.index_snapshot', return_value={'status':'available','manifest_hash':'changed'}), self.assertRaises(ValueError):
            verify_frozen(frozen)
        changed = deepcopy(snapshot())
        changed['files']['ai/prompts/v2-rag.txt'] = 'changed'
        with patch('ai.benchmark_runner.snapshot', return_value=changed), self.assertRaises(ValueError):
            verify_frozen(frozen)
        self.assertEqual(self.mock.call_count, count)

    def test_fixture_report_tampering_and_frozen_integrity(self):
        run = run_benchmark(live=True)
        run.report['results']['baseline']['answer_macro_f1'] = 999
        with self.assertRaises(ValueError):
            select_and_freeze(run)
        frozen = self.frozen()
        frozen.payload['selected'] = 'v1'
        with self.assertRaises(ValueError):
            verify_frozen(frozen)

    def test_provider_revision_drift_interrupts_heldout(self):
        frozen = self.frozen()
        original = self.mock.side_effect
        def changed(*args, **kwargs):
            output, provenance = original(*args, **kwargs)
            provenance['model_version'] = 'changed-provider-version'
            return output, provenance
        self.mock.side_effect = changed
        run = run_benchmark(split='heldout', live=True, frozen=frozen)
        self.assertEqual(run.status, 'interrupted')
        self.assertEqual(run.report['results'], {})
        self.assertEqual(run.report['rows']['baseline'][0]['error'], 'provider_model_version_drift')

    @override_settings(CONCEPTLENS_ENABLE_LEGACY_DEMO=True, CONCEPTLENS_PROVIDER='gemini', CONCEPTLENS_LIVE_CALL_BUDGET=0)
    def test_unapproved_budget_keeps_run_pending(self):
        run = run_benchmark(live=True)
        self.assertEqual(run.status, 'pending')
        self.mock.assert_not_called()

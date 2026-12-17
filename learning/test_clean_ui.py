from django.test import TestCase

class CleanApplicationTests(TestCase):
    def test_legacy_demo_routes_are_unavailable(self):
        for path in ['/demo/', '/demo/practice/', '/demo/history/', '/demo/progress/', '/demo/dashboard/', '/demo/attempts/1/']:
            self.assertEqual(self.client.get(path).status_code, 404)
        self.assertEqual(self.client.post('/demo/reset/').status_code, 404)

    def test_home_has_normal_auth_navigation(self):
        page = self.client.get('/')
        self.assertContains(page, 'Start assessment')
        self.assertContains(page, 'Sign up')
        self.assertNotContains(page, 'Recruiter demo')
        self.assertNotContains(page, 'Offline demo')

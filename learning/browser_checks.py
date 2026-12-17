"""Optional real-browser checks: python manage.py test learning.browser_checks."""
from pathlib import Path
from django.conf import settings
from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.core.management import call_command
from django.test import override_settings
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from .demo_content import WRONG, FOLLOWUP_SOUND, TRANSFER_SOUND
from .models import Attempt


@override_settings(CONCEPTLENS_EVALUATOR='offline')
class BrowserJourney(StaticLiveServerTestCase):
    def test_desktop_and_mobile_journey(self):
        call_command('seed_demo', verbosity=0)
        options = webdriver.ChromeOptions()
        options.add_argument('--headless=new')
        options.add_argument('--window-size=1280,1000')
        browser = webdriver.Chrome(options=options)
        artifacts = Path(settings.BASE_DIR) / 'artifacts'
        artifacts.mkdir(exist_ok=True)
        try:
            for width, height in [(1280, 1000), (390, 844)]:
                browser.execute_cdp_cmd('Emulation.setDeviceMetricsOverride', {
                    'width': width, 'height': height, 'deviceScaleFactor': 1, 'mobile': width < 600})
                browser.get(self.live_server_url + '/accounts/signup/')
                browser.find_element(By.NAME, 'username').send_keys(f'browser{width}')
                for field in ['password1', 'password2']:
                    browser.find_element(By.NAME, field).send_keys('Browser-test-782!')
                browser.find_element(By.CSS_SELECTOR, 'main button').click()
                WebDriverWait(browser, 10).until(lambda d: '/login/' in d.current_url)
                browser.find_element(By.NAME, 'username').send_keys(f'browser{width}')
                browser.find_element(By.NAME, 'password').send_keys('Browser-test-782!')
                browser.find_element(By.CSS_SELECTOR, 'main button').click()
                WebDriverWait(browser, 10).until(lambda d: '/practice/' in d.current_url)
                browser.save_screenshot(str(artifacts / f'practice-{width}.png'))
                browser.find_element(By.NAME, 'answer').send_keys('Yes')
                browser.find_element(By.NAME, 'reasoning').send_keys(WRONG)
                browser.find_element(By.CSS_SELECTOR, 'main button').click()
                WebDriverWait(browser, 10).until(lambda d: '/attempts/' in d.current_url)
                self.assertEqual([el.text for el in browser.find_elements(By.CSS_SELECTOR, '.judgments strong')], ['Correct', 'Incorrect'])
                self.assertEqual(browser.find_element(By.TAG_NAME, 'blockquote').text, WRONG)
                self.assertTrue(browser.execute_script('return document.documentElement.scrollWidth <= innerWidth'))
                browser.save_screenshot(str(artifacts / f'result-{width}.png'))
                browser.find_element(By.LINK_TEXT, 'Try the follow-up').click()
                browser.find_element(By.NAME, 'answer').send_keys('0%')
                browser.find_element(By.NAME, 'reasoning').send_keys(FOLLOWUP_SOUND)
                browser.find_element(By.CSS_SELECTOR, 'main button').click()
                WebDriverWait(browser, 10).until(lambda d: len(d.find_elements(By.CSS_SELECTOR, '.judgments strong')) == 2)
                self.assertEqual([el.text for el in browser.find_elements(By.CSS_SELECTOR, '.judgments strong')], ['Correct', 'Correct'])
                browser.find_element(By.LINK_TEXT, 'View your history').click()
                self.assertEqual(len(browser.find_elements(By.CSS_SELECTOR, 'article.card')), 2)
                self.assertTrue(browser.execute_script('return document.documentElement.scrollWidth <= innerWidth'))
                browser.save_screenshot(str(artifacts / f'history-{width}.png'))
                browser.find_element(By.CSS_SELECTOR, 'nav button').click()
            self.assertEqual(Attempt.objects.count(), 4)
        finally:
            browser.quit()

    def test_staff_prompt_lab_fixture_mobile(self):
        from ai.benchmark_runner import run_benchmark
        from django.contrib.auth import get_user_model
        run_benchmark(fixture=True)
        get_user_model().objects.create_user('browser-lab-staff', password='Browser-test-782!', is_staff=True)
        options = webdriver.ChromeOptions()
        options.add_argument('--headless=new')
        browser = webdriver.Chrome(options=options)
        try:
            browser.execute_cdp_cmd('Emulation.setDeviceMetricsOverride', {
                'width': 390, 'height': 844, 'deviceScaleFactor': 1, 'mobile': True})
            browser.get(self.live_server_url + '/lab/')
            WebDriverWait(browser, 10).until(lambda d: '/accounts/login/' in d.current_url)
            browser.find_element(By.NAME, 'username').send_keys('browser-lab-staff')
            browser.find_element(By.NAME, 'password').send_keys('Browser-test-782!')
            browser.find_element(By.CSS_SELECTOR, 'main button').click()
            WebDriverWait(browser, 10).until(lambda d: d.current_url.split('?')[0].endswith('/lab/') and d.find_elements(By.TAG_NAME, 'table'))
            content = browser.find_element(By.TAG_NAME, 'main').text
            self.assertIn('Live evaluation pending', content)
            self.assertIn('NOT real benchmark results', content)
            self.assertIn('Expected', content)
            self.assertEqual(len(browser.find_elements(By.TAG_NAME, 'table')), 1)
            self.assertTrue(browser.execute_script('return document.documentElement.scrollWidth <= innerWidth'))
            artifacts = Path(settings.BASE_DIR) / 'artifacts'
            artifacts.mkdir(exist_ok=True)
            browser.save_screenshot(str(artifacts / 'prompt-lab-mobile.png'))
            browser.execute_cdp_cmd('Emulation.setDeviceMetricsOverride', {
                'width': 1280, 'height': 1000, 'deviceScaleFactor': 1, 'mobile': False})
            browser.save_screenshot(str(artifacts / 'prompt-lab-desktop.png'))
        finally:
            browser.quit()

"""A real Chrome browser reading the built site through its Worker."""

import os
from unittest import TestCase

from selenium import webdriver
from selenium.webdriver.support.ui import WebDriverWait

from tests import ROOT
from tests.WorkerServer import WorkerServer


class BrowserTestBase(TestCase):
    DESKTOP = (1280, 900)
    PHONE = (390, 844)
    browserLanguages = 'zh-TW,zh'

    @classmethod
    def _createBrowser(cls):
        options = webdriver.ChromeOptions()

        if os.environ.get('TEST_HEADLESS', 'True').lower() != 'false':
            options.add_argument('--headless=new')

        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_experimental_option('prefs', {'intl.accept_languages': cls.browserLanguages})

        return webdriver.Chrome(options=options)

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        if not (ROOT / 'site').is_dir():
            raise RuntimeError('Run python build.py before the browser tests')

        server = WorkerServer()
        server.start()
        cls.addClassCleanup(server.stop)
        cls.baseURL = server.url

        cls.browser = cls._createBrowser()
        cls.addClassCleanup(cls.browser.quit)
        cls.wait = WebDriverWait(cls.browser, 20)

    def setUp(self):
        self.browser.delete_all_cookies()
        self.useScreen(self.DESKTOP)

    def useScreen(self, size):
        width, height = size
        self.browser.execute_cdp_cmd('Emulation.setDeviceMetricsOverride', {
            'width': width, 'height': height, 'deviceScaleFactor': 1, 'mobile': size == self.PHONE
        })

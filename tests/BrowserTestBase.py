"""A real Chrome browser reading the built site through its Worker."""

from nuwa_cms.testing import BrowserTestBase as SiteBrowserTestBase

from tests import ROOT
from tests.WorkerServer import WorkerServer


class BrowserTestBase(SiteBrowserTestBase):
    DESKTOP = (1280, 900)
    PHONE = (390, 844)
    siteDirectory = ROOT / 'site'
    waitSeconds = 20

    @classmethod
    def createServer(cls):
        return WorkerServer()

    def setUp(self):
        self.browser.delete_all_cookies()
        self.useScreen(self.DESKTOP)

    def useScreen(self, size):
        width, height = size
        self.browser.execute_cdp_cmd('Emulation.setDeviceMetricsOverride', {
            'width': width, 'height': height, 'deviceScaleFactor': 1, 'mobile': size == self.PHONE
        })

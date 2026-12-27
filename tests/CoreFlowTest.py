"""The focused end-to-end test: a new visitor learns what MailTrigger does and heads for sign-up."""

from tests.BrowserTestBase import BrowserTestBase
from tests.Pages import HomePage


class CoreFlowTest(BrowserTestBase):
    SIGNUP_URL = 'https://app.mailtrigger.app/accounts/signup/'

    def testVisitorLearnsAndStarts(self):
        """A reader in Taiwan opens the site, tries a letter, reads two posts and finds the way to sign up."""
        page = HomePage(self.browser, self.wait, self.baseURL)

        page.open('/')
        self.assertEqual(page.path, '/zh-hant/', 'A Traditional Chinese browser should land on the Chinese home page')
        self.assertIn('寄一封信', page.heading, 'The home page should open with the promise')

        page.sendLetter('customer')
        arrivals = page.waitForArrivals(2)
        self.assertEqual(set(arrivals), {'reply', 'forward'}, 'A customer letter should be answered and forwarded')
        self.assertEqual(arrivals['reply'], '客戶收到回覆', 'The reply station should show what happened')

        self.assertEqual(page.planFeatures('free')[:3], ['500 封', '1 個', '3 天'],
                         'The free plan should show the limits that the app applies')
        self.assertEqual(page.signupTargets, {self.SIGNUP_URL}, 'Every sign-up button should open the app')

        page.follow('.postRow[href$="/customer-support/"]')
        self.assertEqual(page.heading, 'MailTrigger 如何改善並自動化我們的客戶支援：LLM 與 AI',
                         'The post should open from the home page')

        page.follow('.prose a[href$="/internal-notifications/"]')
        self.assertEqual(page.heading, 'MailTrigger 如何改變我們處理內部通知的方式', 'The post should lead to the previous one')

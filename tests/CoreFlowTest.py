"""The focused end-to-end test: a new visitor learns what MailTrigger does and heads for sign-up."""

from tests.BrowserTestBase import BrowserTestBase
from tests.Pages import DocumentationPage, HomePage


class CoreFlowTest(BrowserTestBase):
    SIGNUP_URL = 'https://app.mailtrigger.app/accounts/signup/'

    def testVisitorLearnsAndStarts(self):
        """A reader in Taiwan opens the site, tries a letter, reads a story and finds the way to sign up."""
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

        page.follow('.storyRow[href$="/customer-support/"]')
        self.assertEqual(page.heading, '客戶來信，馬上有回音', 'The story should open from the home page')

        page.follow('.prose a[href^="/doc/Recipes.html"]')
        documentation = DocumentationPage(self.browser, self.wait, self.baseURL)
        self.assertEqual(documentation.heading.rstrip('#'), 'Recipes', 'The story should lead to the matching guide')

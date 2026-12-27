"""Further ways that readers use the site: languages, phones, old links and the letter animation."""

from selenium.webdriver.common.by import By

from tests.BrowserTestBase import BrowserTestBase
from tests.Pages import DocumentationPage, HomePage, SitePage


class LanguageTest(BrowserTestBase):

    def testChosenLanguageIsRemembered(self):
        """A reader with a Chinese browser switches to English and stays in English on the next visit."""
        page = SitePage(self.browser, self.wait, self.baseURL)
        page.open('/')

        page.chooseLanguage('en')
        self.assertEqual(page.path, '/', 'Switching should keep the reader on the same page')

        page.open('/')
        self.assertEqual(page.language, 'en', 'The next visit should keep the chosen language')

    def testSharedPostOpensInTheReadersLanguage(self):
        """A reader in Taiwan opens a shared English post in Chinese, then chooses English and keeps it."""
        page = SitePage(self.browser, self.wait, self.baseURL)

        page.open('/blog/flight-alerts/')
        self.assertEqual(page.path, '/zh-hant/blog/flight-alerts/', 'The post should follow the browser language')

        page.chooseLanguage('en')
        self.assertEqual(page.path, '/blog/flight-alerts/', 'The same post should open in English')

        page.open('/blog/customer-support/')
        self.assertEqual(page.language, 'en', 'The next shared post should keep the chosen language')

    def testSimplifiedChinesePostIsDerived(self):
        """A reader switches a post to Simplified Chinese, which is converted from the Traditional source."""
        page = SitePage(self.browser, self.wait, self.baseURL)
        page.open('/zh-hant/blog/multi-domain-email/')

        page.chooseLanguage('zh-Hans')
        self.assertEqual(page.path, '/zh-hans/blog/multi-domain-email/', 'The same post should open')
        self.assertEqual(page.heading, '客户如何用 MailTrigger 轻松管理多网域电子邮件', 'The title should be in Simplified Chinese')

        links = self.browser.find_elements(By.CSS_SELECTOR, '.prose a[href*="/zh-hant/"]')
        self.assertEqual(links, [], 'Links inside the post should stay in Simplified Chinese')


class WideScreenTest(BrowserTestBase):

    def testTextSitsInTheMiddle(self):
        """Regression: posts and policies kept to the left of a wide screen and left the right side empty."""
        self.useScreen((1500, 900))
        page = SitePage(self.browser, self.wait, self.baseURL)

        for path in ('/zh-hant/blog/flight-alerts/', '/terms/'):
            with self.subTest(path=path):
                page.open(path)
                left, right = page.sideMargins('.prose')
                self.assertAlmostEqual(left, right, delta=1, msg='The text should have equal space on both sides')
                self.assertEqual(page.sideMargins('h1')[0], left, 'The title should line up with the text')


class PhoneTest(BrowserTestBase):

    def testPhoneReaderUsesMenuAndMap(self):
        """A phone reader sends a letter on the tall map, then opens the menu to reach the blog."""
        self.useScreen(self.PHONE)
        page = HomePage(self.browser, self.wait, self.baseURL)
        page.open('/zh-hant/')
        self.assertEqual(page.overflow, 0, 'The home page should fit the phone')

        page.sendLetter('certificate')
        self.assertEqual(set(page.waitForArrivals(1)), {'log'}, 'An early reminder should only be logged')

        self.browser.execute_script('window.scrollTo({top: 0, behavior: "instant"})')
        page.openMenu()
        page.follow('#siteMenu a[href="/zh-hant/blog/"]')
        self.assertEqual(page.heading, '部落格', 'The menu should open the blog')
        self.assertEqual(page.overflow, 0, 'The blog should fit the phone')


class LetterJourneyTest(BrowserTestBase):

    def testOwnerIsFoundBeforeBeingNotified(self):
        """Regression: the build letter reached Telegram before the owner had been looked up."""
        page = HomePage(self.browser, self.wait, self.baseURL)
        page.open('/zh-hant/')

        page.sendLetter('build')
        page.waitForArrivals(2)
        self.wait.until(lambda _browser: page.journeySummary)

        self.assertEqual(page.journeySummary, '查到 Tim 和 Jolin, Tim 和 Jolin 收到 Telegram',
                         'The lookup should come before the notification')


class LinkTest(BrowserTestBase):

    def testOldLinksReachTheirPost(self):
        """Readers who saved links to the earlier blog arrive at the same post, in their language."""
        page = SitePage(self.browser, self.wait, self.baseURL)

        for old in ('/blog/realcase_flight.html', '/static/blog/realcase_flight.html'):
            with self.subTest(old=old):
                page.open(old)
                self.assertEqual(page.path, '/zh-hant/blog/flight-alerts/', 'The old link should open the post')

    def testSavedGuideKeepsItsAddress(self):
        """Readers who saved a guide open it at the same address, and its contents page opens too."""
        page = DocumentationPage(self.browser, self.wait, self.baseURL)

        for saved, heading in (('/doc/Recipes.html', 'Recipes'), ('/doc/genindex.html', 'Index')):
            with self.subTest(saved=saved):
                page.open(saved)
                self.assertEqual(page.path, saved, 'The address should stay the same')
                self.assertEqual(page.heading.rstrip('#'), heading, 'The saved guide should open')

    def testUnknownAddressHelpsInTheReadersLanguage(self):
        """A mistyped address explains itself in the language of that part of the site."""
        page = SitePage(self.browser, self.wait, self.baseURL)
        page.open('/zh-hant/pricing-old')

        self.assertEqual(page.heading, '找不到這個網頁', 'The message should be in Traditional Chinese')
        page.follow('main .button')
        self.assertEqual(page.path, '/zh-hant/', 'The button should lead home')

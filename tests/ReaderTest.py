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

    def testSharedStoryOpensInTheReadersLanguage(self):
        """A reader in Taiwan opens a shared English story in Chinese, then chooses English and keeps it."""
        page = SitePage(self.browser, self.wait, self.baseURL)

        page.open('/blog/flight-alerts/')
        self.assertEqual(page.path, '/zh-hant/blog/flight-alerts/', 'The story should follow the browser language')

        page.chooseLanguage('en')
        self.assertEqual(page.path, '/blog/flight-alerts/', 'The same story should open in English')

        page.open('/blog/customer-support/')
        self.assertEqual(page.language, 'en', 'The next shared story should keep the chosen language')

    def testSimplifiedChineseStoryIsDerived(self):
        """A reader switches a story to Simplified Chinese, which is converted from the Traditional source."""
        page = SitePage(self.browser, self.wait, self.baseURL)
        page.open('/zh-hant/blog/multi-domain-email/')

        page.chooseLanguage('zh-Hans')
        self.assertEqual(page.path, '/zh-hans/blog/multi-domain-email/', 'The same story should open')
        self.assertEqual(page.heading, '三个网域，一个收件匣', 'The title should be in Simplified Chinese')

        links = self.browser.find_elements(By.CSS_SELECTOR, '.prose a[href*="/zh-hant/"]')
        self.assertEqual(links, [], 'Links inside the story should stay in Simplified Chinese')


class PhoneTest(BrowserTestBase):

    def testPhoneReaderUsesMenuAndMap(self):
        """A phone reader sends a letter on the tall map, then opens the menu to reach the stories."""
        self.useScreen(self.PHONE)
        page = HomePage(self.browser, self.wait, self.baseURL)
        page.open('/zh-hant/')
        self.assertEqual(page.overflow, 0, 'The home page should fit the phone')

        page.sendLetter('certificate')
        self.assertEqual(set(page.waitForArrivals(1)), {'log'}, 'An early reminder should only be logged')

        self.browser.execute_script('window.scrollTo({top: 0, behavior: "instant"})')
        page.openMenu()
        page.follow('#siteMenu a[href="/zh-hant/blog/"]')
        self.assertEqual(page.heading, '文章', 'The menu should open the stories')
        self.assertEqual(page.overflow, 0, 'The story list should fit the phone')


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

    def testOldLinksReachTheirStory(self):
        """Readers who saved links to the earlier blog arrive at the same story, in their language."""
        page = SitePage(self.browser, self.wait, self.baseURL)

        for old in ('/blog/realcase_flight.html', '/static/blog/realcase_flight.html'):
            with self.subTest(old=old):
                page.open(old)
                self.assertEqual(page.path, '/zh-hant/blog/flight-alerts/', 'The old link should open the story')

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

"""What readers can see and do on each kind of page."""

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC


class SitePage:
    HEADING = (By.TAG_NAME, 'h1')
    MENU_BUTTON = (By.ID, 'menuButton')
    LANGUAGE_MENU = (By.CSS_SELECTOR, '#languageMenu summary')

    def __init__(self, browser, wait, baseURL):
        self.browser = browser
        self.wait = wait
        self.baseURL = baseURL

    @property
    def heading(self):
        return self.wait.until(EC.visibility_of_element_located(self.HEADING)).text

    @property
    def path(self):
        return self.browser.current_url.removeprefix(self.baseURL)

    @property
    def language(self):
        return self.browser.find_element(By.TAG_NAME, 'html').get_attribute('lang')

    @property
    def overflow(self):
        return self.browser.execute_script(
            'return document.documentElement.scrollWidth - document.documentElement.clientWidth')

    @property
    def headlinesWithStrayPunctuation(self):
        """Return the headlines that have a line starting with a mark that belongs to the line before."""
        return self.browser.execute_script("""
            const hasStrayMark = headline => {
                const texts = document.createTreeWalker(headline, NodeFilter.SHOW_TEXT);
                let line = null;

                while (texts.nextNode()) {
                    for (const {0: mark, index} of texts.currentNode.data.matchAll(/\\S/gu)) {
                        const range = document.createRange();
                        range.setStart(texts.currentNode, index);
                        range.setEnd(texts.currentNode, index + mark.length);

                        const box = range.getBoundingClientRect();
                        if (line !== null && box.top > line.top + line.height / 2 && /[：，。、；！？）」]/.test(mark)) {
                            return true;
                        }
                        line = box;
                    }
                }

                return false;
            };

            return [...document.querySelectorAll('h1, h2, h3')].filter(hasStrayMark).map(node => node.textContent);
        """)

    def sideMargins(self, selector):
        """Return the empty space to the left and right of an element, in pixels."""
        return self.browser.execute_script(
            'const box = document.querySelector(arguments[0]).getBoundingClientRect();'
            'return [box.left, document.documentElement.clientWidth - box.right].map(Math.round)', selector)

    def open(self, path):
        self.browser.get(self.baseURL + path)
        self.wait.until(EC.visibility_of_element_located(self.HEADING))

    def openMenu(self):
        self.wait.until(EC.element_to_be_clickable(self.MENU_BUTTON)).click()

    def chooseLanguage(self, language):
        self.wait.until(EC.element_to_be_clickable(self.LANGUAGE_MENU)).click()
        option = (By.CSS_SELECTOR, f'#languageMenu a[hreflang="{language}"]')
        self.wait.until(EC.element_to_be_clickable(option)).click()
        self.wait.until(lambda _browser: self.language == language)

    def follow(self, selector):
        link = self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, selector)))
        target = link.get_attribute('href')
        self.browser.execute_script('arguments[0].scrollIntoView({block: "center", behavior: "instant"})', link)
        self.wait.until(EC.element_to_be_clickable(link)).click()
        self.wait.until(EC.url_to_be(target))


class DocumentationPage(SitePage):
    HEADING = (By.CSS_SELECTOR, 'article h1')


class HomePage(SitePage):
    SIGNUP = (By.CSS_SELECTOR, '#headerSignup, #heroSignup, #pricingSignup, #finishSignup')

    @property
    def signupTargets(self):
        return {link.get_attribute('href') for link in self.browser.find_elements(*self.SIGNUP)}

    @property
    def arrivals(self):
        """Return the results shown at the lit stations of the map on screen."""
        stations = self.browser.find_elements(By.CSS_SELECTOR, '.routeMap-arrived')

        return {station.get_attribute('data-station'): station.find_element(By.CSS_SELECTOR, '.routeMap-detail').text
                for station in stations if station.is_displayed()}

    @property
    def journeySummary(self):
        return self.browser.find_element(By.ID, 'journeyResult').get_attribute('textContent')

    def sendLetter(self, letter):
        button = (By.CSS_SELECTOR, f'[data-letter="{letter}"]')
        self.wait.until(EC.element_to_be_clickable(button)).click()

    def waitForArrivals(self, count):
        self.wait.until(lambda _browser: len(self.arrivals) == count)

        return self.arrivals

    def planFeatures(self, plan):
        cells = self.browser.find_elements(By.CSS_SELECTOR, f'#plan-{plan} td')

        return [cell.text for cell in cells]

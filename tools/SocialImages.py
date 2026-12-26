"""Photograph the headline and route map of each language as its link preview image.

Run python build.py first, then python -m tools.SocialImages, and commit the images.
"""

from base64 import b64decode
from pathlib import Path

from selenium import webdriver

from tests.WorkerServer import WorkerServer
from website.WebsiteConfig import WebsiteConfig


class SocialImages:
    WIDTH = 1200
    HEIGHT = 630
    LAYOUT = """
        .siteMenu, .hero-pitch, .letters, .decision, .mapPanel-heading, .journey, .terminal, .siteFooter { display: none }
        .hero-opening { display: block; padding-block: 0 26px }
        .hero h1 { font-size: 76px }
        .mapPanel { padding-block: 30px 60px }
    """

    def __init__(self, root):
        self.config = WebsiteConfig(root)
        self.target = root / 'static/images'

    def _createBrowser(self):
        options = webdriver.ChromeOptions()
        for argument in ('--headless=new', '--no-sandbox', '--hide-scrollbars', '--force-prefers-reduced-motion'):
            options.add_argument(argument)

        browser = webdriver.Chrome(options=options)
        browser.execute_cdp_cmd('Emulation.setDeviceMetricsOverride', {
            'width': self.WIDTH, 'height': self.HEIGHT, 'deviceScaleFactor': 1, 'mobile': False
        })

        return browser

    def _photograph(self, browser, url, path):
        browser.get(url)
        browser.execute_script(
            'const style = document.createElement("style"); style.textContent = arguments[0];'
            'document.head.append(style);', self.LAYOUT)
        browser.execute_async_script('document.fonts.ready.then(() => requestAnimationFrame(arguments[0]))')

        image = browser.execute_cdp_cmd('Page.captureScreenshot', {'format': 'png'})
        path.write_bytes(b64decode(image['data']))

    def write(self):
        server = WorkerServer()
        server.start()

        try:
            browser = self._createBrowser()
            try:
                for locale in self.config.locales.values():
                    url = f'{server.url}{locale.path}?locale={locale.key}'
                    self._photograph(browser, url, self.target / f'social-{locale.key}.png')
            finally:
                browser.quit()
        finally:
            server.stop()


if __name__ == '__main__':
    SocialImages(Path(__file__).resolve().parents[1]).write()

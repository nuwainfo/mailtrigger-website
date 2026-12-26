"""Build the MailTrigger website into site/."""

from pathlib import Path

from nuwa_cms import SiteBuilder

from website.MailTriggerRenderer import MailTriggerRenderer


class WebsiteBuild:
    def __init__(self, root):
        self.root = root

    def run(self):
        site = SiteBuilder(self.root / 'site', MailTriggerRenderer(self.root)).build()
        print('Site output:', site)

        return site


if __name__ == '__main__':
    WebsiteBuild(Path(__file__).resolve().parent).run()

"""Give Cloudflare Pages the Worker that answers readers, and the files that it can serve by itself."""

import json
import shutil
from urllib.parse import urlsplit

from nuwa_cms import LanguagePreference


class PagesHosting:
    SOURCE = 'worker'
    WORKER = '_worker.js'
    ROUTES = '_routes.json'
    FILE_FOLDERS = ('static/*', 'doc/_*')

    def __init__(self, root, config, content):
        self.source = root / self.SOURCE
        self.config = config
        self.content = content
        self.languages = LanguagePreference(config)

    def _redirects(self):
        """Map the addresses of the Pelican blog and landing page to their current pages."""
        redirects = {'/index.html': '/', '/blog/index.html': '/blog/', '/blog/feeds/all.atom.xml': '/feed.xml',
                     '/blog/category/blog.html': '/blog/'}

        locale = self.config.locales[self.config.defaultLocale]

        for story in self.content.stories(locale).recent:
            legacy = story.metadata.get('legacy')
            if legacy is not None:
                redirects[f'/blog/{legacy}.html'] = locale.path + story.route
                redirects[f'/static/blog/{legacy}.html'] = locale.path + story.route

        return redirects

    def _translatedPages(self, routes):
        """Return the unprefixed pages that every language has. The others exist in one language only."""
        published = set(routes)

        return [route for route in routes
                if all(locale.path + route.removeprefix('/') in published for locale in self.config.locales.values())]

    def _routeTable(self, routes):
        return {
            'canonical_host': urlsplit(self.config.siteURL).hostname,
            'redirected_hosts': self.config.redirectedHosts,
            'locale_paths': {locale.key: locale.path for locale in self.config.locales.values()},
            'language_preference': self.languages.settings,
            'translated_pages': self._translatedPages(routes),
            'redirects': self._redirects(),
        }

    def _writeWorker(self, site, routes):
        worker = site / self.WORKER
        shutil.copytree(self.source, worker)
        (worker / LanguagePreference.FILENAME).write_text(self.languages.moduleSource, encoding='utf-8')

        table = json.dumps(self._routeTable(routes), ensure_ascii=False, indent=2)
        (worker / 'routes.js').write_text(f'export default {table};\n', encoding='utf-8')

    def _writeRoutes(self, site):
        """Keep styles, scripts, fonts and images out of the Worker, so that Cloudflare serves them free of charge.

        The folders are listed one by one because /static/blog/ holds earlier story addresses that need a redirect.
        """
        folders = sorted(path for pattern in self.FILE_FOLDERS for path in site.glob(pattern) if path.is_dir())
        routes = {'version': 1, 'include': ['/*'],
                  'exclude': [f'/{folder.relative_to(site).as_posix()}/*' for folder in folders]}

        (site / self.ROUTES).write_text(json.dumps(routes, indent=2) + '\n', encoding='utf-8')

    def write(self, site, routes):
        self._writeWorker(site, routes)
        self._writeRoutes(site)

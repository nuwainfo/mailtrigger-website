"""An editor publishes, withdraws and breaks stories; the built site follows."""

from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from urllib.parse import unquote, urlsplit
import xml.etree.ElementTree as ET

from bs4 import BeautifulSoup

from build import WebsiteBuild
from tests import ROOT
from website.Documentation import Documentation


class PublishingTest(TestCase):
    """Builds a copy of the project. Sphinx is left out here because editors only change content."""

    STORY = '\n'.join([
        '---', 'title: {title}', 'slug: new-route', 'date: 2026-12-26', 'status: published',
        'description: {title}', 'line: {line}', 'stops: [A, B, C]', '---', '## {title}', '', 'Body', ''
    ])

    def setUp(self):
        workspace = TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.root = Path(workspace.name)

        for name in ('content', 'data', 'static', 'templates', 'vendor', 'worker'):
            shutil.copytree(ROOT / name, self.root / name)

        (self.root / 'documentation').mkdir()

        documentation = patch.object(Documentation, 'build')
        documentation.start()
        self.addCleanup(documentation.stop)

    def _writeStory(self, line='teal'):
        for locale, title in (('en', 'A new route'), ('zh-hant', '新的路線')):
            path = self.root / 'content' / locale / 'blog/new-route.md'
            path.write_text(self.STORY.format(title=title, line=line), encoding='utf-8')

    def _removeStory(self):
        for path in self.root.glob('content/*/blog/new-route.md'):
            path.unlink()

    def _feedLinks(self, site, prefix):
        channel = ET.parse(site / prefix / 'feed.xml').getroot().find('channel')

        return [item.findtext('link') for item in channel.findall('item')]

    def testStoryIsPublishedAndWithdrawn(self):
        """A new story appears in all three languages, and disappears completely when removed."""
        self._writeStory()
        site = WebsiteBuild(self.root).run()

        page = (site / 'zh-hans/blog/new-route/index.html').read_text(encoding='utf-8')
        self.assertIn('新的路线', page, 'Simplified Chinese should come from the Traditional source')
        self.assertIn('https://www.mailtrigger.net/blog/new-route/', self._feedLinks(site, ''),
                      'The feed should announce the story')
        self.assertIn('/blog/new-route/', (site / 'sitemap.xml').read_text(encoding='utf-8'),
                      'Search engines should find the story')

        self._removeStory()
        site = WebsiteBuild(self.root).run()

        self.assertEqual(list(site.rglob('*new-route*')), [], 'A withdrawn story should leave no page behind')
        self.assertNotIn('new-route', (site / 'zh-hant/blog/index.html').read_text(encoding='utf-8'),
                         'A withdrawn story should leave the list')

    def testMistakeKeepsTheLastGoodSite(self):
        """An unknown line colour stops the build and leaves the published site as it was."""
        site = WebsiteBuild(self.root).run()
        before = (site / 'index.html').read_text(encoding='utf-8')

        self._writeStory(line='pink')
        with self.assertRaisesRegex(ValueError, 'line must be one of'):
            WebsiteBuild(self.root).run()

        self.assertEqual((site / 'index.html').read_text(encoding='utf-8'), before, 'The last good site should remain')

    def testMissingTranslationIsReported(self):
        """A story written in one language only is caught before publishing."""
        self._writeStory()
        (self.root / 'content/en/blog/new-route.md').unlink()

        with self.assertRaisesRegex(ValueError, 'zh-hant/new-route.md: no source article'):
            WebsiteBuild(self.root).run()

    def testTranslationWithAnotherDateIsReported(self):
        """A story cannot appear at another date or on another line in one of its languages."""
        self._writeStory()
        path = self.root / 'content/zh-hant/blog/new-route.md'
        source = path.read_text(encoding='utf-8')
        path.write_text(source.replace('2026-12-26', '2026-12-25').replace('line: teal', 'line: blue'), encoding='utf-8')

        with self.assertRaisesRegex(ValueError, '(?s)zh-hant/new-route.md: date differs.*line differs'):
            WebsiteBuild(self.root).run()


class BuiltSiteTest(TestCase):

    def testEveryInternalLinkResolves(self):
        """Every link, image, script and anchor on the site and in its documentation leads somewhere."""
        site = ROOT / 'site'
        documents = {path: BeautifulSoup(path.read_text(encoding='utf-8'), 'html.parser')
                     for path in site.rglob('*.html') if '_static' not in path.parts}
        broken = []

        for path, document in documents.items():
            for node in document.select('a[href], link[href], img[src], script[src]'):
                url = urlsplit(node.get('href') or node.get('src'))
                if url.scheme or url.netloc or not (url.path or url.fragment):
                    continue

                target = (site / url.path.lstrip('/')) if url.path.startswith('/') else (path.parent / unquote(url.path))
                target = path if not url.path else target.resolve()
                if target.is_dir():
                    target /= 'index.html'

                hasAnchor = not url.fragment or target not in documents or \
                    documents[target].find(id=unquote(url.fragment)) is not None
                if not target.is_file() or not hasAnchor:
                    broken.append(f'{path.relative_to(site)} -> {url.geturl()}')

        self.assertEqual(sorted(set(broken)), [], 'Every internal link should resolve')

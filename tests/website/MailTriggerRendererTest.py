"""An editor publishes, features, corrects and withdraws blog posts; the built site follows."""

from pathlib import Path
import re
import shutil
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from urllib.parse import unquote, urlsplit
import xml.etree.ElementTree as ET

from bs4 import BeautifulSoup
from PIL import Image

from build import WebsiteBuild
from tests import ROOT
from website.Documentation import Documentation


class PublishingTestBase(TestCase):
    """Builds a copy of the project. Sphinx is left out here because editors only change content."""

    LANGUAGES = ('en', 'zh-hant')
    PREFIXES = ('', 'zh-hant/', 'zh-hans/')
    EXAMPLE = ROOT / 'docs/new-post.example.md'
    PICTURE = 'images/backup-alerts/report.png'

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

    def _path(self, language, slug='backup-alerts'):
        return self.root / 'content' / language / 'blog' / f'{slug}.md'

    def _writePicture(self):
        path = self.root / 'content' / self.PICTURE
        path.parent.mkdir(parents=True, exist_ok=True)
        Image.new('RGB', (640, 360), 'white').save(path)

    def _writePost(self, slug='backup-alerts', **fields):
        """Save the example of the publishing guide in both languages, with the given fields changed or left out."""
        self._writePicture()

        text = self.EXAMPLE.read_text(encoding='utf-8')
        for field, value in {'slug': slug, **fields}.items():
            line = '' if value is None else f'{field}: {value}\n'
            text = re.sub(rf'^{field}: .*\n', line, text, flags=re.M)

        for language in self.LANGUAGES:
            self._path(language, slug).write_text(text, encoding='utf-8')

    def _change(self, language, old, new):
        path = self._path(language)
        path.write_text(path.read_text(encoding='utf-8').replace(old, new), encoding='utf-8')

    def _build(self):
        return WebsiteBuild(self.root).run()

    def _read(self, site, route):
        return BeautifulSoup((site / route / 'index.html').read_text(encoding='utf-8'), 'html.parser')

    def _listedPosts(self, site, route):
        """Return the addresses of the posts that a page lists, in order."""
        links = self._read(site, route).select('main ul > li > a[href*="/blog/"]')

        return [link['href'].split('/')[-2] for link in links]

    def _feedLinks(self, site):
        channel = ET.parse(site / 'feed.xml').getroot().find('channel')

        return [item.findtext('link') for item in channel.findall('item')]


class PublishingTest(PublishingTestBase):

    def testExamplePostIsPublishedAndTakenOffline(self):
        """The example of the publishing guide goes online in three languages, then comes off again."""
        self._writePost()
        site = self._build()

        for prefix in self.PREFIXES:
            with self.subTest(prefix=prefix):
                self.assertEqual(self._listedPosts(site, f'{prefix}blog')[0], 'backup-alerts',
                                 'The newest post should lead the blog')

                page = self._read(site, f'{prefix}blog/backup-alerts')
                picture = page.select_one('.prose img')
                self.assertTrue((site / picture['src'].lstrip('/')).is_file(), 'The picture should be online')

                earlier = page.select_one('.prose a[href*="mailtrigger"]')
                self.assertEqual(earlier['href'], f'/{prefix}blog/how-mailtrigger-was-born/',
                                 'The link should open the other post in the same language')

        address = 'https://www.mailtrigger.net/blog/backup-alerts/'
        self.assertIn(address, self._feedLinks(site), 'The feed should announce the post')
        self.assertIn(address, (site / 'sitemap.xml').read_text(encoding='utf-8'), 'Search engines should find the post')

        self._writePost(status='review')
        site = self._build()

        self.assertEqual(list(site.rglob('blog/backup-alerts')), [], 'The post should leave no page behind')
        self.assertNotIn(address, self._feedLinks(site), 'The post should leave the feed')
        for prefix in self.PREFIXES:
            self.assertNotIn('backup-alerts', self._listedPosts(site, f'{prefix}blog'), 'The post should leave the blog')

    def testEditorChoosesTheHomePagePosts(self):
        """The home page shows the featured posts in their order and keeps its length."""
        before = self._listedPosts(self._build(), '')
        self.assertEqual(len(before), 3, 'The home page should show three posts')

        self._writePost()
        self.assertEqual(self._listedPosts(self._build(), ''), before, 'A regular post should appear in the blog only')

        self._writePost(featured='true\nfeatured_order: 1')
        self.assertEqual(self._listedPosts(self._build(), ''), ['backup-alerts', *before[:2]],
                         'A featured post should take its place, and the last one should make room')

    def testLongBlogContinuesOnTheNextPage(self):
        """Five posts fill a page. Earlier posts move to the next page, where readers can still reach them."""
        earlier = self._listedPosts(self._build(), 'blog')

        slugs = [f'backup-alerts-{day}' for day in (3, 2, 1)]
        for slug in slugs:
            self._writePost(slug, date=f'2027-02-0{slug[-1]}')
        site = self._build()

        self.assertEqual(self._listedPosts(site, 'blog'), [*slugs, *earlier[:2]], 'The first page should hold five posts')
        self.assertEqual(self._listedPosts(site, 'zh-hans/blog/page/2'), earlier[2:], 'The rest should follow')

        links = self._read(site, 'zh-hant/blog').select('main nav a')
        self.assertEqual([link['href'] for link in links], ['/zh-hant/blog/', '/zh-hant/blog/page/2/'],
                         'Readers should find every page')
        self.assertNotEqual(self._read(site, 'blog').title, self._read(site, 'blog/page/2').title,
                            'Search results should tell the pages apart')

    def testPostWithoutRouteMapIsPublished(self):
        """An announcement that describes no route goes online without a route map."""
        self._writePost(line=None, stops=None)
        page = self._read(self._build(), 'blog/backup-alerts')

        self.assertEqual(page.select('article .routeStrip'), [], 'The page should show the text alone')


class MistakeTest(PublishingTestBase):

    def testMistakeKeepsTheLastGoodSite(self):
        """An unknown line colour stops the build and leaves the published site as it was."""
        site = self._build()
        before = (site / 'index.html').read_text(encoding='utf-8')

        self._writePost(line='pink')
        with self.assertRaisesRegex(ValueError, 'backup-alerts.md: line must be one of'):
            self._build()

        self.assertEqual((site / 'index.html').read_text(encoding='utf-8'), before, 'The last good site should remain')

    def testMissingPictureIsReported(self):
        """A picture that was left out is named before publishing."""
        self._writePost()
        (self.root / 'content' / self.PICTURE).unlink()

        with self.assertRaisesRegex(ValueError, f'backup-alerts.md: picture not found: {self.PICTURE}'):
            self._build()

    def testLinkToUnknownPostIsReported(self):
        """A mistyped file name in a link is named before publishing."""
        self._writePost()
        self._change('zh-hant', 'how_mailtrigger_was_born.md', 'how_mailtrigger_began.md')

        with self.assertRaisesRegex(ValueError, 'backup-alerts.md: post not found: how_mailtrigger_began.md'):
            self._build()

    def testMissingTranslationIsReported(self):
        """A post written in one language only is caught before publishing."""
        self._writePost()
        self._path('en').unlink()

        with self.assertRaisesRegex(ValueError, 'zh-hant/backup-alerts.md: no source article'):
            self._build()

    def testTranslationWithAnotherDateIsReported(self):
        """A post cannot appear at another date or on another line in one of its languages."""
        self._writePost()
        self._change('zh-hant', '2027-01-15', '2027-01-14')
        self._change('zh-hant', 'line: teal', 'line: blue')

        with self.assertRaisesRegex(ValueError, '(?s)zh-hant/backup-alerts.md: date differs.*line differs'):
            self._build()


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

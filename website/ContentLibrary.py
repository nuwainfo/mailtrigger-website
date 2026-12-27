"""Read localized copy, blog posts and pages; derive Simplified Chinese from Traditional Chinese."""

import shutil

from opencc import OpenCC
import yaml

from nuwa_cms import ArticleCatalog, ArticleIndex, ArticleTranslations, MarkdownDocument


class PostCatalog(ArticleCatalog):
    LINES = ('teal', 'blue', 'violet', 'crimson', 'orange')
    STOP_COUNT = 3
    SHARED_FIELDS = ('line', 'legacy')

    @classmethod
    def validateRouteMap(cls, post):
        """Check the drawing of the route that a post describes. A post without a route has neither field."""
        if 'line' not in post.metadata and 'stops' not in post.metadata:
            return

        if post.metadata.get('line') not in cls.LINES:
            raise ValueError(f'{post.path}: line must be one of {cls.LINES}')

        stops = post.metadata.get('stops')
        if not isinstance(stops, list) or len(stops) != cls.STOP_COUNT:
            raise ValueError(f'{post.path}: stops must list the {cls.STOP_COUNT} stops of the route')

    def __init__(self, directory):
        super().__init__(directory, self.validateRouteMap)


class ContentLibrary:
    SOURCE_DIRECTORY = 'content'
    DERIVED_DIRECTORY = '.generated/content'
    TEXT_SUFFIXES = ('.md', '.yml')

    def __init__(self, root, config):
        self.root = root
        self.config = config

    def _directory(self, locale):
        parent = self.SOURCE_DIRECTORY if locale.derivedFrom is None else self.DERIVED_DIRECTORY

        return self.root / parent / locale.key

    def _derive(self, locale):
        source = self.config.locales[locale.derivedFrom]
        target = self._directory(locale)
        converter = OpenCC('tw2sp')

        if target.exists():
            shutil.rmtree(target)

        for path in self._directory(source).rglob('*'):
            if path.suffix not in self.TEXT_SUFFIXES:
                continue

            text = converter.convert(path.read_text(encoding='utf-8'))

            derived = target / path.relative_to(self._directory(source))
            derived.parent.mkdir(parents=True, exist_ok=True)
            derived.write_text(text.replace(source.path, locale.path), encoding='utf-8')

    def _readCopy(self, locale, name):
        return yaml.safe_load((self._directory(locale) / name).read_text(encoding='utf-8'))

    def homeCopy(self, locale):
        return self._readCopy(locale, 'home.yml')

    def interfaceCopy(self, locale):
        return self._readCopy(locale, 'interface.yml')

    def plans(self):
        return yaml.safe_load((self.root / 'data/plans.yml').read_text(encoding='utf-8'))

    def catalog(self, localeKey):
        return PostCatalog(self._directory(self.config.locales[localeKey]) / 'blog')

    def posts(self, locale):
        return ArticleIndex(post for post in self.catalog(locale.key).readArticles() if post.isPublished)

    def pages(self, locale):
        return [MarkdownDocument.read(path) for path in sorted(self._directory(locale).glob('pages/*.md'))]

    def _validateTranslations(self):
        catalogs = {localeKey: self.catalog(localeKey) for localeKey in self.config.locales}
        ArticleTranslations(catalogs, self.config.defaultLocale, siteFields=PostCatalog.SHARED_FIELDS).validate()

    def prepare(self):
        for locale in self.config.locales.values():
            if locale.derivedFrom is not None:
                self._derive(locale)

        self._validateTranslations()

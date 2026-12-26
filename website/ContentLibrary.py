"""Read localized copy, stories and pages; derive Simplified Chinese from Traditional Chinese."""

import shutil

from opencc import OpenCC
import yaml

from nuwa_cms import ArticleCatalog, ArticleIndex, MarkdownDocument


class StoryCatalog(ArticleCatalog):
    LINES = ('teal', 'blue', 'violet', 'crimson', 'orange')

    @classmethod
    def validateStory(cls, article):
        if article.metadata.get('line') not in cls.LINES:
            raise ValueError(f'{article.path}: line must be one of {cls.LINES}')

        stops = article.metadata.get('stops')
        if not isinstance(stops, list) or len(stops) != 3:
            raise ValueError(f'{article.path}: stops must list the three stops of the route')

    def __init__(self, directory):
        super().__init__(directory, self.validateStory)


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
        return StoryCatalog(self._directory(self.config.locales[localeKey]) / 'blog')

    def stories(self, locale):
        return ArticleIndex(self.catalog(locale.key).readArticles())

    def pages(self, locale):
        return [MarkdownDocument.read(path) for path in sorted(self._directory(locale).glob('pages/*.md'))]

    def _validateTranslations(self):
        slugsByLocale = {
            locale.key: {story.slug for story in self.stories(locale).recent}
            for locale in self.config.locales.values()
        }
        expected = slugsByLocale[self.config.defaultLocale]

        for key, slugs in slugsByLocale.items():
            if slugs != expected:
                raise ValueError(f'{key}: stories differ from {self.config.defaultLocale}: {sorted(slugs ^ expected)}')

    def prepare(self):
        for locale in self.config.locales.values():
            if locale.derivedFrom is not None:
                self._derive(locale)

        self._validateTranslations()

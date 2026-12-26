"""Reduce the Chinese headline typeface to the characters that the pages actually use."""

from html.parser import HTMLParser

from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont


class HeadlineText(HTMLParser):
    TAGS = ('h1', 'h2', 'h3')

    def __init__(self):
        super().__init__()
        self.characters = set()
        self._depth = 0

    def handle_starttag(self, tag, attrs):
        if tag in self.TAGS:
            self._depth += 1

    def handle_endtag(self, tag):
        if tag in self.TAGS:
            self._depth -= 1

    def handle_data(self, data):
        if self._depth:
            self.characters.update(data)


class HeadlineFont:
    SOURCE = 'vendor/noto-sans-cjk/NotoSansCJKtc-Black-Common.otf'

    @staticmethod
    def _readCharacters(pages):
        text = HeadlineText()

        for page in pages:
            text.feed(page.read_text(encoding='utf-8'))

        return {character for character in text.characters if not character.isspace()}

    def __init__(self, root):
        self.path = root / self.SOURCE

    def write(self, pages, target):
        characters = self._readCharacters(pages)

        font = TTFont(self.path)
        missing = characters - set(map(chr, font.getBestCmap()))
        if missing:
            raise ValueError(f'{self.SOURCE} lacks headline characters: {"".join(sorted(missing))}')

        options = Options()
        options.flavor = 'woff2'
        options.layout_features = ['palt', 'kern']

        subsetter = Subsetter(options)
        subsetter.populate(text=''.join(characters))
        subsetter.subset(font)

        target.parent.mkdir(parents=True, exist_ok=True)
        font.flavor = 'woff2'
        font.save(target)

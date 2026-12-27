"""Mark where the lines of a Chinese title may break."""

import re

import budoux
from markupsafe import Markup, escape


class PhraseBreaks:
    """Browsers break a Chinese line between any two characters, even inside a word. This marks the ends of phrases."""

    PARSERS = {
        'zh-Hant': budoux.load_default_traditional_chinese_parser(),
        'zh-Hans': budoux.load_default_simplified_chinese_parser(),
    }
    BREAK = Markup('<wbr>')
    BREAK_IN_LATIN_WORD = re.compile(r'(?<=[A-Za-z0-9])<wbr>(?=[A-Za-z0-9])')

    @classmethod
    def mark(cls, title, language):
        if language not in cls.PARSERS:
            return title

        marked = cls.BREAK.join(escape(phrase) for phrase in cls.PARSERS[language].parse(title))

        return Markup(cls.BREAK_IN_LATIN_WORD.sub('', marked))

"""Render localized pages with their shared layout and search metadata."""

from jinja2 import Environment, FileSystemLoader, StrictUndefined
from markdown import Markdown
from markupsafe import Markup

from nuwa_cms import PageSEO

from website.PhraseBreaks import PhraseBreaks


class PageTemplates:
    ANALYTICS_PATH = 'static/js/analytics.js'
    MARKDOWN_EXTENSIONS = ('attr_list', 'fenced_code', 'codehilite', 'sane_lists', 'tables', 'toc')
    MARKDOWN_SETTINGS = {'codehilite': {'guess_lang': False}, 'toc': {'toc_depth': '2-2'}}

    @classmethod
    def renderMarkdown(cls, text):
        converter = Markdown(extensions=cls.MARKDOWN_EXTENSIONS, extension_configs=cls.MARKDOWN_SETTINGS)

        return Markup(converter.convert(text))

    def __init__(self, root, config, content):
        self.config = config
        self.content = content
        self.seo = PageSEO(config)

        self.environment = Environment(loader=FileSystemLoader(root / 'templates'), autoescape=True,
                                       undefined=StrictUndefined, trim_blocks=True, lstrip_blocks=True)
        self.environment.filters['markdown'] = self.renderMarkdown
        self.environment.filters['phrases'] = PhraseBreaks.mark
        self.environment.policies['json.dumps_kwargs'] = {'sort_keys': False}  # results are listed in route order

    def _socialTags(self, locale, title, description, canonical):
        image = f'{self.config.siteURL}static/images/social-{locale.key}.png'

        return self.seo.socialTags(title=title, description=description, canonical=canonical, image=image,
                                   ogLocale=locale.ogLocale, imageWidth=1200, imageHeight=630, imageType='image/png')

    def _headTags(self, locale, route, title, description, availableLocales):
        tags = self.seo.alternateLinks(route, availableLocales, self.config.defaultLocale)
        tags.append(self.seo.feedDiscovery(locale))
        tags.extend(self._socialTags(locale, title, description, self.seo.pageURL(locale, route)))

        return Markup('\n    '.join(tags))

    def writeAnalytics(self, site):
        (site / self.ANALYTICS_PATH).write_text(self.config.analytics.source, encoding='utf-8')

    def write(self, site, template, locale, route, *, title, description, availableLocales=None, filename='index.html',
              **context):
        availableLocales = availableLocales or tuple(self.config.locales)
        page = self.environment.get_template(template).render(
            site=self.config, locale=locale, ui=self.content.interfaceCopy(locale), route=route, title=title,
            description=description, canonical=self.seo.pageURL(locale, route), availableLocales=availableLocales,
            headTags=self._headTags(locale, route, title, description, availableLocales),
            analyticsTag=Markup(self.config.analytics.tag(f'/{self.ANALYTICS_PATH}')), **context
        )

        path = site / locale.prefix / route / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(page, encoding='utf-8')

        return path

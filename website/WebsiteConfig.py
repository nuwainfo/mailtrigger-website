"""Site identity, locales and external links from data/site.yml."""

from dataclasses import dataclass
from urllib.parse import urlsplit

import yaml

from nuwa_cms import Analytics, LocaleConfig, SiteConfig


@dataclass(frozen=True)
class WebsiteLocale(LocaleConfig):
    derivedFrom: str | None


class WebsiteConfig(SiteConfig):
    @staticmethod
    def _readLocale(data):
        return WebsiteLocale(
            key=data['key'], prefix=data['prefix'], language=data['language'],
            description=data['description'], label=data['label'], ogLocale=data['og_locale'],
            derivedFrom=data.get('derived_from')
        )

    def __init__(self, root):
        data = yaml.safe_load((root / 'data/site.yml').read_text(encoding='utf-8'))

        super().__init__(data['site_name'], data['site_url'], map(self._readLocale, data['locales']),
                         defaultLocale=data['default_locale'])

        self.redirectedHosts = tuple(data['redirected_hosts'])
        self.links = data['links']
        self.featuredPosts = data['blog']['featured_posts']
        self.postsPerPage = data['blog']['posts_per_page']
        self.analytics = Analytics(data['analytics']['endpoint'], data['analytics']['website_id'],
                                   urlsplit(self.siteURL).hostname)

        self._validateSources()

    def _validateSources(self):
        for locale in self.locales.values():
            if locale.derivedFrom is not None and locale.derivedFrom not in self.locales:
                raise ValueError(f'{locale.key}: unknown source locale {locale.derivedFrom}')

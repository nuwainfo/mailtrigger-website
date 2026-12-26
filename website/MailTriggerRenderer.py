"""Render the MailTrigger website through the shared Nuwa CMS build lifecycle."""

from pathlib import Path
from urllib.parse import urljoin

from nuwa_cms import Renderer, RobotsFile, SiteFeeds, Sitemap

from website.ContentLibrary import ContentLibrary
from website.Documentation import Documentation
from website.HeadlineFont import HeadlineFont
from website.PagesHosting import PagesHosting
from website.PageTemplates import PageTemplates
from website.RouteMap import RouteMap
from website.WebsiteConfig import WebsiteConfig


class MailTriggerRenderer(Renderer):
    BLOG_ROUTE = 'blog/'

    def __init__(self, root):
        self.root = root
        self.config = WebsiteConfig(root)
        self.content = ContentLibrary(root, self.config)
        self.templates = PageTemplates(root, self.config, self.content)
        self.documentation = Documentation(root)
        self._routes = []

    def _writePage(self, site, template, locale, route, **context):
        path = self.templates.write(site, template, locale, route, **context)
        self._routes.append(locale.path + route)

        return path

    def _renderHome(self, site, locale):
        copy = self.content.homeCopy(locale)

        return self._writePage(site, 'home.html.j2', locale, '', title=copy['meta']['title'],
                               description=copy['meta']['description'], copy=copy, plans=self.content.plans(),
                               stories=self.content.stories(locale).featured, mapLayouts=RouteMap.layouts())

    def _renderStories(self, site, locale):
        stories = self.content.stories(locale).recent
        blog = self.content.interfaceCopy(locale)['blog']

        yield self._writePage(site, 'blog.html.j2', locale, self.BLOG_ROUTE, title=blog['title'],
                              description=locale.description, stories=stories)

        for index, story in enumerate(stories):
            following = stories[(index + 1) % len(stories)]
            yield self._writePage(site, 'story.html.j2', locale, story.route, title=story.metadata['title'],
                                  description=story.metadata['description'], story=story, following=following)

    def _renderDocuments(self, site, locale):
        for document in self.content.pages(locale):
            data = document.metadata

            self._writePage(site, 'document.html.j2', locale, data['route'], title=data['title'],
                            description=data['description'], availableLocales=(locale.key,), body=document.body)

    def _renderMissing(self, site, locale):
        missing = self.content.interfaceCopy(locale)['missing']

        return self.templates.write(site, 'missing.html.j2', locale, '', title=missing['title'],
                                    description=missing['description'], filename='404.html')

    def _renderLocale(self, site, locale):
        pages = [self._renderHome(site, locale), *self._renderStories(site, locale), self._renderMissing(site, locale)]

        self._renderDocuments(site, locale)

        if locale.language.startswith('zh'):
            HeadlineFont(self.root).write(pages, site / f'static/fonts/headline-{locale.key}.woff2')

    def prepare(self):
        self.content.prepare()

    def render(self, output):
        output.copyAssets(self.root / 'static', Path('static'))
        self.templates.writeAnalytics(output.directory)

        for locale in self.config.locales.values():
            self._renderLocale(output.directory, locale)

        self.documentation.build(output.directory)

    def publishMetadata(self, output):
        site = output.directory

        SiteFeeds(self.config, self.content.catalog).write(site)
        routes = self._routes + self.documentation.routes(site)
        Sitemap.write(site, [urljoin(self.config.siteURL, route) for route in routes])

    def writeHostingFiles(self, output):
        RobotsFile.writePublic(output.directory, [urljoin(self.config.siteURL, Sitemap.FILENAME)])
        PagesHosting(self.root, self.config, self.content).write(output.directory, self._routes)

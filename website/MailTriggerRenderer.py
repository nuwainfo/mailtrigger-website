"""Render the MailTrigger website through the shared Nuwa CMS build lifecycle."""

from pathlib import Path
from urllib.parse import urljoin

from nuwa_cms import Pagination, Renderer, RobotsFile, SiteFeeds, Sitemap

from website.ContentLibrary import ContentLibrary
from website.Documentation import Documentation
from website.HeadlineFont import HeadlineFont
from website.PagesHosting import PagesHosting
from website.PageTemplates import PageTemplates
from website.PostBody import PostBody
from website.PostPictures import PostPictures
from website.RouteMap import RouteMap
from website.WebsiteConfig import WebsiteConfig


class MailTriggerRenderer(Renderer):
    BLOG_ROUTE = 'blog/'
    PICTURES = 'content/images'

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
        posts = self.content.posts(locale).featured[:self.config.featuredPosts]

        return self._writePage(site, 'home.html.j2', locale, '', title=copy['meta']['title'],
                               description=copy['meta']['description'], copy=copy, plans=self.content.plans(),
                               posts=posts, mapLayouts=RouteMap.layouts())

    def _blogRoute(self, pageNumber):
        return self.BLOG_ROUTE if pageNumber == 1 else f'{self.BLOG_ROUTE}page/{pageNumber}/'

    def _renderBlogList(self, site, locale, posts):
        blog = self.content.interfaceCopy(locale)['blog']
        pages = list(Pagination(posts, self.config.postsPerPage).pages)
        pageRoutes = [self._blogRoute(page.number) for page in pages]

        for page, route in zip(pages, pageRoutes):
            title = blog['title'] if page.number == 1 else blog['page'].format(page.number)
            yield self._writePage(site, 'blog.html.j2', locale, route, title=title, description=locale.description,
                                  posts=page.items, pageRoutes=pageRoutes)

    def _renderPosts(self, site, locale, posts):
        body = PostBody(locale, posts, PostPictures(self.root / self.PICTURES, site))

        for index, post in enumerate(posts):
            following = posts[(index + 1) % len(posts)]
            yield self._writePage(site, 'post.html.j2', locale, post.route, title=post.metadata['title'],
                                  description=post.metadata['description'], post=post, body=body.render(post),
                                  following=following)

    def _renderBlog(self, site, locale):
        posts = self.content.posts(locale).recent

        yield from self._renderBlogList(site, locale, posts)
        yield from self._renderPosts(site, locale, posts)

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
        pages = [self._renderHome(site, locale), *self._renderBlog(site, locale), self._renderMissing(site, locale)]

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

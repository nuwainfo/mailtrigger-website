"""Turn the Markdown of blog posts into HTML for one language."""

import re

from markupsafe import Markup

from website.PageTemplates import PageTemplates


class PostBody:
    """Resolves what editors write by file name: pictures as images/…, and other posts as {filename}/….md."""

    PICTURE = re.compile(r'(<img\b[^>]*?)\bsrc="images/([^"]+)"')
    POST_LINK = re.compile(r'(<a\b[^>]*?)\bhref="\{filename\}/([^"]+)"')
    TITLE_TAG = re.compile(r'(</?)h1\b')

    def __init__(self, locale, posts, pictures):
        self.locale = locale
        self.pictures = pictures
        self._postsByFile = {post.path.name: post for post in posts}

    def _pictureTag(self, post, match):
        tag, name = match.groups()
        if not (self.pictures.source / name).is_file():
            raise ValueError(f'{post.path}: picture not found: images/{name}')

        picture = self.pictures.publish(name)

        return f'{tag}src="{picture.url}" width="{picture.width}" height="{picture.height}" loading="lazy"'

    def _postLink(self, post, match):
        tag, name = match.groups()
        if name not in self._postsByFile:
            raise ValueError(f'{post.path}: post not found: {name}')

        return f'{tag}href="{self.locale.path}{self._postsByFile[name].route}"'

    def render(self, post):
        html = PageTemplates.renderMarkdown(post.body)
        html = self.PICTURE.sub(lambda match: self._pictureTag(post, match), html)
        html = self.POST_LINK.sub(lambda match: self._postLink(post, match), html)

        return Markup(self.TITLE_TAG.sub(r'\1h2', html))  # The page title is the only h1

"""Publish the pictures of blog posts in a light format."""

from dataclasses import dataclass

from PIL import Image


@dataclass(frozen=True)
class PublishedPicture:
    url: str
    width: int
    height: int


class PostPictures:
    """Editors save original pictures. Readers get WebP copies, which are a small part of the size."""

    ROUTE = 'static/posts'
    QUALITY = 85

    def __init__(self, source, site):
        self.source = source
        self.site = site

    def publish(self, name):
        route = f'{self.ROUTE}/{name}.webp'
        target = self.site / route

        with Image.open(self.source / name) as picture:
            if not target.exists():
                target.parent.mkdir(parents=True, exist_ok=True)
                picture.save(target, quality=self.QUALITY)

            return PublishedPicture(f'/{route}', picture.width, picture.height)

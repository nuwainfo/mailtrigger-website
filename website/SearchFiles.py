"""Publish the sitemap and crawler policy for the canonical host."""

from urllib.parse import urljoin
import xml.etree.ElementTree as ET


class SearchFiles:
    NAMESPACE = 'http://www.sitemaps.org/schemas/sitemap/0.9'
    SITEMAP = 'sitemap.xml'

    def __init__(self, config):
        self.config = config

    def writeSitemap(self, site, routes):
        root = ET.Element('urlset', {'xmlns': self.NAMESPACE})
        for route in routes:
            entry = ET.SubElement(root, 'url')
            ET.SubElement(entry, 'loc').text = urljoin(self.config.siteURL, route)

        ET.indent(root, space='  ')
        ET.ElementTree(root).write(site / self.SITEMAP, encoding='utf-8', xml_declaration=True)

    def writeRobots(self, site):
        policy = f'User-agent: *\nAllow: /\nSitemap: {self.config.siteURL}{self.SITEMAP}\n'
        (site / 'robots.txt').write_text(policy, encoding='utf-8')

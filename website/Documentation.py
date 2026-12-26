"""Generate the product documentation with Sphinx."""

import subprocess
import sys


class Documentation:
    ROUTE = 'doc/'

    def __init__(self, root):
        self.source = root / 'documentation'

    def build(self, site):
        target = site / self.ROUTE
        subprocess.run([sys.executable, '-m', 'sphinx', '-b', 'html', '-q', '-E', '-d', str(site.parent / 'doctrees'),
                        str(self.source), str(target)], check=True)

        (target / '.buildinfo').unlink()

    def routes(self, site):
        """Return the readable pages, leaving out the generated search and index tools."""
        pages = sorted(path.stem for path in self.source.glob('*.rst') if path.stem != 'index')

        return [self.ROUTE] + [f'{self.ROUTE}{page}.html' for page in pages if (site / self.ROUTE / f'{page}.html').is_file()]

"""Regressions for the missing sharing image and crawl restrictions."""
from pathlib import Path
import shutil
import tempfile
import unittest

from scripts.check_social_preview import check, ROOT, IMAGE_PATH


class SocialPreviewTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        for name in ['index.html', 'robots.txt', IMAGE_PATH.lstrip('/')]:
            target = self.root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, target)

    def change(self, name, before, after):
        file = self.root / name
        text = file.read_text(encoding='utf-8')
        self.assertIn(before, text)
        file.write_text(text.replace(before, after), encoding='utf-8')

    def test_current_contract(self):
        self.assertEqual(check(self.root), [])

    def test_absent_asset_fails(self):
        (self.root / IMAGE_PATH.lstrip('/')).unlink()
        self.assertIn('Missing social PNG', check(self.root))

    def test_absent_og_image_fails(self):
        self.change('index.html', 'property="og:image"', 'property="removed:image"')
        self.assertTrue(any('og:image' in error for error in check(self.root)))

    def test_fabricated_dimensions_fail(self):
        self.change('index.html', 'property="og:image:width" content="1731"',
                    'property="og:image:width" content="1200"')
        self.assertIn('Declared image dimensions differ from PNG', check(self.root))

    def test_broad_social_access_fails(self):
        self.change('robots.txt', 'Allow: /$', 'Allow: /')
        self.assertTrue(any('crawl exception' in error for error in check(self.root)))

    def test_default_crawl_block_removal_fails(self):
        self.change('robots.txt', 'User-agent: *\nDisallow: /', 'User-agent: *\nAllow: /')
        self.assertTrue(any('default block' in error for error in check(self.root)))

    def test_indexing_release_fails(self):
        self.change('index.html', 'noindex, nofollow', 'index, follow')
        self.assertIn('Search-indexing hold changed', check(self.root))


if __name__ == '__main__':
    unittest.main()

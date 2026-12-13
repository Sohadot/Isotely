"""Regressions for the missing sharing image and crawl restrictions."""
from pathlib import Path
import shutil
import tempfile
import unittest

from scripts.check_social_preview import check, ROOT, IMAGE_PATH, MAX_IMAGE_BYTES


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
        self.assertIn('Missing social JPEG', check(self.root))

    def test_absent_og_image_fails(self):
        self.change('index.html', 'property="og:image"', 'property="removed:image"')
        self.assertTrue(any('og:image' in error for error in check(self.root)))

    def test_fabricated_dimensions_fail(self):
        self.change('index.html', 'property="og:image:width" content="1200"',
                    'property="og:image:width" content="1731"')
        self.assertIn('Declared image dimensions differ from JPEG', check(self.root))

    def test_oversized_image_cannot_repeat_whatsapp_failure(self):
        file = self.root / IMAGE_PATH.lstrip('/')
        file.write_bytes(file.read_bytes() + b'\x00' * MAX_IMAGE_BYTES)
        self.assertIn('Social image exceeds the 200 KB mobile budget', check(self.root))

    def test_png_disguised_as_jpeg_fails(self):
        file = self.root / IMAGE_PATH.lstrip('/')
        original = ROOT / 'assets/images/isotely-social-2026-12.png'
        file.write_bytes(original.read_bytes())
        self.assertTrue(any('Invalid social JPEG' in error for error in check(self.root)))

    def test_metadata_cannot_move_past_whatsapp_head_limit(self):
        self.change('index.html', '<head>', '<head><!--' + 'x' * 300_000 + '-->')
        self.assertIn('Sharing head must finish within the first 300 KB', check(self.root))

    def test_metadata_must_be_inside_head(self):
        self.change('index.html', 'property="og:image"', 'property="removed:image"')
        self.change('index.html', '</body>',
                    '<meta property="og:image" content="https://isotely.com' + IMAGE_PATH + '"></body>')
        self.assertTrue(any('og:image' in error for error in check(self.root)))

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

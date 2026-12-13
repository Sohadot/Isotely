"""Preservation and public-boundary regressions for the consolidated candidate."""
import importlib.util
import json
from pathlib import Path
import shutil
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('check_landing', ROOT / 'scripts/check_landing.py')
checks = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checks)


class LandingTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='isotely-landing-')
        self.root = Path(self.tmp.name)
        for name in ['index.html', 'robots.txt', 'CNAME', 'favicon.svg', 'route-manifest.json', 'decision-log.md', 'assets']:
            src, dst = ROOT / name, self.root / name
            if src.is_dir():
                shutil.copytree(src, dst)
            else:
                shutil.copyfile(src, dst)

    def tearDown(self):
        self.tmp.cleanup()

    def mutate(self, old, new):
        path = self.root / 'index.html'
        text = path.read_text()
        self.assertIn(old, text)
        path.write_text(text.replace(old, new, 1))

    def test_candidate_passes_without_browser_claim(self):
        self.assertEqual(checks.check_surface(self.root), [])

    def test_candidate_cannot_self_authorize(self):
        path = self.root / 'route-manifest.json'
        manifest = json.loads(path.read_text())
        manifest.update(status='review_candidate', release_authorized=True)
        path.write_text(json.dumps(manifest))
        self.assertIn('Candidate cannot self-authorize release', checks.check_surface(self.root))

    def test_release_approval_requires_its_decision_record(self):
        path = self.root / 'route-manifest.json'
        manifest = json.loads(path.read_text())
        manifest['release_decision'] = {}
        path.write_text(json.dumps(manifest))
        self.assertIn('Release approval record is incomplete', checks.check_surface(self.root))

    def test_release_approval_cannot_cover_changed_copy(self):
        self.mutate('A distinctive .com', 'A newly changed .com')
        self.assertIn('Reviewed surface changed: index.html', checks.check_surface(self.root))

    def test_all_historical_material_is_preserved(self):
        self.assertEqual(checks.check_archive(ROOT), [])

    def test_archive_mutation_cannot_pass(self):
        shutil.copytree(ROOT / 'archive', self.root / 'archive')
        target = self.root / 'archive/ai-identity/domain-dossier.md'
        target.write_bytes(target.read_bytes() + b'\nchanged\n')
        self.assertTrue(any('Historical bytes changed' in x for x in checks.check_archive(self.root)))

    def test_indexing_cannot_be_enabled_in_candidate(self):
        self.mutate('content="noindex,nofollow"', 'content="index,follow"')
        self.assertTrue(any('noindex' in x for x in checks.check_surface(self.root)))

    def test_broken_source_anchor_is_detected(self):
        self.mutate('href="#source-history"', 'href="#missing-source"')
        self.assertIn('Unresolved anchor: #missing-source', checks.check_surface(self.root))

    def test_external_script_cannot_enter_static_page(self):
        self.mutate('</head>', '<script src="https://example.invalid/tracker.js"></script></head>')
        failures = checks.check_surface(self.root)
        self.assertTrue(any('Scriptless' in x for x in failures))
        self.assertTrue(any('third-party' in x for x in failures))

    def test_social_image_is_real_and_dimensions_are_not_fabricated(self):
        self.mutate('content="1200"', 'content="1731"')
        self.assertTrue(any('dimensions' in x for x in checks.check_surface(self.root)))

    def test_missing_hero_asset_cannot_pass(self):
        (self.root / 'assets/images/isotely-hero-2026-12.png').unlink()
        self.assertTrue(any('Unresolved local resource' in x for x in checks.check_surface(self.root)))

    def test_no_live_verdict_is_created_by_landing(self):
        self.assertFalse((ROOT / 'reference-cases/rc-001-github-coding-agent/verdict.json').exists())


if __name__ == '__main__':
    unittest.main()

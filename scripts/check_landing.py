#!/usr/bin/env python3
"""Offline structural and preservation checks, never a browser acceptance claim."""
from __future__ import annotations

import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
from runpy import run_path
import struct
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]


class Surface(HTMLParser):
    def __init__(self, text: str):
        super().__init__()
        self.ids: list[str] = []
        self.elements: list[tuple[str, dict[str, str]]] = []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        self.elements.append((tag, fields))
        if fields.get('id'):
            self.ids.append(fields['id'])


def png_size(path: Path) -> tuple[int, int]:
    header = path.read_bytes()[:24]
    if header[:8] != b'\x89PNG\r\n\x1a\n' or header[12:16] != b'IHDR':
        raise ValueError(f'{path.name} is not a PNG')
    return struct.unpack('>II', header[16:24])


def check_archive(root: Path = ROOT) -> list[str]:
    manifest = json.loads((root / 'archive/provenance-manifest.json').read_text())
    failures = []
    entries = manifest['entries']
    if len(entries) != 47:
        failures.append('Expected all 47 historical files')
    if {e['pr_number'] for e in entries if e['pr_number'] is not None} != {4, 5, 6, 7, 8}:
        failures.append('Every original proposal must be represented')
    paths = [e['archive_path'] for e in entries]
    if len(set(paths)) != len(paths):
        failures.append('Duplicate archive target')
    for entry in entries:
        path = (root / entry['archive_path']).resolve()
        if not path.is_relative_to((root / 'archive').resolve()):
            failures.append('Archive path escaped archive root')
            continue
        if not path.is_file():
            failures.append(f"Missing historical file: {entry['archive_path']}")
        elif hashlib.sha256(path.read_bytes()).hexdigest() != entry['sha256']:
            failures.append(f"Historical bytes changed: {entry['archive_path']}")
    return failures


def check_surface(root: Path = ROOT) -> list[str]:
    failures = []
    text = (root / 'index.html').read_text()
    page = Surface(text)
    manifest = json.loads((root / 'route-manifest.json').read_text())
    if manifest['routes'] != [{'path': '/', 'file': 'index.html', 'indexing': 'noindex,nofollow'}]:
        failures.append('Unexpected public route or indexing state')
    if manifest.get('release_authorized') is not False:
        failures.append('Candidate cannot self-authorize release')
    if len(page.ids) != len(set(page.ids)):
        failures.append('Duplicate element ID')
    if sum(tag == 'h1' for tag, _ in page.elements) != 1:
        failures.append('Exactly one H1 required')
    metas = {a.get('name') or a.get('property') or a.get('http-equiv'): a.get('content', '')
             for tag, a in page.elements if tag == 'meta'}
    if metas.get('robots') != 'noindex,nofollow':
        failures.append('Candidate must retain noindex,nofollow')
    robots = (root / 'robots.txt').read_text()
    check_robots = run_path(str(ROOT / 'scripts/check_social_preview.py'))['check_robots']
    failures.extend(check_robots(robots))
    canon = [a.get('href') for tag, a in page.elements if tag == 'link' and a.get('rel') == 'canonical']
    if canon != ['https://isotely.com/'] or metas.get('og:url') != canon[0]:
        failures.append('Canonical / Open Graph origin mismatch')
    if (root / 'CNAME').read_text().strip() != 'isotely.com':
        failures.append('Domain binding changed')
    if any(tag in {'script', 'iframe', 'form'} for tag, _ in page.elements):
        failures.append('Scriptless, form-free static surface required')
    policy = metas.get('Content-Security-Policy', '')
    if not all(rule in policy for rule in ["script-src 'none'", "connect-src 'none'", "form-action 'none'"]):
        failures.append('Runtime privacy policy weakened')
    for tag, attrs in page.elements:
        if any(name.startswith('on') for name in attrs):
            failures.append('Inline event handler found')
        if tag == 'a' and attrs.get('target') == '_blank' and not {'noopener', 'noreferrer'} <= set(attrs.get('rel', '').split()):
            failures.append('New-window link lacks isolation')
        value = attrs.get('src') or (attrs.get('href') if tag in {'a', 'link'} else None)
        if not value:
            continue
        url = urlsplit(value)
        if url.scheme or url.netloc:
            if tag in {'img', 'script', 'iframe'} or (tag == 'link' and attrs.get('rel') == 'stylesheet'):
                failures.append('Automatic third-party resource found')
            continue
        if value.startswith('#'):
            if unquote(url.fragment) not in page.ids:
                failures.append(f'Unresolved anchor: {value}')
            continue
        target = (root / (unquote(url.path).lstrip('/') or 'index.html')).resolve()
        if not target.is_relative_to(root.resolve()) or not target.is_file():
            failures.append(f'Unresolved local resource: {value}')
    image = metas.get('og:image', '')
    if image != metas.get('twitter:image') or not image.startswith('https://isotely.com/assets/images/'):
        failures.append('Social card image mismatch')
    else:
        path = root / urlsplit(image).path.lstrip('/')
        if not path.is_file():
            failures.append('Missing social image')
        else:
            size = png_size(path)
            if size != (int(metas.get('og:image:width', 0)), int(metas.get('og:image:height', 0))):
                failures.append('Social metadata dimensions differ from real PNG')
            if not 1.8 <= size[0] / size[1] <= 2.0 or path.stat().st_size > 5_000_000:
                failures.append('Social image aspect or size unsuitable')
    for tag, attrs in page.elements:
        if tag == 'img':
            if not attrs.get('alt'):
                failures.append('Image lacks descriptive alt text')
            path = root / attrs['src'].lstrip('/')
            if path.is_file() and png_size(path) != (int(attrs['width']), int(attrs['height'])):
                failures.append('Image intrinsic dimensions differ from PNG')
    return failures


def main() -> int:
    failures = check_surface() + check_archive()
    for failure in failures:
        print('FAIL:', failure)
    if failures:
        return 1
    print('PASS: candidate structure, metadata, original artwork and 47 historical file digests')
    print('Browser layout, keyboard acceptance, publication and live social preview are not established by this check.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

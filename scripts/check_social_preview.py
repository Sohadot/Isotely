#!/usr/bin/env python3
"""Check the static sharing contract; this does not attest a platform preview."""
from html.parser import HTMLParser
from pathlib import Path
import struct
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
IMAGE_PATH = '/assets/images/isotely-social-2026-12.png'
IMAGE_URL = 'https://isotely.com' + IMAGE_PATH
SOCIAL_AGENTS = {'twitterbot', 'linkedinbot', 'facebookexternalhit', 'facebot', 'whatsapp'}


class Metadata(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.values = {}
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        if tag == 'meta':
            attrs = dict(attrs)
            key = attrs.get('property') or attrs.get('name')
            if key:
                self.values.setdefault(key, []).append(attrs.get('content', ''))


def check_robots(text):
    """Require the exact bounded policy, including the default crawl block."""
    groups, agents, rules = [], [], []
    for line in text.splitlines():
        line = line.split('#', 1)[0].strip()
        if not line:
            continue
        key, separator, value = line.partition(':')
        if not separator:
            return ['Invalid robots directive']
        key, value = key.lower().strip(), value.strip()
        if key == 'user-agent':
            if rules:
                groups.append((set(agents), rules))
                agents, rules = [], []
            agents.append(value.lower())
        elif key in {'allow', 'disallow'} and agents:
            rules.append((key, value))
        else:
            return ['Unexpected robots directive']
    if agents:
        groups.append((set(agents), rules))
    expected_social = [('allow', '/$'), ('allow', '/?'),
                       ('allow', IMAGE_PATH + '$'), ('disallow', '/')]
    expected = [(SOCIAL_AGENTS, expected_social), ({'*'}, [('disallow', '/')])]
    return [] if groups == expected else ['Social preview crawl exception broadened or default block changed']


def check(root=ROOT):
    failures = []
    values = Metadata((root / 'index.html').read_text(encoding='utf-8')).values
    required = {
        'og:type': 'website', 'og:url': 'https://isotely.com/',
        'og:image': IMAGE_URL, 'og:image:secure_url': IMAGE_URL,
        'og:image:type': 'image/png', 'twitter:image': IMAGE_URL,
        'twitter:card': 'summary_large_image',
    }
    for key, value in required.items():
        if values.get(key) != [value]:
            failures.append('Missing, duplicate or incorrect ' + key)
    for key in ['og:title', 'og:description', 'twitter:title', 'twitter:description',
                'og:image:alt', 'twitter:image:alt']:
        if len(values.get(key, [])) != 1 or not values[key][0].strip():
            failures.append('Missing or duplicate ' + key)
    robots = values.get('robots', [])
    if len(robots) != 1 or {s.strip() for s in robots[0].split(',')} != {'noindex', 'nofollow'}:
        failures.append('Search-indexing hold changed')
    image = root / urlsplit(IMAGE_URL).path.lstrip('/')
    if not image.is_file():
        failures.append('Missing social PNG')
    else:
        data = image.read_bytes()
        if len(data) < 24 or data[:8] != b'\x89PNG\r\n\x1a\n' or data[12:16] != b'IHDR':
            failures.append('Social image is not a PNG')
        else:
            width, height = struct.unpack('>II', data[16:24])
            if values.get('og:image:width') != [str(width)] or values.get('og:image:height') != [str(height)]:
                failures.append('Declared image dimensions differ from PNG')
            if width < 1200 or height < 627 or not 1.8 <= width / height <= 2.0 or len(data) > 5_000_000:
                failures.append('Unsuitable social image size or aspect')
    failures.extend(check_robots((root / 'robots.txt').read_text(encoding='utf-8')))
    return failures


if __name__ == '__main__':
    errors = check()
    for error in errors:
        print('FAIL:', error)
    if not errors:
        print('PASS: static sharing metadata, PNG and bounded crawler policy')
    raise SystemExit(bool(errors))

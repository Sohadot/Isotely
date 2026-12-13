#!/usr/bin/env python3
"""Check the static sharing contract; this does not attest a platform preview."""
from html.parser import HTMLParser
from pathlib import Path
import struct
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
IMAGE_PATH = '/assets/images/isotely-social-2026-12-v2.jpg'
LEGACY_IMAGE_PATH = '/assets/images/isotely-social-2026-12.png'
IMAGE_URL = 'https://isotely.com' + IMAGE_PATH
# WhatsApp documents <600 KB; use a stricter shared budget for mobile previews.
MAX_IMAGE_BYTES = 200_000
SOCIAL_AGENTS = {'twitterbot', 'linkedinbot', 'facebookexternalhit', 'facebot', 'whatsapp'}


class Metadata(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.values = {}
        self.in_head = False
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        if tag == 'head':
            self.in_head = True
        if tag == 'meta' and self.in_head:
            attrs = dict(attrs)
            key = attrs.get('property') or attrs.get('name')
            if key:
                self.values.setdefault(key, []).append(attrs.get('content', ''))

    def handle_endtag(self, tag):
        if tag == 'head':
            self.in_head = False


def jpeg_size(data):
    """Read intrinsic JPEG dimensions without trusting the file extension."""
    if data[:2] != b'\xff\xd8':
        raise ValueError('Not a JPEG')
    offset = 2
    frame_markers = {0xc0, 0xc1, 0xc2, 0xc3, 0xc5, 0xc6, 0xc7,
                     0xc9, 0xca, 0xcb, 0xcd, 0xce, 0xcf}
    while offset < len(data):
        if data[offset] != 0xff:
            raise ValueError('Invalid JPEG marker')
        while offset < len(data) and data[offset] == 0xff:
            offset += 1
        if offset >= len(data):
            break
        marker = data[offset]
        offset += 1
        if marker in {0xda, 0xd9}:
            break
        if marker == 0x01 or 0xd0 <= marker <= 0xd8:
            continue
        if offset + 2 > len(data):
            break
        length = struct.unpack('>H', data[offset:offset + 2])[0]
        if length < 2 or offset + length > len(data):
            raise ValueError('Truncated JPEG segment')
        if marker in frame_markers:
            if length < 8:
                raise ValueError('Invalid JPEG frame')
            height, width = struct.unpack('>HH', data[offset + 3:offset + 7])
            return width, height
        offset += length
    raise ValueError('JPEG dimensions not found')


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
                       ('allow', IMAGE_PATH + '$'), ('allow', LEGACY_IMAGE_PATH + '$'),
                       ('disallow', '/')]
    expected = [(SOCIAL_AGENTS, expected_social), ({'*'}, [('disallow', '/')])]
    return [] if groups == expected else ['Social preview crawl exception broadened or default block changed']


def check(root=ROOT):
    failures = []
    text = (root / 'index.html').read_text(encoding='utf-8')
    values = Metadata(text).values
    end = text.lower().find('</head>')
    if end < 0 or len(text[:end + 7].encode('utf-8')) >= 300_000:
        failures.append('Sharing head must finish within the first 300 KB')
    required = {
        'og:type': 'website', 'og:url': 'https://isotely.com/',
        'og:image': IMAGE_URL, 'og:image:secure_url': IMAGE_URL,
        'og:image:type': 'image/jpeg', 'twitter:image': IMAGE_URL,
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
        failures.append('Missing social JPEG')
    else:
        data = image.read_bytes()
        if len(data) > MAX_IMAGE_BYTES:
            failures.append('Social image exceeds the 200 KB mobile budget')
        try:
            width, height = jpeg_size(data)
            if values.get('og:image:width') != [str(width)] or values.get('og:image:height') != [str(height)]:
                failures.append('Declared image dimensions differ from JPEG')
            if width < 1200 or height < 627 or not 1.8 <= width / height <= 2.0:
                failures.append('Unsuitable social image size or aspect')
        except ValueError as error:
            failures.append('Invalid social JPEG: ' + str(error))
    failures.extend(check_robots((root / 'robots.txt').read_text(encoding='utf-8')))
    return failures


if __name__ == '__main__':
    errors = check()
    for error in errors:
        print('FAIL:', error)
    if not errors:
        print('PASS: static sharing metadata, mobile-sized JPEG and bounded crawler policy')
    raise SystemExit(bool(errors))

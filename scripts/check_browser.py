#!/usr/bin/env python3
"""Generate real Chromium evidence; machine success is not visual approval."""
from __future__ import annotations

import argparse
from functools import partial
import hashlib
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import subprocess
import tempfile
from threading import Thread
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
VIEWPORTS = [('desktop', 1440, 1000), ('mobile', 390, 844), ('narrow', 320, 740)]


class QuietFiles(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


def inspect_view(browser, name, width, height, origin, output):
    result = {'viewport': {'width': width, 'height': height}, 'passed': False}
    context = browser.new_context(viewport={'width': width, 'height': height},
                                  device_scale_factor=1, is_mobile=name != 'desktop',
                                  has_touch=name != 'desktop', reduced_motion='reduce',
                                  color_scheme='light', locale='en-US')
    page = context.new_page()
    errors, warnings, bad_responses, failed_requests, remote_requests = [], [], [], [], []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.on('console', lambda message: (errors if message.type == 'error' else warnings).append(message.text)
            if message.type in {'error', 'warning'} else None)
    page.on('response', lambda response: bad_responses.append({'url': response.url, 'status': response.status})
            if response.status >= 400 else None)
    page.on('requestfailed', lambda request: failed_requests.append({'url': request.url, 'failure': request.failure}))
    page.on('request', lambda request: remote_requests.append(request.url)
            if urlsplit(request.url).netloc != urlsplit(origin).netloc else None)
    screenshots = []

    def capture(suffix, full=False):
        filename = f'{name}-{suffix}.png'
        page.screenshot(path=str(output / filename), full_page=full)
        screenshots.append(filename)

    try:
        response = page.goto(origin + '/', wait_until='networkidle')
        assert response and response.status == 200, 'Home did not return 200'
        assert page.title() == 'Isotely.com — Equivalence Across Boundaries', 'Wrong document title'
        expect(page.get_by_role('heading', level=1)).to_have_text('Equivalence Across Boundaries.')
        expect(page.get_by_role('heading', name='A word with more than one lineage.')).to_be_visible()
        assert len(page.locator('main').inner_text()) > 1000, 'Meaningful main content missing'
        page.wait_for_function('Array.from(document.images).every(image => image.complete && image.naturalWidth > 0)')
        image_sizes = page.locator('img').evaluate_all('(images) => images.map(image => ({src: image.getAttribute("src"), width: image.naturalWidth, height: image.naturalHeight}))')
        assert image_sizes == [{'src': '/assets/images/isotely-hero-2026-12.png', 'width': 1536, 'height': 1024}], 'Hero failed to decode'
        layout = page.evaluate('''() => ({width: innerWidth, scrollWidth: document.documentElement.scrollWidth,
          offenders: Array.from(document.body.querySelectorAll('*')).filter(element => {
            if (element.classList.contains('skip-link')) return false;
            const bounds = element.getBoundingClientRect();
            return bounds.width > 0 && (bounds.right > innerWidth + 1 || bounds.left < -1);
          }).map(element => ({tag: element.tagName, className: element.className}))})''')
        assert layout['scrollWidth'] <= layout['width'] + 1, f'Horizontal page overflow: {layout}'
        assert not layout['offenders'], f'Clipped or overflowing elements: {layout["offenders"]}'
        capture('top')
        capture('full', full=True)

        anchor_observations = []
        for label, target in [('Explore the word', 'word'),
                              ('Read the historical source', 'source-history'),
                              ('Read the dictionary entry', 'source-biology'),
                              ('Discuss acquisition', 'acquisition')]:
            page.get_by_role('link', name=label, exact=True).click()
            assert page.url.endswith('#' + target), f'{label} did not change the URL fragment'
            expect(page.locator('#' + target)).to_be_in_viewport()
            anchor_observations.append({'link': label, 'fragment': target, 'visible': True})
        capture('acquisition')

        contact = page.get_by_role('link', name='Contact Sohadot', exact=True).get_attribute('href')
        assert contact == 'mailto:agent@sohadot.com?subject=Isotely.com%20acquisition%20inquiry'
        escrow = page.get_by_role('link', name='Escrow.com', exact=True)
        assert escrow.get_attribute('href') == 'https://www.escrow.com/'
        assert escrow.get_attribute('target') == '_blank'
        assert {'noopener', 'noreferrer'} <= set(escrow.get_attribute('rel').split())

        page.goto(origin + '/', wait_until='networkidle')
        links = page.locator('a[href]').evaluate_all('(anchors) => anchors.map(anchor => ({text: anchor.textContent.trim(), href: anchor.getAttribute("href")}))')
        keyboard = []
        for index, link in enumerate(links):
            page.keyboard.press('Tab')
            observed = page.evaluate('''(index) => {
              const element = document.activeElement, style = getComputedStyle(element), box = element.getBoundingClientRect();
              return {correct: element === document.querySelectorAll('a[href]')[index],
                text: element.textContent.trim(), href: element.getAttribute('href'),
                outline: style.outlineStyle, outlineWidth: parseFloat(style.outlineWidth),
                inViewport: box.width > 0 && box.height > 0 && box.left >= 0 && box.right <= innerWidth + 1 && box.bottom > 0 && box.top < innerHeight};
            }''', index)
            assert observed['correct'], f'Tab order differs at {index}: {observed}, expected {link}'
            assert observed['outline'] != 'none' and observed['outlineWidth'] >= 2, f'Focus indicator missing: {observed}'
            assert observed['inViewport'], f'Focused link is outside the viewport: {observed}'
            keyboard.append(observed)
            if index == 0:
                capture('focus')
        page.goto(origin + '/', wait_until='networkidle')
        page.keyboard.press('Tab')
        page.keyboard.press('Enter')
        assert page.url.endswith('#main'), 'Skip link did not reach main'
        expect(page.locator('main')).to_be_in_viewport()

        assert not errors, f'Browser console/page errors: {errors}'
        assert not bad_responses and not failed_requests, f'Resource failures: {bad_responses}, {failed_requests}'
        assert not remote_requests, f'Unexpected automatic external requests: {remote_requests}'
        result.update(passed=True, title=page.title(), images=image_sizes, layout=layout,
                      anchors=anchor_observations, keyboard=keyboard, contact_href=contact,
                      skip_link=True, external_links_activated=False)
    except Exception as error:
        result['failure'] = f'{type(error).__name__}: {error}'
        capture('failure')
    finally:
        result.update(screenshots=screenshots, console_errors=errors, console_warnings=warnings,
                      bad_responses=bad_responses, failed_requests=failed_requests,
                      automatic_external_requests=remote_requests)
        context.close()
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, default=Path(tempfile.mkdtemp(prefix='isotely-browser-')))
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietFiles, directory=str(ROOT)))
    Thread(target=server.serve_forever, daemon=True).start()
    origin = f'http://127.0.0.1:{server.server_port}'
    report = {'source_head': os.environ.get('SOURCE_HEAD'),
              'checkout_sha': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT).decode().strip(),
              'scope': 'Real Chromium rendering, keyboard and local anchor acceptance; visual approval and actual platform cards are separate.',
              'flow': 'Home renders -> explore/source/acquisition anchors and Tab/skip navigation -> intended content is visible with focus.',
              'surface_sha256': {path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest() for path in
                                 ['index.html', 'assets/site.css', 'assets/images/isotely-hero-2026-12.png',
                                  'assets/images/isotely-social-2026-12-v2.jpg', 'favicon.svg']},
              'viewports': {}}
    try:
        with sync_playwright() as driver:
            browser = driver.chromium.launch()
            report['browser'] = browser.version
            for name, width, height in VIEWPORTS:
                report['viewports'][name] = inspect_view(browser, name, width, height, origin, output)
            browser.close()
    finally:
        server.shutdown()
        report['passed'] = len(report['viewports']) == len(VIEWPORTS) and all(row['passed'] for row in report['viewports'].values())
        (output / 'observations.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
        print(json.dumps(report, ensure_ascii=False))
        print('Screenshots require actual visual review; this script does not authorize release.')
    return 0 if report['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())

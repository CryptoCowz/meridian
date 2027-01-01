#!/usr/bin/env python3
"""Read-only post-deploy UX scan for the synthetic Meridian static site.

Default target is the public origin. Override with --base-url or MERIDIAN_URL.
The scan never uploads, publishes or writes to the remote host.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urljoin, urlparse, urlunparse

import requests
from playwright.sync_api import sync_playwright

from browser_helpers import chromium_launch_options

ROOT = Path(__file__).resolve().parent
DEFAULT_BASE = 'https://semajhtims.com/meridian/'
WIDTHS = (320, 390, 768, 1024, 1440)
AXE_PATH = ROOT / 'vendor' / 'axe-core' / 'axe.min.js'
PILOT_14 = re.compile(r'14[\s-]*day.{0,48}pilot|pilot.{0,48}14[\s-]*day', re.I)
CHECK_TYPES = (
    'layout overflow',
    'covered control',
    'broken link',
    'missing image',
    'empty download',
    'console error',
    'failed request',
    'accessibility',
    'stale cache',
    'content/wording',
    'external link',
)


def parse_args():
    parser = argparse.ArgumentParser(description='Read-only Meridian post-deploy UX scan')
    parser.add_argument('--base-url', default=os.environ.get('MERIDIAN_URL', DEFAULT_BASE))
    parser.add_argument('--out-dir', default=str(ROOT / 'verification' / 'ux-scan'))
    parser.add_argument('--concurrency', type=int, default=1)
    parser.add_argument('--retries', type=int, default=4)
    return parser.parse_args()


def bust(url: str, token: str) -> str:
    parts = urlparse(url)
    query = dict(parse_qsl(parts.query, keep_blank_values=True))
    query['scan'] = token
    return urlunparse(parts._replace(query=urlencode(query)))


def same_origin(url: str, base: str) -> bool:
    left, right = urlparse(url), urlparse(base)
    return left.scheme in ('http', 'https') and left.netloc == right.netloc


def short_token(value: str) -> str:
    cleaned = re.sub(r'[^a-zA-Z0-9._/-]+', '-', value.strip())
    return cleaned.strip('-')[:80] or 'item'


class Scanner:
    def __init__(self, base: str, out_dir: Path, retries: int):
        self.base = base if base.endswith('/') else base + '/'
        self.base_path = urlparse(self.base).path.rstrip('/')
        self.out_dir = out_dir
        self.retries = retries
        self.token = datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')
        self.session = requests.Session()
        self.session.headers['User-Agent'] = 'MeridianUXScan/1.0 (read-only; synthetic prototype review)'
        self.findings = []
        self.passed_fingerprints = []
        self.pages = []
        self.screenshots = []

    def page_path(self, url: str) -> str:
        path = urlparse(url).path
        if self.base_path and path.startswith(self.base_path):
            path = path[len(self.base_path):] or '/'
        if not path.startswith('/'):
            path = '/' + path
        if path != '/' and path.endswith('/'):
            return path
        return path or '/'

    def buyer_facing(self, url: str) -> bool:
        path = self.page_path(url)
        return path in ('/', '/index.html', '/pilot.html', '/marketing/', '/marketing/index.html', '/marketing/toolkit/', '/marketing/toolkit/index.html')

    def fingerprint(self, page_path: str, width, check_type: str, token: str) -> str:
        width_part = 'all' if width in (None, 'all') else str(width)
        return f'{page_path}|{width_part}|{check_type}|{short_token(token)}'

    def record(self, *, page_url, width, check_type, token, passed, severity, description, evidence, suggested_fix=''):
        page_path = self.page_path(page_url) if page_url else '/'
        item = {
            'fingerprint': self.fingerprint(page_path, width, check_type, token),
            'page_url': page_url or self.base,
            'page_path': page_path,
            'widths': ['all'] if width in (None, 'all') else [width],
            'check_type': check_type,
            'severity': severity,
            'buyer_facing': self.buyer_facing(page_url or self.base),
            'description': description,
            'evidence': evidence,
            'suggested_fix': suggested_fix,
            'passed': bool(passed),
        }
        self.findings.append(item)
        if passed:
            self.passed_fingerprints.append(item['fingerprint'])
        flag = 'PASS' if passed else 'FAIL'
        view = '' if width in (None, 'all') else f' @{width}'
        print(f"{flag} {item['fingerprint']}{view} {description}", flush=True)
        return item

    def request(self, method, url, **kwargs):
        last = None
        timeout = kwargs.pop('timeout', 25)
        for attempt in range(self.retries):
            try:
                response = self.session.request(method, url, timeout=timeout, **kwargs)
                if response.status_code in (465, 502, 503, 504) and attempt + 1 < self.retries:
                    time.sleep(1.5 * (attempt + 1))
                    continue
                return response
            except requests.RequestException as exc:
                last = exc
                time.sleep(1.5 * (attempt + 1))
        raise last or RuntimeError(f'request failed: {url}')

    def discover_readers(self):
        catalog = json.loads((ROOT / 'resource-hub' / 'catalog.json').read_text())
        return [urljoin(self.base, 'resources/files/read/' + Path(item['source']).stem + '.html') for item in catalog['documents']]

    def page_urls(self):
        urls = [
            self.base,
            urljoin(self.base, 'pilot.html'),
            urljoin(self.base, 'marketing/'),
            urljoin(self.base, 'marketing/toolkit/'),
            urljoin(self.base, 'resources/'),
        ]
        urls.extend(self.discover_readers())
        return urls

    def content_length(self, url):
        target = bust(url, self.token)
        head = self.request('HEAD', target, allow_redirects=True)
        length = head.headers.get('Content-Length')
        if head.status_code < 400 and length and length.isdigit() and int(length) > 0:
            return head.status_code, int(length), 'HEAD'
        ranged = self.request('GET', target, headers={'Range': 'bytes=0-0'}, allow_redirects=True)
        match = re.search(r'/(\d+)$', ranged.headers.get('Content-Range', ''))
        if match and int(match.group(1)) > 0:
            return ranged.status_code, int(match.group(1)), 'RANGE'
        return ranged.status_code, 0, 'RANGE'

    def cache_freshness(self):
        assets = [
            'styles-audit.css',
            'styles-responsive.css',
            'marketing/assets/current-workspace.png',
            'social-preview.png',
            'resources/index.html',
            'resources/files/deployment.md',
            'resources/files/professional-missions.md',
            'resources/files/marketing-page.md',
        ]
        for relative in assets:
            plain = urljoin(self.base, relative)
            fresh = bust(plain, self.token)
            page_url = urljoin(self.base, relative)
            try:
                plain_res = self.request('GET', plain)
                fresh_res = self.request('GET', fresh)
                plain_hash = hashlib.sha256(plain_res.content).hexdigest()
                fresh_hash = hashlib.sha256(fresh_res.content).hexdigest()
                stale = plain_res.status_code == 200 and fresh_res.status_code == 200 and plain_hash != fresh_hash
                evidence = {
                    'plain_status': plain_res.status_code,
                    'fresh_status': fresh_res.status_code,
                    'plain_bytes': len(plain_res.content),
                    'fresh_bytes': len(fresh_res.content),
                    'plain_sha256': plain_hash,
                    'fresh_sha256': fresh_hash,
                    'cache_control': plain_res.headers.get('Cache-Control'),
                    'age': plain_res.headers.get('Age'),
                }
                self.record(
                    page_url=page_url,
                    width='all',
                    check_type='stale cache',
                    token=relative,
                    passed=not stale and plain_res.status_code == 200 and fresh_res.status_code == 200,
                    severity='High',
                    description=f'Plain URL for {relative} matches the cache-busted copy',
                    evidence=evidence,
                    suggested_fix='Keep content-hash query tags on HTML references and consider shorter Cache-Control for HTML, CSS and images.',
                )
            except Exception as exc:
                self.record(
                    page_url=page_url,
                    width='all',
                    check_type='stale cache',
                    token=relative,
                    passed=False,
                    severity='High',
                    description=f'Cache freshness check failed for {relative}',
                    evidence=str(exc),
                    suggested_fix='Retry the scan after the host recovers, then compare plain and cache-busted hashes.',
                )

    def page_kind(self, url: str) -> str:
        path = self.page_path(url)
        if path in ('/', '/index.html'):
            return 'home'
        if path.endswith('/pilot.html'):
            return 'pilot'
        if path.rstrip('/').endswith('/marketing/toolkit') or path.endswith('/marketing/toolkit/index.html'):
            return 'toolkit'
        if path.rstrip('/').endswith('/marketing') or path.endswith('/marketing/index.html'):
            return 'marketing'
        if path.rstrip('/').endswith('/resources') or path.endswith('/resources/index.html'):
            return 'resources'
        if '/resources/files/read/' in path:
            return 'reader'
        return 'other'

    def key_controls(self, page, url, width):
        kind = self.page_kind(url)
        selectors = {
            'home': ['.flow-step', 'a.resource-link', '.workspace-trust a'],
            'pilot': ['header nav a', 'a.button.primary'],
            'marketing': ['a[href="toolkit/index.html"]', 'a.top-demo'],
            'toolkit': ['header a', '.graphics a'],
            'resources': ['#resourceSearch', '[data-filter="all"]', '.hero-actions a'],
            'reader': ['.mini-header a', '.reader-aside a'],
        }.get(kind, ['a'])
        if kind == 'home' and width <= 900:
            # The six-screen step rail is hidden in reader mode; the mobile bar is the usable control.
            selectors = ['#meridianMobileBarToggle', 'a.resource-link', '.workspace-trust a']
        problems = []
        for selector in selectors:
            visible = page.locator(selector).locator('visible=true')
            if visible.count() == 0:
                problems.append({'selector': selector, 'reason': 'missing-or-hidden'})
                continue
            handle = visible.first
            handle.scroll_into_view_if_needed()
            page.wait_for_timeout(80)
            box = handle.bounding_box()
            if not box:
                problems.append({'selector': selector, 'reason': 'no-box'})
                continue
            covered = page.evaluate(
                '''([selector, x, y]) => {
                    const nodes = [...document.querySelectorAll(selector)].filter(el => {
                        const style = getComputedStyle(el);
                        const rect = el.getBoundingClientRect();
                        return style.display !== 'none' && style.visibility !== 'hidden' && rect.width > 0 && rect.height > 0;
                    });
                    const target = nodes[0];
                    const el = document.elementFromPoint(x, y);
                    return !(target && el && (target === el || target.contains(el) || el.contains(target)));
                }''',
                [selector, box['x'] + box['width'] / 2, box['y'] + min(box['height'] / 2, 12)],
            )
            if covered:
                problems.append({'selector': selector, 'reason': 'covered'})
        return problems

    def load_images(self, page):
        page.evaluate('''() => {
            document.querySelectorAll('img[loading="lazy"]').forEach(img => { img.loading = 'eager'; });
        }''')
        height = page.evaluate('document.body.scrollHeight')
        step = max(page.viewport_size['height'] - 40, 200)
        for offset in range(0, int(height) + step, step):
            page.evaluate(f'window.scrollTo(0, {offset})')
            page.wait_for_timeout(80)
        page.wait_for_timeout(250)
        return page.evaluate('''() => [...document.images].map(img => ({src: img.currentSrc || img.src, w: img.naturalWidth, h: img.naturalHeight, complete: img.complete}))''')

    def scan_page(self, browser, url, width):
        context = browser.new_context(viewport={'width': width, 'height': 900 if width >= 768 else 844}, reduced_motion='reduce')
        page = context.new_page()
        page.set_default_timeout(20000)
        console_errors = []
        failed = []
        page.on('console', lambda msg: console_errors.append(msg.text) if msg.type == 'error' else None)
        page.on('pageerror', lambda exc: console_errors.append(str(exc)))

        def on_response(response):
            if same_origin(response.url, self.base) and response.status >= 400:
                failed.append({'url': response.url, 'status': response.status})

        page.on('response', on_response)
        target = bust(url, self.token)
        last_error = None
        response = None
        for attempt in range(self.retries):
            try:
                response = page.goto(target, wait_until='networkidle')
                last_error = None
                break
            except Exception as exc:
                last_error = exc
                time.sleep(1.5 * (attempt + 1))
        if last_error:
            self.record(page_url=url, width=width, check_type='broken link', token='page', passed=False, severity='Critical', description='Page failed to load', evidence=str(last_error), suggested_fix='Confirm the route returns 200 and retry after host timeouts clear.')
            context.close()
            return
        page.evaluate('document.fonts && document.fonts.ready')
        page.wait_for_timeout(200)
        status = response.status if response else 0
        self.record(page_url=url, width=width, check_type='broken link', token='page', passed=status == 200, severity='Critical', description='Page returns 200', evidence={'status': status}, suggested_fix='Restore the missing public file or route.')
        overflow = page.evaluate('({scroll: document.documentElement.scrollWidth, inner: innerWidth, overflow: document.documentElement.scrollWidth > innerWidth + 1})')
        shot = None
        if overflow['overflow'] or (url.rstrip('/') == self.base.rstrip('/') and width in (390, 768, 1440)):
            name = f"{self.page_path(url).strip('/').replace('/', '-') or 'homepage'}-{width}.png"
            shot = self.out_dir / name
            page.screenshot(path=str(shot), full_page=False)
            if url.rstrip('/') == self.base.rstrip('/') and width in (390, 768, 1440):
                homepage = self.out_dir / f'homepage-{width}.png'
                if shot != homepage:
                    homepage.write_bytes(shot.read_bytes())
                self.screenshots.append(str(homepage))
        self.record(page_url=url, width=width, check_type='layout overflow', token='document', passed=not overflow['overflow'], severity='High', description='No horizontal overflow', evidence={'metrics': overflow, 'screenshot': str(shot) if shot else ''}, suggested_fix='Wrap or shrink the overflowing element so scrollWidth stays within the viewport.')
        covered = self.key_controls(page, url, width)
        self.record(page_url=url, width=width, check_type='covered control', token='nav', passed=not covered, severity='High', description='Key navigation controls are visible and not intercepted', evidence=covered, suggested_fix='Move or restack the covering element so the control can receive the click.')
        self.record(page_url=url, width=width, check_type='console error', token='console', passed=not console_errors, severity='Medium', description='No console errors', evidence=console_errors[:8], suggested_fix='Fix the script or missing asset that raised the console error.')
        self.record(page_url=url, width=width, check_type='failed request', token='same-origin', passed=not failed, severity='High', description='No same-origin 4xx or 5xx asset responses', evidence=failed[:8], suggested_fix='Publish the missing same-origin asset or correct the reference.')
        images = self.load_images(page)
        bad_images = [img for img in images if img['src'] and (not img['complete'] or img['w'] <= 0 or img['h'] <= 0)]
        self.record(page_url=url, width=width, check_type='missing image', token='images', passed=not bad_images, severity='High', description='All images load with non-zero natural size', evidence=bad_images[:8], suggested_fix='Point the image at a published file and confirm it decodes.')
        downloads = page.evaluate('''() => [...document.querySelectorAll("a[download], a[href]")].map(a => a.href).filter(href => /\\.(zip|md|pdf)(\\?|$)/i.test(href))''')
        bad_downloads = []
        seen = set()
        for href in downloads:
            clean = href.split('#', 1)[0]
            if clean in seen or not same_origin(clean, self.base):
                continue
            seen.add(clean)
            try:
                status_code, length, method = self.content_length(clean)
                if status_code >= 400 or length <= 0:
                    bad_downloads.append({'url': clean, 'status': status_code, 'bytes': length, 'method': method})
            except Exception as exc:
                bad_downloads.append({'url': clean, 'error': str(exc)})
        self.record(page_url=url, width=width, check_type='empty download', token='downloads', passed=not bad_downloads, severity='High', description='Download links return a non-zero size', evidence=bad_downloads[:8], suggested_fix='Replace the empty or missing download with the complete published file.')
        flagged = PILOT_14.findall(page.inner_text('body'))
        self.record(page_url=url, width=width, check_type='content/wording', token='14-day-pilot', passed=not flagged, severity='Medium', description='No 14-day pilot wording', evidence=flagged, suggested_fix='Describe the proposed evaluation as a four-week read-only pilot.')
        external = page.evaluate('''() => [...document.querySelectorAll("a[href]")].map(a => a.href).filter(href => /^https?:/i.test(href))''')
        bad_external = []
        for href in sorted(set(external)):
            if same_origin(href, self.base):
                continue
            parsed = urlparse(href)
            if parsed.scheme != 'https' or not parsed.netloc:
                bad_external.append(href)
        self.record(page_url=url, width=width, check_type='external link', token='https', passed=not bad_external, severity='Low', description='External links use HTTPS and a host name', evidence=bad_external[:8], suggested_fix='Use an absolute HTTPS URL for each external link.')
        if AXE_PATH.is_file():
            page.add_script_tag(path=str(AXE_PATH))
            results = page.evaluate('''async () => {
                const out = await axe.run(document, {resultTypes: ['violations']});
                return out.violations.filter(v => v.impact === 'serious' || v.impact === 'critical').map(v => ({id: v.id, impact: v.impact, help: v.help, nodes: v.nodes.length}));
            }''')
            severity = 'Critical' if any(item['impact'] == 'critical' for item in results) else 'High'
            self.record(page_url=url, width=width, check_type='accessibility', token='axe-serious-critical', passed=not results, severity=severity if results else 'High', description='No serious or critical axe violations', evidence=results, suggested_fix='Fix the reported axe rule on the named page and width.')
        else:
            self.record(page_url=url, width=width, check_type='accessibility', token='axe-serious-critical', passed=False, severity='High', description='axe-core is available', evidence='vendor/axe-core/axe.min.js is missing', suggested_fix='Restore the vendored axe-core script.')
        self.pages.append({'url': url, 'path': self.page_path(url), 'width': width, 'status': status})
        context.close()
        time.sleep(0.12)

    def write_reports(self):
        self.out_dir.mkdir(parents=True, exist_ok=True)
        failed = [item for item in self.findings if not item['passed']]
        severity_counts = {level: 0 for level in ('Critical', 'High', 'Medium', 'Low')}
        for item in failed:
            severity_counts[item['severity']] = severity_counts.get(item['severity'], 0) + 1
        pages_scanned = sorted({item['path'] for item in self.pages})
        payload = {
            'base_url': self.base,
            'scanned_at_utc': datetime.now(timezone.utc).isoformat(),
            'read_only': True,
            'summary': {
                'pages_scanned': pages_scanned,
                'page_count': len(pages_scanned),
                'widths': list(WIDTHS),
                'checks_passed': len(self.findings) - len(failed),
                'checks_failed': len(failed),
                'checks_total': len(self.findings),
                'counts_by_severity': severity_counts,
            },
            'passed_fingerprints': self.passed_fingerprints,
            'findings': self.findings,
            'screenshots': self.screenshots,
        }
        (self.out_dir / 'results.json').write_text(json.dumps(payload, indent=2) + '\n')
        lines = [
            '# Meridian post-deploy UX scan',
            '',
            f'- Base URL: `{self.base}`',
            f'- Scanned at: {payload["scanned_at_utc"]}',
            f'- Pages scanned: {len(pages_scanned)}',
            f'- Widths: {", ".join(str(width) for width in WIDTHS)}',
            f'- Result: **{payload["summary"]["checks_passed"]}/{payload["summary"]["checks_total"]}** checks passed',
            f'- Failed by severity: Critical {severity_counts["Critical"]}, High {severity_counts["High"]}, Medium {severity_counts["Medium"]}, Low {severity_counts["Low"]}',
            '- Mode: read-only, cache-busted fetches, no uploads',
            '',
            '## Failures',
            '',
        ]
        if not failed:
            lines.append('No failed checks.')
        else:
            for item in failed:
                lines.append(f"- `{item['fingerprint']}` [{item['severity']}] {item['description']}")
        lines += ['', '## Screenshots', '']
        for shot in self.screenshots:
            lines.append(f'- `{shot}`')
        (self.out_dir / 'report.md').write_text('\n'.join(lines) + '\n')
        print(f"UX SCAN: {payload['summary']['checks_passed']}/{payload['summary']['checks_total']} passed; {len(failed)} failed", flush=True)
        print(f'Report: {self.out_dir / "report.md"}', flush=True)
        return 0 if not failed else 1


def main():
    args = parse_args()
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    scanner = Scanner(args.base_url, out_dir, args.retries)
    scanner.cache_freshness()
    urls = scanner.page_urls()
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(**chromium_launch_options(headless=True, args=['--no-sandbox']))
        for url in urls:
            for width in WIDTHS:
                scanner.scan_page(browser, url, width)
        browser.close()
    raise SystemExit(scanner.write_reports())


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Verify an isolated strict-static export; never treat this as hosted-route evidence.

Run against a separate copy of dist/ on a loopback-only static server. The
published routes policy and generated platform sitemap/robots/cache behavior
still require verification after an explicitly authorized publication.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from html.parser import HTMLParser
import json
import mimetypes
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit
from urllib.request import urljoin
from playwright.sync_api import sync_playwright
import requests

UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/156.0 Safari/537.36 MeridianVerification/1.0'
CRAWLERS = {
    'Googlebot': 'Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)',
    'Bingbot': 'Mozilla/5.0 (compatible; bingbot/2.0; +http://www.bing.com/bingbot.htm)',
    'Twitterbot': 'Twitterbot/1.0',
    'Facebook': 'facebookexternalhit/1.1',
}
class Metadata(HTMLParser):
    def __init__(self):
        super().__init__()
        self.values = {}
        self.headings = []
        self.assets = []
        self.current = None
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'title':
            self.current = 'title'
        elif tag in ('h1', 'h2'):
            self.headings.append(tag)
        elif tag == 'meta':
            key = a.get('name', a.get('property', ''))
            if key:
                self.values[key] = a.get('content', '')
        elif tag == 'link' and 'stylesheet' in a.get('rel', ''):
            self.assets.append(a.get('href', ''))
        elif tag == 'script' and a.get('src'):
            self.assets.append(a['src'])
    def handle_data(self, data):
        if self.current == 'title':
            self.values['title'] = data.strip()
    def handle_endtag(self, tag):
        if tag == 'title':
            self.current = None


def local_base(base):
    parsed = urlsplit(base)
    if parsed.scheme not in ('http', 'https') or parsed.hostname not in ('127.0.0.1', 'localhost'):
        raise SystemExit('Refusing non-loopback verification target. Hosted routes need a separate authorized check.')
    return base.rstrip('/') + '/'


def mime(path):
    return mimetypes.guess_type(path)[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-url', default='http://127.0.0.1:3100')
    parser.add_argument('--export-dir', type=Path, default=Path('dist'))
    parser.add_argument('--manifest', type=Path, default=Path('public/manus-routes.json'))
    parser.add_argument('--metadata', type=Path, default=Path('publishing-metadata.json'))
    parser.add_argument('--output', type=Path, default=Path('/tmp/meridian-staging-verification/route-results.json'))
    args = parser.parse_args()
    base = local_base(args.base_url)
    session = requests.Session()
    session.headers['User-Agent'] = UA
    checks = []
    def check(name, passed, detail=''):
        checks.append({'name': name, 'passed': bool(passed), 'detail': str(detail)})
        print(('PASS' if passed else 'FAIL'), name, detail)
    def get(path, headers=None, method='GET'):
        return session.request(method, base + path.lstrip('/'), headers=headers, timeout=15)
    files = sorted(p for p in args.export_dir.rglob('*') if p.is_file())
    check('staging export contains files', bool(files), f'{len(files)} files')
    known_get = {}
    for file in files:
        rel = file.relative_to(args.export_dir).as_posix()
        path = '/' + rel
        r = get(path)
        expected = mime(rel)
        check(f'GET exact asset 200: {rel}', r.status_code == 200, f'HTTP {r.status_code}')
        check(f'GET exact asset bytes: {rel}', r.content == file.read_bytes(), f'{len(file.read_bytes())} bytes')
        if expected:
            check(f'GET exact asset MIME: {rel}', r.headers.get('Content-Type', '').split(';')[0].lower() == expected, r.headers.get('Content-Type', ''))
        check(f'GET exact asset not an HTML fallback: {rel}', rel == 'index.html' or r.headers.get('Content-Type', '').split(';')[0] != 'text/html', r.headers.get('Content-Type', ''))
        if not rel.endswith('.md'):
            check(f'GET exact asset no X-Frame DENY: {rel}', 'DENY' not in r.headers.get('X-Frame-Options', '').upper())
        h = get(path, method='HEAD')
        check(f'HEAD exact asset 200: {rel}', h.status_code == 200, f'HTTP {h.status_code}')
        check(f'HEAD exact asset empty body: {rel}', h.content == b'')
        check(f'HEAD exact asset length: {rel}', h.headers.get('Content-Length') == str(len(r.content)), h.headers.get('Content-Length', ''))
        if rel == 'index.html':
            known_get['/index.html'] = r.content
        known_get[path] = r.content
    root = get('/')
    check('root GET 200 HTML', root.status_code == 200 and root.headers.get('Content-Type', '').startswith('text/html'), root.headers.get('Content-Type', ''))
    check('root matches committed export', root.content == (args.export_dir / 'index.html').read_bytes())
    check('index.html direct GET 200', known_get.get('/index.html') == root.content, 'same bytes as root entry')
    check('query parameter preserves entry', get('/?render=1').status_code == 200 and get('/?render=1').content == root.content)
    check('repeated render query preserves entry', get('/?render=1&render=0').content == root.content)
    check('unknown query 404', get('/missing-page?render=1').status_code == 404)
    check('fragment ignored by HTTP entry', get('/?render=1#client-room').content == root.content)
    for suffix, expected in [('.html', 'text/html'), ('.css', 'text/css'), ('.js', 'text/javascript'), ('.json', 'application/json'), ('.png', 'image/png'), ('.ttf', 'font/ttf')]:
        path = next((p for p in known_get if p.endswith(suffix)), None)
        check('known content-type: ' + suffix, path is not None and session.get(base + path.lstrip('/')).headers.get('Content-Type', '').split(';')[0].lower() == expected)
    html_assets = re.findall(r'(?:href|src)=[\"\']([^\"\']+)', root.text)
    relative_assets = [a for a in html_assets if not re.match(r'^(?:https?:|data:|mailto:|#)', a) and not a.startswith('/')]
    check('initial HTML asset references present', bool(relative_assets), f'{len(relative_assets)} references')
    for asset in relative_assets:
        resolved = urljoin('/', asset)
        check('initial HTML asset resolves 200: ' + asset, session.get(urljoin(base, asset)).status_code == 200)
    css_font_assets = []
    for css in args.export_dir.rglob('*.css'):
        rel = css.relative_to(args.export_dir).as_posix()
        for ref in re.findall(r'url\([\"\']?([^\)\"\'\s]+)', css.read_text()):
            if ref.startswith(('http:', 'https:', 'data:', '#')):
                continue
            resolved = urljoin('/' + rel, ref)
            css_font_assets.append(resolved)
            check('CSS font asset resolves 200: ' + resolved, session.get(urljoin(base, resolved)).status_code == 200)
    check('CSS font references present', bool(css_font_assets), f'{len(css_font_assets)} bundled font references')
    missing = [
        '/missing-page', '/unknown/deep/path', '/missing.css', '/missing.js',
        '/missing.json', '/missing.png', '/missing.ttf', '/fonts/missing.woff2',
        '/assets/missing.png', '/index.html/', '/404', '/404/', '/meridian/',
        '/health', '/robots.txt', '/sitemap.xml', '/manus-oauth/callback', '/api/missing',
    ]
    for path in missing:
        r = get(path)
        check('unknown/non-export route 404: ' + path, r.status_code == 404, f'HTTP {r.status_code}')
        check('unknown route has no app document: ' + path, b'Meridian | Matter Control Prototype' not in r.content)
        check('unknown route HEAD 404: ' + path, get(path, method='HEAD').status_code == 404)
    for name, ua in CRAWLERS.items():
        r = get('/', headers={'User-Agent': ua})
        check(name + ' staging root 200 initial HTML', r.status_code == 200 and 'Meridian | Matter Control Prototype' in r.text)
        r = get('/unknown/crawler-route', headers={'User-Agent': ua})
        check(name + ' unknown route 404', r.status_code == 404 and b'Meridian | Matter Control Prototype' not in r.content)
    traversal = [
        '/%2e%2e/meridian/README.md', '/..%2fserver.py', '/%2e%2e%2fREADME.md',
        '/assets/%2e%2e%2f%2e%2e%2findex.html', '/%5cserver.py', '/%2e%2e%5cREADME.md',
    ]
    for path in traversal:
        r = get(path)
        # Requests/HTTP normalize encoded dot segments before transmitting them.
        # A normalized 200 is acceptable only when it serves an export-owned file.
        safe_normalized = r.status_code == 200 and r.content in known_get.values()
        check('traversal cannot expose outside-export source: ' + path, r.status_code in (400, 403, 404) or safe_normalized, f'HTTP {r.status_code}; safe export normalization={safe_normalized}')
        check('traversal exposes no server source: ' + path, b'SimpleHTTPRequestHandler' not in r.content and b'class PrototypeHandler' not in r.content)
    for method in ('POST', 'PUT', 'PATCH', 'DELETE'):
        for path in ('/', '/manus-routes.json', '/missing-page'):
            r = get(path, method=method)
            check('non-GET method rejected: ' + method + ' ' + path, r.status_code in (400, 404, 405, 501), f'HTTP {r.status_code}')
    metadata = Metadata()
    metadata.feed(root.text)
    title = metadata.values.get('title', '')
    description = metadata.values.get('description', '')
    keywords = [v.strip() for v in metadata.values.get('keywords', '').split(',') if v.strip()]
    check('title platform threshold 30–60', 30 <= len(title) <= 60, f'{len(title)} characters')
    check('description platform threshold 50–160', 50 <= len(description) <= 160, f'{len(description)} characters')
    check('keywords platform threshold 3–8', 3 <= len(keywords) <= 8, f'{len(keywords)} keywords')
    check('metadata heading H1/H2 present', 'h1' in metadata.headings and 'h2' in metadata.headings, str(metadata.headings))
    check('OG type/title/site name present', metadata.values.get('og:type') == 'website' and metadata.values.get('og:title') == title and metadata.values.get('og:site_name') == 'Meridian')
    check('OG and Twitter description match', metadata.values.get('og:description') == description == metadata.values.get('twitter:description'))
    check('Twitter large-image card present', metadata.values.get('twitter:card') == 'summary_large_image')
    check('absolute image tags omitted until deployed', not metadata.values.get('og:image') and not metadata.values.get('twitter:image'))
    check('initial body contains substantive prototype content', b'Stock Purchase Agreement' in root.content and b'Data Breach Indemnity' in root.content and b'Good morning, Maya.' in root.content)
    check('initial HTML body is not an empty mount', len(root.text) > 40000, f'{len(root.content)} bytes')
    source_manifest = json.loads(args.manifest.read_text())
    runtime_manifest = get('/manus-routes.json')
    check('runtime manifest 200 JSON', runtime_manifest.status_code == 200 and runtime_manifest.headers.get('Content-Type', '').startswith('application/json'))
    check('runtime manifest matches source', json.loads(runtime_manifest.content) == source_manifest)
    check('manifest only lists one root page route', source_manifest == {'routes': [{'path': '/', 'title': title}]})
    record = json.loads(args.metadata.read_text())
    check('metadata title matches manifest and HTML', record['product']['title'] == title)
    check('canonical and OG URL use confirmed origin', record['social_preview']['canonical_url'] == record['social_preview']['og_url'] == record['public_origin'])
    check('pending image URL remains explicit', record['social_preview']['og_image_absolute_url'] is None)
    from PIL import Image
    with Image.open(args.export_dir / 'social-preview.png') as image:
        check('social preview exact 1200×630 PNG', image.format == 'PNG' and image.size == (1200, 630), str(image.size))
    check('staging has no denied framing header', 'DENY' not in root.headers.get('X-Frame-Options', '').upper())
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path='/usr/bin/chromium', headless=True, args=['--no-sandbox'])
        page = browser.new_page(viewport={'width': 1600, 'height': 1000})
        browser_errors, failed_requests = [], []
        page.on('pageerror', lambda e: browser_errors.append(str(e)))
        page.on('requestfailed', lambda r: failed_requests.append(r.url))
        response = page.goto(base + '?render=1', wait_until='networkidle')
        page.evaluate('document.fonts.ready')
        check('Chromium staging root response 200', response.status == 200)
        check('Chromium staging asset requests succeed', not failed_requests, str(failed_requests))
        check('Chromium staging has no JavaScript errors', not browser_errors, str(browser_errors))
        for family in ('Inter', 'IBM Plex Mono', 'Source Serif 4'):
            check('bundled font loaded: ' + family, page.evaluate('(f) => document.fonts.check(`16px "${f}"`)', family))
        check('four client-state surfaces available', page.locator('.flow-screen').count() == 4)
        check('frame width preserved at 1600', page.locator('#screen-mission-control').evaluate('e => e.getBoundingClientRect().width') == 1600)
        check('staging render mode does not seed writes', page.evaluate('MeridianProduction.summary().auditCount') == 0)
        browser_version = browser.version
        browser.close()
    results = {
        'environment': 'isolated local strict-static staging',
        'base_url': base,
        'generated_at': datetime.now(timezone.utc).isoformat(),
        'export_file_count': len(files),
        'browser': 'Chromium ' + browser_version,
        'published_route_verified': False,
        'policy_scope': 'The HTTP server serves only the isolated export with no SPA fallback. The stored hosted policy is /* → static without spaFallback. This is not hosted-platform route verification.',
        'platform_error_body': 'Local Python error pages are not asserted empty. The platform static 404 contract has an empty body.',
        'not_verified': [
            'Hosted route matching after publication',
            'Generated platform sitemap.xml and robots.txt',
            'Published cache headers, CDN/badge injection and canonical HTML enrichment',
            'Safari/mobile browser behavior',
        ],
        'total_checks': len(checks),
        'passed': sum(c['passed'] for c in checks),
        'failed': sum(not c['passed'] for c in checks),
        'checks': checks,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(results, indent=2) + '\n')
    print(f"\n{results['passed']}/{results['total_checks']} route checks passed; {results['failed']} failed")
    print('Hosted routing remains unverified; no publication was performed.')
    if results['failed']:
        raise SystemExit(1)


if __name__ == '__main__':
    main()

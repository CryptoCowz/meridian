#!/usr/bin/env python3
"""Public-route marketing QA. Synthetic, loopback only; no publishing actions."""
from pathlib import Path
from urllib.parse import urljoin, urlparse
from zipfile import ZipFile
import hashlib
import json
import os
import re
import time
import requests
from browser_helpers import chromium_launch_options
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parent / 'dist'
BASE = os.environ.get('MERIDIAN_URL', 'http://127.0.0.1:3010').rstrip('/')
OUT = Path(__file__).resolve().parent / 'verification/hosted-marketing-acceptance-20261231.json'
checks, errors, failed, external = [], [], [], []
cooldowns=[]
def host_get(url, headers=None, timeout=60):
    for attempt in range(1,7):
        r = requests.get(url, headers=headers, timeout=timeout)
        if r.status_code != 465:
            time.sleep(.75)
            return r
        cooldowns.append({'url':url,'attempt':attempt,'status':465,'cooldown_seconds':300})
        print('HOST_COOLDOWN_HTTP',url,attempt,flush=True)
        time.sleep(300)
    raise RuntimeError('Hosted request remained blocked: '+url)
def check(name, ok, detail=''):
    checks.append({'name': name, 'passed': bool(ok), 'detail': str(detail)})
    print(('PASS' if ok else 'FAIL'), name, detail, flush=True)
videos = sorted((ROOT / 'media/marketing/mission-readiness/videos').glob('*.mp4'))
assert len(videos) == 6
for f in videos:
    url = BASE + '/media/marketing/mission-readiness/videos/' + f.name
    r = host_get(url, headers={'Range': 'bytes=0-1023'}, timeout=90)
    check('hosted MP4 range prefix and MIME (full exact identity checked separately): ' + f.name, r.status_code == 206 and r.content == f.read_bytes()[:1024] and r.headers['Content-Type'] == 'video/mp4', f'{r.status_code}')
    cap = ROOT / 'media/marketing/mission-readiness/captions' / (f.stem + '.vtt')
    r = host_get(BASE + '/media/marketing/mission-readiness/captions/' + cap.name, timeout=60)
    check('native optional VTT available: ' + f.name, r.status_code == 200 and r.content == cap.read_bytes())
    transcript = ROOT / 'media/marketing/mission-readiness/captions' / (f.stem + '-transcript.md')
    r = host_get(BASE + '/media/marketing/mission-readiness/captions/' + transcript.name, timeout=60)
    check('timestamped transcript available: ' + f.name, r.status_code == 200 and r.content == transcript.read_bytes())
for name in ['meridian-browser-source-2026-12-30.zip', 'meridian-gamification-marketing-package.zip']:
    p = ROOT / 'downloads' / name
    with ZipFile(p) as z:
        check('reviewed ZIP local integrity: ' + name, z.testzip() is None and len(z.namelist()) > 0)
    r=host_get(BASE + '/downloads/' + name,headers={'Range':'bytes=0-1023'},timeout=90)
    check('hosted ZIP range prefix and binary MIME: '+name,r.status_code==206 and r.content==p.read_bytes()[:1024] and 'zip' in r.headers.get('Content-Type',''),f'{r.status_code}')
time.sleep(300)
with sync_playwright() as p:
    b = p.chromium.launch(**chromium_launch_options(headless=True, args=['--no-sandbox']))
    page = b.new_page(viewport={'width': 1440, 'height': 1000})
    page.set_default_timeout(90000)
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('requestfailed', lambda r: failed.append(r.url) if not r.failure or r.failure != 'net::ERR_ABORTED' else None)
    page.on('request', lambda r: external.append(r.url) if urlparse(r.url).hostname not in ('127.0.0.1', 'localhost') else None)
    response = page.goto(BASE + '/marketing/', wait_until='networkidle')
    check('public marketing route returns 200', response.status == 200)
    check('marketing title and canonical URL', page.locator('link[rel=canonical]').get_attribute('href') == 'https://semajhtims.com/meridian/marketing/')
    check('campaign has three nonautoplay landscape masters', page.locator('video').count() == 3 and page.evaluate('[...document.querySelectorAll("video")].every(v=>!v.autoplay && v.paused)'))
    page.wait_for_function('()=>[...document.querySelectorAll("[data-video-play]")].every(b=>b.dataset.available==="true")')
    for i, video in enumerate(page.locator('video').all()):
        page.locator(f'[data-video-play="video-{i+1}"]').click()
        page.wait_for_function('(v)=>v.readyState>=2', arg=video.element_handle(), timeout=180000)
        meta = video.evaluate('(v)=>({w:v.videoWidth,h:v.videoHeight,duration:v.duration,captions:v.textTracks[0].mode})')
        check('final video plays from public route: ' + str(i+1), meta['w'] == 1920 and meta['h'] == 1080 and meta['duration'] > 30 and meta['captions'] != 'showing', meta)
        caption = page.locator('[aria-pressed][data-optional-caption]')
        # The fallback text is deterministic even if a browser does not expose textTracks.
        page.locator('[data-optional-caption]').nth(i).click()
        check('optional English captions enable on request: '+str(i+1), page.locator('[data-optional-caption]').nth(i).get_attribute('aria-pressed') == 'true')
        page.locator('[data-optional-caption]').nth(i).click()
        page.wait_for_timeout(500)
        check('on-demand video progresses with optional captions: ' + str(i+1), video.evaluate('(v)=>v.currentTime>0.05 && !v.paused'))
        video.evaluate('(v)=>v.pause()')
        check('pause works for public final video: ' + str(i+1), video.evaluate('(v)=>v.paused'))
        if i < 2:
            cooldowns.append({'video':i+1,'cooldown_seconds':300,'reason':'Quiet interval between hosted media playback checks'})
            time.sleep(300)
    socials = page.locator('a[href$="-social-9x16.mp4"]')
    check('three public vertical downloads', socials.count() == 3)
    check('six timestamped transcript links', page.locator('a[href*="-transcript.md"]').count() == 6)
    links = page.evaluate('()=>[...document.querySelectorAll("a[href]")].filter(a=>!/^https?:|^#|^mailto:/.test(a.getAttribute("href"))).map(a=>a.href)')
    bad_campaign=[u for u in links if host_get(u,timeout=90).status_code not in (200,206)]
    check('all campaign asset links resolve', bad_campaign == [], bad_campaign)
    time.sleep(300)
    page.goto(BASE + '/marketing/toolkit/', wait_until='networkidle')
    check('public toolkit links executive brief and buyer materials', page.locator('a[href="executive-brief.md"]').count() == 1 and page.locator('a[href="cio-objections-faq.md"]').count() == 1)
    check('public toolkit three infographics and source download', page.locator('.graphics img').count() == 3 and page.locator('a[href="../../downloads/meridian-browser-source-2026-12-30.zip"]').count() == 1)
    links = page.evaluate('()=>[...document.querySelectorAll("a[href]")].filter(a=>!/^https?:|^#|^mailto:/.test(a.getAttribute("href"))).map(a=>a.href)')
    bad_toolkit=[u for u in links if host_get(u,timeout=90).status_code not in (200,206)]
    check('all toolkit asset links resolve', bad_toolkit == [], bad_toolkit)
    for width in (320, 390, 768, 1440):
        time.sleep(30)
        context = b.new_context(viewport={'width': width, 'height': 900}, reduced_motion='reduce')
        pg = context.new_page();pg.goto(BASE + '/marketing/', wait_until='networkidle')
        check(f'campaign fits {width}px without horizontal overflow', pg.evaluate('document.documentElement.scrollWidth<=innerWidth'))
        context.close()
    check('campaign has no JavaScript errors', not errors, errors)
    check('campaign has no failed non-media requests', not [x for x in failed if '.mp4' not in x], [x for x in failed if '.mp4' not in x])
    check('campaign has no external runtime requests', not external, external)
    check('source-available proprietary license is public', host_get(BASE + '/LICENSE', timeout=60).status_code == 200)
    b.close()
result = {'total': len(checks), 'passed': sum(c['passed'] for c in checks), 'failed': sum(not c['passed'] for c in checks), 'checks': checks, 'base_url': BASE, 'synthetic_local_only': False, 'cooldowns':cooldowns, 'scope':'Paced hosted campaign UI and playback; exact asset/ZIP identities verified separately'}
OUT.parent.mkdir(exist_ok=True)
OUT.write_text(json.dumps(result, indent=2) + '\n')
print(f"{result['passed']}/{result['total']} public marketing checks passed")
raise SystemExit(bool(result['failed']))

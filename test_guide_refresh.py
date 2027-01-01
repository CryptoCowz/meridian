#!/usr/bin/env python3
"""Verify current Meridian guide provenance and documentation refresh without live-tenant claims."""
from pathlib import Path
import ast
import hashlib
import json
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
HUB = ROOT / 'resource-hub'
catalog = json.loads((HUB / 'catalog.json').read_text())
docs = catalog['documents']
manifest = json.loads((ROOT / 'resource-hub-manifest.json').read_text())
manifest_docs = {d['source']: d for d in manifest['catalog']['documents']}
checks = []

def check(name, condition, detail=''):
    checks.append({'name': name, 'passed': bool(condition), 'detail': str(detail)})
    print(('PASS' if condition else 'FAIL') + ' ' + name + ' ' + str(detail), flush=True)

tree = ast.parse((ROOT / 'refresh_guides.py').read_text())
roles = {}
for node in tree.body:
    if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'ROLES' for t in node.targets):
        roles = ast.literal_eval(node.value)

new_guides = {'professional-missions.md', 'marketing-page.md'}
legacy_docs = [d for d in docs if d['source'] not in new_guides]
added_docs = [d for d in docs if d['source'] in new_guides]
all_unique = len({d['source'] for d in docs}) == len(docs)
check('all 33 catalog guide identities are unique', len(docs) == 33 and all_unique and len(legacy_docs) == 31 and {d['source'] for d in added_docs} == new_guides)
review_dates = {'start-here.md', 'deployment.md', 'private-harness-run.md', 'private-harness-architecture.md'}
def expected_date(d):
 if d['source'] in new_guides:
  return '30 December 2026'
 return '27 December 2026' if d['source'] in review_dates else '24 December 2026'
heading_title = lambda source: 'Current product and source' if source == 'deployment.md' else roles[Path(source).stem][0]
check('every guide preserves its documented review date', all(d['date'] == expected_date(d) and d['reviewed'] == expected_date(d) for d in docs))
check('every source contains one refresh notice and current section', all((HUB / 'docs' / d['source']).read_text().count('<!-- guide-refresh-2026-12-24 -->') == (0 if d['source'] == 'deployment.md' else 1) and '## ' + heading_title(d['source']) + ' — ' + expected_date(d) in (HUB / 'docs' / d['source']).read_text() for d in legacy_docs))
historical = {d['source'] for d in docs if d.get('historical')}
check('three original legacy snapshots remain historical', historical == {'webserver-manual.md', 'four-screen-build-notes.md', 'instructional-server-setup.md'}, sorted(historical))

def refresh_section(source):
    text = (HUB / 'docs' / source).read_text()
    if Path(source).stem == 'navigation-booklet':
        return text  # Modernized booklet; obsolete four-screen body has been replaced.
    heading = '## ' + heading_title(source) + ' — ' + ('27 December 2026' if source in review_dates else '24 December 2026')
    return text.split(heading, 1)[1].split('\n## ', 1)[0]

normal_docs = [d for d in legacy_docs if d['source'] != 'navigation-booklet.md']
check('all current product notices state v12 current and v13 staged', all(('v12 is the current body' in refresh_section(d['source']) or 'v12 is the current agreement body' in refresh_section(d['source'])) and 'v13 is a staged amendment' in refresh_section(d['source']) for d in normal_docs))
check('all refreshed sections name the six-screen flow', all('six screens' in refresh_section(d['source']).lower() or 'six-screen' in refresh_section(d['source']).lower() for d in legacy_docs))
check('all refreshed sections preserve the synthetic and human-approval boundary', all('synthetic' in refresh_section(d['source']).lower() and 'sign-off' in refresh_section(d['source']).lower() for d in legacy_docs))
check('no future 09:44 timestamps appear in refreshed sections', all('09:44' not in refresh_section(d['source']) for d in legacy_docs))
check('every refreshed paragraph is separated from the source body', all(re.search(r'\n\n## ' + re.escape(heading_title(d['source'])), (HUB / 'docs' / d['source']).read_text()) for d in normal_docs))
mission_text = (HUB / 'docs/professional-missions.md').read_text()
campaign_text = (HUB / 'docs/marketing-page.md').read_text()
check('new December 30 guides retain their dates and synthetic boundaries', '30 December 2026' in mission_text and 'Published December 30, 2026' in campaign_text and all('synthetic' in t.lower() for t in [mission_text,campaign_text]) and 'Named human sign-off' in mission_text and 'Human decisions remain authoritative' in campaign_text and 'four weeks' in mission_text.lower() and '/meridian/marketing/' in campaign_text)
check('no future 09:44 timestamps appear in new guides', all('09:44' not in t for t in [mission_text,campaign_text]))
nav = (HUB / 'docs/navigation-booklet.md').read_text()
check('navigation instructions now describe 59 controls and 15 destinations', '59 native left-rail controls across 15 distinct destinations' in nav and '## Current control map — 24 December 2026' in nav and 'AI Policy' in nav)
check('navigation instructions identify the compact expandable rail', 'compact contextual rail' in nav and 'Navigation' in nav)
check('every catalog description is refreshed', all((('Refreshed against' in d['description'] or '27 December 2026' in d['description']) != bool(d.get('historical'))) for d in legacy_docs) and all(d['description'].strip() and not d.get('historical') for d in added_docs))
check('catalog has exactly five current sections and four source packages', len(catalog['sections']) == 5 and len(catalog['downloads']) == 4)
check('fifteen videos retain nine earlier videos and add six mission-readiness videos', sum(bool(m.get('video')) for m in catalog['media']) == 15 and sum(bool(m.get('video')) and 'mission-readiness' in m['source'] for m in catalog['media']) == 6)
story = (HUB / 'docs/marketing-storyboard.md').read_text()
brief = (HUB / 'docs/marketing-production-brief.md').read_text()
check('marketing storyboard explicitly archives the four-screen rendering', 'Archived four-screen rendering; existing MP4 remains unchanged.' in story and 'masters remain archived' in story)
check('marketing production brief uses the six-screen product order', 'Current six-screen flow: Today → Active Draft → Approvals → Client Room → Precedents → AI Policy.' in brief and 'three of eight signature pages uploaded' in brief)
check('guide readers are generated for every guide', all((ROOT / 'dist' / 'resources' / manifest_docs[d['source']]['reader']).is_file() for d in docs))
check('every reader labels its current or historical review status', all('guide-status' in (ROOT / 'dist' / 'resources' / manifest_docs[d['source']]['reader']).read_text() and 'reviewed ' + expected_date(d) in (ROOT / 'dist' / 'resources' / manifest_docs[d['source']]['reader']).read_text() for d in docs))
check('every downloadable Markdown byte identity matches its refreshed source', all((ROOT / 'dist/resources/files' / d['source']).read_bytes() == (HUB / 'docs' / d['source']).read_bytes() for d in docs))
reader_paths = [ROOT / 'dist/resources' / manifest_docs[d['source']]['reader'] for d in docs]
reader_links = [(p, href) for p in reader_paths for href in re.findall(r'href="([^"]+)"', p.read_text()) if not href.startswith(('#', 'http:', 'https:', 'mailto:'))]
check('every reader relative link resolves beside its bundled assets', all((p.parent / href.split('#', 1)[0].split('?', 1)[0]).exists() for p, href in reader_links), len(reader_links))
check('readers load the bundled styled layout and reader behavior', all(re.search(r'"\.\./\.\./styles\.css(?:\?v=[0-9a-f]+)?"', p.read_text()) and re.search(r'"\.\./\.\./app\.js(?:\?v=[0-9a-f]+)?"', p.read_text()) and '"../../../styles.css"' not in p.read_text() and '"../../../app.js"' not in p.read_text() and '<link rel="license" href="https://semajhtims.com/meridian/LICENSE">' in p.read_text() for p in reader_paths) and '.guide-status{' in (ROOT / 'dist/resources/styles.css').read_text())
check('every reader script resolves beside the resource hub assets', all((p.parent / '../../app.js').resolve().is_file() and (ROOT / 'dist/resources/app.js').stat().st_size > 0 for p in reader_paths))
check('reader stylesheet and script tags carry content-hash cache busters', all(re.search(r'styles\.css\?v=[0-9a-f]{10}', p.read_text()) and re.search(r'app\.js\?v=[0-9a-f]{10}', p.read_text()) for p in reader_paths))
check('reader Markdown downloads target the matching refreshed files', all('../../files/' + d['source'] in (ROOT / 'dist/resources' / manifest_docs[d['source']]['reader']).read_text() for d in docs))
entries = {x['path']: x for x in manifest['files']}
check('manifest includes exact source and PDF hashes', all(entries.get('files/' + d['source'], {}).get('sha256') == hashlib.sha256((HUB / 'docs' / d['source']).read_bytes()).hexdigest() for d in docs) and entries.get('media/blueprint/imanage-product-blueprint.pdf', {}).get('sha256') == hashlib.sha256((HUB / 'media/blueprint/imanage-product-blueprint.pdf').read_bytes()).hexdigest())
pdfinfo = subprocess.check_output(['pdfinfo', str(HUB / 'media/blueprint/imanage-product-blueprint.pdf')], text=True)
pages = int(re.search(r'Pages:\s+(\d+)', pdfinfo).group(1))
pdftext = subprocess.check_output(['pdftotext', str(HUB / 'media/blueprint/imanage-product-blueprint.pdf'), '-'], text=True)
check('refreshed blueprint PDF contains the full document and new notice', pages > 20 and '24 December 2026' in pdftext and 'v12' in pdftext and 'v13' in pdftext and 'SOC 2' in pdftext, f'{pages} pages')
template = (HUB / 'index.html').read_text()
hub = (ROOT / 'dist/resources/index.html').read_text()
archive_tags = re.findall(r'<details[^>]*class="[^"]*resource-archive[^"]*"[^>]*>', hub)
check('hub first visit links to campaign and four-week pilot with collapsed historical archives', 'Explore the published mission-readiness campaign' in template and 'four-week read-only pilot' in template and len(archive_tags) == 3 and all(not re.search(r'\sopen(?:\s|=|>)', tag) for tag in archive_tags) and 'Historical record retained; use the dated current-release notice and current guides for operation.' not in hub)

result = {'total': len(checks), 'passed': sum(x['passed'] for x in checks), 'checks': checks, 'guide_count': len(docs), 'historical_snapshots': sorted(historical), 'video_masters': 15, 'blueprint_pdf_pages': pages}
out = ROOT / 'verification' / 'guide-refresh-verification.json'
out.write_text(json.dumps(result, indent=2) + '\n')
print(f"GUIDE REFRESH: {result['passed']}/{result['total']}")
sys.exit(0 if result['passed'] == result['total'] else 1)

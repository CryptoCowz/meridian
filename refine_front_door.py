#!/usr/bin/env python3
"""Keep resource discovery welcoming; detailed operating limits stay in guides."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
p = ROOT / 'resource-hub/index.html'
s = p.read_text()
old = 'Guides, manuals, interactive evidence and legal-community videos for a six-screen matter workspace. Find what you need, understand the boundary, then follow the right path.'
new = 'Guides, manuals, interactive evidence and legal-community videos for a six-screen matter workspace. Find your next step and put Meridian to work.'
assert old in s
s = s.replace(old, new)
s = s.replace('Simulation boundary <span aria-hidden="true">↗</span>', 'Readiness &amp; limits <span aria-hidden="true">↗</span>')
s = s.replace('class="simulation-boundary"', 'class="simulation-boundary"')
s = re.sub(r'<p>Meridian is a synthetic concept prototype, not a live legal service\. Use fictional data only\..*?</p>',
           '<p>Start with the buyer brief for the product thesis, proposed read-only pilot and procurement questions. Explore the interactive demo, then choose the guides, training or evidence that match your next step.</p>', s, flags=re.S)
s = re.sub(r'<p>All 31 guides were reviewed.*?</p>', '', s, flags=re.S)
s = re.sub(r'<div class="notice">.*?</div>', '', s, flags=re.S)
p.write_text(s)
p = ROOT / 'resource-hub/styles.css'
with p.open('a') as f:
    f.write('\n/* Slim global trust boundary, shared by hub and guide readers. */\n.trust-strip{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;border-bottom:1px solid var(--line);padding:8px 44px;background:#070f14;color:var(--muted);font:10px/1.6 var(--mono);letter-spacing:.04em}.trust-strip strong{font-weight:500;color:var(--text2)}.trust-strip .trust-symbol{color:var(--cyan);margin-right:10px}.trust-strip a{text-decoration:none;white-space:nowrap}\n@media(max-width:700px){.trust-strip{padding:8px 20px;font-size:9px}.trust-strip>div{display:flex;flex:1}.trust-strip strong{flex:1}.trust-strip a{margin-left:16px}}\n')
p = ROOT / 'build_resources.py'
s = p.read_text()
old = '<body class="reader-page"><header class="mini-header">'
new = '<body class="reader-page"><div class="trust-strip" role="note"><div><span class="trust-symbol" aria-hidden="true">◇</span><strong>SIMULATION · SYNTHETIC DATA · READ-ONLY CONCEPT</strong></div><a href="../../files/read/deployment.html">Readiness &amp; limits ↗</a></div><header class="mini-header">'
assert old in s
s = s.replace(old, new)
s = s.replace('Supporting reproduction packages are listed in the hub.', 'Supporting reproduction packages are listed in the resource hub.')
old = 'Meridian is a synthetic prototype, not a deployed legal product. Guides describe local evidence and proposed production requirements; they are not legal advice, a security certification or legal-release permission.'
new = 'Readiness evidence and proposed production requirements are documented in the deployment guide; see Readiness &amp; limits above.'
assert old in s
s = s.replace(old, new)
p.write_text(s)
p = ROOT / 'audit.js'
s = p.read_text()
old = '<strong>SIMULATION · SYNTHETIC DATA · READ-ONLY CONCEPT</strong><span>09 Dec 2026 · 09:42:18 ET snapshot</span><a href="pilot.html">Buyer &amp; pilot brief <span aria-hidden="true">↗</span></a>'
new = '<strong>SIMULATION · SYNTHETIC DATA · READ-ONLY CONCEPT</strong><a href="pilot.html">Readiness &amp; pilot brief <span aria-hidden="true">↗</span></a>'
assert old in s
s = s.replace(old, new).replace('guides/files/read/deployment.html', 'resources/files/read/deployment.html')
p.write_text(s)
print('Front-door caveats consolidated; guide limits remain linked.')

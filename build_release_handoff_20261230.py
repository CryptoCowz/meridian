#!/usr/bin/env python3
"""Create the dated Meridian owner handoff from recorded release identities."""
from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt
import json, hashlib, subprocess
ROOT=Path(__file__).resolve().parent
OUT=Path('/home/ubuntu/meridian-delivery')
drive=json.loads((OUT/'drive-final-inventory-20261230.json').read_text())
files=drive['files'];nested=json.loads((OUT/'drive-nested-inventory.json').read_text())['files']
ids={x['name']:x['id'] for x in nested}
receipt=json.loads((ROOT/'verification/network-solutions-release-upload-20261230.json').read_text()) if (ROOT/'verification/network-solutions-release-upload-20261230.json').exists() else {}
live=json.loads((ROOT/'verification/network-solutions-public-release-verification-20261231.json').read_text()) if (ROOT/'verification/network-solutions-public-release-verification-20261231.json').exists() else {}
hosted=json.loads((ROOT/'verification/hosted-marketing-acceptance-20261231.json').read_text()) if (ROOT/'verification/hosted-marketing-acceptance-20261231.json').exists() else {}
def digest(name):
 p=ROOT/'dist'/name
 return hashlib.sha256(p.read_bytes()).hexdigest()
def url(name):return 'https://semajhtims.com/meridian/'+name
BASE='https://semajhtims.com/meridian/'
doc=Document();normal=doc.styles['Normal'];normal.font.name='Calibri';normal.font.size=Pt(11)
for name in ['Title','Heading 1','Heading 2']:doc.styles[name].font.name='Calibri'
doc.add_heading('Meridian — professional mission-readiness release',0)
doc.add_heading('December 30, 2026 — owner handoff',1)
doc.add_paragraph('The professional mission-readiness prototype, six final videos and dedicated public marketing campaign are packaged in the existing Meridian Project Drive folder. The reviewed source is public on GitHub at the initial release commit 98fdc9b.')
doc.add_heading('Live entry points',2)
for label,name in [('Prototype',''),('Dedicated marketing campaign','marketing/'),('Marketing toolkit','marketing/toolkit/'),('Resource Command Center','resources/'),('Buyer and pilot brief','pilot.html')]:
 p=doc.add_paragraph(style='List Bullet');p.add_run(label+': ');p.add_run(url(name)).bold=True
if receipt.get('complete') and live.get('complete'):
 doc.add_paragraph(f"Publication is verified: all {receipt.get('verified_changed_new_files',133)}/133 changed/new assets have exact HTTPS source identities; {receipt.get('unchanged_files_retained',115)} unchanged assets were retained. Four ZIP transfers completed with exact final HTTPS hashes. Hosted verification passed {live.get('passed')}/{live.get('total')} checks; paced hosted campaign acceptance passed {hosted.get('passed')}/{hosted.get('total')} checks. The 37 previously stale December 27 HTML/JS assets were genuinely replaced, not merely receipt-marked.")
 doc.add_paragraph('Supplementary FTP read-back was host-limited and is not represented as complete. Exact public HTTPS identities and the completed ZIP hashes provide the publication proof. The host connection limit and transfer cooldowns were respected; host security/WAF settings were not changed.')
else:
 n=receipt.get('verified_changed_new_files',0)
 doc.add_paragraph(f"The live publication remains incomplete: {n}/133 changed/new assets have exact HTTPS source identities, and {133-n} reader/resource assets remain unverified. Four ZIP transfers completed and passed exact final HTTPS hashes, including the 121,517,982-byte browser ZIP. The homepage, production runtime and public route manifests now pass exact source-byte checks. Network Solutions repeatedly timed out or rejected FTP transfers despite quiet cooldowns and the eight-client limit. Do not treat the complete public campaign or full browser download as fully live-complete until all 133 identities pass.")
 doc.add_paragraph('Pre-release backups are retained; no host/security/WAF configuration changed. Supplementary FTP read-back is incomplete, and no complete hosted acceptance count is claimed. Temporary credential files were removed when the bounded upload retry stopped.')
doc.add_heading('Drive release folder',2)
doc.add_paragraph('Meridian Project → Meridian-Professional-Mission-Readiness-2026-12-30. The owner-only sharing setting is unchanged; no recipient emails have been invented.')
doc.add_paragraph('https://drive.google.com/drive/folders/16K1vCUD4fTxVGCXBmgzetjKGFOUf_EuO')
doc.add_paragraph(f"The folder contains {len(files)} files, including six videos, twelve caption sidecars, six timestamped transcripts, eleven toolkit Markdown files and three original infographics. Each file's byte size and SHA-256 match the local release package.")
doc.add_heading('Downloads and what each contains',2)
t=doc.add_table(rows=1,cols=3);t.style='Light Shading Accent 1'
for c,text in zip(t.rows[0].cells,['Package','Identity / content','Drive file']):c.text=text
rows=[
('meridian-browser-source-2026-12-30.zip',f"121,517,982 bytes; 246 ZIP entries; SHA-256 {digest('downloads/meridian-browser-source-2026-12-30.zip')}. Final browser ZIP including the dedicated marketing page, six final videos and four download packages.",ids['meridian-browser-source-2026-12-30.zip']),
('Meridian-Professional-Mission-Readiness-Delivery.zip',f"99,087,437 bytes; SHA-256 0666f7c529b51652fd3c94f05ff510bfc1e1a668425ee59d20d68420a9522374. Earlier coordinated source/test/harness package. It predates the dedicated public marketing-page addition; it is not the final 246-entry browser ZIP.",ids['Meridian-Professional-Mission-Readiness-Delivery.zip']),
('Meridian-Gamification-Marketing-Package.zip',f"4,576,250 bytes; SHA-256 {digest('downloads/meridian-gamification-marketing-package.zip')}. Original campaign infographics, scripts, captions and buyer materials.",ids['Meridian-Gamification-Marketing-Package.zip'])]
for name,desc,fid in rows:
 c=t.add_row().cells;c[0].text=name;c[1].text=desc;c[2].text='https://drive.google.com/file/d/'+fid+'/view'
doc.add_heading('Six final mission-readiness videos',2)
videos=sorted((ROOT/'dist/media/marketing/mission-readiness/videos').glob('*.mp4'))
for video in videos:
 p=doc.add_paragraph(style='List Bullet');p.add_run(video.name).bold=True;p.add_run(' — '+url('media/marketing/mission-readiness/videos/'+video.name))
doc.add_paragraph('Three 16:9 master briefings and three 9:16 social cuts cover readiness over clicks, uncertainty as a skill, and governed missions. Episode two’s embedded-subtitle defect was repaired; optional English captions remain off until requested.')
doc.add_heading('Marketing toolkit contents',2)
for p in sorted((OUT/'drive-release-20261230/Toolkit').glob('*.md')):
 doc.add_paragraph(p.stem.replace('-',' '),style='List Bullet')
doc.add_paragraph('The dedicated campaign has three landscape players, three vertical cuts, six downloadable transcripts, twelve optional-caption sidecars and three original infographics. The toolkit also contains eleven Markdown materials.')
doc.add_heading('Acceptance and source checkpoint',2)
doc.add_paragraph('Original final browser acceptance: 894/894. Coordinated package acceptance: 32/32. Original and extracted marketing checks: 43/43 each. Final local public campaign: 51/51, covering exact MP4 identities, playback/pause, optional captions, toolkit/media links, ZIP integrity and 320/390/768/1440 responsive layouts. Updated resource hub: 203/204; the sole local failure is the historical /guides/ redirect contract that the plain Python host does not implement. Hosted route results are recorded separately.')
doc.add_paragraph('Source repository: https://github.com/CryptoCowz/meridian.git')
doc.add_paragraph('Initial release commit: 98fdc9bf304488477686397bee1525a927f00508. The final source/evidence checkpoint will be recorded after this handoff is uploaded.')
doc.add_heading('Operating boundaries',2)
doc.add_paragraph('The UI retains the original Meridian SpaceX Starship launch-console inspiration. There is no claim of official SpaceX affiliation or endorsement.')
doc.add_paragraph('All parties, matter records, excerpts, permissions, approvals and historical cohorts are synthetic. This is a local UX and governance demonstration, not legal advice, production enforcement or a security certification. No live iManage, Outlook, Teams, Billing, SPM or Client Room connector is implemented, and no real legal-model call is made. Do not enter real client or confidential data.')
doc.add_paragraph('GO / HOLD / WATCH and practice achievements are local demonstration signals. Practice training and Meridian Operator are not legal competence, accreditation or security certification. Named human approval remains authoritative. A production pilot needs separately approved identity, retrieval permissions, retention, provider review and signed audit.')
doc.add_paragraph('Meridian is proprietary and source-available, copyright © 2026 CryptoCowz, all rights reserved. Repository visibility and local evaluation do not grant redistribution, modification or commercial-use rights.')
doc.add_paragraph('Only the existing /semajhtims.com/meridian/ publication destination was used. No host/security/WAF settings, unrelated site files or Drive sharing permissions were changed. Temporary credential-bearing deployment files are removed after successful publication; credentials are not included in Git or this handoff.')
p=OUT/'Meridian-Project-Handoff-2026-12-30.docx';doc.save(p)
md=OUT/'Meridian-Project-Handoff-2026-12-30.md'
parts=['# Meridian — professional mission-readiness release\n\n## December 30, 2026 owner handoff\n\nThe professional mission-readiness prototype, six final videos and dedicated public marketing campaign are packaged in the existing Meridian Project Drive folder. Source commit: `98fdc9b`.\n\n### Live entry points\n\n- [Prototype](https://semajhtims.com/meridian/)\n- [Dedicated marketing campaign](https://semajhtims.com/meridian/marketing/)\n- [Marketing toolkit](https://semajhtims.com/meridian/marketing/toolkit/)\n- [Resource Command Center](https://semajhtims.com/meridian/resources/)\n- [Buyer and pilot brief](https://semajhtims.com/meridian/pilot.html)\n\n### Drive release folder\n\nThe folder is [Meridian-Professional-Mission-Readiness-2026-12-30](https://drive.google.com/drive/folders/16K1vCUD4fTxVGCXBmgzetjKGFOUf_EuO) under the existing Meridian Project. Owner-only sharing is unchanged. The folder contains 43 files verified by byte size and SHA-256: six videos, twelve caption sidecars, six timestamped transcripts, eleven toolkit Markdown files and three original infographics.\n\n### Download distinctions\n\n- [Final browser ZIP](https://drive.google.com/file/d/1V0CKb9kBqp6FNdOoutsf05CCh-KhOGF_/view): 246 entries; 121,517,982 bytes; SHA-256 `4f4a88ea7b18f1ebe1549e97e00b2da60509110146bc8a6bd23df14b3892d2a3`. Includes the dedicated marketing page, six final videos and four download packages.\n- [Coordinated release ZIP](https://drive.google.com/file/d/1U6axd78iYjRA0ZjImvUKaNtszP-YtE9h/view): 99,087,437 bytes; SHA-256 `0666f7c529b51652fd3c94f05ff510bfc1e1a668425ee59d20d68420a9522374`. Earlier source/test/harness package; predates the dedicated public marketing page and is distinct from the final browser ZIP.\n- [Marketing package ZIP](https://drive.google.com/file/d/14J7wZAcEcfAwPg6hFWW5CcGIcRVP-2DF/view): 4,576,250 bytes.\n\n### Six final videos\n\n']
parts += ['- ['+v.name+']('+url('media/marketing/mission-readiness/videos/'+v.name)+')\n' for v in videos]
parts.append('\nThree landscape masters and three vertical cuts cover readiness over clicks, uncertainty as a skill and governed missions. Episode two’s embedded-subtitle defect was repaired. English captions are optional and start disabled. The campaign has three landscape players, six transcripts, twelve caption sidecars and three original infographics.\n\n### Acceptance\n\nOriginal final browser acceptance passed 894/894. Coordinated package checks passed 32/32. Original/extracted marketing checks passed 43/43 each. Final local public campaign passed 51/51, covering exact MP4 identities, real playback/pause, optional captions, toolkit/media links, ZIP integrity and 320/390/768/1440 layouts. Hub acceptance passed 203/204; the single local failure is the historical `/guides/` redirect, which the plain Python host does not implement. Hosted checks are separately recorded.\n\n')
if receipt.get('complete') and live.get('complete'):parts.append(f"Publication is verified: all {receipt.get('verified_changed_new_files',133)}/133 changed/new assets have exact HTTPS source identities, with 115 unchanged assets retained. All four ZIP transfers completed with exact final HTTPS hashes, including the 121,517,982-byte browser ZIP. The 37 previously stale HTML/JS assets were genuinely replaced. Hosted HTTPS checks passed {live.get('passed')}/{live.get('total')}; paced hosted campaign checks passed {hosted.get('passed')}/{hosted.get('total')}.\n\nSupplementary FTP read-back remained host-limited and is explicitly incomplete, not represented as successful. The exact HTTPS identities and completed ZIP hashes are the publication proof. Host limits and quiet cooldowns were respected; no host/security/WAF configuration changed.\n\n")
else:
 n=receipt.get('verified_changed_new_files',0)
 parts.append(f"### Partial live publication status\n\nThe live publication remains incomplete: {n}/133 changed/new assets have exact HTTPS source identities, with {133-n} reader/resource assets still unverified. The homepage, production runtime and public route manifests now pass exact source-byte checks. All four ZIP transfers completed and passed exact final HTTPS hashes, including the 121,517,982-byte browser ZIP. Network Solutions repeatedly timed out or rejected FTP transfers despite quiet cooldowns and the eight-client limit. Do not distribute the public campaign or full browser download as fully live-complete until all 133 identities pass.\n\nNo complete hosted acceptance count is claimed. Supplementary FTP read-back is incomplete, not represented as successful. Pre-release backups are retained; no host/security/WAF configuration changed. Temporary credential files were removed.\n\n")
parts.append('### Source and operating boundaries\n\nSource: https://github.com/CryptoCowz/meridian.git. The final evidence checkpoint is recorded after the handoff upload.\n\nAll data and approvals are synthetic. The original Meridian SpaceX Starship launch-console-inspired UI remains; there is no official SpaceX affiliation or endorsement. No live legal connector or real legal-model call is implemented. GO/HOLD/WATCH and training achievements are local demonstration signals, not legal approval, production enforcement or security certification. Do not enter real client or confidential data. Production pilots need separately approved identity, retrieval, retention, provider and audit controls.\n\nMeridian is proprietary, source-available and all rights reserved; public visibility grants no redistribution or commercial-use rights. Only the existing Meridian publication destination was used. No host/security/WAF configuration or Drive sharing changes were made. Temporary credential-bearing files are removed after publication.\n')
md.write_text(''.join(parts))
print('Handoff:',p,md)

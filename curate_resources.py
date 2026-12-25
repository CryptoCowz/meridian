#!/usr/bin/env python3
"""One-time curation from verified local deliverables into committed hub sources."""
import json, shutil
from pathlib import Path
ROOT=Path('/home/ubuntu/meridian');S=ROOT/'resource-hub';DEL=Path('/home/ubuntu/meridian-delivery');IM=Path('/home/ubuntu/im/reports')
(S/'docs').mkdir(parents=True,exist_ok=True);(S/'media').mkdir(exist_ok=True);(S/'downloads').mkdir(exist_ok=True)
docs=[]
def doc(name,title,description,audience,category,section='guides',date='December 2026',type='Guide',tags='',historical=False):
 d={'id':name,'source':name+'.md','title':title,'description':description,'audience':audience,'category':category,'section':section,'date':date,'type':type,'tags':tags,'historical':historical};docs.append(d);return d
def cp(src,name):
 dest=S/'docs'/(name+'.md')
 if src.resolve() != dest.resolve(): shutil.copy2(src,dest)
D=doc('start-here','Start here: a 15-minute walkthrough','Seven steps from the Command decision queue to the Evidence Library and governed AI Controls. Includes keyboard use, phone navigation and demo limits.','Anyone trying Meridian for the first time.','start',date='24 December 2026',type='Quickstart',tags='getting started demo keyboard mobile walkthrough')
D=doc('product-overview','Product overview and current evidence','The six-screen product story, iManage opportunity, BYO-AI concept and current local acceptance snapshot in one concise overview.','Partners, legal operations, product evaluators and procurement reviewers.','start',date='24 December 2026',type='Overview',tags='six screens BYO AI legal operations evidence')
cp(S/'docs/product-overview.md','product-overview')
D=doc('product-overview','Product overview and current evidence','The six-screen product story, iManage opportunity, BYO-AI concept and current local acceptance snapshot in one concise overview.','Partners, legal operations, product evaluators and procurement reviewers.','start',date='24 December 2026',type='Overview',tags='six screens BYO AI legal operations evidence')
doc('navigation-booklet','Navigation and keyboard companion booklet','Explains native-button navigation, focus, selection, Escape and screen shortcuts. Originally written for the four-screen build; its counts are a historical snapshot, not today’s inventory.','Demonstrators, keyboard users and interaction reviewers.','start',type='Companion manual',historical=True,tags='keyboard accessibility navigation focus')
doc('product-overview','Product overview and current evidence','The six-screen product story, iManage opportunity, BYO-AI concept and current local acceptance snapshot in one concise overview.','Partners, legal operations, product evaluators and procurement reviewers.','start',date='24 December 2026',type='Overview',tags='six screens BYO AI legal operations evidence')
cp(DEL/'NAVIGATION_INSTRUCTION_BOOKLET.md','navigation-booklet')
doc('matter-cards','Mobile matter-card design and integration','Replaces the compressed six-column matter table with identity, stage, status, deadline and owner. Includes acceptance tests and integration notes.','Mobile readers and front-end integrators.','start',tags='mobile responsive cards deadline owner')
cp(ROOT/'INTEGRATION-mobile-matter-cards.md','matter-cards')
doc('responsive','Responsive implementation and acceptance guide','Phone/tablet navigation, accessible overlays, responsive tables and video-player checks. Explains the tested Chromium surfaces and remaining device limits.','QA reviewers and front-end teams.','start',tags='responsive phone tablet video accessibility')
cp(ROOT/'RESPONSIVE.md','responsive')
D=doc('deployment','Deploy the current six-screen website','The current clean-browser archive, installation instructions, strict-404 requirements, metadata and verification commands. This describes the December 24 six-screen build.','Firm administrators, IT and website operators.','operations',date='24 December 2026',type='Deployment manual',tags='deployment static hosting nginx apache routes')
cp(DEL/'web-six-screen/DEPLOYMENT.md','deployment')
doc('webserver-manual','Complete webserver setup: earlier package','Historical manual for the four-screen website plus instructional videos. Useful for Apache/Nginx, video MIME, upload limits and playback considerations; do not treat its old paths or counts as current.','Website operators adapting the prototype to their own server.','operations',type='Operations manual',date='22 December 2026',historical=True,tags='webserver video MIME Nginx Apache upload')
cp(DEL/'WEBSITE_SERVER_SETUP.md','webserver-manual')
doc('private-harness-run','Private test-harness: run guide','Four synthetic stages: read-only retrieval, adversarial permissions, document fixtures and controlled writes/reconciliation. Step-by-step run instructions and fixture identities.','Technical reviewers preparing a governed integration pilot.','operations',type='Test manual',tags='iManage harness permissions source checksum reconciliation')
cp(ROOT/'integration-harness/docs/RUN-GUIDE.md','private-harness-run')
doc('private-harness-architecture','Private test-harness: architecture and limits','Explains the permission matrix, synthetic adapter boundary, approval expiry/single-use behavior, reconciliation and audit evidence. No live tenant is accessed.','IT, security and integration architects.','operations',type='Architecture note',tags='permissions architecture security audit')
cp(ROOT/'integration-harness/docs/ARCHITECTURE.md','private-harness-architecture')
D=doc('ux-audit','iManage UX audit: 14 actionable issues','Distilled first-hand complaints, vendor evidence and verified cases mapped to Meridian improvements and remaining production dependencies.','Product strategy, partners and legal-operations leaders.','research',section='research',date='24 December 2026',type='Audit',tags='iManage UX audit action priorities')
cp(ROOT/'research/2026-12-24/07-ux-audit-actions.md','ux-audit')
doc('blueprint','Meridian product blueprint','The original product strategy and design rationale: launch-control experience, matter-as-document concept, opportunity map and production constraints.','Product designers, partners and investors reviewing the concept.','research',section='research',date='December 2026',type='Product blueprint',tags='SpaceX blueprint design vision')
cp(IM/'imanage-product-blueprint.md','blueprint')
docs[-1]['pdf']={'path':'/guides/media/blueprint/imanage-product-blueprint.pdf'}
(S/'media/blueprint').mkdir(exist_ok=True); shutil.copy2(IM/'imanage-product-blueprint.pdf',S/'media/blueprint/imanage-product-blueprint.pdf')
doc('competitive-ux','Competitive UX opportunities','Research on iManage and legal-workspace friction, competing UX patterns and opportunities Meridian can test. Includes source-based observations rather than a prevalence claim.','Competitive analysis, product discovery and design research.','research',section='research',date='December 2026',type='Research report',tags='iManage competitors UX benchmark')
cp(IM/'imanage-ux-competitive-opportunities.md','competitive-ux')
doc('ux-gaps','The four UX gaps and competitor benchmark','Concise extract of the initial twelve gaps and competitor comparisons. A historical discovery snapshot supporting the current UX audit.','Readers who want the short research summary.','research',section='research',type='Research extract',tags='twelve gaps benchmark competitor')
cp(IM/'ux-gaps-competitor-benchmark-extract.md','ux-gaps')
doc('imanage-research','iManage and Meridian: full research report','Long-form research foundation with public-forum evidence, requirements, weaknesses, opportunities and the reasoning behind the alternative workspace concept.','Product researchers and reviewers seeking source detail.','research',section='research',type='Research report',tags='iManage weaknesses public forum legal operations')
cp(IM/'imanage-meridian-report.md','imanage-research')
doc('four-screen-build-notes','Four-screen flow: build and design notes','Historical design/build decisions behind the original prototype, validated-answer abstention, readiness and implementation boundaries.','Designers and developers following the concept history.','research',section='research',type='Build notes',historical=True,tags='four screen abstention build history')
cp(IM/'four-screen-flow-build-notes.md','four-screen-build-notes')
doc('citation-access-specification','Citation provenance and authorized evidence','Proposed technical specification for canonical excerpts, authorization before retrieval, claim validation and review freshness. Explicitly not an implemented production backend.','Security architects, engineering and legal-ops production planning.','governance',section='research',date='15 December 2026',type='Technical specification',tags='citation permission evidence source review')
cp(IM/'meridian-citation-access-specification.md','citation-access-specification')
doc('ai-governance','BYO AI: enterprise architecture and firm rules','Verified provider terms, no-training versus zero-data-retention distinctions and the proposed firm-owned policy, consent and human-review architecture.','Firm administrators, IT, security and AI governance reviewers.','governance',section='research',date='24 December 2026',type='Architecture note',tags='BYO AI enterprise policy retention consent')
cp(ROOT/'research/2026-12-24/00-ai-architecture.md','ai-governance')
for file,title,description,tags in [
('01-core-ux.md','Core UX research: first-hand complaints','Capterra, Reddit and G2 accounts on retrieval, ownership, navigation and click burden with attribution.','iManage UX complaints navigation check-out'),
('02-performance-search.md','Performance and search research','Dated user accounts and vendor documentation on indexing freshness, Office/desktop latency and search behavior.','iManage performance search indexing'),
('03-security-ai.md','Security, sharing and AI research','Verified permission/security guidance, sharing friction, ABA Opinion 512 and Mata. No unverified breach or hallucination incident is asserted.','security sharing AI Mata permissions'),
('04-integration-versions.md','Integration and version research','Outlook COM/Mapi failure accounts, filing friction, sync expectations and version-selection risks.','Outlook Office integration version sync'),
('05-mobile-admin-migration.md','Mobile, administration and migration research','Offline dependence, migration disruption, onboarding friction and distinctions between vendor Mobility claims and tested behavior.','mobile migration onboarding administration'),
('06-public-cases.md','Verified public cases and corrected assumptions','Six research candidates with court/docket/date locators, partial-source limits and exclusions. Four cases are included in the app library.','court cases authority citations public records')]:
 name=file[:-3];doc(name,title,description,'Researchers and reviewers checking public-source provenance.','research',section='research',date='24 December 2026',type='Evidence note',tags=tags);cp(ROOT/'research/2026-12-24'/file,name)
doc('viewing-guide','Instructional videos: viewing and follow-along guide','Chapters and prerequisite steps for lessons 02–04: version/consent, validated answers and benchmark uncertainty.','Demonstrators and evaluators using the training walkthroughs.','start',section='videos',date='18 December 2026',type='Viewing guide',tags='videos viewing version answers benchmark')
cp(ROOT/'instructional-videos/VIEWING_GUIDE.md','viewing-guide')
doc('instructional-storyboard','Instructional video storyboard and capture plan','Twenty-three real interface holds, narration and scene timing for the three training lessons.','Video producers, demonstrators and QA teams.','operations',section='videos',date='18 December 2026',type='Storyboard',tags='video storyboard narration UI states')
cp(ROOT/'instructional-videos/storyboard.md','instructional-storyboard')
doc('instructional-server-setup','Instructional video server setup (earlier)','Historical MIME and upload guide for the original video library; the current hub is nested at /guides/ and uses relative assets.','Operators adapting older instructional-video packages.','operations',section='videos',date='18 December 2026',type='Setup note',historical=True,tags='video server MIME legacy')
cp(ROOT/'instructional-videos/SERVER_SETUP.md','instructional-server-setup')
D=doc('marketing-playbook','Marketing playbook and claims guardrails','Audience-specific positioning, safe copy, claims to avoid, asset selection and pre-promotion boundaries for legal-community sharing.','Marketing, partnerships and firm business-development teams.','marketing',section='marketing',date='24 December 2026',type='Playbook',tags='marketing copy claims social assets')
cp(S/'docs/marketing-playbook.md','marketing-playbook')
doc('marketing-video-series','Marketing video series: package guide','Three stories, six masters, social cut-downs, native captions and production reproduction. Historical evidence counts are labeled, not current guarantees.','Marketing teams distributing the legal-community concept.','marketing',section='marketing',date='22 December 2026',type='Media guide',tags='marketing videos social 45 seconds')
cp(DEL/'video-series/README.md','marketing-video-series')
doc('marketing-script','Marketing series: narration and script','The approved three-episode narration and storyline for trust, command and the governed pilot invitation.','Narrators, video editors and marketing reviewers.','marketing',section='marketing',type='Script',tags='marketing narration script story')
cp(DEL/'video-series/SCRIPT.md','marketing-script')
doc('marketing-production-brief','Marketing series: production brief','Visual direction, launch-control aesthetic, audio plan and synthetic-product constraints for the three episodes.','Creative producers and designers.','marketing',section='marketing',type='Production brief',tags='production visual creative brief')
cp(DEL/'meridian-infographic-videos/PRODUCTION-BRIEF.md','marketing-production-brief')
doc('marketing-storyboard','Marketing series: storyboard','Shot-by-shot visual story and 45-second social edits.','Video producers and social distribution teams.','marketing',section='marketing',type='Storyboard',tags='storyboard social scenes marketing')
cp(DEL/'video-series/storyboard.md','marketing-storyboard')
media=[]
def asset(src,name,title,description,section='marketing',type='Still image'):
 media.append({'source':'media/'+name,'title':title,'description':description,'section':section,'type':type,'kind':'Visual asset'});cp(src,'../media/'+name) if False else None
 target=S/'media'/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,target)
for src,name,title,description in [
(ROOT/'instructional-videos/storyboard-contact-sheet.png','storyboard/instructional-contact-sheet.png','Instructional video storyboard contact sheet','Actual UI holds from the three training lessons, with narration chapters, version/consent and source-review states on one review sheet.')]:
 asset(src,name,title,description)
for n in (1,2,3):
 asset(DEL/f'video-series/storyboard/episode-0{n}-opening.png',f'storyboard/episode-0{n}-opening.png',f'Marketing episode {n:02}: opening frame','Launch-control opening still for review, thumbnails and social planning.')
asset(ROOT/'verification/expansion-visuals/evidence-desktop.png','screenshots/evidence-desktop.png','Evidence Library preview','Desktop preview of the four attributed public cases and research reader.',section='videos')
asset(ROOT/'verification/expansion-visuals/ai-controls-desktop.png','screenshots/ai-controls-desktop.png','AI Controls preview','Desktop preview of the firm-owned policy and simulated enterprise AI configuration.',section='videos')
for n,slug,title,desc,dur in [(1,'matter-moves','The matter moves. Your workspace should.','The agreement as workspace, four views and version/consent decisions.',67.17),(2,'trust-before-speed','Trust before speed.','Source identity, abstention, role boundaries and synthetic private testing.',92.13),(3,'beyond-documents','Beyond documents. Toward command.','Human approvals, governed production and a design-partner pilot invitation.',88.17)]:
 for suffix,cut,size in [('Full','',1096),('Social-45s',' · 45-second social cut','1080x1920')]:
  filename=f'Meridian-Episode-0{n}-{suffix}.mp4';capbase=f'episode-0{n}'+('-social' if suffix=='Social-45s' else '')
  src=DEL/'video-series/output'/filename;target=S/'media/marketing'/filename;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,target)
  caps=[]
  for ext,typ in [('srt','SRT'),('vtt','VTT')]:
   social='social/' if suffix=='Social-45s' else ''
   sourcebase=f'episode-0{n}' if social else capbase
   cs=DEL/f'video-series/captions/{social}{sourcebase}.{ext}';ct=S/f'media/marketing/captions/{capbase}.{ext}';ct.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(cs,ct);caps.append({'path':f'/guides/media/marketing/captions/{capbase}.{ext}','type':typ})
  media.append({'source':'media/marketing/'+filename,'title':f'Episode {n:02} — {title}'+cut,'description':desc,'section':'videos','type':'MP4','kind':'Marketing story','video':True,'landscape':False,'duration':f'{45 if suffix != "Full" else dur:.2f} seconds','captions':caps})
for filename,title,description,duration in [('02-version-and-consent.mp4','Lesson 02 — Version and consent','Distinguish the agreement, board record, consent and the fresh signing set.','86.23 seconds'),('03-validated-answers.mp4','Lesson 03 — Validated source-bound answers','Inspect citations and distinguish missing, unknown and unauthorized evidence from a generated answer.','90.75 seconds'),('04-benchmark-uncertainty.mp4','Lesson 04 — Benchmark uncertainty','Inspect intervals, cohort exclusions and the effect of changing inclusion rules.','95.83 seconds')]:
 target=S/'media/instructional'/filename;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/'instructional-videos/rendered'/filename,target);caps=[]
 for ext,typ in [('srt','SRT'),('vtt','VTT')]:
  cap=filename[:-4]+'.'+ext;ct=S/'media/instructional/captions'/cap;ct.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/'instructional-videos/rendered'/cap,ct);caps.append({'path':f'/guides/media/instructional/captions/{cap}','type':typ})
 media.append({'source':'media/instructional/'+filename,'title':title,'description':description,'section':'videos','type':'MP4','kind':'Walkthrough','video':True,'landscape':True,'duration':duration,'captions':caps})
downloads=[]
def package(src,name,title,description,type):
 downloads.append({'source':'downloads/'+name,'title':title,'description':description,'type':type});shutil.copy2(src,S/'downloads'/name)
package(DEL/'web-six-screen/meridian-web-deployment.zip','meridian-web-deployment.zip','Current browser deployment archive','Six-screen static prototype, bundled assets and strict-404 deployment notes. This is the current December 24 release; unzip at the site root.','Current release')
package(DEL/'meridian-imanage-private-test-harness.zip','meridian-private-test-harness.zip','Private synthetic test harness','Four-stage local harness, realistic fixtures, tests, run/architecture guides and evidence. No live iManage tenant or credentials.','Technical package')
package(DEL/'meridian-legal-community-video-series.zip','meridian-legal-community-video-series.zip','Complete legal-community video package','Full and 45-second masters, captions, storyboard, scripts, production references and verification.','Marketing package')
sections=[{'id':'guides','kicker':'GUIDES / <span>OPERATE &amp; EXPLORE</span>','title':'Start here, then go deeper.','description':'Practical manuals for exploring, navigating and preparing the prototype.'},{'id':'research','kicker':'RESEARCH / <span>THE DESIGN EVIDENCE</span>','title':'The case for a different lens.','description':'Public user evidence, verified court opinions and proposed production contracts. Read the audit first, then follow its sources.'},{'id':'videos','kicker':'MEDIA / <span>WATCH &amp; FOLLOW ALONG</span>','title':'See the experience in motion.','description':'Three real-UI training lessons and three legal-community episodes, with editable captions. Videos document the synthetic concept—not production connectors.'},{'id':'marketing','kicker':'MARKETING / <span>TELL THE STORY ACCURATELY</span>','title':'Assets that invite a conversation.','description':'Audience-specific framing, claims guardrails, scripts and production visuals for sharing the idea with the legal community.'},{'id':'packages','kicker':'DOWNLOADS / <span>TAKE THE WORK FURTHER</span>','title':'Source packages and the current release.','description':'Reproducible artifacts for firm review. These are not production certifications or proof that a live legal-service connector exists.'}]
# Downloads are rendered separately by the builder.
for p in []:
 docs.append({'id':p['source'][:-4],'source':p['source'],'title':p['title'],'description':p['description'],'audience':'IT, technical reviewers, marketing producers and firm demonstration teams.','category':'operations' if 'harness' in p['source'] else 'marketing','section':'packages','date':'24 December 2026','type':p['type'],'tags':'download ZIP source package','package':True})
catalog={'sections':sections,'documents':docs,'media':media,'downloads':downloads}
(S/'catalog.json').write_text(json.dumps(catalog,indent=2,ensure_ascii=False)+'\n')
print('Curated',len(docs),'documents and',len(media),'media assets')

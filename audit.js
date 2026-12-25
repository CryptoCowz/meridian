/* Gemini audit refinements: progressive disclosure, explicit states, local-only. */
(function () {
  'use strict';
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var esc = function (s) { return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); };
  var toast = function (t) { if (window.showToast) window.showToast(t); };
  var reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduced) document.body.classList.add('reduced-motion');

  /* One honest workspace boundary, not a badge on every surface. */
  var trust = document.createElement('div');
  trust.className = 'workspace-trust';
  trust.setAttribute('role', 'note');
  trust.innerHTML = '<span class="trust-symbol" aria-hidden="true">◇</span><button class="workspace-rail-toggle" type="button" aria-label="Expand primary navigation" aria-expanded="false">☰ Navigation</button><strong>Synthetic workspace</strong><span>Wednesday 9 Dec 2026 · 09:00–11:00 ET decision window</span><span>Public court opinions · no live connectors or model calls</span><a href="pilot.html">Buyer &amp; pilot brief <span aria-hidden="true">↗</span></a>';
  $('.flow-hud').insertAdjacentElement('afterend', trust);
  $$('.system-mini').forEach(function (el) {
    el.innerHTML = '<div>Fixture workspace · no live connection</div><div>09:42:18 ET · Harlow &amp; Finch LLP</div>';
  });
  $$('.top-actions .live').forEach(function (el) { el.textContent = 'Synthetic fixture · 09:42 ET'; });
  var walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  var node;
  while ((node = walker.nextNode())) {
    if (node.parentElement.closest('script,style')) continue;
    node.textContent = node.textContent.replace('made and entered into as of December 18, 2026', 'intended to become effective on December 18, 2026').replace('DOCUMENT 42 OF 42', 'SPA v12 · EXCERPT P.12 OF 42').replace('ACCESS WINDOW 18 DEC · 23:59 ET', 'ACCESS WINDOW 09–18 DEC 2026 · 23:59 ET');
  }
  $$('.statusbar').forEach(function(el){var spans=el.children;for(var i=0;i<spans.length;i++){if(spans[i].textContent.indexOf('ACCESS WINDOW')===0)spans[i].innerHTML='ACCESS WINDOW <b>09–18 DEC 2026 · 23:59 ET</b>';}});
  function initialReadiness(){var el=$('#prodChecks');if(!el)return;var s=window.MeridianProduction&&window.MeridianProduction.summary?window.MeridianProduction.summary():{checks:0};el.textContent=s.checks?s.checks+' / 4 CHECKS COMPLETE':'UNRUN · 0 / 4 CHECKS';el.className=s.checks===4?'go':'';}
  initialReadiness();document.addEventListener('meridian:production',initialReadiness);
  var names = {1:'Decide',2:'Draft & inspect',3:'Review & sign off',4:'Share safely',5:'Research precedent',6:'Configure AI'};
  $$('.flow-step').forEach(function (b) {
    var name = names[b.dataset.step];
    b.setAttribute('aria-label', 'Step ' + b.dataset.step + ': ' + name + ' — open ' + $('.t',b).textContent);
    var d = $('.d',b); if (d) d.textContent = name;
  });
  $$('.frame').forEach(function (frame, i) {
    var rail = $('.rail', frame); if (!rail) return;
    rail.id = rail.id || 'audit-rail-' + i;
    var brand = $('.brand', rail); if (brand) {
      $$('.nav-item', rail).forEach(function (b) {
        var count = $('.nav-count', b);
        var label = document.createElement('span'); label.className='rail-label-text';
        while (b.lastChild && b.lastChild !== count) label.prepend(b.lastChild);
        b.appendChild(label);
        b.title = b.getAttribute('aria-label');
        b.dataset.short = label.textContent.trim().split('\n')[0];
      });
    }
  });
  document.body.classList.add('rail-collapsed');
  var railToggle=$('.workspace-rail-toggle');
  if(railToggle){railToggle.setAttribute('aria-controls',$$('.rail').map(function(r){return r.id;}).join(' '));railToggle.addEventListener('click',function(){document.body.classList.toggle('rail-collapsed');var expanded=!document.body.classList.contains('rail-collapsed');railToggle.setAttribute('aria-expanded',String(expanded));railToggle.setAttribute('aria-label',expanded?'Collapse primary navigation':'Expand primary navigation');railToggle.textContent=expanded?'☰ Hide labels':'☰ Navigation';});}
  var skip=document.createElement('a'); skip.className='skip-workspace'; skip.href='#screen-command .main'; skip.textContent='Skip to workspace'; $('.flow-hud').prepend(skip);
  var keyhint=document.createElement('p'); keyhint.className='keyboard-hint'; keyhint.textContent='Keyboard: 1–6 changes screens · arrow keys navigate outside fields · Tab follows the current view.'; trust.appendChild(keyhint);

  /* Command: decisions before infrastructure. */
  var command=$('#screen-command'); var right=$('.command-right',command);
  if (right) right.innerHTML='<section class="panel partner-brief"><div class="label">Partner focus</div><h2>Three decisions.<br>One matter in motion.</h2><p>Start with Atlas liability. Then review the Halloway privilege call and sign the vendor DPA.</p><dl><div><dt>Decision window</dt><dd>09:00–11:00 ET</dd></div><div><dt>Atlas external closing</dt><dd>18 Dec 2026</dd></div><div><dt>Next dependency</dt><dd>Larkin · 10:30 ET</dd></div></dl><button class="btn primary" type="button" data-audit-action="atlas">Open Atlas decision →</button><button class="btn ghost" type="button" data-audit-action="sources">System health &amp; sources</button><button class="btn ghost" type="button" data-audit-action="pilot">Evaluate a read-only pilot</button><p class="audit-small">Infrastructure checks are available on demand. No real-time connection monitor is deployed.</p></section>';

  /* Matter Control: rendered excerpts, explicit immutable body and staged amendment. */
  $$('.md-outline-label').forEach(function(el){if(el.textContent.includes('/ 42 PAGES'))el.innerHTML='Document outline <span class="cyan">/ 42-PAGE SOURCE</span>';});
  var mdtitle=$('.md-title-row .chip.proof'); if(mdtitle)mdtitle.textContent='v12 · CURRENT · 42-PAGE SOURCE';
  $$('#mdReader .md-view-banner').forEach(function(el){el.innerHTML='<span>EXCERPT PAGES 1–12 OF THE 42-PAGE SOURCE · v12 IS CURRENT</span>';});
  $$('#screen-mission-control .statusbar').forEach(function(el){el.innerHTML='<span>SPA <b>v12</b> · CURRENT BODY</span><span>SOURCE FILED <b>09:42:18 ET</b></span><span>42-PAGE SOURCE · EXCERPT P.12</span><a class="link" href="guides/files/read/deployment.html">Deployment &amp; source notes →</a><div class="right"><span class="audit-status"><b aria-hidden="true">≠</b> REDLINE: − v11 / + v12</span><span>v13 STAGED · NOT CURRENT</span></div>';});
  $$('.md-redline-removed').forEach(function(el){el.setAttribute('data-change','− REMOVED');});
  $$('.md-redline-added').forEach(function(el){el.setAttribute('data-change','+ ADDED');});

  /* Flight Deck: human sign-off, exceptions, audit export. */
  $$('.flow-screen[data-screen="3"] .deck-header').forEach(function(el){
    el.innerHTML='<div><div class="eyebrow">FLIGHT DECK <span class="muted">/ REVIEW &amp; SIGN OFF</span></div><h1 class="h1">Clear the exceptions.<br>Approve the record.</h1><p class="sub">Three human decisions. No drafting or client delivery happens here.</p></div><div class="deck-actions"><button class="btn ghost small" type="button" data-audit-action="atlas">Inspect in Matter Control</button><button class="btn small" type="button" data-audit-action="export">Export review record</button><button class="btn primary small is-disabled" data-gated="true" data-goto="4" data-toast="Review approved · 3 findings logged · Client Room updated" id="fdApprove" type="button">Review required first</button></div>';
  });
  $$('.flow-screen[data-screen="3"] .ai-plan-line').forEach(function(el){el.innerHTML='<b>v12 current · v13 staged</b> · 6 local sources · 3 human decisions';});
  $$('.flow-screen[data-screen="3"] .document-page').forEach(function(el){
    el.innerHTML='<div class="doc-topline"><span>HUMAN REVIEW RECORD</span><span>PRIVILEGED &amp; CONFIDENTIAL</span></div><div class="doc-title">SIGN-OFF QUEUE</div><div class="doc-subtitle">PROJECT ATLAS · SPA v12 / STAGED v13</div><div class="audit-signoff"><div class="signoff-row"><span class="audit-status">01 · HIGH</span><div><h3>Indemnity · §7.3 · p.8</h3><p>Owner: Maya Chen. Decide the 3× cap before approving the execution set.</p><button type="button" class="btn ghost small" data-audit-action="atlas">Inspect clause &amp; sources →</button></div><span class="chip hold">PARTNER DECISION</span></div><div class="signoff-row"><span class="audit-status">02 · MEDIUM</span><div><h3>Outside date · §9.1 · p.10</h3><p>Route to Elena Park and Larkin. Approval timing is not inferred from a missing excerpt.</p><button type="button" class="btn ghost small" data-audit-action="exception">Request consent clarification →</button></div><span class="chip watch">EXCEPTION ROUTED</span></div><div class="signoff-row"><span class="audit-status">03 · LOW</span><div><h3>Notice address · Exhibit A · p.12</h3><p>Owner: J. Okafor. Confirm the missing purchaser suite before release.</p><button type="button" class="btn ghost small" data-audit-action="exception">Route address correction →</button></div><span class="chip">OPEN · ROUTED</span></div></div><p class="audit-small">A local review records an event in this tab only. It does not sign documents, provide legal advice, transmit messages or create durable execution evidence.</p>';
  });
  $$('.flow-screen[data-screen="3"] .statusbar').forEach(function(el){el.innerHTML='<span>REVIEW SNAPSHOT <b>09:42:18 ET</b></span><span>v12 CURRENT · v13 STAGED</span><a class="link" href="guides/files/read/deployment.html">Audit &amp; export notes →</a><div class="right"><span>LOCAL AUDIT RECORD</span><span>NOT SIGNATURE EVIDENCE</span></div>';});

  /* Client Room: the two blockers are the first things read. */
  var dock=$('#screen-docking'); if(dock){
    var dg=$('.dock-grid',dock); var priorities=document.createElement('section'); priorities.className='client-priorities';
    priorities.innerHTML='<div class="panel readiness-first"><div class="label">Before the signing window</div><h2>2 client actions · 5 pages outstanding</h2><p>Signing readiness: 3 of 8 pages. The local bundle remains HOLD until the cap and consent are resolved.</p><button class="btn primary" type="button" data-audit-action="upload">Upload pending pages →</button></div><div class="panel readiness-first"><div class="label">Access requires approval</div><h3>Arbor &amp; West · NDA review</h3><p>1 viewer pending. Seven guests verified; no downloads permitted.</p><button class="btn ghost" type="button" data-audit-action="access">Review access request</button></div><div class="panel readiness-first"><div class="label">Next dependency</div><h3>Larkin · 10:30 ET</h3><p>Client counsel owns pages 4–8. Elena Park confirms board consent by 12:00 ET.</p><button class="btn ghost" type="button" data-audit-action="material-signatures">Open signing bundle</button></div>';
    dg.insertAdjacentElement('beforebegin',priorities);
    var r=$('.receipts',dock);
    if(r){var details=document.createElement('details');details.className='client-history panel';details.innerHTML='<summary>Activity, external comments &amp; detailed checklist <span class="audit-small">· collapsed to reduce cockpit noise</span></summary>';r.parentNode.insertBefore(details,r);details.appendChild(r);$$('.msg-input',r).forEach(function(el){el.tabIndex=0;el.setAttribute('role','button');});}
    $$('.window-row b',dock).forEach(function(el){if(el.textContent==='Signed 21 Nov')el.textContent='Signed 21 Nov 2026';});
  }

  /* Evidence: a concrete workflow comparison, without changing Atlas state. */
  var research=$('#screen-public-cases');
  if(research){var workflow=document.createElement('section');workflow.className='panel evidence-workflow';workflow.innerHTML='<div><div class="label">Evidence → matter workflow</div><h2>Compare a clause with precedent &amp; court posture.</h2><p>Research starts with the §7.3 data-breach cap. Read the public opinion, then inspect the same question in the local Atlas matter.</p></div><div class="audit-actions"><button class="btn primary" type="button" data-audit-action="compare">Compare §7.3 with AI-verification precedent →</button><button class="btn ghost" type="button" data-audit-action="atlas">Return to Atlas · read-only →</button></div></section>'; $('.research-toolbar',research).insertAdjacentElement('beforebegin',workflow);}

  /* AI Controls: ownership, egress, human gate; all controls remain available. */
  var controls=$('#screen-ai-controls');
  if(controls){var matrix=document.createElement('section');matrix.className='panel boundary-matrix';matrix.setAttribute('aria-label','AI governance boundary matrix');matrix.innerHTML='<div><div class="label">The three boundaries that matter</div><h2>The firm owns the account.<br>The partner owns the decision.</h2><p>Choose a BYO enterprise account. This prototype simulates the workflow without storing keys or calling a provider.</p></div><dl><div><dt>Who owns the keys?</dt><dd>Firm administrator · server-held credentials</dd><p>Users authorize tasks, not key access.</p></div><div><dt>What leaves the tenant?</dt><dd>Nothing in this prototype</dd><p>Production egress requires an approved DPA, source allowlist and retention terms.</p></div><div><dt>What needs human sign-off?</dt><dd>Every legal delivery</dd><p>A partner validates the source-bound draft; policy changes also require admin approval.</p></div></dl></section>'; $('.controls-header',controls).insertAdjacentElement('afterend',matrix);}

  /* Buyer/pilot brief is a local modal, portable pilot.html is linked from it. */
  var pilot=document.createElement('div'); pilot.className='flow-modal';pilot.id='modal-pilot';pilot.setAttribute('aria-hidden','true');pilot.setAttribute('aria-labelledby','pilotTitle');
  pilot.innerHTML='<div class="modal-card audit-pilot-card" role="document"><button aria-label="Close pilot brief" class="modal-close" data-close="" type="button">×</button><div class="modal-kicker">EVALUATE MERIDIAN / BUYER BRIEF</div><div class="modal-title" id="pilotTitle">A governed layer.<br>Not a forced migration.</div><p class="audit-pilot-lead">Use Meridian alongside the firm’s document system. Keep the source of truth; add permissions-aware matter decisions, staged approvals and a client-safe room.</p><h3>Why not iManage + plug-ins?</h3><p>A plug-in can add drafting. Meridian proposes a matter-level control layer: preserved source provenance, explicit ethical walls, human sign-off and governed external sharing. This is a product thesis, not a claim that iManage cannot integrate or an assertion of superior measured performance.</p><ol class="pilot-steps"><li><b>Week 1 · Read-only discovery</b><span>Map permissions, DMS paths and legacy references. Use synthetic data first; no tenant writes.</span></li><li><b>Weeks 2–3 · Governed pilot</b><span>Authorize a small source snapshot, evaluate citations and abstention, and test partner/client role boundaries.</span></li><li><b>Week 4 · Acceptance</b><span>Compare reviewer time, unsupported answers and access exceptions against agreed baselines. Decide whether to continue.</span></li></ol><div class="pilot-caveats"><div><b>Security posture</b><p>This is a synthetic static prototype. No SOC 2 certification or audit report is represented. Production security review, hosting, identity, retention and contract terms remain dependencies.</p></div><div><b>Commercial terms</b><p>No published price or guaranteed savings. Pilot scope, fee and exit criteria are defined after discovery; 60 seconds here is a preview, not a completed migration.</p></div></div><p class="audit-small">The official court opinions are publicly attributed research examples. Client, billing, wall and signature records are synthetic. No live iManage indexing, real model execution or signed evidence capability is claimed.</p><div class="modal-actions"><a class="btn ghost" href="pilot.html">Open full buyer brief →</a><button type="button" class="btn" data-close="">Return to prototype</button></div></div>';
  $('.flow-stage').appendChild(pilot);

  function gated(){var d=window.MeridianDemo&&window.MeridianDemo.getState?window.MeridianDemo.getState():{aiComplete:false};return !d.aiComplete;}
  function syncGate(){
    var b=$('#fdApprove');if(!b)return;var gate=gated();b.classList.toggle('is-disabled',gate);b.setAttribute('aria-disabled',String(gate));b.setAttribute('data-gated',String(gate));
    var label=$('#fdApprove .audit-btn-label');
    if(!label){b.textContent='';b.insertAdjacentHTML('beforeend','<svg class="i" aria-hidden="true"><use href="#i-check"></use></svg><span class="audit-btn-label"></span>');label=$('.audit-btn-label',b);}
    label.textContent=gate?'Review required first':window.MeridianDemo.getState().reviewApproved?'Review approved':'Approve review';
    b.title=gate?'Complete the local AI review in Matter Control first':'Approve this synthetic review';
  }
  function state(){return window.MeridianDemo&&window.MeridianDemo.getState?window.MeridianDemo.getState():{signatures:3,sigLeft:5,forecast:512,reviewApproved:false};}
  function update(){
    syncGate();var s=state();var p=$('.readiness-first .sub');if(p)p.textContent=(8-s.signatures)+' signature pages outstanding. Owner: Larkin LLP · due 10:30 ET. '+s.signatures+' of 8 uploaded.';
    var head=$('.readiness-first h2');if(head)head.textContent='1 client upload · '+(8-s.signatures)+' pages outstanding';
    $$('.client-priorities .readiness-first h2').forEach(function(el){if(el.textContent.indexOf('client')!==-1)el.textContent='1 client upload · '+(8-s.signatures)+' pages outstanding';});
    var pd=$('#modal-pilot'); if(pd&&s.reviewApproved){var note=$('.pilot-review',pd);if(note)note.textContent='Synthetic local review recorded · no signature or client delivery.';}
  }
  document.addEventListener('meridian:state',update);document.addEventListener('meridian:production',update);update();

  document.addEventListener('click',function(e){
    if(e.target.closest('#fdApprove')&&gated()){e.preventDefault();e.stopImmediatePropagation();toast('Complete the local AI review in Matter Control first · no approval recorded');return;}
    var a=e.target.closest('[data-audit-action]');if(a){var action=a.dataset.auditAction;if(action==='atlas'){if(window.showScreen)window.showScreen(1);if(window.MeridianNavigation)window.MeridianNavigation.navigate('matters');}if(action==='sources')window.openModal('sources');if(action==='pilot')window.openModal('pilot');if(action==='export'){var prod=$('[data-prod-action="export"]');if(prod)prod.click();else toast('No review events yet · run local checks in Matter Control');}if(action==='compare'){if(window.showScreen)window.showScreen(4);$('#caseType').value='AI verification';$('#caseType').dispatchEvent(new Event('change',{bubbles:true}));toast('Public precedent filtered · Atlas remains unchanged');}if(action==='exception')toast('Local exception routed to Elena Park · administrator sign-off required · no external message sent');if(action==='upload'){if(window.showScreen)window.showScreen(1);if(window.MeridianNavigation)window.MeridianNavigation.navigate('approvals');if(window.MeridianDocument)window.MeridianDocument.openMaterial('signatures',false);var up=$('#mdPrimaryAction');if(up&&up.dataset.mdAction==='upload')up.click();else toast('Open Matter Control → Signature pages to upload the next synthetic page');}if(action==='access')toast('Arbor & West request remains pending · no guest access was granted');if(action==='material-signatures'){if(window.showScreen)window.showScreen(2);if(window.MeridianDocument)window.MeridianDocument.openMaterial('signatures',false);}}
    var reply=e.target.closest('.msg-input');if(reply&&(e.key==='Enter'||e.type==='click'))toast('Local client-room reply · no email required · no external message sent');
    var input=e.target.closest('[data-toast].flow-hotspot');if(input&&input.classList.contains('msg-input')&&e.type==='click'){e.stopImmediatePropagation();}
  },true);
  document.addEventListener('keydown',function(e){
    if(e.key==='Enter'&&e.target.classList.contains('msg-input')){e.preventDefault();toast('Local client-room reply · no external message sent');}
    if(e.key==='Escape'){var d=$('.client-history[open]');if(d&&!$('.flow-modal.open')){d.open=false;d.querySelector('summary').focus();}}
  });
  /* Never override an explicit user choice to expand the rail on screen changes. */
})();

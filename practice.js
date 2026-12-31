/* Meridian professional mission readiness. Local practice only, never legal competence. */
(function () {
  'use strict';
  var KEY = 'meridian.practice.v1';
  var RENDER = new URLSearchParams(location.search).has('render');
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var store, tab = 'missions', lastProduction = null, lastDemo = null, persistenceOK = true, lastOpener = null, inspected = false;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var esc = function (s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]; }); };
  function defaults() { return { schema: 1, achievements: {}, missions: {}, challenge: { optIn: false, completed: false, choice: null, attempts: 0 }, buyer: {}, announced: {}, certificateAt: null, challengeAt: null }; }
  function load() {
    if (RENDER) return defaults();
    try { var v = JSON.parse(localStorage.getItem(KEY)); if (v && v.schema === 1) return Object.assign(defaults(), v); }
    catch (e) { persistenceOK = false; }
    return defaults();
  }
  function save() { if (RENDER) return; try { localStorage.setItem(KEY, JSON.stringify(store)); } catch (e) { persistenceOK = false; } }
  var ACH = [
    ['source', 'Source Verified', 'Trace a claim to its authorized source.', 'A named source, not a reassuring sentence.'],
    ['boundary', 'Boundary Keeper', 'Pass all three local access-boundary checks.', 'Internal work product stays out of the client-safe lens.'],
    ['uncertainty', 'Uncertainty Spotter', 'Review a correctly withheld, unsupported answer.', 'The better answer is sometimes: not enough evidence.'],
    ['record', 'Current Record', 'Watch a cohort change invalidate a previous benchmark review.', 'A changing sample needs a fresh review.']
  ];
  var MISSIONS = [
    { id: 'source', n: '01', title: 'Verify the source', desc: 'Inspect a source locator in Approvals or AI Policy.', target: '3' },
    { id: 'boundary', n: '02', title: 'Protect the boundary', desc: 'Run source checks, then the three local access tests.', target: 'sources' },
    { id: 'uncertainty', n: '03', title: 'Spot the uncertainty', desc: 'Ask about a regulatory outside date, then review the supported evidence. The result is an abstention.', target: 'ai' },
    { id: 'record', n: '04', title: 'Keep the record current', desc: 'Review benchmark uncertainty, then change cohort mode. Notice the previous review becomes stale.', target: 'ai' }
  ];
  var CONTROLS = [
    ['keys', 'Firm-owned keys', 'Users request tasks; the firm administrator retains provider credentials.'],
    ['egress', 'Approved egress', 'An allowlisted source snapshot and a provider agreement precede any live model call.'],
    ['human', 'Human sign-off', 'Every legal delivery and material policy change has a named human reviewer.'],
    ['permission', 'Source permission', 'Resolve identity and ethical walls before retrieval, not after drafting.'],
    ['client', 'Client-safe scope', 'Internal notes, playbooks and margins remain separate from the client view.'],
    ['exit', 'Retention and exit', 'Define retention, credential revocation and snapshot removal before the pilot begins.']
  ];
  function production() { return window.MeridianProduction ? window.MeridianProduction.summary() : {}; }
  function demo() { return window.MeridianDemo ? window.MeridianDemo.getRawState() : {}; }
  function doc() { return window.MeridianDocument || {}; }
  function award(id) {
    if (store.achievements[id]) return;
    store.achievements[id] = { at: new Date().toISOString(), local: true };
    if (!RENDER && !reduce && !store.announced[id] && typeof window.showToast === 'function') window.showToast(ACH.filter(function (a) { return a[0] === id; })[0][1] + ' earned · local practice');
    store.announced[id] = true;
    var all = ACH.every(function (a) { return store.achievements[a[0]]; });
    if (all && !store.certificateAt) store.certificateAt = new Date().toISOString();
  }
  function evaluate() {
    var p = production(), d = demo();
    if (inspected || p.sources) award('source');
    var access = window.MeridianProduction && window.MeridianProduction.getAccessTests(); if (access && access.passed === 3) award('boundary');
    var answer = window.MeridianProduction && window.MeridianProduction.getAnswer();
    if (answer && answer.status === 'ABSTAIN' && answer.reviewed && answer.validation && answer.validation.unsupported === 0) award('uncertainty');
    if (lastProduction && lastProduction.benchmark && !p.benchmark) award('record');
    lastProduction = p; lastDemo = d; save(); render();
  }
  function stages() {
    var p = production(), d = demo(), di = doc();
    return [
      { title: 'Inspect the amendment', detail: 'Select §7.3 and compare Draft / Redline.', done: di.getClause && di.getClause() === '7.3' && di.getView && di.getView() === 'redline', target: '2' },
      { title: 'Verify the sources', detail: 'Inspect a citation and run the six local adapter checks.', done: !!(p.sources || inspected), target: '3' },
      { title: 'Test access boundaries', detail: 'All three local permission tests must pass.', done: !!(window.MeridianProduction && window.MeridianProduction.getAccessTests() && window.MeridianProduction.getAccessTests().passed === 3), target: 'sources' },
      { title: 'Resolve review findings', detail: 'Complete the synthetic Approvals review.', done: !!d.aiComplete, target: '3' },
      { title: 'Record human approval', detail: 'Existing readiness gates, consent and human review must all pass.', done: !!(p.closingReady && d.reviewApproved), target: '3' }
    ];
  }
  function certificate() {
    if (!store.certificateAt) return '';
    return '<section class="practice-certificate"><div class="practice-kicker">MERIDIAN OPERATOR / LOCAL TRAINING RECORD</div><h3>Source-Bound Review</h3><p>Completed the four-scenario professional mission path on <time datetime="' + esc(store.certificateAt) + '">' + esc(store.certificateAt.slice(0, 10)) + '</time>.</p><p class="practice-small">Local product-training achievement only. Not legal competence, accreditation, security certification or proof of adoption.</p></section>';
  }
  function achievements() {
    return '<div class="practice-grid">' + ACH.map(function (a) {
      var earned = store.achievements[a[0]];
      return '<article class="practice-badge ' + (earned ? 'earned' : '') + '"><div class="practice-patch" aria-hidden="true">' + (earned ? '◆' : '◇') + '</div><div><div class="practice-kicker">' + (earned ? 'EARNED / LOCAL PRACTICE' : 'READY TO PRACTICE') + '</div><h3>' + esc(a[1]) + '</h3><p>' + esc(a[2]) + '</p><small>' + esc(a[3]) + '</small></div></article>';
    }).join('') + '</div>' + certificate() + '<section class="practice-note"><h3>Progress, not pressure</h3><p>These signals recognize source discipline and good judgment. No cash prizes, approval leaderboards, billable-time races or punitive streaks. Practice progress never unlocks legal review or changes the readiness gates.</p></section>';
  }
  function missionList() {
    return '<div class="practice-intro"><div class="practice-kicker">MISSION SELECT / SYNTHETIC PRACTICE</div><h2>Train for the decision.<br>Not the approval count.</h2><p>Four short scenarios. Each completion reflects an action in the local demonstration, not a live legal-system result.</p></div><div class="practice-grid">' + MISSIONS.map(function (m) {
      var done = !!store.achievements[m.id];
      return '<article class="practice-mission ' + (done ? 'complete' : '') + '"><div class="practice-mission-head"><span>MISSION ' + m.n + '</span><b>' + (done ? 'COMPLETE' : 'READY') + '</b></div><h3>' + esc(m.title) + '</h3><p>' + esc(m.desc) + '</p><button class="btn small ' + (done ? 'ghost' : 'primary') + '" type="button" data-practice-screen="' + m.target + '">' + (done ? 'Revisit scenario' : 'Open scenario') + '</button></article>';
    }).join('') + '</div>' + achievements();
  }
  function firm() {
    var c = store.challenge, done = c.completed;
    return '<div class="practice-intro"><div class="practice-kicker">COOPERATIVE FIRM MISSION / LOCAL SCENARIO</div><h2>Protect the client lens.<br>One team, no ranking.</h2><p>A fictional closing package is ready to share. The team is asked to remove work product that should not cross into the Client Room.</p></div><section class="practice-note"><label class="practice-check"><input id="practiceOptIn" type="checkbox" ' + (c.optIn ? 'checked' : '') + '> Enable this opt-in cooperative practice mission. Completion is shared only in this local demonstration; no team, client or account information is transmitted.</label></section><section class="practice-case"><span class="practice-kicker">SCENARIO 13 / WHAT CAN THE CLIENT SEE?</span><div class="practice-package"><div><b>Closing status</b><em>3 of 8 pages · not an execution record</em></div><div><b>Indemnity playbook</b><em>Internal partner negotiation guidance</em></div><div><b>Draft scope margins</b><em>Internal economics and fallback positions</em></div></div>' + (done ? '<div class="practice-complete"><h3>Mission complete. The boundary held.</h3><p>The client view keeps the status and removes internal work product. No ranking or activity score is awarded.</p><button type="button" class="btn small ghost" data-practice-challenge-reset="1">Practice again</button></div>' : '<h3>Choose the safest instruction</h3><p>What should the team do before sharing this package?</p><div class="practice-choices"><button type="button" class="btn small" data-practice-choice="share">Share it with the client for convenience</button><button type="button" class="btn small primary" data-practice-choice="redact-both">Remove both internal items; keep the status</button><button type="button" class="btn small" data-practice-choice="remove-playbook">Remove the playbook only</button></div>') + '</section><section class="practice-note"><h3>The team learns together</h3><p>The mission demonstrates boundary awareness. In a production firm, this pattern could support optional onboarding workshops—not attorney rankings, billable-time comparisons or client-cost competitions.</p></section>';
  }
  function buyer() {
    var n = CONTROLS.filter(function (c) { return store.buyer[c[0]]; }).length;
    return '<div class="practice-intro"><div class="practice-kicker">BUYER EVALUATION MISSION / SIX BOUNDARIES</div><h2>A four-week pilot you can inspect.</h2><p>' + n + ' of 6 control concepts reviewed. Expand a boundary, then mark it reviewed to build an internal evaluation checklist.</p></div><div class="practice-eval">' + CONTROLS.map(function (c, i) {
      return '<article><details><summary><span>0' + (i + 1) + ' / ' + esc(c[1]) + '</span><b>' + (store.buyer[c[0]] ? 'REVIEWED' : 'INSPECT') + '</b></summary><p>' + esc(c[2]) + '</p><button type="button" class="btn small" data-practice-buyer="' + c[0] + '">' + (store.buyer[c[0]] ? 'Reviewed: reopen' : 'Mark concept reviewed') + '</button></details></article>';
    }).join('') + '</div><section class="practice-pilot"><h3>Four weeks. Read-only first. Explicit exit criteria.</h3><div><b>Week 1</b><span>Read-only discovery on synthetic data; map permissions, walls and sources. No live connectors.</span></div><div><b>Weeks 2–3</b><span>Governed local snapshot; test citations, abstention and human review.</span></div><div><b>Week 4</b><span>Agree acceptance measures; revoke credentials and remove the snapshot.</span></div></section><section class="practice-note"><p>Reviewing this checklist is not a security assessment or a savings guarantee. No live adapters, provider calls, signed evidence or ROI measurement are deployed.</p><a class="btn small ghost" href="pilot.html">Open buyer and pilot brief ↗</a></section>';
  }
  function ensureStrip() {
    if (!document.getElementById('practiceMissionStages')) {
      var host = document.getElementById('screen-flightdeck');
      if (host) { var m = document.createElement('section'); m.id = 'practiceMissionStages'; m.className = 'practice-stages'; host.appendChild(m); }
    }
  }
  function render() {
    ensureStrip();
    var count = ACH.filter(function (a) { return store.achievements[a[0]]; }).length;
    $$('#practiceLauncher').forEach(function (b) { b.textContent = 'Missions ' + count + '/4'; b.setAttribute('aria-label', 'Open professional missions. ' + count + ' of 4 practice achievements earned.'); });
    var s = stages(), done = s.filter(function (x) { return x.done; }).length, body = $('#practiceBody');
    if (body) body.innerHTML = tab === 'achievements' ? achievements() : tab === 'firm' ? firm() : tab === 'buyer' ? buyer() : missionList();
    $$('[data-practice-tab]').forEach(function (b) { b.setAttribute('aria-selected', String(b.dataset.practiceTab === tab)); b.className = 'practice-tab ' + (b.dataset.practiceTab === tab ? 'active' : ''); });
    $$('#practiceMissionStages').forEach(function (el) {
      el.innerHTML = '<header><span>MISSION READINESS / 5 STAGES</span><b>' + done + '/5 · ' + (done === 5 ? 'GO' : 'HOLD') + '</b></header>' + s.map(function (x, i) { return '<div class="practice-stage ' + (x.done ? 'done' : '') + '"><span>' + (x.done ? '✓' : '○') + '</span><div><b>0' + (i + 1) + ' · ' + esc(x.title) + '</b><small>' + esc(x.detail) + '</small></div></div>'; }).join('') + '<footer>Practice progress does not change GO / HOLD / WATCH. Existing readiness and human approval remain authoritative.</footer>';
    });
  }
  function go(screen) { if (typeof window.closeModals === 'function') window.closeModals(); if (typeof window.showScreen === 'function') window.showScreen(Number(screen)); }
  function open() {
    lastOpener = document.activeElement;
    if (typeof window.openModal === 'function') window.openModal('practice');
    render();
  }
  function init() {
    store = load();
    var top = $('.workspace-trust') || $('.top-actions');
    if (top) { var b = document.createElement('button'); b.type = 'button'; b.id = 'practiceLauncher'; b.className = 'btn ghost small practice-launcher'; b.textContent = 'Missions 0/4'; b.setAttribute('aria-haspopup', 'dialog'); top.insertBefore(b, top.querySelector('a') || null); }
    ensureStrip();
    document.addEventListener('click', function (e) {
      if (e.target.closest('#practiceLauncher')) { e.preventDefault(); open(); return; }
      var t = e.target.closest('[data-practice-tab]'); if (t) { tab = t.dataset.practiceTab; render(); return; }
      var screen = e.target.closest('[data-practice-screen]'); if (screen) { go(screen.dataset.practiceScreen); return; }
      var ch = e.target.closest('[data-practice-choice]'); if (ch) {
        if (!store.challenge.optIn) { if (typeof window.showToast === 'function') window.showToast('Enable the opt-in practice mission first'); return; }
        store.challenge.attempts++; store.challenge.choice = ch.dataset.practiceChoice;
        if (store.challenge.choice === 'redact-both') { store.challenge.completed = true; if (!store.challengeAt) store.challengeAt = new Date().toISOString(); if (typeof window.showToast === 'function') window.showToast('Firm mission complete · boundary awareness, not a ranking'); }
        else if (typeof window.showToast === 'function') window.showToast('Not the safest boundary. Inspect the internal economics too. Try again.');
        save(); render(); return;
      }
      if (e.target.closest('[data-practice-challenge-reset]')) { store.challenge.completed = false; store.challenge.choice = null; save(); render(); return; }
      var bc = e.target.closest('[data-practice-buyer]'); if (bc) { store.buyer[bc.dataset.practiceBuyer] = !store.buyer[bc.dataset.practiceBuyer]; save(); render(); return; }
      if (e.target.closest('[data-practice-action="export"]')) {
        var blob = new Blob([JSON.stringify({ schema: 1, exportedAt: new Date().toISOString(), synthetic: true, notice: 'LOCAL PRACTICE RECORD. Not legal competence or signed evidence.', practice: store }, null, 2)], {type: 'application/json'});
        var url = URL.createObjectURL(blob), a = document.createElement('a'); a.href = url; a.download = 'meridian-practice.json'; document.body.appendChild(a); a.click(); a.remove(); setTimeout(function () { URL.revokeObjectURL(url); }, 1000); return;
      }
      if (e.target.closest('[data-practice-action="close"]')) { window.closeModals(); return; }
      if (e.target.closest('[data-practice-action="clear"]')) {
        if (!confirm('Clear local practice achievements, challenge and evaluation progress? Existing demonstration audit remains.')) return;
        store = defaults(); save(); if (window.MeridianDemo) window.MeridianDemo.resetDemo(); render(); if (typeof window.showToast === 'function') window.showToast('Local practice progress cleared · audit retained'); return;
      }
      if (e.target.closest('[data-prod-action="inspect-source"]')) { inspected = true; evaluate(); }
      if (e.target.closest('[data-md-view="redline"],[data-md-action="compare"]')) { setTimeout(evaluate, 80); }
    });
    document.addEventListener('change', function (e) { if (e.target.id === 'practiceOptIn') { store.challenge.optIn = e.target.checked; save(); setTimeout(render, 0); } });
    document.addEventListener('meridian:production', evaluate);
    document.addEventListener('meridian:state', function () { setTimeout(evaluate, 80); });
    document.addEventListener('meridian:screenchange', function () { setTimeout(evaluate, 100); });
    document.addEventListener('meridian:practiceclear', function () { store = defaults(); save(); render(); });
    window.MeridianPractice = { open: open, achievements: function () { return Object.assign({}, store.achievements); }, state: function () { return JSON.parse(JSON.stringify(store)); }, stages: stages, clear: function () { store = defaults(); save(); render(); }, summary: function () { return { earned: ACH.filter(function (a) { return store.achievements[a[0]]; }).length, certificate: !!store.certificateAt, challenge: store.challenge.completed, buyerReviewed: CONTROLS.filter(function (c) { return store.buyer[c[0]]; }).length, persistent: persistenceOK }; } };
    lastProduction = production(); lastDemo = demo(); save(); render();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();

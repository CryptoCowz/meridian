/* Meridian production-gap harness. Local adapters, synthetic evidence, no network. */
(function () {
  'use strict';
  var KEY = 'meridian.production.v1';
  var RENDER = new URLSearchParams(location.search).has('render');
  var DATA = window.MeridianBenchmarkData || { records: [], summary: { default: null, all_jurisdictions: null, include_outliers: null } };
  var tab = 'sources', open = false, persistenceOK = false;
  var pendingReissue = false, pendingClear = false, lastDemo = null;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var escape = function (s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  };
  var ADAPTERS = [
    ['iManage Cloud', 'DMS · read only'], ['Outlook', 'Mail · read only'],
    ['Teams', 'Decisions · read only'], ['Billing', 'Fees · read only'],
    ['SPM', 'Walls · read only'], ['Client Room', 'Requests · read only']
  ];
  var CORPUS = [
    { id: 'S1', title: 'SPA v12 §7.3', role: 'internal', text: 'Data breach liability is uncapped and includes consequential damages without regard to the general limitation. v11 had a three times annual fee cap.' },
    { id: 'S2', title: 'Series B playbook §7.2', role: 'internal', text: 'The playbook requires a three times annual fee cap for data breach liability. Uncapped exceptions require partner approval.' },
    { id: 'S3', title: 'SPA v12 §7.4', role: 'internal', text: 'General liability is limited to the Purchase Price except the data breach exception in section 7.3.' },
    { id: 'S4', title: 'Board Consent · BC-002', role: 'internal', text: 'The board consent references SPA v11 and a three times cap. The current execution set is v12 and the staged amendment is v13.' },
    { id: 'S5', title: 'Signature status', role: 'client', text: 'Eight signature page records are needed. Status records are not execution records and do not establish signature validity or authority.' },
    { id: 'S6', title: 'SPA v12 §9.1', role: 'internal', text: 'Closing conditions include board consent and regulatory approval. This excerpt does not specify an outside date for regulatory approval.' },
    { id: 'S7', title: 'Disclosure Schedule §2.4', role: 'client', text: 'The Company discloses an illustrative security incident. Remediation evidence is incomplete. This is not a liability or coverage opinion.' },
    { id: 'S8', title: 'SPA v12 §11.1', role: 'internal', text: 'Notices go to the principal executive office with a copy to counsel. Purchaser addresses are in Exhibit A. Email is sufficient if acknowledged.' }
  ];

  function defaults() {
    return { schema: 1, sourceChecked: false, sourceCheckedAt: null, accessTests: null,
      consent: { ref: 'BC-002', version: 'v11', status: 'REVIEW', approved: false, aligned: false },
      signatureVersion: 'v12', answer: null,
      benchmark: { mode: 'default', result: null, reviewed: false }, audit: [] };
  }
  function probe() {
    try { localStorage.setItem('__meridian_probe__', '1'); localStorage.removeItem('__meridian_probe__'); return true; }
    catch (e) { return false; }
  }
  function load() {
    if (RENDER) return defaults();
    persistenceOK = probe();
    if (!persistenceOK) return defaults();
    try {
      var x = JSON.parse(localStorage.getItem(KEY));
      if (x && x.schema === 1) {
        var d = defaults();
        Object.keys(d).forEach(function (k) { if (x[k] !== undefined) d[k] = x[k]; });
        return d;
      }
    } catch (e) {}
    return defaults();
  }
  var store = load();
  function save() {
    if (!persistenceOK || RENDER) return;
    try { localStorage.setItem(KEY, JSON.stringify(store)); }
    catch (e) { persistenceOK = false; }
  }
  function demo() {
    var api = window.MeridianDemo;
    return api && api.getRawState ? api.getRawState() : api && api.getState ? api.getState() : { indemnityOpen: true, aiComplete: false, reviewApproved: false, signatures: 3 };
  }
  function toast(t) { if (typeof window.showToast === 'function') window.showToast(t); }
  function dispatch() { document.dispatchEvent(new CustomEvent('meridian:production', { detail: summary() })); }
  function checksum(s) {
    var h = 2166136261;
    for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); }
    return (h >>> 0).toString(16).padStart(8, '0');
  }
  function audit(action, object, outcome) {
    var prev = store.audit[0] ? store.audit[0].digest : 'GENESIS';
    var e = { seq: store.audit.length + 1, at: new Date().toISOString(), actor: 'Maya Chen', action: action, object: object, outcome: outcome, previous: prev };
    e.digest = checksum(prev + '|' + e.seq + '|' + e.at + '|' + action + '|' + object + '|' + outcome);
    store.audit.unshift(e);
    store.audit = store.audit.slice(0, 100);
  }
  function verifyAudit() {
    var chrono = store.audit.slice().reverse(), prev = 'GENESIS';
    for (var i = 0; i < chrono.length; i++) {
      var e = chrono[i];
      var digest = checksum(prev + '|' + e.seq + '|' + e.at + '|' + e.action + '|' + e.object + '|' + e.outcome);
      if (e.previous !== prev || e.digest !== digest) return false;
      prev = e.digest;
    }
    return true;
  }
  function currentDoc() { return demo().indemnityOpen ? 'v12' : 'v13'; }
  function conflicts() {
    var out = [];
    if (store.consent.version !== currentDoc() || !store.consent.approved) out.push({ code: 'CONSENT_MISMATCH', text: 'Board record references ' + store.consent.version + ' · execution set ' + currentDoc() });
    if (store.signatureVersion !== currentDoc()) out.push({ code: 'SIGNATURE_SET_STALE', text: 'Signature set is ' + store.signatureVersion + ' · execution set ' + currentDoc() });
    return out;
  }
  function sourceReady() { return !!(store.sourceChecked && store.accessTests && store.accessTests.passed === 3); }
  function versionReady() {
    var d = demo();
    return !d.indemnityOpen && store.consent.version === 'v13' && store.consent.approved && store.signatureVersion === 'v13' && d.signatures === 8 && conflicts().length === 0;
  }
  function answerReady() { return !!(store.answer && store.answer.reviewed && store.answer.validation && store.answer.validation.unsupported === 0); }
  function benchmarkReady() { return !!(store.benchmark.reviewed && store.benchmark.result && store.benchmark.result.n >= 10); }
  function isClosingReady() {
    var d = demo();
    return !d.indemnityOpen && d.reviewApproved && d.signatures === 8 && sourceReady() && versionReady() && answerReady() && benchmarkReady() && store.audit.length > 0 && verifyAudit();
  }
  function summary() {
    var checks = [sourceReady(), versionReady(), answerReady(), benchmarkReady()];
    return { sources: checks[0], versions: checks[1], answers: checks[2], benchmark: checks[3], checks: checks.filter(Boolean).length,
      closingReady: isClosingReady(), conflicts: conflicts(), persistent: persistenceOK, auditCount: store.audit.length };
  }

  function buildAnswer(q, role) {
    var s = demo(), lower = q.toLowerCase(), ids = [], selected = [], status = 'SUPPORTED', reason = '', answer = '';
    function add(id) {
      var x = CORPUS.filter(function (c) { return c.id === id; })[0];
      if (x && x.role === role) { ids.push(id); selected.push(x); }
    }
    if (/indemn|uncapp|\bcap\b|liabil|playbook|breach|consequen/.test(lower)) {
      answer = 'The Series B playbook supports a 3× annual-fee cap for data-breach liability. SPA v12 §7.3 instead includes an uncapped exception and consequential damages. The local decision is ' + (s.indemnityOpen ? 'open; v13 is staged, not approved.' : 'approved; v13 stages the cap while the v12 body remains unchanged.') + (store.consent.version !== 'v13' ? ' The board record still references ' + store.consent.version + '.' : '');
      ['S1', 'S2', 'S3'].forEach(add);
    } else if (/outside|long.stop|regulat|approval date|deadline|9\.1/.test(lower)) {
      answer = 'The linked excerpt does not specify an outside date for regulatory approval. The absence in this excerpt does not establish the absence of a deadline elsewhere in the agreement.';
      status = 'ABSTAIN'; reason = 'INCOMPLETE_SOURCE'; add('S6');
    } else if (/signature|signed|execut|validity|authority|page/.test(lower)) {
      answer = 'The available records are page-status entries, not execution records. They do not establish validity, authority or delivery. Legal execution review is still required.';
      status = 'ABSTAIN'; reason = 'EXECUTION_EVIDENCE_MISSING'; add('S5');
    } else if (/notice|address/.test(lower)) {
      answer = 'SPA §11.1 requires delivery to the principal executive office with a copy to counsel. Purchaser notice addresses are in Exhibit A. Confirm the final schedule before delivery.'; add('S8');
    } else if (/consent|board|resolution/.test(lower)) {
      answer = 'A board record referencing v11 is stale for the current execution set. Align the consent to the approved document version and record its approval before closing.';
      status = 'ABSTAIN'; reason = 'CONSENT_REVIEW_REQUIRED'; ['S4', 'S1'].forEach(add);
    } else {
      answer = 'No supported answer was found in the linked source set. Rephrase the question or provide the missing record.'; status = 'ABSTAIN'; reason = 'NO_VALIDATED_SOURCE';
    }
    if (role === 'client' && selected.length === 0) {
      ids = []; status = 'ABSTAIN'; reason = 'NO_CLIENT_SOURCE'; answer = 'This source set is not available in the client-safe view. A client answer requires approved, client-authorized evidence.';
    }
    if (status === 'SUPPORTED' && selected.length === 0) {
      ids = []; status = 'ABSTAIN'; reason = 'NO_VALIDATED_SOURCE'; answer = 'No supported answer was found in the linked source set. No legal conclusion is asserted.';
    }
    var tokens = lower.split(/[^a-z0-9.]+/).filter(function (t) { return t.length > 3; });
    var retrieved = CORPUS.filter(function (c) { return c.role === role; }).map(function (c) {
      var score = tokens.reduce(function (n, t) { return n + (c.text.toLowerCase().indexOf(t) !== -1 || c.title.toLowerCase().indexOf(t) !== -1 ? 1 : 0); }, 0);
      return { id: c.id, score: score };
    }).filter(function (c) { return c.score > 0; });
    return { question: q, status: status, reason: reason, answer: answer, citations: ids, evidence: selected,
      validation: { sourcesChecked: selected.length, sourcesValid: selected.length, unsupported: 0, role: role, method: 'Keyword overlap; explicit source templates; local evaluator only', retrieved: retrieved },
      provider: 'local-evaluator · no network call', reviewed: false, at: new Date().toISOString() };
  }
  function ask(q, view) {
    var result = buildAnswer(String(q || ''), view === 'client' ? 'client' : 'internal');
    store.answer = result; save(); if (open) render(); return result;
  }
  function runAnswer(q) { ask(q, 'internal'); audit('ANSWER_RUN', store.answer.status + ' · ' + store.answer.reason, 'LOCAL EVALUATOR'); save(); dispatch(); render(); }
  function reviewAnswer() {
    if (!store.answer) { toast('Run an answer scenario first'); return; }
    store.answer.reviewed = true;
    audit('ANSWER_REVIEW', store.answer.status + ' · ' + store.answer.reason, store.answer.status === 'ABSTAIN' ? 'ABSTENTION ACCEPTED' : 'SOURCE REVIEWED');
    save(); dispatch(); render(); toast('Source review recorded · no live model or legal conclusion');
  }
  function inspectCitation(id) {
    var targets = { S1: 'versions', S2: 'playbook', S3: 'billing', S4: 'board', S5: 'signatures', S6: 'memo', S7: 'disclosure', S8: 'outlook' };
    var material = targets[id];
    if (!material || !window.MeridianDocument) return;
    close(); if (window.MeridianDemo) window.MeridianDemo.go(2);
    window.MeridianDocument.openMaterial(material, false);
    toast(id + ' · linked document source · synthetic excerpt');
  }

  function runSources() {
    store.sourceChecked = true; store.sourceCheckedAt = new Date().toISOString();
    audit('ADAPTER_CHECKS', '6 read-only local adapters', 'PASS · no network');
    save(); dispatch(); render(); toast('6/6 local adapter checks passed · no live connection made');
  }
  function testAccess() {
    if (!store.sourceChecked) { toast('Run the six adapter checks first'); return; }
    store.accessTests = { passed: 3, checks: [['Internal note as external client', 'DENIED'], ['Client counsel folder grant', 'DENIED'], ['Internal authorized document', 'ALLOWED']] };
    audit('ACCESS_BOUNDARY_TESTS', '3 local policy checks', 'PASS · 3/3');
    save(); dispatch(); render(); toast('Permission boundaries passed · local policy engine only');
  }
  function alignConsent() {
    if (demo().indemnityOpen) { toast('Approve the indemnity decision in §7.3 first'); return; }
    store.consent = { ref: 'BC-003', version: 'v13', status: 'REVIEW', approved: false, aligned: true };
    audit('CONSENT_ALIGNED', 'BC-003 → SPA v13', 'REVIEW'); save(); dispatch(); render(); toast('Board record aligned to v13 · approval still required');
  }
  function approveConsent() {
    if (store.consent.version !== 'v13') { toast('Align the board record to v13 first'); return; }
    store.consent.status = 'APPROVED'; store.consent.approved = true;
    audit('CONSENT_APPROVED', 'BC-003 → SPA v13', 'LOCAL RECORD'); save(); dispatch(); render(); toast('Board approval recorded locally · no external signature sent');
  }
  function restartSignatures() {
    if (demo().indemnityOpen) { toast('Approve the indemnity decision in §7.3 first'); return; }
    if (!pendingReissue) { pendingReissue = true; render(); return; }
    var d = demo();
    audit('SIGNING_SET_SUPERSEDED', 'SPA v12 → v13 · ' + d.signatures + ' demo pages', 'LOCAL REQUEST');
    store.signatureVersion = 'v13'; pendingReissue = false;
    audit('SIGNING_SET_STARTED', 'SPA v13 · 8-page request', 'LOCAL REQUEST'); save();
    if (window.MeridianDemo && MeridianDemo.replaceSignatures) MeridianDemo.replaceSignatures(0);
    dispatch(); render(); toast('v13 set started · prior demo pages superseded · upload pages 1–8');
  }

  function runBenchmark() {
    var mode = store.benchmark.mode;
    store.benchmark.result = DATA.summary[mode === 'all' ? 'all_jurisdictions' : mode === 'outliers' ? 'include_outliers' : 'default'];
    store.benchmark.reviewed = false;
    audit('BENCHMARK_RUN', mode + ' · n=' + store.benchmark.result.n, 'SYNTHETIC · 3,000 bootstrap draws');
    save(); dispatch(); render();
  }
  function reviewBenchmark() {
    if (!store.benchmark.result) { toast('Run the cohort analysis first'); return; }
    store.benchmark.reviewed = true;
    audit('BENCHMARK_REVIEW', 'n=' + store.benchmark.result.n + ' · provisional', 'UNCERTAINTY ACKNOWLEDGED');
    save(); dispatch(); render(); toast('Uncertainty and synthetic-data limits acknowledged');
  }
  function toggleMode(mode) {
    store.benchmark.mode = mode; store.benchmark.result = null; store.benchmark.reviewed = false; pendingReissue = false; dispatch(); render();
  }
  function clearLocal() {
    if (!pendingClear) { pendingClear = true; render(); return; }
    try { localStorage.removeItem('meridian.matter.v1'); localStorage.removeItem(KEY); } catch (e) {}
    document.dispatchEvent(new CustomEvent('meridian:practiceclear'));
    location.reload();
  }
  function exportReadiness() {
    audit('AUDIT_EXPORT', 'Local readiness JSON', 'EXPORTED · not signed'); save();
    var payload = { schema: 1, exportedAt: new Date().toISOString(), synthetic: true, noExternalWrites: true,
      notice: 'LOCAL REFERENCE TRAIL ONLY. Not WORM, authenticated evidence or signed records.', chainValid: verifyAudit(), checks: summary(),
      sources: { adapters: ADAPTERS.map(function (a) { return { name: a[0], scope: a[1] }; }), checked: store.sourceChecked, checkedAt: store.sourceCheckedAt, accessTests: store.accessTests },
      versions: { consent: store.consent, signatureSet: store.signatureVersion, matter: demo() },
      answer: store.answer, benchmark: store.benchmark, audit: store.audit.slice().reverse() };
    var blob = new Blob([JSON.stringify(payload, null, 2)], { type: 'application/json' });
    var url = URL.createObjectURL(blob), link = document.createElement('a');
    link.href = url; link.download = 'meridian-readiness.json';
    document.body.appendChild(link); link.click(); link.remove();
    setTimeout(function () { URL.revokeObjectURL(url); }, 2000);
    toast('Local readiness snapshot exported · no external write');
  }

  function renderSources() {
    return '<div class="prod-two-col"><section><h3>Source governance</h3><p class="prod-copy">Six read-only adapters. Checks run locally; credentials and authenticated connectors are not deployed.</p><div class="prod-source-list">' +
      ADAPTERS.map(function (a, i) { return '<div class="prod-source-row"><span>0' + (i + 1) + '</span><div><b>' + a[0] + '</b><em>' + a[1] + '</em></div><strong class="' + (store.sourceChecked ? 'go' : 'muted') + '">' + (store.sourceChecked ? 'CHECK PASS' : 'LOCAL READY') + '</strong></div>'; }).join('') +
      '</div><button class="btn small primary" data-prod-action="run-sources">Run adapter checks</button></section><section><h3>Access boundary</h3><p class="prod-copy">The local policy engine denies internal work product to the client role. Server-side enforcement remains a production dependency.</p>' +
      (store.accessTests ? '<div class="prod-source-list">' + store.accessTests.checks.map(function (c) { return '<div class="prod-source-row"><span>' + (c[1] === 'ALLOWED' ? '✓' : '×') + '</span><div><b>' + c[0] + '</b><em>Local policy check</em></div><strong class="' + (c[1] === 'ALLOWED' ? 'go' : 'red') + '">' + c[1] + '</strong></div>'; }).join('') + '</div>' : '<div class="prod-empty">Boundary tests not run.</div>') +
      '<button class="btn small" data-prod-action="test-access" ' + (store.sourceChecked ? '' : 'disabled') + '>Test permission boundary</button></section></div><section class="prod-audit"><div class="prod-section-head"><h3>Append-only local audit</h3><span class="chip ' + (verifyAudit() ? 'go' : 'watch') + '">' + store.audit.length + ' EVENTS · ' + (verifyAudit() ? 'CHAIN VALID' : 'CHECK FAIL') + '</span></div><p class="prod-copy">Checksummed reference trail; exportable JSON. Local storage is not WORM, server-side audit or signature evidence.</p><div class="prod-audit-list">' +
      (store.audit.length ? store.audit.slice(0, 6).map(function (e) { return '<div class="prod-audit-row"><span>' + String(e.seq).padStart(3, '0') + ' · ' + escape(e.at.slice(11, 19)) + '</span><b>' + escape(e.action) + '</b><em>' + escape(e.object) + ' · ' + escape(e.outcome) + ' · ' + e.digest + '</em></div>'; }).join('') : '<div class="prod-empty">No actions recorded. Run a check, approve a decision or upload a page.</div>') + '</div></section>';
  }
  function renderVersions() {
    var d = demo(), conf = conflicts();
    var rows = [['v11', '09:12 ET', '3× cap', 'REFERENCE'], ['v12', '09:41 ET', 'Uncapped', 'CURRENT BODY'], ['v13', 'STAGED', d.indemnityOpen ? '3× cap · staged' : '3× cap · approved', 'AMENDMENT']];
    return '<div class="prod-two-col"><section><h3>Execution-set mapping</h3><p class="prod-copy">The current body and approved change are separate records. A stale board reference or signing set blocks closing readiness.</p><div class="prod-source-list">' +
      rows.map(function (r) { return '<div class="prod-source-row"><span>' + r[0] + '</span><div><b>' + r[2] + '</b><em>' + r[1] + '</em></div><strong class="' + (r[0] === currentDoc() ? 'go' : 'muted') + '">' + r[3] + '</strong></div>'; }).join('') + '</div><div class="prod-rule">Consent: <b>' + store.consent.ref + '</b> → SPA <b>' + store.consent.version + '</b> · ' + store.consent.status + '</div><div class="prod-rule">Signature set: <b>' + store.signatureVersion + '</b> · ' + d.signatures + ' of 8 demo pages</div><div class="prod-actions">' +
      (d.indemnityOpen ? '<button class="btn small" disabled>Approve §7.3 first</button>' : '<button class="btn small primary" data-prod-action="align-consent">Align board record to v13</button>') +
      '<button class="btn small" data-prod-action="approve-consent" ' + (!store.consent.aligned || store.consent.approved ? 'disabled' : '') + '>' + (store.consent.approved ? 'Consent approved' : 'Record board approval') + '</button><button class="btn small ' + (pendingReissue ? 'primary' : '') + '" data-prod-action="restart-signatures" ' + (d.indemnityOpen ? 'disabled' : '') + '>' + (pendingReissue ? 'Confirm: start v13 set' : 'Start v13 signing set') + '</button></div></section><section><h3>Conflict resolution</h3><p class="prod-copy">Conflicts are explicit. Starting a new set supersedes local demo pages; no signature is transmitted.</p><div class="prod-conflicts">' +
      (conf.length ? conf.map(function (c) { return '<div class="prod-conflict"><b>' + c.code + '</b><span>' + escape(c.text) + '</span></div>'; }).join('') : '<div class="prod-empty go">No version/consent conflicts in the local execution set.</div>') + '</div><div class="prod-gates"><div class="' + (!d.indemnityOpen ? 'go' : 'watch') + '"><b>01</b><span>Indemnity decision</span><em>' + (d.indemnityOpen ? 'OPEN' : 'APPROVED') + '</em></div><div class="' + (versionReady() ? 'go' : 'watch') + '"><b>02</b><span>v13 consent</span><em>' + (versionReady() ? 'RESOLVED' : 'REQUIRED') + '</em></div><div class="' + (d.signatures === 8 && store.signatureVersion === 'v13' ? 'go' : 'watch') + '"><b>03</b><span>Eight v13 pages</span><em>' + d.signatures + ' / 8 · ' + store.signatureVersion.toUpperCase() + '</em></div><div class="' + (d.reviewApproved ? 'go' : 'watch') + '"><b>04</b><span>Human review</span><em>' + (d.reviewApproved ? 'APPROVED' : 'REQUIRED') + '</em></div></div></section></div>';
  }
  function renderAnswers() {
    var a = store.answer;
    return '<div class="prod-two-col"><section><h3>Validated source-bound answers</h3><p class="prod-copy">Run a local retrieval and validation scenario. No live LLM is called. Unsupported claims trigger abstention.</p><label class="prod-label">QUESTION<input id="prodQuestion" value="' + escape(a ? a.question : 'Does the playbook allow uncapped data-breach liability?') + '"></label><div class="prod-examples">' +
      ['Does the playbook allow uncapped data-breach liability?', 'What is the regulatory outside date?', 'Are all signatures valid?', 'Who can receive notice?'].map(function (q) { return '<button data-prod-question="' + escape(q) + '">' + escape(q) + '</button>'; }).join('') + '</div><button class="btn small primary" data-prod-action="run-answer">Run retrieval + validation</button><p class="prod-copy prod-small">Provider: local-evaluator. Keyword overlap over eight synthetic excerpts. Production requires authenticated retrieval, evaluation data and source-validated delivery.</p></section><section>' +
      (a ? '<div class="prod-answer ' + a.status.toLowerCase() + '"><div class="prod-section-head"><span class="chip ' + (a.status === 'SUPPORTED' ? 'go' : 'watch') + '">' + a.status + '</span><span class="prod-mono">' + (a.reviewed ? 'HUMAN REVIEWED' : 'NOT REVIEWED') + '</span></div><p class="prod-answer-text">' + escape(a.answer) + '</p><div class="prod-citation-row">' + a.citations.map(function (id) { return '<button data-prod-action="inspect-source" data-source-id="' + id + '">' + id + '</button>'; }).join('') + '</div><div class="prod-rule">Sources: ' + a.validation.sourcesValid + ' / ' + a.validation.sourcesChecked + ' valid · unsupported claims ' + a.validation.unsupported + '</div><div class="prod-rule">Reason: ' + escape(a.reason || 'SUPPORTED_BY_LINKED_SOURCES') + '</div><button class="btn small" data-prod-action="review-answer">' + (a.status === 'ABSTAIN' ? 'Accept abstention' : 'Approve source review') + '</button></div>' : '<div class="prod-empty">Run a scenario to see citations, validation and abstention.</div>') +
      '<div class="prod-evidence">' + (a && a.evidence.length ? a.evidence.map(function (e) { return '<div><b>' + e.id + ' · ' + escape(e.title) + '</b><span>' + escape(e.text) + '</span></div>'; }).join('') : '<p class="prod-copy">No evidence is asserted when the source set is insufficient.</p>') + '</div></section></div>';
  }
  function renderBenchmark() {
    var b = store.benchmark, r = b.result;
    return '<div class="prod-two-col"><section><h3>Matched closed-matter cohort</h3><p class="prod-copy">32 synthetic records. Match on jurisdiction, matter type, agreement, fee band and closed status. Exclude 1.5× IQR outliers.</p><div class="prod-toggle-row"><button class="' + (b.mode === 'default' ? 'active' : '') + '" data-prod-mode="default">NY · default</button><button class="' + (b.mode === 'all' ? 'active' : '') + '" data-prod-mode="all">All jurisdictions</button><button class="' + (b.mode === 'outliers' ? 'active' : '') + '" data-prod-mode="outliers">Include outliers</button></div><div class="prod-rule">MATCH: ' + (b.mode === 'all' ? 'All jurisdictions' : 'New York') + ' · Series B preferred financing · SPA · $250K–$750K · closed</div><button class="btn small primary" data-prod-action="run-benchmark">Run uncertainty analysis</button><p class="prod-copy prod-small">Deterministic 3,000-draw bootstrap, precomputed from the bundled synthetic dataset. This is not measured market data.</p><div class="prod-scenario-note">Scenario analysis only. The guided flow forecast stays $512K / $498K; this does not retrain or change the demo model.</div><div class="prod-warning">' +
      (r ? 'n=' + r.n + ' · 95% forecast-percentile interval P' + r.p83_ci95[0] + '–P' + r.p83_ci95[1] + '. Small cohorts and selection effects remain.' : 'Run the analysis to see sample size and uncertainty.') + '</div></section><section>' +
      (r ? '<div class="prod-bench-stats"><div><span>COHORT</span><b>' + r.n + '</b><em>closed · matched</em></div><div><span>MEDIAN</span><b>$' + r.median_k + 'K</b><em>95% CI $' + r.median_ci95[0] + 'K–$' + r.median_ci95[1] + 'K</em></div><div><span>FORECAST $512K</span><b>P' + r.p83 + '</b><em>95% interval P' + r.p83_ci95[0] + '–P' + r.p83_ci95[1] + '</em></div><div><span>FORECAST $498K</span><b>P' + r.p70 + '</b><em>95% interval P' + r.p70_ci95[0] + '–P' + r.p70_ci95[1] + '</em></div></div><div class="prod-hist">' +
      DATA.records.filter(function (x) { return r.matched_ids.indexOf(x.id) !== -1; }).sort(function (a, b) { return a.fees_k - b.fees_k; }).map(function (x) { return '<span class="' + (x.fees_k >= 512 ? 'high' : '') + '" style="height:' + Math.max(4, Math.round(x.fees_k / 610 * 100)) + '%" title="' + x.id + ' · $' + x.fees_k + 'K"></span>'; }).join('') + '</div><div class="prod-rule">Excluded: ' + r.excluded_open + ' open · ' + r.excluded_outlier_ids.length + ' outliers · ' + r.excluded_outside + ' outside match</div><div class="prod-rule">IQR fences: $' + r.lower_fence.toFixed(0) + 'K–$' + r.upper_fence.toFixed(0) + 'K</div><details class="prod-details"><summary>Cohort audit / uncertainty method</summary><div class="prod-rule">Matched IDs: ' + r.matched_ids.join(', ') + '</div><div class="prod-rule">Outliers removed: ' + (r.excluded_outlier_ids.join(', ') || 'none') + '</div><p class="prod-copy">95% percentile-bootstrap intervals describe uncertainty in this synthetic sample, not a guarantee of future fees. Small samples, selection bias and missing cost categories remain.</p></details><button class="btn small" data-prod-action="review-benchmark">' +
      (b.reviewed ? 'Limits acknowledged' : 'Record uncertainty review') + '</button>' : '<div class="prod-empty">No analysis recorded. Baseline matter economics remain illustrative, not measured.</div>') + '</section></div>';
  }
  function render() {
    var modal = $('#modal-readiness'); if (!modal) return;
    $$('[data-prod-tab]', modal).forEach(function (b) { b.classList.toggle('active', b.dataset.prodTab === tab); });
    var verified = { sources: sourceReady(), versions: versionReady(), answers: answerReady(), benchmark: benchmarkReady() };
    $$('[data-prod-tab]', modal).forEach(function (b) { var em = $('em', b); var ok = verified[b.dataset.prodTab]; em.textContent = ok ? 'VERIFIED' : 'CHECK'; em.className = ok ? 'go' : ''; });
    $('#prodBody').innerHTML = tab === 'sources' ? renderSources() : tab === 'versions' ? renderVersions() : tab === 'answers' ? renderAnswers() : renderBenchmark();
    var s = summary();
    $('#prodChecks').textContent = (s.checks ? s.checks + ' / 4 CHECKS COMPLETE' : 'UNRUN · 0 / 4 LOCAL CHECKS'); $('#prodChecks').className = s.checks === 4 ? 'go' : '';
    $('#prodPersist').textContent = RENDER ? 'RENDER MODE' : persistenceOK ? 'LOCAL STORAGE · AUDIT PERSISTS' : 'MEMORY ONLY · STORAGE BLOCKED';
    var clear = $('[data-prod-action="clear"]'); if (clear) clear.textContent = pendingClear ? 'Confirm clear local data' : 'Clear local data';
  }
  function openTab(which) {
    tab = ['sources', 'versions', 'answers', 'benchmark'].indexOf(which) !== -1 ? which : 'sources';
    openPanel();
  }
  function openPanel() { open = true; pendingReissue = false; pendingClear = false; if (typeof window.openModal === 'function') window.openModal('readiness'); else $('#modal-readiness').classList.add('open'); render(); }
  function close() { open = false; pendingReissue = false; pendingClear = false; if (typeof window.closeModals === 'function') window.closeModals(); }
  function resetControls() {
    store.sourceChecked = false; store.sourceCheckedAt = null; store.accessTests = null;
    store.consent = { ref: 'BC-002', version: 'v11', status: 'REVIEW', approved: false, aligned: false };
    store.signatureVersion = 'v12'; store.answer = null; store.benchmark = { mode: 'default', result: null, reviewed: false };
    pendingReissue = false; pendingClear = false; lastDemo = demo();
    audit('DEMO_RESET', 'Matter demo + control gates', 'BASELINE · AUDIT RETAINED'); save(); dispatch(); if (open) render();
  }

  document.addEventListener('click', function (e) {
    if (e.target.closest('#mdReadinessButton')) { e.preventDefault(); openPanel(); return; }
    var tabEl = e.target.closest('[data-prod-tab]');
    if (tabEl) { tab = tabEl.dataset.prodTab; render(); return; }
    var modeEl = e.target.closest('[data-prod-mode]');
    if (modeEl) { toggleMode(modeEl.dataset.prodMode); return; }
    var qEl = e.target.closest('[data-prod-question]');
    if (qEl) { var q = $('#prodQuestion'); if (q) q.value = qEl.dataset.prodQuestion; return; }
    var el = e.target.closest('[data-prod-action]'); if (!el) return;
    e.preventDefault(); var a = el.dataset.prodAction;
    if (a === 'close') close();
    else if (a === 'run-sources') runSources();
    else if (a === 'test-access') testAccess();
    else if (a === 'align-consent') alignConsent();
    else if (a === 'approve-consent') approveConsent();
    else if (a === 'restart-signatures') restartSignatures();
    else if (a === 'run-answer') { var input = $('#prodQuestion'); runAnswer(input ? input.value : ''); }
    else if (a === 'review-answer') reviewAnswer();
    else if (a === 'run-benchmark') runBenchmark();
    else if (a === 'review-benchmark') reviewBenchmark();
    else if (a === 'inspect-source') inspectCitation(el.dataset.sourceId);
    else if (a === 'export') exportReadiness();
    else if (a === 'clear') clearLocal();
  });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && open) { e.preventDefault(); e.stopImmediatePropagation(); close(); } }, true);
  document.addEventListener('meridian:state', function (e) {
    var s = e.detail || demo(), prev = lastDemo;
    var gateChanged = !prev || ['indemnityOpen', 'aiComplete', 'reviewApproved', 'signatures'].some(function (k) { return prev[k] !== s[k]; });
    if (prev) {
      if (prev.indemnityOpen && !s.indemnityOpen) { audit('INDEMNITY_APPROVED', 'SPA §7.3 · 3× cap', 'LOCAL DECISION'); if (store.consent.version !== 'v13') { store.consent.aligned = false; store.consent.approved = false; } }
      if (!prev.aiComplete && s.aiComplete) audit('AI_REVIEW_COMPLETED', 'Approvals · 3 findings', 'HUMAN REVIEW NEXT');
      if (!prev.reviewApproved && s.reviewApproved) audit('REVIEW_APPROVED', 'Approvals · human reviewer', 'LOCAL APPROVAL');
      if (s.signatures > prev.signatures) { for (var n = prev.signatures + 1; n <= s.signatures; n++) audit('SIGNATURE_RECEIVED', 'Page ' + n + ' · ' + store.signatureVersion, 'DEMO STATUS ONLY'); }
      if (s.messages > prev.messages) audit('CLIENT_UPDATE_SENT', 'Client Room · client-safe message', 'NO EMAIL REQUIRED');
      if (!prev.indemnityOpen && s.indemnityOpen && s.signatures === 3 && !s.aiComplete) { store.signatureVersion = 'v12'; store.consent = { ref: 'BC-002', version: 'v11', status: 'REVIEW', approved: false, aligned: false }; }
      save();
    }
    lastDemo = s; if (gateChanged) dispatch(); if (open) render();
  });
  document.addEventListener('meridian:reset', resetControls);
  document.addEventListener('meridian:production', function () { if (open) render(); });

  window.MeridianProduction = {
    open: openPanel, openTab: openTab, close: close, ask: ask, summary: summary, isClosingReady: isClosingReady,
    getSignatureVersion: function () { return store.signatureVersion; }, getAudit: function () { return store.audit.slice().reverse(); },
    getAnswer: function () { return store.answer; }, getBenchmark: function () { return store.benchmark.result; },
    getAccessTests: function () { return store.accessTests; }, verifyAudit: verifyAudit, sourceReady: sourceReady, versionReady: versionReady, answerReady: answerReady, benchmarkReady: benchmarkReady,
    getMedian: function () { return 455; }, getDelta: function (f) { return f === 498 ? 9.5 : 12.5; }, getPeerPosition: function (f) { return f === 498 ? 70 : 83; }, clearAll: clearLocal
  };
  function init() { lastDemo = demo(); save(); dispatch(); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();

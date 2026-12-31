/* Meridian Matter Control — local, source-linked document prototype.
   All documents, names, policies and economics are illustrative. No backend or live AI call. */
(function () {
  'use strict';
  var $ = function (sel, root) { return (root || document).querySelector(sel); };
  var $$ = function (sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); };
  var icon = function (id) { return '<svg class="i"><use href="#i-' + id + '"/></svg>'; };
  var money = function (n) { return '$' + n + 'K'; };
  var selectedClause = '7.3';
  var answerClause = '7.3';
  var answerKey = '';
  var view = 'draft';
  var currentMaterial = null;
  var drawerStack = [];
  var disclosureTab = '2.4';
  var doc, drawer, scrim, answerText, answerKicker, find;

  function baseline() {
    return { indemnityOpen: true, aiComplete: false, signatures: 3, messages: 0, reviewApproved: false,
      forecast: 512, peerPosition: 83, progress: 42, pct: 89, sigLeft: 5, ready: false, green: false };
  }
  function state() {
    var api = window.MeridianDemo;
    return api && typeof api.getState === 'function' ? api.getState() : baseline();
  }
  function clause(c) { return CLAUSES[c] || CLAUSES['7.3']; }
  function isClient() { return view === 'client'; }

  var CLAUSES = {
    parties: {
      number: 'PREAMBLE', title: 'Parties to the Agreement', status: 'LINKED · SOURCE',
      summary: 'Northstar Robotics, the Purchasers and the Sellers are named in this preamble. Counterparty and ownership records live in Exhibits A and B.',
      head: 'SOURCE CONTEXT', issue: 'Confirm the Purchasers and Sellers against the cap table and the latest disclosure schedule. This is an illustrative prototype.',
      sourceTitle: 'SPA v12 · Preamble / Parties', sourceMeta: 'iManage Cloud · filed 09:41 ET · 6 sources linked',
      related: [['exhibit-a', 'Exhibit A · Purchasers', 'Party schedule'], ['exhibit-b', 'Exhibit B · Sellers', 'Ownership schedule'], ['company', 'Company profile', 'Cap table · charter']],
      chips: [['Who are the parties?', 'The Company is Northstar Robotics. The Purchasers and Sellers are named in Exhibits A and B. The Company name is not a substitute for the definitive party schedule.'], ['What can I inspect?', 'Use Exhibit A and Exhibit B to inspect the linked party and ownership records. No document content is copied out of the repository.']],
      question: 'The Company is Northstar Robotics. The Purchasers and Sellers are named in Exhibits A and B. Use the source links to inspect the definitive schedules.',
      primary: ['Open Exhibit A', 'material', 'exhibit-a'], secondary: ['Open Client Room', 'screen', '4']
    },
    '7.1': {
      number: '7.1', title: 'Survival', status: 'STANDARD · PLAYBOOK',
      summary: 'Representations and warranties survive Closing for 24 months. This is a standard survival provision; no partner decision is required for survival alone.',
      head: 'SOURCE CONTEXT', issue: 'The 24-month survival period matches the Series B playbook. Check the final execution version before closing.',
      sourceTitle: 'SPA v12 §7.1', sourceMeta: 'Clause 7.1 · Series B playbook · iManage Cloud',
      related: [['playbook', 'Series B playbook', 'Survival rule'], ['versions', 'Version history', 'v12 · v13 staged'], ['disclosure', 'Disclosure Schedule', 'Schedule references']],
      chips: [['What is the survival period?', 'SPA v12 §7.1 provides a 24-month survival period for the Company representations and warranties.'], ['Is this on the playbook?', 'The Series B playbook supports a 24-month survival period. The prototype does not independently verify enforceability.']],
      question: 'SPA v12 §7.1 provides a 24-month survival period. The Series B playbook rule is linked, but legal review remains necessary.',
      primary: ['Open playbook', 'material', 'playbook'], secondary: ['Open Approvals', 'screen', '3']
    },
    '7.2': {
      number: '7.2', title: 'General Indemnity', status: 'CROSS-REFERENCED',
      summary: 'The Company indemnifies Purchasers for losses arising from a breach. Data-breach liability is separately governed by the uncapped exception in §7.3.',
      head: 'CLAUSE DEPENDENCY', issue: 'The general indemnity is qualified by §7.3. Inspect the data-breach exception before assessing the overall exposure.',
      sourceTitle: 'SPA v12 §7.2', sourceMeta: 'Clause 7.2 · playbook §7.2 · disclosure schedule',
      related: [['playbook', 'Indemnity playbook', 'General indemnity rule'], ['disclosure', 'Disclosure Schedule', 'Underlying exceptions'], ['memo', 'Closing memo', 'Data-breach exposure']],
      chips: [['Where is the exception?', 'SPA v12 §7.3 is the data-breach exception to §7.2. It removes the fee cap and includes consequential damages in this illustrative draft.'], ['What does the playbook say?', 'The playbook supports a 3× fee cap for data-breach liability. The v12 exception is not aligned with that rule.']],
      question: 'The general indemnity is qualified by §7.3. The current data-breach exception removes the 3× fee cap; the playbook supports a partner decision.',
      primary: ['Inspect §7.3', 'clause', '7.3'], secondary: ['Open Approvals', 'screen', '3']
    },
    '7.3': {
      number: '7.3', title: 'Data Breach Indemnity', status: 'HIGH · PARTNER DECISION',
      summary: 'Uncapped data-breach liability and consequential damages. This differs from the Series B playbook and needs a partner decision.',
      head: 'WHY IT MATTERS', issue: 'Uncapped exposure, including lost profits and regulatory fines. A 3× fee cap is proposed for v13.',
      sourceTitle: 'SPA v12 §7.3', sourceMeta: 'iManage Cloud · filed 09:42:18 ET · 6 sources linked',
      related: [['playbook', 'Series B playbook', '3× fee-cap rule'], ['disclosure', 'Disclosure Schedule', '§2.4 · data security'], ['billing', 'Matter economics', 'Forecast · peer cohort']],
      chips: [['Why is this high risk?', 'SPA v12 §7.3 is uncapped and includes consequential damages. The Series B playbook supports a 3× fee cap. The difference is a named decision for the partner.'], ['Does v13 change the cap?', 'The proposed v13 cap is 3× annual fees and is pending approval. Approval records the decision; it does not silently rewrite the v12 body.'], ['What changed in the forecast?', 'The local prototype forecasts $512K at baseline and $498K after the indemnity decision. The peer position moves from P83 to P70. These are illustrative values.']],
      question: 'SPA v12 §7.3 removes the 3× fee cap and includes consequential damages. The playbook supports a 3× cap; the proposed v13 change is staged pending partner approval.',
      primary: ['Approve 3× cap', 'approve', ''], secondary: ['Open Approvals', 'screen', '3']
    },
    '7.4': {
      number: '7.4', title: 'Limitations', status: 'CROSS-REFERENCED',
      summary: 'Liability is generally limited to the Purchase Price. The data-breach exception in §7.3 expressly applies without regard to §7.4.',
      head: 'CLAUSE DEPENDENCY', issue: 'The exception overrides the general limitation for data breaches. Review the two provisions together, not in isolation.',
      sourceTitle: 'SPA v12 §7.4', sourceMeta: 'Clause 7.4 · §7.3 exception · matter economics',
      related: [['billing', 'Matter economics', 'Purchase-price context'], ['playbook', 'Liability playbook', 'Cap and exceptions'], ['versions', 'Version history', 'v12 · v13 staged']],
      chips: [['What does §7.4 limit?', 'SPA v12 §7.4 generally limits aggregate liability to the Purchase Price. Its limitation is expressly disapplied to the §7.3 data-breach exception.'], ['Is the forecast a verdict?', 'No. The local forecast is an illustrative cost signal, not a legal opinion or a client billing decision.']],
      question: 'The general limitation is subject to the §7.3 exception. The economics link is illustrative; the legal exposure requires counsel review.',
      primary: ['Review economics', 'modal', 'cost'], secondary: ['Open Approvals', 'screen', '3']
    },
    '9.1': {
      number: '9.1', title: 'Closing Conditions', status: 'OPEN · CLOSING',
      summary: 'Closing depends on board consent and required regulatory approval. The draft does not specify an outside date for that approval.',
      head: 'AI FLIGHT DECK · CLAUSE 9.1', issue: 'No long-stop date for regulatory approval. The closing memo and board consent are linked for review.',
      sourceTitle: 'SPA v12 §9.1', sourceMeta: 'Board consent · closing memo · docket · filed 09:42 ET',
      related: [['memo', 'Closing memo', 'Regulatory approval gap'], ['board', 'Board consent', 'Review · Elena Park'], ['docket', 'Docket · policy', 'Closing context']],
      chips: [['What is missing?', 'SPA v12 §9.1 does not specify a long-stop date for regulatory approval. The closing memo records the gap; this is not a determination of enforceability.'], ['Who owns the consent?', 'Elena Park owns the board consent review in the illustrative workflow. Complete the AI review before Approvals partner sign-off.']],
      question: 'SPA v12 §9.1 does not specify an outside date for regulatory approval. The closing memo records the gap; partner review remains required.',
      primary: ['Review closing memo', 'material', 'memo'], secondary: ['Open Approvals', 'screen', '3']
    },
    '10.2': {
      number: '10.2', title: 'Confidentiality', status: 'WALL ATLAS-07',
      summary: 'Agreement terms may be disclosed only to representatives with a need to know and an appropriate confidentiality undertaking.',
      head: 'ACCESS CONTROL', issue: 'Larkin LLP has document-level access, not folder access. The wall Atlas-07 and 14-day expiry apply.',
      sourceTitle: 'SPA v12 §10.2', sourceMeta: 'SPM wall Atlas-07 · client room · expiry 18 Dec',
      related: [['spm', 'SPM security wall', 'Atlas-07 · 14-day access'], ['clientroom', 'Client Room preview', 'Client-safe documents'], ['disclosure', 'Disclosure Schedule', 'Confidential material']],
      chips: [['Who can see this?', 'The prototype shows Larkin LLP with document-level access under wall Atlas-07, not folder-wide access. The access window is 14 days.'], ['What reaches the client?', 'The Client Room view is client-safe. Internal notes, playbook rules and privileged sources are not exposed there.']],
      question: 'SPA v12 §10.2 requires need-to-know access. The illustrative SPM wall Atlas-07 grants document-level access with a 14-day expiry; no folder-wide grant is shown.',
      primary: ['Open SPM wall', 'material', 'spm'], secondary: ['Open Client Room', 'screen', '4']
    },
    '11.1': {
      number: '11.1', title: 'Notices', status: 'LINKED · COMMUNICATIONS',
      summary: 'Notices are delivered to the principal executive office, with a copy to counsel. Purchaser notice addresses are in Exhibit A.',
      head: 'SOURCE CONTEXT', issue: 'Notice addresses and email acknowledgement requirements should be checked against the client thread and Exhibit A.',
      sourceTitle: 'SPA v12 §11.1', sourceMeta: 'Clause 11.1 · Outlook thread · Exhibit A',
      related: [['outlook', 'Client thread', 'Notice acknowledgement'], ['exhibit-a', 'Exhibit A · Purchasers', 'Notice addresses'], ['definitions', 'Defined terms', 'Notice definition']],
      chips: [['Is email sufficient?', 'SPA v12 §11.1 allows email if acknowledged. The client thread is linked as source context, not proof of delivery in this prototype.'], ['Where are the addresses?', 'The Purchaser notice addresses are listed in Exhibit A. Verify the final schedule before delivery.']],
      question: 'SPA v12 §11.1 requires delivery to the principal executive office with a copy to counsel. Email is sufficient if acknowledged; the final notice schedule is in Exhibit A.',
      primary: ['Open client thread', 'material', 'outlook'], secondary: ['Open Client Room', 'screen', '4']
    }
  };

  var tabs = ['01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17', '18'];
  function sheet(kicker, title, sub, body, note, dark) {
    return '<div class="md-sheet' + (dark ? ' md-sheet-dark' : '') + '"><div class="md-sheet-kicker">' + kicker + '</div><div class="md-sheet-title">' + title + '</div><div class="md-sheet-sub">' + sub + '</div>' + body + (note ? '<div class="md-sheet-paper-note">' + note + '</div>' : '') + '</div>';
  }
  function row(a, b, c, green) {
    return '<div class="md-sheet-row"><span>' + a + '</span><em>' + b + '</em><b class="' + (green ? 'is-green' : '') + '">' + c + '</b></div>';
  }
  function callout(t, green) { return '<div class="md-sheet-callout' + (green ? ' is-green' : '') + '">' + t + '</div>'; }
  function foot(note, buttons) { return '<span class="md-drawer-foot-note">' + note + '</span><div style="display:flex;gap:6px">' + buttons + '</div>'; }
  function button(label, action, target, primary) { return '<button class="btn ' + (primary ? 'primary ' : 'ghost ') + 'small" data-md-action="' + action + '"' + (target ? ' data-target="' + target + '"' : '') + '>' + icon(action === 'screen' ? 'external' : 'chev') + ' ' + label + '</button>'; }
  function clientButton() { return button('Open Client Room', 'screen', '4', true); }

  var MATERIALS = {
    disclosure: {
      title: 'Disclosure Schedule', kicker: 'RELATED MATERIAL / SCHEDULE', status: 'LINKED · ILLUSTRATIVE', icon: 'doc',
      meta: 'v9 · 18 tabs · filed 09:41 ET',
      build: function () {
        return sheet('DISCLOSURE SCHEDULE · PROJECT ATLAS', 'Disclosure Schedule v9', '18 tabs · ILLUSTRATIVE · iManage Cloud source of record',
          '<div class="md-sheet-tabs">' + tabs.map(function (n) { var v = ({'01': '1.2', '02': '2.4', '03': '3.1', '07': '7.5'})[n] || n; return '<button data-md-tab="' + v + '"' + (v === disclosureTab ? ' class="active"' : '') + '>TAB ' + n + '</button>'; }).join('') + '</div><div class="md-disclosure-content" id="mdDisclosureContent">' + disclosureBody() + '</div>',
          'Tabs 01–18 are illustrative navigation. Only the selected section is shown; no real client disclosure is represented.');
      },
      foot: function () { return foot('Source: iManage Cloud · v9', button('Inspect §7.3', 'clause', '7.3', true) + button('Version history', 'material', 'versions')); }
    },
    playbook: {
      title: 'Series B Playbook', kicker: 'INTERNAL MATERIAL / PLAYBOOK', status: 'INTERNAL RULE', icon: 'layers',
      meta: 'v6 · Clause library · updated Dec 12', build: function () {
        return sheet('HARLOW & FINCH LLP · CLAUSE LIBRARY', 'Series B playbook', 'Internal rule · illustrative · not client-facing',
          '<h4>DATA-BREACH LIABILITY</h4><div class="md-playbook-rule"><b>3×</b><span>Cap data-breach liability at three times<br>annual fees. Partner approval required<br>for any uncapped exception.</span></div><p>The current draft contains an uncapped exception including consequential damages. The playbook rule is a drafting guardrail, not a determination that the provision is unenforceable.</p>' + callout('SOURCE-BOUND FLAG<br>SPA v12 §7.3 differs from playbook §7.2.<br>Staged remedy: SPA v13, 3× fee cap.') + row('Rule source', 'Playbook §7.2', 'PARTNER DECISION') + row('Current draft', 'SPA v12 §7.3', 'UNCAPPED', false),
          'Internal work product. Removed from the Client Room and client-safe document view.');
      },
      foot: function () { return foot('Internal · need-to-know', button('Inspect §7.3', 'clause', '7.3', true) + button('Open Approvals', 'screen', '3')); }
    },
    board: {
      title: 'Board Consent', kicker: 'RELATED MATERIAL / APPROVAL', status: function (s) { return s.reviewApproved ? 'APPROVED' : 'REVIEW · ELENA PARK'; }, icon: 'check',
      meta: function (s) { return s.reviewApproved ? 'Approved · Elena Park · 09:42 ET' : s.aiComplete ? 'AI review complete · Elena sign-off pending' : 'Elena Park · review in progress'; },
      build: function (s) {
        return sheet('NORTHSTAR ROBOTICS · BOARD RECORD', 'Written consent of the Board', 'Draft consent · 7 resolutions · ILLUSTRATIVE',
          row('Series B issuance', 'Resolution 3', 'CONSENTED', true) + row('Appointment of directors', 'Resolution 4', 'CONSENTED', true) + row('Indemnity approval', 'Resolution 5', s.reviewApproved ? 'APPROVED' : 'PENDING', s.reviewApproved) + row('Chair signature', 'Elena Park', s.reviewApproved ? 'RECORDED' : 'AWAITING', s.reviewApproved) +
          (s.reviewApproved ? callout('Board consent approved in this local demo. No backend approval or signature was transmitted.', true) : callout('REVIEW NOTE<br>The draft consent refers to a 3× cap.<br>SPA v12 currently contains an uncapped exception.<br>Elena Park owns the consent review.')),
          'Approval status changes only in this browser session. Not legal authorization or an executed corporate record.');
      },
      foot: function () { return foot('Owner: Elena Park', button('Open Approvals', 'screen', '3', true) + button('Inspect §9.1', 'clause', '9.1')); }
    },
    signatures: {
      title: 'Signature Pages', kicker: 'RELATED MATERIAL / EXECUTION', status: function (s) { return s.sigLeft === 0 ? 'ALL RECEIVED' : 'WAITING ON CLIENT'; }, icon: 'upload',
      meta: function (s) { return s.signatures + ' of 8 uploaded · client-safe bundle'; },
      build: function (s) {
        var names = [['Northstar Robotics', 'Company · CEO'], ['Elena Park', 'Company · Chair'], ['David Kim', 'Company · CFO'], ['Amira Shah', 'Larkin LLP · Purchaser counsel'], ['Luis Ortega', 'Purchaser · Aurelis'], ['Priya Nair', 'Purchaser · Meridian Ventures'], ['Jon Bell', 'Seller · Founder'], ['Ruth Ames', 'Seller · Ames Trust']];
        return sheet('PROJECT ATLAS · SIGNING BUNDLE', 'Signature pages · 8 in total', s.signatures + ' uploaded · ' + s.sigLeft + ' outstanding · ILLUSTRATIVE',
          '<div class="md-sheet-table">' + names.map(function (n, i) { return row(n[0] + ' <span style="color:#8d7b62;font-size:7px;display:block">' + n[1] + '</span>', 'PAGE ' + (i + 1), i < s.signatures ? 'UPLOADED' : 'PENDING', i < s.signatures); }).join('') + '</div>' +
          callout(s.sigLeft === 0 ? 'All eight signature pages received in this local demo.<br>Client Room can now show GO when indemnity is approved.' : 'Next request: pages ' + (s.signatures + 1) + '–8.<br>Client counsel promised the remaining pages by 10:30 ET.'),
          'Uploaded files and counters are simulated. No file is transmitted and no executed agreement is created.');
      },
      foot: function (s) { return foot('Owner: Larkin LLP', s.sigLeft > 0 ? button('Upload next page', 'upload', '', true) : clientButton()); }
    },
    billing: {
      title: 'Matter Economics', kicker: 'RELATED MATERIAL / ECONOMICS', status: 'INTERNAL / CLIENT-SAFE SPLIT', icon: 'invoice',
      meta: function (s) { return money(s.forecast) + ' forecast · approved budget $480K'; }, build: function (s) {
        return sheet('PROJECT ATLAS · MATTER COHORT', 'Why the signal is ' + (s.green ? 'green' : 'amber'), '24 similar matters · New York · Series B · ILLUSTRATIVE',
          '<div class="md-sheet-table">' + row('Forecast at completion', 'THIS MATTER', money(s.forecast)) + row('Peer median', '24 MATTERS', '$455K') + row('Peer position', 'PERCENTILE', 'P' + s.peerPosition, s.green) + row('Approved budget', 'CLIENT-SAFE', '$480K') + row('Variance', s.green ? '+3.8%' : '+6.7%', s.green ? '+$18K' : '+$32K', s.green) + row('Scope driver', 'CLIENT-SAFE', s.green ? '+$14K' : '+$28K') + '</div>' +
          callout(s.green ? 'Indemnity decision removes $14K of scope exposure. Forecast $498K, below P75. No partner review required by the illustrative policy.' : 'P75–P90 policy band. Named driver: expanded reps and scope. Partner review required. The color prompts a decision; it is not a legal verdict.'),
          'The internal view shows margins and utilization. The client-safe view shows the approved budget and client-visible drivers only. No real financial data.');
      },
      foot: function () { return foot('Same forecast · different lens', button('Open economics', 'modal', 'cost', true) + clientButton()); }
    },
    spm: {
      title: 'SPM Security Wall', kicker: 'RELATED MATERIAL / NEED TO KNOW', status: 'WALL ATLAS-07', icon: 'lock', meta: '14-day access · document-level grant · expires 18 Dec',
      build: function () { return sheet('SECURED MATTER / ATLAS-07', 'Need-to-know wall', 'Client counsel: Larkin LLP · ILLUSTRATIVE',
          row('Larkin LLP', 'DOCUMENT LEVEL', 'ALLOWED', true) + row('Client counsel folder', 'FOLDER LEVEL', 'NO ACCESS') + row('Auditor', 'READ ONLY', 'LIMITED', true) + row('Access window', '14 DAYS', '18 DEC · 23:59 ET') + row('Client Room', 'CLIENT-SAFE', 'WALL APPLIES', true),
          '<p>SPA §7.3, §9.1 and §10.2 are linked to wall Atlas-07. The prototype shows document-level permissions, not folder-wide access. A need-to-know review is a separate decision.</p>' + callout('Access is not approval.<br>Access log records requests and actions.<br>No content is copied to an external service.'), 'Access grants, expiry and holds are simulated in this local prototype.', true);
      },
      foot: function () { return foot('Wall Atlas-07', clientButton() + button('Inspect §10.2', 'clause', '10.2')); }
    },
    versions: {
      title: 'Version History', kicker: 'RELATED MATERIAL / VERSIONS', status: function (s) { return s.indemnityOpen ? 'v13 · STAGED' : 'v13 · APPROVED · LOCAL'; }, icon: 'refresh', meta: function (s) { return s.indemnityOpen ? 'v12 current body · v13 proposed 3× cap' : 'v12 current body · v13 approved cap'; },
      build: function (s) { return sheet('SPA · IMMUTABLE VERSION REFERENCES', 'Version history', 'SPA v12 · current body · iManage Cloud',
          '<div class="md-sheet-table">' + row('v11 · executed draft', '09:12 ET', '3× CAP', true) + row('v12 · current draft', '09:41 ET', 'UNCAPPED', false) + row('v13 · proposed', '09:42 ET', s.indemnityOpen ? 'STAGED' : 'APPROVED', !s.indemnityOpen) + '</div><h4>V13 · PROPOSED AMENDMENT</h4><p>Data-breach liability shall be capped at three times annual fees. Consequential damages and the uncapped exception are removed.</p>' +
          callout(s.indemnityOpen ? 'The partner has not approved the 3× cap.<br>The v12 body remains unchanged.' : 'Approval recorded locally at 09:42 ET.<br>v12 remains the source body.<br>v13 stages the approved change; execution is not complete.', !s.indemnityOpen) +
          '<p class="md-sheet-mini">v11 → v12 → v13 are linked by version IDs. No document content is moved out of the repository.</p>', 'No silent rewriting: the inspector annotates the decision and stages the change in v13.');
      },
      foot: function () { return foot('Version ID 7f3a…c91e', button('Compare v11 → v12', 'view', 'redline', true) + button('Inspect §7.3', 'clause', '7.3')); }
    },
    definitions: {
      title: 'Defined Terms', kicker: 'RELATED MATERIAL / DEFINITIONS', status: 'LINKED · CLAUSE', icon: 'doc', meta: 'Data Breach · Notice · annual fees',
      build: function () { return sheet('SPA · DEFINED TERMS', 'Data Breach and Notice', 'Cross-referenced definitions · ILLUSTRATIVE',
          '<h4>DATA BREACH</h4><p>A confirmed unauthorized access to, or disclosure of, Company personal data that requires notification under applicable law or a binding customer obligation, including a 72-hour reporting requirement.</p><h4>NOTICE</h4><p>Written notice delivered under §11.1 to the named address, with a copy to counsel. Email is sufficient if acknowledged.</p>' + row('Definition scope', '§7.3 · §11.1', 'SOURCE LINKED') + callout('Definitions are illustrative and shortened.<br>They do not establish notification deadlines or liability.'), 'A real deployment would link to the exact defined-term record and resolve version conflicts.');
      },
      foot: function () { return foot('Source: SPA v12', button('Inspect §7.3', 'clause', '7.3', true) + button('Inspect §11.1', 'clause', '11.1')); }
    },
    memo: {
      title: 'Closing Memo', kicker: 'INTERNAL MATERIAL / WORK PRODUCT', status: 'INTERNAL · NOT CLIENT-SAFE', icon: 'doc', meta: 'Maya Chen · AI review plan · illustrative',
      build: function () { return sheet('HARLOW & FINCH LLP · INTERNAL MEMO', 'Closing memo · two open points', 'Maya Chen · 09:38 ET · ILLUSTRATIVE',
          '<h4>01 / DATA-BREACH INDEMNITY</h4><p>The current exception is uncapped and includes consequential damages. Playbook §7.2 supports a 3× fee cap. The 3× cap is staged in v13 and requires partner approval.</p><h4>02 / REGULATORY OUTSIDE DATE</h4><p>§9.1 does not specify an outside date for regulatory approval. The closing memo records the gap. No determination of enforceability is made here.</p>' + callout('HUMAN REVIEW REQUIRED<br>AI findings are drafting prompts, not legal conclusions.<br>Every delivery to the client requires a reviewer.'),
          'Privileged internal work product. Removed from the Client Room and client-safe document view.', true);
      },
      foot: function () { return foot('Owner: Maya Chen', button('Open Approvals', 'screen', '3', true) + button('Inspect §7.3', 'clause', '7.3')); }
    },
    docket: {
      title: 'D&O Policy · Docket', kicker: 'RELATED MATERIAL / DOCKET', status: 'SEPARATE COVERAGE', icon: 'shield', meta: 'Policy DNO-ATL-004 · illustrative record',
      build: function () { return sheet('MATTER DOCKET · NORTHSTAR', 'D&O policy record', 'DNO-ATL-004 · Redwood Specialty · ILLUSTRATIVE',
          row('Insured entity', 'NORTHSTAR ROBOTICS', 'D&O POLICY', true) + row('Limit of liability', 'AGGREGATE', '$10M') + row('Data-breach coverage', 'SEPARATE COVERAGE', 'REVIEW') + row('Policy source', 'DOCKET LINK', 'SOURCE ONLY') + '<p>This policy record is a separate source. It does not automatically satisfy or cap the SPA indemnity. Counsel must review the policy terms and any available coverage.</p>' + callout('Illustrative policy only.<br>No coverage determination or insurance advice.'),
          'Fictional policy and figures. No insurer is contacted and no coverage is represented as available.');
      },
      foot: function () { return foot('Docket · linked source', button('Review economics', 'modal', 'cost', true) + button('Inspect §7.3', 'clause', '7.3')); }
    },
    exhibit: {
      title: 'Exhibits A and B', kicker: 'RELATED MATERIAL / PARTY SCHEDULES', status: 'LINKED · SOURCE', icon: 'people', meta: 'Purchasers · Sellers · ownership schedules',
      build: function () { return sheet('SPA · EXHIBITS A / B', 'Party and ownership schedules', 'Illustrative · definitive schedules remain in iManage',
          '<h4>EXHIBIT A · PURCHASERS</h4>' + row('Aurelis Growth Fund', 'PURCHASER', 'SERIES B', true) + row('Meridian Ventures', 'PURCHASER', 'SERIES B', true) + '<h4>EXHIBIT B · SELLERS</h4>' + row('Jon Bell', 'SELLER', 'FOUNDER', true) + row('Ruth Ames', 'SELLER', 'AMES TRUST', true) + callout('The party names and share allocations are illustrative.<br>Do not use as a real ownership or closing schedule.'), 'Read-only source reference. No real cap table or transaction record is represented.');
      },
      foot: function () { return foot('Source: SPA v12', button('Inspect preamble', 'clause', 'parties', true) + button('Open Client Room', 'screen', '4')); }
    },
    company: {
      title: 'Company Profile', kicker: 'RELATED MATERIAL / ENTITY', status: 'SOURCE LINKED', icon: 'matter', meta: 'Northstar Robotics · Delaware corporation · illustrative',
      build: function () { return sheet('MATTER PROFILE · PROJECT ATLAS', 'Northstar Robotics, Inc.', 'Delaware corporation · Series B · ILLUSTRATIVE',
          row('Entity type', 'CORPORATION', 'DELAWARE', true) + row('Matter owner', 'HARLOW & FINCH LLP', 'PARTNER REVIEW') + row('Current document', 'SPA v12 (Current)', '42-PAGE SOURCE (EXCERPT 1–12)') + '<p>Northstar Robotics is the Company in the Agreement. Entity records, charter and cap table are linked source references; they are not copied into the prototype.</p>' + callout('Client-safe entity facts.<br>No privileged work product is included.'),
          'Company names and entity details are illustrative. No external entity database was queried.');
      },
      foot: function () { return foot('Profile · source only', button('Inspect preamble', 'clause', 'parties', true) + clientButton()); }
    },
    outlook: {
      title: 'Client Thread', kicker: 'RELATED MATERIAL / COMMUNICATIONS', status: 'LINKED · SOURCE', icon: 'inbox', meta: 'Outlook · Larkin LLP · filed 09:37 ET',
      build: function () { return sheet('CLIENT THREAD · LARKIN LLP', 'Signature pages and notice addresses', 'Filed to Project Atlas · ILLUSTRATIVE · read-only source',
          '<h4>FROM: AMIRA SHAH · LARKIN LLP · 09:31 ET</h4><p>We are collecting the remaining signature pages and will deliver them by 10:30 ET. Please confirm that email notice under §11.1 is sufficient for the Purchaser notices; our counsel will acknowledge receipt.</p><h4>REPLY · MAYA CHEN · 09:37 ET</h4><p>Understood. We are reviewing the final notice schedule in Exhibit A. Please upload the signature pages to the Client Room; no email attachments are needed.</p>' + callout('Source context only.<br>Email acknowledgement is not proof of delivery.<br>Verify addresses before closing.', true), 'The thread is illustrative. No actual Outlook mailbox was read or sent.');
      },
      foot: function () { return foot('Outlook · read-only source', button('Inspect §11.1', 'clause', '11.1', true) + clientButton()); }
    },
    clientroom: {
      title: 'Client Room Preview', kicker: 'RELATED MATERIAL / CLIENT-SAFE', status: 'CLIENT-SAFE · READ ONLY', icon: 'room', meta: function (s) { return s.progress + '/47 checklist · ' + s.sigLeft + ' signature pages outstanding'; },
      build: function (s) { return sheet('NORTHSTAR · CLIENT-SAFE PREVIEW', 'What the client can see', s.progress + '/47 checklist complete · ' + s.pct + '% ready · ILLUSTRATIVE',
          row('Approved budget', 'CLIENT-SAFE', '$480K') + row('Forecast at completion', 'CLIENT-SAFE', money(s.forecast)) + row('Client signal', 'BUDGET HEALTH', s.green ? 'ON PLAN' : 'WATCH', s.green) + row('Signature pages', 'CLIENT REQUEST', s.signatures + ' / 8', s.sigLeft === 0) + '<p>The Client Room includes client-visible status, requests, documents, messages and budget health. It excludes internal margins, partner utilization, write-offs, privileged notes and playbook rules.</p>' + callout('Same forecast. Client-safe lens.<br>No internal source notes are exposed.'), 'A local preview of the Client Room surface, not an external sharing or transmission.', true);
      },
      foot: function () { return foot('Client-safe view', clientButton() + button('Back to draft', 'view', 'draft')); }
    },
    decision: {
      title: 'Open Decisions', kicker: 'MATTER MATERIAL / DECISIONS', status: function (s) { return s.indemnityOpen ? '3 SHOWN · 1 OPEN' : '3 SHOWN · ALL RESOLVED'; }, icon: 'check', meta: 'Partner review · Elena Park · closing 18 Dec',
      build: function (s) { return sheet('PROJECT ATLAS · DECISION RECORD', 'Decisions and owners', 'Illustrative decision log · ILLUSTRATIVE',
          '<div class="md-sheet-table">' + row('01 / Approve 3× indemnity cap', 'YOU · 10:30 ET', s.indemnityOpen ? 'OPEN' : 'RESOLVED', !s.indemnityOpen) + row('02 / Finalize board consent', 'ELENA PARK · 12:00 ET', s.reviewApproved ? 'APPROVED' : s.aiComplete ? 'READY' : 'AI REVIEW', s.reviewApproved) + row('03 / Approve 14-day access for L. Park', 'SECURITY · 10:00 ET', 'WALL ATLAS-07', true) + '</div><p>The decision record links each decision to its owner, source and deadline. Approving the cap records the decision; the v12 body is annotated and v13 is staged, not silently rewritten.</p>' + callout(s.indemnityOpen ? 'One cost-related decision remains open.<br>Forecast $512K · P83 · WATCH.' : 'Indemnity decision resolved.<br>Forecast $498K · P70 · ' + (s.ready ? 'GO' : 'WATCH') + '.', !s.indemnityOpen), 'A local demonstration of decision state. No approval is transmitted to a backend.');
      },
      foot: function () { return foot('Decision owner: partner', button('Inspect §7.3', 'clause', '7.3', true) + button('Open Approvals', 'screen', '3')); }
    }
  };
  MATERIALS['exhibit-a'] = MATERIALS.exhibit;
  MATERIALS['exhibit-b'] = MATERIALS.exhibit;

  function disclosureBody() {
    var details = {
      '1.2': '<h4>1.2 · LITIGATION</h4><p>No material litigation is disclosed in this illustrative schedule. Counsel must verify the absence of proceedings and any threatened claims.</p>',
      '3.1': '<h4>3.1 · FINANCIAL STATEMENTS</h4><p>The illustrative financial statements show $2.4M revenue and a $620K net loss. These figures are not reconciled to a real company record.</p>',
      '7.5': '<h4>7.5 · MATERIAL CONTRACTS</h4><p>Three customer contracts include data-processing obligations. The prototype links them to §7.3 and §10.2 as source context, not as a legal coverage opinion.</p>'
    };
    return details[disclosureTab] || ('<h4>2.4 · DATA SECURITY</h4><p>The Company discloses a 2009–2011 security incident involving 18,400 customer records. Remediation documentation is incomplete in the illustrative schedule.</p>' + row('Disclosure reference', 'TAB 02 · §2.4', 'LINKED') + row('Remediation evidence', 'CLIENT-SAFE', 'REVIEW', false) + row('Linked clause', 'SPA §7.3', 'SOURCE') + callout('Illustrative disclosure only.<br>This does not establish a breach, liability or coverage.'));
  }

  function openMaterial(id, push) {
    var m = MATERIALS[id];
    if (!m) return;
    if (push !== false && currentMaterial) drawerStack.push(currentMaterial);
    currentMaterial = id;
    closeModals();
    renderDrawer();
    if (drawer) { drawer.classList.add('open'); drawer.setAttribute('aria-hidden', 'false'); }
    if (scrim) scrim.classList.add('open');
  }
  function closeDrawer() {
    if (drawer) { drawer.classList.remove('open'); drawer.setAttribute('aria-hidden', 'true'); }
    if (scrim) scrim.classList.remove('open');
    currentMaterial = null;
    drawerStack = [];
  }
  function drawerBack() {
    if (drawerStack.length) { currentMaterial = drawerStack.pop(); renderDrawer(); }
    else closeDrawer();
  }
  function renderDrawer() {
    var m = MATERIALS[currentMaterial];
    if (!m || !drawer) return;
    var s = state();
    $('#mdDrawerKicker').textContent = m.kicker;
    $('#mdDrawerTitle').textContent = m.title;
    $('#mdDrawerMeta').textContent = typeof m.meta === 'function' ? m.meta(s) : m.meta;
    var badge = $('#mdDrawerStatus');
    badge.textContent = typeof m.status === 'function' ? m.status(s) : m.status;
    badge.className = 'chip ' + (m.status === 'INTERNAL RULE' || m.status === 'INTERNAL · NOT CLIENT-SAFE' ? 'watch' : (s.sigLeft === 0 && currentMaterial === 'signatures') ? 'go' : (currentMaterial === 'board' && s.reviewApproved) || (currentMaterial === 'versions' && !s.indemnityOpen) ? 'go' : 'proof');
    $('#mdDrawerBody').innerHTML = m.build(s);
    $('#mdDrawerFoot').innerHTML = m.foot(s);
    $('.md-drawer-scroll').scrollTop = 0;
  }

  function renderClause() {
    var c = clause(selectedClause);
    var s = state();
    var client = isClient();
    $$('#screen-mission-control .md-clause').forEach(function (el) {
      var k = el.dataset.clause;
      el.classList.toggle('selected', k === selectedClause);
      el.classList.toggle('is-approved', k === '7.3' && !s.indemnityOpen);
    });
    $$('.md-outline-item').forEach(function (el) { el.classList.toggle('selected', el.dataset.clause === selectedClause); el.classList.toggle('is-approved', el.dataset.clause === '7.3' && !s.indemnityOpen); });
    var inspector = $('#mdInspector');
    if (!inspector) return;
    inspector.classList.toggle('is-approved', selectedClause === '7.3' && !s.indemnityOpen && !client);
    inspector.classList.toggle('is-client', client);
    $('#mdClauseNumber').textContent = c.number;
    $('#mdClauseTitle').textContent = c.title;
    var status = client ? 'CLIENT-SAFE · READ ONLY' : selectedClause === '7.3' && !s.indemnityOpen ? 'APPROVED · 3× CAP · LOCAL' : c.status;
    $('#mdClauseStatus').textContent = status;
    $('#mdClauseSummary').textContent = client ? 'Client-safe view of ' + c.title + '. Internal notes, playbook rules and privileged source notes are hidden.' : c.summary;
    $('#mdIssueHead').textContent = client ? 'CLIENT CONTEXT' : selectedClause === '7.3' && !s.indemnityOpen ? 'DECISION RECORDED' : c.head;
    $('#mdIssueText').textContent = client ? 'This view shows the Agreement terms and client-visible status only. It does not expose internal legal reasoning, margins or the internal decision log.' : selectedClause === '7.3' && !s.indemnityOpen ? 'Approved locally at 09:42 ET. The v12 text is unchanged; v13 stages the 3× fee cap. Forecast $498K, P70.' : c.issue;
    $('#mdSourceTitle').textContent = c.sourceTitle;
    $('#mdSourceMeta').textContent = c.sourceMeta;
    var related = client ? [['disclosure', 'Disclosure Schedule', 'Client-safe schedule'], ['versions', 'Version history', 'Source references'], ['clientroom', 'Client Room preview', 'Client-safe view']] : c.related;
    $('#mdRelatedList').innerHTML = related.map(function (r) {
      return '<button class="md-related-item" data-material="' + r[0] + '">' + icon(MATERIALS[r[0]].icon) + '<span><b>' + r[1] + '</b><em>' + r[2] + '</em></span>' + icon('chev') + '</button>';
    }).join('');
    var chips = client ? [['What is client-safe here?', 'Only client-visible terms and status are shown. Internal notes, playbook rules and privileged sources are removed.'], ['Where do I see status?', 'The Client Room carries the same approved budget, checklist and signing status. It does not expose internal margins.']] : c.chips;
    $('#mdAskChips').innerHTML = chips.map(function (a) { return '<button data-ask="' + a[0] + '">' + a[0] + '</button>'; }).join('');
    var primary = $('#mdPrimaryAction');
    var secondary = $('#mdSecondaryAction');
    var pa = c.primary;
    if (selectedClause === '7.3' && !s.indemnityOpen) pa = ['Review staged v13', 'material', 'versions'];
    if (client) { pa = ['Open Client Room', 'screen', '4']; secondary = $('#mdSecondaryAction'); $('#mdSecondaryAction').innerHTML = icon('arrow') + ' Back to draft'; $('#mdSecondaryAction').dataset.mdAction = 'view'; $('#mdSecondaryAction').dataset.target = 'draft'; } else { secondary.innerHTML = icon('spark') + ' ' + c.secondary[0]; secondary.dataset.mdAction = c.secondary[1]; secondary.dataset.target = c.secondary[2]; }
    primary.innerHTML = icon(selectedClause === '7.3' && !s.indemnityOpen && !client ? 'check' : 'chev') + ' ' + pa[0];
    primary.dataset.mdAction = pa[1]; primary.dataset.target = pa[2];
    primary.className = 'btn primary small md-primary-action' + (selectedClause === '7.3' && !s.indemnityOpen && !client ? ' is-approved' : '');
    var nextAnswerKey = selectedClause + '|' + (client ? 'client' : 'draft') + '|' + s.indemnityOpen + '|' + s.aiComplete + '|' + s.reviewApproved;
    if (nextAnswerKey !== answerKey) {
      answerKey = nextAnswerKey;
      var q = client ? chips[0][1] : selectedClause === '7.3' && !s.indemnityOpen ? 'Approved locally at 09:42 ET. SPA v12 remains the source body; v13 stages the 3× fee cap. The forecast moves to $498K and P70 in this illustrative prototype.' : c.question;
      answerText.textContent = q;
    }
    answerKicker.textContent = 'DEMO · SOURCE-BOUND' + (client ? ' · CLIENT-SAFE' : '');
    $('.md-source-state').textContent = client ? 'CLIENT-SAFE' : 'SOURCE LINKED';
    $('#mdReaderCrumb').textContent = 'SPA v12 · ' + (c.number === 'PREAMBLE' ? 'PREAMBLE' : 'CLAUSE ' + c.number);
  }

  function renderState() {
    if (!doc) return;
    var s = state();
    var capsule = $('#screen-mission-control .signal-capsule');
    if (capsule) { capsule.classList.toggle('is-green', s.green); capsule.classList.toggle('green', s.green); }
    var sigState = $('#screen-mission-control .sig-state');
    if (sigState) sigState.innerHTML = icon(s.green ? 'check' : 'watch') + (s.green ? ' GO' : ' WATCH');
    var sigValue = $('#screen-mission-control .sig-v');
    if (sigValue) sigValue.innerHTML = money(s.forecast) + ' <b>' + (s.green ? '+9.5%' : '+12.5%') + '</b>';
    var mark = $('#screen-mission-control .sig-spark .mark');
    if (mark) { var x = s.green ? '34.5' : '37.8'; mark.setAttribute('x1', x); mark.setAttribute('x2', x); }
    var chip = $('#mdCostChip');
    if (chip) { chip.className = 'chip ' + (s.green ? 'go' : 'watch'); chip.textContent = s.green ? 'COST CLEAR' : 'COST WATCH'; }
    var count = $('#mdDecisionCount');
    if (count) { count.textContent = s.indemnityOpen ? '3' : '2'; count.classList.toggle('is-done', !s.indemnityOpen); }
    $('#mdMetaDisclosure').textContent = 'v9 · 18 tabs';
    $('#mdMetaBoard').textContent = s.reviewApproved ? 'APPROVED · Elena Park' : s.aiComplete ? 'READY · Elena Park' : 'REVIEW · Elena Park';
    $('#mdMetaSignatures').textContent = s.signatures + ' of 8 uploaded';
    $('#mdMetaBilling').textContent = money(s.forecast) + ' forecast';
    var ai = $('#mdAiStatus');
    ai.textContent = s.aiComplete ? 'AI REVIEW · COMPLETE · 3 LOGGED' : 'AI REVIEW · 3 OPEN';
    ai.style.color = s.aiComplete ? 'var(--green)' : 'var(--amber)';
    var margin = $('#mdClauseMargin');
    if (margin) margin.textContent = s.indemnityOpen ? 'HIGH · PARTNER DECISION' : 'APPROVED · 3× CAP';
    var o = $('#mdOutline73');
    if (o) o.textContent = s.indemnityOpen ? 'HIGH' : 'DONE';
    var strip = $('#mdCostStrip');
    if (strip) {
      strip.classList.toggle('is-green', s.green);
      $('#mdCostValue').textContent = money(s.forecast);
      if (isClient()) { $('#mdCostLabel').textContent = 'CLIENT BUDGET · ' + (s.green ? 'ON PLAN' : 'WATCH'); $('#mdCostDelta').textContent = s.green ? '+$18K budget' : '+$32K budget'; $('#mdCostPeer').textContent = 'Approved $480K'; }
      else { $('#mdCostLabel').textContent = s.green ? 'FORECAST / ON PLAN' : 'FORECAST / P83'; $('#mdCostDelta').textContent = s.green ? '+9.5% median' : '+12.5% median'; $('#mdCostPeer').textContent = 'P' + s.peerPosition + ' · 24 peers'; }
    }
    renderClause();
    if (currentMaterial) renderDrawer();
  }

  function selectClause(c, scroll) {
    if (!CLAUSES[c]) return;
    selectedClause = c;
    answerClause = '';
    renderClause();
    if (scroll) {
      var el = document.getElementById('md-clause-' + c.replace('.', '-'));
      if (el) el.scrollIntoView({ block: 'center', behavior: 'smooth' });
    }
  }
  function setView(v) {
    if (['draft', 'redline', 'client'].indexOf(v) === -1) return;
    view = v;
    doc.dataset.view = v;
    $$('.md-view-tabs button').forEach(function (b) { b.classList.toggle('active', b.dataset.mdView === v); });
    answerClause = '';
    renderState();
    $('.md-scroll').scrollTop = 0;
  }
  function ask(q) {
    var c = clause(selectedClause);
    var client = isClient();
    var chips = client ? [['What is client-safe here?', 'Only client-visible terms and status are shown. Internal notes, playbook rules and privileged sources are removed.'], ['Where do I see status?', 'The Client Room carries the same approved budget, checklist and signing status. It does not expose internal margins.']] : c.chips;
    var match = chips.filter(function (a) { return a[0] === q; })[0];
    if (!match) return;
    answerText.textContent = match[1];
    answerKicker.textContent = 'DEMO · SOURCE-BOUND' + (client ? ' · CLIENT-SAFE' : '');
  }
  function upload(stay) {
    var api = window.MeridianDemo;
    if (api && typeof api.uploadSignature === 'function') api.uploadSignature(stay);
    else toast('Demo only · this build has no live upload');
  }
  function handleAction(action, target, el) {
    if (action === 'material') openMaterial(target);
    else if (action === 'clause') { closeDrawer(); selectClause(target, true); }
    else if (action === 'view') { closeDrawer(); setView(target); }
    else if (action === 'readiness') { closeDrawer(); if (window.MeridianProduction) window.MeridianProduction.open(); }
    else if (action === 'modal') { closeDrawer(); if (typeof window.openModal === 'function') window.openModal(target); }
    else if (action === 'screen') { closeDrawer(); if (typeof window.closeModals === 'function') window.closeModals(); if (typeof window.showScreen === 'function') window.showScreen(Number(target), false); if (target === '4') toast('Client Room · same shared state, client-safe lens'); if (target === '3') toast('Approvals · inspect AI plan, sources and findings'); }
    else if (action === 'approve') {
      var api = window.MeridianDemo;
      if (selectedClause !== '7.3') { toast('Select §7.3 to review the indemnity decision'); return; }
      if (api && typeof api.approveIndemnity === 'function') api.approveIndemnity();
      else toast('Demo only · indemnity decision is simulated');
    } else if (action === 'upload') upload(true);
    else if (action === 'tab') {
      if (MATERIALS[currentMaterial]) { disclosureTab = target; renderDrawer(); }
    } else if (action === 'back') drawerBack();
    else if (action === 'close') closeDrawer();
    else if (action === 'compare') { closeDrawer(); setView('redline'); }
  }
  function toast(t) { if (typeof window.showToast === 'function') window.showToast(t); }

  function filterOutline() {
    var q = (find.value || '').trim().toLowerCase();
    var visible = 0;
    $$('.md-outline-item').forEach(function (el) {
      var ok = !q || el.textContent.toLowerCase().indexOf(q) !== -1 || (el.dataset.clause || '').indexOf(q) !== -1;
      el.classList.toggle('hidden-by-search', !ok);
      if (ok) visible++;
    });
    var empty = $('#mdOutlineEmpty');
    if (!empty) { empty = document.createElement('div'); empty.id = 'mdOutlineEmpty'; empty.className = 'md-outline-empty'; empty.textContent = 'No matching clause. Try 7.3, breach or closing.'; $('#mdOutlineList').parentNode.insertBefore(empty, $('#mdOutlineList').nextSibling); }
    empty.classList.toggle('visible', q && !visible);
  }

  function init() {
    doc = $('#mdReader');
    drawer = $('#mdDrawer');
    scrim = $('#mdScrim');
    find = $('#mdFind');
    answerText = $('#mdAnswerText');
    answerKicker = $('#mdAnswerKicker');
    if (!doc || !drawer) return;
    $('#md-clause-parties').dataset.clause = 'parties';
    $('#mdDrawerBack').textContent = '‹ Back';
    $$('#screen-mission-control .md-clause').forEach(function (el) { if (!el.dataset.clause) el.dataset.clause = '7.3'; });
    document.addEventListener('click', function (e) {
      var frame = e.target.closest('#screen-mission-control');
      if (!frame) return;
      if (e.target.closest('#mdDrawerBack')) { drawerBack(); return; }
      if (e.target.closest('#mdDrawerClose')) { closeDrawer(); return; }
      if (e.target.closest('#mdScrim')) { closeDrawer(); return; }
      var actionEl = e.target.closest('[data-md-action]');
      if (actionEl && frame.contains(actionEl)) {
        e.preventDefault();
        var a = actionEl.dataset.mdAction;
        handleAction(a, actionEl.dataset.target || '', actionEl);
        return;
      }
      var tabEl = e.target.closest('[data-md-tab]');
      if (tabEl) { handleAction('tab', tabEl.dataset.mdTab, tabEl); return; }
      var askEl = e.target.closest('[data-ask]');
      if (askEl) { ask(askEl.dataset.ask); return; }
      var matEl = e.target.closest('[data-material]');
      if (matEl) { e.preventDefault(); openMaterial(matEl.dataset.material); return; }
      var refEl = e.target.closest('[data-clause]');
      if (refEl) { e.preventDefault(); selectClause(refEl.dataset.clause, true); return; }
      var viewEl = e.target.closest('[data-md-view]');
      if (viewEl) { e.preventDefault(); setView(viewEl.dataset.mdView); return; }
      var sec = e.target.closest('.md-clause');
      if (sec) { selectClause(sec.dataset.clause, true); return; }
      if (e.target.closest('.md-intro')) selectClause('parties', false);
    });
    if (find) {
      find.addEventListener('input', filterOutline);
      find.addEventListener('keydown', function (e) {
        if (e.key === 'Enter') {
          e.preventDefault(); e.stopPropagation();
          var first = $('.md-outline-item:not(.hidden-by-search)');
          if (first) { selectClause(first.dataset.clause, true); first.focus(); }
        } else if (e.key === 'Escape') {
          e.preventDefault(); e.stopPropagation(); find.value = ''; filterOutline(); find.blur();
        } else { e.stopPropagation(); }
      });
    }
    answerClause = '';
    document.addEventListener('meridian:state', function () { renderState(); });
    document.addEventListener('meridian:production', function () { renderState(); });
    renderState();
    filterOutline();
    setView('draft');
    window.MeridianDocument = { openMaterial: openMaterial, closeDrawer: closeDrawer, isDrawerOpen: function () { return !!(drawer && drawer.classList.contains('open')); }, selectClause: selectClause, setView: setView, getClause: function () { return selectedClause; }, getView: function () { return view; } };
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();

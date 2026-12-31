/* Meridian four-screen shared-state demo.
   Illustrative data only: every update below is local DOM state, not a backend call. */
(function () {
  'use strict';

  var RENDER = new URLSearchParams(location.search).has('render');
  var KEY = 'meridian.matter.v1';
  var INITIAL = { indemnityOpen: true, aiComplete: false, signatures: 3, messages: 0, reviewApproved: false };
  var demo = Object.assign({}, INITIAL);

  function $(sel, root) { return (root || document).querySelector(sel); }
  function $$(sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); }
  function text(sel, value) { var el = $(sel); if (el) el.textContent = value; }
  function html(sel, value) { var el = $(sel); if (el) el.innerHTML = value; }
  function icon(id) { return '<svg class="i"><use href="#i-' + id + '"/></svg>'; }
  function money(n) { return '$' + n + 'K'; }

  function forecast() { return demo.indemnityOpen ? 512 : 498; }
  function peerPosition() { return demo.indemnityOpen ? 83 : 70; }
  function budgetVariance() { return demo.indemnityOpen ? '+$32K · +6.7%' : '+$18K · +3.8%'; }
  function progress() { return 39 + demo.signatures; }
  function progressPct() { return Math.round((progress() / 47) * 100); }
  function signaturesLeft() { return 8 - demo.signatures; }
  function costIsGreen() { return !demo.indemnityOpen; }
  function matterIsReady() { return !demo.indemnityOpen && signaturesLeft() === 0 && demo.reviewApproved; }
  function controlsReady() { return !window.MeridianProduction || window.MeridianProduction.isClosingReady(); }

  function getRawState() {
    return { indemnityOpen: demo.indemnityOpen, aiComplete: demo.aiComplete, signatures: demo.signatures, messages: demo.messages, reviewApproved: demo.reviewApproved };
  }

  function getState() {
    return { indemnityOpen: demo.indemnityOpen, aiComplete: demo.aiComplete, signatures: demo.signatures, messages: demo.messages, reviewApproved: demo.reviewApproved, forecast: forecast(), peerPosition: peerPosition(), progress: progress(), pct: progressPct(), sigLeft: signaturesLeft(), ready: matterIsReady() && controlsReady(), green: costIsGreen(), signatureVersion: window.MeridianProduction ? window.MeridianProduction.getSignatureVersion() : 'v12' };
  }

  function render() {
    var sigLeft = signaturesLeft();
    var done = progress();
    var pct = progressPct();
    var green = costIsGreen();
    var ready = matterIsReady() && controlsReady();

    /* ---------------------------------------------------------- Command */
    var todayLine = $$('.command-header .sub')[1];
    if (todayLine) todayLine.textContent = 'TODAY: ' + (demo.indemnityOpen ? 'Three' : 'Two') + ' decisions before 11:00. Thirty-five matters on track. A four-week read-only pilot is available on synthetic data.';

    var queueState = (demo.indemnityOpen && demo.signatures === 3) || (matterIsReady() && !ready) ? 'HOLD' : (ready ? 'GO' : 'WATCH');
    var qchip = $('.queue-title .chip');
    if (qchip) {
      qchip.className = 'chip ' + (queueState === 'GO' ? 'go' : queueState === 'HOLD' ? 'hold' : 'watch');
      qchip.innerHTML = icon(queueState === 'GO' ? 'check' : queueState === 'HOLD' ? 'pause' : 'watch') + ' ' + queueState;
    }
    var qicon = $('.queue-icon');
    if (qicon) qicon.innerHTML = icon(queueState === 'GO' ? 'check' : queueState === 'HOLD' ? 'pause' : 'watch');
    var qnote = $('.queue-note');
    if (qnote) {
      var prefix = demo.indemnityOpen ? 'Indemnity decision open. ' : 'Indemnity cap approved. ';
      qnote.textContent = prefix + (sigLeft === 0
        ? 'All signature pages received; client counsel confirmed at 10:30 ET.'
        : sigLeft + ' signature pages are outstanding. Client counsel promised them by 10:30 ET.');
    }
    var matterChip = $('.matter-row .chip');
    if (matterChip) {
      matterChip.className = 'chip ' + (queueState === 'GO' ? 'go' : queueState === 'HOLD' ? 'hold' : 'watch');
      matterChip.innerHTML = icon(queueState === 'GO' ? 'check' : queueState === 'HOLD' ? 'pause' : 'watch') + ' ' + queueState;
    }
    $$('.nav-item').forEach(function (item) {
      if (item.textContent.indexOf('Approvals') !== -1) {
        var count = $('.nav-count', item);
        if (count) count.textContent = demo.indemnityOpen ? '3' : '2';
      }
    });

    /* ---------------------------------------------- Document workspace sync */
    /* document.js owns screen 2. demo.js publishes computed state only. */
    document.dispatchEvent(new CustomEvent('meridian:state', { detail: getState() }));

    var costModal = $('#modal-cost');
    if (costModal) {
      text('#modal-cost .modal-title', green ? 'Why did this matter turn green?' : 'Why is this matter amber?');
      var stats = $$('#modal-cost .modal-stat');
      if (stats[0]) stats[0].innerHTML = '<span>FORECAST AT COMPLETION</span><b>' + money(forecast()) + '</b><small>' + (green ? '+9.5%' : '+12.5%') + ' vs median $455K</small>';
      if (stats[1]) stats[1].innerHTML = '<span>POSITION</span><b>P' + peerPosition() + '</b><small>24 similar matters · New York · Series B</small>';
      if (stats[2]) stats[2].innerHTML = '<span>POLICY</span><b class="' + (green ? 'green' : 'amber') + '">' + (green ? 'ON PLAN' : 'WATCH') + '</b><small>' + (green ? 'At or below P75 · no partner review' : 'P75–P90 · named driver · partner review') + '</small>';
      var costBars = $$('#modal-cost .modal-bar');
      if (costBars[1]) costBars[1].innerHTML = '<span>Scope: expanded reps</span><div><i class="pos" style="width:' + (green ? '28' : '55') + '%"></i></div><b>' + (green ? '+$14K' : '+$28K') + '</b>';
      text('#modal-cost .modal-note', green
        ? 'The indemnity decision removed $14K of scope exposure. The forecast moved below P75; the client-safe view shows the same budget and the same drivers.'
        : 'The color is a prompt for a decision, not a verdict on the matter. The client-safe view shows the approved budget and the drivers the client is entitled to see.');
    }

    /* -------------------------------------------------------- Approvals */
    var aiLabel = $('.review-panel .panel-head .label');
    var aiChip = $('.review-panel .panel-head .chip');
    if (aiLabel) aiLabel.innerHTML = 'AI review <span class="' + (demo.aiComplete ? 'green' : 'amber') + '">/ ' + (demo.aiComplete ? '0 OPEN' : '3 OPEN') + '</span>';
    if (aiChip) {
      aiChip.className = 'chip go';
      aiChip.innerHTML = icon('check') + ' ' + (demo.aiComplete ? 'REVIEW COMPLETE' : 'PLAN APPROVED');
    }
    var aiPlan = $('.ai-plan-line');
    if (aiPlan) aiPlan.innerHTML = '<b>42 pages</b> · 6 sources · 3 findings · ' + (demo.aiComplete ? 'ready for partner approval' : 'human review required');
    var approve = $('#fdApprove') || $('.deck-actions .btn.primary');
    if (approve) {
      approve.classList.toggle('is-disabled', !demo.aiComplete);
      approve.setAttribute('data-gated', demo.aiComplete ? 'false' : 'true');
      approve.setAttribute('title', demo.aiComplete ? '' : 'Complete the AI review first');
      approve.innerHTML = icon('check') + ' ' + (demo.reviewApproved ? 'Review approved' : 'Approve review');
    }
    var aiModal = $('#modal-ai');
    if (aiModal) {
      var planRows = $$('#modal-ai .modal-plan > div');
      if (planRows[3]) planRows[3].innerHTML = '<b>04</b><span>Draft summary and citations</span><em class="' + (demo.aiComplete ? 'done' : '') + '">' + (demo.aiComplete ? 'complete' : 'in progress') + '</em>';
      var aiPrimary = $('#modal-ai .modal-actions .primary');
      if (aiPrimary) {
        aiPrimary.textContent = demo.aiComplete ? 'Review complete' : 'Approve plan';
        aiPrimary.setAttribute('data-toast', demo.aiComplete ? 'Review complete · 3 findings logged · partner approval unlocked' : 'AI plan approved · run will stop at human review');
      }
    }

    /* -------------------------------------------------------- Client Room */
    var heroSub = $('.client-hero .sub');
    if (heroSub) heroSub.textContent = done + ' of 47 checklist items complete. ' + (sigLeft === 0
      ? (demo.indemnityOpen ? 'All signature pages received; one indemnity decision remains.' : 'All signature pages received.')
      : sigLeft + ' signature pages still outstanding.') + (!ready && matterIsReady() ? ' Production controls: ' + (window.MeridianProduction ? window.MeridianProduction.summary().checks : 0) + ' of 4 verified.' : '');
    var heroChip = $('.client-hero .chip');
    if (heroChip) {
      heroChip.className = 'chip ' + (ready ? 'go' : 'hold');
      heroChip.innerHTML = icon(ready ? 'check' : 'pause') + ' ' + (ready ? 'GO' : 'HOLD');
    }
    var progressLine = $('.progress-line span');
    if (progressLine) progressLine.style.width = pct + '%';
    var progressMeta = $$('.progress-meta span');
    if (progressMeta[0]) progressMeta[0].textContent = done + ' / 47 COMPLETE';
    if (progressMeta[1]) progressMeta[1].textContent = pct + '% · UPDATED 09:38 ET';

    var sigRow = $$('.bundle-row')[2];
    if (sigRow) {
      var sigName = $('.bundle-name', sigRow);
      var sigMeta = $('.bundle-meta', sigRow);
      var sigStatus = $('.bundle-status', sigRow);
      if (sigName) sigName.textContent = 'Signature pages · ' + sigLeft + ' outstanding';
      if (sigMeta) sigMeta.textContent = 'PDF · ' + demo.signatures + ' OF 8 UPLOADED · 09:38 ET · LARKIN';
      if (sigStatus) {
        sigStatus.className = 'bundle-status ' + (sigLeft === 0 ? 'go' : 'hold');
        sigStatus.textContent = sigLeft === 0 ? 'READY' : 'WAITING';
      }
    }

    var budget = $('.dock-proof');
    if (budget) budget.classList.toggle('is-green', green);
    var budgetLabel = $('.dock-proof .label');
    if (budgetLabel) budgetLabel.innerHTML = 'Client budget health <span class="' + (green ? 'green' : 'amber') + '">/ ' + (green ? 'ON PLAN' : 'WATCH') + '</span>';
    text('.dock-proof .proof-big', money(forecast()));
    var facts = $$('.dock-proof .proof-fact b');
    if (facts[0]) facts[0].textContent = budgetVariance();
    if (facts[1]) facts[1].textContent = 'P' + peerPosition() + ' · 24 MATTERS';

    var budgetModal = $('#modal-budget');
    if (budgetModal) {
      var bstats = $$('#modal-budget .modal-stat');
      if (bstats[0]) bstats[0].innerHTML = '<span>FORECAST AT COMPLETION</span><b>' + money(forecast()) + '</b><small>Approved budget $480K</small>';
      if (bstats[1]) bstats[1].innerHTML = '<span>VS APPROVED BUDGET</span><b class="' + (green ? 'green' : 'amber') + '">' + (green ? '+3.8%' : '+6.7%') + '</b><small>' + (green ? '+$18K' : '+$32K') + '</small>';
      if (bstats[2]) bstats[2].innerHTML = '<span>CLIENT SIGNAL</span><b class="' + (green ? 'green' : 'amber') + '">' + (green ? 'ON PLAN' : 'WATCH') + '</b><small>P' + peerPosition() + ' · 24 peers</small>';
    }

    var nextEm = $('.client-next .cn-row em');
    var nextSpan = $('.client-next .cn-row span');
    if (nextEm && nextSpan) {
      if (sigLeft === 0) {
        nextSpan.textContent = 'All signature pages received';
        nextEm.textContent = 'DONE';
        nextEm.className = 'done';
      } else {
        nextSpan.textContent = 'Upload signature pages ' + (demo.signatures + 1) + '–8';
        nextEm.textContent = 'LARKIN · DUE 10:30 ET';
        nextEm.className = '';
      }
    }
    var waiting = $('.dock-waiting .txt');
    if (waiting) waiting.innerHTML = sigLeft === 0
      ? '<b>All signature pages received</b> · owner: Larkin LLP'
      : '<b>Waiting on client counsel</b> for ' + sigLeft + ' signature pages · owner: Larkin LLP';

    persist();

    /* ------------------------------------------------------- Demo panel */
    text('#dpState', green ? 'GO' : 'WATCH');
    text('#dpForecast', money(forecast()));
    text('#dpPosition', 'P' + peerPosition());
    var note = $('#dpNote');
    if (note) {
      if (demo.indemnityOpen) note.innerHTML = '<b>Next:</b> approve the indemnity decision to move the cost signal from amber to green.';
      else if (!demo.aiComplete) note.innerHTML = '<b>Cost signal is green.</b> Complete the AI review to unlock partner approval.';
      else if (sigLeft > 0) note.innerHTML = '<b>Review complete.</b> Upload signature pages to move the client checklist.';
      else if (!ready) note.innerHTML = '<b>Core decisions complete; production controls block GO.</b> Open Readiness in Active Draft for sources, consent, answer and uncertainty checks.';
      else note.innerHTML = '<b>All four screens aligned.</b> Core decisions and four local readiness checks are complete.';
    }
  }

  function toast(message) {
    if (typeof window.showToast === 'function') window.showToast(message);
  }

  function go(n) {
    if (typeof window.showScreen === 'function') window.showScreen(n, false);
  }

  function addReceipt(what, who) {
    var list = $('.receipt-list');
    if (!list) return;
    var row = document.createElement('div');
    row.className = 'receipt demo-receipt';
    row.innerHTML = '<div class="t">09:4' + Math.min(9, demo.signatures) + '</div><div><div class="what">' + what + '</div><div class="who">' + who + '</div></div><div class="proof">' + icon('chain') + '</div>';
    list.insertBefore(row, list.firstChild);
  }

  function approveIndemnity() {
    if (!demo.indemnityOpen) { toast('Indemnity cap is already approved · forecast $498K'); return; }
    demo.indemnityOpen = false;
    render();
    go(2);
    toast('Indemnity cap approved · forecast $498K · signal green · P70');
  }

  function completeAiReview() {
    if (demo.aiComplete) { toast('AI review is already complete · 3 findings logged'); return; }
    demo.aiComplete = true;
    render();
    go(3);
    toast('AI review complete · 3 findings logged · partner approval unlocked');
  }

  function uploadSignature(stay) {
    if (demo.signatures >= 8) { toast('All 8 signature pages are already uploaded'); return; }
    demo.signatures += 1;
    render();
    if (!stay) go(4);
    addReceipt('<b>Larkin LLP</b> uploaded signature page ' + demo.signatures + ' of 8', 'EXTERNAL · WATERMARKED');
    toast('Signature page ' + demo.signatures + ' of 8 uploaded · checklist ' + progress() + '/47 · ' + progressPct() + '%');
  }

  function sendClientUpdate(stay) {
    demo.messages += 1;
    var msg = document.createElement('div');
    msg.className = 'client-message demo-client-message';
    var body = demo.indemnityOpen
      ? 'Update: we are tracking the remaining signature pages against the 10:30 ET deadline. The indemnity cap decision is still open on our side; we will confirm as soon as it is resolved.'
      : 'Update: the indemnity cap is approved. The forecast is now $498K (+9.5% vs median, P70), and the signing checklist is ' + progress() + '/47 complete. We are tracking the remaining signature pages against the 10:30 ET deadline.';
    msg.innerHTML = '<div class="msg-head"><span><b>Maya Chen</b> · 09:42 ET</span><span>COUNSEL UPDATE</span></div><div class="msg-body">' + body + '</div>';
    var existing = $('.client-message');
    if (existing && existing.parentNode) existing.parentNode.insertBefore(msg, existing.nextSibling);
    addReceipt('<b>Maya Chen</b> posted a client-safe update', 'INTERNAL · CLIENT ROOM');
    render();
    if (!stay) go(4);
    toast('Client update sent · no email required · access log updated');
  }

  function resetDemo() {
    if (!RENDER) document.dispatchEvent(new CustomEvent('meridian:reset'));
    demo = Object.assign({}, INITIAL);
    $$('.demo-client-message').forEach(function (el) { el.remove(); });
    $$('.receipt-list .demo-receipt').forEach(function (el) { el.remove(); });
    render();
    if (window.MeridianDocument) {
      window.MeridianDocument.closeDrawer();
      window.MeridianDocument.setView('draft');
      window.MeridianDocument.selectClause('7.3', false);
      var find = document.getElementById('mdFind');
      if (find) { find.value = ''; find.dispatchEvent(new Event('input', { bubbles: true })); }
    }
    go(1);
    toast('Demo reset · $512K forecast · WATCH · 3 of 8 signatures');
  }

  window.MeridianDemo = { getState: getState, getRawState: getRawState, approveIndemnity: approveIndemnity, completeAiReview: completeAiReview, uploadSignature: uploadSignature, sendClientUpdate: sendClientUpdate, resetDemo: resetDemo, go: go, replaceSignatures: replaceSignatures };

  document.addEventListener('meridian:production', function () { if (!RENDER) render(); });

  function persist() {
    if (RENDER) return;
    try {
      localStorage.setItem(KEY, JSON.stringify({ schema: 1, demo: demo, messages: $$('.demo-client-message').map(function (m) { return m.innerHTML; }), receipts: $$('.receipt-list .demo-receipt').map(function (m) { return m.innerHTML; }) }));
    } catch (e) {}
  }

  function restore() {
    if (RENDER) return;
    try {
      var saved = JSON.parse(localStorage.getItem(KEY));
      if (!saved || saved.schema !== 1) return;
      Object.keys(INITIAL).forEach(function (k) { if (Number.isInteger(saved.demo[k])) demo[k] = Math.max(0, saved.demo[k]); });
      demo.indemnityOpen = saved.demo.indemnityOpen === true;
      demo.aiComplete = saved.demo.aiComplete === true;
      demo.reviewApproved = saved.demo.reviewApproved === true;
      (saved.receipts || []).slice().reverse().forEach(function (h) { var row = document.createElement('div'); row.className = 'receipt demo-receipt'; row.innerHTML = h; $('.receipt-list').appendChild(row); });
      (saved.messages || []).slice().reverse().forEach(function (h) { var msg = document.createElement('div'); msg.className = 'client-message demo-client-message'; msg.innerHTML = h; var first = $('.client-message'); if (first) first.parentNode.insertBefore(msg, first.nextSibling); });
    } catch (e) {}
  }

  function replaceSignatures(n) { demo.signatures = Math.max(0, Math.min(8, Number(n) || 0)); render(); }

  function init() {
    if (document.body.classList.contains('render')) return;
    restore();
    var toggle = $('#demoToggle');
    var panel = $('#demoPanel');
    var footerRight = $('.fn-right');
    if (footerRight && toggle && toggle.parentNode !== footerRight) {
      footerRight.insertBefore(toggle, footerRight.firstChild);
    }
    if (toggle && panel) {
      toggle.addEventListener('click', function () {
        panel.classList.toggle('open');
        toggle.classList.toggle('is-live', panel.classList.contains('open'));
      });
    }
    var close = $('#demoClose');
    if (close && panel) close.addEventListener('click', function () { panel.classList.remove('open'); if (toggle) toggle.classList.remove('is-live'); });

    $$('#demoPanel [data-demo]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        var action = btn.getAttribute('data-demo');
        if (action === 'indemnity') approveIndemnity();
        else if (action === 'ai') completeAiReview();
        else if (action === 'signature') uploadSignature();
        else if (action === 'message') sendClientUpdate();
        else if (action === 'reset') resetDemo();
        if (panel) panel.classList.remove('open');
        if (toggle) toggle.classList.remove('is-live');
      });
    });

    var approve = $('#fdApprove') || $('.deck-actions .btn.primary');
    if (approve) {
      approve.addEventListener('click', function (event) {
        if (!demo.aiComplete) {
          event.preventDefault();
          event.stopImmediatePropagation();
          toast('AI review still running · 3 of 4 steps complete · complete the review first');
          return;
        }
        demo.reviewApproved = true;
        render();
      }, true);
    }

    render();
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();

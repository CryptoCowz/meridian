/* Evidence browsing and firm-governed local AI configuration. No backend or provider calls. */
(function () {
  'use strict';
  var DATA = window.MeridianPublicCases;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  function esc(v) { var e = document.createElement('div'); e.textContent = String(v); return e.innerHTML; }
  var RENDER = document.body.classList.contains('render') || new URLSearchParams(location.search).has('render');
  var state = {case: DATA.cases[0], query:'', court:'', type:'', provider:'OpenAI Enterprise', saved:false, version:0, draft:'', approval:null, currentPair:null};
  $$('[data-clone-rail]').forEach(function (rail) {
    rail.innerHTML = document.getElementById('commandRail').innerHTML;
    $$('.nav-item', rail).forEach(function (b) { b.removeAttribute('aria-current'); b.classList.remove('active'); });
  });
  $('#researchGuideList').innerHTML = DATA.guides.map(function(g) {
    return '<div><b>'+esc(g.title)+'</b><span>'+esc(g.date)+'</span><p style="font-size:12px">'+esc(g.note)+'</p><a class="source-link" href="'+esc(g.url)+'" target="_blank" rel="noopener noreferrer">Read public guidance ↗</a></div>';
  }).join('');
  function renderLibrary() {
    var q=state.query.toLowerCase();
    var rows=DATA.cases.filter(function(c) {
      return (state.court ? c.jurisdiction===state.court : true) && (state.type ? c.type===state.type : true) && (!q || (c.name+' '+c.court+' '+c.tags.join(' ')).toLowerCase().includes(q));
    });
    $('#caseCount').textContent = rows.length + ' PUBLIC RECORDS / '+DATA.cases.length+' TOTAL';
    $('#caseLibrary').innerHTML = rows.length ? rows.map(function(c) {
      return '<button type="button" class="case-card'+(c.id===state.case.id?' selected':'')+'" data-extension-action="select-case" data-case-id="'+esc(c.id)+'" aria-pressed="'+(c.id===state.case.id)+'"><div class="case-card-top"><h3>'+esc(c.name)+'</h3><span class="chip">'+esc(c.type)+'</span></div><div class="case-court">'+esc(c.court)+' · '+esc(c.docket)+' · DECIDED '+esc(c.decided)+'</div><p>'+esc(c.summary)+'</p><div class="case-tags">'+c.tags.map(function(t){return '<span class="case-tag">'+esc(t)+'</span>';}).join('')+'</div></button>';
    }).join('') : '<div class="research-empty" role="status">No cases match these filters. <button type="button" class="btn ghost" data-extension-action="reset-cases">Clear filters</button></div>';
    if (!rows.length) $('#caseReader').innerHTML='<div class="label">RESEARCH READER</div><h2>No matching public record</h2><p>Try a broader search. Public-case filters do not change the Atlas client matter.</p>';
    else if (!rows.some(function(c){return c.id===state.case.id;})) selectCase(rows[0].id);
  }
  function selectCase(id) {
    var c=DATA.cases.find(function(x){return x.id===id;}); if(!c)return;
    state.case=c;
    $('#caseReader').innerHTML='<div class="label">PUBLIC OPINION / '+esc(c.type)+'</div><h2>'+esc(c.name)+'</h2><div class="reader-meta">'+esc(c.court)+'<br>'+esc(c.docket)+' · Decided '+esc(c.decided)+'<br>Public record · not a client matter</div><h3>Verified scenario</h3><p>'+esc(c.finding)+'</p><blockquote>“'+esc(c.excerpt)+'”</blockquote><div class="reader-meta">Source locator: '+esc(c.locator)+'</div><h3>What Meridian should preserve</h3><p>'+esc(c.practice)+'</p><div class="research-boundary">'+esc(c.workspace_lesson)+'</div><a class="source-link" href="'+esc(c.url)+'" target="_blank" rel="noopener noreferrer">Open official public source ↗</a><button type="button" class="btn ghost" data-extension-action="research-sources">Inspect public source policy</button><button type="button" class="btn" data-extension-action="research-study">Prepare local research preview →</button>';
    renderLibrary();
  }
  function syncRails(screen) {
    $$('.rail').forEach(function(rail){
      $$('.nav-item[data-nav]',rail).forEach(function(item){
        var selected=screen===2?['documents','approvals','sources','access','economics','security'].includes(item.dataset.nav):screen===4?['clients','client-rooms'].includes(item.dataset.nav):screen===5?item.dataset.nav==='evidence':screen===6?item.dataset.nav==='ai-controls':['command','matters','work-inbox','deadlines'].includes(item.dataset.nav);
        item.classList.toggle('active',selected);
        if(selected)item.setAttribute('aria-current','page');else item.removeAttribute('aria-current');
      });
    });
  }
  document.addEventListener('meridian:screenchange',function(e){syncRails(e.detail.screen);renderPolicy();});
  function openAI() {
    showScreen(5,true);
    window.MeridianNavigation.navigate('ai-controls');
    $('#aiPrompt').value = 'Using the '+state.case.name+' public record, identify one evidence or human-review safeguard Meridian should demonstrate. Do not produce a legal conclusion.';
    $('#aiPrompt').focus();
  }
  function renderPolicy() {
    var consent=$('#consentCheck').checked, review=$('#reviewerCheck').checked;
    var ready=state.saved && consent && review && state.draft===$('#firmRules').value;
    $('#policyProvider').textContent=state.provider.toUpperCase();
    $('#policyVersion').textContent=state.saved?'demo v'+state.version+(ready?' / active':' / stale'):'draft / unsaved';
    var box=$('#policyStatus');box.classList.toggle('ready',ready);
    box.innerHTML='<span>'+(!state.saved?'POLICY DRAFT':ready?'DEMO POLICY ACTIVE':'CHANGES REQUIRE APPROVAL')+'</span><strong>'+(ready?'READY FOR LOCAL PREVIEW':'CONSENT + ADMIN APPROVAL NEEDED')+'</strong>';
    $('#aiRun').disabled=!ready;
    if (state.approval && (!ready || state.approval.policy!==$('#firmRules').value || state.approval.consent!==consent || state.approval.review!==review || state.approval.provider!==state.provider || state.approval.task!==$('#aiTask').value || state.approval.model!==$('#aiModel').value)) {
      state.approval.stale=true;
      var approval=$('#aiApproval');approval.hidden=false;approval.classList.add('stale');approval.innerHTML='<h3>REVIEW NO LONGER VALID</h3><p>Policy, consent, provider, task, model or source draft changed. Regenerate and review again before approving.</p>';
    }
    $('#aiThread').setAttribute('data-policy-ready',String(ready));
    syncRails(+$('.flow-screen.active').dataset.screen);
  }
  function runPreview() {
    if($('#aiRun').disabled)return;
    var task=$('#aiTask').value, prompt=$('#aiPrompt').value;
    if(!prompt.trim()){showToast('Enter a task before running the local preview');return;}
    if(state.currentPair)state.currentPair.forEach(function(message){message.removeAttribute('data-current-draft');});
    state.approval=null;$('#aiApproval').hidden=true;$('#aiApproval').className='';
    $('#aiThread').insertAdjacentHTML('beforeend','<div class="ai-message"><header><span>YOU / PARTNER</span><span>LOCAL FIXTURE</span></header><p>'+esc(prompt)+'</p></div>');
    var response='Project Atlas has 3 of 8 signature pages received. Five remain outstanding. The simulated client-room snapshot records the next expected update by 10:30 ET. No new client message has been delivered.';
    if(task==='clause-compare')response='SPA draft §7.3 shows an uncapped data-breach indemnity. The firm playbook calls for a 3× annual-fee cap. A partner decision is required; no cap has been approved in this preview.';
    if(task==='source-summary')response='Authorized fixture §9.1 refers to Board Consent and regulatory approval, but supplies no outside date. The local snapshot does not establish that any approval has been received.';
    if(state.draft.includes('public record')||prompt.includes(state.case.name))response='This is a public research scenario, not a live client record. '+state.case.finding+' '+state.case.workspace_lesson;
    $('#aiThread').insertAdjacentHTML('beforeend','<div class="ai-message assistant"><header><span>POLICY PREVIEW / '+esc(state.provider.toUpperCase())+'</span><span>NO NETWORK CALL</span></header><p>'+esc(response)+'</p><ul><li>Source pack: local allowlisted snapshot</li><li>Policy binding: demo v'+state.version+'</li><li>No unsupported authority or missing signature inferred</li></ul><div class="ai-review-required">INTERNAL DRAFT ONLY · NOT APPROVED · HUMAN REVIEW REQUIRED</div></div>');
    var allMessages=$('#aiThread').querySelectorAll('.ai-message');
    state.currentPair=[allMessages[allMessages.length-2],allMessages[allMessages.length-1]];
    state.currentPair.forEach(function(message){message.setAttribute('data-current-draft','true');});
    state.approval={policy:state.draft,version:state.version,provider:state.provider,consent:$('#consentCheck').checked,review:$('#reviewerCheck').checked,task:task,model:$('#aiModel').value,stale:false,reviewed:false};
    var approval=$('#aiApproval');approval.hidden=false;approval.className='ai-approval';
    approval.innerHTML='<h3>REVIEW REQUIRED / LOCAL DRAFT</h3><p>Maya Chen: confirm the draft against current source state and the approved client-safe view. Approval creates a local audit event only; it does not send a client message or sign an answer.</p><div class="control-actions"><button type="button" class="btn ghost" data-extension-action="discard-preview">Discard draft</button><button type="button" class="btn primary" data-extension-action="review-draft">I reviewed this local draft</button></div>';
    $('#aiThread').scrollTop=$('#aiThread').scrollHeight;renderPolicy();
  }
  function approvePreview(){
    if(!state.approval || state.approval.stale)return;
    state.approval.reviewed=true;
    if(state.currentPair)state.currentPair.forEach(function(message){message.removeAttribute('data-current-draft');});
    var a=$('#aiApproval');a.innerHTML='<h3>LOCAL REVIEW RECORDED</h3><p>Reviewed by Maya Chen · '+new Date().toISOString()+'<br>Policy demo v'+state.version+' · '+esc(state.provider)+' · not signed, not delivered.</p>';
    if(!RENDER)try{sessionStorage.setItem('meridian-demo-review',JSON.stringify({time:new Date().toISOString(),policyVersion:state.version,provider:state.provider,reviewer:'Maya Chen',action:'local_review_only',signed:false,delivered:false}));}catch(_){/* Storage can be disabled. */}
    showToast('Local review recorded in this tab · no model call or client delivery');
  }
  document.addEventListener('click',function(e) {
    var el=e.target.closest('[data-extension-action]');if(!el)return;
    var action=el.dataset.extensionAction;
    if(action==='select-case')selectCase(el.dataset.caseId);
    if(action==='reset-cases'){state.query='';state.court='';state.type='';$('#caseSearch').value='';$('#caseCourt').value='';$('#caseType').value='';renderLibrary();}
    if(action==='research-sources')openModal('research');
    if(action==='research-study')openAI();
    if(action==='policy-help')openModal('policy-help');
    if(action==='save-policy'){state.saved=true;state.version+=1;state.draft=$('#firmRules').value;state.approval=null;$('#aiApproval').hidden=true;$('#aiThread').innerHTML='<div class="ai-message assistant"><header><span>POLICY PREVIEW</span><span>DEMO v'+state.version+'</span></header><p>Policy saved for local preview. Client approval and named human review remain required.</p></div>';renderPolicy();showToast('Demo policy v'+state.version+' saved · administrator approval simulated');}
    if(action==='request-exception')showToast('Exception requested · administrator approval required · policy unchanged');
    if(action==='run-local-preview')runPreview();
    if(action==='review-draft')approvePreview();
    if(action==='discard-preview'){state.approval=null;$('#aiApproval').hidden=true;if(state.currentPair){state.currentPair.forEach(function(message){message.remove();});}state.currentPair=null;showToast('Current local draft and its review state discarded');}
  });
  $$('[data-provider]').forEach(function(b){b.addEventListener('click',function(){state.provider=b.dataset.provider;$$('[data-provider]').forEach(function(x){x.classList.toggle('active',x===b);x.setAttribute('aria-checked',String(x===b));});renderPolicy();});});
  $$('#firmRules,#aiTask,#aiPrompt,#consentCheck,#reviewerCheck,#aiModel').forEach(function(el){el.addEventListener('input',renderPolicy);});
  $('#caseSearch').addEventListener('input',function(){state.query=this.value;renderLibrary();});
  $('#caseCourt').addEventListener('change',function(){state.court=this.value;renderLibrary();});
  $('#caseType').addEventListener('change',function(){state.type=this.value;renderLibrary();});
  selectCase(state.case.id);renderPolicy();
})();

/* Shared keyboard guardrails for original and expansion overlays. Local only. */
(function(){
  'use strict';
  var lastOpener=null;
  var nativeOpen=window.openModal;
  var nativeClose=window.closeModals;
  function modals(){return Array.prototype.slice.call(document.querySelectorAll('.flow-modal.open'));}
  window.openModal=function(id){
    var already=modals().length>0;
    if(!already && document.activeElement)lastOpener=document.activeElement;
    nativeOpen.apply(this,arguments);
    var m=document.getElementById('modal-'+id);if(!m)return;
    var card=m.querySelector('.modal-card,.prod-card');if(!card)return;
    card.setAttribute('role','dialog');card.setAttribute('aria-modal','true');
    var heading=card.querySelector('h1,h2,.modal-title');if(heading){if(!heading.id)heading.id='dialog-title-'+id;card.setAttribute('aria-labelledby',heading.id);}
    card.setAttribute('tabindex','-1');
    modals().forEach(function(x){x.setAttribute('inert','');});
    m.removeAttribute('inert');
    document.body.classList.add('modal-open');
    setTimeout(function(){var focus=card.querySelector('.modal-close,button:not([disabled]),input,textarea,select');(focus||card).focus();},0);
  };
  window.closeModals=function(){
    document.querySelectorAll('.flow-modal').forEach(function(m){m.removeAttribute('inert');});
    nativeClose.apply(this,arguments);
    if(document.getElementById('meridianDemoPanel'))document.getElementById('meridianDemoPanel').hidden=true;
    document.body.classList.remove('modal-open');
    if(lastOpener && lastOpener.isConnected && document.contains(lastOpener)){try{lastOpener.focus({preventScroll:true});}catch(_){}}
    lastOpener=null;
  };
  // Existing close listeners captured the original functions; rebind cleanup for those paths.
  document.querySelectorAll('.modal-close,[data-close]').forEach(function(button){
    button.addEventListener('click',function(e){e.stopImmediatePropagation();window.closeModals();});
  });
  document.querySelectorAll('[data-prod-action="close"]').forEach(function(button){
    button.addEventListener('click',function(){window.closeModals();});
  });
  modals().forEach(function(m){
    m.addEventListener('click',function(e){if(e.target===m){e.stopImmediatePropagation();window.closeModals();}});
  });
  document.addEventListener('keydown',function(e){
    if(e.key==='Escape' && modals().length){e.preventDefault();e.stopImmediatePropagation();window.closeModals();}
    if(e.key!=='Tab')return;
    var card=modals().pop();var focusable=card?Array.from(card.querySelectorAll('button:not([disabled]),a[href],input:not([disabled]),textarea:not([disabled]),select:not([disabled]),[tabindex="0"]')).filter(function(el){return el.getClientRects().length;}) : [];
    if(!focusable.length)return;
    var first=focusable[0],last=focusable[focusable.length-1];
    if(e.shiftKey && (document.activeElement===first || !card.contains(document.activeElement))){e.preventDefault();last.focus();}
    else if(!e.shiftKey && (document.activeElement===last || !card.contains(document.activeElement))){e.preventDefault();first.focus();}
  },true);
  // Unwired affordances are labelled rather than silently promising an external action.
  document.querySelectorAll('[data-nav],[data-goto],[data-modal],[data-toast],[data-prod-action],[data-doc-action]').forEach(function(el){
    if(!el.getAttribute('aria-label') && !(el.textContent||'').trim())el.setAttribute('aria-label',el.title||'Local prototype action');
  });
  var style=document.createElement('style');style.textContent='body.modal-open{overflow:hidden}.rail{overflow-y:auto}.rail .rail-spacer{min-height:10px}.flow-modal[inert]{pointer-events:none}.flow-screen :is(button,a,input,textarea,select):focus-visible{outline:2px solid #6adcf7!important;outline-offset:3px}.flow-step{min-width:120px!important}';document.head.appendChild(style);
})();

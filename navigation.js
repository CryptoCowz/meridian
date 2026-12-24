/* Meridian primary navigation: local views only, no backend or external writes. */
(function () {
  'use strict';

  var DESTINATIONS = {
    command: { screen: 1, focus: '.command-header h1' },
    'work-inbox': { screen: 1, focus: '.queue' },
    matters: { screen: 2 },
    documents: { screen: 2 },
    approvals: { screen: 2, material: 'board' },
    sources: { screen: 2, readiness: 'sources' },
    clients: { screen: 4 },
    'client-rooms': { screen: 4 },
    'flight-deck': { screen: 3 },
    access: { screen: 2, readiness: 'sources' },
    economics: { screen: 2, modal: 'cost' },
    deadlines: { screen: 1, focus: '.queue' },
    security: { screen: 2, material: 'spm' },
    evidence: { screen: 5, focus: '#caseSearch' },
    'ai-controls': { screen: 6, focus: '#screen-ai-controls h1' }
  };
  var ACTIVE_TARGETS = {
    1: ['command', 'matters', 'work-inbox', 'deadlines'],
    2: ['documents', 'approvals', 'sources', 'access', 'economics', 'security'],
    3: ['documents'],
    4: ['clients', 'client-rooms'],
    5: ['evidence'],
    6: ['ai-controls']
  };

  function items() {
    return Array.prototype.slice.call(document.querySelectorAll('.rail .nav-item[data-nav]'));
  }
  function closeOverlays() {
    if (window.MeridianDocument && window.MeridianDocument.isDrawerOpen()) {
      window.MeridianDocument.closeDrawer();
    }
    if (typeof window.closeModals === 'function') window.closeModals();
  }
  function syncActive(screen) {
    var active = ACTIVE_TARGETS[screen] || [];
    items().forEach(function (item) {
      var selected = active.indexOf(item.dataset.nav) !== -1;
      item.classList.toggle('active', selected);
      if (selected) item.setAttribute('aria-current', 'page');
      else item.removeAttribute('aria-current');
      Array.prototype.forEach.call(item.querySelectorAll('svg, .nav-count'), function (decorative) {
      decorative.setAttribute('aria-hidden', 'true');
      });
    });
  }
  function focusDestination(selector, expectedScreen) {
    setTimeout(function () {
      var screen = document.querySelector('.flow-screen.active');
      if (!screen || +screen.dataset.screen !== expectedScreen) return;
      var target = screen.querySelector(selector);
      if (!target) return;
      target.setAttribute('tabindex', '-1');
      target.focus({ preventScroll: true });
      target.scrollIntoView({ block: 'nearest' });
    }, 0);
  }
  function navigate(key) {
    var destination = DESTINATIONS[key];
    if (!destination || typeof window.showScreen !== 'function') return;
    closeOverlays();
    window.showScreen(destination.screen, true);
    syncActive(destination.screen);
    if (destination.material && window.MeridianDocument) {
      window.MeridianDocument.openMaterial(destination.material, false);
    }
    if (destination.readiness && window.MeridianProduction) {
      window.MeridianProduction.openTab(destination.readiness);
    }
    if (destination.modal && typeof window.openModal === 'function') {
      window.openModal(destination.modal);
    }
    if (destination.focus) focusDestination(destination.focus, destination.screen);
  }

  document.addEventListener('click', function (event) {
    var item = event.target.closest('.rail .nav-item[data-nav]');
    if (!item) return;
    event.preventDefault();
    event.stopPropagation();
    navigate(item.dataset.nav);
  });
  document.addEventListener('meridian:screenchange', function (event) {
    syncActive(event.detail.screen);
  });
  window.MeridianNavigation = {
    navigate: navigate,
    getDestinations: function () { return JSON.parse(JSON.stringify(DESTINATIONS)); }
  };
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function () { syncActive(window.current || 1); });
  } else {
    syncActive(window.current || 1);
  }
})();

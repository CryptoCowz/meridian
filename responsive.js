/* Responsive, local-only navigation. No storage writes, connectors or routing changes. */
(function () {
  'use strict';
  if (document.body.classList.contains('render')) return;
  var quick = [['command', 'Today', 'i-command'], ['documents', 'Draft', 'i-doc'], ['flight-deck', 'Approvals', 'i-watch'], ['client-rooms', 'Client', 'i-room'], ['evidence', 'Precedents', 'i-layers'], ['ai-controls', 'Policy', 'i-spark']];
  var bar = document.createElement('nav');
  bar.id = 'meridianMobileBar';
  bar.setAttribute('aria-label', 'Mobile primary navigation');
  quick.forEach(function (item) {
    var button = document.createElement('button');
    button.type = 'button';
    button.className = 'meridian-mobile-quick';
    button.dataset.mobilenav = item[0];
    button.setAttribute('aria-label', 'Open ' + item[1]);
    button.innerHTML = '<svg class="i" aria-hidden="true"><use href="#' + item[2] + '"/></svg><span>' + item[1] + '</span>';
    bar.appendChild(button);
  });
  var menuButton = document.createElement('button');
  menuButton.id = 'meridianMobileBarToggle';
  menuButton.type = 'button';
  menuButton.className = 'meridian-mobile-quick';
  menuButton.setAttribute('aria-label', 'Open all navigation');
  menuButton.setAttribute('aria-expanded', 'false');
  menuButton.setAttribute('aria-controls', 'meridianMobileDrawer');
  menuButton.innerHTML = '<svg class="i" aria-hidden="true"><use href="#i-menu"/></svg><span>Menu</span>';
  bar.appendChild(menuButton);
  document.body.appendChild(bar);

  var drawer = document.createElement('div');
  drawer.id = 'meridianMobileDrawer';
  drawer.className = 'meridian-mobile-menu';
  drawer.hidden = true;
  drawer.setAttribute('aria-label', 'All Meridian navigation');
  var sourceRail = document.querySelector('.rail');
  var controls = window.MeridianNavigation ? Object.keys(window.MeridianNavigation.getDestinations()) : [];
  var html = '<div class="meridian-mobile-menu-head"><h2>Navigate Meridian</h2><button type="button" class="meridian-mobile-menu-close" aria-label="Close navigation">×</button></div>';
  var sectionCount = 0;
  var sectionOpen = false;
  Array.prototype.forEach.call(controls, function (item) {
    if (!sectionOpen) {
      html += '<section><h3>' + (sectionCount < 5 ? 'Control' : 'Practice & workspace') + '</h3>';
      sectionOpen = true;
    }
    var original = sourceRail.querySelector('.nav-item[data-nav="' + item + '"]');
    var label = item.split('-').map(function (word) { return word.charAt(0).toUpperCase() + word.slice(1); }).join(' ');
    var inner = original ? original.innerHTML : '<span>' + label + '</span>';
    html += '<button type="button" class="nav-item" data-mobilenav="' + item + '" aria-label="Open ' + label + '">' + inner + '</button>';
    sectionCount += 1;
    if (sectionCount === 5) { html += '</section>'; sectionOpen = false; }
  });
  if (sectionOpen) html += '</section>';
  html += '<p class="meridian-mobile-note">Synthetic, local demonstration. No live legal-system connections or real client information.</p>';
  html += '<div class="rail-bottom"><div class="user"><div class="avatar">MC</div><div><div class="user-name">Maya Chen</div><div class="user-role">PARTNER · CORPORATE</div></div></div><div class="system-mini">Harlow &amp; Finch LLP · Synthetic local prototype</div></div>';
  drawer.innerHTML = html;
  document.body.appendChild(drawer);
  var closeButton = drawer.querySelector('.meridian-mobile-menu-close');
  function setOpen(open) {
    drawer.hidden = !open;
    menuButton.setAttribute('aria-expanded', String(open));
    document.body.classList.toggle('meridian-menu-open', open);
    if (open) closeButton.focus(); else menuButton.focus();
  }
  menuButton.addEventListener('click', function () { setOpen(drawer.hidden); });
  closeButton.addEventListener('click', function () { setOpen(false); });
  drawer.addEventListener('keydown', function (event) {
    if (event.key === 'Escape') { event.preventDefault(); event.stopPropagation(); setOpen(false); return; }
    if (event.key !== 'Tab') return;
    var focusable = Array.prototype.slice.call(drawer.querySelectorAll('button:not([disabled]), a[href], input:not([disabled])'));
    if (!focusable.length) return;
    var first = focusable[0], last = focusable[focusable.length - 1];
    if (event.shiftKey && document.activeElement === first) { event.preventDefault(); last.focus(); }
    else if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first.focus(); }
  });
  document.addEventListener('click', function (event) {
    var button = event.target.closest('[data-mobilenav]');
    if (!button) return;
    event.preventDefault();
    event.stopPropagation();
    var key = button.dataset.mobilenav;
    if (!window.MeridianNavigation) return;
    var wasOpen = !drawer.hidden;
    if (wasOpen) {
      drawer.hidden = true;
      menuButton.setAttribute('aria-expanded', 'false');
      document.body.classList.remove('meridian-menu-open');
    }
    window.MeridianNavigation.navigate(key);
    window.scrollTo({top: 0, behavior: 'auto'});
    if (window.innerWidth <= 900) setTimeout(function () {
      var target = document.querySelector('.flow-screen.active .command-header h1, .flow-screen.active .md-title-row h1, .flow-screen.active .main h1');
      if (target) { target.setAttribute('tabindex', '-1'); target.focus({preventScroll: true}); }
    }, 60);
  });
  function syncActive() {
    var active = Array.prototype.map.call(document.querySelectorAll('.flow-screen.active .rail .nav-item.active[data-nav]'), function (item) { return item.dataset.nav; });
    Array.prototype.forEach.call(document.querySelectorAll('[data-mobilenav]'), function (item) {
      var selected = active.indexOf(item.dataset.mobilenav) !== -1;
      item.classList.toggle('active', selected);
      if (selected) item.setAttribute('aria-current', 'page'); else item.removeAttribute('aria-current');
    });
  }
  document.addEventListener('meridian:screenchange', syncActive);
  window.addEventListener('resize', function () { if (window.innerWidth > 900 && !drawer.hidden) setOpen(false); });
  syncActive();
})();

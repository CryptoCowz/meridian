/* Responsive, local-only matter cards. No storage, backend or live integration. */
(function () {
  'use strict';
  function initializeMatterCards() {
    var screen = document.querySelector('.command-left');
    if (!screen) return;
    var rows = screen.querySelectorAll('.matter-table .matter-row');
    Array.prototype.forEach.call(rows, function (row) {
      var title = row.querySelector('.matter-title');
      var client = row.querySelector('.matter-client');
      var deadline = row.querySelector('.matter-next strong');
      var owner = row.querySelector('.matter-owner-name');
      var phase = row.querySelector('.matter-phase');
      var status = row.querySelector('.matter-row > div:nth-child(3) .chip');
      if (!title) return;
      row.setAttribute('tabindex', '0');
      row.setAttribute('role', 'button');
      row.setAttribute('aria-label', 'Open ' + title.textContent.trim() + ' in Matter Control. Client: ' + (client ? client.textContent.trim() : 'Not supplied') + '. Stage: ' + (phase ? phase.textContent.trim() : 'Not supplied') + '. Status: ' + (status ? status.textContent.trim() : 'Not supplied') + '. Next external event: ' + (deadline ? deadline.textContent.trim() : 'Not supplied') + '. Owner: ' + (owner ? owner.textContent.trim() : 'Not supplied') + '.');
      function activate(event) {
        if (event.type === 'keydown' && event.key !== 'Enter' && event.key !== ' ') return;
        event.preventDefault();
        if (event.type === 'keydown') row.click();
      }
      row.addEventListener('keydown', activate);
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', initializeMatterCards);
  else initializeMatterCards();
})();

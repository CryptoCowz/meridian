/* Meridian resource discovery. Filtering only; all resources remain available without JS. */
(() => {
  'use strict';
  const input = document.getElementById('resourceSearch');
  if (!input) return;
  const cards = [...document.querySelectorAll('.resource[data-search]')];
  const sections = [...document.querySelectorAll('.resource-section')];
  const buttons = [...document.querySelectorAll('[data-filter]')];
  const count = document.getElementById('resourceCount');
  const empty = document.getElementById('resourceEmpty');
  const archives = [...document.querySelectorAll('.resource-archive')];
  const total = cards.length;
  let category = 'all';
  function filter() {
    const query = input.value.trim().toLocaleLowerCase();
    let visible = 0;
    for (const card of cards) {
      const match = (category === 'all' || card.dataset.category === category) &&
        (!query || card.dataset.search.toLocaleLowerCase().includes(query));
      card.hidden = !match;
      if (match) visible++;
    }
    for (const archive of archives) {
      const historicalMatch = [...archive.querySelectorAll('.resource')].some(card => !card.hidden);
      if (query || category !== 'all') archive.open = historicalMatch;
    }
    for (const section of sections) {
      section.hidden = !section.querySelector('.resource:not([hidden]), .video-card[data-search]:not([hidden])');
    }
    count.textContent = `${visible} of ${total} resources${category === 'all' ? '' : ' / ' + category}`;
    empty.hidden = visible !== 0;
    const url = new URL(window.location.href);
    if (query || category !== 'all') url.searchParams.set('q', [category, query].filter(Boolean).join(' '));
    else url.searchParams.delete('q');
    window.history.replaceState(null, '', url);
  }
  buttons.forEach(button => button.addEventListener('click', () => {
    category = button.dataset.filter;
    buttons.forEach(x => {
      x.classList.toggle('active', x === button);
      x.setAttribute('aria-pressed', String(x === button));
    });
    filter();
  }));
  input.addEventListener('input', filter);
  document.getElementById('resetSearch').addEventListener('click', () => {
    input.value = '';
    buttons[0].click();
    input.focus();
  });
  const initial = new URL(window.location.href).searchParams.get('q');
  if (initial) {
    input.value = initial;
    if (initial.startsWith('start')) category = 'start';
    filter();
  }
  filter();
  const observer = new IntersectionObserver(entries => {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      for (const link of document.querySelectorAll('.sidebar a')) {
        const selected = link.getAttribute('href') === '#' + entry.target.id;
        link.classList.toggle('active', selected);
        if (selected) link.setAttribute('aria-current', 'location');
        else link.removeAttribute('aria-current');
      }
    }
  }, {rootMargin: '-15% 0px -70% 0px'});
  sections.forEach(section => observer.observe(section));
})();

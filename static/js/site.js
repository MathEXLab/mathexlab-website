'use strict';
// Menu button on narrow screens.
const header = document.querySelector('.header');
const toggle = document.querySelector('#menu');
function setMenu(open) {
  header.classList.toggle('expanded', open);
  toggle.setAttribute('aria-expanded', String(open));
  toggle.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
}
toggle.addEventListener('click', () => setMenu(!header.classList.contains('expanded')));
document.addEventListener('click', e => { if (!header.contains(e.target) || e.target.closest('a')) setMenu(false); });
document.addEventListener('keydown', e => {
  if (e.key === 'Escape' && header.classList.contains('expanded')) { setMenu(false); toggle.focus(); }
});
window.matchMedia('(max-width: 80rem)').addEventListener('change', () => setMenu(false));

// Lead figures with several photographs: numbered buttons switch between them, and the photographs
// follow one another by themselves, in a loop. Each is shown for `data-seconds` seconds
// (slide_seconds in hugo.toml; 0 turns this off).
// The change waits while the mouse is on the buttons, while the figure is out of view and while the
// page is in the background. A mouse on the picture itself does not hold it. It stops when the
// visitor picks a photograph or presses "Pause", and it never starts for visitors who have asked
// their system for less motion.
document.querySelectorAll('[data-scenes]').forEach(figure => {
  const scenes = [...figure.querySelectorAll('.lead-crop img')];
  const choices = [...figure.querySelectorAll('.timestamps button')];
  let current = 0;
  let stop = () => {};                       // set below when the photographs change by themselves
  function show(which) {
    current = (which + scenes.length) % scenes.length;
    scenes.forEach((s, i) => s.classList.toggle('active', i === current));
    choices.forEach((c, i) => c.setAttribute('aria-pressed', String(i === current)));
    return current;
  }
  choices.forEach((button, i) => {
    button.addEventListener('click', () => { stop(); show(i); });
    button.addEventListener('keydown', e => {
      if (!['ArrowRight', 'ArrowLeft'].includes(e.key)) return;
      e.preventDefault();
      stop();
      choices[show(i + (e.key === 'ArrowRight' ? 1 : -1))].focus({preventScroll: true});
    });
  });

  const wait = Number(figure.dataset.seconds) * 1000;
  if (scenes.length < 2 || !(wait > 0) || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  let playing = true, hovered = false, inView = !('IntersectionObserver' in window), timer;
  const toggle = document.createElement('button');
  toggle.type = 'button';
  toggle.className = 'pause';
  const controls = figure.querySelector('.timestamps');
  controls.prepend(toggle);
  const running = () => playing && !hovered && inView && !document.hidden;
  function arm() {                           // call after every change of state: one timer at most
    clearTimeout(timer);
    toggle.textContent = playing ? 'Pause' : 'Play';
    if (running()) timer = setTimeout(step, wait);
  }
  function step() {
    const next = scenes[(current + 1) % scenes.length];
    next.loading = 'eager';                  // it may not have been fetched yet
    const ready = next.decode ? next.decode().catch(() => {}) : Promise.resolve();
    ready.then(() => { if (running()) show(current + 1); arm(); });
  }
  stop = () => { playing = false; arm(); };
  toggle.addEventListener('click', () => { playing = !playing; arm(); });
  controls.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse') { hovered = true; arm(); } });
  controls.addEventListener('pointerleave', e => { if (e.pointerType === 'mouse') { hovered = false; arm(); } });
  document.addEventListener('visibilitychange', arm);
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(entries => { inView = entries[entries.length - 1].isIntersecting; arm(); }, {threshold: .25}).observe(figure);
  }
  arm();
});

// People page: a biography opens in a dialog from the photograph or the "Bio" button.
document.addEventListener('click', e => {
  const opener = e.target.closest('[data-bio]');
  if (opener) {
    const dialog = document.getElementById(opener.dataset.bio);
    if (dialog && dialog.showModal) dialog.showModal();
    return;
  }
  const closer = e.target.closest('.bio-close');
  if (closer) closer.closest('dialog').close();
  else if (e.target.matches && e.target.matches('dialog.bio')) e.target.close(); // a click on the backdrop
});

// Publications page: filter the list by the rows of buttons (research area) and by text.
// Each entry lists its tags as "row:option" in data-tags.
document.querySelectorAll('[data-pubs]').forEach(box => {
  const filters = box.querySelector('.pub-filters');
  const items = [...box.querySelectorAll('.pub-year li')];
  const years = [...box.querySelectorAll('.pub-year')];
  const info = box.querySelector('.feed-info');
  const none = box.querySelector('[data-none]');
  const search = filters.querySelector('input');
  const chosen = {};
  function update() {
    const text = search.value.trim().toLowerCase();
    const wanted = Object.entries(chosen).filter(([, value]) => value).map(([row, value]) => row + ':' + value);
    let shown = 0;
    items.forEach(item => {
      const tags = item.dataset.tags.split(' ');
      const match = wanted.every(tag => tags.includes(tag)) && (!text || item.textContent.toLowerCase().includes(text));
      item.hidden = !match;
      if (match) shown++;
    });
    years.forEach(year => { year.hidden = !year.querySelector('li:not([hidden])'); });
    info.textContent = shown === items.length ? shown + ' publications' : shown + ' of ' + items.length + ' publications';
    none.hidden = shown > 0;
  }
  filters.addEventListener('click', e => {
    const button = e.target.closest('button[data-filter]');
    if (!button) return;
    chosen[button.dataset.filter] = button.dataset.value;
    filters.querySelectorAll('button[data-filter="' + button.dataset.filter + '"]')
      .forEach(other => other.setAttribute('aria-pressed', String(other === button)));
    update();
  });
  search.addEventListener('input', update);
  // A link such as /publications/?area=explainable-ai opens the list with that button already chosen.
  function choose(row, value) {
    const button = filters.querySelector('button[data-filter="' + row + '"][data-value="' + value + '"]');
    if (button) button.click();
  }
  new URLSearchParams(location.search).forEach((value, row) => choose(row, value));
  document.addEventListener('click', e => {
    const link = e.target.closest('a[data-area]');
    if (link) choose('area', link.dataset.area);
  });
  filters.hidden = false;
  update();
});

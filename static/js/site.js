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

// Lead figures with several photographs: numbered buttons switch between them.
document.querySelectorAll('[data-scenes]').forEach(figure => {
  const scenes = [...figure.querySelectorAll('.lead-crop img')];
  const choices = [...figure.querySelectorAll('.timestamps button')];
  function show(which) {
    const n = (which + scenes.length) % scenes.length;
    scenes.forEach((s, i) => s.classList.toggle('active', i === n));
    choices.forEach((c, i) => c.setAttribute('aria-pressed', String(i === n)));
    return n;
  }
  choices.forEach((button, i) => {
    button.addEventListener('click', () => show(i));
    button.addEventListener('keydown', e => {
      if (!['ArrowRight', 'ArrowLeft'].includes(e.key)) return;
      e.preventDefault();
      choices[show(i + (e.key === 'ArrowRight' ? 1 : -1))].focus({preventScroll: true});
    });
  });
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

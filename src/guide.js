// Help: one short explanation per thing that can be done, opened at the one being used
const page = '<rect class="pg" x="8" y="6" width="48" height="66" rx="2"/>', lines = (...y) => y.map((v) => `<path class="ln" d="M15 ${v}h34"/>`).join(''), ART = {
  start: page + lines(18, 28, 38) + '<circle class="hf" cx="48" cy="62" r="13"/><path d="M48 56v12M42 62h12" stroke="#fff" stroke-width="3" stroke-linecap="round"/>',
  crop: page + lines(18, 28, 38, 48, 58) + '<path class="dk" fill-rule="evenodd" d="M8 6h48v66H8zM17 23v32h32V23z"/><path class="hi" d="M17 31v-8h8M41 23h8v8M49 47v8h-8M25 55h-8v-8"/>',
  cut: '<path class="pg" d="M14 12 52 6 56 66 8 72z"/><path class="ln" d="M20 24l26-3M20 36l27-2M19 48l29-2"/>' + [[14, 12], [52, 6], [56, 66], [8, 72]].map(([x, y]) => `<circle class="hi" cx="${x}" cy="${y}" r="5"/>`).join(''),
  put: page + lines(18, 28) + '<path class="hi" d="M21 42h22M32 42v20"/>',
  read: page + '<path class="hi" d="M15 20h34M15 32h26"/>' + lines(44, 56),
  save: page + lines(18, 28) + '<path class="hi" d="M32 38v22M23 52l9 9 9-9"/>',
};
export function guide(t) {
  const d = document.querySelector('#guide'), box = document.querySelector('#topics'); document.querySelector('#shut').onclick = () => d.close(); d.onclick = (e) => { if (e.target === d) d.close(); };
  return { open(at) { box.replaceChildren(...Object.entries(t().topics).map(([k, [h, p]]) => { const s = document.createElement('section'); s.innerHTML = `<svg viewBox="0 0 64 80" aria-hidden="true">${ART[k]}</svg>`; s.append(Object.assign(document.createElement('h2'), { textContent: h }), Object.assign(document.createElement('p'), { textContent: p })); if (k === at) s.className = 'on'; return s; })); if (!d.open) d.showModal(); d.scrollTop = 0; box.querySelector('.on')?.scrollIntoView({ block: 'start' }); } };
}

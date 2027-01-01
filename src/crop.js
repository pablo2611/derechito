// The usual photo crop: an upright frame over a picture that can be straightened under it.
// Frame { x, y, w, h }: centre from the middle of the picture, in page pixels. a: how far the picture is turned (radians).
const turn = (x, y, a) => [x * Math.cos(a) - y * Math.sin(a), x * Math.sin(a) + y * Math.cos(a)], Q = Math.PI / 2;
export const inside = (f, W, H, a) => [[-1, -1], [1, -1], [1, 1], [-1, 1]].every(([i, j]) => { const [x, y] = turn(f.x + i * f.w / 2, f.y + j * f.h / 2, -a); return Math.abs(x) <= W / 2 + .5 && Math.abs(y) <= H / 2 + .5; });
const most = (ok) => { if (ok(1)) return 1; let lo = 0, hi = 1; for (let i = 0; i < 26; i++) { const m = (lo + hi) / 2; ok(m) ? (lo = m) : (hi = m); } return lo; }, mix = (p, q, k) => Object.fromEntries(['x', 'y', 'w', 'h'].map((v) => [v, p[v] + (q[v] - p[v]) * k]));
const reach = (p, q, W, H, a) => mix(p, q, most((k) => inside(mix(p, q, k), W, H, a)));
function want(f, kind, dx, dy, R, min) {
  if (kind === 'move') return { ...f, x: f.x + dx, y: f.y + dy };
  const sx = kind.includes('e') ? 1 : kind.includes('w') ? -1 : 0, sy = kind.includes('s') ? 1 : kind.includes('n') ? -1 : 0; let w = f.w + sx * dx, h = f.h + sy * dy;
  if (R) { w = Math.max(min * Math.max(1, R), sx && sy ? Math.max(w, h * R) : sx ? w : h * R); h = w / R; } else { w = Math.max(Math.min(min, f.w), w); h = Math.max(Math.min(min, f.h), h); }
  return { x: f.x + sx * (w - f.w) / 2, y: f.y + sy * (h - f.h) / 2, w, h };
}
// Moves the frame ('move') or one of its sides or corners ('n', 'se'…); never leaves the picture. R: width / height, or 0
export function drag(f, kind, dx, dy, { R = 0, min = 20, W, H, a = 0 }) { if (R && kind !== 'move') return reach(f, want(f, kind, dx, dy, R, min), W, H, a); const g = reach(f, want(f, kind, dx, 0, 0, min), W, H, a); return reach(g, want(g, kind, 0, dy, 0, min), W, H, a); }
// The picture turns; the frame keeps looking at the same spot and only shrinks if it has to
export function straighten(f, from, to, W, H) { const [x, y] = turn(...turn(f.x, f.y, -from), to), k = most((s) => inside({ x, y, w: f.w * s, h: f.h * s }, W, H, to)); return { x, y, w: f.w * k, h: f.h * k }; }
export function shape(R, W, H, a) { const w = Math.min(W, H * R) || W, h = R ? w / R : H; return straighten({ x: 0, y: 0, w, h }, 0, a, W, H); }
// Frame <-> what is kept of a page: { x, y (centre, from its corner), w, h, a }, always less than an eighth of a turn
export const level = (o) => { let { w, h, a } = o; while (a > Q / 2 + 1e-9) { a -= Q; [w, h] = [h, w]; } while (a < -Q / 2 - 1e-9) { a += Q; [w, h] = [h, w]; } return { ...o, w, h, a }; };
export function keepOf(f, W, H, a) { const [x, y] = turn(f.x, f.y, -a); return { x: x + W / 2, y: y + H / 2, w: f.w, h: f.h, a: -a }; }
export function frameOf(o, W, H) { const q = level(o), [x, y] = turn(q.x - W / 2, q.y - H / 2, -q.a); return [{ x, y, w: q.w, h: q.h }, -q.a]; }
export const corners = (o, W, H) => [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([i, j]) => { const [x, y] = turn(i * o.w / 2, j * o.h / 2, o.a); return [Math.max(0, Math.min(1, (o.x + x) / W)), Math.max(0, Math.min(1, (o.y + y) / H))]; });
// Things on the page, seen from the cropped page and back
export const into = (v, o) => { const [x, y] = turn(v.x - o.x, v.y - o.y, -o.a); return { ...v, x: x + o.w / 2, y: y + o.h / 2, a: v.a - o.a }; };
export const outOf = (v, o) => { const [x, y] = turn(v.x - o.w / 2, v.y - o.h / 2, o.a); return { ...v, x: x + o.x, y: y + o.y, a: v.a + o.a }; };
// k: size of the picture given against the page's own pixels
export function take(im, o, k = 1) { const c = Object.assign(document.createElement('canvas'), { width: Math.max(1, Math.round(o.w * k)), height: Math.max(1, Math.round(o.h * k)) }), x = c.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height); x.imageSmoothingQuality = 'high'; x.translate(c.width / 2, c.height / 2); x.rotate(-o.a); x.drawImage(im, -o.x * k, -o.y * k); return c; }

// How close to look and where: a small frame fills the view, and the picture never drifts away from it
export function view(f, W, H, k, sw, sh) { const near = Math.max(1, Math.min(5, .72 * sw / (f.w * k), .72 * sh / (f.h * k))), z = k * near, pan = (c, size, s) => { const m = Math.max(0, (size * z + 48 - s) / 2); return -Math.max(-m, Math.min(m, c * z)) || 0; }; return { k: z, x: pan(f.x, W, sw), y: pan(f.y, H, sh) }; }

// --- on screen
const DEG = Math.PI / 180, $ = (s) => document.querySelector(s), RATIOS = [['free', 0], ['letter', 8.5 / 11], ['a4', 210 / 297], ['idCard', 54 / 85.6], ['square', 1]];
export function cropper({ t, changed }) {
  const box = $('#frame'), photo = $('#photo'), dial = $('#angle'); let f = null, a = 0, W = 1, H = 1, name = 'free', R = 0, first = null, anchor = null, hold = null, on = false, fit = [1, 1, 1], eye = { k: 1, x: 0, y: 0 }, calm = 0;
  const wrap = $('#wrap'), z = () => eye.k, same = () => first && Math.abs(a - first.a) < 1e-4 && ['x', 'y', 'w', 'h'].every((v) => Math.abs(f[v] - first.f[v]) < 1.5), opt = () => ({ R, W, H, a, min: Math.max(28 / z(), 12) });
  function draw() { if (!on || !f) return; const k = z(); photo.style.width = `${W * k}px`; photo.style.height = `${H * k}px`; wrap.style.transform = `translate(${eye.x}px,${eye.y}px)`; box.classList.toggle('tiny', Math.min(f.w, f.h) * k < 104); box.style.cssText = `width:${f.w * k}px;height:${f.h * k}px;left:${(W / 2 + f.x - f.w / 2) * k}px;top:${(H / 2 + f.y - f.h / 2) * k}px`; photo.style.transform = a ? `rotate(${a}rad)` : ''; dial.value = (a / DEG).toFixed(1); dial.style.setProperty('--at', `${(a / DEG + 15) / 30 * 100}%`); const s = `${(a / DEG).toLocaleString(document.documentElement.lang, { minimumFractionDigits: 1, maximumFractionDigits: 1 })}°`; $('#deg').textContent = s; dial.setAttribute('aria-valuetext', s); changed(!same()); }
  // Once let go, the view comes closer or moves back
  function settle(soft = true) { if (!on || !f) return; eye = view(f, W, H, ...fit); wrap.classList.toggle('ease', soft); clearTimeout(calm); calm = setTimeout(() => wrap.classList.remove('ease'), 320); draw(); }
  function chips() { $('#ratios').replaceChildren(...RATIOS.map(([n, r]) => { const b = Object.assign(document.createElement('button'), { type: 'button', textContent: t()[n], onclick: () => { const tall = name === n && r !== 1 ? R > 1 : f.h >= f.w; name = n; R = !r ? 0 : tall ? r : 1 / r; if (R) { f = shape(R, W, H, a); anchor = null; } chips(); settle(); $('#ratios [aria-pressed=true]').focus(); } }); b.setAttribute('aria-pressed', n === name); return b; })); }
  const act = (kind, dx, dy, from = f) => { f = drag(from, kind, dx, dy, opt()); anchor = null; draw(); };
  box.onpointerdown = (e) => { if (hold) return; e.preventDefault(); box.setPointerCapture(e.pointerId); wrap.classList.remove('ease'); box.classList.remove('hint'); box.classList.add('on'); hold = { id: e.pointerId, kind: e.target.dataset.k || 'move', x: e.clientX, y: e.clientY, f }; };
  box.onpointermove = (e) => { if (hold?.id === e.pointerId) act(hold.kind, (e.clientX - hold.x) / z(), (e.clientY - hold.y) / z(), hold.f); };
  box.onpointerup = box.onpointercancel = (e) => { if (hold?.id === e.pointerId) { hold = null; box.classList.remove('on'); settle(); } };
  box.onkeydown = (e) => { const d = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key]; if (d) { e.preventDefault(); const n = W / (e.shiftKey ? 20 : 100); act(e.target.dataset.k || 'move', d[0] * n, d[1] * n); settle(false); } };
  dial.oninput = () => { let v = +dial.value * DEG; if (Math.abs(v) < .25 * DEG) v = 0; anchor ||= { f, a }; f = straighten(anchor.f, anchor.a, v, W, H); a = v; box.classList.add('fine'); draw(); }; dial.onchange = () => { box.classList.remove('fine'); settle(); };
  return { chips,
    // k: screen pixels per page pixel with the whole page in view; then the size of the view
    fit(...v) { fit = v; if (!hold) settle(false); }, same: () => same(),
    // What is being kept now, or null if it is the whole page
    get: () => (!a && f.w > W - 1.5 && f.h > H - 1.5 ? null : keepOf(f, W, H, a)),
    start(w, h, keep, clean = true) { W = w; H = h; [f, a] = keep ? frameOf(keep, W, H) : [{ x: 0, y: 0, w: W, h: H }, 0]; if (clean) first = { f, a }; name = 'free'; R = 0; anchor = hold = null; on = true; chips(); settle(false); },
    hint() { box.classList.add('hint'); setTimeout(() => box.classList.remove('hint'), 3200); },
    whole() { f = { x: 0, y: 0, w: W, h: H }; a = 0; name = 'free'; R = 0; anchor = null; chips(); settle(); },
    stop() { on = false; photo.style.transform = wrap.style.transform = ''; wrap.classList.remove('ease'); } };
}

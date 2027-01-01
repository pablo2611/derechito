import wasm from './engine.wasm?url'; import { load } from './engine.js'; import { isCard } from './geo.js';
const engine = fetch(wasm).then((r) => r.arrayBuffer()).then(load);
onmessage = async ({ data: { id, op, im, quad, hint, mode } }) => { try { const E = await engine;
  if (op === 'frame') { let r = quad ? E.track(im, quad) : { sure: false }; if (!r.sure) r = E.detect(im, true); postMessage({ id, ...r }); return; }
  let sure = true; if (!quad) { ({ quad, sure } = E.detect(im)); if (!sure && hint) { quad = hint; sure = true; } } const o = E.flatten(im, quad, mode); postMessage({ id, quad, sure, mode: o.mode, card: isCard(o.width, o.height), im: o }, [o.data.buffer]); } catch (e) { postMessage({ id, error: String(e) }); } };

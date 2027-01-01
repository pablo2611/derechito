// Talks to the Rust engine (engine/, compiled to WebAssembly)
export const MODES = ['', 'color', 'bw', 'photo'];
export async function load(bytes) {
  const { instance: { exports: x } } = await WebAssembly.instantiate(bytes), give = (im) => { const n = im.data.length, p = x.alloc(n); new Uint8Array(x.memory.buffer, p, n).set(im.data); return [p, n]; }, nums = () => new Float64Array(x.memory.buffer, x.numbers(), 12), quad = (n) => [0, 1, 2, 3].map((i) => [n[i * 2], n[i * 2 + 1]]);
  return {
    detect(im, quick = false) { const [p, n] = give(im); x.detect(p, im.width, im.height, +quick); x.release(p, n); const r = nums(); return { quad: quad(r), sure: r[8] === 1 }; },
    track(im, q) { const [p, n] = give(im); nums().set(q.flat()); x.track(p, im.width, im.height); x.release(p, n); const r = nums(); return { quad: quad(r), sure: r[8] === 1 }; },
    flatten(im, q, mode = '', max = 2200) { const [p, n] = give(im); nums().set(q.flat()); x.flatten(p, im.width, im.height, MODES.indexOf(mode), max); x.release(p, n); const r = nums(), width = r[9], height = r[10], data = new Uint8ClampedArray(x.memory.buffer, x.pixels(), width * height * 4).slice(), m = MODES[r[11]]; x.clear(); return { data, width, height, mode: m }; },
  };
}

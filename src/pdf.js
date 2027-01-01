// Builds the PDF and finds the best quality that fits the size limit.
import { PDFDocument, degrees } from 'pdf-lib';
export const LETTER = [612, 792], MB = 1e6;
export const LEVELS = [[2200, .86], [2200, .74], [1900, .7], [1650, .66], [1450, .62], [1300, .56], [1150, .52], [1000, .5], [880, .46], [760, .42], [640, .38]], BLURRY = 7;
// Two cards in a row (front and back) share a sheet
export function sheets(items) { const out = []; for (let i = 0; i < items.length; i++) { if (items[i].card && items[i + 1]?.card) { out.push([items[i], items[i + 1]]); i++; } else out.push([items[i]]); } return out; }
export function place(list, [PW, PH] = LETTER) {
  if (list[0].card) { const box = list.map((it) => { const land = it.w >= it.h, k = (land ? 340 : 215) / it.w; return [it.w * k, it.h * k]; }), gap = 36, H = box.reduce((s, b) => s + b[1], 0) + gap * (box.length - 1); let y = PH / 2 + H / 2; return { size: [PW, PH], at: box.map(([w, h]) => { y -= h; const r = [(PW - w) / 2, y, w, h]; y -= gap; return r; }) }; }
  const it = list[0], land = it.w > it.h * 1.05, W = land ? PH : PW, H = land ? PW : PH, r = (it.w / it.h) / (W / H), m = r > .9 && r < 1.1 ? 0 : 28, k = Math.min((W - 2 * m) / it.w, (H - 2 * m) / it.h); return { size: [W, H], at: [[(W - it.w * k) / 2, (H - it.h * k) / 2, it.w * k, it.h * k]] };
}
async function build(items, level, encode, keep, tick) {
  const doc = await PDFDocument.create(), open = new Map(); let n = 0; doc.setProducer('Derechito'); doc.setCreator('Derechito');
  for (const s of sheets(items)) {
    if (keep && s[0].pdf) { const { bytes, page } = s[0].pdf; if (!open.has(bytes)) open.set(bytes, await PDFDocument.load(bytes)); const [p] = await doc.copyPages(open.get(bytes), [page]); p.setRotation(degrees((p.getRotation().angle + s[0].rot * 90) % 360)); doc.addPage(p); tick?.(++n); continue; }
    const L = place(s), pg = doc.addPage(L.size); for (let i = 0; i < s.length; i++) { const px = level[0] * (s[i].card ? .62 : 1), im = await doc.embedJpg(await encode(s[i], px, level[1])), [x, y, w, h] = L.at[i]; pg.drawImage(im, { x, y, width: w, height: h }); tick?.(++n); }
  }
  return doc.save();
}
// encode(item, longEdge, quality) -> JPEG bytes. Returns {bytes, level, kept, fits}
export async function make(items, limit, encode, tick, flat = false) {
  const max = limit ? limit * MB * .985 : Infinity, hasPdf = !flat && items.some((i) => i.pdf); let last;
  const go = async (i, keep) => { const bytes = await build(items, LEVELS[i], encode, keep, tick); return { bytes, level: i, kept: keep, fits: bytes.length <= max }; };
  // Original PDF pages are kept as they are whenever they fit
  for (const i of hasPdf ? [0, 3, 6] : [0]) { let r; try { r = await go(i, hasPdf); } catch (e) { if (!hasPdf) throw e; break; } if (r.fits) return r; last = r; }
  let a = hasPdf ? 0 : 1, b = LEVELS.length - 1, good = null; while (a <= b) { const m = (a + b) >> 1, r = await go(m, false); if (r.fits) { good = r; b = m - 1; } else { last = r; a = m + 1; } } return good || (last?.level === LEVELS.length - 1 && !last.kept ? last : go(LEVELS.length - 1, false));
}

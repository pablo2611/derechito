//! Pixels: resizing, flattening, shadow removal.
use crate::geo::{dist, homography, ratio, Quad};
pub struct Image { pub data: Vec<u8>, pub w: usize, pub h: usize }
#[derive(Clone, Copy, PartialEq)]
pub enum Mode { Clean, Ink, Photo }

/// Box average down to `max` on the long side. Skips samples when the source is much larger.
pub fn shrink(d: &[u8], w: usize, h: usize, max: usize) -> Image {
    let k = (max as f64 / w.max(h) as f64).min(1.0); let (ow, oh) = (((w as f64 * k).round() as usize).max(1), ((h as f64 * k).round() as usize).max(1));
    let edge = |n: usize, o: usize, lim: usize| -> Vec<usize> { (0..=o).map(|i| (i * n / o).min(lim)).collect() }; let (ex, ey) = (edge(w, ow, w), edge(h, oh, h)); let mut out = vec![255u8; ow * oh * 4];
    for y in 0..oh { let (y0, y1) = (ey[y], ey[y + 1].max(ey[y] + 1).min(h)); for x in 0..ow { let (x0, x1) = (ex[x], ex[x + 1].max(ex[x] + 1).min(w)); let (mut s, mut n) = ([0u32; 3], 0u32);
        for j in y0..y1 { for px in d[(j * w + x0) * 4..(j * w + x1) * 4].chunks_exact(4) { s[0] += px[0] as u32; s[1] += px[1] as u32; s[2] += px[2] as u32; n += 1; } }
        let q = (y * ow + x) * 4; for c in 0..3 { out[q + c] = (s[c] / n) as u8; } } }
    Image { data: out, w: ow, h: oh }
}
pub fn light(d: &[u8]) -> Vec<f32> { d.chunks_exact(4).map(|p| 0.3 * p[0] as f32 + 0.59 * p[1] as f32 + 0.11 * p[2] as f32).collect() }
/// Running box blur, edges repeated
pub fn blur(a: &[f32], w: usize, h: usize, r: usize) -> Vec<f32> {
    let n = (2 * r + 1) as f32; let mut t = vec![0f32; a.len()];
    for (row, o) in a.chunks_exact(w).zip(t.chunks_exact_mut(w)) { let mut s = row[0] * r as f32; for i in 0..=r { s += row[i.min(w - 1)]; } for x in 0..w { o[x] = s / n; s += row[(x + r + 1).min(w - 1)] - row[x.saturating_sub(r)]; } }
    let mut s: Vec<f32> = t[..w].iter().map(|v| v * r as f32).collect(); for i in 0..=r { let j = i.min(h - 1) * w; for x in 0..w { s[x] += t[j + x]; } }
    let mut o = vec![0f32; a.len()]; for y in 0..h { let (add, sub) = ((y + r + 1).min(h - 1) * w, y.saturating_sub(r) * w); let line = &mut o[y * w..(y + 1) * w]; for x in 0..w { line[x] = s[x] / n; s[x] += t[add + x] - t[sub + x]; } } o
}
const KNOWN: [f64; 5] = [8.5 / 11.0, 8.5 / 13.0, 210.0 / 297.0, 85.6 / 54.0, 125.0 / 88.0];
/// Flattens the quad, snapping to letter, legal, A4, card or passport when it is close
pub fn warp(s: &[u8], sw: usize, sh: usize, q: &Quad, max: f64) -> Image {
    let mut r = ratio(q, sw as f64, sh as f64); if let Some(k) = KNOWN.iter().flat_map(|k| [*k, 1.0 / k]).filter(|k| (r / k - 1.0).abs() < 0.05).min_by(|a, b| (r / a - 1.0).abs().total_cmp(&(r / b - 1.0).abs())) { r = k; }
    let (wide, tall) = (dist(q[0], q[1]).max(dist(q[3], q[2])), dist(q[0], q[3]).max(dist(q[1], q[2]))); let w = wide.max(tall * r); let h = w / r; let k = (max / w.max(h)).min(1.0); let (w, h) = ((w * k).round().max(8.0) as usize, (h * k).round().max(8.0) as usize);
    let m = homography(w as f64, h as f64, q).map(|v| v as f32); let mut out = vec![255u8; w * h * 4]; let (mx, my, st) = (sw as f32 - 1.001, sh as f32 - 1.001, sw * 4);
    for y in 0..h { let yy = y as f32 + 0.5; let (a, b, c) = (m[1] * yy + m[2], m[4] * yy + m[5], m[7] * yy + 1.0);
        for (x, o) in out[y * w * 4..(y + 1) * w * 4].chunks_exact_mut(4).enumerate() { let xx = x as f32 + 0.5; let z = 1.0 / (m[6] * xx + c); let u = ((m[0] * xx + a) * z - 0.5).clamp(0.0, mx); let v = ((m[3] * xx + b) * z - 0.5).clamp(0.0, my); let (i, j) = (u as usize, v as usize); let (fx, fy) = (((u - i as f32) * 256.0) as u32, ((v - j as f32) * 256.0) as u32); let t = j * st + i * 4; let (p, n) = (&s[t..t + 8], &s[t + st..t + st + 8]);
            for c in 0..3 { let a = p[c] as u32 * (256 - fx) + p[c + 4] as u32 * fx; let b = n[c] as u32 * (256 - fx) + n[c + 4] as u32 * fx; o[c] = ((a * (256 - fy) + b * fy + 32768) >> 16) as u8; } } }
    Image { data: out, w, h }
}
struct Paper { g: [Vec<f32>; 3], w: usize, h: usize, pale: f32 }
/// Brightness of the bare paper on a coarse grid, ignoring ink and pictures
fn paper(im: &Image) -> Paper {
    let asp = im.w as f64 / im.h as f64; let gw = ((30.0 * asp.min(1.0)).round() as usize).max(4); let gh = ((30.0 * (1.0 / asp).min(1.0)).round() as usize).max(4); let mut g = [vec![0f32; gw * gh], vec![0f32; gw * gh], vec![0f32; gw * gh]]; let mut pale = 0;
    for y in 0..gh { for x in 0..gw { let (x0, x1, y0, y1) = (x * im.w / gw, (x + 1) * im.w / gw, y * im.h / gh, (y + 1) * im.h / gh); let (sx, sy) = (((x1 - x0) >> 4).max(1), ((y1 - y0) >> 4).max(1)); let mut v: Vec<[u16; 4]> = Vec::with_capacity(400);
        for j in (y0..y1).step_by(sy) { for i in (x0..x1).step_by(sx) { let p = (j * im.w + i) * 4; let c = [im.data[p] as u16, im.data[p + 1] as u16, im.data[p + 2] as u16]; v.push([c[0], c[1], c[2], c[0] + c[1] + c[2]]); } }
        if v.is_empty() { v.push([128, 128, 128, 384]); } v.sort_unstable_by_key(|p| p[3]); let n = v.len() as f32; let a = &v[((n * 0.7) as usize).min(v.len() - 1)..((n * 0.95).ceil() as usize).clamp(1, v.len())]; let a = if a.is_empty() { &v[v.len() - 1..] } else { a }; let c = [0, 1, 2].map(|k| a.iter().map(|p| p[k] as f32).sum::<f32>() / a.len() as f32);
        for k in 0..3 { g[k][y * gw + x] = c[k]; } if c[0].max(c[1]).max(c[2]) - c[0].min(c[1]).min(c[2]) < 46.0 && c[1] > 70.0 { pale += 1; } } }
    for a in g.iter_mut() { for _ in 0..3 { let c = a.clone(); for y in 0..gh as i32 { for x in 0..gw as i32 { let mut nb = [0f32; 25]; for j in -2..=2 { for i in -2..=2 { nb[((j + 2) * 5 + i + 2) as usize] = c[((y + j).clamp(0, gh as i32 - 1) * gw as i32 + (x + i).clamp(0, gw as i32 - 1)) as usize]; } } nb.sort_unstable_by(f32::total_cmp); let at = (y * gw as i32 + x) as usize; if c[at] < nb[17] * 0.86 { a[at] = nb[17]; } } } } *a = blur(a, gw, gh, 1); }
    Paper { g, w: gw, h: gh, pale: pale as f32 / (gw * gh) as f32 }
}
pub fn is_card(w: usize, h: usize) -> bool { let r = w.max(h) as f64 / w.min(h) as f64; r > 1.5 && r < 1.67 }
pub fn is_paper(im: &Image) -> bool {
    if is_card(im.w, im.h) { return false; } let s = shrink(&im.data, im.w, im.h, 500); let col = s.data.chunks_exact(4).filter(|p| p[0].max(p[1]).max(p[2]) - p[0].min(p[1]).min(p[2]) > 62).count(); paper(&s).pale > 0.8 && (col as f32) < 0.22 * (s.w * s.h) as f32
}
pub fn clean(im: &mut Image, mode: Mode) {
    if mode == Mode::Photo { let mut hist = [0u32; 256]; let mut n = 0; for p in im.data.chunks_exact(64) { hist[(0.3 * p[0] as f32 + 0.59 * p[1] as f32 + 0.11 * p[2] as f32) as usize] += 1; n += 1; } let (mut s, mut v) = (0, 255usize); while v > 0 { s += hist[v]; if s as f32 >= n as f32 * 0.04 { break; } v -= 1; } let k = (240.0 / v.max(1) as f32).clamp(1.0, 2.6); let lut: Vec<u8> = (0..256).map(|i| (i as f32 * k).min(255.0) as u8).collect(); for p in im.data.chunks_exact_mut(4) { for c in 0..3 { p[c] = lut[p[c] as usize]; } } return; }
    let p = paper(im); let (lo, hi) = if mode == Mode::Ink { (105.0, 205.0) } else { (26.0, 236.0) }; let lut: Vec<u8> = (0..1024).map(|i| (((i as f32 - lo) / (hi - lo)).clamp(0.0, 1.0) * 255.0) as u8).collect(); let (w, h) = (im.w, im.h);
    let cols: Vec<(usize, f32)> = (0..w).map(|x| { let g = ((x as f32 + 0.5) / w as f32 * p.w as f32 - 0.5).clamp(0.0, p.w as f32 - 1.001); (g as usize, g - (g as usize) as f32) }).collect(); let mut row = [vec![0f32; p.w], vec![0f32; p.w], vec![0f32; p.w]];
    for (y, line) in im.data.chunks_exact_mut(w * 4).enumerate() { let g = ((y as f32 + 0.5) / h as f32 * p.h as f32 - 0.5).clamp(0.0, p.h as f32 - 1.001); let (j, b) = (g as usize, g - (g as usize) as f32); for k in 0..3 { for i in 0..p.w { row[k][i] = p.g[k][j * p.w + i] * (1.0 - b) + p.g[k][(j + 1) * p.w + i] * b; } }
        for (px, &(i, a)) in line.chunks_exact_mut(4).zip(&cols) { let v = [0, 1, 2].map(|k| px[k] as f32 * 250.0 / (row[k][i] * (1.0 - a) + row[k][i + 1] * a).max(40.0)); if mode == Mode::Ink { let l = lut[((0.3 * v[0] + 0.59 * v[1] + 0.11 * v[2]) as usize).min(1023)]; px[0] = l; px[1] = l; px[2] = l; } else { for k in 0..3 { px[k] = lut[(v[k] as usize).min(1023)]; } } } }
}

//! Plane geometry: hulls, quadrilaterals, perspective.
pub type P = [f64; 2];
pub type Quad = [P; 4];

pub fn cross(o: P, a: P, b: P) -> f64 { (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]) }
pub fn dist(a: P, b: P) -> f64 { (a[0] - b[0]).hypot(a[1] - b[1]) }
pub fn area(q: &[P]) -> f64 {
    (0..q.len()).map(|i| { let (a, b) = (q[i], q[(i + 1) % q.len()]); a[0] * b[1] - a[1] * b[0] }).sum::<f64>().abs() / 2.0
}
pub fn centre(q: &Quad) -> P { [q.iter().map(|p| p[0]).sum::<f64>() / 4.0, q.iter().map(|p| p[1]).sum::<f64>() / 4.0] }

/// Where line ab meets line cd
pub fn meet(a: P, b: P, c: P, d: P) -> Option<P> {
    let x = (a[0] - b[0]) * (c[1] - d[1]) - (a[1] - b[1]) * (c[0] - d[0]);
    if x.abs() < 1e-6 { return None; }
    let (p, q) = (a[0] * b[1] - a[1] * b[0], c[0] * d[1] - c[1] * d[0]);
    Some([(p * (c[0] - d[0]) - (a[0] - b[0]) * q) / x, (p * (c[1] - d[1]) - (a[1] - b[1]) * q) / x])
}
pub fn hull(mut p: Vec<P>) -> Vec<P> {
    p.sort_by(|a, b| a[0].total_cmp(&b[0]).then(a[1].total_cmp(&b[1])));
    let half = |it: &mut dyn Iterator<Item = &P>| {
        let mut o: Vec<P> = Vec::new();
        for v in it { while o.len() > 1 && cross(o[o.len() - 2], o[o.len() - 1], *v) <= 0.0 { o.pop(); } o.push(*v); }
        o.pop(); o
    };
    let mut a = half(&mut p.iter()); a.extend(half(&mut p.iter().rev())); a
}
/// Removes the hull side that adds the least area until four are left
pub fn to_quad(mut p: Vec<P>) -> Option<Quad> {
    while p.len() > 4 {
        let n = p.len(); let mut best: Option<(f64, usize, P)> = None;
        for i in 0..n {
            let (a, b, c, d) = (p[(i + n - 1) % n], p[i], p[(i + 1) % n], p[(i + 2) % n]);
            let Some(x) = meet(a, b, c, d) else { continue };
            if cross(b, c, x) > 0.0 || (x[0] - b[0]) * (b[0] - a[0]) + (x[1] - b[1]) * (b[1] - a[1]) < 0.0 { continue; }
            let s = area(&[b, x, c]); if best.map_or(true, |t| s < t.0) { best = Some((s, i, x)); }
        }
        let (_, i, x) = best?; p[i] = x; p.remove((i + 1) % n);
    }
    p.try_into().ok()
}
/// Top-left, top-right, bottom-right, bottom-left
pub fn order(q: Quad) -> Quad {
    let c = centre(&q); let mut a = q;
    a.sort_by(|u, v| (u[1] - c[1]).atan2(u[0] - c[0]).total_cmp(&(v[1] - c[1]).atan2(v[0] - c[0])));
    let k = (0..4).min_by(|&i, &j| (a[i][0] + a[i][1]).total_cmp(&(a[j][0] + a[j][1]))).unwrap();
    [a[k], a[(k + 1) % 4], a[(k + 2) % 4], a[(k + 3) % 4]]
}
pub fn convex(q: &Quad) -> bool {
    let s: Vec<f64> = (0..4).map(|i| cross(q[i], q[(i + 1) % 4], q[(i + 2) % 4])).collect();
    s.iter().all(|v| *v > 0.0) || s.iter().all(|v| *v < 0.0)
}
/// Rectangle w x h onto the quad
pub fn homography(w: f64, h: f64, q: &Quad) -> [f64; 8] {
    let [[x0, y0], [x1, y1], [x2, y2], [x3, y3]] = *q;
    let (a, b, c) = (x1 - x2, x3 - x2, x0 - x1 + x2 - x3); let (d, e, f) = (y1 - y2, y3 - y2, y0 - y1 + y2 - y3);
    let det = a * e - b * d; let (g, i) = ((c * e - b * f) / det, (a * f - c * d) / det);
    [(x1 - x0 + g * x1) / w, (x3 - x0 + i * x3) / h, x0, (y1 - y0 + g * y1) / w, (y3 - y0 + i * y3) / h, y0, g / w, i / h]
}
/// Real proportions of a rectangle seen in perspective (Zhang and He)
pub fn ratio(q: &Quad, w: f64, h: f64) -> f64 {
    let v: Vec<[f64; 3]> = q.iter().map(|p| [p[0] - w / 2.0, p[1] - h / 2.0, 1.0]).collect(); let (a, b, d, c) = (v[0], v[1], v[2], v[3]);
    let x = |p: [f64; 3], r: [f64; 3]| [p[1] * r[2] - p[2] * r[1], p[2] * r[0] - p[0] * r[2], p[0] * r[1] - p[1] * r[0]];
    let dot = |p: [f64; 3], r: [f64; 3]| p[0] * r[0] + p[1] * r[1] + p[2] * r[2];
    let plain = dist(q[0], q[1]).max(dist(q[3], q[2])) / dist(q[0], q[3]).max(dist(q[1], q[2]));
    let (k2, k3) = (dot(x(a, d), c) / dot(x(b, d), c), dot(x(a, d), b) / dot(x(c, d), b));
    let n = |k: f64, u: [f64; 3]| [k * u[0] - a[0], k * u[1] - a[1], k * u[2] - a[2]]; let (n2, n3) = (n(k2, b), n(k3, c));
    let z = n2[2] * n3[2]; let f2 = -(n2[0] * n3[0] + n2[1] * n3[1]) / z; let l = w.max(h);
    let f = if z.abs() > 0.002 && f2 > (l * 0.6).powi(2) && f2 < (l * 0.95).powi(2) { f2 } else { (l * 0.75).powi(2) };
    let s = |m: [f64; 3]| (m[0] * m[0] + m[1] * m[1]) / f + m[2] * m[2]; let r = (s(n2) / s(n3)).sqrt();
    if r > plain * 0.5 && r < plain * 2.0 { r } else { plain }
}

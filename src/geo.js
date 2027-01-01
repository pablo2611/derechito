export const full = (s) => [[0, 0], [s.width, 0], [s.width, s.height], [0, s.height]];
export const convex = (q) => { const s = q.map((p, i) => { const a = q[(i + 1) % 4], b = q[(i + 2) % 4]; return Math.sign((a[0] - p[0]) * (b[1] - p[1]) - (a[1] - p[1]) * (b[0] - p[0])); }); return s.every((v) => v && v === s[0]); };
export const isCard = (w, h) => { const r = Math.max(w, h) / Math.min(w, h); return r > 1.5 && r < 1.67; };
// Unit square onto a quad, as rows of a 3x3 matrix
export function unitTo([[x0, y0], [x1, y1], [x2, y2], [x3, y3]]) { const a = x1 - x2, b = x3 - x2, c = x0 - x1 + x2 - x3, d = y1 - y2, e = y3 - y2, f = y0 - y1 + y2 - y3, D = a * e - b * d, g = (c * e - b * f) / D, h = (a * f - c * d) / D; return [x1 - x0 + g * x1, x3 - x0 + h * x3, x0, y1 - y0 + g * y1, y3 - y0 + h * y3, y0, g, h, 1]; }

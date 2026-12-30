// Gör om en ritning från banbyggaren till samma format som spelets riktiga banor.
// Ritning: { namn, kl, varv, rikt, start: [x, z], pts: [[x, z, bredd, höjd]], trad: [[x, z]], grus: [[x, z, r]], dack: [[x1, z1, x2, z2]], hus: [[x1, z1, x2, z2, djup]] }
const { hypot, min, max, abs, round, ceil, floor, sqrt } = Math, cl = (v, a, b) => v < a ? a : v > b ? b : v;
// mjuk sluten kurva genom punkterna
export function kurva(P, del = 14) {
  const n = P.length, ut = []; for (let i = 0; i < n; i++) { const a = P[(i + n - 1) % n], b = P[i], c = P[(i + 1) % n], d = P[(i + 2) % n], t = (p, q) => max(.01, sqrt(hypot(p[0] - q[0], p[1] - q[1]))), t1 = t(a, b), t2 = t1 + t(b, c), t3 = t2 + t(c, d);
    for (let e = 0; e < del; e++) { const s = e / del, u = t1 + (t2 - t1) * s, m = [0, 1].map(k => { const A1 = ((t1 - u) * a[k] + u * b[k]) / t1, A2 = ((t2 - u) * b[k] + (u - t1) * c[k]) / (t2 - t1), A3 = ((t3 - u) * c[k] + (u - t2) * d[k]) / (t3 - t2), B1 = ((t2 - u) * A1 + u * A2) / t2, B2 = ((t3 - u) * A2 + (u - t1) * A3) / (t3 - t1); return ((t2 - u) * B1 + (u - t1) * B2) / (t2 - t1); }), g = s * s * (3 - 2 * s); ut.push([m[0], m[1], b[2] + (c[2] - b[2]) * g, b[3] + (c[3] - b[3]) * g, i + s]); } }
  return ut;
}
// jämna steg på ungefär två meter, från startlinjen och i körriktningen
export function steglinje(D) {
  let C = kurva(D.pts); if (D.rikt < 0) C.reverse(); let b = 0, bd = 1e9; C.forEach((p, i) => { const d = hypot(p[0] - D.start[0], p[1] - D.start[1]); if (d < bd) { bd = d; b = i; } }); C = [...C.slice(b), ...C.slice(0, b)]; C.push(C[0]);
  const S = [0]; for (let i = 1; i < C.length; i++) S.push(S[i - 1] + hypot(C[i][0] - C[i - 1][0], C[i][1] - C[i - 1][1])); const L = S.at(-1), n = max(40, round(L / 2)), ut = []; let k = 0; for (let i = 0; i < n; i++) { const s = L * i / n; while (S[k + 1] < s) k++; const f = (s - S[k]) / max(1e-6, S[k + 1] - S[k]); ut.push([0, 1, 2, 3].map(q => C[k][q] + (C[k + 1][q] - C[k][q]) * f)); }
  return { P: ut, L };
}
// snabbaste linjen: så lite kurva som möjligt inom banans bredd
export function linje(P) {
  const n = P.length, o = new Float64Array(n), T = P.map((p, i) => { const a = P[(i + n - 1) % n], b = P[(i + 1) % n], l = hypot(b[0] - a[0], b[1] - a[1]) || 1; return [(b[0] - a[0]) / l, (b[1] - a[1]) / l]; }), g = P.map(p => max(.2, p[2] / 2 - 1.15)), X = i => P[i][0] + T[i][1] * o[i], Z = i => P[i][1] - T[i][0] * o[i];
  for (const [k, m] of [[10, 60], [6, 80], [3, 120], [2, 160], [1, 120]]) for (let r = 0; r < m; r++) for (let i = 0; i < n; i++) { const a = (i + n - k) % n, b = (i + k) % n, c = (i + 2 * n - 2 * k) % n, d = (i + 2 * k) % n, x = (4 * (X(a) + X(b)) - X(c) - X(d)) / 6, z = (4 * (Z(a) + Z(b)) - Z(c) - Z(d)) / 6; o[i] = cl(o[i] + .6 * ((x - X(i)) * T[i][1] - (z - Z(i)) * T[i][0]), -g[i], g[i]); }
  return o;
}
export function ram(D, P) { let a = 1e9, b = 1e9, c = -1e9, d = -1e9; const t = (x, z) => { a = min(a, x); b = min(b, z); c = max(c, x); d = max(d, z); }; P.forEach(p => t(p[0], p[1])); D.trad.forEach(p => t(...p)); D.hus.concat(D.dack).forEach(p => { t(p[0], p[1]); t(p[2], p[3]); }); D.grus.forEach(p => t(p[0], p[1])); const q = 8; a = floor((a - 90) / q) * q; b = floor((b - 90) / q) * q; return { x0: a, z0: b, W: ceil((c + 90 - a) / q) * q, H: ceil((d + 90 - b) / q) * q }; }
export const husform = h => { const l = hypot(h[2] - h[0], h[3] - h[1]) || 1, nx = -(h[3] - h[1]) / l * h[4], nz = (h[2] - h[0]) / l * h[4]; return [[h[0], h[1]], [h[2], h[3]], [h[2] + nx, h[3] + nz], [h[0] + nx, h[1] + nz]]; };
export function tillBana(D, id = 'egen', snabb = false) {
  const { P, L } = steglinje(D), n = P.length, R = ram(D, P), q = 8, nx = R.W / q + 1, ny = R.H / q + 1, h = [], o = snabb ? new Float64Array(n) : linje(P), sn = P.reduce((a, p) => a + p[3], 0) / n, platt = P.every(p => abs(p[3] - P[0][3]) < .01);
  // marken följer banans höjd nära asfalten och planar ut längre bort
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { if (platt) { h.push(round(P[0][3] * 100)); continue; } const x = R.x0 + i * q, z = R.z0 + j * q; let w = 1 / (70 * 70) ** 2 * 8, s = w * sn; for (let k = 0; k < n; k += 2) { const d = (P[k][0] - x) ** 2 + (P[k][1] - z) ** 2 + 20, v = 1 / (d * d); w += v; s += v * P[k][3]; } h.push(round(s / w * 100)); }
  const f = v => round(v * 100) / 100, p = []; P.forEach((c, i) => p.push(f(c[0]), f(-c[1]), f(c[2]), f(o[i])));
  return { ext: [R.x0, -(R.z0 + R.H), R.W, R.H], q, nx, ny, h, trad: D.trad.flatMap(t => [f(t[0]), f(-t[1])]), dack: D.dack.map(d => [f(d[0]), f(-d[1]), f(d[2]), f(-d[3])]), hus: D.hus.map(u => husform(u).flatMap(c => [f(c[0]), f(-c[1])])), rac: [], spar: { [id]: { p } }, langd: L };
}

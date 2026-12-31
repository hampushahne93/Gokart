// Kartens fysik: styrning med slipvinklar, grepp per underlag, krockar mot hinder och andra kartar
import { bilsteg, bilstart } from './bilfysik.js';
const { sin, cos, atan2, atan, hypot, abs, min, max, sign, PI, sqrt, exp } = Math, cl = (v, a, b) => v < a ? a : v > b ? b : v;
export const DT = 1 / 120, G = 9.81;
export const KLASS = [
  { namn: 'Hyrkart', sub: '80 km/h, snäll och lätt att köra', topp: 22.6, acc: 4.6, mu: 1.45, brk: 8.2 },
  { namn: 'Racerkart', sub: '125 km/h, kräver känsla', topp: 34.8, acc: 7.6, mu: 1.95, brk: 11.5 }
];
for (const k of KLASS) { k.c0 = .35; k.c2 = .0022; k.P = (k.c0 + k.c2 * k.topp ** 2) * k.topp; if (k.P < k.acc * 9) { k.c2 = (k.acc * 8.5 / k.topp - k.c0) / k.topp ** 2; k.P = (k.c0 + k.c2 * k.topp ** 2) * k.topp; } }
export const YTA = [ // asfalt, kerb, gräs, grus
  { mu: 1, rull: 0, luft: 0 }, { mu: .93, rull: .5, luft: 0 }, { mu: .50, rull: 1.5, luft: .13 }, { mu: .46, rull: 2.6, luft: .24 }];
export const nyKart = (s, kl) => (kl.bil ? bilstart : q => q)({ x: s.x, z: s.z, yaw: s.yaw, u: 0, v: 0, r: 0, st: 0, gas: 0, br: 0, i: s.i, prog: 0, yta: 0, slip: 0, kl, tow: 0, smack: 0, rev: 0, lat: 0, fard: 0 });
const A = .54, B = .52, K2 = .42, curve = a => sin(1.45 * atan(7.2 * a)) ;
// in: st -1..1 (vänster +), gas 0..1, br 0..1, hb handbroms
export function steg(k, inp, K, dt, yta) {
  if (k.kl.bil) return bilsteg(k, inp, K, dt, yta, YTA); const C = k.kl, sp = hypot(k.u, k.v), Y = YTA[k.yta = yta], dos = K?.b ? K.dosera(k) : 0, mer = dos ? 1 + min(.6, max(0, dos * k.u * k.r) / (G * G)) : 1, mu = C.mu * Y.mu * mer; k.gas += cl(inp.gas - k.gas, -9 * dt, 6 * dt); k.br += cl(inp.br - k.br, -12 * dt, 9 * dt);
  const lim = min(.50, .075 + 1.12 * (C.mu * mer * G + abs(dos)) * (A + B) / max(20, sp * sp) + .035), hj = inp.analog || sp < 5 ? 0 : cl(atan2(k.v - B * k.r, max(4, k.u)), -.5, .5), ov = sign(hj) * max(0, abs(hj) - .085) * (inp.hjalp ?? 1), mal = cl(inp.st * lim + ov * .95, -.5, .5), hast = (inp.analog ? 5.5 : 2.5 * (inp.kans ?? 1)) * dt * (abs(mal) < abs(k.st) || mal * k.st < 0 ? 1.9 : 1); k.st += cl(mal - k.st, -hast, hast);
  let ax = 0; const u = k.u; if (k.gas > 0 && u > -.5) ax += k.gas * min(C.acc, C.P / max(u, 1)) * (1 - min(.55, abs(ov) * 3)); let bra = 0; if (k.br > 0) { if (u > .4) bra = k.br * C.brk * min(1, Y.mu * 1.1); else ax -= k.br * 2.4 * (u > -4.5 ? 1 : 0); k.rev = u < .4 ? 1 : 0; } else k.rev = 0;
  const drag = (C.c0 + Y.rull + (C.c2 * (1 - k.tow * .38) * abs(u) + Y.luft) * abs(u)); if (abs(u) > .02) ax -= sign(u) * min(drag + bra, abs(u) / dt * .9); const lutn = K ? K.lut?.(k) ?? 0 : 0; ax -= lutn;
  if (sp < 2.2) { const r = u * Math.tan(k.st) / (A + B); k.r += (r - k.r) * min(1, 14 * dt); k.v += (r * B * .6 - k.v) * min(1, 14 * dt); k.u += ax * dt; k.slip = 0; }
  else { const au = max(abs(u), 1.4), af = k.st * sign(u || 1) - atan2(k.v + A * k.r, au), ar = -atan2(k.v - B * k.r, au), gn = mu * G, lon = cl((abs(ax) + (bra ? 0 : 0)) / (gn * 1.15), 0, .93), cirk = sqrt(1 - lon * lon * (bra > 0 ? .30 : .16)); const Ff = gn * .485 * curve(af), Fr = gn * .545 * curve(ar) * cirk * (inp.hb ? .55 : 1);
    const lat = Ff * cos(k.st) + Fr; k.v += (lat + dos - u * k.r) * dt; k.u += (ax - Ff * sin(k.st) * .55 + k.v * k.r) * dt; k.r += ((A * Ff * cos(k.st) - B * Fr) / K2 - k.r * .9) * dt; k.slip = max(abs(ar), abs(af) * .7) * min(1, sp / 6); k.lat = lat; }
  k.yaw += k.r * dt; const s = sin(k.yaw), c = cos(k.yaw); k.x += (k.u * s + k.v * c) * dt; k.z += (k.u * c - k.v * s) * dt; k.fard = sp; if (k.smack > 0) k.smack = max(0, k.smack - dt * 3);
}
export const RAD = .60, OFF = .42;
const KC = [OFF, -OFF], cirk = k => k.kl?.cir || KC, radie = k => k.kl?.rad || RAD;
const stot = (k, px, pz, nx, nz, dj, e, fr) => { const J = k.kl.J || .55; // knuff ut och studs i punkten p, n pekar mot karten
  k.x += nx * dj; k.z += nz * dj; const s = sin(k.yaw), c = cos(k.yaw); let vx = k.u * s + k.v * c, vz = k.u * c - k.v * s; const rx = px - k.x, rz = pz - k.z, wx = vx + k.r * rz, wz = vz - k.r * rx, vn = wx * nx + wz * nz; if (vn >= 0) return 0;
  const rn = rz * nx - rx * nz, j = -(1 + e) * vn / (1 + rn * rn / J); vx += j * nx; vz += j * nz; k.r = cl(k.r + j * rn / J * .5, -5, 5); const tx = -nz, tz = nx, vt = vx * tx + vz * tz, d = cl(vt, -fr * j, fr * j); vx -= d * tx; vz -= d * tz; k.u = vx * s + vz * c; k.v = vx * c - vz * s; return -vn;
};
export function hinder(k, K) { let hit = 0, typ = 0; const s = sin(k.yaw), c = cos(k.yaw); for (const q of cirk(k)) { const x = k.x + s * q, z = k.z + c * q, L = K.hinder(x, z); if (!L) continue; for (const g of L) { const dx = g[2] - g[0], dz = g[3] - g[1], l2 = dx * dx + dz * dz, t = l2 ? cl(((x - g[0]) * dx + (z - g[1]) * dz) / l2, 0, 1) : 0, cx = g[0] + dx * t, cz = g[1] + dz * t, ex = x - cx, ez = z - cz, d = hypot(ex, ez), R = radie(k) + g[4]; if (d < R && d > 1e-4) { const v = stot(k, cx, cz, ex / d, ez / d, R - d, g[5] ? .10 : .22, g[5] ? .55 : .3); if (v > hit) { hit = v; typ = g[5]; } } } } if (hit > 1) k.smack = min(1, hit / 9); return hit > .6 ? [hit, typ] : null; }
// krock mellan två kartar; del = hur stor del av knuffen a tar (1 = b styrs av någon annan)
export function krock(a, b, fast) { const stor = a.kl?.bil, gr = stor ? 5.2 : 2.4; if (abs(a.x - b.x) > gr || abs(a.z - b.z) > gr) return 0; let hit = 0; const Ja = stor ? 1 / (1 + a.kl.J) : .35; const sa = sin(a.yaw), ca = cos(a.yaw), sb = sin(b.yaw), cb = cos(b.yaw); for (const p of cirk(a)) for (const q of cirk(b)) { const ax = a.x + sa * p, az = a.z + ca * p, bx = b.x + sb * q, bz = b.z + cb * q, dx = ax - bx, dz = az - bz, d = hypot(dx, dz), R = radie(a) + radie(b) - .06; if (d >= R || d < 1e-4) continue; const nx = dx / d, nz = dz / d, pen = R - d;
    let avx = a.u * sa + a.v * ca, avz = a.u * ca - a.v * sa, bvx = b.u * sb + b.v * cb, bvz = b.u * cb - b.v * sb; const vn = (avx - bvx) * nx + (avz - bvz) * nz; const del = fast ? .85 : .5; a.x += nx * pen * del; a.z += nz * pen * del; if (!fast) { b.x -= nx * pen * .5; b.z -= nz * pen * .5; }
    if (vn < 0) { const ma = a.kl?.m, mb = b.kl?.m, an = ma && mb ? 2 * mb / (ma + mb) : 1, j = -vn * .62 * an, jb = -vn * .62 * (2 - an); avx += nx * j; avz += nz * j; a.u = avx * sa + avz * ca; a.v = avx * ca - avz * sa; const rn = (ca * p) * nx - (sa * p) * nz; a.r = cl(a.r + rn * j * Ja, -4, 4); if (!fast) { bvx -= nx * jb; bvz -= nz * jb; b.u = bvx * sb + bvz * cb; b.v = bvx * cb - bvz * sb; const rb = (cb * q) * nx - (sb * q) * nz; b.r = cl(b.r - rb * j * Ja, -4, 4); } hit = max(hit, -vn); } } return hit; }
// var på banan är karten? uppdaterar framsteg och ger underlag
export function lage(k, K, grus) { const q = K.near(k.x, k.z, k.i), n = K.n; let d = q.i - k.i; if (d > n / 2) d -= n; if (d < -n / 2) d += n; if (q.d < K.w[q.i] / 2 + 14) { k.prog += d; k.i = q.i; } k.sida = q.lat; k.fel = q.d > K.w[q.i] / 2 + 14 || k.fel && d === 0 && q.d > K.w[q.i] / 2 + 12; const a = abs(q.lat), h = K.w[q.i] / 2; if (a < h - .1) return 0; if (a < h + .85 && (q.lat > 0 ? K.kL : K.kR)[q.i]) return 1; return grus ? grus(k.x, k.z) : 2; }
export const varv = (k, K) => Math.floor(k.prog / K.n);

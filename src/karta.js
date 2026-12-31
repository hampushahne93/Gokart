// Banorna: höjder, mittlinje, bredd och hinder. Används både på servern och i webbläsaren.
import EGNA from './egna.json' with { type: 'json' };
export const BANOR = [
  { id: 'gelk', karta: 'gel', namn: 'Gelleråsen', sub: 'Kartingbanan', ort: 'Karlskoga', langd: 1257, varv: 5, race: 1, om: 'Sveriges längsta tävlingsbana för karting, med Prinskurvan.', kurvor: [[372, 'Hårnålen'], [455, 'Stora hårnålen'], [585, 'Esset'], [805, 'Prinskurvan'], [955, 'Ljungdahls'], [1080, 'Depåkurvan']] },
  { id: 'ore', karta: 'ore', namn: 'Örebro', sub: 'Örebro Motorstadion', ort: 'Örebro', langd: 720, varv: 6, race: 0, om: 'Kort, tajt och teknisk. Hårnålarna kommer slag i slag.', kurvor: [] },
  { id: 'kal', karta: 'kal', namn: 'Kalmar', sub: 'Skogstorps Motorarena', ort: 'Kalmar', langd: 1180, varv: 5, race: 0, om: 'Den nya sträckningen från 2023, med lång bågnad raksträcka.', kurvor: [] },
  { id: 'manl', karta: 'man', namn: 'Mantorp Park', sub: 'Långa banan', ort: 'Mantorp', langd: 3106, varv: 3, race: 1, om: 'Den stora racerbanan. Full gas länge, sedan sen broms.', kurvor: [[205, 'Startkurvan'], [545, 'Pariserkurvan'], [800, 'Snabba böjen'], [985, 'Chikanen'], [2040, 'Mjölbykurvan'], [2300, 'Krönet'], [2600, 'Hårnålen'], [2895, 'Depåkurvan']] },
  { id: 'mank', karta: 'man', namn: 'Mantorp Park', sub: 'Korta banan', ort: 'Mantorp', langd: 1868, varv: 4, race: 1, om: 'Startkurvan, Parisern och chikanen, sedan direkt tillbaka.', kurvor: [[205, 'Startkurvan'], [545, 'Pariserkurvan'], [800, 'Snabba böjen'], [985, 'Chikanen']] },
  { id: 'gels', karta: 'gel', namn: 'Gelleråsen', sub: 'Stora banan', ort: 'Karlskoga', langd: 2350, varv: 3, race: 1, om: 'Hela Gelleråsen Arena, samma bana som STCC kör.', kurvor: [[460, 'Trösen'], [680, 'Esset'], [1195, 'Ejes kurva'], [1570, 'Hårnålen'], [1790, 'Dubbelknixen'], [2060, 'Depåkurvan']] },
  { id: 'gelh', karta: 'gel', namn: 'Gelleråsen', sub: 'Hyrkartbanan', ort: 'Karlskoga', langd: 620, varv: 7, race: 0, om: 'Den lilla banan bredvid. Smal och full av kringelkrokar.', kurvor: [] },
  { id: 'rud', karta: 'rud', namn: 'Rudskogen', sub: 'Stora banan', ort: 'Rakkestad', langd: 3254, varv: 3, race: 1, bil: 1, om: 'Norges stora racerbana. Fjorton kurvor och runt 40 meters höjdskillnad.', kurvor: [] },
  { id: 'rudk', karta: 'rud', namn: 'Rudskogen', sub: 'Gokartbanan', ort: 'Rakkestad', langd: 1191, varv: 5, race: 1, om: 'Kartingbanan mitt på området, med långa svepande kurvor.', kurvor: [] },
  { id: 'lin', karta: 'lin', namn: 'Linköping', sub: 'Racerbanan, Sviestad', ort: 'Linköping', langd: 2140, varv: 4, race: 1, bil: 1, om: 'Linköpings Motorstadion. En lång raka och ett tvärt esse.', kurvor: [] },
  { id: 'link', karta: 'lin', namn: 'Linköping', sub: 'Gokartbanan, Sviestad', ort: 'Linköping', langd: 983, varv: 5, race: 0, om: 'Kartbanan innanför racerbanan. Tät och rytmisk.', kurvor: [] },
  ...EGNA // ritade i banbyggaren
];
export const BANA = Object.fromEntries(BANOR.map(b => [b.id, b]));
const { hypot, min, max, floor, abs, round, sqrt } = Math, cl = (v, a, b) => v < a ? a : v > b ? b : v;
// Världen: x österut, z söderut, y uppåt
export class Karta {
  constructor(j, id, rev) {
    this.id = id; this.karta = BANA[id].karta; this.rev = !!rev; [this.x0, , this.W, this.H] = j.ext; this.z0 = -(j.ext[1] + j.ext[3]); this.q = j.q; this.nx = j.nx; this.ny = j.ny; this.h = Float32Array.from(j.h, v => v / 100); this.j = j;
    let p = j.spar[id].p; this.n = p.length / 4; const n = this.n; this.x = new Float32Array(n); this.z = new Float32Array(n); this.w = new Float32Array(n); this.o = new Float32Array(n);
    for (let i = 0; i < n; i++) { const k = rev ? (n - i) % n : i; this.x[i] = p[k * 4]; this.z[i] = -p[k * 4 + 1]; this.w[i] = p[k * 4 + 2]; this.o[i] = rev ? -p[k * 4 + 3] : p[k * 4 + 3]; }
    // egna banor kan ha doserade kurvor (lutning tvärs banan, + = vänstersidan högre) och egna kerbar
    const sp = j.spar[id]; if (sp.b) { this.b = new Float32Array(n); for (let i = 0; i < n; i++) this.b[i] = rev ? -sp.b[(n - i) % n] : sp.b[i]; } if (sp.kl) this.egna = [sp.kl, sp.kr].map(R => { const S = new Uint8Array(n); for (const [a, l] of R) for (let q = 0; q < l; q++) { const i = (a + q) % n; S[rev ? (n - i) % n : i] = 1; } return S; }); if (this.egna && rev) this.egna.reverse();
    this.tx = new Float32Array(n); this.tz = new Float32Array(n); this.s = new Float32Array(n + 1); this.k = new Float32Array(n);
    for (let i = 0; i < n; i++) { const a = (i + n - 1) % n, b = (i + 1) % n, dx = this.x[b] - this.x[a], dz = this.z[b] - this.z[a], l = hypot(dx, dz); this.tx[i] = dx / l; this.tz[i] = dz / l; this.s[i + 1] = this.s[i] + hypot(this.x[b] - this.x[i], this.z[b] - this.z[i]); } this.len = this.s[n];
    for (let i = 0; i < n; i++) { const a = (i + n - 2) % n, b = (i + 2) % n; this.k[i] = (this.tz[a] * this.tx[b] - this.tx[a] * this.tz[b]) / (this.len / n * 4); }
    // linje att köra (vänster = +: vänster om färdriktningen är (tz, -tx))
    this.lx = new Float32Array(n); this.lz = new Float32Array(n); for (let i = 0; i < n; i++) { this.lx[i] = this.x[i] + this.tz[i] * this.o[i]; this.lz[i] = this.z[i] - this.tx[i] * this.o[i]; }
    this.lk = new Float32Array(n); for (let i = 0; i < n; i++) { const a = (i + n - 2) % n, b = (i + 2) % n, ax = this.lx[i] - this.lx[a], az = this.lz[i] - this.lz[a], bx = this.lx[b] - this.lx[i], bz = this.lz[b] - this.lz[i], cr = az * bx - ax * bz, d = hypot(ax, az) * hypot(bx, bz) * hypot(ax + bx, az + bz); this.lk[i] = 2 * cr / d; }
    this.kerbs = this.kerb(); this.bygg(j);
  }
  height(x, z) { // mjuk yta mellan mätpunkterna
    const u = cl((x - this.x0) / this.q, 0, this.nx - 1.001), v = cl((z - this.z0) / this.q, 0, this.ny - 1.001), i = floor(u), j = floor(v), f = u - i, g = v - j, nx = this.nx, ny = this.ny, h = this.h; const w = t => { const a = t * t, b = a * t; return [(1 - 3 * t + 3 * a - b) / 6, (4 - 6 * a + 3 * b) / 6, (1 + 3 * t + 3 * a - 3 * b) / 6, b / 6]; }, a = w(f), b = w(g); let s = 0;
    for (let q = 0; q < 4; q++) { const r = cl(j - 1 + q, 0, ny - 1) * nx; for (let p = 0; p < 4; p++) s += b[q] * a[p] * h[r + cl(i - 1 + p, 0, nx - 1)]; } return s;
  }
  // doserad kurva: tyngdkraften åt vänster för den som står i läget q
  dosera(q) { const s = Math.sin(q.yaw), c = Math.cos(q.yaw), d = (this.height(q.x + c, q.z - s) - this.height(q.x - c, q.z + s)) / 2; return -9.81 * d / sqrt(1 + d * d); }
  // närmaste punkt på banan nära senaste läget: { i, f, lat }
  near(x, z, i0, win = 10) { const n = this.n; let b = i0, bd = 1e9; if (i0 == null) { b = 0; for (let i = 0; i < n; i++) { const d = (this.x[i] - x) ** 2 + (this.z[i] - z) ** 2; if (d < bd) { bd = d; b = i; } } } else for (let q = -win; q <= win; q++) { const i = (i0 + q + n) % n, d = (this.x[i] - x) ** 2 + (this.z[i] - z) ** 2; if (d < bd) { bd = d; b = i; } }
    const dx = x - this.x[b], dz = z - this.z[b]; return { i: b, f: dx * this.tx[b] + dz * this.tz[b], lat: dx * this.tz[b] - dz * this.tx[b], d: sqrt(bd) }; }
  // kerbar: insidan i kurvorna och ut på raksträckan
  kerb() { if (this.egna) return [this.kL, this.kR] = this.egna; const n = this.n, L = new Uint8Array(n), R = new Uint8Array(n), st = this.len / n; for (let i = 0; i < n; i++) { const k = this.k[i]; if (abs(k) > .022) { (k > 0 ? L : R)[i] = 1; } } const ut = []; for (let i = 0; i < n; i++) { const a = this.k[i], b = this.k[(i + 1) % n]; if (abs(a) > .02 && abs(b) <= .02) for (let q = 1; q < 14 / st; q++) (a > 0 ? R : L)[(i + q) % n] = 1; }
    for (const S of [L, R]) { const r = []; let s = 0; while (s < n && S[s]) s++; for (let q = 0; q < n; q++) { const i = (s + q) % n; if (!S[i]) continue; const c = [i]; while (S[(i + c.length) % n] && c.length < n) c.push((i + c.length) % n); q += c.length; if (c.length * st < 7) for (const e of c) S[e] = 0; } } this.kL = L; this.kR = R; return [L, R]; }
  bygg(j) {
    const S = []; this.rac = []; this.dack = []; this.hus = j.hus.map(h => { const r = []; for (let i = 0; i < h.length; i += 2) r.push([h[i], -h[i + 1]]); return r; }); const fri = (x, z, m) => { const q = this.near(x, z); return q.d > this.w[q.i] / 2 + m; };
    for (const r of j.rac) { let c = []; const fl = () => { if (c.length > 1) this.rac.push(c); c = []; }; for (let i = 0; i + 3 < r.length; i += 2) { const ax = r[i], az = -r[i + 1], bx = r[i + 2], bz = -r[i + 3], l = hypot(bx - ax, bz - az), m = max(1, round(l / 4)); for (let q = i ? 1 : 0; q <= m; q++) { const x = ax + (bx - ax) * q / m, z = az + (bz - az) * q / m; if (fri(x, z, 1.6)) { const e = c.at(-1); if (!e || hypot(e[0] - x, e[1] - z) > .4) c.push([x, z]); } else fl(); } } fl(); }
    for (const r of this.rac) for (let i = 1; i < r.length; i++) S.push([...r[i - 1], ...r[i], .18, 0]);
    for (const d of j.dack) { const a = [d[0], -d[1]], b = [d[2], -d[3]]; if (fri(...a, 1.4) && fri(...b, 1.4) && fri((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 1.4)) { this.dack.push([...a, ...b]); S.push([...a, ...b, .42, 1]); } }
    // däckbarriärer på utsidan av de tvära kurvorna
    const n = this.n, st = this.len / n; let last = -99; for (let i = 0; i < n; i++) { if (abs(this.k[i]) < .045 || i - last < 26 / st) continue; let b = i; for (let q = 0; q < 22 / st; q++) if (abs(this.k[(i + q) % n]) > abs(this.k[b])) b = (i + q) % n; last = i; const sd = this.k[b] > 0 ? -1 : 1, P = []; for (let q = -5; q <= 5; q++) { const e = (b + q + n) % n, r = this.w[e] / 2 + 7.5; P.push([this.x[e] + sd * this.tz[e] * r, this.z[e] - sd * this.tx[e] * r]); } if (P.every(p => fri(...p, 6)) && P.every(p => this.hus.every(h => hypot(h[0][0] - p[0], h[0][1] - p[1]) > 16)) && !S.some(s => hypot((s[0] + s[2]) / 2 - P[5][0], (s[1] + s[3]) / 2 - P[5][1]) < 12)) for (let q = 1; q < P.length; q++) { this.dack.push([...P[q - 1], ...P[q]]); S.push([...P[q - 1], ...P[q], .42, 1]); } }
    this.hus = this.hus.filter(h => h.every((p, i) => { const b = h[(i + 1) % h.length], m = max(1, round(hypot(b[0] - p[0], b[1] - p[1]) / 3)); for (let q = 0; q < m; q++) if (!fri(p[0] + (b[0] - p[0]) * q / m, p[1] + (b[1] - p[1]) * q / m, 1)) return false; return true; })); for (const h of this.hus) h.forEach((p, i) => S.push([...p, ...h[(i + 1) % h.length], .05, 0]));
    this.trad = []; const T = j.trad; for (let i = 0; i < T.length; i += 2) { const x = T[i], z = -T[i + 1], q = this.near(x, z); if (q.d > this.w[q.i] / 2 + 5) this.trad.push([x, z, q.d]); }
    this.grid = new Map(); const lagg = (x, z, o) => { const k = floor(x / 8) * 4096 + floor(z / 8); let c = this.grid.get(k); if (!c) this.grid.set(k, c = []); if (!c.includes(o)) c.push(o); };
    const put = this.put = s => { const l = hypot(s[2] - s[0], s[3] - s[1]), m = max(1, Math.ceil(l / 3)); for (let q = 0; q <= m; q++) { const x = s[0] + (s[2] - s[0]) * q / m, z = s[1] + (s[3] - s[1]) * q / m; for (const a of [-2, 2]) for (const b of [-2, 2]) lagg(x + a, z + b, s); } }; S.forEach(put); for (const t of this.trad) if (t[2] < 60) for (const a of [-1.5, 1.5]) for (const b of [-1.5, 1.5]) lagg(t[0] + a, t[1] + b, [t[0], t[1], t[0], t[1], .22, 0]); this.segs = S;
  }
  hinder(x, z) { return this.grid.get(floor(x / 8) * 4096 + floor(z / 8)); }
  // startplats nummer p bakom linjen
  start(p, bil) { const st = this.len / this.n, back = (bil ? 5 + p * 5.6 : 4 + p * 4.2) / st, i = ((round(this.n - back) % this.n) + this.n) % this.n, sd = (p % 2 ? -1 : 1) * min(bil ? 2.6 : 1.9, this.w[i] * .22); return { i, x: this.x[i] + this.tz[i] * sd, z: this.z[i] - this.tx[i] * sd, yaw: Math.atan2(this.tx[i], this.tz[i]) }; }
}

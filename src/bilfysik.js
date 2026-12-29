// Bilarnas fysik: grepp per axel med friktionscirkel, viktförskjutning genom fjädringen, hjulspinn, växellåda, turbo och drivning fram, bak eller på alla
import { kap } from './bilar.js';
const { sin, cos, atan2, atan, hypot, abs, min, max, sign, sqrt, exp } = Math, cl = (v, a, b) => v < a ? a : v > b ? b : v;
export const bilstart = k => Object.assign(k, { wf: 0, wb: 0, vx: 1, vt: 0, varv: .18, lad: 0, ro: 0, roV: 0, pi: 0, piV: 0, sf: 0, sb: 0, ax: 0, up0: 0, ne0: 0 });
const M = (s, kvar) => s < 1 ? s * (2 - s) : kvar + (1 - kvar) * exp(-(s - 1) * .55);
export function maxut(k) { const C = k.kl; return min(C.lock, atan(C.L * C.mu * 10.8 / max(14, k.fard * k.fard)) + C.ap * .85); }
export function bilsteg(k, inp, K, dt, yta, YTA) {
  const C = k.kl, Y = YTA[k.yta = yta], m = C.m, g = 9.81; k.gas += cl(inp.gas - k.gas, -10 * dt, 7 * dt); k.br += cl(inp.br - k.br, -12 * dt, 9 * dt); const sp = k.fard = hypot(k.u, k.v);
  // ratten
  const bak = sp > 3.5 ? cl(atan2(k.v - C.b * k.r, max(3.5, k.u)), -1.1, 1.1) : 0; if (inp.ang != null) k.st += cl(cl(inp.ang, -C.lock, C.lock) - k.st, -6 * dt, 6 * dt);
  else if (C.glid && (inp.hjalp ?? 1) > .05) { // sladdstyrning: ratten väljer vinkel, framhjulen följer färdriktningen och håller den
    const be = sp > 3 ? atan2(k.v, max(3, k.u)) : 0, fram = sp > 3 ? atan2(k.v + C.a * k.r, max(3, k.u)) : 0, hj = inp.hjalp ?? 1, gl = C.glid * min(1, .35 + k.gas), mot = inp.st * be > 0, lost = cl((abs(be) - .07) / .13, 0, 1) * cl((sp - 4) / 4, 0, 1), dr = k.drift = lost * lost * (3 - 2 * lost);
    const mb = -inp.st * gl * (mot ? .55 : 1), li = maxut(k) * (inp.analog ? 1.25 : 1) * (1 + C.ins * k.gas), van = inp.st * li, gli = fram + C.kbe * (be - mb) - C.kr_ * (k.r - k.lat / max(6, sp)), mal = cl(van + (gli - van) * dr * hj, -C.lock, C.lock), h = (inp.analog ? 7 : 2.5 * (inp.kans ?? 1) + dr * 4.5) * dt * (abs(mal) < abs(k.st) || mal * k.st < 0 ? 1.8 : 1); k.st += cl(mal - k.st, -h, h); }
  else if ((inp.hjalp ?? 1) <= .05) { // ingen hjälp: hjulen går bara dit föraren styr. Den som själv styr emot en sladd får så mycket utslag som behövs
    const emot = inp.st * bak > 0 ? cl((abs(bak) - .05) / .1, 0, 1) : 0, li = maxut(k) * (inp.analog ? 1.25 : 1), mal = cl(inp.st * (li + (abs(bak) * 1.15 + .06) * emot), -C.lock, C.lock), h = (inp.analog ? 7 : 2.5 * (inp.kans ?? 1) + emot * 3) * dt * (abs(mal) < abs(k.st) || mal * k.st < 0 ? 1.8 : 1); k.drift = 0; k.st += cl(mal - k.st, -h, h); }
  else { const vill = inp.st * bak < 0 && k.gas > .4 ? abs(inp.st) * C.glid : 0, fri = .07 + vill, q = cl((abs(bak) - fri) / .16, 0, 1), ov = bak * q * q * (3 - 2 * q) * (inp.hjalp ?? 1) * (inp.analog ? .7 : 1.0), li = maxut(k) * (inp.analog ? 1.25 : 1), mal = cl(inp.st * li + ov, -C.lock, C.lock), h = (inp.analog ? 6 : 2.3 * (inp.kans ?? 1) + abs(ov) * 5) * dt * (abs(mal) < abs(k.st) || mal * k.st < 0 ? 1.8 : 1); k.st += cl(mal - k.st, -h, h); }
  // växellåda: automat eller egna växlingar
  const drivh = C.and === 0 ? k.wf : C.and === 1 ? k.wb : k.wf * (1 - C.and) + k.wb * C.and; let x = abs(drivh) / C.vr[k.vx]; k.vt = max(0, k.vt - dt); const upp = inp.upp && !k.up0, ner = inp.ner && !k.ne0; k.up0 = inp.upp; k.ne0 = inp.ner;
  if (C.aut || inp.ang != null) { if (k.vt <= 0) { if (k.vx < C.nv && x > (k.gas > .5 ? .965 : .62) && k.br < .1 && !(abs(k.v) > .22 * abs(k.u) && k.u / C.vr[k.vx] < .80)) { k.vx++; k.vt = C.vxt; } else if (k.vx > 1 && abs(k.u) / C.vr[k.vx - 1] < (k.gas > .6 || k.br > .2 ? .74 : .42) && x < .8) { k.vx--; k.vt = C.vxt * .8; } } }
  else if (upp && k.vx < C.nv) { k.vx++; k.vt = .20; } else if (ner && k.vx > 1 && abs(drivh) / C.vr[k.vx - 1] < 1.06) { k.vx--; k.vt = .18; }
  x = abs(drivh) / C.vr[k.vx]; const koppl = k.vx === 1 ? .22 + .30 * k.gas : .16, xe = max(x, koppl), vinkel = k.vt > .08 ? 0 : 1; k.varv += (min(1.02, k.vt > .05 ? min(k.varv, xe) : xe) - k.varv) * min(1, dt * 22);
  const lm = k.gas * cl((xe - .18) / .32, 0, 1); k.lad += (lm - k.lad) * min(1, dt * (lm > k.lad ? 1 / (.12 + C.tur * .75) : 6)); const trk = 1 - min(.62, C.tur * .75) * (1 - k.lad);
  const back = k.br > 0 && k.u < .6 && inp.gas < .05 && k.wb < 1.5 && !inp.hb; k.rev = back && k.br > .05 ? 1 : 0; let drag = 0; if (back) drag = -k.br * m * 3.2 * cl((k.u + 9) / 3, 0, 1); else if (k.gas > .02) drag = k.gas * C.P * C.p(xe) / (xe * C.vr[k.vx]) * trk * vinkel; else if (k.u > 1) drag = -m * .55 * min(1.2, x) * vinkel;
  const broms = back ? 0 : k.br * C.brF, n = 2, h = dt / n, meq = min(240, .13 * (C.red * .105 / C.vr[k.vx]) ** 2), stot = k.yta === 1 ? 1 - .07 * C.styv : k.yta > 1 ? 1 - .10 * C.styv : 1, mu = Y.mu * stot, lut = K ? K.lut?.(k) ?? 0 : 0;
  for (let i = 0; i < n; i++) {
    const u = k.u, cs = cos(k.st), sn = sin(k.st), ned = C.ned * u * u; // laster: fjädringens rörelse avgör hur snabbt vikten flyttar sig
    const dx = k.pi * m * C.h / C.L, dy = k.ro * m * C.h / C.sp, Ff0 = max(0, m * g * C.b / C.L - dx + ned * .42), Fb0 = max(0, m * g * C.a / C.L + dx + ned * .58), kf = kap(C, Ff0, dy * C.mf) * mu * C.gf, kb = kap(C, Fb0, dy * (1 - C.mf)) * mu * C.gb;
    const vyf = k.v + C.a * k.r, vyb = k.v - C.b * k.r, uf = u * cs + vyf * sn, lf = -u * sn + vyf * cs;
    // kraftens väg till hjulen
    let Df = drag * (1 - C.and), Db = drag * C.and; if (C.fyr) { const q = cl((k.wb - k.wf) * m * .8, -abs(drag) * .5 - 200, abs(drag) * .5 + 200); Df += q; Db -= q; } if (inp.hb) Db *= .1;
    const inr = (F, d, kk) => { const l = 2 * C.mu0 * mu * max(0, F / 2 - abs(d)) * 1.15; return l + C.diff * max(0, kk * 2.6 - l); }; const gf = inr(Ff0, dy * C.mf, kf), gb = inr(Fb0, dy * (1 - C.mf), kb); Df = cl(Df, -gf - kf, gf + kf * .25); Db = cl(Db, -gb - kb, gb + kb * .25);
    const ax_ = (w, ux, uy, kk, cam, D, B, driven) => { const den = max(abs(ux), 3), ta = -uy / den; if (C.tc || inp.tc) { const r = min(.98, abs(ta) / C.tp); D = cl(D, -kk * .9, kk * .93 * sqrt(1 - r * r) + kk * .06); } if (C.abs || inp.tc) B = min(B, kk * .93); const q = (w - ux) / den, s = hypot(q / C.kp, ta / C.tp), mg = kk * M(s, C.kvar) / max(s, 1e-3), Fx = mg * q / C.kp * cam[0], Fy = mg * ta / C.tp * cam[1], me = 38 + driven * meq; let w2 = w + h * (D - Fx) / (me + h * mg / (C.kp * den)); const bd = h * B / (me + h * mg / (C.kp * den)); w2 = abs(w2) <= bd ? 0 : w2 - sign(w2) * bd; return [w2, Fx, Fy, s]; };
    const F = ax_(k.wf, uf, lf, kf, C.cf, Df, broms * C.bb, 1 - C.and), B = ax_(k.wb, u, vyb, kb, C.cb, Db, broms * (1 - C.bb) + (inp.hb ? kb * 1.7 : 0), C.and); k.wf = F[0]; k.wb = B[0]; k.sf = F[3]; k.sb = B[3];
    const mot = C.cd * u * abs(u) + (C.rr + Y.rull) * m * cl(u * 2, -1, 1) + Y.luft * m * u, FX = F[1] * cs - F[2] * sn + B[1] - mot, FY = F[1] * sn + F[2] * cs + B[2]; const ax = FX / m - lut, ay = FY / m; k.u += (ax + k.v * k.r) * h; k.v += (ay - u * k.r) * h; k.r += ((C.a * (F[1] * sn + F[2] * cs) - C.b * B[2] - sign(k.r) * C.diff * kb * .05 * min(1, abs(k.r) * 2)) / C.Iz - k.r * .35) * h; k.ax = ax; k.lat = ay;
    k.roV += (C.wr * C.wr * (ay - k.ro) - 2 * C.ze * C.wr * k.roV) * h; k.ro += k.roV * h; k.piV += (C.wp * C.wp * (ax - k.pi) - 2 * C.ze * C.wp * k.piV) * h; k.pi += k.piV * h;
  }
  if (sp < .5 && k.gas < .02 && !back) { k.u *= 1 - min(1, 6 * dt); k.v *= 1 - min(1, 8 * dt); k.r *= 1 - min(1, 8 * dt); if (sp < .06) k.u = k.v = 0; } k.slip = max(k.sb, k.sf * .85) * .125 * min(1, max(sp, abs(k.wb - k.u) * .8) / 5); if (!(abs(k.u) < 200)) { k.u = k.v = k.r = 0; }
  k.yaw += k.r * dt; const s = sin(k.yaw), c = cos(k.yaw); k.x += (k.u * s + k.v * c) * dt; k.z += (k.u * c - k.v * s) * dt; k.fard = hypot(k.u, k.v); if (k.smack > 0) k.smack = max(0, k.smack - dt * 3);
}

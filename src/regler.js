// Banregler: håller koll på om föraren genar. En utflykt räknas från att alla hjul är utanför till att karten är tillbaka på banan
const { abs, hypot, max, min, sign } = Math;
export const STOPP = 3;
export class Regler {
  constructor() { this.nolla(); }
  nolla() { this.antal = 0; this.ute = null; this.stopp = 0; this.gen = false; }
  plats(k, K) { const i = k.i; return (k.x - K.x[i]) * K.tx[i] + (k.z - K.z[i]) * K.tz[i]; }
  // ger 1, 2 eller 3 när en genväg döms, annars 0
  steg(k, K, dt) {
    if (this.stopp > 0) this.stopp = max(0, this.stopp - dt);
    const h = K.w[k.i] / 2, s = k.sida, ut = abs(s) - h - (s > 0 ? K.kL : K.kR)[k.i] * .85, u = this.ute;
    if (!u) { if (ut > (k.kl.bil ? .75 : .5) && k.fard > 3) this.ute = { p: k.prog, q: this.plats(k, K), v: k.fard, t: 0, m: 0, d: ut, kant: 0, i: k.i, sida: sign(s) }; return 0; }
    u.t += dt; u.m += k.fard * dt; u.d = max(u.d, ut);
    // den kortaste tillåtna vägen är banans egen kant på den sida där man körde ut
    if (k.prog - u.p > 0) while (u.i !== k.i) { const j = (u.i + 1) % K.n; if ((k.i - u.i + K.n) % K.n > K.n / 2) { u.i = k.i; break; } const a = u.sida * K.w[u.i] / 2, b = u.sida * K.w[j] / 2; u.kant += hypot(K.x[j] + K.tz[j] * b - K.x[u.i] - K.tz[u.i] * a, K.z[j] - K.tx[j] * b - K.z[u.i] + K.tx[u.i] * a); u.i = j; }
    return ut < 0 ? this.dom(k, K) : 0;
  }
  dom(k, K) {
    const u = this.ute; this.ute = null; if (!u || k.fard < 4 || k.prog < u.p) return 0; const vinst = u.kant + this.plats(k, K) - u.q - u.m, genat = vinst > 1.5 || vinst > .3 && u.d > 1.3, bredvid = u.t > 1.5 && u.m / u.t > u.v * .75 && u.v > 8 && u.d > 1;
    if (!genat && !bredvid || this.stopp > 0) return 0; this.gen = true; const n = ++this.antal; if (n >= 3) { this.antal = 0; this.stopp = STOPP; } return min(3, n);
  }
  // svart flagg: motorn är av och karten rullar ut, men det går att styra
  insats(i, k) { return this.stopp > 0 ? { ...i, gas: 0, br: k.u > .5 ? max(.3, i.br) : 0, upp: 0, ner: 0 } : i; }
}

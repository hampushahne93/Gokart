// Ett race. Körs på servern online och direkt i webbläsaren när man kör själv.
import { BANA, BANOR, Karta } from './karta.js'; import { KLASS, nyKart, steg, hinder, krock, lage, varv, DT } from './fysik.js'; import { Bot } from './bot.js';
export const FARG = [['Röd', '#c8141c'], ['Blå', '#1450c8'], ['Gul', '#f2b800'], ['Grön', '#0c8a3e'], ['Orange', '#ee5a0a'], ['Vit', '#eceff1'], ['Svart', '#1b1d20'], ['Turkos', '#0aa7b0'], ['Rosa', '#e0357f'], ['Lila', '#6a2fc0'], ['Lime', '#9ccc18'], ['Silver', '#8d979f']].map(a => a[1]); export const MAXP = 12;
const BOTN = ['Sölve', 'Majken', 'Ragge', 'Birgitta', 'Totte', 'Inger', 'Conny', 'Lillemor', 'Stig-Arne', 'Gun', 'Kenta', 'Barbro']; const id = () => Math.random().toString(36).slice(2, 10) + Math.random().toString(36).slice(2, 10), fin = v => typeof v === 'number' && isFinite(v) && Math.abs(v) < 5000, r2 = v => Math.round(v * 100) / 100, r3 = v => Math.round(v * 1000) / 1000;
export class Room {
  constructor(code, load, empty, local) { this.code = code; this.load = load; this.empty = empty; this.local = local; this.pl = []; this.phase = 'lobby'; this.set = { bana: 'ore', kl: 0, varv: 5, rev: 0, niva: 1 }; this.host = null; this.nr = 0; this.timers = {}; this.acc = 0; this.net = 0; this.go = 0; }
  now() { return Date.now(); }
  send(m, but) { const s = JSON.stringify(m); for (const p of this.pl) if (p.ws && p !== but) p.ws.send(s); }
  pub() { return { t: 'state', code: this.code, phase: this.phase, set: this.set, nr: this.nr, host: this.host, now: this.now(), go: this.go, slut: this.slut || 0, pl: this.pl.map(p => ({ id: p.id, name: p.name, color: p.color, hj: p.hj, num: p.num, bot: p.bot ? 1 : 0, on: !!(p.ws || p.bot), slot: p.slot, varv: p.v, best: p.best, tid: p.tid, dnf: p.dnf, redo: p.redo })) }; }
  sync() { this.send(this.pub()); }
  after(k, ms, f) { clearTimeout(this.timers[k]); if (f) { this.timers[k] = setTimeout(f, ms); this.timers[k].unref?.(); } }
  free(c) { return FARG.includes(c) && !this.pl.some(p => p.color === c) ? c : FARG.find(c => !this.pl.some(p => p.color === c)) || FARG[0]; }
  num(n) { n = n | 0; if (n > 0 && n < 100 && !this.pl.some(p => p.num === n)) return n; do n = 1 + Math.floor(Math.random() * 99); while (this.pl.some(p => p.num === n)); return n; }
  make(o) { return { id: id().slice(0, 6), token: id() + id(), v: 0, best: null, tid: null, dnf: false, slot: 0, hj: '#eceff1', redo: false, ...o }; }
  join(ws, who) {
    let p = who.token && this.pl.find(p => p.token === who.token && !p.bot); this.after('empty');
    if (p) { if (p.ws && p.ws !== ws) { const o = p.ws; p.ws = null; o.room = null; o.close?.(); } p.name = who.name; }
    else { if (this.pl.length >= MAXP) { const g = this.pl.findIndex(q => !q.ws && !q.bot), b = this.pl.findIndex(q => q.bot && this.phase === 'lobby'), k = g >= 0 ? g : b; if (k < 0) return null; this.pl.splice(k, 1); } p = this.make({ name: who.name }); p.color = this.free(who.color); p.num = this.num(who.num); if (FARG.includes(who.hj)) p.hj = who.hj; if (this.phase === 'race') p.sen = p.dnf = true; this.pl.push(p); }
    p.ws = ws; ws.room = this; ws.player = p; if (!this.pl.some(q => q.id === this.host && q.ws)) this.host = p.id; ws.send(JSON.stringify({ t: 'joined', id: p.id, token: p.token, code: this.code })); this.sync(); return p;
  }
  leave(p, gone) { if (p.ws) { p.ws.room = null; p.ws.player = null; } p.ws = null; p.k = null; if (gone || this.phase === 'lobby') this.pl = this.pl.filter(q => q !== p); else if (p.tid == null) p.dnf = true; const l = this.pl.filter(q => q.ws); if (!l.length) { this.after('empty', gone ? 10 : 120000, () => { this.dod = true; for (const k in this.timers) clearTimeout(this.timers[k]); this.empty?.(this); }); return; } if (this.host === p.id) this.host = l[0].id; this.check(); this.sync(); }
  async begin() {
    if (this.laddar) return; this.laddar = true; const S = this.set; this.K = new Karta(await this.load(BANA[S.bana].karta), S.bana, S.rev); this.laddar = false; this.nr++; this.phase = 'race'; this.slut = 0; this.after('end');
    // bottar och spelare blandas på startfältet, efter förra resultatet om det finns
    this.pl = this.pl.filter(p => p.ws || p.bot); const ord = [...this.pl]; for (const p of ord) p.ord = p.bot ? Math.random() : .3 + Math.random(); ord.sort((a, b) => a.ord - b.ord); ord.forEach((p, i) => { p.slot = i; p.v = 0; p.best = null; p.tid = null; p.dnf = false; p.sen = false; p.redo = !!p.bot; p.lt = 0; p.prog = 0; const s = this.K.start(i), k = p.k = nyKart(s, KLASS[S.kl]); k.prog = s.i > this.K.n / 2 ? s.i - this.K.n : s.i; if (p.bot) p.ai = new Bot(k, this.K, S.niva, 1 + Math.floor(Math.random() * 1e6)); });
    this.go = this.now() + 14000; this.vanta = true; this.after('redo', 25000, () => this.klart(true)); this.sync(); this.klart();
  }
  // alla har laddat banan: släck lamporna snart
  klart(force) { if (!this.vanta || this.phase !== 'race') return; if (force || this.pl.every(p => p.redo || !p.ws)) { this.vanta = false; this.after('redo'); this.go = this.now() + 6200 + Math.random() * 900; this.sync(); } }
  mal(p, t) { p.tid = t; this.check(); this.sync(); }
  check() { if (this.phase !== 'race') return; const l = this.pl.filter(p => p.ws || p.bot), kv = l.filter(p => p.tid == null && !p.dnf); if (!l.length) return; const folk = kv.filter(p => !p.bot);
    if (!kv.length || !folk.length && !this.pl.every(p => p.bot)) { if (!this.slut || this.slut > this.now() + 9000) { this.slut = this.now() + (kv.length ? 9000 : 3500); this.after('end', this.slut - this.now(), () => this.end()); } } else if (!this.slut && l.some(p => p.tid != null && !p.bot || p.bot && p.tid != null)) { const f = Math.min(...l.filter(p => p.tid != null).map(p => p.tid)); this.slut = this.now() + Math.max(40000, f / this.set.varv * 1.6); this.after('end', this.slut - this.now(), () => this.end()); } }
  end() { if (this.phase !== 'race') return; this.after('end'); const l = this.ordning(); for (const p of l) if (p.tid == null) { if (p.bot && p.v >= 1) p.tid = Math.round((this.now() - this.go) * this.set.varv * this.K.n / Math.max(1, p.k.prog)); else p.dnf = true; } this.phase = 'result'; this.slut = 0; this.sync(); }
  ordning() { return [...this.pl].sort((a, b) => (a.tid ?? 1e12) - (b.tid ?? 1e12) || (a.dnf - b.dnf) || b.prog - a.prog); }
  tick(dt) { // bottarnas körning
    if (this.phase === 'lobby' || !this.K) return; const t = this.now(), kor = !this.vanta && t >= this.go; this.acc = Math.min(this.acc + dt, .1); const alla = this.pl.filter(p => p.k && !(p.sen)).map(p => p.k);
    while (this.acc >= DT) { this.acc -= DT; for (const p of this.pl) { const k = p.k; if (!k) continue; if (!p.bot) { if (p.ws) { const s = Math.sin(k.yaw), c = Math.cos(k.yaw); k.x += (k.u * s + k.v * c) * DT; k.z += (k.u * c - k.v * s) * DT; k.yaw += k.r * DT; } continue; } if (!kor) continue; const y = lage(k, this.K); let inp = p.ai.kor(DT, alla); if (p.tid != null) { inp.gas *= .45; } if (t - this.go < 250 + p.slot * 40) inp.gas = 0; steg(k, inp, this.K, DT, y); hinder(k, this.K); for (const q of this.pl) if (q !== p && q.k && !q.sen) { if (q.bot) { if (q.slot > p.slot) krock(k, q.k); } else krock(k, q.k, true); } p.prog = k.prog; const v = varv(k, this.K); if (v > p.v && p.tid == null) this.varv(p, v, t - this.go); } }
    this.net += dt; if (this.net >= (this.local ? .016 : .05)) { this.net = 0; const L = this.pl.filter(p => p.k && !p.sen && (p.bot || p.ws)); if (L.length) { const m = L.map(p => { const k = p.k; return [p.id, r2(k.x), r2(k.z), r3(k.yaw), r2(k.u), r2(k.v), r2(k.r), r2(k.st), Math.round(k.gas * 9) + (k.br > .1 ? 10 : 0), k.yta, r2(k.slip), Math.round(p.bot ? k.prog : p.prog)]; }); this.send({ t: 'k', k: m }); } } }
  varv(p, v, tid) { const l = Math.round(tid - p.lt); p.lt = tid; p.v = v; if (p.best == null || l < p.best) p.best = l; this.send({ t: 'varv', id: p.id, v, l, tid: Math.round(tid), best: p.best }); if (v >= this.set.varv) this.mal(p, Math.round(tid)); }
  addBot(n = 1) { while (n-- > 0 && this.pl.length < MAXP) { const used = this.pl.map(q => q.name), b = this.make({ name: BOTN.filter(n => !used.includes(n))[Math.floor(Math.random() * 6) % Math.max(1, BOTN.filter(n => !used.includes(n)).length)] || 'Bot', bot: true }); b.color = this.free(FARG[Math.floor(Math.random() * 12)]); b.num = this.num(0); b.hj = FARG[Math.floor(Math.random() * 12)]; this.pl.push(b); } }
  handle(p, m) {
    const host = p.id === this.host, idle = this.phase !== 'race';
    switch (m.t) {
      case 'leave': return this.leave(p, true);
      case 'k': { const a = m.k, k = p.k; if (!k || p.sen || this.phase === 'lobby' || !Array.isArray(a) || a.length < 10 || !a.every(fin)) return; [k.x, k.z, k.yaw, k.u, k.v, k.r, k.st] = a; k.gas = (a[7] % 10) / 9; k.br = a[7] > 9 ? 1 : 0; k.yta = a[8] | 0; k.slip = a[9]; if (fin(a[10])) { p.prog = Math.min(a[10], p.prog + this.K.n * .2 + 60); const q = this.K.near(k.x, k.z, ((p.prog % this.K.n) + this.K.n) % this.K.n | 0, 30); k.i = q.i; k.sida = q.lat; } return; }
      case 'varv': if (this.phase === 'race' && p.tid == null && !p.dnf && !this.vanta && Number.isInteger(m.v) && m.v === p.v + 1 && fin(m.tid / 1e4)) { const t = this.now() - this.go, tid = Math.abs(t - m.tid) < 2500 ? m.tid : t; if (tid - p.lt < this.K.len / 45 * 1000 || p.prog < m.v * this.K.n - this.K.n * .12) return; this.varv(p, m.v, tid); } return;
      case 'redo': if (m.nr === this.nr && this.phase === 'race') { p.redo = true; if (this.vanta) this.klart(); } return;
      case 'start': if (host && idle) this.begin(); return;
      case 'set': if (host && idle) { const S = this.set; if (BANA[m.bana]) { S.bana = m.bana; if (m.varv == null) S.varv = BANA[m.bana].varv; if (m.kl == null) S.kl = BANA[m.bana].race; } for (const [k, a, b] of [['kl', 0, 1], ['varv', 1, 30], ['rev', 0, 1], ['niva', 0, 2]]) if (Number.isInteger(m[k]) && m[k] >= a && m[k] <= b) S[k] = m[k]; this.sync(); } return;
      case 'lobby': if (host) { this.after('end'); this.after('redo'); this.phase = 'lobby'; this.vanta = false; this.pl = this.pl.filter(q => q.ws || q.bot); for (const q of this.pl) q.k = null; this.sync(); } return;
      case 'slut': if (host && this.phase === 'race' && this.slut) this.end(); return;
      case 'bot': if (host && idle) { this.addBot(Math.min(11, Math.max(1, m.n | 0))); this.sync(); } return;
      case 'unbot': if (host && idle) { this.pl = this.pl.filter(q => !(q.bot && (m.id == null || q.id === m.id))); this.sync(); } return;
      case 'me': if (idle) { if (FARG.includes(m.color) && !this.pl.some(q => q !== p && !q.bot && q.color === m.color)) { const b = this.pl.find(q => q !== p && q.color === m.color); if (b) b.color = p.color; p.color = m.color; } if (FARG.includes(m.hj)) p.hj = m.hj; if (Number.isInteger(m.num) && m.num > 0 && m.num < 100 && !this.pl.some(q => q !== p && q.num === m.num)) p.num = m.num; if (typeof m.name === 'string' && m.name.trim()) p.name = m.name.replace(/\s+/g, ' ').trim().slice(0, 14); this.sync(); } return;
      case 'chat': { const s = String(m.s || '').replace(/\s+/g, ' ').trim().slice(0, 140); if (s) this.send({ t: 'chat', id: p.id, name: p.name, color: p.color, s }); return; }
    }
  }
}

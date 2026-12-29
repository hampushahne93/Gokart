// Handkontroll: körning, menyer och vibration. Knapparna ligger som på en Xbox-kontroll
const { abs, max, min, sign, hypot } = Math, ANN = 'button,select,input';
export const KNAPPAR = [['RT', 'Gasa'], ['LT', 'Bromsa och backa'], ['Vänster spak', 'Styr'], ['A', 'Handbroms'], ['RB', 'Växla upp'], ['LB', 'Växla ner'], ['Y', 'Byt kamera'], ['B', 'Titta bakåt'], ['Visa', 'Tillbaka på banan'], ['Meny', 'Paus']];
// inbäddade sidor kan sakna lov att läsa kontroller
const plocka = () => { try { return navigator.getGamepads?.() || []; } catch { return []; } };
export class Kontroll {
  constructor(o) {
    this.o = o; this.cfg = o.cfg; this.p = null; this.f = []; this.bak = 0; this.anvand = false; this.rep = 0; this.rikt = null; this.vt = 0; this.stot = 0; this.pkt = null; this.panel = null;
    addEventListener('gamepadconnected', e => { if (e.gamepad.mapping === 'standard') { o.toast(this.namn(e.gamepad) + ' ansluten'); o.byt(); } else o.toast('Den kontrollen känns inte igen av webbläsaren'); }); addEventListener('gamepaddisconnected', e => { if (e.gamepad.mapping !== 'standard') return; const v = this.anvand; this.satt(false); this.f = []; o.toast('Kontrollen tappade kontakten'); if (v) o.tappad(); o.byt(); });
    for (const h of ['pointerdown', 'keydown']) addEventListener(h, e => { if (e.isTrusted) this.satt(false); }, true);
  }
  namn(p) { return /xbox|xinput|045e/i.test(p.id) ? 'Xbox-kontroll' : 'Handkontroll'; }
  get inkopplad() { for (const p of plocka()) if (p?.connected && p.mapping === 'standard') return p; return null; }
  satt(v) { if (this.anvand === v) return; this.anvand = v; document.body.classList.toggle('kontroll', v); }
  spak(x) { const d = this.cfg.kdod / 100, a = abs(x); return a <= d ? 0 : sign(x) * min(1, (a - d) / (.97 - d)); }
  // varje bild: läser knapparna. I en meny flyttar de markeringen, annars kör man
  las(dt) {
    let p = null; for (const q of plocka()) if (q?.connected && q.mapping === 'standard' && (!p || q.buttons.some(b => b.value > .3) || abs(q.axes[0]) > .4)) p = q; this.p = p; this.bak = 0; if (!p) return; const B = p.buttons.map(b => b.value > .5), f = this.f, ny = i => B[i] && !f[i], X = this.spak(p.axes[0]), Y = this.spak(p.axes[1]); if (B.some(b => b) || hypot(X, Y) > .3) { this.satt(true); if (B.some((b, i) => b && !f[i])) this.o.vakna(); }
    const panel = this.o.panel(); if (panel) this.meny(panel, ny, B, X, Y, dt); else { this.panel = null; this.rikt = null; if (this.anvand) { this.bak = B[1] || B[11] ? 1 : 0; if (ny(3)) this.o.kamera(); if (ny(8)) this.o.aterst(); if (ny(9)) this.o.paus(); } } this.f = B;
  }
  kor(i) { const p = this.p; if (!p || !this.anvand || this.o.panel()) return; const x = this.spak(p.axes[0]) + (p.buttons[15].pressed ? 1 : 0) - (p.buttons[14].pressed ? 1 : 0); i.st = -sign(x) * min(1, abs(x)) ** 1.4; i.analog = 1; const t = v => max(0, (v - .04) / .96); i.gas = t(p.buttons[7].value); i.br = t(p.buttons[6].value); i.hb = p.buttons[0].pressed || p.buttons[2].pressed ? 1 : 0; i.upp = p.buttons[5].pressed ? 1 : 0; i.ner = p.buttons[4].pressed ? 1 : 0; }
  lista(el) { return [...el.querySelectorAll(ANN)].filter(e => !e.disabled && e.offsetParent && !(this.o.mob && /^(text|number|)$/.test(e.getAttribute('type') || '') && e.tagName === 'INPUT')); }
  mitt(e) { const r = e.getBoundingClientRect(); return [(r.left + r.right) / 2, (r.top + r.bottom) / 2]; }
  fokus(e) { if (!e) return; e.focus({ preventScroll: true }); e.scrollIntoView({ block: 'nearest', inline: 'nearest' }); this.pkt = this.mitt(e); }
  meny(el, ny, B, X, Y, dt) {
    if (!this.anvand) return; const L = this.lista(el); if (!L.length) return; let a = document.activeElement; if (this.panel !== el) { this.panel = el; this.pkt = null; if (!L.includes(a) || a.tagName === 'INPUT') a = null; }
    if (!L.includes(a)) { a = this.pkt ? L.reduce((b, e) => { const m = this.mitt(e), d = hypot(m[0] - this.pkt[0], m[1] - this.pkt[1]); return d < b[1] ? [e, d] : b; }, [null, 1e9])[0] : el.querySelector('#banor [aria-pressed=true]:not(:disabled)') || el.querySelector('.go:not(:disabled)') || L[0]; if (!L.includes(a)) a = L[0]; this.fokus(a); }
    if (ny(1) || ny(9) && el.id === 'paus') return this.o.bakat(el); if (ny(9)) { const b = el.id === 'lobby' ? el.querySelector('.go:not(:disabled)') : el.id === 'home' ? document.getElementById('kinst') : null; b?.click(); return; } if (ny(0)) { if (a.tagName === 'SELECT') this.andra(a, 1); else if (a.type !== 'range') a.click(); return; }
    if (ny(4) || ny(5)) { const F = [...el.querySelectorAll('.flikar button,.bilval button')].filter(e => !e.disabled), i = F.findIndex(e => e.getAttribute('aria-pressed') === 'true'); if (F.length) { const n = F[(i + (ny(5) ? 1 : -1) + F.length) % F.length], q = n.className + JSON.stringify(n.dataset); n.click(); this.fokus([...el.querySelectorAll('.flikar button,.bilval button')].find(e => e.className + JSON.stringify(e.dataset) === q || e.getAttribute('aria-pressed') === 'true')); } return; }
    const r = B[12] || Y < -.55 ? 'u' : B[13] || Y > .55 ? 'n' : B[14] || X < -.55 ? 'v' : B[15] || X > .55 ? 'h' : null; if (r !== this.rikt) { this.rikt = r; this.rep = .38; } else { this.rep -= dt; if (!r || this.rep > 0) return; this.rep = .10; } if (!r) return;
    if ((r === 'v' || r === 'h') && (a.type === 'range' || a.tagName === 'SELECT')) return this.andra(a, r === 'h' ? 1 : -1); const n = this.granne(L, a, r); if (n) { this.fokus(n); this.o.tick(); }
  }
  andra(a, d) { if (a.tagName === 'SELECT') { a.selectedIndex = (a.selectedIndex + d + a.options.length) % a.options.length; this.pkt = this.mitt(a); a.dispatchEvent(new Event('change', { bubbles: true })); return; } const v = +a.value; d > 0 ? a.stepUp() : a.stepDown(); if (+a.value !== v) for (const t of ['input', 'change']) a.dispatchEvent(new Event(t, { bubbles: true })); }
  // närmaste knapp åt det hållet: helst en som ligger rakt i riktningen
  granne(L, a, r) { const A = a.getBoundingClientRect(), lod = r === 'u' || r === 'n', s = r === 'n' || r === 'h' ? 1 : -1; let b = null, bd = 1e9; for (const e of L) { if (e === a) continue; const R = e.getBoundingClientRect(), [k0, k1, q0, q1, K0, K1, Q0, Q1] = lod ? [A.top, A.bottom, A.left, A.right, R.top, R.bottom, R.left, R.right] : [A.left, A.right, A.top, A.bottom, R.left, R.right, R.top, R.bottom], fram = s > 0 ? K0 - k1 : k0 - K1; if (fram < -3) continue; const glapp = max(0, Q0 - q1, q0 - Q1), d = fram + glapp * (lod ? 2.2 : 6) + abs((Q0 + Q1 - q0 - q1) / 2) * .12; if (!lod && glapp > 0) continue; if (d < bd) { bd = d; b = e; } } return b; }
  small(v) { this.stot = max(this.stot, min(1, v)); }
  // kerbs, gräs, sladd och krockar känns i händerna
  vibrera(k, dt) { this.vt -= dt; if (this.vt > 0) return; this.vt = .09; const v = this.p?.vibrationActuator; if (!v?.playEffect || !this.anvand || !this.cfg.vib) { this.stot = 0; return; } const f = k ? min(1, k.fard / 14) : 0; let st = this.stot, sv = this.stot * .6; if (k) { if (k.yta === 1) { st = max(st, .28 * f); sv = max(sv, .45 * f); } else if (k.yta > 1) { st = max(st, .34 * f); sv = max(sv, .18 * f); } if (k.yta < 2) sv = max(sv, min(.38, max(0, k.slip - .22) * .9) * f); } this.stot = this.stot > .1 ? this.stot * .45 : 0; if (st > .02 || sv > .02) v.playEffect('dual-rumble', { startDelay: 0, duration: 130, strongMagnitude: min(1, st), weakMagnitude: min(1, sv) }).catch(() => {}); }
}

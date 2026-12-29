// Helskärm på mobilen. Android går i äkta helskärm, iPhone får en genväg på hemskärmen som öppnar spelet utan webbläsarens fält
const el = document.documentElement, IPHONE = /iPhone|iPod/.test(navigator.userAgent), ram = window.self !== window.top;
const app = () => navigator.standalone === true || matchMedia('(display-mode: fullscreen)').matches && !full() || matchMedia('(display-mode: standalone)').matches;
export const kan = !!(el.requestFullscreen || el.webkitRequestFullscreen) && !!(document.fullscreenEnabled ?? document.webkitFullscreenEnabled);
export const full = () => !!(document.fullscreenElement || document.webkitFullscreenElement);
// knappen visas bara där den gör nytta
export const visaKnapp = () => !app() && (kan || IPHONE && !ram);
export async function pa() { if (!kan || full()) return; try { await (el.requestFullscreen ? el.requestFullscreen({ navigationUI: 'hide' }) : el.webkitRequestFullscreen()); } catch { return; } try { await screen.orientation?.lock?.('landscape'); } catch { /* alla mobiler kan inte låsa liggande läge */ } }
export function av() { try { screen.orientation?.unlock?.(); } catch { } const p = (document.exitFullscreen || document.webkitExitFullscreen)?.call(document); p?.catch?.(() => {}); }
export function helskarm({ knappar, tips, auto, iRace, klick }) {
  let nej = false, vill = false; const rita = () => knappar.forEach(b => { b.hidden = !visaKnapp(); const f = full(), t = f ? 'Lämna helskärm' : 'Helskärm'; b.setAttribute('aria-label', t); b.title = t; b.classList.toggle('pa', f); });
  const byt = e => { e.stopPropagation(); klick(); if (!kan) { tips.hidden = false; return; } if (full()) { nej = true; vill = false; av(); } else { nej = false; vill = true; pa(); } }; knappar.forEach(b => b.onclick = byt); tips.querySelector('button').onclick = () => { klick(); tips.hidden = true; };
  // går man ur helskärm själv ska spelet inte tvinga in en igen
  for (const n of ['fullscreenchange', 'webkitfullscreenchange']) document.addEventListener(n, () => { if (full()) vill = true; else if (vill) { nej = true; vill = false; } rita(); });
  addEventListener('pointerup', e => { if (e.pointerType === 'mouse' || nej || full() || !auto() || !kan || app()) return; if (iRace() || e.target.closest?.('#bstart')) pa(); }, true); rita(); return { rita };
}

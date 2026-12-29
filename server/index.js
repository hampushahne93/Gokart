import http from 'http'; import fs from 'fs'; import path from 'path'; import zlib from 'zlib'; import { fileURLToPath } from 'url';
import { WebSocketServer } from 'ws'; import { Room } from '../src/room.js'; import { BANOR } from '../src/karta.js'; import { topplista } from './topp.js';
const PUB = path.join(path.dirname(fileURLToPath(import.meta.url)), '../public');
const TYPE = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.glb': 'model/gltf-binary', '.webp': 'image/webp', '.jpg': 'image/jpeg', '.png': 'image/png', '.webmanifest': 'application/manifest+json', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.hdr': 'application/octet-stream' };
const cache = new Map(), KART = Object.fromEntries([...new Set(BANOR.map(b => b.karta))].map(k => [k, JSON.parse(fs.readFileSync(path.join(PUB, 'bana', k + '.json')))])), hamta = async k => KART[k];
function load(f) { const st = fs.statSync(f); let c = cache.get(f); if (c && c.m === st.mtimeMs) return c; const raw = fs.readFileSync(f), ext = path.extname(f); c = { m: st.mtimeMs, raw, type: TYPE[ext] || 'application/octet-stream', tag: `"${st.size.toString(36)}-${Math.floor(st.mtimeMs).toString(36)}"` }; if (['.html', '.js', '.css', '.svg', '.glb', '.json', '.hdr'].includes(ext)) c.gz = zlib.gzipSync(raw); cache.set(f, c); return c; }
let topp = null; topplista(process.env.DATABASE_URL, KART).then(t => { topp = t; });
const svar = (r, kod, o) => { r.writeHead(kod, { 'content-type': 'application/json', 'cache-control': 'no-store', 'x-content-type-options': 'nosniff' }); r.end(JSON.stringify(o)); }, takt = new Map(); setInterval(() => takt.clear(), 60000).unref();
async function api(q, r, url) {
  if (!topp) return svar(r, 503, { fel: 'avstängd' });
  try {
    if (url.pathname === '/api/topp' && q.method === 'GET') { const l = await topp.lista(url.searchParams); return svar(r, l ? 200 : 400, l || { fel: 'bana' }); }
    if (url.pathname === '/api/spoke' && q.method === 'GET') { const l = await topp.spoke(url.searchParams); return svar(r, l ? 200 : 400, l || { fel: 'bana' }); }
    if ((url.pathname === '/api/tid' || url.pathname === '/api/spoke') && q.method === 'POST') { const sp = url.pathname === '/api/spoke'; const ip = String(q.headers['x-forwarded-for'] || q.socket.remoteAddress).split(',')[0]; const n = (takt.get(ip) || 0) + 1; takt.set(ip, n); if (n > 60) return svar(r, 429, { fel: 'för många' }); let b = ''; for await (const d of q) { b += d; if (b.length > (sp ? 200000 : 3000)) return svar(r, 413, { fel: 'för stort' }); } let m; try { m = JSON.parse(b); } catch { return svar(r, 400, { fel: 'format' }); } const u = await (sp ? topp.sparaSpoke(m) : topp.spara(m)); return svar(r, u ? 200 : 400, u || { fel: 'tid' }); }
    return svar(r, 404, { fel: 'finns inte' });
  } catch (e) { console.error('topplistan:', e.message); return svar(r, 503, { fel: 'databasen' }); }
}
const server = http.createServer((q, r) => { if (q.url.startsWith('/api/')) { let url; try { url = new URL(q.url, 'http://x'); } catch { return svar(r, 400, {}); } return api(q, r, url); }
  const u = new URL(q.url, 'http://x').pathname; if (u === '/health') return r.end('ok'); let f; try { f = path.normalize(path.join(PUB, decodeURIComponent(u === '/' ? '/index.html' : u))); } catch { r.writeHead(400); return r.end(); }
  if (!f.startsWith(PUB + path.sep) || !fs.existsSync(f) || !fs.statSync(f).isFile()) { r.writeHead(404, { 'content-type': 'text/plain; charset=utf-8' }); return r.end('Sidan finns inte'); }
  const c = load(f), h = { 'content-type': c.type, etag: c.tag, 'cache-control': u.startsWith('/assets/') ? 'public, max-age=86400' : 'no-cache', 'x-content-type-options': 'nosniff', vary: 'accept-encoding' }; if (q.headers['if-none-match'] === c.tag) { r.writeHead(304, h); return r.end(); }
  const gz = c.gz && /gzip/.test(q.headers['accept-encoding'] || ''); if (gz) h['content-encoding'] = 'gzip'; const b = gz ? c.gz : c.raw; h['content-length'] = b.length; r.writeHead(200, h); r.end(q.method === 'HEAD' ? undefined : b);
});
const rooms = new Map(), AB = 'ABCDEFGHJKLMNPRSTUVXYZ23456789'; const newCode = () => { let c; do c = Array.from({ length: 5 }, () => AB[Math.floor(Math.random() * AB.length)]).join(''); while (rooms.has(c)); return c; };
const wss = new WebSocketServer({ server, path: '/ws', maxPayload: 2048, perMessageDeflate: false });
wss.on('connection', ws => {
  ws.alive = true; ws.on('pong', () => ws.alive = true); let n = 0, t0 = Date.now(); const err = (msg, code) => ws.send(JSON.stringify({ t: 'error', msg, code }));
  ws.on('message', d => {
    if (Date.now() - t0 > 5000) { t0 = Date.now(); n = 0; } if (++n > 600) return ws.close(); let m; try { m = JSON.parse(d); } catch { return; } if (!m || typeof m !== 'object') return; if (m.t === 'ping') return ws.send('{"t":"pong"}');
    if (m.t === 'create' || m.t === 'join') {
      if (ws.room) ws.room.handle(ws.player, { t: 'leave' }); const who = { name: String(m.name || '').replace(/\s+/g, ' ').trim().slice(0, 14) || 'Spelare', color: m.color, hj: m.hj, num: m.num, bil: m.bil && typeof m.bil === 'object' ? m.bil : null, token: typeof m.token === 'string' ? m.token : null }; let room;
      if (m.t === 'create') { if (rooms.size > 300) return err('Servern är full just nu. Försök igen om en stund.'); room = new Room(newCode(), hamta, r => rooms.delete(r.code)); rooms.set(room.code, room); }
      else { room = rooms.get(String(m.code || '').toUpperCase().trim()); if (!room) return err('Det racet finns inte längre. Be om en ny länk eller starta ett eget.', 'noroom'); }
      if (!room.join(ws, who)) err('Racet är fullt, det går att vara tolv.', 'full'); return;
    }
    if (ws.room && ws.player) ws.room.handle(ws.player, m);
  });
  ws.on('close', () => { if (ws.room && ws.player?.ws === ws) ws.room.leave(ws.player, false); }); ws.on('error', () => {});
});
let sist = performance.now(); setInterval(() => { const t = performance.now(), dt = Math.min(.1, (t - sist) / 1000); sist = t; for (const r of rooms.values()) try { r.tick(dt); } catch (e) { console.error(e); } }, 1000 / 60);
setInterval(() => { for (const ws of wss.clients) { if (!ws.alive) { ws.terminate(); continue; } ws.alive = false; ws.ping(); } }, 25000);
const port = process.env.PORT || 3000; server.listen(port, '0.0.0.0', () => console.log('Gokart körs på port ' + port));

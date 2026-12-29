// Topplistan: snabbaste varvet och snabbaste tre varven i rad på varje bana. Sparas i Neon när DATABASE_URL finns, annars är listan avstängd
import { BANOR, Karta } from '../src/karta.js'; import { BIL, rensa } from '../src/bilar.js';
// adressen kan vara inklistrad med citattecken eller hela psql-kommandot. Går den inte att läsa blir listan avstängd
export function adress(s) { const m = String(s || '').match(/postgres(?:ql)?:\/\/[^\s'"]+/); if (!m) return null; try { const u = new URL(m[0]); decodeURIComponent(u.username + u.password); return u.hostname && u.pathname.length > 1 ? m[0] : null; } catch { return null; } }
// inget fel här får stoppa spelet från att starta
export async function topplista(ra, kartor) {
  if (!ra) { console.log('Topplistan är avstängd: DATABASE_URL saknas'); return null; } const url = adress(ra); if (!url) { console.error('Topplistan är avstängd: DATABASE_URL är ingen giltig Postgres-adress'); return null; }
  let pg; try { pg = (await import('pg')).default; } catch { console.error('Topplistan är avstängd: paketet pg är inte installerat. Build Command ska vara npm install'); return null; }
  try { return starta(pg, url, kartor); } catch (e) { console.error('Topplistan är avstängd:', e.message); return null; }
}
function starta(pg, url, kartor) {
  const pool = new pg.Pool({ connectionString: url, max: 3, connectionTimeoutMillis: 10000, idleTimeoutMillis: 30000 }); pool.on('error', e => console.error('databasen:', e.message));
  const langd = Object.fromEntries(BANOR.map(b => [b.id, new Karta(kartor[b.karta], b.id, 0).len])); let klar = null;
  const redo = () => klar ??= (async () => pool.query(`create table if not exists gokart_tider (id bigserial primary key, bana text not null, rev smallint not null, typ smallint not null, nyckel text not null, namn text not null, grupp smallint not null, fordon text not null, hk int, drv smallint, ms int not null, nar timestamptz not null default now(), unique (bana, rev, typ, nyckel, fordon)); create index if not exists gokart_tider_topp on gokart_tider (bana, rev, typ, ms)`))().catch(e => { klar = null; throw e; });
  redo().catch(e => console.error('databasen:', e.message));
  const plats = async (b, rev, typ, ms, nyckel) => (await pool.query('select count(distinct nyckel)::int + 1 as p from gokart_tider where bana=$1 and rev=$2 and typ=$3 and ms<$4 and nyckel<>$5', [b, rev, typ, ms, nyckel])).rows[0].p;
  return {
    async lista(q) { const b = q.get('bana'), rev = q.get('rev') === '1' ? 1 : 0, g = { kart: 0, bil: 1 }[q.get('grupp')]; if (!langd[b]) return null; await redo(); const { rows } = await pool.query(`select * from (select *, row_number() over (partition by typ order by ms, nar) as plats from (select distinct on (typ, nyckel) typ, namn, fordon, hk, drv, ms, nar from gokart_tider where bana=$1 and rev=$2 and ($3::int is null or grupp=$3) order by typ, nyckel, ms, nar) a) b where plats <= 20 order by typ, plats`, [b, rev, g ?? null]); const f = t => rows.filter(r => r.typ === t).map(r => ({ namn: r.namn, fordon: r.fordon, hk: r.hk, drv: r.drv, ms: r.ms, nar: r.nar })); return { en: f(1), tre: f(3) }; },
    // en eller båda tiderna från ett varv. Tider som är snabbare än fordonet kan köra tas inte emot
    async spara(m) {
      const namn = typeof m?.namn === 'string' ? m.namn.replace(/[\u0000-\u001f\u007f]/g, '').replace(/\s+/g, ' ').trim().slice(0, 14) : '', L = langd[m?.bana], kart = m?.fordon === 'kart0' ? 0 : m?.fordon === 'kart1' ? 1 : null; if (!namn || !L || kart == null && !BIL[m.bil?.id]) return null; const t = kart == null ? rensa(m.bil) : null, minst = L / (kart === 0 ? 24 : kart === 1 ? 37 : 80) * 1000, rev = m.rev === 1 ? 1 : 0, nyckel = namn.toLocaleLowerCase('sv'), ut = {}; await redo();
      for (const [falt, typ, n] of [['en', 1, 1], ['tre', 3, 3]]) { const ms = m[falt]; if (!Number.isInteger(ms) || ms < minst * n || ms > 900000 * n) continue; const r = await pool.query(`insert into gokart_tider (bana, rev, typ, nyckel, namn, grupp, fordon, hk, drv, ms) values ($1,$2,$3,$4,$5,$6,$7,$8,$9,$10) on conflict (bana, rev, typ, nyckel, fordon) do update set ms=excluded.ms, namn=excluded.namn, hk=excluded.hk, drv=excluded.drv, nar=now() where excluded.ms < gokart_tider.ms returning id`, [m.bana, rev, typ, nyckel, namn, kart == null ? 1 : 0, kart == null ? t.id : 'kart' + kart, t?.hk ?? null, t?.drv ?? null, ms]); if (r.rowCount) { const b = await pool.query('select min(ms) as m from gokart_tider where bana=$1 and rev=$2 and typ=$3 and nyckel=$4', [m.bana, rev, typ, nyckel]); if (b.rows[0].m === ms) ut[falt] = await plats(m.bana, rev, typ, ms, nyckel); } }
      return ut;
    }, stang: () => pool.end()
  };
}

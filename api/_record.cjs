// THE RECORD OF EVERY TOKEN THAT ENTERED THE LIST, for the page SIGNALS (/api/activity?sg=1; the owner, 02/01/2027: "Página de sinais
// com resultado"). Every token the site put on its list, with what it was worth then, the highest it went while it was there and what
// it is worth now: the ones that went up and the ones that did not. The lists forget a token some days after it leaves; the record
// does not (scripts/radar/record.py: the robots keep radar/record_<list>.json; api/_record_seed.json is what the history of the lists
// told, and answers until they have written theirs).
// Only what happened goes out, cleaned field by field, with the reason codes the lists already show. Nothing here is a rule of the filter.
const {createMarketFeed} = require('./_market_data.cjs');
const {ADDR, POOL, isSol} = require('./_addr.cjs');      // an address of Solana keeps its capital and small letters
const CODE = /^[A-Z0-9_]{2,40}$/;
const CHAINS = new Set(['robinhood', 'base', 'ink', 'solana']), KINDS = new Set(['perm', 'mkt', 'obs']);
const num = v => typeof v === 'number' && Number.isFinite(v) ? v : null;
const pos = v => num(v) !== null && v > 0 ? v : null;

// One row of the record, as the page gets it. null = not a row worth showing (no entry, no price at the entry).
function clean(token, r) {
  if (!ADDR.test(token) || !r || !CHAINS.has(r.c) || isSol(token) !== (r.c === 'solana') || !pos(r.i) || !pos(r.ip)) return null;
  const out = {t: token, c: r.c, s: typeof r.s === 'string' && r.s ? r.s.replace(/[^\w .#-]/g, '').slice(0, 20) : 'TOKEN', i: Math.round(r.i), ip: r.ip,
    mp: Math.max(pos(r.mp) || 0, r.ip), on: r.on === 1 ? 1 : 0, n: pos(r.n) || 1};
  if (pos(r.ma)) out.ma = Math.round(r.ma);
  if (pos(r.sp)) out.sp = r.sp;
  if (pos(r.p)) { out.p = r.p; out.pa = pos(r.pa) ? Math.round(r.pa) : out.i; }
  if (typeof r.u === 'string' && POOL.test(r.u)) out.u = r.u;
  if (r.e === 1) out.e = 1;
  if (out.n > 1 && pos(r.ri)) out.ri = Math.round(r.ri);
  if (!out.on) {
    out.o = Math.round(pos(r.o) || out.i);
    const w = (Array.isArray(r.w) ? r.w : []).filter(c => typeof c === 'string' && CODE.test(c)).slice(0, 4);
    if (w.length) out.w = w;
    if (KINDS.has(r.k)) out.k = r.k;
  }
  return out;
}

// The seed and what each robot wrote: a robot's row is the newer one (it started from the seed).
function merge(seed, recs) {
  const all = {};
  for (const [t, r] of Object.entries((seed && seed.tokens) || {})) all[t] = r;
  for (const rec of recs || []) if (rec && rec.version === 1 && rec.tokens && typeof rec.tokens === 'object') for (const [t, r] of Object.entries(rec.tokens)) all[t] = r;
  const rows = [];
  for (const [t, r] of Object.entries(all)) { const c = clean(t, r); c && rows.push(c); }
  return rows.sort((a, b) => b.i - a.i);
}

// The price of now of every token of the record, from DEX Screener (the same feed the site uses): q = 1 a quote of now, x = 1 no market
// left for it (no pair there any more). When the provider does not answer, the last price the robot saw stays, with its moment.
// No pool is named: the most liquid pair of the token is its real market now.
let feed = null, sig = '', quoted = null, until = 0;
async function price(rows, make = createMarketFeed, now = Date.now) {
  const s = rows.map(r => r.t).join(',');
  if (s !== sig) { sig = s; feed = make(rows.map(r => ({chain: r.c, address: r.t}))); quoted = null; }
  if (!quoted || now() >= until) {
    try { quoted = await feed(); until = now() + 120000; } catch (e) { quoted = quoted || {quotes: {}, status: {}}; until = now() + 30000; }
  }
  const at = Math.round((quoted.queriedAt || now()) / 1000);
  return rows.map(r => {
    const k = r.c + ':' + r.t.toLowerCase(), q = quoted.quotes[k], st = quoted.status[k];      // the key of the feed is in small letters, whatever the network (_market_data.cjs); the address itself is never changed
    if (q && pos(q.priceUsd)) return {...r, p: q.priceUsd, pa: at, q: 1, ...(pos(q.fdv) || pos(q.marketCap) ? {v: pos(q.fdv) || q.marketCap} : {}), ...(num(q.liquidityUsd) !== null ? {l: q.liquidityUsd} : {})};
    return st === 'unavailable' ? {...r, x: 1} : r;
  });
}

// What the page gets: every row, and when it was read.
async function signals(seed, recs, opts = {}) {
  const rows = await price(merge(seed, recs), opts.make, opts.now);
  return {version: 1, at: Math.round((opts.now ? opts.now() : Date.now()) / 1000), seedAt: num(seed && seed.at), live: (recs || []).filter(Boolean).length, tokens: rows,
    note: 'Every token that entered the list, with what happened after. Observation only. Not a buy signal.'};
}

module.exports = {clean, merge, price, signals};

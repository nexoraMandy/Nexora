// What a shared link says about a token or a wallet of the site (api/share.js, api/card.js). Only what the site itself shows; a token or a wallet that is
// not on the site has no card of its own.
const {createStateReader} = require('./_state.cjs');
const {selectQuote} = require('./_market_data.cjs');
const {chainOf} = require('./logo.js');
const {cleanWallets, cleanLife} = require('./activity.js');
const wallets = require('./_share_wallets.json');
const said = require('./_share_tokens.json');
const FOUND = require('./_found.json');          // when and at what price the site found the tokens shown before the robot kept it (as in api/activity.js)
const {chart} = require('./chart.js');
const tokens = require('./_market_tokens.json');
const {ADDR, canon, isSol} = require('./_addr.cjs');
const pools = new Map(tokens.map(t => [canon(t.address), typeof t.pool === 'string' ? canon(t.pool) : null]));
const readState = createStateReader(60000);
const short = a => isSol(a) ? a.slice(0, 4) + '…' + a.slice(-4) : '0x' + a.slice(2, 6).toUpperCase() + '…' + a.slice(-4).toUpperCase();
const num = v => typeof v === 'number' && Number.isFinite(v) ? v : null;
const name = (s, a) => /^\$?[\x21-\x7e]{1,16}$/.test(String(s || '')) ? '$' + String(s).replace(/^\$/, '') : short(a);

function usd(v) {
  if (num(v) == null) return '—';
  const a = Math.abs(v), s = v < 0 ? '−$' : '$';
  return a >= 1e6 ? s + (a / 1e6).toFixed(a >= 1e7 ? 1 : 2) + 'M' : a >= 1e4 ? s + (a / 1e3).toFixed(1).replace(/\.0$/, '') + 'K' : s + Math.round(a).toLocaleString('en-US');
}
// WHAT IT MADE SINCE THE SITE LISTED IT: the same reading as the PRICE screen (nxPxSince in scripts/price_chart.js). `in` is the moment the server wrote the first time
// it entered the list; the price of that moment is the one the server kept, or the one of the candles. line = [[when, price], …].
function since(row, out, line, price) {
  const at = num(row.in), last = line && line.length > 1 ? line[line.length - 1] : null, val = s => { let v = null; for (const c of line) if (c[0] <= s) v = c[1]; else break; return v; };
  if (!at) return null;
  const v0 = num(row.ip) || (last && at >= line[0][0] ? val(at) : null), left = out && out.rk !== 'obs' && num(out.rj) > at ? out.rj : 0;
  const end = left ? last && left > line[0][0] ? val(left) : null : price || last && last[1];
  if (!v0 || !end) return null;
  let top = [at, v0];
  for (const c of line || []) if (c[0] > at && (!left || c[0] <= left) && c[1] > top[1]) top = c;
  if (num(row.mp) > top[1]) top = [num(row.ma) || at, row.mp];
  if (!left && end > top[1]) top = [Date.now() / 1000, end];
  return {at, v0, top: top[1], topAt: top[0], max: (top[1] / v0 - 1) * 100, end: (end / v0 - 1) * 100};
}
// the card needs its life; it does not wait long for it
const life = (a, chain) => Promise.race([chart(a, chain, 'a'), new Promise(ok => setTimeout(ok, 9000, null))]).then(v => v && Array.isArray(v.o) && v.o.length > 1 ? v.o.map(c => [c[0] + (v.step || 3600), c[1]]) : null).catch(() => null);
async function token(a, full) {
  const chain = await chainOf(a);
  if (!chain) return null;
  const [state, r, line] = await Promise.all([readState({base: 'base.json', ink: 'ink.json', solana: 'sol.json'}[chain] || 'top10.json').catch(() => null),
    fetch('https://api.dexscreener.com/tokens/v1/' + chain + '/' + a, {headers: {Accept: 'application/json'}, redirect: 'error', signal: AbortSignal.timeout(5000)}).then(r => r.ok ? r.json() : []).catch(() => []), full ? life(a, chain) : null]);
  const at = k => state && Array.isArray(state[k]) ? state[k].find(x => x && x.token === a) : null, on = at('list'), out = at('rejected');
  const list = Array.isArray(r) ? r : [], now = new Date().toISOString(), q = selectQuote(list, chain, a, now, pools.get(a)) || selectQuote(list, chain, a, now) || {}, p = list.find(p => p && p.baseToken && canon(p.baseToken.address) === a), row = on || out || {};
  // a token that left the list says so, before anything else
  const st = out ? {perm: ['REJECTED', 'no'], obs: ['UNDER OBSERVATION', 'wt'], mkt: ['OUT: WEAK MARKET', 'no']}[out.rk] || ['REJECTED', 'no'] : on ? ['PASSED THE FILTER · WATCH', 'ok'] : ['ON THE NEXORA MAP', 'nd'];
  const f = !row.ip && FOUND[a], seen = f && (row.in == null || row.in === f[0]) ? {...row, in: f[0], ip: f[1], mp: f[2] || f[1], ma: f[3] || f[0]} : row;
  const px = num(q.priceUsd) ?? num(row.px), fdv = num(q.fdv) ?? num(row.fdv), S = px && fdv ? fdv / px : null;
  if (line && px) { const now = Date.now() / 1000; while (line.length && line[line.length - 1][0] >= now) line.pop(); line.push([now, px]); }
  const more = full && {p: S ? since(seen, out, line, px) : null, S, line, out: !!out, no: !!out && out.rk !== 'obs', st: out ? {perm: 'perm', obs: 'obs', mkt: 'mkt'}[out.rk] || 'perm' : on ? 'on' : 'map', why: (out && out.why) || [], g: row.g || {}, at: Date.now() / 1000,
    hd: (on || out && out.rk === 'obs') && row.hd && row.hd.lv === 'alert' && Array.isArray(row.hd.it) && row.hd.it[0] || null, th: said.th[a] || null, ds: row.pj && typeof row.pj.d === 'string' ? row.pj.d : null, nw: Math.max(said.nw[a] || 0, Array.isArray(row.lk) ? row.lk.length : 0)};
  return {...more, k: 't', a, chain, name: name(row.sym || p && p.baseToken.symbol, a), state: st[0], tone: st[1], fdv: num(q.fdv) ?? num(row.fdv), liq: num(q.liquidityUsd) ?? num(row.liq), c24: num(q.change24h) ?? num(row.chg24), c6: num(q.change6h), c1: num(q.change1h), born: q.pairCreatedAt || null, ten: on ? state.list.indexOf(on) < 10 : false};
}
// the wallets of the map in the order of now: the ones read again and the changes of the night, as the page does it (nxV3ApplyWallets in scripts/wallets_v3.js)
function mapNow(built, rot, life) {
  const r1 = v => Math.round(10 * v) / 10, L = built.list.map(w => ({a: w[0], score: w[1], chain: w[2], held: w[3], closed: w[4], won: w[5], pnl: w[6]})), by = new Map(L.map(w => [w.a, w]));
  const set = (w, x) => Object.assign(w, {score: r1(x.s), closed: x.n || 0, won: x.n ? (x.w || 0) / x.n : null, pnl: x.pnl || 0, held: num(x.hd) ?? w.held});
  if (rot && rot.scoresAt === built.scoresAt) {
    for (const x of rot.now) { const w = by.get(x.a); w && set(w, x); }
    for (const x of rot.swaps) { const w = by.get(x.out.a); if (!w || by.has(x.in.a)) continue; by.delete(w.a); w.a = x.in.a; w.held = null; set(w, x.in); by.set(w.a, w); }
    L.sort((p, q) => q.score - p.score);
  }
  // the ones the robot took off the map (emptied, stopped…) come after the others and have no place
  const off = w => life && !life.stale && life.w[w.a] && life.w[w.a].k !== 'on' ? 1 : 0;
  return L.map(w => Object.assign(w, {off: off(w)})).sort((p, q) => p.off - q.off);
}
async function wallet(a) {
  // the two worlds of the map have an order of their own each
  const side = {...wallets, list: wallets.list.filter(w => isSol(w[0]) === isSol(a))};
  const rot = cleanWallets(await readState('wallets.json').catch(() => null)), L = mapNow(side, rot, cleanLife(await readState('life.json').catch(() => null))), i = L.findIndex(w => w.a === a), w = L[i];
  if (!w) return null;
  const [f, q] = wallets.styles;
  return {k: 'w', a, name: short(a), rank: w.off ? null : i + 1, score: w.score, chain: w.chain, style: w.held == null ? null : w.held < f ? 'f' : w.held < q ? 'q' : 'p', closed: w.closed, wr: w.won == null ? null : 100 * w.won, pnl: w.pnl, ten: !w.off && i < 10};
}
async function info(k, a, full) { return ADDR.test(a) ? k === 't' ? token(a, full) : k === 'w' ? wallet(a) : null : null; }
const STYLE = {f: ['FLASH', 'up to 5 min in a token'], q: ['FAST', 'up to 60 min in a token'], p: ['PATIENT', 'more than an hour in a token']};
module.exports = {since, info, usd, short, mapNow, STYLE, ADDR, canon};

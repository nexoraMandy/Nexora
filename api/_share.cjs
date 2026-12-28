// What a shared link says about a token or a wallet of the site (api/share.js, api/card.js). Only what the site itself shows; a token or a wallet that is
// not on the site has no card of its own.
const {createStateReader} = require('./_state.cjs');
const {selectQuote} = require('./_market_data.cjs');
const {chainOf} = require('./logo.js');
const {cleanWallets, cleanLife} = require('./activity.js');
const wallets = require('./_share_wallets.json');
const tokens = require('./_market_tokens.json');
const pools = new Map(tokens.map(t => [String(t.address).toLowerCase(), typeof t.pool === 'string' ? t.pool.toLowerCase() : null]));
const ADDR = /^0x[0-9a-f]{40}$/;
const readState = createStateReader(60000);
const short = a => '0x' + a.slice(2, 6).toUpperCase() + '…' + a.slice(-4).toUpperCase();
const num = v => typeof v === 'number' && Number.isFinite(v) ? v : null;
const name = (s, a) => /^\$?[\x21-\x7e]{1,16}$/.test(String(s || '')) ? '$' + String(s).replace(/^\$/, '') : short(a);

function usd(v) {
  if (num(v) == null) return '—';
  const a = Math.abs(v), s = v < 0 ? '−$' : '$';
  return a >= 1e6 ? s + (a / 1e6).toFixed(a >= 1e7 ? 1 : 2) + 'M' : a >= 1e4 ? s + (a / 1e3).toFixed(1).replace(/\.0$/, '') + 'K' : s + Math.round(a).toLocaleString('en-US');
}
async function token(a) {
  const chain = await chainOf(a);
  if (!chain) return null;
  const [state, r] = await Promise.all([readState({base: 'base.json', ink: 'ink.json'}[chain] || 'top10.json').catch(() => null),
    fetch('https://api.dexscreener.com/tokens/v1/' + chain + '/' + a, {headers: {Accept: 'application/json'}, redirect: 'error', signal: AbortSignal.timeout(5000)}).then(r => r.ok ? r.json() : []).catch(() => [])]);
  const at = k => state && Array.isArray(state[k]) ? state[k].find(x => x && x.token === a) : null, on = at('list'), out = at('rejected');
  const list = Array.isArray(r) ? r : [], now = new Date().toISOString(), q = selectQuote(list, chain, a, now, pools.get(a)) || selectQuote(list, chain, a, now) || {}, p = list.find(p => p && p.baseToken && String(p.baseToken.address).toLowerCase() === a), row = on || out || {};
  // a token that left the list says so, before anything else
  const st = out ? {perm: ['REJECTED', 'no'], obs: ['UNDER OBSERVATION', 'wt'], mkt: ['OUT: WEAK MARKET', 'no']}[out.rk] || ['REJECTED', 'no'] : on ? ['PASSED THE FILTER · WATCH', 'ok'] : ['ON THE NEXORA MAP', 'nd'];
  return {k: 't', a, chain, name: name(row.sym || p && p.baseToken.symbol, a), state: st[0], tone: st[1], fdv: num(q.fdv) ?? num(row.fdv), liq: num(q.liquidityUsd) ?? num(row.liq), c24: num(q.change24h) ?? num(row.chg24), c6: num(q.change6h), c1: num(q.change1h), born: q.pairCreatedAt || null, ten: on ? state.list.indexOf(on) < 10 : false};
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
  const rot = cleanWallets(await readState('wallets.json').catch(() => null)), L = mapNow(wallets, rot, cleanLife(await readState('life.json').catch(() => null))), i = L.findIndex(w => w.a === a), w = L[i];
  if (!w) return null;
  const [f, q] = wallets.styles;
  return {k: 'w', a, name: short(a), rank: w.off ? null : i + 1, score: w.score, chain: w.chain, style: w.held == null ? null : w.held < f ? 'f' : w.held < q ? 'q' : 'p', closed: w.closed, wr: w.won == null ? null : 100 * w.won, pnl: w.pnl, ten: !w.off && i < 10};
}
async function info(k, a) { return ADDR.test(a) ? k === 't' ? token(a) : k === 'w' ? wallet(a) : null : null; }
const STYLE = {f: ['FLASH', 'up to 5 min in a token'], q: ['FAST', 'up to 60 min in a token'], p: ['PATIENT', 'more than an hour in a token']};
module.exports = {info, usd, short, mapNow, STYLE, ADDR};

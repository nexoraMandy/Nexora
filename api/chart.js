// GET /api/chart?t=0x…&r=d|w|m|a: the price of a token of the site in the last day (every 15 min), week or month (every hour) or since
// it was born (r=a: every hour in its first 41 days, then every 4 and every 12 hours). Without r, what the page asked before 27/12/2026: its life, up to 30 days.
// From the candles GeckoTerminal has of its pool (the same pool of the quotes), checked against the quote; when they do not come or tell another
// price, from the swaps of the pool on the chain (_price_path.cjs). An answer is shared by everybody for 10 minutes and, when none comes, the
// last one is used for up to a day. A line known to be wrong is never sent.
const {selectQuote} = require('./_market_data.cjs');
const {chainOf} = require('./logo.js');
const tokens = require('./_market_tokens.json');
const PATH = require('./_price_path.cjs');
const {ADDR, POOL, canon} = require('./_addr.cjs');
const pools = new Map(tokens.map(t => [canon(t.address), typeof t.pool === 'string' ? canon(t.pool) : null]));
const kept = new Map(), pending = new Map();
const short = v => +Number(v).toPrecision(6);

async function json(url, ms) {
  const r = await fetch(url, {headers: {Accept: 'application/json'}, redirect: 'error', signal: AbortSignal.timeout(ms)});
  if (!r.ok) throw Error('HTTP ' + r.status);
  return r.json();
}
// [when, close, high, low], old to new; candles without a price are left out, never made up
function rows(data) {
  const list = data && data.data && data.data.attributes && data.data.attributes.ohlcv_list;
  if (!Array.isArray(list)) return [];
  const seen = new Set();
  return list.filter(c => Array.isArray(c) && c.length >= 5 && [0, 2, 3, 4].every(i => Number.isFinite(+c[i])) && +c[4] > 0 && +c[3] > 0)
    .map(c => [Math.floor(+c[0]), short(c[4]), short(c[2]), short(c[3])]).filter(c => !seen.has(c[0]) && seen.add(c[0])).sort((a, b) => a[0] - b[0]);
}
const RANGE = {d: [86400, 900, 'minute?aggregate=15&limit=98'], w: [7 * 86400, 3600, 'hour?aggregate=1&limit=170'], m: [30 * 86400, 3600, 'hour?aggregate=1&limit=722']};
function range(r, age) {
  if (RANGE[r]) return RANGE[r];
  if (age < 36) return [0, 900, 'minute?aggregate=15&limit=144'];
  if (age < (r === 'a' ? 990 : 288)) return [0, 3600, 'hour?aggregate=1&limit=' + (r === 'a' ? 1000 : 288)];
  if (r !== 'a' || age < 3900) return [0, 14400, 'hour?aggregate=4&limit=' + (r === 'a' ? 1000 : 184)];
  return [0, 43200, 'hour?aggregate=12&limit=360'];
}
async function load(token, chain, r) {
  const pairs = await json('https://api.dexscreener.com/tokens/v1/' + chain + '/' + token, 5000);
  const list = Array.isArray(pairs) ? pairs : [], q = selectQuote(list, chain, token, new Date().toISOString(), pools.get(token)) || selectQuote(list, chain, token, new Date().toISOString());
  if (!q || !POOL.test(q.pairAddress || '')) return null;
  const pair = list.find(p => canon(p.pairAddress) === q.pairAddress) || {}, now = Date.now() / 1000, age = q.pairCreatedAt ? (Date.now() - q.pairCreatedAt) / 3600e3 : 200, [span, step, kind] = range(r, age);
  const chg = {h1: q.change1h, h6: q.change6h, h24: q.change24h}, done = (o, src) => ({token, chain, pool: q.pairAddress, r: r || '', step, o, src, at: new Date().toISOString()});
  const gecko = async () => rows(await json(`https://api.geckoterminal.com/api/v2/networks/${chain}/pools/${q.pairAddress}/ohlcv/${kind}&currency=usd&token=${token}`, 6000)).filter(c => !span || c[0] >= now - span - step);
  const good = o => o.length > 1 && PATH.agrees(o, q.priceUsd, chg, now);
  let o = await gecko().catch(() => []), wrong = o.length > 1 && !good(o);
  if (o.length > 1 && !wrong) return done(o, 'gecko');
  // the reading trade by trade knows the EVM pools only: for Solana the candles are asked again
  if (chain !== 'solana') try {
    const S = await PATH.swaps({chain, pool: q.pairAddress, token, quote: String((pair.quoteToken || {}).address || '').toLowerCase(), price: q.priceUsd}, Math.max(span ? now - span : 0, q.pairCreatedAt ? q.pairCreatedAt / 1000 - 3600 : 0), 15000), c = PATH.candles(S, step);
    if (c.length > 1) return done(c, 'chain');
  } catch (e) { console.warn('[chart] chain', token.slice(0, 8), e && e.message); }
  // the chain did not answer in time: the candles are asked again, a little later each time
  for (const wait of wrong ? [] : [1500, 3000]) { await new Promise(ok => setTimeout(ok, wait + Math.random() * 700)); o = await gecko().catch(() => []); if (good(o)) return done(o, 'gecko'); }
  throw Error(wrong ? 'candles of another price' : 'no answer');
}
async function chart(token, chain, r) {
  const key = token + r, hit = kept.get(key);
  if (hit && Date.now() - hit.ms < 600000) return hit.v;
  if (!pending.has(key)) pending.set(key, load(token, chain, r).finally(() => pending.delete(key)));
  try {
    const v = await pending.get(key);
    kept.size > 200 && kept.clear();
    v && kept.set(key, {v, ms: Date.now()});
    return v;
  } catch (e) {
    if (hit && Date.now() - hit.ms < 86400000) return hit.v;
    throw e;
  }
}

module.exports = async (req, res) => {
  if (req.method !== 'GET') { res.setHeader('Allow', 'GET'); return res.status(405).json({error: 'method_not_allowed'}); }
  const q = req.query || {}, token = canon(q.t || ''), r = String(q.r || '');
  res.setHeader('Content-Type', 'application/json; charset=utf-8');
  if (!ADDR.test(token) || Object.keys(q).some(k => !['t', 'r', '_vercel_share'].includes(k)) || r && !['d', 'w', 'm', 'a'].includes(r)) return res.status(400).json({error: 'bad_request'});
  try {
    const chain = await chainOf(token), v = chain && await chart(token, chain, r);
    res.setHeader('Cache-Control', 'public, max-age=60');
    if (!v || v.o.length < 2) {
      res.setHeader('Vercel-CDN-Cache-Control', 'public, s-maxage=600');
      return res.status(404).json({error: 'no_chart'});
    }
    res.setHeader('Vercel-CDN-Cache-Control', 'public, s-maxage=600, stale-while-revalidate=86400, stale-if-error=86400');
    return res.status(200).json(v);
  } catch (e) {
    console.warn('[chart] unavailable', e && e.message);
    res.setHeader('Cache-Control', 'no-store');
    return res.status(503).json({error: 'chart_unavailable'});
  }
};
module.exports.rows = rows;
module.exports.chart = chart;
module.exports.range = range;

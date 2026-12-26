// GET /api/chart?t=0x…: the price of a token of the site since it was born, up to 30 days: every 15 min in its first 36 h, hour by hour up to 12
// days, every 4 hours after that. From the candles GeckoTerminal has of its pool (the same pool of the quotes). GeckoTerminal answers few requests a minute, so an answer is shared by everybody for
// 10 minutes and, when it does not come, the last one is used for up to a day.
const {selectQuote} = require('./_market_data.cjs');
const {chainOf} = require('./logo.js');
const tokens = require('./_market_tokens.json');
const ADDR = /^0x[0-9a-f]{40}$/, POOL = /^0x(?:[0-9a-f]{40}|[0-9a-f]{64})$/;
const pools = new Map(tokens.map(t => [String(t.address).toLowerCase(), typeof t.pool === 'string' ? t.pool.toLowerCase() : null]));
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
async function load(token, chain) {
  const pairs = await json('https://api.dexscreener.com/tokens/v1/' + chain + '/' + token, 5000);
  const list = Array.isArray(pairs) ? pairs : [], q = selectQuote(list, chain, token, new Date().toISOString(), pools.get(token)) || selectQuote(list, chain, token, new Date().toISOString());
  if (!q || !POOL.test(q.pairAddress || '')) return null;
  const age = q.pairCreatedAt ? (Date.now() - q.pairCreatedAt) / 3600e3 : 200, [step, kind] = age < 36 ? [900, 'minute?aggregate=15&limit=144'] : age < 288 ? [3600, 'hour?aggregate=1&limit=288'] : [14400, 'hour?aggregate=4&limit=184'];
  const url = `https://api.geckoterminal.com/api/v2/networks/${chain}/pools/${q.pairAddress}/ohlcv/${kind}&currency=usd&token=${token}`;
  // GeckoTerminal refuses when many ask at the same time: it is asked again three times, a little later each time
  let d; for (const wait of [1500, 3000, 5000, 0]) try { d = await json(url, 6000); break; } catch (e) { if (!wait || !/HTTP (429|5\d\d)/.test(e.message)) throw e; await new Promise(ok => setTimeout(ok, wait + Math.random() * 700)); }
  return {token, chain, pool: q.pairAddress, step, o: rows(d), at: new Date().toISOString()};
}
async function chart(token, chain) {
  const hit = kept.get(token);
  if (hit && Date.now() - hit.ms < 600000) return hit.v;
  if (!pending.has(token)) pending.set(token, load(token, chain).finally(() => pending.delete(token)));
  try {
    const v = await pending.get(token);
    kept.size > 200 && kept.clear();
    v && kept.set(token, {v, ms: Date.now()});
    return v;
  } catch (e) {
    if (hit && Date.now() - hit.ms < 86400000) return hit.v;
    throw e;
  }
}

module.exports = async (req, res) => {
  if (req.method !== 'GET') { res.setHeader('Allow', 'GET'); return res.status(405).json({error: 'method_not_allowed'}); }
  const q = req.query || {}, token = String(q.t || '').toLowerCase();
  res.setHeader('Content-Type', 'application/json; charset=utf-8');
  if (!ADDR.test(token) || Object.keys(q).some(k => !['t', '_vercel_share'].includes(k))) return res.status(400).json({error: 'bad_request'});
  try {
    const chain = await chainOf(token), v = chain && await chart(token, chain);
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

'use strict';
// What a token was worth, with a history that was checked (27/12/2026; the robots do the same in scripts/radar/price_path.py).
// The candles of GeckoTerminal are asked first and compared with what DEX Screener says the same pool was worth 1 h, 6 h and 24 h ago: for
// $RATTLE they told US$ 420 thousand, flat, while the token had fallen to US$ 29 thousand. Candles that tell another price, or that do not
// come, give way to the chain: every swap of the pool, the last one worth the price of now.
const HOUR = 3600;
const SWAP_V4 = '0x40e9cecb9f5f1f1c5b9c97dec2917b7ee92e57ba5563708daca94dd84ad7112f', SWAP_V3 = '0xc42079f94a6350d7e6235f29174924f928cc2ac818eb64fed8004e115fbcca67',
  SYNC_V2 = '0x1c411e9a96e071241c2f21f7726b17ae89e3cab4c78be50e062b03a9fffbbad1';
const NET = {
  robinhood: {url: 'https://rpc.mainnet.chain.robinhood.com', pm: '0x8366a39cc670b4001a1121b8f6a443a643e40951', span: 10e6, sec: .1, days: 41, at: 4},
  base: {url: 'https://base-rpc.publicnode.com', pm: '0x498581ff718922c3f8e6a244956af099b2652b2b', span: 50000, sec: .2, days: 27, at: 8},      // the public node keeps ~28 days
  // Uniswap's vault and the one of Calamari: the same kind of pool, the same event
  ink: {url: 'https://ink-rpc.publicnode.com', pm: ['0x360e68faccca8ca495c1b759fd9eee466db9fb32', '0x6e4723a612831afb9f5b2a5ae22723c37aab9560'], span: 50000, sec: 1, days: 41, at: 8},
};
const ETH = new Set(['0x0000000000000000000000000000000000000000', '0x0bd7d308f8e1639fab988df18a8011f41eacad73', '0x4200000000000000000000000000000000000006']);
const ETH_URL = 'https://api.geckoterminal.com/api/v2/networks/robinhood/pools/0x52e65b17fb6e5ba00ed806f37afcd2daa50271ca/ohlcv/hour?aggregate=1&limit=1000&currency=usd&token=0x0bd7d308f8e1639fab988df18a8011f41eacad73';
const OFF = Math.log(2);

// The candles tell the same story as the quote? c = [[when, close, high, low], ...], old to new. change = {h1, h6, h24} in %.
function agrees(c, price, change, now) {
  if (!c.length || !(price > 0)) return false;
  const far = [];
  for (const [h, chg] of [[0, 0], [1, change.h1], [6, change.h6], [24, change.h24]]) {
    if (!Number.isFinite(chg) || chg <= -99.9 || c[0][0] > now - h * HOUR) continue;
    let k = c.length - 1; while (k > 0 && c[k][0] > now - h * HOUR) k--;
    far.push(Math.abs(Math.log(c[k][1] * (1 + chg / 100) / price)));
  }
  far.sort((a, b) => a - b);
  return !far.length || (far[(far.length - 1) >> 1] + far[far.length >> 1]) / 2 <= OFF;
}

async function rpc(net, method, params, end) {
  let last;
  for (let i = 0; i < 6; i++) {
    const left = end - Date.now();
    if (left < 300) throw Error('out of time');
    try {
      const r = await fetch(net.url, {method: 'POST', headers: {'content-type': 'application/json', 'user-agent': 'nexora-scan/1.0'}, body: JSON.stringify({jsonrpc: '2.0', id: 1, method, params}), signal: AbortSignal.timeout(Math.min(12000, left))});
      const d = r.ok ? await r.json() : null;
      if (d && !d.error) return d.result;
      last = Error(d ? String(d.error.message).slice(0, 120) : 'HTTP ' + r.status);
      if (d && /range|results|exceed|limit of|too many/i.test(last.message) && method === 'eth_getLogs' && !/rate/i.test(last.message)) { last.split = true; throw last; }
    } catch (e) { if (e.split) throw e; last = e; }
    await new Promise(ok => setTimeout(ok, 250 * (i + 1) + Math.random() * 200));
  }
  throw last;
}
async function logs(net, lo, hi, topics, address, end) {
  const wins = [], out = [];
  for (let a = lo; a <= hi; a += net.span) wins.push([a, Math.min(hi, a + net.span - 1)]);
  let next = 0, stop = null;
  const one = async (a, b) => {
    try { return await rpc(net, 'eth_getLogs', [{fromBlock: '0x' + a.toString(16), toBlock: '0x' + b.toString(16), topics, address}], end); }
    catch (e) { if (!e.split || b - a < 100) throw e; const m = Math.floor((a + b) / 2); return [...await one(a, m), ...await one(m + 1, b)]; }
  };
  await Promise.all(Array.from({length: Math.min(net.at, wins.length)}, async () => { while (next < wins.length && !stop) { const i = next++; try { out[i] = await one(...wins[i]); } catch (e) { stop = e; } } }));
  if (stop) throw stop;
  return out.flat();
}
// the price of each swap, in raw units of the other coin; first = the token is the first coin of the pool
function raw(lg, first) {
  const d = lg.data.slice(2), w = i => BigInt('0x' + (d.slice(64 * i, 64 * i + 64) || '0'));
  let p;
  if (lg.topics[0] === SYNC_V2) { const a = Number(w(0)), b = Number(w(1)); p = a && b ? b / a : 0; } else p = (Number(w(2)) / 2 ** 96) ** 2;
  return p > 0 ? first ? p : 1 / p : 0;
}

// US$ per ETH, hour by hour (the same on every chain); null = not read now, and the value of today is used for the whole line
let eth = null;
async function ethHours() {
  if (eth && Date.now() - eth.ms < 1800e3) return eth.v;
  try {
    const r = await fetch(ETH_URL, {headers: {Accept: 'application/json'}, signal: AbortSignal.timeout(5000)}), d = r.ok ? await r.json() : null, L = d && d.data.attributes.ohlcv_list;
    if (L && L.length > 100) eth = {ms: Date.now(), v: new Map(L.map(c => [Math.floor(c[0] / HOUR), +c[4]]))};
  } catch {}
  return eth && eth.v;
}

// When a block was made. A server a little behind the others does not have the newest one yet and answers null: another is asked.
async function stamp(net, b, end) {
  for (let i = 0; i < 4; i++) {
    const k = await rpc(net, 'eth_getBlockByNumber', ['0x' + b.toString(16), false], end);
    if (k && k.timestamp) return [b, parseInt(k.timestamp, 16)];
    await new Promise(ok => setTimeout(ok, 250 * (i + 1)));
  }
  throw Error('block not read');
}
// [[when, US$], ...] of every swap of the pool since `since` (seconds). q = {chain, pool, token, quote, price}
async function swaps(q, since, ms = 20000) {
  const net = NET[q.chain], end = Date.now() + ms, now = Date.now() / 1000;
  if (!net || !q.quote || !(q.price > 0)) return [];
  const head = parseInt(await rpc(net, 'eth_blockNumber', [], end), 16), from = Math.max(since || 0, now - net.days * 86400), lo = Math.max(1, Math.floor(head - (now - from) / net.sec - 3000 / net.sec)), mid = Math.floor((lo + head) / 2);
  const four = q.pool.length === 66, clock = Promise.all([lo, mid, head].map(b => stamp(net, b, end)));
  clock.catch(() => {});                                     // it is awaited below; if the logs fail first, nobody would hear it and Node ends the whole program (30/12/2026)
  let L = await logs(net, lo, head, four ? [SWAP_V4, q.pool] : [SWAP_V3], four ? net.pm : q.pool, end);
  if (!L.length && !four) L = await logs(net, lo, head, [SYNC_V2], q.pool, end);
  const first = q.token.toLowerCase() < q.quote.toLowerCase(), T = await clock;
  const when = b => { const [x, y] = b <= T[1][0] ? [T[0], T[1]] : [T[1], T[2]]; return x[1] + (y[1] - x[1]) * (b - x[0]) / Math.max(1, y[0] - x[0]); };
  const P = L.map(lg => [when(parseInt(lg.blockNumber, 16)), raw(lg, first)]).filter(p => p[1] > 0);
  if (!P.length) return [];
  const E = ETH.has(q.quote.toLowerCase()) ? await ethHours() : null, e0 = E && [...E.values()].length ? E.get(Math.max(...E.keys())) : 0, k = q.price / P[P.length - 1][1];
  return P.map(([t, p]) => [t, p * k * (e0 && E.get(Math.floor(t / HOUR)) ? E.get(Math.floor(t / HOUR)) / e0 : 1)]).filter(p => p[0] >= from);
}
const short = v => +Number(v).toPrecision(6);
// [[when, close, high, low], ...] every `step` seconds
function candles(S, step) {
  const out = new Map();
  for (const [t, v] of S) { const b = Math.floor(t / step) * step, c = out.get(b); c ? (c[1] = v, c[2] = Math.max(c[2], v), c[3] = Math.min(c[3], v)) : out.set(b, [b, v, v, v]); }
  return [...out.values()].sort((a, b) => a[0] - b[0]).map(c => [c[0], short(c[1]), short(c[2]), short(c[3])]);
}

// How far below its own top: the last 72 h (highs) and the whole life (closes). The second best hour, never one wick. th = the policy's thresholds
const second = v => { const s = [...v].sort((a, b) => a - b); return s.length > 1 ? s[s.length - 2] : s[0] || 0; };
function fall(c, price, now, th) {
  if (c.length < 6 || !(price > 0)) return {day3: null, life: null, out: false};
  const near = c.filter(x => x[0] >= now - 72 * HOUR), t3 = second((near.length ? near : c).map(x => x[2])), t = second(c.map(x => x[1]));
  const pct = x => x ? Math.round(1000 * (1 - price / x)) / 10 : null, day3 = pct(t3), life = pct(t);
  // floor: under this price it is out at once (the robots' lists carry it to the page)
  return {day3, life, out: day3 >= th.max_drawdown_pct || life >= th.critical_drawdown_pct, floor: Math.max((1 - th.max_drawdown_pct / 100) * t3, (1 - th.critical_drawdown_pct / 100) * t)};
}
module.exports = {agrees, swaps, candles, fall, raw, NET, SWAP_V4, SWAP_V3, SYNC_V2};

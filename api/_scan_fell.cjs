'use strict';
// WHY IT FELL (31/12/2026, the owner: "se o token caiu muito, voce tem que pesquisar o porque que ele caiu tanto"). Every swap of its pool is read on the chain, the two hours in
// which it lost the most are found, and the ones who traded in them are counted: how many sold and bought, for how much, how much of the sales the three largest made, and whether
// the group of the dev or wallets of the map were among them. $OOZE: 22/12, 15:23 to 17:27 UTC, 61% down, 46 wallets selling three times what was bought, and no dev.
// It says what happened, never why somebody sold: that is not on the chain. The first half hour of a token is left out: in it nearly everybody is a launch robot.
const L = require('./_scan_lib.cjs'), PATH = require('./_price_path.cjs');
const lc = a => String(a || '').toLowerCase();
const SPAN_S = 7200, STEP_S = 600, SKIP_S = 1800, DAYS = 41, MOST = 60000, MANY_TX = 1500, MIN = 25;      // MIN: a worst stretch smaller than this % is a slow fall, and it is said so
const signed = x => { const v = BigInt('0x' + x); return v >> 255n ? v - (1n << 256n) : v; };

// S: [[when, price], ...] old to new → {a, z, d}: the stretch of up to two hours that lost the most, between the closes of ten minutes (one odd swap does not make it)
function worst(S, since) {
  const C = new Map();
  for (const [t, p] of S) if (t >= since) C.set(Math.floor(t / STEP_S), [t, p]);
  const K = [...C.keys()].sort((a, b) => a - b);
  let best = null;
  for (let i = 0; i < K.length; i++) for (let j = i + 1; j < K.length && (K[j] - K[i]) * STEP_S <= SPAN_S; j++) {
    const d = 100 * (1 - C.get(K[j])[1] / C.get(K[i])[1]);
    if (!best || d > best.d) best = { a: C.get(K[i])[0], z: C.get(K[j])[0], d };
  }
  return best;
}
// T: [{w, sold, bought}] in dollars; what is kept of it
function tell(T, group = new Set(), mine = new Set()) {
  const by = f => { const m = new Map(); for (const t of T) if (t[f]) m.set(t.w, (m.get(t.w) || 0) + t[f]); return [...m].sort((a, b) => b[1] - a[1]); }, S = by('sold'), B = by('bought'), sum = l => l.reduce((n, x) => n + x[1], 0);
  return { s: S.length, b: B.length, us: Math.round(sum(S)), ub: Math.round(sum(B)), top: sum(S) ? Math.round(100 * sum(S.slice(0, 3)) / sum(S)) : 0, ...(group.size ? { dev: S.some(x => group.has(x[0])) ? 1 : 0 } : {}), my: S.filter(x => mine.has(x[0])).length };
}

// x: {token, pool, quote, priceUsd, born (s), group: [wallets of the dev], mine: [wallets of the map]}
async function read(x, deadline) {
  const token = lc(x.token), quote = lc(x.quote), four = String(x.pool).length === 66;
  if (!/^0x[0-9a-f]{40}$/.test(quote) || !(x.priceUsd > 0)) return null;
  const head = await L.head(), now = Math.round(Date.now() / 1000), from = Math.max(x.born || 0, now - DAYS * 86400), lo = Math.max(L.oldest(), Math.floor(head - (now - from) / L.NET.sec - 900 / L.NET.sec), 1);
  const span = Number.isFinite(L.NET.span) ? L.NET.span : 5e6, slim = l => { const d = l.data.slice(2), a = l.topics[0] === PATH.SWAP_V4 ? -1n : 1n; return { b: L.int(l.blockNumber), i: L.int(l.logIndex), tx: l.transactionHash, x: signed(d.slice(0, 64)) * a, y: signed(d.slice(64, 128)) * a, l }; };
  let R = [];
  for (const at of four ? L.vaults().map(v => v[0]) : [lc(x.pool)]) {
    R = await L.logs(lo, head, four ? [PATH.SWAP_V4, x.pool] : [PATH.SWAP_V3], { address: at, span, workers: 4, deadline, most: MOST, slim });
    if (R.length) break;
  }
  if (R.length < 20) return null;
  R.sort((a, b) => a.b - b.b || a.i - b.i);
  // x and y are what the pool got of each coin (V3 says so; V4 counts from the side of who trades): the token going in is a sale
  const first = token < quote, times = await L.blockTimes([R[0].b, R[R.length - 1].b]), t0 = times[R[0].b], t1 = times[R[R.length - 1].b];
  if (!t0 || !t1) return null;
  const when = b => t0 + (t1 - t0) * (b - R[0].b) / Math.max(1, R[R.length - 1].b - R[0].b), S = R.map(r => [when(r.b), PATH.raw(r.l, first)]).filter(p => p[1] > 0);
  const w = worst(S, (x.born || 0) + SKIP_S);
  if (!w) return null;
  if (w.d < MIN) return { slow: 1, d: Math.round(w.d), at: Math.round(w.a), ck: now };
  const I = R.filter(r => when(r.b) >= w.a && when(r.b) <= w.z), txs = [...new Set(I.map(r => r.tx))];
  if (txs.length > MANY_TX) return { at: Math.round(w.a), to: Math.round(w.z), d: Math.round(w.d), n: txs.length, ck: now };
  const got = await L.batch(txs.map(h => ['eth_getTransactionByHash', [h]])), who = new Map(txs.map((h, i) => [h, got[i] && lc(got[i].from)]));
  if ([...who.values()].filter(Boolean).length < txs.length * .95) return null;
  const usd = x.priceUsd / S[S.length - 1][1];                // what one raw unit of the other coin is worth today, times the decimals of the token
  const T = I.map(r => { const inTok = first ? r.x : r.y, q = Number(first ? r.y : r.x) * usd / 10 ** (x.decimals ?? 18); return { w: who.get(r.tx), sold: inTok > 0n ? Math.abs(q) : 0, bought: inTok < 0n ? Math.abs(q) : 0 }; }).filter(t => t.w);
  return { at: Math.round(w.a), to: Math.round(w.z), d: Math.round(w.d), ...tell(T, new Set((x.group || []).map(lc)), new Set((x.mine || []).map(lc))), ck: now };
}
module.exports = { read, worst, tell, SKIP_S, MIN };

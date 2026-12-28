'use strict';
// Who really traded a token in the last 24 hours, read on the chain (28/12/2026). GeckoTerminal answers with an empty list for many pools of Ink
// ($SIPHON: 0 trades there, 201 different sellers on the chain) and refuses part of the requests on every chain, and an empty list was read as "nobody
// trades it". Here: the Swap events of the pool, the newest first, and who signed each transaction.
//   {last: when the last trade was, rows: [{at, kind: 'buy' | 'sell', from, usd}]}, the format _scan_token.cjs uses. null = could not be read.
const L = require('./_scan_lib.cjs');
const POOL = require('./_scan_pool.cjs');
const DAY = 86400, MOST = 400;                       // trades looked at (GeckoTerminal gives 300)
const sig = (h, i) => BigInt.asIntN(256, BigInt('0x' + (h.slice(2 + 64 * i, 66 + 64 * i) || '0')));
const V2 = new Set([L.T.SWAP_V2, L.T.SWAP_AERO]);

// Is the token the first coin of the pool? V4: as the pool was made (the pair of DEX Screener says WETH for a pool of plain ETH, and that changes the order).
async function firstCoin(pool, token, quote, createdAt, head, v) {
  const view = (to, data) => L.call('eth_call', [{ to, data }, 'latest'], { tries: 3 }).catch(e => { if (e.soft) throw e; return null; });
  if (pool.length !== 66) { const a = await view(pool, '0x0dfe1681'); return a && a.length >= 66 ? L.unpad(a.slice(0, 66)) === token : null; }
  const k = await view(v.posm, '0x86b6be7d' + pool.slice(2, 52).padEnd(64, '0'));
  if (k && k.length >= 2 + 64 * 5 && BigInt('0x' + k.slice(66, 130)) !== 0n) return '0x' + k.slice(26, 66) === token;
  if (createdAt && L.NET.steady) {
    const b = Math.round(head - (Date.now() / 1000 - createdAt) / L.NET.sec), i = (await L.logs(Math.max(0, b - 1200), Math.min(head, b + 1200), [L.T.INIT_V4, pool], { address: v.pm }))[0];
    if (i) return L.unpad(i.topics[2]) === token;
  }
  return quote ? BigInt(token) < BigInt(quote) : null;
}

async function read({ pool, token, quote, priceUsd, decimals = 18, createdAt, head }) {
  head = head || await L.head();
  const v4 = pool.length === 66, v = v4 ? await POOL.vaultOf(pool) : null;
  if (v4 && !v) return null;
  const first = await firstCoin(pool, token, quote, createdAt, head, v);
  if (first == null) return null;
  const day = Math.round(DAY / L.NET.sec), topics = v4 ? [L.T.SWAP_V4, pool] : [[...L.SWAPS].concat(L.T.SWAP_AERO).filter((t, i, a) => a.indexOf(t) === i && t !== L.T.SWAP_V4)];
  // a busy pool: the last hours are enough; a quiet one: the whole day
  let rows = [], hi = head;
  for (const part of [1 / 24, 1 / 6, 1]) {
    const lo = Math.max(0, head - Math.round(day * part));
    if (lo > hi) continue;
    rows = rows.concat(await L.logs(lo, hi, topics, { address: v4 ? v.pm : pool }));
    hi = lo - 1;
    if (new Set(rows.map(r => r.transactionHash)).size >= MOST) break;
  }
  rows.sort((a, b) => L.int(b.blockNumber) - L.int(a.blockNumber) || L.int(b.logIndex) - L.int(a.logIndex));
  const hs = [...new Set(rows.map(r => r.transactionHash))].slice(0, MOST), keep = new Set(hs);
  rows = rows.filter(r => keep.has(r.transactionHash));
  const txs = await L.batch(hs.map(h => ['eth_getTransactionByHash', [h]])), from = new Map(hs.map((h, i) => [h, txs[i] && String(txs[i].from).toLowerCase()]));
  if (hs.length && [...from.values()].filter(Boolean).length < hs.length * 0.9) return null;
  const at = await L.blockTimes(rows.map(r => L.int(r.blockNumber))), out = [];
  for (const r of rows) {
    const who = from.get(r.transactionHash), t = at[L.int(r.blockNumber)];
    if (!who || !t) continue;
    // how much of the token went into the pool (a sale) or came out of it (a buy); V4 counts from the side of who trades
    let n;
    if (V2.has(r.topics[0])) n = first ? sig(r.data, 0) - sig(r.data, 2) : sig(r.data, 1) - sig(r.data, 3);
    else n = sig(r.data, first ? 0 : 1) * (v4 ? -1n : 1n);
    if (n) out.push({ at: t, kind: n > 0n ? 'sell' : 'buy', from: who, usd: Math.round(Math.abs(Number(n)) / 10 ** decimals * (priceUsd || 0) * 100) / 100 });
  }
  return { last: out.length ? Math.max(...out.map(r => r.at)) : null, rows: out, chain: 1 };
}
module.exports = { read };

'use strict';
// Who really traded a token in the last 24 hours, read on the chain (28/12/2026). GeckoTerminal answers with an empty list for many pools of Ink
// ($SIPHON: 0 trades there, 201 different sellers on the chain) and refuses part of the requests on every chain, and an empty list was read as "nobody
// trades it". Here: the Swap events of the pool, the newest first, and who signed each transaction.
//   {last: when the last trade was, rows: [{at, kind: 'buy' | 'sell', from, usd}]}, the format _scan_token.cjs uses. null = could not be read.
const L = require('./_scan_lib.cjs');
const POOL = require('./_scan_pool.cjs');
const DAY = 86400, MOST = 400;                       // trades looked at (GeckoTerminal gives 300)
const sig = (h, i) => BigInt.asIntN(256, BigInt('0x' + (h.slice(2 + 64 * i, 66 + 64 * i) || '0')));
// The EntryPoint of ERC-4337 (v0.6 to v0.9), the contract every smart account goes through. Who signs a transaction to it only delivers the operations of
// other people's accounts: a service has dozens of such wallets, all fed by one (28/12/2026: $SUMI was refused as a farm for that; 98 deliverers had
// brought the trades of 253 different accounts in 8 hours).
const ENTRY = new Set(['0x5ff137d4b0fdcd49dca30c7cf57e578a026d2789', '0x0000000071727de22e5e9d8baf0edac6f37da032', '0x4337084d9e255ff0702461cf8895ce9e3b5ff108', '0x433709009b8330fda32311df1c2afa402ed8d009']);
const USER_OP = '0x49628fd1471006c1482da88028e9ce4dbb080b815c9b0344d39e5a8e6ec1419f', delivery = t => !!t && ENTRY.has(String(t.to).toLowerCase());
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
  // of a delivery, who asked for each trade: the account of the first operation that ends after it in the same transaction
  const brought = hs.filter((h, i) => delivery(txs[i])), ops = new Map();
  if (brought.length) {
    const rc = await L.batch(brought.map(h => ['eth_getTransactionReceipt', [h]]));
    if (rc.filter(Boolean).length < brought.length * 0.9) return null;
    brought.forEach((h, i) => ops.set(h, ((rc[i] || {}).logs || []).filter(l => l.topics[0] === USER_OP && ENTRY.has(String(l.address).toLowerCase())).map(l => [L.int(l.logIndex), L.unpad(l.topics[2])]).sort((a, b) => a[0] - b[0])));
  }
  const asked = r => { const o = ops.get(r.transactionHash); return o ? (o.find(x => x[0] > L.int(r.logIndex)) || [])[1] : from.get(r.transactionHash); };
  const at = await L.blockTimes(rows.map(r => L.int(r.blockNumber))), out = [];
  for (const r of rows) {
    const who = asked(r), t = at[L.int(r.blockNumber)];
    if (!who || !t) continue;
    // how much of the token went into the pool (a sale) or came out of it (a buy); V4 counts from the side of who trades
    let n;
    if (V2.has(r.topics[0])) n = first ? sig(r.data, 0) - sig(r.data, 2) : sig(r.data, 1) - sig(r.data, 3);
    else n = sig(r.data, first ? 0 : 1) * (v4 ? -1n : 1n);
    if (n) out.push({ at: t, kind: n > 0n ? 'sell' : 'buy', from: who, usd: Math.round(Math.abs(Number(n)) / 10 ** decimals * (priceUsd || 0) * 100) / 100 });
  }
  return { last: out.length ? Math.max(...out.map(r => r.at)) : null, rows: out, chain: 1 };
}

// One hand behind many wallets (28/12/2026). On Ink a single wallet fed 11,802 others, and the tokens they traded among themselves looked like the ones that
// rise the most: 930 of the 944 addresses that received $MIM were theirs. So: who sent the first money to the wallets that trade the token? The nodes of Ink
// keep every block, and a wallet's first one is found by halves. A bridge or an exchange (it signed 1,000 or more) feeds everyone and is not a hand.
//   {n: wallets looked at, k: fed by the same one, by} or null (not read)
const LOOK = 24, SERVICE = 1000, HAND = { min: 8, share: 0.4 };
async function oneHand(rows, skip = new Set()) {
  const ws = [...new Set([...rows].sort((a, b) => b.at - a.at).map(r => r.from))].filter(a => !skip.has(a)).slice(0, LOOK);
  if (ws.length < HAND.min) return { n: ws.length, k: 0, by: null };
  const head = await L.head(), lo = new Map(ws.map(w => [w, 0])), hi = new Map(ws.map(w => [w, head]));
  for (;;) {
    const act = ws.filter(w => hi.get(w) - lo.get(w) > 1);
    if (!act.length) break;
    const mid = act.map(w => '0x' + ((lo.get(w) + hi.get(w)) >> 1).toString(16));
    const r = await L.batch(act.flatMap((w, i) => [['eth_getBalance', [w, mid[i]]], ['eth_getTransactionCount', [w, mid[i]]]]), { size: 48 });
    act.forEach((w, i) => {
      const b = r[2 * i], n = r[2 * i + 1], m = Number(mid[i]);
      if (b == null || n == null) lo.set(w, -1), hi.set(w, -1);
      else if (BigInt(b) || BigInt(n)) hi.set(w, m); else lo.set(w, m);
    });
  }
  const read = ws.filter(w => hi.get(w) > 0), nums = [...new Set(read.map(w => hi.get(w)))];
  if (read.length < ws.length * 0.8) return null;
  const blocks = new Map((await L.batch(nums.map(n => ['eth_getBlockByNumber', ['0x' + n.toString(16), true]]), { size: 4 })).map((b, i) => [nums[i], b])), by = new Map();
  for (const w of read) {
    const txs = (blocks.get(hi.get(w)) || {}).transactions || [], paid = txs.filter(t => String(t.to).toLowerCase() === w && BigInt(t.value)), inside = paid.length ? paid : txs.filter(t => !delivery(t) && String(t.input).toLowerCase().includes(w.slice(2)));
    if (inside.length) { const f = String(inside[0].from).toLowerCase(); if (f !== w) by.set(f, (by.get(f) || 0) + 1); }
  }
  const top = [...by].sort((a, b) => b[1] - a[1])[0];
  if (!top || top[1] < HAND.min || top[1] < read.length * HAND.share) return { n: read.length, k: top ? top[1] : 0, by: null };
  const [n, c] = await L.batch([['eth_getTransactionCount', [top[0], 'latest']], ['eth_getCode', [top[0], 'latest']]]);
  if (n == null || c == null) return null;
  return Number(n) >= SERVICE || !(c === '0x' || c.startsWith('0xef0100')) ? { n: read.length, k: 0, by: null } : { n: read.length, k: top[1], by: top[0] };
}
module.exports = { read, oneHand, ENTRY };

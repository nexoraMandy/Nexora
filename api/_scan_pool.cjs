'use strict';
// The money really in the pool, and who took liquidity out: the server side of scripts/radar/pool_lp.py (22/12/2026).
// Five tokens passed every check with an empty pool: the dev added ETH, took everything out minutes later, and the public quote
// went on showing the old liquidity. Read on chain here: every position of the V4 pool (ModifyLiquidity events, priced at the
// current tick) or the balance of a V2 / V3 pool; who signed each removal; and the other pools the dev group opened and emptied.
const L = require('./_scan_lib.cjs');

const MODIFY = '0xf208f4912782fd25c7f114ca3723a2d5dd6f3bcc3ac8db5af63baa85f711d5ec';
const BURN_V2 = '0xdccd412f0b1252819cb1fd330b93224ca42612892bb3f4f789976e6d81936496';
const BURN_V3 = '0x0c396cd989a39f4459b5fa1aed6a9a8dcdbc45908acfd67e028cd568da98982c';
const ADDS = new Set(['0x4c209b5fc8ad50758f13e2e1088ba56a560dff690a1c6fef26394f4c03821c4f', '0x7a53080ba414158be7ec69b987b5fb7d07dee101fe85488f0853ae16239d0bde']);
const T_MINT_V3 = '0x7a53080ba414158be7ec69b987b5fb7d07dee101fe85488f0853ae16239d0bde', INCREASE_V3 = '0x3067048beee31b25b2f1681f88dac838c8bba36af25bfb2b7cf7473a5847e35f';
const SPAN = 10000000, BEFORE = 3000, LOOKBACK = 7 * 86400;
const MAX_WALLETS = 24, MAX_POOLS = 12, MAX_TXS = 600, MIN_SHARE = 0.2;
const VIA = { seed: 0, funder: 1, eth: 2, weth: 3, usdg: 3, quote: 3, sibling: 4, token: 5 };
const lc = a => String(a || '').toLowerCase();

class Unread extends Error {}
function rethrow(e, what) {
  if (e.soft || e instanceof Unread) throw e;
  if (L.Limited && e instanceof L.Limited) { const b = new L.Incomplete('pool: the node is busy'); b.soft = true; throw b; }
  throw new Unread(what + ': ' + String(e.message || e).slice(0, 80));
}

// ---------------------------------------------------------------- keccak-256 (the storage slot of a V4 pool)
const RC = ['1', '8082', '800000000000808a', '8000000080008000', '808b', '80000001', '8000000080008081', '8000000000008009', '8a', '88', '80008009',
  '8000000a', '8000808b', '800000000000008b', '8000000000008089', '8000000000008003', '8000000000008002', '8000000000000080', '800a',
  '800000008000000a', '8000000080008081', '8000000000008080', '80000001', '8000000080008008'].map(x => BigInt('0x' + x));
const ROT = [[0, 36, 3, 41, 18], [1, 44, 10, 45, 2], [62, 6, 43, 15, 61], [28, 55, 25, 21, 56], [27, 20, 39, 8, 14]];
const M64 = (1n << 64n) - 1n, rol = (x, n) => (n ? ((x << BigInt(n)) | (x >> BigInt(64 - n))) & M64 : x), I5 = [0, 1, 2, 3, 4];
function keccak(bytes) {                                          // up to 135 bytes: one block is all that is needed here
  const b = Buffer.alloc(136); Buffer.from(bytes).copy(b); b[bytes.length] ^= 1; b[135] ^= 0x80;
  let a = I5.map(() => [0n, 0n, 0n, 0n, 0n]);
  for (let i = 0; i < 17; i++) a[i % 5][Math.floor(i / 5)] = b.readBigUInt64LE(8 * i);
  for (const rc of RC) {
    const c = I5.map(x => a[x].reduce((p, q) => p ^ q, 0n)), d = I5.map(x => c[(x + 4) % 5] ^ rol(c[(x + 1) % 5], 1)), t = I5.map(() => []);
    for (const x of I5) for (const y of I5) t[y][(2 * x + 3 * y) % 5] = rol(a[x][y] ^ d[x], ROT[x][y]);
    a = I5.map(x => I5.map(y => t[x][y] ^ (~t[(x + 1) % 5][y] & M64 & t[(x + 2) % 5][y])));
    a[0][0] ^= rc;
  }
  const o = Buffer.alloc(32); for (let i = 0; i < 4; i++) o.writeBigUInt64LE(a[i][0], 8 * i);
  return o.toString('hex');
}

// ---------------------------------------------------------------- positions of a V4 pool
const word = (d, i) => d.slice(2 + 64 * i, 66 + 64 * i);
const signed = h => BigInt.asIntN(256, BigInt('0x' + h));
function modify(lg) {
  return { pool: lc(lg.topics[1]), by: L.unpad(lg.topics[2]), lo: Number(signed(word(lg.data, 0))), hi: Number(signed(word(lg.data, 1))),
    delta: signed(word(lg.data, 2)), salt: word(lg.data, 3), tx: lg.transactionHash, block: L.int(lg.blockNumber) };
}
function positions(events) {
  const m = new Map();
  for (const e of events) {
    const k = [e.by, e.salt, e.lo, e.hi].join('|'), p = m.get(k) || { by: e.by, salt: e.salt, lo: e.lo, hi: e.hi, liq: 0n };
    p.liq += e.delta; m.set(k, p);
  }
  return [...m.values()].filter(p => p.liq > 0n);
}
function amounts(sqrt, pos) {                                     // [currency0, currency1], raw units
  let a0 = 0, a1 = 0;
  for (const q of pos) {
    const s0 = Math.pow(1.0001, q.lo / 2), s1 = Math.pow(1.0001, q.hi / 2), x = Math.min(Math.max(sqrt, s0), s1), l = Number(q.liq);
    a0 += l * (1 / x - 1 / s1); a1 += l * (x - s0);
  }
  return [a0, a1];
}

const view = async (to, data) => {
  const r = await L.call('eth_call', [{ to, data }, 'latest'], { tries: 3 }).catch(e => rethrow(e, 'call'));
  if (!r || r === '0x') throw new Unread('call ' + data.slice(0, 10) + ' empty');
  return r;
};
// `keep` (saved with the analysis): the pool's events are asked by check() and again by linked(); short lists are read once.
const KEEP_ROWS = 300;
async function logs(lo, head, topics, address, deadline, keep) {
  const key = keep && [address, topics.join(), lo, head].join('|');
  if (key && keep[key]) return keep[key];
  const rows = await L.logs(Math.max(0, lo), head, topics, { address, span: SPAN, deadline, memo: L.NET.lists ? keep : undefined }).catch(e => rethrow(e, 'logs'));
  if (key && rows.length <= KEEP_ROWS) keep[key] = rows.map(r => ({ topics: r.topics, data: r.data, blockNumber: r.blockNumber, transactionHash: r.transactionHash }));
  return rows;
}
async function many(calls, what) {
  const r = calls.length ? await L.batch(calls, { workers: 3 }).catch(e => rethrow(e, what)) : [];
  if (r.some(x => x == null)) throw new Unread(what);
  return r;
}
async function signers(hashes) {
  const hs = [...new Set(hashes)];
  if (hs.length > MAX_TXS) throw new Unread('too many liquidity transactions');
  const tx = await many(hs.map(h => ['eth_getTransactionByHash', [h]]), 'liquidity transaction');
  return Object.fromEntries(hs.map((h, i) => [h, lc(tx[i].from)]));
}

// The liquidity went into another pool in the same transaction (launchpad graduation, range move): not taken out.
function movedPool(receipt, token, pools) {
  let out = 0n, into = 0n, adds = false;
  for (const lg of (receipt && receipt.logs) || []) {
    const t = lg.topics || [];
    if (ADDS.has(t[0]) || (t[0] === MODIFY && signed(word(lg.data, 2)) > 0n)) adds = true;
    if (t[0] === L.T.TRANSFER && t.length === 3 && lc(lg.address) === token) {
      const v = L.big(lg.data);
      if (pools.includes(L.unpad(t[1]))) out += v;
      if (pools.includes(L.unpad(t[2])) || adds) into += v;
    }
  }
  return adds && into * 10n >= out * 9n;
}

async function removed(token, removals, pools, group) {
  if (!removals.length) return [];
  const who = await signers(removals.map(r => r.tx));
  const mine = new Map(removals.filter(r => group.has(who[r.tx])).map(r => [r.tx, r.block])), hs = [...mine.keys()];
  const rc = await many(hs.map(h => ['eth_getTransactionReceipt', [h]]), 'removal receipt');
  return hs.filter((h, i) => !movedPool(rc[i], token, pools)).map(h => ({ tx: h, wallet: who[h], block: mine.get(h) }));
}

// The vault a V4 pool lives in (Ink has two: Uniswap's and Calamari's) with its position manager and the price of now. Null = in none.
const slot0 = pool => '0x1e2eaeaf' + keccak(Buffer.from(pool.slice(2) + '6'.padStart(64, '0'), 'hex'));
async function vaultOf(pool) {
  for (const [pm, posm] of L.vaults()) {
    const sqrt = BigInt(await view(pm, slot0(pool))) & ((1n << 160n) - 1n);
    if (sqrt || L.vaults().length === 1) return { pm, posm, sqrt };
  }
  return null;
}
async function home(pool) {
  const v = await vaultOf(pool);
  if (!v) throw new Unread('pool of a vault that is not known');
  return v;
}

// Who can take the liquidity out of a V2 or V3 pool, on a chain where GoPlus does not say it: the share the group holds.
// V3: each position is an NFT of a position manager (its owner is asked) or belongs to who made it; V2: the LP token.
async function shareOf(pool, from, head, group, deadline, keep) {
  const mints = await logs(from, head, [T_MINT_V3], pool, deadline, keep), who = [...group];
  if (!mints.length) {
    const total = L.big(await view(pool, '0x18160ddd'));
    const bal = await many(who.map(a => ['eth_call', [{ to: pool, data: '0x70a08231' + L.pad(a).slice(2) }, 'latest']]), 'LP balance');
    return total > 0n ? Number(bal.reduce((a, b) => a + L.big(b), 0n) * 10000n / total) / 10000 : 0;
  }
  const big = mints.map(m => [BigInt('0x' + word(m.data, 1)), m]).sort((a, b) => (b[0] > a[0] ? 1 : -1)).slice(0, 40).map(x => x[1]);
  const hs = [...new Set(big.map(m => m.transactionHash))], rc = await many(hs.map(h => ['eth_getTransactionReceipt', [h]]), 'mint receipt'), ids = new Map();
  rc.forEach(r => r.logs.forEach(l => { if (l.topics[0] === INCREASE_V3 && l.topics.length === 2) ids.set(lc(l.address) + ':' + l.topics[1], [lc(l.address), l.topics[1].slice(2)]); }));
  let mine = 0n, all = 0n;
  const list = [...ids.values()], res = await L.batch(list.flatMap(([m, id]) => [['eth_call', [{ to: m, data: '0x99fbab88' + id }, 'latest']], ['eth_call', [{ to: m, data: '0x6352211e' + id }, 'latest']]]), { workers: 2, tries: 2 });
  const managers = new Set(list.map(x => x[0]));
  list.forEach((x, i) => {                                         // a burned position answers nothing: it holds nothing
    const p = res[2 * i], o = res[2 * i + 1], liq = p && p.length >= 2 + 64 * 8 ? BigInt('0x' + word(p, 7)) : 0n;
    all += liq; if (o && o.length >= 66 && group.has(L.unpad(o.slice(0, 66)))) mine += liq;
  });
  // positions made without a manager: what each address put in and took out
  const own = new Map(), burns = await logs(from, head, [BURN_V3], pool, deadline, keep);
  for (const [rows, i, sign] of [[mints, 1, 1n], [burns, 0, -1n]]) for (const m of rows) { const a = L.unpad(m.topics[1]); if (!managers.has(a)) own.set(a, (own.get(a) || 0n) + sign * BigInt('0x' + word(m.data, i))); }
  for (const [a, v] of own) if (v > 0n) { all += v; if (group.has(a)) mine += v; }
  return all > 0n ? Number(mine * 10000n / all) / 10000 : 0;
}

async function removalsOf(pool, from, head, deadline, keep) {
  if (pool.length === 66) {
    const { pm } = await home(pool);
    const ev = (await logs(from, head, [MODIFY, pool], pm, deadline, keep)).map(modify);
    return { ev, list: ev.filter(e => e.delta < 0n), pools: [pm] };
  }
  const v2 = await logs(from, head, [BURN_V2], pool, deadline, keep);
  const v3 = (await logs(from, head, [BURN_V3], pool, deadline, keep)).filter(x => BigInt('0x' + word(x.data, 0)) > 0n);
  return { ev: [], list: [...v2, ...v3].map(x => ({ tx: x.transactionHash, block: L.int(x.blockNumber) })), pools: [pool] };
}

// The launch contract takes liquidity of the pool out by itself and hands the money to the dev group (pool_lp.auto_sales, rule 5): the owner counts it as a sale by the
// dev (29/12/2026, $MK90). Only the positions of the launch contract, and only money that comes from it.
const MAX_PAID = 8, MAX_AUTO = 40;
const addsIn = rc => (rc.logs || []).some(g => ADDS.has((g.topics || [])[0]) || ((g.topics || [])[0] === MODIFY && modify(g).delta > 0n));
async function autoSales(st, mint, group, head, quote, deadline, keep) {
  const posms = new Set(L.vaults().map(v => v[1])), born = [...new Set(st.ev.filter(e => e.tx === mint.tx && e.delta > 0n && !posms.has(e.by) && !group.has(e.by)).map(e => e.by))];
  const took = new Map(st.ev.filter(e => e.delta < 0n && born.includes(e.by)).map(e => [e.tx, e.block]));
  if (!took.size) return [];
  const who = [mint.signer, ...[...group].filter(a => a !== mint.signer)].slice(0, MAX_PAID), got = [];
  for (const by of born) for (const asset of new Set([...L.money(), ...(coin(quote) ? [coin(quote)] : [])])) for (const ws of L.NET.lists ? [who] : who.map(w => [w])) {
    for (const g of await logs(mint.block, head, [L.T.TRANSFER, L.pad(by), ws.length > 1 ? ws.map(L.pad) : L.pad(ws[0])], asset, deadline, keep)) {
      if (took.has(g.transactionHash)) got.push({ tx: g.transactionHash, block: took.get(g.transactionHash), by, wallet: L.unpad(g.topics[2]), asset, raw: String(L.big(g.data)) });
    }
  }
  const hs = [...new Set(got.map(g => g.tx))].slice(0, MAX_AUTO), rc = await many(hs.map(h => ['eth_getTransactionReceipt', [h]]), 'automatic sale'), moved = new Set(hs.filter((h, i) => addsIn(rc[i])));
  return got.filter(g => hs.includes(g.tx) && !moved.has(g.tx)).sort((a, b) => a.block - b.block);
}

// Who traded the token in the last days, and whether the contract that launched it does most of it, buying and selling for itself (pool_lp.crowd and .house, rule 6, 29/12/2026).
const SWAP_V4 = '0x40e9cecb9f5f1f1c5b9c97dec2917b7ee92e57ba5563708daca94dd84ad7112f';
const HOUSE = { DAYS: 3, MIN: 20, SHARE: .5, SIDE: .2, NET: .01, PEOPLE: 25 };      // PEOPLE: token_gate.MIN_PEOPLE
async function crowd(token, pool, mint, head, deadline) {
  const now = Math.round(Date.now() / 1000), at = await L.call('eth_getBlockByNumber', [L.hex(Math.max(1, head - 100000)), false], { tries: 2 }).catch(e => rethrow(e, 'clock'));
  const lo = Math.max(mint.block, head - Math.ceil(HOUSE.DAYS * 86400 * 100000 / Math.max(1, now - L.int(at.timestamp))));
  const v4 = pool.length === 66, side = v4 ? (await home(pool)).pm : pool;
  const ok = v4 ? new Set((await logs(lo, head, [SWAP_V4, pool], side, deadline)).map(g => g.transactionHash)) : null, per = new Map();
  for (const g of await logs(lo, head, [L.T.TRANSFER], token, deadline)) {
    if (g.topics.length !== 3 || g.data === '0x' || (ok && !ok.has(g.transactionHash))) continue;
    if (!per.has(g.transactionHash)) per.set(g.transactionHash, new Map());
    const d = per.get(g.transactionHash), v = BigInt(g.data), a = L.unpad(g.topics[1]), b = L.unpad(g.topics[2]);
    d.set(a, (d.get(a) || 0n) - v); d.set(b, (d.get(b) || 0n) + v);
  }
  const mag = v => (v < 0n ? -v : v), trades = {}, buys = {};
  let n = 0;
  for (const d of per.values()) {
    const went = d.get(side) || 0n; d.delete(side);
    let who = null;
    for (const [a, v] of d) if (v && went && (v > 0n) !== (went > 0n) && a !== L.A.NATIVE && (!who || mag(v) > mag(d.get(who)))) who = a;
    if (who) { n++; trades[who] = (trades[who] || 0) + 1; buys[who] = (buys[who] || 0) + (d.get(who) > 0n ? 1 : 0); }
  }
  const out = { n, p: Object.keys(trades).length, w: lo > mint.block ? 1 : 0, a: null, h: 0, hb: 0, at: now };
  const big = Object.keys(trades).sort((a, b) => trades[b] - trades[a]).slice(0, 3).filter(a => trades[a] * 5 >= n && a !== token);
  if (big.length && mint.tx) {
    const born = JSON.stringify((await many([['eth_getTransactionReceipt', [mint.tx]]], 'launch'))[0].logs), code = await many(big.map(a => ['eth_getCode', [a, 'latest']]), 'who trades it');
    const i = big.findIndex((a, k) => code[k].length > 60 && born.includes(a.slice(2)));
    if (i >= 0) Object.assign(out, { a: big[i], h: trades[big[i]], hb: buys[big[i]], p: out.p - 1 });
  }
  return out;
}
// What the contracts that kept some of the token in the launch transaction bought and sold in the pool since then (pool_lp.own_trades and .sold_own, rule 7, $RUNNER).
async function ownTrades(token, quote, pool, mint, head, deadline) {
  if (pool.length !== 66) return null;
  const pm = (await home(pool)).pm, rc = (await many([['eth_getTransactionReceipt', [mint.tx]]], 'launch'))[0], kept = new Map();
  let supply = 0n;
  for (const g of rc.logs) {
    if (String(g.address).toLowerCase() !== token || g.topics[0] !== L.T.TRANSFER || g.topics.length !== 3 || g.data === '0x') continue;
    const a = L.unpad(g.topics[1]), b = L.unpad(g.topics[2]), v = BigInt(g.data);
    if (a === L.A.NATIVE) supply += v;
    kept.set(a, (kept.get(a) || 0n) - v); kept.set(b, (kept.get(b) || 0n) + v);
  }
  const all = [...kept].filter(([a, v]) => supply && v * 1000n >= supply && a !== pm && a !== L.A.NATIVE && a !== token).map(x => x[0]).sort();
  const code = all.length ? await many(all.map(a => ['eth_getCode', [a, 'latest']]), 'who got it in the launch') : [];
  const part = v => Number(v * 1000000n / supply) / 1000000, i = BigInt(token) < BigInt(quote) ? 0 : 1, own = {};
  let buy = 0n, sell = 0n, got = 0n;
  for (const a of all.filter((x, k) => code[k].length > 60)) {
    const rows = await logs(mint.block, head, [SWAP_V4, pool, L.pad(a)], pm, deadline);
    let b = 0n, s = 0n, last = null;
    for (const g of rows) { const v = signed(word(g.data, i)); if (v > 0n) b += v; else { s -= v; last = g; } }
    if (rows.length) { own[a] = [part(b), part(s), last && last.transactionHash, last && L.int(last.blockNumber)]; got += kept.get(a); }
    buy += b; sell += s;
  }
  return Object.keys(own).length ? { own, got: part(got), buy: part(buy), sell: part(sell) } : null;
}
const soldOwn = c => !!c && c.sell - c.buy >= HOUSE.NET;
const house = c => c.n >= HOUSE.MIN && c.h >= HOUSE.SHARE * c.n && Math.min(c.hb, c.h - c.hb) >= HOUSE.SIDE * c.h;

// A pool whose liquidity the factory of the launch holds for good (_scan_factory.sealed): what the launch transaction put in it is still there, so its events do not have to be
// read since the launch. Null = this is not the pool of the launch. Money added later by others is left out: the count can only be short.
async function bornIn(pool, tx) {
  if (pool.length !== 66) return null;
  const rc = (await many([['eth_getTransactionReceipt', [tx]]], 'launch'))[0], mine = (rc.logs || []).filter(g => lc((g.topics || [])[1]) === pool);
  const init = mine.filter(g => g.topics[0] === L.T.INIT_V4), ev = mine.filter(g => g.topics[0] === MODIFY).map(modify);
  return init.length && ev.length ? { init, ev } : null;
}

// {usd, out: [{tx, wallet, block}], holds: share of the pool the group can still take out}. `locked`: see bornIn.
async function check(token, pool, priceUsd, mintBlock, head, group, deadline, keep, mint, locked) {
  const born = locked && mint && mint.tx ? await bornIn(pool, mint.tx) : null;
  const from = mintBlock - BEFORE, st = born ? { ev: born.ev, list: [], pools: [] } : await removalsOf(pool, from, head, deadline, keep);
  let quote, raw, per, pos = [], c0, c1;
  if (pool.length === 66) {
    const at = await home(pool), init = born ? born.init : await logs(from, head, [L.T.INIT_V4, pool], at.pm, deadline);
    if (!init.length) throw new Unread('pool older than the launch or not found');
    c0 = L.unpad(init[0].topics[2]); c1 = L.unpad(init[0].topics[3]);
    if (token !== c0 && token !== c1) throw new Unread('pool of another token');
    const s = Number(at.sqrt) / 2 ** 96, p = s * s;
    pos = positions(st.ev);
    const a = amounts(s, pos);
    [quote, raw, per] = token === c0 ? [c1, a[1], p] : [c0, a[0], p ? 1 / p : 0];
  } else {
    c0 = L.unpad(await view(pool, '0x0dfe1681')); c1 = L.unpad(await view(pool, '0xd21220a7'));
    quote = token === c0 ? c1 : c0;
    const bal = async a => Number(BigInt(await view(a, '0x70a08231' + L.pad(pool).slice(2))));
    raw = await bal(quote);
    const s0 = await L.call('eth_call', [{ to: pool, data: '0x3850c7bd' }, 'latest'], { tries: 2 }).catch(e => { if (e.soft) throw e; return null; });
    if (s0 && s0.length > 66) { const p = (Number(BigInt('0x' + word(s0, 0))) / 2 ** 96) ** 2; per = token === c0 ? p : p ? 1 / p : 0; }
    else { const mine = await bal(token); per = mine ? raw / mine : 0; }
  }
  const dec = async a => (a === L.A.NATIVE ? 18 : Number(BigInt(await view(a, '0x313ce567'))));
  const qd = await dec(quote), qUsd = L.money().slice(1).includes(quote) ? 1 : per && priceUsd ? priceUsd / (per * 10 ** (await dec(token) - qd)) : null;
  const usd = !raw ? 0 : qUsd == null ? null : raw / 10 ** qd * qUsd;
  const out = await removed(token, st.list, st.pools, group);
  let holds = 0;
  const total = pos.reduce((a, p) => a + p.liq, 0n);
  if (total && !out.length) {
    const big = pos.filter(p => p.liq * 100n >= total).sort((a, b) => (b.liq > a.liq ? 1 : -1)).slice(0, 40);
    const own = await L.batch(big.map(p => ['eth_call', [{ to: p.by, data: '0x6352211e' + p.salt }, 'latest']]), { workers: 2, tries: 2 }).catch(e => { if (e.soft) throw e; return []; });
    holds = big.reduce((a, p, i) => a + (own[i] && own[i].length >= 66 && group.has(L.unpad(own[i].slice(0, 66))) ? Number(p.liq * 10000n / total) / 10000 : 0), 0);
  } else if (!L.NET.goplus && pool.length === 42 && !out.length) holds = await shareOf(pool, from, head, group, deadline, keep);
  const auto = mint && mint.signer && !out.length ? await autoSales(st, mint, group, head, quote, deadline, keep) : [];
  const who = mint && mint.tx ? await crowd(token, pool, mint, head, deadline) : null;
  const own = who && who.a ? await ownTrades(token, quote, pool, mint, head, deadline) : null;
  return { usd, out, holds, quote, auto, crowd: who, own };
}

// Liquidity taken out by a wallet linked to the dev (via 'lp'), or another pool one of them opened and emptied (via 'rug').
async function linked(token, pool, members, mintBlock, head, deadline, keep, locked) {
  const st = locked ? { list: [], pools: [] } : await removalsOf(pool, mintBlock - BEFORE, head, deadline, keep);
  const out = await removed(token, st.list, st.pools, new Set(Object.keys(members)));
  if (out.length) return out.map(x => ({ wallet: x.wallet, via: 'lp', tx: x.tx, block: x.block }));
  const order = Object.keys(members).sort((a, b) => (VIA[members[a].via] ?? 9) - (VIA[members[b].via] ?? 9)).slice(0, MAX_WALLETS), found = new Map();
  // Base takes 50 000 blocks per query: all the wallets in one list, not one reading of the days for each
  const back = Math.round(LOOKBACK / (L.NET.old ? 2 : L.NET.sec));      // Base had a block every 2 s in the days of the launches that are read with the old node
  const posms = L.vaults().map(v => v[1]);
  for (const w of L.NET.lists ? [order] : order) {
    for (const lg of await logs(mintBlock - back, head, [L.T.TRANSFER, L.pad(L.A.NATIVE), Array.isArray(w) ? w.map(L.pad) : L.pad(w)], posms.length > 1 ? posms : posms[0], deadline, L.NET.lists ? keep : undefined)) {
      if (!found.has(lg.transactionHash)) found.set(lg.transactionHash, Array.isArray(w) ? L.unpad(lg.topics[2]) : w);
    }
  }
  const hs = [...found.keys()].slice(0, 80), rc = await many(hs.map(h => ['eth_getTransactionReceipt', [h]]), 'position receipt'), pools = new Map();
  hs.forEach((h, i) => {
    const opened = new Set(rc[i].logs.filter(l => l.topics[0] === L.T.INIT_V4).map(l => lc(l.topics[1])));
    for (const l of rc[i].logs) {
      if (l.topics[0] !== MODIFY) continue;
      const e = modify(l);
      if (opened.has(e.pool) && e.pool !== pool && e.delta > 0n && !pools.has(e.pool)) pools.set(e.pool, [found.get(h), e.block, lc(l.address)]);
    }
  });
  const bad = [];
  for (const [pid, [w, block, pm]] of [...pools].slice(0, MAX_POOLS)) {
    const ev = (await logs(block, head, [MODIFY, pid], pm, deadline)).map(modify), who = await signers(ev.map(e => e.tx));
    const mine = ev.filter(e => who[e.tx] === w), put = mine.reduce((a, e) => a + (e.delta > 0n ? e.delta : 0n), 0n), took = mine.filter(e => e.delta < 0n);
    if (put > 0n && took.reduce((a, e) => a - e.delta, 0n) * 2n >= put) bad.push({ wallet: w, via: 'rug', tx: took[took.length - 1].tx, block: took[took.length - 1].block, pool: pid });
  }
  return bad;
}

// The other side of a DEX Screener pair in US$ (it can be old: check() has the last word).
function quoteUsd(p) {
  const q = L.num((p.liquidity || {}).quote), u = L.num(p.priceUsd), n = L.num(p.priceNative);
  return q != null && u != null && n > 0 ? Math.round(q * u / n * 100) / 100 : null;
}

// The coin the pool is paired with, when it is not ETH, WETH or a dollar (they are read anyway): the dev is paid his fees in it too.
const coin = q => (q && q !== L.A.NATIVE && !L.money().includes(q) && L.ADDRESS.test(q) ? q : null);

module.exports = { coin, autoSales, crowd, house, ownTrades, soldOwn, HOUSE, check, linked, bornIn, vaultOf, shareOf, quoteUsd, keccak, positions, amounts, modify, movedPool, Unread, MIN_SHARE, MODIFY };

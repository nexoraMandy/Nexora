'use strict';
// Wallet scan: the same 30-day history and NEXORA Score as scripts/radar/wallet_history.py, for one wallet, step by step
// inside the queue worker. Results: REJECTED (contract, robot, cabal group, losses), WATCHLIST (quarantine: never approved,
// independence cannot be proven from public data) or NO_DATA. The score parts and the cuts stay on the server (Fase V).
//
// Reading the history: the official RPC answers eth_getLogs without a contract address only 30 000 blocks at a time, so the
// tokens the wallet received in the 30 days are found window by window (newest first, up to 30 minutes); the tokens
// that left the wallet are then read per token (10 million blocks per request). If time runs out, the result says how many
// days were read. Tokens that only left the wallet in the window (bought before it) are not found: they could not count as
// complete positions anyway (no cost inside the window).
//
// Base (28/12/2026): no public node answers logs for a wallet, only for a contract. There the history is every transaction the wallet
// signed, one by one (sender and nonce), and what each receipt says; the state goes back ~28 days, so 27 days are read. A token somebody
// sent to the wallet is not seen: selling it counts as an incomplete position, never as profit. Ink is read the same way, with its 30 days whole.
const L = require('./_scan_lib.cjs');
const DATA = require('./_scan_data.json');

const W = DATA.wallet;
const STABLES = new Set(W.STABLE_SYMBOLS);
const DAYS = () => L.NET.days || W.DAYS;
const home = () => L.CHAIN === 'robinhood';
const vault = a => L.vaults().some(v => v[0] === a);           // where the V4 pools of the chain live (Ink has two)
const DISCOVER_BUDGET_MS = Number(process.env.SCAN_WALLET_DISCOVER_MS || 30 * 60 * 1000);
const MAX_ROWS = 40000;
const STAGES = ['kind', 'window', 'discover', 'outgoing', 'receipts', 'pools', 'meta', 'prices', 'market', 'finish'];
const lc = a => String(a || '').toLowerCase();
const KNOWN = process.env.SCAN_NO_KNOWN ? {} : (DATA.knownWallets || {});

const word = (data, i) => '0x' + data.slice(2 + 64 * i, 2 + 64 * (i + 1));
function sint(h) {
  const v = BigInt(h);
  return v >= 1n << 255n ? v - (1n << 256n) : v;
}
const babs = v => (v < 0n ? -v : v);

// ---------------------------------------------------------------- 0. what the address is
async function kind(job) {
  const s = job.s;
  const k = await L.codeKinds([job.address]);
  if (k[job.address] == null) throw new L.Incomplete('getCode failed');
  s.kind = k[job.address];
  const known = home() ? KNOWN[job.address] : null;      // the scores of the map's list were read on Robinhood Chain
  s.known = known ? { status: known.s, reasons: known.r, sync: known.sync, rank: known.rank } : null;
  if (s.kind === 'contract') s.stop = 'contract';
  s.nets = await networks(job.address);
}

// The same address is the same wallet on every EVM chain (28/12/2026, owner: "não é porque é Base nem tem só Base, não é porque é
// Robinhood nem tem só Robinhood"): what it signed on each one, and the ETH it has there. A chain that did not answer is left out.
async function networks(address) {
  const out = {};
  await Promise.all(L.CHAINS.map(chain => L.on(chain, async () => {
    const [n, b] = await L.batch([['eth_getTransactionCount', [address, 'latest']], ['eth_getBalance', [address, 'latest']]], { workers: 1, tries: 2, timeout: 6000 }).catch(() => []);
    if (n != null) out[chain] = [L.int(n), b == null ? null : Math.round(Number(L.big(b)) / 1e13) / 1e5];
  })));
  return Object.keys(out).length ? out : null;
}

// ---------------------------------------------------------------- 1. the 30 days, in blocks
// The block at a given time: interpolation between two known blocks, narrowed until it lands within a minute.
async function blockAt(ts, head, headTs) {
  if (!home()) return Math.max(L.oldest(), Math.round(head - (headTs - ts) / L.NET.sec));      // Base: a block every 2/10 of a second, exactly
  const rough = Math.max(1, Math.round(head - (headTs - ts) * 10));
  let hiB = head, hiT = headTs;
  let loB = Math.max(1, head - 30000000);
  let loT = (await L.blockTimes([loB]))[loB];
  if (!loT) return rough;
  if (loT >= ts) return loB;
  let best = null;
  for (let i = 0; i < 10; i++) {
    const guess = Math.round(loB + (ts - loT) * (hiB - loB) / Math.max(1, hiT - loT));
    const g = Math.min(hiB - 1, Math.max(loB + 1, guess));
    const gt = (await L.blockTimes([g]))[g];
    if (!gt) break;
    best = g;
    if (Math.abs(gt - ts) <= 60 || hiB - loB <= 2) return g;
    if (gt > ts) { hiB = g; hiT = gt; } else { loB = g; loT = gt; }
  }
  return best || rough;
}

async function windowStage(job) {
  const s = job.s;
  s.end = await L.head();
  const t = await L.blockTimes([s.end]);
  s.endTs = t[s.end] || Math.round(Date.now() / 1000);
  s.start = await blockAt(s.endTs - DAYS() * 86400, s.end, s.endTs);
  s.cursor = s.end;              // discovery reads [cursor - span + 1, cursor], going back
  s.inRows = [];
  s.spent = 0;
}

// ---------------------------------------------------------------- 2. tokens that arrived in the wallet
async function discover(job, ctx) {
  const s = job.s;
  if (!home()) return signed(job, ctx);
  const topic = [L.T.TRANSFER, null, L.pad(job.address)];
  // The node takes 30 000 blocks per query and answers in about a second: with one query at a time the wallet read half of
  // what the pace allows (~1 window/s, 30 days in ~13 min). Three windows in flight keep it at the pace (~2/s, ~7 min).
  const span = 30000, perRound = 4;
  while (s.cursor >= s.start) {
    if (ctx.deadline.over(6000)) return 'more';
    if (s.spent >= DISCOVER_BUDGET_MS) { s.cut = true; break; }
    const lo = Math.max(s.start, s.cursor - span * perRound + 1);
    const t0 = Date.now();
    let got;
    try {
      got = await L.logs(lo, s.cursor, topic, { span, deadline: ctx.deadline, workers: 3 });
    } catch (e) {
      s.spent += Date.now() - t0;
      if (e instanceof L.Incomplete && /out of time/.test(e.message) && ctx.deadline.over(6000)) return 'more';   // same round again in the next tick
      throw e;
    }
    s.spent += Date.now() - t0;
    for (const lg of got) {
      if (lg.topics.length !== 3) continue;
      s.inRows.push([L.int(lg.blockNumber), L.int(lg.logIndex), lg.transactionHash, lc(lg.address), L.unpad(lg.topics[1]), job.address, lg.data]);
    }
    s.cursor = lo - 1;
    if (ctx.save) ctx.save();
    if (new Set(s.inRows.map(r => r[2])).size > W.BOT_TXS || s.inRows.length > MAX_ROWS) { s.bot = true; s.cut = true; break; }
  }
  s.from = s.cut ? s.cursor + 1 : s.start;
}

// Base: every transaction the wallet signed in the window, the newest first. s.sig = [hash, block].
async function signed(job, ctx) {
  const s = job.s, w = job.address;
  if (!s.sig) {
    const [a, b] = await L.batch([['eth_getTransactionCount', [w, L.hex(s.start)]], ['eth_getTransactionCount', [w, L.hex(s.end)]]], { urls: L.NET.state });
    if (!a || !b) throw new L.Incomplete('nonce unread');
    s.n0 = L.int(a); s.n1 = L.int(b);
    s.sig = []; s.gone = 0;
    if (s.n1 - s.n0 > W.BOT_TXS) { s.bot = true; s.sig = []; s.n1 = s.n0; }
  }
  while (s.n1 > s.n0) {
    if (ctx.deadline.over(6000)) return 'more';
    const lo = Math.max(s.n0, s.n1 - 200), part = Array.from({ length: s.n1 - lo }, (_, i) => lo + i);
    const ask = (ns, urls, o) => L.batch(ns.map(n => ['eth_getTransactionBySenderAndNonce', [w, L.hex(n)]]), { urls, ...o });
    const got = s.far ? part.map(() => null) : await ask(part, L.NET.signed.slice(0, 1), { size: 50, workers: 4, tries: 1 });
    if (got.every(t => !t)) s.far = 1;                       // from here back only the second node has them
    const left = part.filter((n, i) => !got[i]);
    if (left.length) { const more = await ask(left, L.NET.signed.slice(-1), { size: 10, workers: 3, tries: 5 }); left.forEach((n, i) => { got[n - lo] = more[i]; }); }
    const ok = got.filter(t => t && t.hash && t.blockNumber);
    if (!ok.length) throw new L.Incomplete('signed transactions unread');
    s.gone += part.length - ok.length;                       // a number spent without a transaction (EIP-7702), or one the node did not give
    for (const t of ok) s.sig.push([t.hash, L.int(t.blockNumber)]);
    s.cursor = Math.min(...ok.map(t => L.int(t.blockNumber)));
    s.n1 = lo;
    if (ctx.save) ctx.save();
  }
  if (s.gone > 5 && s.gone > 0.03 * (s.sig.length + s.gone)) throw new L.Incomplete('signed transactions missing');
  s.cursor = s.start - 1;
  s.from = s.start;
}

// ---------------------------------------------------------------- 3. the same tokens leaving the wallet
const OUT_PIECE = 800000;
async function outgoing(job, ctx) {
  const s = job.s;
  if (!home()) { s.txs = s.sig.map(x => x[0]); s.sig = undefined; s.rows = []; return; }        // the receipts have them
  if (!s.outTasks) {
    const quote = new Set([L.A.WETH, L.A.USDG]);
    const toks = [...new Set(s.inRows.map(r => r[3]))].filter(t => !quote.has(t));
    s.tokens = toks;
    const range = s.end - s.from + 1;
    const single = toks.length * Math.ceil(range / 10000000);
    const list = Math.ceil(range / 100000) * Math.ceil(toks.length / 100);
    // With a list of addresses the node takes 100 000 blocks per query: 30 days are ~235 queries, two minutes. As one task it never
    // fitted in a tick and started over every time (a wallet with ~80 tokens or more ended in SCAN_TIMEOUT, seen on 27/12/2026):
    // the range goes in pieces, the newest first, each one saved. `g` = which hundred of the tokens.
    s.outTasks = [];
    if (single <= list) s.outTasks = toks.map(t => ({ address: t, span: 10000000 }));
    else for (let hi = s.end; hi >= s.from; hi -= OUT_PIECE) for (let g = 0; 100 * g < toks.length; g++) s.outTasks.push({ g, span: 100000, lo: Math.max(s.from, hi - OUT_PIECE + 1), hi });
    s.outI = 0;
    s.outRows = [];
  }
  while (s.outI < s.outTasks.length) {
    if (ctx.deadline.over(4000)) return 'more';
    const t = s.outTasks[s.outI];
    const got = await L.logs(t.lo != null ? t.lo : s.from, t.hi != null ? t.hi : s.end, [L.T.TRANSFER, L.pad(job.address)],
      { address: t.address || s.tokens.slice(100 * t.g, 100 * t.g + 100), span: t.span, deadline: ctx.deadline });
    for (const lg of got) {
      if (lg.topics.length !== 3) continue;
      s.outRows.push([L.int(lg.blockNumber), L.int(lg.logIndex), lg.transactionHash, lc(lg.address), job.address, L.unpad(lg.topics[2]), lg.data]);
    }
    s.outI++;
    if (ctx.save) ctx.save();
  }
  const uniq = new Map();
  for (const r of [...s.inRows, ...s.outRows]) uniq.set(r[2] + ':' + r[1], r);
  s.rows = [...uniq.values()].sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  s.inRows = undefined; s.outRows = undefined;
  s.txs = [...new Set(s.rows.map(r => r[2]))];
  if (s.txs.length > W.BOT_TXS) s.bot = true;
}

// ---------------------------------------------------------------- 4. receipts (swap legs, signer, gas)
async function receipts(job, ctx) {
  const s = job.s;
  const swaps = L.SWAPS;
  if (s.bot) { s.rc = {}; return; }
  if (!home()) return receiptsBase(job, ctx);
  s.rc = s.rc || {};
  const todo = s.txs.filter(h => !(h in s.rc));
  for (let i = 0; i < todo.length; i += 200) {
    if (ctx.deadline.over(5000)) return 'more';
    const part = todo.slice(i, i + 200);
    const res = await L.batch(part.map(h => ['eth_getTransactionReceipt', [h]]), { size: 40, workers: 4 });
    part.forEach((h, k) => {
      const r = res[k];
      if (!r) return;
      s.rc[h] = {
        from: lc(r.from), block: L.int(r.blockNumber), ok: r.status === '0x1',
        gas: (BigInt(r.gasUsed || '0x0') * BigInt(r.effectiveGasPrice || '0x0')).toString(),
        logs: (r.logs || []).filter(g => g.topics && g.topics.length && swaps.has(g.topics[0]))
          .map(g => [lc(g.address), g.topics[0], g.topics[1] || null, g.data]),
      };
    });
  }
  const missing = s.txs.filter(h => !(h in s.rc)).length;
  if (missing) throw new L.Incomplete(missing + ' receipts missing');
}

// Base: the receipts also say what moved. Kept: the transfers of the wallet, the swaps, and the two coins of a V4 swap when both of its
// amounts are transfers with the pool manager (never a guess from one side: the other may be a coin that did not leave the manager).
async function receiptsBase(job, ctx) {
  const s = job.s, w = job.address, me = w ? L.pad(w) : null;      // without a wallet (_scan_links.cjs) the rows are already there
  s.rc = s.rc || {}; s.coins = s.coins || {};
  while ((s.rcAt || 0) < s.txs.length) {
    if (ctx.deadline.over(5000)) return 'more';
    const part = s.txs.slice(s.rcAt || 0, (s.rcAt || 0) + 160);
    const res = await L.batch(part.map(h => ['eth_getTransactionReceipt', [h]]), { size: 40, workers: 4 });
    if (res.some(r => !r)) throw new L.Incomplete('receipts missing');
    part.forEach((h, k) => {
      const r = res[k], logs = (r.logs || []).filter(g => g.topics && g.topics.length), block = L.int(r.blockNumber);
      const moves = logs.filter(g => g.topics[0] === L.T.TRANSFER && g.topics.length === 3), mine = me ? moves.filter(g => g.topics[1] === me || g.topics[2] === me) : [];
      if ((me && !mine.length) || r.status !== '0x1') return;
      const swapped = logs.filter(g => L.SWAPS.has(g.topics[0]));
      for (const g of mine) s.rows.push([block, L.int(g.logIndex), h, lc(g.address), L.unpad(g.topics[1]), L.unpad(g.topics[2]), g.data]);
      s.rc[h] = {
        from: lc(r.from), block, ok: true, gas: (BigInt(r.gasUsed || '0x0') * BigInt(r.effectiveGasPrice || '0x0') + BigInt(r.l1Fee || '0x0')).toString(),
        logs: swapped.map(g => [lc(g.address), g.topics[0], g.topics[0] === L.T.SWAP_V4 ? g.topics[1] : null, g.data.slice(0, 258)]),      // the amounts: the first four words at most
      };
      for (const g of swapped) {
        if (g.topics[0] !== L.T.SWAP_V4 || !vault(lc(g.address)) || s.coins[g.topics[1]]) continue;
        const pm = L.pad(lc(g.address));
        const of = v => [...new Set(moves.filter(m => (m.topics[1] === pm || m.topics[2] === pm) && L.big(m.data) === babs(v)).map(m => lc(m.address)))];
        const a = of(sint(word(g.data, 0))), b = of(sint(word(g.data, 1)));
        if (b.length === 1 && a.length === 1 && a[0] < b[0]) s.coins[g.topics[1]] = [a[0], b[0]];
      }
    });
    s.rcAt = (s.rcAt || 0) + part.length;
    if (ctx.save) ctx.save();
  }
  s.rows.sort((a, b) => a[0] - b[0] || a[1] - b[1]);
}

// ---------------------------------------------------------------- 5. what each pool trades
async function pools(job, ctx) {
  const s = job.s;
  if (!s.pairs) {
    const ps = new Set(), ids = new Set();
    for (const r of Object.values(s.rc)) for (const [addr, t0, t1] of r.logs) {
      if (t0 === L.T.SWAP_V4 && vault(addr)) ids.add(t1);
      else if (t0 !== L.T.SWAP_V4) ps.add(addr);
    }
    const list = [...ps];
    const res = await L.batch(list.flatMap(p => [['eth_call', [{ to: p, data: '0x0dfe1681' }, 'latest']], ['eth_call', [{ to: p, data: '0xd21220a7' }, 'latest']]]), { workers: 4 });
    s.pairs = {};
    list.forEach((p, k) => {
      const a = res[2 * k], b = res[2 * k + 1];
      s.pairs[p] = a && b && a.length >= 66 && b.length >= 66 ? [L.unpad(a), L.unpad(b)] : null;
    });
    s.v4 = {};
    s.v4todo = [...ids];
  }
  if (!home() && s.coins) {                                  // Base, in this order: the position manager, DEX Screener, what the swaps moved, the pool's birth
    const at = L.vaults(), ask = s.v4todo, res = await L.batch(ask.flatMap(id => at.map(v => ['eth_call', [{ to: v[1], data: '0x86b6be7d' + id.slice(2, 52).padEnd(64, '0') }, 'latest']])), { workers: 4 });
    ask.flatMap(id => at.map(() => id)).forEach((id, i) => {
      const r = res[i], c = r && r.length >= 130 ? [L.unpad(r.slice(0, 66)), '0x' + r.slice(90, 130).toLowerCase()] : null;
      if (c && c[1] !== L.A.NATIVE) s.v4[id] = c;
    });
    if (ask.some(id => !s.v4[id])) {
      const toks = [...new Set(s.rows.map(r => r[3]))].filter(t => !L.money().includes(t));
      for (let i = 0; i < toks.length; i += 30) {
        for (const p of [].concat(await L.fetchJson(`https://api.dexscreener.com/tokens/v1/${L.CHAIN}/${toks.slice(i, i + 30).join(',')}`).catch(() => null) || [])) {
          const id = lc(p && p.pairAddress), two = p && [lc((p.baseToken || {}).address), lc((p.quoteToken || {}).address)];
          if (id.length === 66 && !s.v4[id] && two.every(a => L.ADDRESS.test(a))) s.v4[id] = two.sort();
        }
      }
    }
    for (const id of ask) if (!s.v4[id] && s.coins[id]) s.v4[id] = s.coins[id];
    s.first4 = {};
    for (const r of Object.values(s.rc)) for (const g of r.logs) if (g[1] === L.T.SWAP_V4 && !s.v4[g[2]]) s.first4[g[2]] = Math.min(s.first4[g[2]] || Infinity, r.block);
    s.v4todo = Object.keys(s.first4).slice(0, 80); s.coins = undefined;
  }
  while (!home() && s.v4todo.length) {                       // not listed any more: it was born at most a day before the wallet's first trade in it
    if (ctx.deadline.over(5000)) return 'more';
    const id = s.v4todo[0], b = s.first4[id];
    const got = await L.logs(Math.max(L.oldest(), b - 8 * L.NET.span + 1), b, [L.T.INIT_V4, id], { address: L.vaults().map(v => v[0]), deadline: ctx.deadline });
    if (got.length) s.v4[id] = [L.unpad(got[0].topics[2]), L.unpad(got[0].topics[3])];
    s.v4todo.shift();
  }
  // V4 pool ids: the Initialize event of the pool (newest windows first; shared cache, a pool never changes).
  while (s.v4todo.length) {
    if (ctx.deadline.over(5000)) return 'more';
    const id = s.v4todo[0];
    let cur = null;
    if (ctx.store) cur = await ctx.store.cmd('GET', ctx.k('v4:' + id, true)).then(v => (v ? JSON.parse(v) : null)).catch(() => null);
    if (!cur) {
      for (let hi = s.end; hi >= 0 && !cur; hi -= 10000000) {
        if (ctx.deadline.over(3000)) return 'more';
        const got = await L.logs(Math.max(0, hi - 10000000 + 1), hi, [L.T.INIT_V4, id], { address: L.A.POOL_MANAGER, span: 10000000, deadline: ctx.deadline });
        if (got.length) cur = [L.unpad(got[0].topics[2]), L.unpad(got[0].topics[3])];
      }
      if (cur && ctx.store) await ctx.store.cmd('SET', ctx.k('v4:' + id, true), JSON.stringify(cur)).catch(() => null);
    }
    if (cur) s.v4[id] = cur;
    s.v4todo.shift();
  }
}

// ---------------------------------------------------------------- 6. symbols and decimals
async function meta(job) {
  const s = job.s;
  const toks = new Set(s.rows.map(r => r[3]));
  for (const p of Object.values(s.pairs)) if (p) p.forEach(t => toks.add(t));
  for (const c of Object.values(s.v4)) c.forEach(t => toks.add(t));
  toks.add(L.A.WETH);
  toks.delete(L.A.NATIVE);
  const list = [...toks];
  const res = await L.batch(list.flatMap(a => [['eth_call', [{ to: a, data: '0x95d89b41' }, 'latest']], ['eth_call', [{ to: a, data: '0x313ce567' }, 'latest']]]), { workers: 4 });
  s.meta = { [L.A.NATIVE]: { sym: 'ETH', dec: 18 } };
  list.forEach((a, k) => {
    const d = res[2 * k + 1];
    s.meta[a] = { sym: L.decodeString(res[2 * k]) || '?', dec: d && d.length > 2 ? L.int(d) : 18 };
  });
}

// ---------------------------------------------------------------- 7. ETH / US$ by hour and block times
async function prices(job, ctx) {
  const s = job.s;
  let hourly = null;
  const key = ctx.k('ethhourly', true);
  if (ctx.store) hourly = await ctx.store.cmd('GET', key).then(v => (v ? JSON.parse(v) : null)).catch(() => null);
  if (!hourly) {
    // the WETH of Robinhood Chain (this pool is there, also when the wallet is on Base), by its address: 'base' and 'quote' can change sides
    const url = `https://api.geckoterminal.com/api/v2/networks/robinhood/pools/${L.A.ETH_POOL}/ohlcv/hour?aggregate=1&limit=1000&currency=usd&token=0x0bd7d308f8e1639fab988df18a8011f41eacad73`;
    const d = await L.fetchJson(url, { tries: 4 });
    const rows = (((d || {}).data || {}).attributes || {}).ohlcv_list || [];
    if (!rows.length) throw new L.Incomplete('ETH prices unavailable');
    hourly = Object.fromEntries(rows.map(r => [String(Math.trunc(r[0])), Number(r[4])]));
    if (ctx.store) await ctx.store.cmd('SET', key, JSON.stringify(hourly), 'EX', 1800).catch(() => null);
  }
  s.eth = hourly;
  const blocks = [...new Set(Object.values(s.rc).map(r => r.block))];
  const times = await L.blockTimes(blocks);
  const missing = blocks.filter(b => !times[b]);
  if (missing.length) throw new L.Incomplete(missing.length + ' block times missing');
  s.times = times;
}

// ---------------------------------------------------------------- 8. market of the tokens (DEX Screener)
async function market(job) {
  const s = job.s;
  const toks = [...new Set(s.rows.map(r => r[3]))];
  s.market = {};
  for (let i = 0; i < toks.length; i += 30) {
    const pairs = await L.fetchJson(`https://api.dexscreener.com/tokens/v1/${L.CHAIN}/${toks.slice(i, i + 30).join(',')}`).catch(() => []);
    for (const p of Array.isArray(pairs) ? pairs : []) {
      if (!p || !p.baseToken) continue;
      const a = lc(p.baseToken.address), liq = (p.liquidity || {}).usd || 0;
      if (!s.market[a] || liq > s.market[a].liq) {
        s.market[a] = { price: Number(p.priceUsd || 0), liq, created: p.pairCreatedAt || null, sym: L.cleanSymbol(p.baseToken.symbol) };
      }
    }
  }
}

// ---------------------------------------------------------------- valuation (wallet_history.Pricer)
function makePricer(s) {
  const stables = new Set(Object.entries(s.meta).filter(([, m]) => STABLES.has(String(m.sym).toUpperCase())).map(([a]) => a));
  const norm = a => (a === L.A.WETH || a === L.A.NATIVE ? 'ETH' : stables.has(a) ? 'USD' : a);
  const amount = (a, raw) => Number(babs(raw)) / 10 ** ((s.meta[a] || { dec: 18 }).dec);
  const hours = Object.keys(s.eth).map(Number).sort((a, b) => a - b);
  const ethAt = ts => {
    const h = Math.floor(ts / 3600) * 3600;
    if (s.eth[String(h)] != null) return s.eth[String(h)];
    let best = hours[0];
    for (const x of hours) if (Math.abs(x - h) < Math.abs(best - h)) best = x;
    return s.eth[String(best)];
  };
  function legs(rlogs) {
    const out = [];
    for (const [addr, t0, t1, data] of rlogs) {
      let cur, a0, a1;
      try {
        if (t0 === L.T.SWAP_V4 && vault(addr)) {
          cur = s.v4[t1];
          if (!cur) continue;
          a0 = sint(word(data, 0)); a1 = sint(word(data, 1));
        } else if (t0 === L.T.SWAP_V3 || t0 === L.T.SWAP_PCS) {
          cur = s.pairs[addr];
          if (!cur) continue;
          a0 = sint(word(data, 0)); a1 = sint(word(data, 1));
        } else if (t0 === L.T.SWAP_V2 || t0 === L.T.SWAP_AERO) {
          cur = s.pairs[addr];
          if (!cur) continue;
          a0 = BigInt(word(data, 0)) - BigInt(word(data, 2));
          a1 = BigInt(word(data, 1)) - BigInt(word(data, 3));
        } else continue;
      } catch { continue; }
      if (a0 && a1) out.push([cur[0], amount(cur[0], a0), cur[1], amount(cur[1], a1)]);
    }
    return out;
  }
  function usdPrice(token, lg, ts) {
    const edges = {};
    for (const [c0, x0, c1, x1] of lg) {
      const n0 = norm(c0), n1 = norm(c1);
      if (n0 === n1 || !x0 || !x1) continue;
      (edges[n0] || (edges[n0] = [])).push([n1, x1 / x0, x0]);
      (edges[n1] || (edges[n1] = [])).push([n0, x0 / x1, x1]);
    }
    const start = norm(token);
    if (start === 'ETH' || start === 'USD') return null;
    let frontier = [[start, 1]];
    const seen = new Set([start]);
    for (let i = 0; i < 3; i++) {
      const nxt = [];
      for (const [node, rate] of frontier) {
        for (const [to, r] of (edges[node] || []).slice().sort((a, b) => b[2] - a[2])) {
          if (seen.has(to)) continue;
          if (to === 'USD') return rate * r;
          if (to === 'ETH') return rate * r * ethAt(ts);
          seen.add(to);
          nxt.push([to, rate * r]);
        }
      }
      frontier = nxt;
    }
    return null;
  }
  return { stables, legs, usdPrice, ethAt };
}

const clamp = (x, lo = 0, hi = 100) => Math.max(lo, Math.min(hi, x));
const median = a => { const b = a.slice().sort((x, y) => x - y), m = b.length >> 1; return b.length % 2 ? b[m] : (b[m - 1] + b[m]) / 2; };

function walletScore(st) {
  if (!st.closed) return null;
  const roi = clamp(50 + 25 * Math.log2(Math.max(st.closed_multiple, 1e-6)));
  const n = st.closed, wr = (st.wins + 1) / (n + 2);
  let cons = 50 + (wr * 100 - 50) * Math.min(1, n / 5);
  cons = 0.8 * cons + 0.2 * Math.min(100, st.x2 / 3 * 100);
  const timing = st.entry_delay_min != null ? clamp(100 - 12 * Math.log2(1 + st.entry_delay_min / 5)) : 50;
  const p = st.realized_pnl_usd;
  const pnl = clamp(50 + 12.5 * Math.sign(p) * Math.log10(1 + Math.abs(p) / 10));
  const loss = 100 * (1 - st.heavy_losses / Math.max(1, st.positions_paid));
  const exits = st.positions_sold ? 100 * st.profit_exits / st.positions_sold : 50;
  return Math.round(10 * (0.30 * roi + 0.25 * cons + 0.20 * timing + 0.10 * pnl + 0.10 * loss + 0.05 * exits)) / 10;
}

// Positions, stats, score and status (wallet_history.main for one wallet).
function finish(job) {
  const s = job.s, w = job.address, nowS = Date.now() / 1000;
  const known = s.known;
  const base = {
    kind: 'wallet', chain: L.CHAIN, address: w, observedAt: new Date().toISOString(), scoresAt: DATA.scoresAt,
    note: 'Never approved: independence cannot be verified from public data. Not a copy-trading signal.',
    ...(s.nets ? { nets: s.nets } : {}),
  };
  if (s.kind === 'contract') return { ...base, verdict: 'REJECTED', status: 'REJECTED', reasons: ['CONTRACT'], score: null };
  const reasons = [];
  const bots = !!s.bot;
  const events = [];
  let unpriced = 0;
  const swapsPerToken = {};
  if (!bots) {
    const P = makePricer(s);
    const quoteLike = new Set([L.A.WETH, L.A.NATIVE, ...P.stables]);
    const byTx = {};
    for (const r of s.rows) (byTx[r[2]] || (byTx[r[2]] = [])).push(r);
    for (const [h, trs] of Object.entries(byTx)) {
      const r = s.rc[h];
      if (!r || !r.ok) continue;
      const ts = s.times[r.block];
      if (ts == null) continue;
      const lg = P.legs(r.logs);
      const legTokens = new Set(lg.flatMap(x => [x[0], x[2]]));
      const delta = {};
      for (const [, , , tok, fr, to, data] of trs) {
        const amt = data && data !== '0x' ? BigInt('0x' + (data.slice(2, 66) || '0')) : 0n;
        if (fr === w) delta[tok] = (delta[tok] || 0n) - amt;
        if (to === w) delta[tok] = (delta[tok] || 0n) + amt;
      }
      const priceCache = {};
      for (const [tok, d] of Object.entries(delta)) {
        if (d === 0n || quoteLike.has(tok)) continue;
        const qty = Number(d) / 10 ** ((s.meta[tok] || { dec: 18 }).dec);
        let traded = legTokens.has(tok) && r.from === w;
        let usd = null;
        if (traded) {
          if (!(tok in priceCache)) priceCache[tok] = P.usdPrice(tok, lg, ts);
          const px = priceCache[tok];
          if (px == null) { unpriced++; traded = false; } else { usd = Math.abs(qty) * px; swapsPerToken[tok] = (swapsPerToken[tok] || 0) + 1; }
        }
        const kindE = traded ? (d > 0n ? 'buy' : 'sell') : (d > 0n ? 'tin' : 'tout');
        const gas = traded ? Number(BigInt(r.gas)) / 1e18 * P.ethAt(ts) : 0;
        events.push([ts, r.block, h, tok, qty, kindE, usd, gas]);
      }
    }
  }
  const botBySwaps = Object.values(swapsPerToken).some(n => n > W.BOT_SWAPS_ONE_TOKEN);
  events.sort((a, b) => a[1] - b[1] || (a[2] < b[2] ? -1 : a[2] > b[2] ? 1 : 0));
  const pos = {};
  let gasUsd = 0, lastTrade = null, trades24h = 0, trades7d = 0;
  for (const [ts, , h, tok, qty, k, usd, gas] of events) {
    const p = pos[tok] || (pos[tok] = { qty: 0, cost: 0, bq: 0, busd: 0, sq: 0, susd: 0, tin: 0, tout: 0, realized: 0, unknown_sold: 0,
      first: null, last: null, lastSell: null, buys: 0, sells: 0, sold_before_buy: false });
    if (k === 'buy' || k === 'sell') {
      gasUsd += gas; lastTrade = Math.max(lastTrade || 0, ts);
      trades24h += nowS - ts <= 86400; trades7d += nowS - ts <= 7 * 86400;
    }
    if (k === 'buy') { p.qty += qty; p.cost += usd; p.bq += qty; p.busd += usd; p.buys++; p.first = p.first || ts; }
    else if (k === 'tin') { p.qty += qty; p.tin += qty; }
    else if (k === 'sell') {
      const q = -qty;
      p.sq += q; p.susd += usd; p.sells++; p.lastSell = ts;
      if (p.bq === 0) p.sold_before_buy = true;
      const held = p.qty > 0 ? Math.min(q, p.qty) : 0;
      if (held > 0) { const basis = p.cost * held / p.qty; p.realized += usd * held / q - basis; p.cost -= basis; p.qty -= held; }
      p.unknown_sold += q - held;
    } else {
      const q = -qty;
      if (p.qty > 0) { const held = Math.min(q, p.qty); p.cost -= p.cost * held / p.qty; p.qty -= held; }
      p.tout += q;
    }
    p.last = ts;
  }
  const st = { closed: 0, wins: 0, x2: 0, closed_cost: 0, closed_proceeds: 0, realized_pnl_usd: 0, positions_paid: 0, positions_sold: 0,
    profit_exits: 0, heavy_losses: 0, delays: [], tokens_2x: [], open_value_usd: 0 };
  const positions = [], made = [], took = [];      // of the closed ones: what each made (US$) and how long it lasted (minutes)
  for (const [tok, p] of Object.entries(pos)) {
    const mk = s.market[tok] || {};
    const paid = p.bq > 0 && p.busd >= W.MIN_PAID_USD;
    const acquired = p.bq + p.tin;
    const complete = paid && p.tin <= 0.05 * p.bq && !p.sold_before_buy && p.unknown_sold <= 0.02 * Math.max(p.sq, 1e-18);
    const closed = paid && p.sq > 0 && p.qty <= 0.1 * Math.max(acquired, 1e-18);
    const openValue = Math.max(p.qty, 0) * (mk.price || 0);
    const multiple = complete && closed && p.busd > 0 ? p.susd / p.busd : null;
    if (paid) {
      st.positions_paid++;
      if (mk.created && p.first) st.delays.push(Math.max(0, (p.first - mk.created / 1000) / 60));
    }
    if (complete) st.realized_pnl_usd += p.realized;
    if (paid && p.sq > 0) {
      st.positions_sold++;
      if (complete && p.realized > 0 && p.susd >= 1.5 * p.busd * Math.min(1, p.sq / Math.max(p.bq, 1e-18))) st.profit_exits++;
    }
    if (multiple != null) {
      made.push(p.realized); took.push((p.lastSell - p.first) / 60);
      st.closed++; st.closed_cost += p.busd; st.closed_proceeds += p.susd;
      st.wins += multiple > 1;
      if (multiple >= 2) { st.x2++; st.tokens_2x.push(tok); }
      if (multiple < 0.3) st.heavy_losses++;
    } else if (paid && !closed && p.busd >= W.MIN_PAID_USD && openValue < 0.1 * p.cost && (mk.liq || 0) < 1000) st.heavy_losses++;
    const sellable = Math.min(openValue, mk.liq || 0);   // never worth more than the pool can pay
    if (paid || p.tin) st.open_value_usd += sellable;
    positions.push({
      token: tok, sym: L.cleanSymbol(mk.sym || (s.meta[tok] || {}).sym) || '?', buys: p.buys, sells: p.sells,
      buyUsd: Math.round(p.busd * 100) / 100, sellUsd: Math.round(p.susd * 100) / 100,
      multiple: multiple != null ? Math.round(multiple * 1000) / 1000 : null,
      realizedUsd: complete ? Math.round(p.realized * 100) / 100 : null, openUsd: mk.price ? Math.round(sellable * 100) / 100 : null,
      closed, complete, lastAt: p.last, firstAt: p.first,
    });
  }
  st.realized_pnl_usd -= gasUsd;
  // same as wallet_history.py: the result without the best trade, and how long it usually stays in a token
  st.without_best_usd = made.length ? Math.round(100 * (made.reduce((a, b) => a + b, 0) - Math.max(...made))) / 100 : 0;
  st.hold_min = took.length ? Math.round(10 * median(took)) / 10 : null;
  st.closed_multiple = st.closed_cost ? st.closed_proceeds / st.closed_cost : null;
  st.entry_delay_min = st.delays.length ? Math.round(10 * median(st.delays)) / 10 : null;
  st.win_rate = st.closed ? Math.round(1000 * st.wins / st.closed) / 1000 : null;
  const score = walletScore(st);
  if (bots || botBySwaps) reasons.push('BOT_HIGH_FREQUENCY');
  const group = (DATA.groups || {})[w];
  if (group) reasons.push('SHARED_FUNDING_GROUP');
  if (known && known.sync) reasons.push('SYNCHRONIZED_ENTRIES');
  if (known && known.reasons.includes('SYNCHRONIZED_ENTRIES') && !reasons.includes('SYNCHRONIZED_ENTRIES')) reasons.push('SYNCHRONIZED_ENTRIES');
  if (st.closed >= 5 && st.realized_pnl_usd < 0 && (st.win_rate || 0) < 0.4) reasons.push('NET_LOSS_LOW_WIN_RATE');
  if (st.positions_paid >= 5 && st.heavy_losses / st.positions_paid >= 0.6) reasons.push('HEAVY_LOSSES');
  const hard = ['BOT_HIGH_FREQUENCY', 'SHARED_FUNDING_GROUP', 'NET_LOSS_LOW_WIN_RATE', 'HEAVY_LOSSES'];
  const status = reasons.some(r => hard.includes(r)) ? 'REJECTED' : score == null ? 'NO_DATA' : 'WATCHLIST';
  const days = Math.round(10 * (s.end - s.from) / Math.max(1, (s.end - s.start)) * DAYS()) / 10;
  // Would it pass the map cut? (secret: only the yes / no leaves the server)
  const cut = home() && !s.cut && status === 'WATCHLIST' && score >= W.MAP_MIN_SCORE && st.closed >= W.MAP_MIN_CLOSED && st.realized_pnl_usd > 0 &&
    (!W.MAP_WITHOUT_BEST || st.without_best_usd > 0) && !reasons.length;
  positions.sort((a, b) => (b.buyUsd + (b.openUsd || 0)) - (a.buyUsd + (a.openUsd || 0)) || (b.lastAt || 0) - (a.lastAt || 0));
  // For the rotation of the map's wallets (scripts/radar/wallet_rotation.py): the numbers of this reading and, in a wallet that may
  // enter, its positions (the independence check compares its entries with those of the map). Never part of the page's result.
  const onMap = !!(known && known.rank);
  if (!s.cut && (cut || onMap)) {
    job.keep = { map: onMap ? 1 : 0, ok: cut ? 1 : 0, s: score, st: status, r: reasons, n: st.closed, w: st.wins, x2: st.x2, pnl: Math.round(st.realized_pnl_usd),
      open: Math.round(st.open_value_usd), last: lastTrade, t24: trades24h, t7: trades7d, paid: st.positions_paid, np: positions.length, delay: st.entry_delay_min, xb: st.without_best_usd, hd: st.hold_min,
      ...(onMap ? {} : { ps: positions.slice(0, 40).map(p => [p.token, p.sym, p.buys, p.sells, p.buyUsd, p.sellUsd, p.multiple, p.openUsd, p.firstAt, p.lastAt, p.closed ? 1 : 0]) }) };
  }
  return {
    ...base, verdict: status === 'REJECTED' ? 'REJECTED' : 'QUARANTINE', status, reasons, score,
    stats: {
      closed: st.closed, wins: st.wins, winRate: st.win_rate, x2: st.x2, realizedPnlUsd: Math.round(st.realized_pnl_usd * 100) / 100,
      openValueUsd: Math.round(st.open_value_usd * 100) / 100, positionsPaid: st.positions_paid, tokens: positions.length,
      trades24h, trades7d, lastTradeAt: lastTrade, unpriced, holdMin: st.hold_min,
    },
    positions: positions.slice(0, 10).map(({ firstAt, ...p }) => p),
    coverage: { days: Math.min(DAYS(), days), fullDays: DAYS(), complete: !s.cut, ...(s.gone ? { missing: s.gone } : {}), ...(home() ? {} : { signed: 1 }), fromBlock: s.from, toBlock: s.end, txs: (s.txs || []).length },
    independence: known ? 'universe' : 'not_checked',
    onMap: known && known.rank ? known.rank : null,
    candidate: !!cut && !(known && known.rank),
  };
}

// The job ran past the queue's time limit: no score from a half-read history.
function abort(job) {
  return { kind: 'wallet', chain: L.CHAIN, address: job.address, verdict: 'QUARANTINE', status: 'NO_DATA', reasons: ['SCAN_TIMEOUT'],
    score: null, observedAt: new Date().toISOString(), error: job.stage || null };
}

const step = (job, ctx) => L.within(ctx.deadline, () => run(job, ctx));
async function run(job, ctx) {
  const s = job.s || (job.s = { stage: 0 });
  while (s.stage < STAGES.length) {
    if (ctx.deadline.over(3500)) return { done: false };
    const name = STAGES[s.stage];
    job.stage = name;
    const ts = job.ts || (job.ts = {});            // when each phase started (the live screen shows the times)
    if (!ts[name]) ts[name] = Date.now();
    if (name === 'finish' || s.stop) return { done: true, result: finish(job) };
    try {
      const fn = { kind, window: windowStage, discover, outgoing, receipts, pools, meta, prices, market }[name];
      const r = await fn(job, ctx);
      if (r === 'more') return { done: false };
    } catch (e) {
      if (e && e.soft) {                             // out of time or the node is busy: not a failure, it goes on from here
        if (ctx.deadline.over(8000)) return { done: false };
        await L.sleep(1500);
        continue;
      }
      s.fails = (s.fails || 0) + 1;
      s.lastError = String((e && e.message) || e).slice(0, 160);
      if (ctx.log) ctx.log('stage ' + name + ' failed (' + s.fails + '): ' + s.lastError);
      if (s.fails < 5) return { done: false };
      return { done: true, result: { kind: 'wallet', chain: L.CHAIN, address: job.address, verdict: 'QUARANTINE', status: 'NO_DATA',
        reasons: ['SCAN_INCOMPLETE'], score: null, observedAt: new Date().toISOString(), error: name } };
    }
    s.stage++;
    s.fails = 0;
    if (ctx.save) ctx.save();
  }
  return { done: true, result: finish(job) };
}

function progress(job) {
  const s = job.s;
  if (!s) return 0;
  const name = STAGES[s.stage];
  if (name === 'discover' && s.end) {
    const byBlocks = (s.end - s.cursor) / Math.max(1, s.end - s.start);
    const byTime = s.spent / DISCOVER_BUDGET_MS;
    return 0.03 + 0.72 * Math.min(1, Math.max(byBlocks, byTime));
  }
  if (name === 'outgoing' && s.outTasks && s.outTasks.length) return 0.76 + 0.08 * Math.min(1, (s.outI || 0) / s.outTasks.length);
  return { kind: 0, window: 0.02, outgoing: 0.76, receipts: 0.84, pools: 0.9, meta: 0.94, prices: 0.96, market: 0.98, finish: 1 }[name] || 0;
}

// What the page shows of an analysis while it runs (the 5 side TVs and the live screen, 22/12/2026): the stages in five
// phases, with the facts read so far. The score and how it is made never leave the server before the end (Fase V).
const PHASES = [['addr', ['kind']], ['days', ['window', 'discover']], ['sales', ['outgoing']], ['txs', ['receipts', 'pools']],
  ['prices', ['meta', 'prices', 'market']]];
function live(job) {
  const s = job.s;
  if (!s) return null;
  const at = s.stage || 0, ts = job.ts || {};
  const ph = PHASES.map(([k, names]) => {
    const idx = names.map(n => STAGES.indexOf(n));
    const o = { k, st: 'wait' };
    const t = names.map(n => ts[n]).filter(Boolean);
    if (t.length) o.t = Math.min(...t);
    if (s.stop === 'contract') { o.st = k === 'addr' ? 'no' : 'skip'; if (k === 'addr') o.r = ['CONTRACT']; return o; }
    if (Math.max(...idx) < at) o.st = 'ok';
    else if (Math.min(...idx) <= at) o.st = 'run';
    if (k === 'txs' && s.bot && o.st !== 'wait') { o.st = o.st === 'ok' ? 'no' : o.st; o.r = ['BOT_HIGH_FREQUENCY']; }
    return o;
  });
  const f = {};
  if (s.kind) f.kind = s.kind;
  if (s.known && s.known.rank) f.rank = s.known.rank;
  if (s.nets) f.nets = Object.fromEntries(Object.entries(s.nets).map(([c, x]) => [c, x[0]]));
  if (s.end && s.start != null) {
    const cur = s.cursor != null ? s.cursor : s.end;
    const from = s.from != null ? s.from : cur;
    f.days = Math.round(10 * Math.min(1, (s.end - Math.max(s.start, Math.min(cur, from))) / Math.max(1, s.end - s.start)) * DAYS()) / 10;
    f.of = DAYS();
  }
  if (s.txs) f.txs = s.txs.length;
  else if (s.sig) f.txs = s.sig.length;
  else if (s.inRows) f.txs = new Set(s.inRows.map(r => r[2])).size;
  if (s.tokens) f.tok = s.tokens.length;
  else if (!home() && s.rows && s.rows.length) f.tok = new Set(s.rows.map(r => r[3])).size;
  if (s.rc && s.txs && s.txs.length) f.rc = [s.rcAt != null ? s.rcAt : Object.keys(s.rc).length, s.txs.length];
  if (s.outTasks && s.outTasks.length) f.out = [s.outI || 0, s.outTasks.length];
  if (s.bot) f.bot = true;
  if (s.cut) f.cut = true;
  const v = tape(job.address, s);
  return { ph, f, ...(v ? { v } : {}) };
}

// The picture of the 30 days for the TVs (27/12/2026, owner: "mostrar ele trabalhando em tempo real"): how many transactions brought a
// token in (i) and took one out (o) in each half day, the oldest first, one character each (base 36, 35 = 35 or more).
const BINS = 60;
function tape(address, s) {
  const rows = s.rows || (s.outRows && s.outRows.length ? [...s.inRows, ...s.outRows] : s.inRows);
  if (!rows || !(s.end > s.start) || (!home() && !rows.length)) return null;
  const inn = Array.from({ length: BINS }, () => new Set()), out = Array.from({ length: BINS }, () => new Set());
  for (const r of rows) {
    const b = Math.max(0, Math.min(BINS - 1, Math.floor(BINS * (r[0] - s.start) / (s.end - s.start + 1))));
    (r[4] === address && r[5] !== address ? out : inn)[b].add(r[2]);
  }
  const line = a => a.map(x => Math.min(35, x.size).toString(36)).join('');
  return { i: line(inn), ...(s.rows || s.outRows ? { o: line(out) } : {}), mv: lastMoves(address, s, rows) };
}

// the last 90 movements, for the live screen of one analysis (scripts/scan_life.js; the lists do not carry them): t = the time of both ends,
// n = tokens (their first 10 digits), m = three numbers for each: where in that time (0 to 9999), in or out, which token
function lastMoves(address, s, rows) {
  if (!s.endTs) return undefined;
  const seen = new Set(), L = [], n = [], ix = new Map();
  for (const r of rows.slice(-2500).sort((x, y) => y[0] - x[0] || y[1] - x[1])) {
    const dir = r[4] === address && r[5] !== address ? 0 : 1, id = r[2] + r[3] + dir;
    if (seen.has(id)) continue;
    seen.add(id);
    if (L.push([r[0], dir, r[3]]) >= 90) break;
  }
  const m = L.reverse().flatMap(([b, dir, t]) => {
    if (!ix.has(t)) { ix.set(t, n.length); n.push(t.slice(2, 12)); }
    return [Math.max(0, Math.min(9999, Math.round(9999 * (b - s.start) / (s.end - s.start)))), dir, ix.get(t)];
  });
  return { t: [s.endTs - DAYS() * 86400, s.endTs], n, m };
}

module.exports = { step, abort, progress, STAGES, PHASES, live, tape, walletScore, makePricer, blockAt, steps: { outgoing, receipts, pools, meta, prices } };

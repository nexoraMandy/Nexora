'use strict';
// CARTEIRA DO DEV for the tokens the community scans (22/12/2026, owner: a rejected token must build the bubble map of its
// dev's wallet). Port of scripts/radar/dev_map.py for the queue worker: the same facts, the same file format, so the page
// draws it with the same screen (scripts/dev_wallet.js). Resumable: each part is saved in s.mp and goes on in the next tick.
const L = require('./_scan_lib.cjs');
const DATA = require('./_scan_data.json');
const POOL = require('./_scan_pool.cjs');
const FACTORY = require('./_scan_factory.cjs');

const D = DATA.deep;
const MAX_EVENTS = 200, MAX_LOOKUPS = 16, MAX_ROWS = 300;
const PONS = '0x134216de473810945cd63d6c874e7a5c42e64ced';
const PONS_CREATED = '0x842c5bda411a0e2bd89d5c6ff6127908991b5ace838b8ffea29341800846f331';
const PONS_START = 120000000;
// the tokens a wallet launched on Pons, oldest first
async function launched(a, head, deadline) {
  if (L.CHAIN !== 'robinhood') return [];                  // the index of who launched what exists only for Pons
  const got = await L.logs(PONS_START, head, [PONS_CREATED, null, L.pad(a)], { address: PONS, span: D.TOKEN_SPAN, deadline });
  return [...new Set(got.sort((x, y) => L.int(x.blockNumber) - L.int(y.blockNumber)).map(lg => L.unpad(lg.topics[1])))];
}
const NAMED = { [PONS]: 'Pons', '0x4e59b44847b379578588920ca78fbf26c0b4956c': 'CREATE2', '0x6e4723a612831afb9f5b2a5ae22723c37aab9560': 'Calamari',
  '0xe343167631d89b6ffc58b88d6b7fb0228795491d': 'USDG', '0x0200c29006150606b650577bbe7b6248f58470c1': 'USDT0', '0xf1815bd50389c46847f0bda824ec8da914045d14': 'USDC.e' };      // the last four are of Ink
const nameOf = a => ({ [L.A.WETH]: 'WETH', [L.A.USDG]: L.NET.dollar, [L.A.POOL_MANAGER]: 'Uniswap v4' })[a] || NAMED[a];
const vault = a => L.vaults().some(v => v[0] === a);
const lc = a => String(a || '').toLowerCase();
const rnd = (v, d) => Math.round(v * 10 ** d) / 10 ** d;
const units = (raw, dec) => Number(raw) / 10 ** dec;
const eth = v => rnd(units(L.big(v || '0x0'), 18), 6);
const data = lg => L.big(lg.data === '0x' || !lg.data ? '0x0' : lg.data);
function pct(raw, total) {
  if (!total || raw == null) return null;
  const v = rnd(100 * Number(raw) / Number(total), 4);
  return raw > 0n && v === 0 ? 0.0001 : v;                 // a tiny move is never shown as 0%
}
function complete(list, what) {
  if (list.some(x => x == null)) throw new L.Incomplete(what + ' missing');
  return list;
}
async function receipts(hashes) {
  const list = [...new Set(hashes)];
  const res = complete(await L.batch(list.map(h => ['eth_getTransactionReceipt', [h]]), { workers: 3 }), 'receipt');
  return Object.fromEntries(list.map((h, i) => [h, res[i]]));
}
const received = (rc, wallet) => ((rc && rc.logs) || []).filter(lg => (lg.topics || []).length === 3 && lg.topics[0] === L.T.TRANSFER &&
  L.unpad(lg.topics[2]) === wallet).map(lg => [lc(lg.address), data(lg)]);
const hasSwap = rc => ((rc && rc.logs) || []).some(lg => L.SWAPS.has((lg.topics || [])[0]));
async function symbols(tokens) {
  const list = [...new Set(tokens)];
  const res = list.length ? await L.batch(list.map(t => ['eth_call', [{ to: t, data: '0x95d89b41' }, 'latest']]), { workers: 2, tries: 2 }) : [];
  return Object.fromEntries(list.map((t, i) => [t, L.cleanSymbol(L.decodeString(res[i]))]));
}

// The ETH the dev sent or received around the launch. The window read keeps no hashes: the few blocks are read again.
async function ethRows(rows, dev) {
  const cut = rows.slice(0, MAX_ROWS), blocks = [...new Set(cut.map(r => r[0]))];
  const res = complete(await L.batch(blocks.map(b => ['eth_getBlockByNumber', [L.hex(b), true]]), { size: 20, workers: 4 }), 'block');
  const out = [];
  res.forEach((b, i) => {
    for (const tx of b.transactions || []) {
      const f = lc(tx.from), t = lc(tx.to);
      if ((f === dev || t === dev) && f !== t && t && L.big(tx.value || '0x0') >= BigInt(D.DUST_WEI)) out.push([blocks[i], f, t, tx.value, tx.hash]);
    }
  });
  return out;
}

// The launch contract took this out of the pool and gave it to the dev: trading fees (dev_map._fees). Liquidity taken out is not a fee.
function feesOf(rc, giver, asset) {
  let ins = false;
  for (const lg of rc.logs || []) {
    const t = lg.topics || [];
    if (t[0] === POOL.MODIFY && POOL.modify(lg).delta < 0n) return false;
    if (t[0] === L.T.TRANSFER && t.length === 3 && lc(lg.address) === asset && vault(L.unpad(t[1])) && L.unpad(t[2]) === giver) ins = true;
  }
  return ins;
}
// Without the crumbs sent to the dev by strangers: dust, and little money from an address made to look like another one he deals with
// (address poisoning, dev_map.drop_crumbs: the same limits). [events, how many left out]
const LIMITS = { usdg_in: [.01, 5], weth_in: [1e-5, .002], eth_in: [1e-5, .002], quote_in: [0, Infinity], tok_in: [0, Infinity] };
function dropCrumbs(events) {
  const size = e => e.eth || e.amt || e.pct || 0, got = {};
  for (const e of events) got[e.a] = (got[e.a] || 0) + size(e) + (LIMITS[e.k] ? 0 : 1);      // somebody the dev paid is no stranger
  const fake = L.copies(got), nothing = e => { const l = [e.amt, e.pct, e.eth].filter(v => v != null); return e.k !== 'launch' && l.length > 0 && !l.some(Boolean); };
  const out = events.filter(e => size(e) >= (LIMITS[e.k] || [0, 0])[fake.has(e.a) ? 1 : 0] && !nothing(e));
  return [out, events.length - out.length];
}

async function core(job, ctx, rows, members, soldIn) {
  const s = job.s, d = s.dev, mint = d.mint, dev = mint.signer, token = job.address, head = s.head;
  const lo = s.mp.lo, total = s.meta && s.meta.supply ? BigInt(s.meta.supply) : null, me = L.pad(dev);
  const opt = a => ({ address: a, span: D.TOKEN_SPAN, deadline: ctx.deadline, memo: s.memo || (s.memo = {}) });
  let tok = [...await L.logs(mint.block, head, [L.T.TRANSFER, me], opt(token)), ...await L.logs(mint.block, head, [L.T.TRANSFER, null, me], opt(token))];
  let erc = [];
  const quote = POOL.coin((s.lp && s.lp.quote) || (s.market && s.market.quote));
  for (const a of [...L.money(), ...(quote ? [quote] : [])]) {
    erc.push(...await L.logs(lo, head, [L.T.TRANSFER, me], opt(a)), ...await L.logs(lo, head, [L.T.TRANSFER, null, me], opt(a)));
  }
  const byPlace = (a, b) => L.int(a.blockNumber) - L.int(b.blockNumber) || L.int(a.logIndex) - L.int(b.logIndex);
  tok = tok.filter(lg => lg.topics.length === 3).sort(byPlace);
  erc = erc.filter(lg => lg.topics.length === 3).sort(byPlace);
  const dropped = Math.max(0, tok.length - MAX_EVENTS);
  tok = tok.slice(-MAX_EVENTS);
  erc = erc.slice(-MAX_EVENTS);
  const eths = await ethRows(rows, dev);
  const rc = await receipts([mint.tx, ...eths.filter(r => r[1] === dev).map(r => r[4]), ...tok.map(l => l.transactionHash), ...erc.map(l => l.transactionHash)]);
  const [usdg, mtx] = await L.batch([['eth_call', [{ to: L.A.USDG, data: '0x313ce567' }, 'latest']], ['eth_getTransactionByHash', [mint.tx]]], { workers: 1 });
  const usdgDec = usdg && usdg.length > 2 ? L.int(usdg) : 6;
  const coin = Object.fromEntries(L.money().map(a => [a, a === L.A.WETH ? ['weth_', 'WETH', 18] : ['usdg_', nameOf(a) || L.NET.dollar, usdgDec]]));      // kind, name, decimals
  if (quote) {
    const [dec] = complete(await L.batch([['eth_call', [{ to: quote, data: '0x313ce567' }, 'latest']]], { workers: 1 }), 'decimals of the coin of the pool');
    coin[quote] = ['quote_', (await symbols([quote]))[quote] || quote.slice(0, 8), L.int(dec)];
  }
  let events = [];
  const mineOf = h => received(rc[h], dev).filter(x => x[0] === token).reduce((a, x) => a + x[1], 0n);
  for (const [b, f, t, v, h] of eths) {
    const e = { b, tx: h, a: t, eth: eth(v) };
    if (t === dev) { events.push({ k: 'eth_in', ...e, a: f }); continue; }
    const back = received(rc[h], dev), mine = mineOf(h);
    if (h === mint.tx) events.push({ k: 'launch', ...e, pct: mine ? pct(mine, total) : null });
    else if (mine) events.push({ k: 'buy', ...e, pct: pct(mine, total) });
    else if (t === L.A.WETH) events.push({ k: 'wrap', ...e });
    else if (back.length && !coin[back[0][0]]) events.push({ k: 'buy_other', ...e, tk: back[0][0] });
    else events.push({ k: t in members ? 'fund' : 'eth_out', ...e });
  }
  if (!events.some(e => e.k === 'launch')) {              // a launch paid with no ETH: still the launch
    const mine = mineOf(mint.tx);
    events.push({ k: 'launch', b: mint.block, tx: mint.tx, a: lc(mtx && mtx.to) || mint.factory || token, eth: eth(mtx && mtx.value), pct: mine ? pct(mine, total) : null });
  }
  const tokTx = new Set(tok.map(l => l.transactionHash)), paid = new Set(events.filter(e => e.k === 'launch' || e.k === 'buy').map(e => e.tx));
  for (const lg of tok) {
    const f = L.unpad(lg.topics[1]), t = L.unpad(lg.topics[2]), h = lg.transactionHash, raw = data(lg), r = rc[h];
    if (f === t || (t === dev && paid.has(h))) continue;   // the token of a buy already counted with the ETH it cost
    let k;
    if (t === dev) k = h === mint.tx ? 'launch_tok' : hasSwap(r) ? 'tok_buy' : f === L.A.NATIVE ? 'tok_mint' : f === mint.factory && feesOf(r, f, token) ? 'fee' : 'tok_in';
    else k = L.BURN.has(t) ? 'burn' : soldIn(r, dev) ? 'sell' : t in members ? 'tok_side' : 'tok_out';
    events.push({ k, b: L.int(lg.blockNumber), tx: h, a: t === dev ? f : t, pct: pct(raw, total) });
  }
  const wraps = new Set(events.filter(e => e.k === 'wrap').map(e => e.tx)), grouped = {};
  const auto = new Set(((s.lp && s.lp.auto) || []).filter(x => x.wallet === dev).map(x => x.tx + x.by)), autoE = {};
  const fees = Object.fromEntries(events.filter(e => e.k === 'fee').map(e => [e.tx, e]));
  for (const lg of erc) {
    const h = lg.transactionHash, f = L.unpad(lg.topics[1]), t = L.unpad(lg.topics[2]), asset = lc(lg.address), [kind, name, dec] = coin[asset], swap = hasSwap(rc[h]);
    if (t === dev && h !== mint.tx && f === mint.factory && !swap && feesOf(rc[h], f, asset)) {
      if (!fees[h]) events.push(fees[h] = { k: 'fee', b: L.int(lg.blockNumber), tx: h, a: f });      // fees of this side only: no token came with them
      Object.assign(fees[h], { asset: name, amt: rnd((fees[h].amt || 0) + units(data(lg), dec), 6) });
      continue;
    }
    if (t === dev && auto.has(h + f)) {                     // the launch contract sold for the dev and handed over the money (_scan_pool.autoSales)
      if (!autoE[h]) events.push(autoE[h] = { k: 'sell', auto: 1, b: L.int(lg.blockNumber), tx: h, a: f, asset: name, amt: 0 });
      autoE[h].amt = rnd(autoE[h].amt + units(data(lg), dec), 6);
      continue;
    }
    if (tokTx.has(h) || paid.has(h) || wraps.has(h)) continue;
    const side = t === dev ? 'in' : 'out';
    const g = [h, side, asset, ...(swap ? [] : [f, t])].join();
    if (!grouped[g]) {
      events.push(grouped[g] = { k: (swap ? 'swap_' : kind) + side, b: L.int(lg.blockNumber), tx: h, a: side === 'in' ? f : t, asset: name, amt: 0 });
    }
    grouped[g].amt += units(data(lg), dec);
    if (swap && (vault(f) || vault(t))) grouped[g].a = vault(f) ? f : t;
  }
  const usd = g => g.k.startsWith('usdg_') || (g.asset !== 'WETH' && !(quote && g.asset === coin[quote][1]));
  for (const g of Object.values(grouped)) g.amt = (usd(g) && rnd(g.amt, 2)) || rnd(g.amt, 6);      // less than a cent is said as it is, never as 0
  let crumbs;
  [events, crumbs] = dropCrumbs(events);
  // Sales by the wallets of the dev's group.
  const seen = new Set(events.filter(e => e.k === 'sell').map(e => e.tx));
  const sales = [...((s.deep || {}).sold || []), ...(d.sold || [])].filter(x => x.wallet && x.wallet !== dev && x.tx && x.via !== 'lp' && x.via !== 'rug');      // liquidity taken out is not a sale
  const side = {};
  for (const x of sales) {
    const h = x.tx.split(':')[0];
    if (!seen.has(h)) { seen.add(h); side[h] = x; }
  }
  const hs = Object.keys(side);
  const sr = hs.length ? await receipts(hs) : {};
  for (const h of hs) {
    const w = side[h].wallet, m = members[w];
    const raw = sr[h].logs.filter(lg => lc(lg.address) === token && lg.topics[0] === L.T.TRANSFER && lg.topics.length === 3 && L.unpad(lg.topics[1]) === w).reduce((a, lg) => a + data(lg), 0n);
    events.push({ k: 'side_sell', b: L.int(sr[h].blockNumber), tx: h, a: w, pct: pct(raw, total), via: m && m.via !== 'seed' ? m.via : 'token' });
    if (!m) members[w] = { via: 'token', hop: 1 };
  }
  // ETH paid in the later buys (the value of the transaction; a buy paid in WETH shows none).
  const late = [...new Set(events.filter(e => e.k === 'tok_buy').map(e => e.tx))];
  const ltx = late.length ? await L.batch(late.map(h => ['eth_getTransactionByHash', [h]]), { workers: 3 }) : [];
  for (const e of events) if (e.k === 'tok_buy') {
    const tx = ltx[late.indexOf(e.tx)];
    if (tx && lc(tx.from) === dev && L.big(tx.value || '0x0') > 0n) e.eth = eth(tx.value);
  }
  return { events, dropped, crumbs, quote: quote ? coin[quote][1] : null, members, cut: rows.length > MAX_ROWS };
}

// A wallet that only got money from the hand behind the dev's payer, and never held the token: the robot keeps an eye on it, and the page does not tie it to the dev.
const quiet = m => !!(m && m.up && m.via === 'sibling');
async function places(job, c) {
  const s = job.s, mint = s.dev.mint, dev = mint.signer, token = job.address, total = s.meta && s.meta.supply ? BigInt(s.meta.supply) : null;
  const services = new Set((s.deep || {}).services || []);
  const seen = new Set(c.events.map(e => e.a)), all = Object.entries(c.members).filter(([a]) => a !== dev), shy = all.filter(([a, m]) => quiet(m) && !seen.has(a)).map(([a]) => a);
  const has = shy.length ? await L.batch(shy.map(a => ['eth_call', [{ to: token, data: '0x70a08231' + a.slice(2).padStart(64, '0') }, 'latest']]), { workers: 3 }) : [];
  const none = new Set(shy.filter((a, i) => !has[i] || !L.big(has[i])));
  const R = (s.lp || {}).own, side = all.filter(([a]) => !none.has(a)).map(([a, m]) => ({ a, via: m.via === 'seed' ? (m.hop === 0 ? 'named' : 'token') : m.via,      // hop 0: the launch itself names it (who asked, who gets the fees); the dev passed it nothing
   
    from: m.from || (m.hop === 1 ? dev : null), eth: m.eth ?? null, b: m.block ?? null, tx: m.tx || null }));
  // the robots that got the token in the launch itself (pool_lp, rule 7)
  if (R) for (const [a, r] of Object.entries(R.own)) {
    const x = { buy: Math.round(r[0] * 1e5) / 1000, sell: Math.round(r[1] * 1e5) / 1000 };
    side.push({ a, via: 'bot', from: dev, eth: null, b: mint.block, tx: mint.tx || null, ...x });
    if (POOL.soldOwn(R) && r[2] && !c.events.some(e => e.bot && e.a === a)) c.events.push({ k: 'side_sell', bot: 1, b: r[3], tx: r[2], a, pct: x.sell, buy: x.buy, via: 'bot' });
  }
  const addrs = [...new Set([...c.events.map(e => e.a), ...side.map(x => x.a), ...side.map(x => x.from)])].filter(a => a && a !== dev && !L.BURN.has(a));
  const kinds = await L.codeKinds(addrs), eoas = addrs.filter(a => kinds[a] === 'eoa');
  const nn = eoas.length ? await L.batch(eoas.map(a => ['eth_getTransactionCount', [a, 'latest']]), { workers: 3 }) : [];
  const bals = await L.batch([dev, ...side.map(x => x.a)].map(a => ['eth_call', [{ to: token, data: '0x70a08231' + a.slice(2).padStart(64, '0') }, 'latest']]), { workers: 3 });
  side.forEach((x, i) => { x.pct = bals[i + 1] ? pct(L.big(bals[i + 1]), total) : null; });
  const nodes = {};
  for (const a of addrs) {
    const i = eoas.indexOf(a), n = i >= 0 && nn[i] ? L.int(nn[i]) : null;
    nodes[a] = { k: a in c.members ? 'side' : services.has(a) || (n != null && n >= D.SERVICE_NONCE) ? 'service' : kinds[a] === 'contract' ? 'contract' : 'wallet' };
    if (n != null) nodes[a].n = n;
    const label = nameOf(a) || (a === token && s.meta && s.meta.symbol) || (a === mint.relay && 'Bankr') || (a === mint.factory && (mint.relay ? 'Bankr' : 'launchpad'));
    if (label) nodes[a].l = label;
  }
  for (const e of c.events) {
    if (e.k === 'tok_out') e.k = nodes[e.a] && nodes[e.a].k === 'contract' ? 'tok_contract' : 'tok_wallet';
    if (L.BURN.has(e.a)) nodes[e.a] = nodes[e.a] || { k: 'burn' };
  }
  // Who already launched tokens on Pons: the dev, then who sent him money (biggest first), his funder's wallets, the later senders.
  const ins = c.events.filter(e => ['eth_in', 'usdg_in', 'weth_in', 'quote_in'].includes(e.k) && !L.BURN.has(e.a))
    .sort((x, y) => (x.b >= mint.block) - (y.b >= mint.block) || (y.eth || y.amt || 0) - (x.eth || x.amt || 0));
  const look = [dev, ...ins.filter(e => e.b < mint.block).map(e => e.a), ...side.filter(x => x.via === 'funder' || x.via === 'sibling').map(x => x.a),
    ...ins.filter(e => e.b >= mint.block).map(e => e.a)];
  return { side, nodes, held: bals[0] ? pct(L.big(bals[0]), total) : null,
    look: [...new Set(look)].filter(a => a === dev || kinds[a] === 'eoa').slice(0, MAX_LOOKUPS), launches: {} };
}

async function closing(job, c, p) {
  const s = job.s, mint = s.dev.mint, dev = mint.signer, token = job.address, { lo, hi } = s.mp;
  const others = a => (p.launches[a] || []).filter(t => t !== token);
  const mine = others(dev);
  const names = await symbols([...c.events.filter(e => e.tk).map(e => e.tk), ...Object.keys(p.launches).flatMap(a => others(a).slice(-6))]);
  const label = t => names[t] || t.slice(0, 8);
  for (const a of Object.keys(p.launches)) if (a !== dev && p.nodes[a] && others(a).length) {
    p.nodes[a].lc = others(a).length;
    p.nodes[a].lt = others(a).slice(-6).map(label);
  }
  const times = await L.blockTimes([...c.events.map(e => e.b), ...p.side.map(x => x.b).filter(Boolean), mint.block, lo, hi]);
  for (const e of c.events) { e.ts = times[e.b] ?? null; if (e.tk) e.sym = names[e.tk] || null; }
  for (const x of p.side) x.ts = x.b ? times[x.b] ?? null : null;
  c.events.sort((a, b) => a.b - b.b || (a.tx < b.tx ? -1 : 1));
  const [bal, nonce] = await L.batch([['eth_getBalance', [dev, 'latest']], ['eth_getTransactionCount', [dev, 'latest']]], { workers: 1 });
  const dp = s.deep || {}, sym = (s.meta || {}).symbol;
  return {
    v: 1, ...(L.CHAIN === 'robinhood' ? {} : { chain: L.CHAIN }), token, sym: '$' + String(sym || token.slice(0, 8)).replace(/^\$/, ''), dev, builtAt: Math.round(Date.now() / 1000), head: s.head,
    launch: { b: mint.block, ts: times[mint.block] ?? null, tx: mint.tx, factory: mint.factory || null }, ...((FACTORY.info(s) || {}).bankr ? { fac: FACTORY.info(s) } : {}),
    win: { lo, hi, loTs: times[lo] ?? null, hiTs: times[hi] ?? null, pre: D.PRE_HOURS, post: D.POST_HOURS },
    now: { eth: bal ? eth(bal) : null, nonce: nonce ? L.int(nonce) : null, pct: p.held },
    deep: { status: dp.status || null, holdPct: dp.holdPct ?? null, linked: dp.linked ?? null },
    sold: c.events.filter(e => e.k === 'sell').length, sideSold: c.events.filter(e => e.k === 'side_sell').length, dropped: c.dropped, rd: 2, ...(c.crumbs ? { crumbs: c.crumbs } : {}), ...(c.quote ? { quote: c.quote } : {}),
    events: c.events, side: p.side, nodes: p.nodes, devLaunches: { n: mine.length, sym: mine.slice(-6).map(label) },
  };
}

// One tick of the map. `rows` = the dev's ETH moves of the launch window. Returns 'more' or the finished map.
async function step(job, ctx, rows, win, soldIn) {
  const s = job.s, mp = s.mp || (s.mp = { lo: win.lo, hi: win.hi });
  if (!mp.core) {
    if (ctx.deadline.over(25000)) return 'more';
    const members = JSON.parse(JSON.stringify((s.deep && s.deep.members && Object.fromEntries(Object.entries(s.deep.members).slice(0, D.MAX_MEMBERS + 1))) ||
      Object.fromEntries(Object.entries(s.dev.cluster).map(([a, hop]) => [a, { via: 'seed', hop }]))));
    mp.core = await core(job, ctx, rows, members, soldIn);
    delete s.memo;
    if (ctx.save) ctx.save();
  }
  if (!mp.places) {
    if (ctx.deadline.over(15000)) return 'more';
    mp.places = await places(job, mp.core);
    if (ctx.save) ctx.save();
  }
  const p = mp.places;
  for (const a of p.look) {
    if (p.launches[a]) continue;
    if (ctx.deadline.over(8000)) return 'more';
    p.launches[a] = await launched(a, s.head, ctx.deadline);
  }
  if (ctx.deadline.over(10000)) return 'more';
  return closing(job, mp.core, p);
}

module.exports = { dropCrumbs, step, core, pct, launched };

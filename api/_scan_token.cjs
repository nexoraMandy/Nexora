'use strict';
// Token scan: the same checks as scripts/radar/token_gate.py (hard gate) and scripts/radar/deep_dev.py (dev side wallets),
// run step by step inside the queue worker (each step resumes on the next tick if time runs out).
// Results are only QUARANTINE (passed the NEXORA filter or not proven yet) or REJECTED (veto). Never APPROVED: the three
// honeypot reviews of METHODOLOGY_V3 (GoPlus + Honeypot.is + on-chain sale simulation) are not all available here.
const L = require('./_scan_lib.cjs');
const PATH = require('./_price_path.cjs');
const DATA = require('./_scan_data.json');
const MAP = require('./_scan_map.cjs');
const POOL = require('./_scan_pool.cjs');
const HANDS = require('./_scan_hands.cjs');
const SENDS = require('./_scan_sends.cjs');
const LINKS = require('./_scan_links.cjs');
const B20 = require('./_scan_b20.cjs');
const EVM = require('./_scan_evm.cjs');
const FACTORY = require('./_scan_factory.cjs');
const { createStateReader } = require('./_state.cjs');
const { marketRule, volumeLevel } = require('./_market_data.cjs');

const G = DATA.gate;          // token_gate.py constants (exported at build time, same numbers as the radar)
const P = DATA.policy;        // risk-intelligence/policy.json thresholds
const D = DATA.deep;          // deep_dev.py constants
const OWNER_OF = '0x6352211e';
const GOPLUS_VETO = {
  is_honeypot: 'HONEYPOT', cannot_buy: 'CANNOT_BUY', cannot_sell_all: 'CANNOT_SELL_ALL',
  owner_change_balance: 'OWNER_CAN_CHANGE_BALANCE', hidden_owner: 'HIDDEN_OWNER',
  can_take_back_ownership: 'CAN_TAKE_BACK_OWNERSHIP', selfdestruct: 'SELF_DESTRUCT',
  transfer_pausable: 'TRANSFER_PAUSABLE', is_blacklisted: 'BLACKLIST', is_whitelisted: 'WHITELIST',
  slippage_modifiable: 'TAX_MODIFIABLE', personal_slippage_modifiable: 'PERSONAL_TAX_MODIFIABLE',
  trading_cooldown: 'TRADING_COOLDOWN', is_proxy: 'UPGRADEABLE_PROXY', honeypot_with_same_creator: 'CREATOR_MADE_HONEYPOTS',
};
// A confirmed veto: the token is REJECTED. Every other reason leaves it in QUARANTINE (outside the filter, or not proven).
const VETO = new Set([...Object.values(GOPLUS_VETO), 'BUY_TAX_HIGH', 'SELL_TAX_HIGH', 'TRANSFER_TAX_HIGH', 'MINTABLE_BY_OWNER',
  'DEV_SOLD', 'DEV_AUTO_SALE', 'HOUSE_SOLD', 'DEV_SIDE_WALLET_SOLD', 'DEV_SIBLING_SOLD', 'DEV_SAME_HAND', 'DEV_CONTROLS_LIQUIDITY', 'DEV_REMOVED_LIQUIDITY', 'LINKED_TO_RUG', 'POOL_MONEY_LOW', 'PRICE_COLLAPSE', 'DRAWDOWN_ABOVE_MAX',
  'ISSUER_POWERS', 'LIQUIDITY_BELOW_MIN', 'LIQUIDITY_TO_VALUATION_LOW', 'VALUATION_BELOW_MIN', 'WASH_TRADING', 'HOUSE_BOTS', 'HONEYPOT_HOLD_OPEN', 'X_GONE', 'SITE_GONE',
  'WALLETS_BLOCKED', 'SELL_GIVES_LITTLE', 'WALLET_FARM', 'ONE_PAYER_HOLDS_SUPPLY', 'DEV_HOLDS_SUPPLY', 'GROUP_HOLDS_SUPPLY', 'SNIPER_HOLDS_SUPPLY', 'IMITATION']);
// Checks that could not be read (the source did not answer). They still keep the token from passing, but they are not a fault
// of the token: a result with nothing else against it is shown as "could not check", not as outside the filter.
const UNREAD = new Set(['TRADES_UNAVAILABLE', 'DRAWDOWN_UNREAD', 'GOPLUS_NO_DATA', 'DEV_CHECK_FAILED', 'DEEP_INCOMPLETE', 'SCAN_TIMEOUT', 'POOL_UNREAD', 'DEV_TOO_OLD', 'CONTRACT_UNREAD', 'SELL_TEST_UNREAD']);
// FASE 2 (24/12/2026, key fase2): a token that passed goes on: the wallets of the site that traded it, its place on the list
// (outside the top 10), the bubble map of its dev, and whether it fits in the top 10 (api/_scan_links.cjs).
const P2 = !!DATA.phase2;
const PHASES = ['meta', 'market', 'contract', 'trades', 'dev', 'deep', ...(P2 ? ['links', 'map', 'place'] : ['map'])];
const STAGES = [...PHASES, 'finish'];

const lc = a => String(a || '').toLowerCase();
const home = () => L.CHAIN === 'robinhood';           // FASE 2 and the list of the server's robot are of Robinhood Chain; Base and Ink have their own robots (base_live.py, ink_live.py)
const busy = n => n == null || n >= DATA.gate.SHARED_DEPLOYER;                       // a wallet of many transactions is a launch robot only if it launched many tokens (or if nobody can say)
const sharers = () => (home() ? DATA.sharedDeployers : (DATA[L.CHAIN] || {}).sharedDeployers) || [];
const KNOWN = process.env.SCAN_NO_KNOWN ? {} : (DATA.knownTokens || {});

// ---------------------------------------------------------------- 0. what the contract is
async function meta(job) {
  const t = job.address;
  const res = await L.batch([
    ['eth_call', [{ to: t, data: '0x95d89b41' }, 'latest']], ['eth_call', [{ to: t, data: '0x06fdde03' }, 'latest']],
    ['eth_call', [{ to: t, data: '0x313ce567' }, 'latest']], ['eth_call', [{ to: t, data: '0x18160ddd' }, 'latest']],
  ], { workers: 1 });
  const supply = res[3] && res[3].length > 2 ? L.big(res[3]) : null;
  job.s.meta = {
    symbol: L.cleanSymbol(L.decodeString(res[0])), name: L.cleanSymbol(L.decodeString(res[1])),
    decimals: res[2] && res[2].length > 2 ? L.int(res[2]) : 18, supply: supply != null ? supply.toString() : null,
  };
}

// ---------------------------------------------------------------- 1. market (DEX Screener, GeckoTerminal as fallback)
function pairRow(p, created) {
  const vol = p.volume || {}, chg = p.priceChange || {}, tx = p.txns || {};
  const pick = (o, ks, f) => Object.fromEntries(ks.map(k => [k, f(o[k])]));
  return {
    source: 'dexscreener', pool: lc(p.pairAddress), dex: p.dexId || null, url: typeof p.url === 'string' && p.url.startsWith('https://dexscreener.com/') ? p.url : null,
    symbol: L.cleanSymbol(p.baseToken && p.baseToken.symbol), name: L.cleanSymbol(p.baseToken && p.baseToken.name),
    priceUsd: L.num(p.priceUsd), fdv: L.num(p.fdv), marketCap: L.num(p.marketCap), liquidity: L.num((p.liquidity || {}).usd) || 0, realUsd: POOL.quoteUsd(p),
    quote: lc((p.quoteToken || {}).address), volume: pick(vol, ['m5', 'h1', 'h6', 'h24'], L.num), change: pick(chg, ['m5', 'h1', 'h6', 'h24'], L.num),
    txns: pick(tx, ['m5', 'h1', 'h6', 'h24'], v => ({ buys: (v && v.buys) || 0, sells: (v && v.sells) || 0 })),
    createdAt: created ? Math.round(created / 1000) : null,
    web: String((((p.info || {}).websites || [])[0] || {}).url || '').slice(0, 200) || null,
  };
}

function geckoRow(pool) {
  const a = pool.attributes || {}, vol = a.volume_usd || {}, chg = a.price_change_percentage || {}, tx = a.transactions || {};
  const ks = ['m5', 'h1', 'h6', 'h24'];
  return {
    source: 'geckoterminal', pool: lc(a.address), dex: ((pool.relationships || {}).dex || {}).data ? pool.relationships.dex.data.id : null,
    url: a.address ? 'https://www.geckoterminal.com/' + L.CHAIN + '/pools/' + lc(a.address) : null,
    symbol: L.cleanSymbol(String(a.name || '').split(' / ')[0]), name: null,
    priceUsd: L.num(a.base_token_price_usd), fdv: L.num(a.fdv_usd), marketCap: L.num(a.market_cap_usd), liquidity: L.num(a.reserve_in_usd) || 0,
    volume: Object.fromEntries(ks.map(k => [k, L.num(vol[k])])), change: Object.fromEntries(ks.map(k => [k, L.num(chg[k])])),
    txns: Object.fromEntries(ks.map(k => [k, { buys: (tx[k] && tx[k].buys) || 0, sells: (tx[k] && tx[k].sells) || 0 }])),
    createdAt: a.pool_created_at ? Math.round(Date.parse(a.pool_created_at) / 1000) : null,
  };
}

async function marketData(token) {
  const pairs = await L.fetchJson(`https://api.dexscreener.com/tokens/v1/${L.CHAIN}/${token}`).catch(() => null);
  const mine = (Array.isArray(pairs) ? pairs : []).filter(p => p && p.chainId === L.CHAIN && lc(p.baseToken && p.baseToken.address) === token && p.pairAddress);
  if (mine.length) {
    const best = mine.sort((a, b) => ((b.liquidity || {}).usd || 0) - ((a.liquidity || {}).usd || 0) || ((b.volume || {}).h24 || 0) - ((a.volume || {}).h24 || 0))[0];
    const created = Math.min(...mine.map(q => q.pairCreatedAt || Date.now()));
    return pairRow(best, created);
  }
  const gk = await L.fetchJson(`https://api.geckoterminal.com/api/v2/networks/${L.CHAIN}/tokens/${token}/pools?page=1`).catch(() => null);
  const pools = ((gk && gk.data) || []).filter(p => lc(((p.relationships || {}).base_token || {}).data && p.relationships.base_token.data.id).endsWith(token));
  if (!pools.length) return null;
  pools.sort((a, b) => (L.num(b.attributes.reserve_in_usd) || 0) - (L.num(a.attributes.reserve_in_usd) || 0));
  return geckoRow(pools[0]);
}

// How far it is below its own top, in the last 72 h and in its whole life, with a history that was checked (_price_path.cjs, the
// same as price_path.py): candles that tell another price than the quote are not used, the swaps of the pool are read instead.
async function drawdown(m) {
  const url = `https://api.geckoterminal.com/api/v2/networks/${L.CHAIN}/pools/${m.pool}/ohlcv/hour?aggregate=1&limit=1000&currency=usd`;
  const d = await L.fetchJson(url, { timeout: 10000, tries: 1 }).catch(() => undefined), now = Date.now() / 1000;
  let c = (((d || {}).data || {}).attributes || {}).ohlcv_list || [];
  c = c.map(x => [x[0], x[4], x[2], x[3]]).filter(x => x[1] > 0).sort((a, b) => a[0] - b[0]);
  const bad = c.length > 0 && !PATH.agrees(c, m.priceUsd, m.change || {}, now);
  if (c.length < 6 || bad) {
    const S = await PATH.swaps({ chain: L.CHAIN, pool: m.pool, token: m.token, quote: m.quote, price: m.priceUsd }, m.createdAt || 0, 12000).catch(() => []);
    if (S.length) c = PATH.candles(S, 3600);
    else if (bad || d === undefined) return undefined;   // refused, no answer or another price: asked again later (tradesAgain)
  }
  return PATH.fall(c, m.priceUsd, now, P);
}

// The volume a token needs today: measured on the whole market by the top 10 job
// (token_gate.market_standard), read from its state file; not measured = the floor.
const readState = createStateReader(300000);
const marketStandard = async () => marketRule(await readState(L.NET.feed).catch(() => null));

function marketReasons(r) {
  const out = [];
  const value = r.fdv || r.marketCap, liq = r.liquidity || 0, vol = r.volume || {}, tx = r.txns || {}, chg = r.change || {};
  if (!r.priceUsd) out.push('NO_PRICE');
  if (liq < P.min_liquidity_usd) out.push('LIQUIDITY_BELOW_MIN');
  if (r.realUsd != null && r.realUsd < (G.MIN_REAL_USD || 1000)) out.push('POOL_MONEY_LOW');   // almost all of it is the token itself
  if (!value) out.push('NO_VALUATION');
  else {
    if (value < G.MIN_FDV) out.push('VALUATION_BELOW_MIN');
    if (value > G.MAX_FDV) out.push('VALUATION_ABOVE_MAX');
    if (liq / value < P.min_liquidity_to_valuation_ratio) out.push('LIQUIDITY_TO_VALUATION_LOW');
  }
  if (!volumeLevel(vol.h24 || 0, r.std)) out.push('VOLUME_24H_LOW');
  // the trading of the last 24 h (owner, 24/12/2026: only a day without a buy counts against a token; token_gate.market_reasons)
  const day = tx.h24 || {}, n = (day.buys || 0) + (day.sells || 0);
  if ((day.buys || 0) < G.MIN_BUYS_24H) out.push('NO_BUYS_LAST_60_MIN');
  if (n < G.MIN_TXNS_24H) out.push('LOW_ACTIVITY_6H');
  else if ((vol.h24 || 0) / n < G.MIN_AVG_TRADE) out.push('WASH_TRADING');
  if ((chg.m5 || 0) <= -P.rapid_drop_15m_pct || (chg.h1 || 0) <= -40 || (chg.h6 || 0) <= -50 || (chg.h24 || 0) <= -70) out.push('PRICE_COLLAPSE');
  if (r.ddUnread) out.push('DRAWDOWN_UNREAD');
  if ((r.drawdownPct != null && r.drawdownPct >= P.max_drawdown_pct) || (r.lifeDropPct != null && r.lifeDropPct >= (P.critical_drawdown_pct || 90))) out.push('DRAWDOWN_ABOVE_MAX');
  if ((DATA.honeypotHolds || []).includes(r.token)) out.push('HONEYPOT_HOLD_OPEN');
  out.push(...((DATA.flagged || {})[r.token] || []));      // taken out by hand (token_gate.FLAGGED)
  return out;
}

function setDrawdown(m, v) {
  m.drawdownPct = v ? v.day3 : null;
  m.lifeDropPct = v ? v.life : null;
  m.floor = (v && v.floor) || null;
  if (v === undefined) m.ddUnread = true; else delete m.ddUnread;
}

async function market(job) {
  const std = marketStandard();
  const m = await marketData(job.address);
  if (!m) {
    job.s.market = null;
    job.s.reasons.market = ['NO_PAIR'];
    job.s.skipDeep = 'no pair';
    return;
  }
  m.token = job.address;
  m.std = await std;
  setDrawdown(m, m.pool ? await drawdown(m) : null);
  job.s.market = m;
  if (!job.s.meta.symbol && m.symbol) job.s.meta.symbol = m.symbol;
  job.s.reasons.market = marketReasons(m);
}

// ---------------------------------------------------------------- 2. contract (GoPlus; a B20 token of Base is read on chain)
async function contract(job, ctx) {
  await factory(job, ctx);
  if (!L.NET.goplus) return contractHere(job);
  const d = await L.fetchJson(`https://api.gopluslabs.io/api/v1/token_security/${L.CHAIN_ID}?contract_addresses=${job.address}`, { timeout: 8000, tries: 2 }).catch(() => null);
  let res = d && d.code === 1 ? ((d.result || {})[job.address] || null) : null;
  const native = B20.is(job.address) && !res;
  if (native) {                                          // GoPlus knows its holders, not what its issuer can do
    const memo = job.s.memo || (job.s.memo = {}), b = await B20.read(job.address, await birth(job.address, memo), ctx.deadline, memo);
    res = b && { ...(((d || {}).result || {})[job.address] || {}), buy_tax: 0, sell_tax: 0, transfer_tax: 0, owner_address: (b.powers.admin || [])[0] || '', b20: b };
  }
  if (!res) { job.s.gp = null; job.s.reasons.contract = ['GOPLUS_NO_DATA']; return; }
  const out = Object.entries(GOPLUS_VETO).filter(([k]) => String(res[k]) === '1').map(([, c]) => c);
  for (const k of ['buy_tax', 'sell_tax', 'transfer_tax']) {
    const t = L.num(res[k]);
    if (t != null && t >= G.MAX_TAX) out.push(k.toUpperCase() + '_HIGH');
  }
  const owner = lc(res.owner_address);
  if (String(res.is_mintable) === '1' && owner && !L.BURN.has(owner)) out.push('MINTABLE_BY_OWNER');
  if (native) out.push(...B20.reasons(res.b20));
  job.s.gp = {
    ...(native ? { b20: { powers: Object.keys(res.b20.powers), lists: res.b20.lists, paused: res.b20.paused } } : {}),
    holders: Math.round(L.num(res.holder_count) || 0) || null, tax: [L.num(res.buy_tax), L.num(res.sell_tax)],
    creator: lc(res.creator_address) || null, owner: owner || null,
    lp: (res.lp_holders || []).slice(0, 20).map(h => ({ a: lc(h.address), locked: Number(h.is_locked) ? 1 : 0,
      nft: (h.NFT_list || []).slice(0, 10).map(n => ({ id: n.NFT_id, pct: L.num(n.NFT_percentage) })) })),
  };
  job.s.reasons.contract = FACTORY.clear(out, (job.s.fac || {}).seal);
}

// The factory that keeps the contract, and who asked Bankr for the launch (api/_scan_factory.cjs). What does not answer changes nothing: the alarms stay, and so does the dev that was found.
async function factory(job, ctx) {
  const s = job.s;
  if (s.fac) return;
  const [seal, rec] = await Promise.all([FACTORY.sealed(job.address).catch(() => ({ no: 'unread' })), FACTORY.record(job.address).catch(() => ({ no: 'unread' }))]);
  // a source that did not answer is asked again before anything is said about the token: without it, an old launch of Bankr looks like one nobody can read
  if ([seal, rec].some(x => x && x.no === 'unread') && (s.facTry = (s.facTry || 0) + 1) < 5) {
    await L.sleep(1500 * s.facTry);
    throw Object.assign(new L.Incomplete('who launched it: not read yet'), { soft: true });
  }
  s.fac = { ...(seal ? { seal } : {}), ...(rec ? { rec } : {}) };
  if (!rec || rec.no) return;
  const head = s.head || (s.head = await L.head());
  // launched before what the public nodes keep: read whole, from the one that keeps everything (api/_scan_old.cjs)
  say(job, ctx, 'bankr', { a: rec.by || rec.fees[0], ...(rec.byX ? { x: rec.byX } : {}) });
  if (!L.ARCHIVE[L.CHAIN] || rec.mint.block >= head - Math.round((L.NET.days - 1) * 86400 / L.NET.sec)) return;
  const b = await L.call('eth_getBlockByNumber', [L.hex(rec.mint.block), false]).catch(() => null);
  s.old = { asked: {}, days: b ? Math.round((Date.now() / 1000 - L.int(b.timestamp)) / 86400) : null };
  say(job, ctx, 'old', { d: s.old.days });
}

// A chain GoPlus does not read (Ink): the code and the sale are read here (api/_scan_evm.cjs).
async function contractHere(job) {
  const s = job.s, m = s.market || {}, r = await EVM.check(job.address, m.pool || null, m.priceUsd, m.createdAt, await birth(job.address, s.memo || (s.memo = {})));
  s.gp = r.gp;
  s.reasons.contract = r.reasons;
}

// ---------------------------------------------------------------- 3. real traders (GeckoTerminal trades of the pool)
// GeckoTerminal allows a few requests per minute per IP and answers 429 above that; the servers share their IPs. A list that
// does not come is asked again while the dev is read and, if it is the only thing missing, about every 15 s for two minutes.
const TRADE_TRIES = 9, TRADE_GAP_MS = 15000;
async function trades(job) {
  const pool = job.s.market && job.s.market.pool;
  if (!pool) { job.s.trades = null; return; }
  job.s.trTry = (job.s.trTry || 0) + 1;
  // Ink: read on the chain. GeckoTerminal answers with an empty list for the pools quoted in $HKT or in stocks, and good tokens were refused as "nobody trades it".
  if (L.CHAIN === 'ink') {
    const m = job.s.market;
    job.s.trades = await require('./_scan_trades.cjs').read({pool, token: job.address, quote: m.quote, priceUsd: m.priceUsd, decimals: job.s.decimals ?? 18, createdAt: m.createdAt}).catch(e => { if (e.soft) throw e; return null; });
    // and who fed the wallets that trade it: one hand behind them is a farm. Not read = the trades are not known
    if (job.s.trades && !(job.s.trades.hand = await require('./_scan_trades.cjs').oneHand(job.s.trades.rows).catch(e => { if (e.soft) throw e; return null; }))) job.s.trades = null;
    job.s.trAt = Date.now();
    return;
  }
  const d = await L.fetchJson(`https://api.geckoterminal.com/api/v2/networks/${L.CHAIN}/pools/${pool}/trades`, { timeout: 10000, tries: 1 }).catch(() => null);
  job.s.trAt = Date.now();
  if (!d) { job.s.trades = null; return; }
  // an empty list for a pool that DEX Screener sees trading was not read: it is asked again, never told as "nobody trades it"
  const h1 = ((job.s.market.txns || {}).h24) || {};
  if (!(d.data || []).length && (h1.buys || 0) + (h1.sells || 0) > 0) { job.s.trades = null; return; }
  const nowS = Date.now() / 1000, rows = [];
  for (const t of d.data || []) {
    const a = t.attributes || {}, at = Date.parse(a.block_timestamp) / 1000;
    if (!Number.isFinite(at)) continue;
    rows.push({ at: Math.round(at), kind: a.kind, from: lc(a.tx_from_address), usd: L.num(a.volume_in_usd) || 0 });
  }
  job.s.trades = { last: rows.length ? Math.max(...rows.map(r => r.at)) : null, rows: rows.filter(r => nowS - r.at <= 86400) };
}

async function tradesAgain(job, ctx, wait) {
  const s = job.s;
  while (!s.skipTrades && s.market && s.market.pool && (!s.trades || s.market.ddUnread) && (s.trTry || 0) < TRADE_TRIES) {
    const left = (s.trAt || 0) + (ctx.tradeGap ?? TRADE_GAP_MS) - Date.now();
    if (left > 0 && !wait) return;
    if (ctx.deadline.over(Math.max(0, left) + 14000)) return wait ? 'more' : undefined;
    if (left > 0) await L.sleep(left);
    if (s.market.ddUnread) {
      setDrawdown(s.market, await drawdown(s.market));
      s.reasons.market = marketReasons(s.market);
    }
    if (!s.trades) await trades(job);
    else { s.trTry++; s.trAt = Date.now(); }
    if (!wait || s.reasons.market.some(r => !UNREAD.has(r))) return;
  }
}

function tradeReasons(tr, cluster, at) {
  if (!tr) return ['TRADES_UNAVAILABLE'];
  const out = [], nowS = at || Date.now() / 1000;
  if (!tr.last || nowS - tr.last > G.MAX_IDLE_MIN * 60) out.push('NO_TRADES_LAST_60_MIN');
  const sellers = new Set(tr.rows.filter(t => t.kind === 'sell' && !cluster.has(t.from)).map(t => t.from));
  if (sellers.size < G.MIN_SELLERS) out.push('FEW_INDEPENDENT_SELLERS');
  if (new Set(tr.rows.filter(t => !cluster.has(t.from)).map(t => t.from)).size < G.MIN_TRADERS) out.push('FEW_TRADERS');
  if (tr.rows.some(t => t.kind === 'sell' && cluster.has(t.from))) out.push('DEV_SOLD');
  if ((tr.hand || {}).by) out.push('WALLET_FARM');
  return out;
}

// ---------------------------------------------------------------- 4. dev never sold (Robinhood RPC)
function soldIn(receipt, wallet) {
  for (const lg of (receipt && receipt.logs) || []) {
    const t = lg.topics || [];
    if (!t.length) continue;
    if (L.SWAPS.has(t[0])) return true;
    if (t[0] === L.T.TRANSFER && t.length === 3 && L.money().includes(lc(lg.address)) && L.unpad(t[2]) === wallet && !L.empty(lg)) return true;
  }
  return false;
}

// Base: the public nodes keep ~28 days. The mint is searched from the block where the contract appeared; a token older than that has no
// launch to read, and the report says so ('old') instead of naming the wrong dev.
async function firstMintBase(token, head, deadline, memo) {
  const from = await birth(token, memo), step = 8 * L.NET.span;
  if (from === 'old' || from == null) return from;
  for (let lo = memo.mintAt || from; lo <= head; lo += step) {
    memo.mintAt = lo;
    const ms = await L.logs(lo, Math.min(head, lo + step - 1), [L.T.TRANSFER, L.pad(L.A.NATIVE)], { address: token, deadline });
    if (ms.length) return mintOf(ms);
  }
  return null;
}
const birth = async (token, memo) => (memo.born !== undefined ? memo.born : memo.born = await SENDS.born(token));
async function mintOf(ms) {
  ms.sort((a, b) => L.int(a.blockNumber) - L.int(b.blockNumber) || L.int(a.logIndex) - L.int(b.logIndex));
  const m = ms[0];
  const tx = await L.call('eth_getTransactionByHash', [m.transactionHash]);
  if (!tx) throw new L.Incomplete('mint tx missing');
  return { block: L.int(m.blockNumber), tx: m.transactionHash, signer: lc(tx.from), to: L.unpad(m.topics[2]), factory: lc(tx.to) || null };
}

async function firstMint(token, head, deadline, memo) {
  if (!home()) return firstMintBase(token, head, deadline, memo);
  const known = KNOWN[token] && KNOWN[token].mint;
  if (known) return known;
  const zero = L.pad(L.A.NATIVE), ask = (lo, hi) => L.logs(lo, hi, [L.T.TRANSFER, zero], { address: token, span: D.TOKEN_SPAN, deadline, memo });
  let ms = [];
  if (memo.born === undefined) memo.born = await SENDS.before(token, head, D.TOKEN_SPAN).catch(e => { if (e.soft) throw e; return null; });
  if (memo.born == null) ms = await ask(0, head);
  else for (let lo = memo.born; lo <= head && !ms.length; lo += D.TOKEN_SPAN) ms = await ask(lo, Math.min(head, lo + D.TOKEN_SPAN - 1));
  return ms.length ? mintOf(ms) : null;
}

const KEEP_OUTS = 200;
const slim = r => ({ topics: r.topics, data: r.data, blockNumber: r.blockNumber, logIndex: r.logIndex, transactionHash: r.transactionHash });

// Follows the token out of the seed wallets (token_gate.dev_scan): the cluster, the sales and where tokens went.
// Base takes 50 000 blocks per query, so there every wallet waiting is asked in one list instead of one reading of the days for each.
async function devScan(token, startBlock, head, d, deadline, save = () => {}, memo) {
  const cluster = d.cluster, scanned = d.scannedTo;
  const seen = new Set([...d.sold.map(s => s.tx), ...d.moved.map(m => m.tx)]);
  const queue = Object.keys(cluster).filter(w => (scanned[w] || 0) < head);
  while (queue.length) {
    if (deadline.over(4000)) return false;
    const ws = home() ? [queue.shift()] : queue.splice(0);
    const lo = Math.max(startBlock, Math.min(...ws.map(w => (scanned[w] || 0) + 1)));
    if (lo > head) continue;
    const out = await L.logs(lo, head, [L.T.TRANSFER, home() ? L.pad(ws[0]) : ws.map(L.pad)], { address: token, span: D.TOKEN_SPAN, deadline, memo });
    for (const w of ws) {
      const his = home() ? out : out.filter(lg => L.unpad(lg.topics[1]) === w);
      if (his.length <= KEEP_OUTS) (d.outs || (d.outs = {}))[w] = his.map(slim);      // tokenFlow needs the same list
    }
    if (out.length) {
      const receipts = await L.batch(out.map(lg => ['eth_getTransactionReceipt', [lg.transactionHash]]), { workers: 3 });
      if (receipts.some(r => r == null)) throw new L.Incomplete('receipt missing');
      const recips = out.map(lg => L.unpad(lg.topics[2]));
      const kinds = await L.codeKinds(recips.filter(r => !L.BURN.has(r) && !(r in cluster)));
      out.forEach((lg, k) => {
        const key = lg.transactionHash + ':' + lg.logIndex, to = recips[k], w = L.unpad(lg.topics[1]);
        if (seen.has(key)) return;
        seen.add(key);
        if (lg.transactionHash === d.mint.tx) return;
        const ev = { wallet: w, to, tx: key, block: L.int(lg.blockNumber) };
        if (L.BURN.has(to)) { d.burned++; return; }
        if (soldIn(receipts[k], w)) { d.sold.push(ev); return; }
        if (to in cluster) return;
        const kind = kinds[to];
        if (kind === 'eoa') {
          if (cluster[w] + 1 > G.MAX_HOPS) { ev.note = 'beyond hops'; d.moved.push(ev); return; }
          if (Object.keys(cluster).length >= G.MAX_CLUSTER) { d.spread = true; return; }
          cluster[to] = cluster[w] + 1;
          queue.push(to);
          ev.note = 'wallet';
          d.moved.push(ev);
        } else {
          ev.note = kind === 'contract' ? 'contract' : 'unknown';
          d.moved.push(ev);
        }
      });
    }
    for (const w of ws) scanned[w] = head;
    save();
  }
  d.moved = d.moved.slice(-40);
  return true;
}

async function lpControlled(gp, cluster) {
  for (const h of (gp && gp.lp) || []) {
    if (cluster.has(h.a) && !h.locked) return true;
    for (const n of h.nft || []) {
      let id;
      try { id = BigInt(n.id); } catch { continue; }
      if (n.pct != null && n.pct < 0.2) continue;
      try {
        const res = await L.call('eth_call', [{ to: h.a, data: OWNER_OF + id.toString(16).padStart(64, '0') }, 'latest'], { tries: 2 });
        if (res && res.length >= 66 && cluster.has(L.unpad(res))) return true;
      } catch { /* not a position manager, or burned position */ }
    }
  }
  return false;
}

async function dev(job, ctx) {
  const s = job.s;
  const d = s.dev || (s.dev = { status: null });
  if (d.status === 'DONE') return;
  const head = s.head || (s.head = await L.head());
  const known = KNOWN[job.address];
  if (known && known.devStatus === 'SOLD' && !d.mint) {         // a dev that sold stays sold (radar cache)
    d.mint = known.mint; d.dev = known.mint.signer; d.cluster = known.cluster || { [known.mint.signer]: 0 };
    d.sold = (known.sold || []).map(tx => ({ tx })); d.moved = []; d.burned = 0; d.devStatus = 'SOLD'; d.fromRadar = true;
    s.reasons.dev = ['DEV_SOLD']; d.status = 'DONE';
    return;
  }
  const rec = s.fac && s.fac.rec;
  if (!d.mint && rec && !rec.no) {                          // Bankr signed it for somebody: that somebody is the dev, and whoever receives the fees goes with them
    d.by = await FACTORY.people(rec);
    d.mint = { ...rec.mint, signer: d.by.dev, ...(d.by.dev === rec.mint.signer ? {} : { relay: rec.mint.signer }) };
  }
  if (!d.mint) {
    const mint = await firstMint(job.address, head, ctx.deadline, s.memo || (s.memo = {}));
    if (mint === 'old') { s.reasons.dev = ['DEV_TOO_OLD']; d.status = 'DONE'; s.skipDeep = 'too old'; return; }
    d.mint = mint;
    if (!d.mint) { s.reasons.dev = ['DEV_UNKNOWN']; d.status = 'DONE'; s.skipDeep = 'dev unknown'; return; }
  }
  if (!d.cluster) {
    const signer = d.mint.signer;
    if (d.by && d.by.robot) { s.reasons.dev = ['DEV_SHARED_DEPLOYER']; d.dev = signer; d.devStatus = 'SHARED_DEPLOYER'; d.status = 'DONE'; s.skipDeep = 'shared deployer'; return; }
    const shared = sharers().includes(signer) ||
      (L.int(await L.call('eth_getTransactionCount', [signer, 'latest'])) >= D.SERVICE_NONCE && busy(await FACTORY.launchesBy(d.mint, job.address, head, ctx.deadline))) ||
      (await MAP.launched(signer, head, ctx.deadline)).length >= DATA.gate.SHARED_DEPLOYER;      // a launch robot: nobody can say who the dev is
    if (shared) { s.reasons.dev = ['DEV_SHARED_DEPLOYER']; d.dev = signer; d.devStatus = 'SHARED_DEPLOYER'; d.status = 'DONE'; s.skipDeep = 'shared deployer'; return; }
    const extra = [...((d.by && d.by.all) || []), s.gp && s.gp.creator, s.gp && s.gp.owner, d.mint.to].filter(a => a && L.ADDRESS.test(a) && !L.BURN.has(a) && a !== signer && a !== d.mint.relay);      // the robot of Bankr signs for everybody: never of the group
    const kinds = extra.length ? await L.codeKinds(extra) : {};
    d.cluster = known && known.cluster ? { ...known.cluster } : { [signer]: 0 };
    const named = (d.by && d.by.all) || [];                    // the ones the launch names count even when they are a contract (a shared wallet)
    for (const a of extra) if ((kinds[a] === 'eoa' || named.includes(a)) && !sharers().includes(a) && !(a in d.cluster)) d.cluster[a] = 0;
    d.dev = signer;
    d.scannedTo = {};
    d.sold = []; d.moved = []; d.burned = 0; d.spread = false;
  }
  const finished = await devScan(job.address, d.mint.block, head, d, ctx.deadline, ctx.save, home() ? undefined : s.memo || (s.memo = {}));
  if (!finished) return 'more';
  const reasons = [];
  if (d.sold.length) { reasons.push('DEV_SOLD'); d.devStatus = 'SOLD'; }
  else if (d.spread) { reasons.push('DEV_CLUSTER_TOO_WIDE'); d.devStatus = 'SPREAD'; }
  else d.devStatus = 'CLEAN';
  if (s.gp && await lpControlled(s.gp, new Set(Object.keys(d.cluster)))) reasons.push('DEV_CONTROLS_LIQUIDITY');
  const lp = await poolCheck(job, ctx);
  if (lp === 'more') return 'more';
  s.reasons.dev = [...new Set([...reasons, ...lp])];
  d.status = 'DONE';
}

const locked = s => !!((s.fac || {}).seal || {}).ok;          // the factory holds the liquidity of the launch for good (api/_scan_factory.cjs)
// The pool itself, read on chain (api/_scan_pool.cjs): real money in it, liquidity taken out or still held by the dev group.
async function poolCheck(job, ctx) {
  const s = job.s, d = s.dev, m = s.market;
  if (!m || !m.pool) return [];
  if (ctx.deadline.over(9000)) return 'more';
  try {
    const r = await POOL.check(job.address, m.pool, m.priceUsd, d.mint.block, s.head, new Set(Object.keys(d.cluster)), ctx.deadline, s.pm || (s.pm = {}), d.mint, locked(s));
    s.lp = { usd: r.usd, out: r.out.slice(0, 5), holds: r.holds, quote: r.quote, ...(r.auto.length ? { auto: r.auto } : {}), ...(r.crowd ? { crowd: r.crowd } : {}), ...(r.own ? { own: r.own } : {}) };
    if (r.usd != null) { m.realUsd = Math.round(r.usd * 100) / 100; s.reasons.market = marketReasons(m); }
    return [...(r.out.length ? ['DEV_REMOVED_LIQUIDITY'] : []), ...(r.auto.length ? ['DEV_AUTO_SALE'] : []), ...(POOL.soldOwn(r.own) ? ['HOUSE_SOLD'] : []), ...(r.crowd && POOL.house(r.crowd) ? ['HOUSE_BOTS'] : []), ...(r.holds >= POOL.MIN_SHARE ? ['DEV_CONTROLS_LIQUIDITY'] : [])];
  } catch (e) {
    if (!(e instanceof POOL.Unread)) throw e;
    s.lp = { why: String(e.message).slice(0, 100) };
    return ['POOL_UNREAD'];
  }
}

// ---------------------------------------------------------------- 5. deep check: the dev's ETH-funded side wallets (deep_dev.py)
async function chunkRows(start, end, safeTo, ctx) {
  const key = 'blk:' + start;
  if (end - start === D.CHUNK && ctx.store) {
    const hit = await ctx.store.cmd('GET', ctx.k(key, true)).catch(() => null);
    if (hit) return L.unpack(hit);
  }
  const nums = [];
  for (let n = start; n < end; n++) nums.push(n);
  const res = await L.batch(nums.map(n => ['eth_getBlockByNumber', [L.hex(n), true]]), { size: 50, workers: 8, timeout: 12000 });
  if (res.some(b => b == null)) throw new L.Incomplete(res.filter(b => b == null).length + ' blocks missing near ' + start);
  const rows = [];
  res.forEach((b, k) => {
    for (const tx of b.transactions || []) {
      const to = lc(tx.to), v = tx.value || '0x0';
      if (to && v !== '0x0' && v !== '0x' && BigInt(v) >= BigInt(D.DUST_WEI)) rows.push([nums[k], lc(tx.from), to, v]);
    }
  });
  if (end - start === D.CHUNK && end <= safeTo && ctx.store) {
    await ctx.store.cmd('SET', ctx.k(key, true), L.pack(rows), 'EX', 6 * 3600).catch(() => null);
  }
  return rows;
}

async function blockRate(block) {
  const ref = Math.max(1, block - 200000);
  const t = await L.blockTimes([ref, block]);
  return t[ref] && t[block] && t[block] > t[ref] ? (block - ref) / (t[block] - t[ref]) : 10;
}

// Streaming version of the window read: keeps only the rows the ETH graph of deep_dev.eth_cluster can use. Tracked wallets:
// the seeds (every row they send), wallets that got ETH from a tracked wallet, up to 2 hops (their rows give the fan-out that
// tells a service from a side wallet, and the next hop), and the wallets that sent ETH to the dev (funders: their rows give the
// siblings). A wallet found mid-window gets its earlier rows in a backfill pass, so the graph equals a full read of the window.
const WIDE = 3000;

function track(dp, addr, depth, at, why) {
  if (L.BURN.has(addr) || dp.infra.includes(addr)) return;
  const cur = dp.tracked[addr];
  if (cur && cur[0] <= depth) return;
  // Found during a backfill pass: the main read is already over, so none of its rows were kept, before or after this block.
  if (dp.pass && !cur) at = dp.hi + 1;
  dp.tracked[addr] = [depth, at, why];
  if (at > dp.lo && !dp.back.includes(addr)) dp.back.push(addr);
}

function eat(dp, rows, only) {
  for (const r of rows) {
    const [b, f, t] = r;
    if (dp.devOnly) { if (f === dp.dev || t === dp.dev) dp.rows.push(r); continue; }
    const src = dp.tracked[f];
    if (only && !(only.has(f) && src && b < src[1])) continue;
    if (src) {
      const fan = dp.fan[f] || (dp.fan[f] = []);
      if (!fan.includes(t)) fan.push(t);
      const open = src[0] === 0 || fan.length <= D.SERVICE_FANOUT;       // seeds always; others until they look like a service
      if (src[0] === 0 || fan.length <= D.SERVICE_FANOUT + 1 || t === dp.dev) dp.rows.push(r);
      if (open && src[0] < D.ETH_HOPS && src[2] !== 'funder') track(dp, t, src[0] + 1, b, 'eth');
    } else if (t === dp.dev) {
      dp.rows.push(r);
      track(dp, f, D.ETH_HOPS, b, 'funder');
    }
  }
  if (Object.keys(dp.tracked).length > WIDE) dp.wide = true;
}

async function deepScan(job, ctx, dp = job.s.deep) {
  const s = job.s, d = s.dev;
  const head = s.head;
  if (!dp.phase) {
    const rate = await blockRate(d.mint.block);
    dp.lo = Math.max(0, d.mint.block - Math.round(D.PRE_HOURS * 3600 * rate));
    dp.hi = Math.min(head, d.mint.block + Math.round(D.POST_HOURS * 3600 * rate));
    dp.cursor = dp.lo - (dp.lo % D.CHUNK);
    dp.dev = d.mint.signer;
    dp.infra = [job.address, ...L.vaults().flat(), ...L.money(), d.mint.factory || '', d.mint.to || '', d.mint.relay || ''].filter(Boolean);
    dp.tracked = {}; dp.rows = []; dp.fan = {}; dp.back = []; dp.pass = null;
    for (const a of Object.keys(d.cluster)) dp.tracked[a] = [0, 0, 'seed'];
    dp.phase = process.env.SCAN_FULL_WINDOW === '1' ? 'scan' : 'fast';
  }
  if (dp.phase === 'fast') {                              // only the blocks where these wallets moved (api/_scan_sends.cjs)
    try {
      if (!(await SENDS.scan(dp, ctx, { seeds: Object.keys(d.cluster), kinds, nonces }))) return false;
      dp.phase = 'done';
    } catch (e) {
      if (e.soft || L.CHAIN === 'base') throw e;         // the blocks of Base are too full for the plan B; the 4 hours of Ink are 14 thousand blocks
      dp.fast = undefined; dp.slow = String(e.message).slice(0, 80); dp.scanned = 0;      // plan B: every block of the window
      dp.phase = 'scan';
    }
  }
  const safeTo = head - D.SAFE_BLOCKS;
  const read = async start => (await chunkRows(start, Math.min(start + D.CHUNK, head + 1), safeTo, ctx)).filter(r => r[0] >= dp.lo && r[0] <= dp.hi);
  while (dp.phase === 'scan') {
    if (dp.cursor > dp.hi) { dp.phase = 'backfill'; break; }
    if (ctx.deadline.over(6000)) return false;
    eat(dp, await read(dp.cursor));
    dp.cursor += D.CHUNK;
    dp.scanned = Math.min(dp.hi, dp.cursor) - dp.lo;
    if (ctx.save) ctx.save();
    if (dp.wide) return true;
  }
  // Backfill passes: rows sent by wallets that joined mid-window, before the block they joined. Wallets found during a pass
  // get the next pass.
  while (dp.phase === 'backfill') {
    if (!dp.pass) {
      const todo = dp.back.filter(a => dp.tracked[a] && dp.tracked[a][1] > dp.lo);
      dp.back = [];
      if (!todo.length || dp.wide) { dp.phase = 'done'; break; }
      dp.pass = todo;
      dp.until = Math.max(...todo.map(a => dp.tracked[a][1]));
      dp.bcur = dp.lo - (dp.lo % D.CHUNK);
      dp.passes = (dp.passes || 0) + 1;
    }
    if (dp.bcur > dp.until) { dp.pass = null; continue; }
    if (ctx.deadline.over(6000)) return false;
    eat(dp, await read(dp.bcur), new Set(dp.pass));
    dp.bcur += D.CHUNK;
    if (ctx.save) ctx.save();
  }
  return true;
}

async function kinds(addresses) {
  const list = addresses.filter(a => !L.BURN.has(a));
  if (!list.length) return {};
  const k = await L.codeKinds(list);
  if (Object.values(k).some(v => v == null)) throw new L.Incomplete('getCode failed');
  return k;
}

async function nonces(addresses) {
  const list = [...new Set(addresses)];
  const res = await L.batch(list.map(a => ['eth_getTransactionCount', [a, 'latest']]), { workers: 3 });
  if (res.some(r => r == null)) throw new L.Incomplete('nonce lookup failed');
  return Object.fromEntries(list.map((a, k) => [a, L.int(res[k])]));
}

// deep_dev.eth_cluster on the collected rows.
async function ethCluster(seeds, dev, rows, infra) {
  const outBy = {}, inBy = {};
  for (const [b, f, t, v] of rows) {
    (outBy[f] || (outBy[f] = [])).push([b, t, v, null]);
    (inBy[t] || (inBy[t] = [])).push([b, f, v, null]);
  }
  const eth = v => Math.round(Number(BigInt(v) / 10n ** 12n) / 1e6 * 1e6) / 1e6;
  const members = Object.fromEntries(seeds.map(a => [a, { via: 'seed', hop: 0 }]));
  let frontier = seeds.slice();
  for (let hop = 1; hop <= D.ETH_HOPS; hop++) {
    const cands = {};
    for (const m of frontier) for (const [b, t, v, h] of outBy[m] || []) {
      if (!(t in members) && !infra.has(t) && !L.BURN.has(t) && !(t in cands)) cands[t] = { via: 'eth', from: m, hop, tx: h, block: b, eth: eth(v) };
    }
    const k = await kinds(Object.keys(cands));
    const eoas = Object.keys(cands).filter(t => k[t] === 'eoa');
    const n = eoas.length ? await nonces(eoas) : {};
    frontier = [];
    for (const t of eoas) {
      const fan = new Set((outBy[t] || []).map(x => x[1]));
      if ((n[t] || 0) >= D.SERVICE_NONCE || fan.size > D.SERVICE_FANOUT) { infra.add(t); continue; }
      members[t] = cands[t];
      frontier.push(t);
    }
    if (Object.keys(members).length > D.MAX_MEMBERS) return { members, services: [] };
  }
  const funders = {}, moved = {};
  for (const [, a, v] of [...(inBy[dev] || []), ...(outBy[dev] || [])]) moved[a] = (moved[a] || 0) + Number(BigInt(v));
  const fake = L.copies(moved);                            // a drop of ETH from an address made to look like one he really uses
  for (const [b, f, v, h] of inBy[dev] || []) if (!fake.has(f) && !(f in members) && !infra.has(f) && !(f in funders)) funders[f] = [b, v, h];
  const services = [];
  const fk = await kinds(Object.keys(funders));
  const feoas = Object.keys(funders).filter(f => fk[f] === 'eoa');
  const fn = feoas.length ? await nonces(feoas) : {};
  for (const f of feoas) {
    const fan = new Set((outBy[f] || []).map(x => x[1]));
    if ((fn[f] || 0) >= D.SERVICE_NONCE || fan.size > D.SERVICE_FANOUT) { services.push(f); continue; }
    const [b, v, h] = funders[f];
    members[f] = { via: 'funder', from: dev, hop: 1, tx: h, block: b, eth: eth(v) };
    const sib = {};
    for (const [b2, t, v2, h2] of outBy[f] || []) {
      if (!(t in members) && !infra.has(t) && !L.BURN.has(t) && !(t in sib)) sib[t] = { via: 'sibling', from: f, hop: 2, tx: h2, block: b2, eth: eth(v2) };
    }
    const sk = await kinds(Object.keys(sib));
    for (const [t, info] of Object.entries(sib)) if (sk[t] === 'eoa') members[t] = info;
  }
  return { members, services };
}

// The wallets tied to the dev by the money of the launch (29/12/2026): the ones that paid him before it, and the ones paid by whoever paid him. When he passes the
// token to them it did not change hands: $SKRIMP, the owner: "isso nao deveria ascender uma red flag instantaneamente?". Being one of them says nothing by itself.
function kin(rows, members, dev, mint) {
  const out = new Set();
  for (const [b, f, t] of rows) {
    if (t === dev && f !== dev && b <= mint && f in members) out.add(f);
    if (t !== dev && f !== dev && members[f] && members[f].via === 'funder') out.add(t);
  }
  return out;
}
// Whoever filled the wallets that paid the dev (api/_scan_sends.cjs, filled) joins them, with who else it paid in the window. True when it was read.
async function payersOf(job, dp, infra) {
  const s = job.s, dev = s.dev.mint.signer, mem = dp.members;
  const payers = Object.keys(mem).filter(a => mem[a].via === 'funder' && mem[a].block && !mem[a].up).map(a => [a, mem[a].block]);
  const more = payers.length ? await SENDS.filled(payers, dp.lo, dp.hi, { kinds, nonces, infra }) : [], sib = {};
  const near = new Set(dp.kin || []);
  for (const x of more) {
    if (!(x.a in mem)) mem[x.a] = { via: 'funder', from: x.from, hop: 2, tx: null, block: x.block, eth: x.eth, up: 1 };
    for (const [b, , t, v] of x.rows) {
      if (t !== dev) near.add(t);
      if (!(t in mem) && !infra.has(t) && !L.BURN.has(t) && !(t in sib)) sib[t] = { via: 'sibling', from: x.a, hop: 3, tx: null, block: b, eth: Number(BigInt(v) / 10n ** 12n) / 1e6, up: 1 };
    }
  }
  const k = await kinds(Object.keys(sib));
  for (const [t, info] of Object.entries(sib)) if (k[t] === 'eoa') mem[t] = info;
  dp.kin = [...near];
}
const HANDED = 0.5;                                        // % of the supply the dev passed to them: less is a test or a gift

// WETH / USDG, and the coin the pool is paired with (`quote`), the members sent to other wallets over the token's life (one hop). Two ways to ask the node, whichever needs fewer
// requests: one wallet per query (10 million blocks per window) or a list of wallets (100 000 blocks per window). Resumable.
async function erc20Funding(dp, start, head, infra, deadline, save = () => {}, memo, quote) {
  const assets = [...L.money(), ...(quote ? [quote] : [])];
  const members = Object.keys(dp.members).filter(a => !dp.members[a].up);      // the hand behind a payer has a life of its own: whom it pays in dollars is not the dev's
  if (!dp.funding) {
    const single = Math.ceil((head - start + 1) / Math.min(D.TOKEN_SPAN, L.NET.span)) * members.length;
    const list = Math.ceil((head - start + 1) / Math.min(D.LIST_SPAN, L.NET.span)) * Math.ceil(members.length / 200);
    const tasks = [];
    for (const asset of assets) {
      if (single <= list) for (const m of members) tasks.push({ asset, topic: L.pad(m), span: D.TOKEN_SPAN });
      else for (let i = 0; i < members.length; i += 200) tasks.push({ asset, topic: members.slice(i, i + 200).map(L.pad), span: D.LIST_SPAN });
    }
    dp.funding = { tasks, i: 0, found: {} };
  }
  const f = dp.funding;
  while (f.i < f.tasks.length) {
    if (deadline.over(5000)) return false;
    const t = f.tasks[f.i];
    const got = await L.logs(start, head, [L.T.TRANSFER, t.topic], { address: t.asset, span: t.span, deadline, memo });
    for (const lg of got) {
      if (lg.topics.length !== 3) continue;
      const from = L.unpad(lg.topics[1]), to = L.unpad(lg.topics[2]);
      if (to in dp.members || infra.has(to) || L.BURN.has(to) || !(from in dp.members) || to in f.found) continue;
      f.found[to] = { via: t.asset === L.A.WETH ? 'weth' : t.asset === quote ? 'quote' : 'usdg', from, hop: dp.members[from].hop + 1, tx: lg.transactionHash, block: L.int(lg.blockNumber) };
    }
    f.i++;
    save();
  }
  const k = await kinds(Object.keys(f.found)), eoas = Object.keys(f.found).filter(t => k[t] === 'eoa' && !(t in dp.members));
  const n = eoas.length ? await nonces(eoas) : {};
  for (const t of eoas) if ((n[t] || 0) < D.SERVICE_NONCE) dp.members[t] = f.found[t];      // a service it paid is not a wallet of the dev
  return true;
}

// The wallets linked by money whose receipt does not show it (scripts/radar/proof.py, the same rule): a transfer above zero, of a known money, from
// the one that paid to it. What did not come is read again at the next tick, never believed.
async function unproven(members, token, quote) {
  const list = Object.keys(members).filter(a => ['weth', 'usdg', 'quote'].includes(members[a].via) && members[a].tx);
  if (!list.length) return [];
  const good = new Set([...L.money(), ...(quote ? [quote] : [])]);
  const rc = await L.batch(list.map(a => ['eth_getTransactionReceipt', [members[a].tx]]), { workers: 3 });
  if (rc.some(r => r == null)) throw new L.Incomplete('receipt missing');
  return list.filter((a, i) => !(rc[i].logs || []).some(lg => (lg.topics || []).length === 3 && lg.topics[0] === L.T.TRANSFER && !L.empty(lg) && good.has(lc(lg.address)) &&
    L.unpad(lg.topics[1]) === members[a].from && L.unpad(lg.topics[2]) === a));
}

// The transfers tokenFlow looks at. A busy token has tens of thousands of transfers (many requests); of a small group only what
// each wallet sent matters, one request per wallet and 10 million blocks, and the dev's own were already read by devScan.
const FEW_READS = 12;
async function groupTransfers(job, dp, deadline) {
  const s = job.s, d = s.dev, outs = d.outs || {}, memo = s.memo || (s.memo = {});
  const wins = Math.ceil((s.head - d.mint.block + 1) / D.TOKEN_SPAN), who = Object.keys(dp.members);
  if (!home()) {                                         // Base: what the group sent, all of it in one list
    const list = as => L.logs(d.mint.block, s.head, [L.T.TRANSFER, as.map(L.pad)], { address: job.address, deadline, memo });
    return { all: await list(who), sent: a => list([a]) };
  }
  if (wins * who.filter(a => !outs[a]).length > FEW_READS) {
    return { all: await L.logs(d.mint.block, s.head, [L.T.TRANSFER], { address: job.address, span: D.TOKEN_SPAN, deadline, memo }) };
  }
  const sent = async a => outs[a] || L.logs(d.mint.block, s.head, [L.T.TRANSFER, L.pad(a)], { address: job.address, span: D.TOKEN_SPAN, deadline, memo });
  const all = [];
  for (const a of who) all.push(...await sent(a));
  return { all, sent };
}

// Token transfers of the whole life: who the members passed tokens to (one hop), sales and what the group holds now.
async function tokenFlow(job, dp, infra, deadline) {
  const s = job.s, d = s.dev;
  const members = dp.members;
  const { all, sent } = await groupTransfers(job, dp, deadline);
  const inOrder = () => all.sort((a, b) => L.int(a.blockNumber) - L.int(b.blockNumber) || L.int(a.logIndex) - L.int(b.logIndex));
  inOrder();
  const cands = {};
  for (const lg of all) {
    if (lg.topics.length !== 3) continue;
    const f = L.unpad(lg.topics[1]), t = L.unpad(lg.topics[2]);
    if (f in members && members[f].via !== 'seed' && !(t in members) && !infra.has(t) && !L.BURN.has(t) && !(t in cands)) {
      cands[t] = { via: 'token', from: f, hop: members[f].hop + 1, tx: lg.transactionHash, block: L.int(lg.blockNumber) };
    }
  }
  const k = await kinds(Object.keys(cands));
  const joined = Object.keys(cands).filter(t => k[t] === 'eoa');
  for (const t of joined) members[t] = cands[t];
  if (Object.keys(members).length > D.MAX_MEMBERS) return { wide: true };
  if (sent && joined.length) { for (const t of joined) all.push(...await sent(t)); inOrder(); }
  const outs = [];
  for (const lg of all) {
    if (lg.topics.length !== 3 || lg.transactionHash === d.mint.tx) continue;
    const f = L.unpad(lg.topics[1]), t = L.unpad(lg.topics[2]);
    if (f in members && !L.BURN.has(t) && !(t in members)) outs.push([lg, f]);
  }
  const hashes = [...new Set(outs.map(([lg]) => lg.transactionHash))];
  const rc = await L.batch(hashes.map(h => ['eth_getTransactionReceipt', [h]]), { workers: 3 });
  if (rc.some(r => r == null)) throw new L.Incomplete('receipt missing');
  const byHash = Object.fromEntries(hashes.map((h, i) => [h, rc[i]]));
  const sold = [];
  for (const [lg, f] of outs) {
    if (soldIn(byHash[lg.transactionHash], f)) sold.push({ wallet: f, via: members[f].via, from: members[f].from || null, tx: lg.transactionHash, block: L.int(lg.blockNumber) });
  }
  const bal = {};
  if (sent) {                                            // only what the group sent was read: the contract says what it holds
    const who = Object.keys(members);
    const res = await L.batch(who.map(a => ['eth_call', [{ to: job.address, data: '0x70a08231' + L.pad(a).slice(2) }, 'latest']]), { workers: 2 });
    if (res.some(r => r == null)) throw new L.Incomplete('balance missing');
    who.forEach((a, i) => { bal[a] = L.big(res[i]); });
  } else for (const lg of all) {
    if (lg.topics.length !== 3) continue;
    const a = L.big(lg.data), f = L.unpad(lg.topics[1]), t = L.unpad(lg.topics[2]);
    if (f in members) bal[f] = (bal[f] || 0n) - a;
    if (t in members) bal[t] = (bal[t] || 0n) + a;
  }
  const near = new Set(dp.kin || []);
  const handed = all.reduce((acc, lg) => (lg.topics.length === 3 && lg.transactionHash !== d.mint.tx && L.unpad(lg.topics[1]) === d.mint.signer && near.has(L.unpad(lg.topics[2])) ? acc + L.big(lg.data) : acc), 0n);
  const hold = Object.keys(members).reduce((acc, a) => acc + (bal[a] > 0n ? bal[a] : 0n), 0n);
  const supply = s.meta.supply ? BigInt(s.meta.supply) : null;
  const part = v => (supply ? Number((v * 100000n) / supply) / 1000 : null);
  return { sold, holdPct: part(hold), handed: part(handed) };
}

// A token somebody sent (not the ones the server picks by itself, api/_scan_auto.cjs) and that did not pass gets the bubble
// map of its dev's wallet (22/12/2026, owner). For that the dev's side wallets are read even when the token already failed.
const mapWanted = job => !job.auto;
// What is already against the token, leaving out what could not be read.
const failed = s => [...new Set(Object.values(s.reasons).flat())].filter(r => !UNREAD.has(r));
const tradesOf = (s, cluster) => (s.skipTrades ? [] : tradeReasons(s.trades, cluster, s.p2));

// The answer as soon as it is known (23/12/2026, owner: "comece aonde os problemas sao mais comuns para eliminar logo"): a token
// that failed one check cannot pass any more, so the page says so and why at once; the dev and the map go on after it.
function sayEarly(job, ctx) {
  const s = job.s, bad = failed(s);
  if (!mapWanted(job) || !bad.length || (job.early && job.early.reasons.length === bad.length)) return;
  job.earlyAt = job.earlyAt || Date.now();
  job.early = { at: job.earlyAt, verdict: bad.some(r => VETO.has(r)) ? 'REJECTED' : 'QUARANTINE', passed: false, reasons: bad.sort() };
  if (ctx.show) ctx.show();
}

// The messages of the analysis (24/12/2026, owner: "constantemente tera mensagens mostrando o processo dentro da pesquisa"):
// what was just found, with its time. Only codes and facts; the page writes the sentence in the visitor's language. A step
// that is dropped and done again does not say the same thing twice.
const LOG_MAX = 40;
function say(job, ctx, c, f) {
  if (!P2) return;
  const log = job.log || (job.log = []), key = JSON.stringify(f || 0);
  if (log.some(x => x.c === c && JSON.stringify(x.f || 0) === key)) return;
  log.push({ t: Date.now(), c, ...(f ? { f } : {}) });
  if (log.length > LOG_MAX) log.splice(0, log.length - LOG_MAX);
  if (ctx && ctx.show) ctx.show();
}
// One message per finished phase of the filter: passed, failed (with the reasons), not read or skipped.
function sayPhase(job, ctx, name) {
  const lv = live(job), p = lv && lv.ph.find(x => x.k === name);
  if (!p || p.st === 'run' || p.st === 'wait') return;
  const f = lv.f, facts = { meta: () => ({ s: f.sym, n: f.name }), market: () => f.m && { fdv: f.m.fdv, liq: f.m.liq }, contract: () => f.c && { h: f.c.h },
    trades: () => f.tr && { sel: f.tr.sel }, dev: () => f.dv && { a: f.dv.a }, deep: () => f.dp && { lk: f.dp.lk } }[name];
  say(job, ctx, name, { st: p.st, ...(p.r ? { r: p.r.slice(0, 2) } : {}), ...(p.w ? { w: p.w } : {}), ...((facts && facts()) || {}) });
}
const NO_MARKET = ['no pair', 'no market data', 'failed earlier checks'];

// Why the wallets linked to the dev put the token out (same as deep_dev.reason).
function deepWhy(dp) {
  const vias = [...new Set((dp.sold || []).map(x => x.via))];
  return vias.includes('lp') ? 'DEV_REMOVED_LIQUIDITY' : vias.includes('rug') ? 'LINKED_TO_RUG'
    : vias.some(v => v !== 'funder' && v !== 'sibling') ? 'DEV_SIDE_WALLET_SOLD' : 'DEV_SIBLING_SOLD';
}

const splitSales = list => ({ side: list.filter(x => x.via !== 'seed'), own: list.filter(x => x.via === 'seed') });

// Is it the original, and why it fell (api/_scan_name.cjs, _scan_fell.cjs; 31/12/2026). Read for every token somebody sends, also one that already failed: they want to know. Not read after
// two tries: nothing is said, and the robot of the list reads it before the token is shown.
async function original(job, ctx) {
  const s = job.s, m = s.market || {}, d = s.dev || {}, NAME = require('./_scan_name.cjs'), FELL = require('./_scan_fell.cjs');
  if (s.nm !== undefined || (s.nmTry = (s.nmTry || 0) + 1) > 2 || !(s.meta && s.meta.symbol)) return;
  if (ctx.deadline.over(20000)) { s.nmTry--; return 'more'; }
  const born = d.mint ? { block: d.mint.block, at: m.createdAt } : m.createdAt ? { at: m.createdAt } : null, fell = Math.max(m.drawdownPct || 0, m.lifeDropPct || 0) >= 50;
  const [nm, fw] = await Promise.all([
    NAME.read({ token: job.address, sym: s.meta.symbol, born, web: m.web, mint: d.mint }, ctx.deadline),
    fell && m.pool ? FELL.read({ token: job.address, pool: m.pool, quote: m.quote, priceUsd: m.priceUsd, born: m.createdAt, decimals: s.meta.decimals ?? s.decimals, group: Object.keys(d.cluster || {}) }, ctx.deadline).catch(() => null) : null]);
  if (!nm) { if (s.nmTry < 2) return 'more'; return; }
  s.nm = nm;
  if (fw) s.fw = fw;
  s.reasons.name = nm.v === 'copy' ? ['IMITATION'] : [];
}

async function deep(job, ctx) {
  const s = job.s;
  if (!job.robot && !(job.auto && (s.skipDeep || Object.values(s.reasons).flat().length)) && await original(job, ctx).catch(e => { if (e && e.soft) throw e; return null; }) === 'more') return 'more';
  const known = KNOWN[job.address] && KNOWN[job.address].deep;
  if (known && known.status === 'SOLD' && !mapWanted(job) && !(s.deep && s.deep.status)) {
    // Side wallets that sold stay sold (radar cache): a fact already read, shown even when the token failed earlier checks.
    s.deep = { status: 'SOLD', sold: known.sold || [], linked: known.linked ?? null, byVia: known.byVia || null,
      holdPct: known.holdPct ?? null, reused: true };
    return;
  }
  if (s.skipDeep && mapWanted(job) && NO_MARKET.includes(s.skipDeep) && s.dev && s.dev.mint && s.dev.cluster) {
    s.mapOnly = true;
    s.skipDeep = null;
  }
  if (s.skipDeep) return;
  if (((!s.trades && !s.skipTrades) || (s.market && s.market.ddUnread)) && !s.mapOnly && !(s.deep && s.deep.phase)) {
    // Worth waiting for only when nothing else is against the token.
    const alone = !Object.entries(s.reasons).some(([k, v]) => k !== 'trades' && v.some(r => r !== 'DRAWDOWN_UNREAD'));
    if (await tradesAgain(job, ctx, alone) === 'more') return 'more';
  }
  s.reasons.trades = tradesOf(s, new Set(Object.keys((s.dev && s.dev.cluster) || {})));
  const failing = Object.values(s.reasons).flat();
  if (failing.length && !ctx.forceDeep) {
    if (!mapWanted(job)) { s.skipDeep = failing.every(r => UNREAD.has(r)) ? 'earlier check unread' : 'failed earlier checks'; return; }
    s.mapOnly = true;
  }
  const d = s.dev;
  if (!d || !d.mint || !d.cluster) { s.skipDeep = 'dev unknown'; return; }
  const dp = s.deep || (s.deep = { status: null });
  if (dp.status) return;
  if (known && !dp.members && known.status === 'CLEAN' && !s.mapOnly) {      // the radar already read this window: reuse its group
    dp.members = known.members;
    dp.reused = true;
    dp.lo = known.window[0]; dp.hi = known.window[1];
    dp.phase = 'cluster-done';
  }
  if (!dp.members) {
    const finished = await deepScan(job, ctx);
    if (dp.wide) { dp.status = 'TOO_WIDE'; return; }
    if (!finished) return 'more';
    const infra = new Set(dp.infra);
    const { members, services } = await ethCluster(Object.keys(d.cluster), d.mint.signer, dp.rows, infra);
    dp.devRows = dp.rows.filter(r => r[1] === dp.dev || r[2] === dp.dev);
    dp.members = members; dp.services = services; dp.infraAll = [...infra];
    dp.kin = [...kin(dp.rows, members, d.mint.signer, d.mint.block)];
    dp.rows = undefined; dp.fan = undefined; dp.tracked = undefined;
    if (Object.keys(members).length > D.MAX_MEMBERS) { dp.status = 'TOO_WIDE'; return; }
    if (ctx.deadline.over(8000)) return 'more';
  }
  const quote = POOL.coin((s.lp && s.lp.quote) || (s.market && s.market.quote));
  const infra = new Set([...(dp.infraAll || []), job.address, ...L.vaults().flat(), ...L.money(), quote || '', d.mint.factory || '', d.mint.to || '', d.mint.relay || '']);
  if (!dp.up && (dp.upTry || 0) < 3) {                      // nodes that do not answer change nothing: the robot of the list reads it again at its next turn
    if (ctx.deadline.over(15000)) return 'more';
    dp.upTry = (dp.upTry || 0) + 1;
    try { await payersOf(job, dp, infra); dp.up = 1; } catch (e) {
      if (e instanceof SENDS.TooMany) dp.up = 1;           // a wallet that moves too much to be a hand behind anybody
      else if (e.soft || e instanceof L.Incomplete) { if (dp.upTry < 3) return 'more'; } else throw e;
    }
    if (ctx.save) ctx.save();
  }
  if (!(await erc20Funding(dp, d.mint.block, s.head, infra, ctx.deadline, ctx.save, home() ? undefined : s.memo || (s.memo = {}), quote))) return 'more';
  if (!dp.proven) {                                        // no link without a receipt that shows it
    const bad = await unproven(dp.members, job.address, quote);
    for (const a of bad) delete dp.members[a];
    dp.proven = 1;
  }
  if (ctx.deadline.over(12000)) return 'more';
  if (Object.keys(dp.members).length > D.MAX_MEMBERS) { dp.status = 'TOO_WIDE'; return; }
  const flow = await tokenFlow(job, dp, infra, ctx.deadline);
  if (flow.wide) { dp.status = 'TOO_WIDE'; return; }
  // The seeds are the dev's own group: their sales are DEV_SOLD, never "a side wallet sold".
  const { side, own } = splitSales(flow.sold);
  dp.sold = side.slice(0, 40);
  if (own.length && !(s.reasons.dev || []).includes('DEV_SOLD')) {
    s.reasons.dev = [...(s.reasons.dev || []), 'DEV_SOLD'];
    d.devStatus = 'SOLD';
    d.sold = [...(d.sold || []), ...own.slice(0, 40)];
  }
  dp.holdPct = flow.holdPct;
  dp.handed = flow.handed;
  if (flow.handed >= HANDED && !(s.reasons.dev || []).includes('DEV_SAME_HAND')) s.reasons.dev = [...(s.reasons.dev || []), 'DEV_SAME_HAND'];
  const linked = Object.values(dp.members).filter(m => m.via !== 'seed' && !(m.up && m.via === 'sibling'));      // (api/_scan_map.cjs, quiet)
  dp.linked = linked.length;
  dp.byVia = Object.fromEntries(['eth', 'funder', 'sibling', 'weth', 'usdg', 'quote', 'token'].map(k => [k, linked.filter(m => m.via === k).length]));
  if (known && known.status === 'SOLD' && !dp.sold.length) dp.sold = splitSales(known.sold || []).side;   // a sale already read never goes away
  if (!dp.sold.length && !own.length && s.market && s.market.pool) {
    // Nobody sold: did a linked wallet take liquidity out, or empty another pool it had opened?
    if (ctx.deadline.over(9000)) return 'more';
    try { dp.sold = (await POOL.linked(job.address, s.market.pool, dp.members, d.mint.block, s.head, ctx.deadline, s.pm, locked(s))).slice(0, 10); } catch (e) {
      if (!(e instanceof POOL.Unread)) throw e;
      dp.status = 'ERROR'; dp.why = String(e.message).slice(0, 100);
      return;
    }
  }
  if (!dp.sold.length && !own.length && !s.mapOnly && !s.hands && (s.handsTry || 0) < 3) {
    // Whose hands it is in: a group, a sniper or the dev with too much of it, or one wallet that paid the largest holders (api/_scan_hands.cjs). Not read after three tries: the robot
    // of the list reads it anyway.
    if (ctx.deadline.over(25000)) return 'more';
    s.handsTry = (s.handsTry || 0) + 1;
    try { s.hands = await HANDS.read(job.address, d.mint.block, s.head, Object.keys(dp.members), ctx.deadline, s.memo || (s.memo = {}), (s.market || {}).pool, (s.market || {}).fdv || (s.market || {}).marketCap); } catch (e) {
      if (e.many) s.handsTry = 3;                        // too many transfers to hold: the same at every try
      else if (e.soft || e instanceof L.Incomplete) { if (s.handsTry < 3) return 'more'; } else console.error('hands', job.address, String(e.message).slice(0, 120));
    }
  }
  dp.status = dp.sold.length ? 'SOLD' : 'CLEAN';
}

// ---------------------------------------------------------------- 6. FASE 2: the wallets of the site in the token (api/_scan_links.cjs)
const tradesMissing = s => (!s.trades && !s.skipTrades) || (s.market && s.market.ddUnread);
async function links(job, ctx) {
  const s = job.s, d = s.dev || {}, dp = s.deep || {}, m = s.market || {};
  const k = s.lk || (s.lk = {});
  if (k.w || k.done) return;
  if (!home() && !job.robot) {                            // Base, Ink: the robot of the chain reads it again, whole, before it goes on the list
    if (finish(job).passed) await LINKS.accept(job, ctx);
    s.lk = { w: 'other chain' };
    return;
  }
  if (!s.p2) {
    if (dp.status && tradesMissing(s)) await tradesAgain(job, ctx, false);
    if (!finish(job).passed) { s.lk = { w: 'not passed' }; return; }
    s.p2 = Date.now() / 1000;                            // the verdict is of this moment: FASE 2 taking minutes does not change it
    say(job, ctx, 'p2');
    await LINKS.accept(job, ctx);                  // on the list from now on; the wallets are added when they are known
    say(job, ctx, 'add');
    say(job, ctx, 'links0', { of: LINKS.SITE.size });
  }
  const days = m.createdAt ? Math.max(1, (Date.now() / 1000 - m.createdAt) / 86400) : 7;
  const day = (m.txns || {}).h24 || {};
  k.from = k.from || d.mint.block; k.to = k.to || s.head;
  if (await LINKS.step(job.address, k, { price: m.priceUsd, liquidity: m.liquidity,
    est: Math.max(1000, 2 * ((day.buys || 0) + (day.sells || 0)) * days) }, ctx) === 'more') return 'more';
  for (const x of k.links.slice(0, 5)) say(job, ctx, 'link', { a: x.a, u: r0(x.u), h: r0(x.h) });
  say(job, ctx, 'links', { n: k.links.length, h: k.links.filter(x => x.h > 0).length, of: LINKS.SITE.size });
  if (k.links.length) await LINKS.accept(job, ctx);
}

// Does it fit in the top 10? The estimate of the queue, on the same scale as the list; the server's full analysis decides.
const readTop = createStateReader(60000);
async function place(job, ctx) {
  const s = job.s;
  if (s.place) return;
  if (!s.p2 || job.robot) { s.place = { w: home() || job.robot ? 'not passed' : 'other chain' }; return; }
  const top = await (ctx.readTop || readTop)('top10.json').catch(() => null);
  const m = s.market || {}, found = (s.lk && s.lk.links) || [];
  const o = LINKS.radarPlace(LINKS.relevance({ ...m, high: volumeLevel((m.volume || {}).h24 || 0, m.std) === 2 }, found));
  const is = x => x && x.token === job.address;
  const gone = ((top && top.rejected) || []).find(x => is(x) && x.rk === 'perm');
  const on = ((top && top.list) || []).filter(x => x && x.mk === 1).findIndex(is);
  if (gone) s.place = { st: 'gone', why: (gone.why || []).slice(0, 2) };        // the server had already put it out for good
  else if (on >= 0) s.place = { st: 'on', p: on + 1, n: top.list.filter(x => x && x.mk === 1).length, top: LINKS.TOP };
  else s.place = top ? { st: 'fit', ...LINKS.seat(top, job.address, o) } : { st: 'wait' };
  say(job, ctx, 'place', s.place);
}

// ---------------------------------------------------------------- 7. the bubble map of the dev's wallet (api/_scan_map.cjs)
const MAP_TTL = 3 * 86400;                               // as long as the result itself (api/_scan_queue.cjs)
async function map(job, ctx) {
  const s = job.s, d = s.dev || {}, dp = s.deep || {};
  if (s.map) return;
  if (!s.p2) {                                           // FASE 2 maps the dev of the tokens that passed too
    if (dp.status && tradesMissing(s)) await tradesAgain(job, ctx, false);
    if (home() && finish(job).passed) { s.map = { w: 'passed' }; return; }
  }
  if (!d.mint || !d.cluster) { s.map = { w: ['dev check failed', 'too old'].includes(s.skipDeep) ? s.skipDeep : d.mint ? 'shared deployer' : 'dev unknown' }; return; }
  if (!mapWanted(job) && !s.p2 && !dp.devRows) { s.map = { w: 'automatic' }; return; }
  let win = dp;
  if (!dp.devRows) {                                     // the side wallets were not read, or were too many: only the dev's moves
    win = s.win || (s.win = { devOnly: true });
    if (!(await deepScan(job, ctx, win))) return 'more';
    win.devRows = win.rows;
  }
  const m = await MAP.step(job, ctx, win.devRows, win, soldIn);
  if (m === 'more') return 'more';
  await ctx.store.cmd('SET', ctx.k('map:' + job.address), JSON.stringify(m), 'EX', MAP_TTL);
  s.map = { at: m.builtAt, moves: m.events.length, side: m.side.length };
  s.mp = undefined; s.win = undefined;
  if (s.p2) { say(job, ctx, 'map', { n: s.map.moves, side: s.map.side }); await LINKS.accept(job, ctx); }
}

// ---------------------------------------------------------------- result
function finish(job) {
  const s = job.s, d = s.dev || {}, dp = s.deep || {};
  const cluster = new Set(Object.keys(d.cluster || {}));
  s.reasons.trades = tradesOf(s, cluster);
  const deepReasons = [];
  if (dp.status === 'SOLD') {
    deepReasons.push(deepWhy(dp));
  } else if (dp.status === 'TOO_WIDE') deepReasons.push('DEEP_TOO_WIDE');
  else if (dp.status === 'ERROR') deepReasons.push('DEEP_INCOMPLETE');
  if (s.hands && s.hands.lv === 'refuse') deepReasons.push(...s.hands.codes);
  s.reasons.deep = deepReasons;
  const reasons = [...new Set(Object.values(s.reasons).flat())].sort();
  const m = s.market || {};
  const verdict = reasons.some(r => VETO.has(r)) ? 'REJECTED' : 'QUARANTINE';
  // it passes, and the robot of the list keeps it under observation until this changes (top10.watched)
  const c = (s.lp || {}).crowd, watch = reasons.length ? [] : [...(s.nm && s.nm.v === 'open' ? ['NAME_UNPROVEN'] : []), ...(s.hands && s.hands.obs ? ['SUPPLY_WATCH'] : []), ...(c && c.w && c.p < POOL.HOUSE.PEOPLE ? ['FEW_PEOPLE'] : [])];
  return {
    kind: 'token', chain: L.CHAIN, address: job.address, symbol: (s.meta || {}).symbol || m.symbol || null, name: (s.meta || {}).name || null,
    verdict, passed: !reasons.length && dp.status === 'CLEAN', reasons,
    unchecked: verdict !== 'REJECTED' && reasons.length > 0 && reasons.every(r => UNREAD.has(r)),
    checks: {
      market: s.reasons.market, contract: s.reasons.contract, trades: s.skipTrades ? null : s.reasons.trades, dev: s.reasons.dev || [],
      deep: dp.status ? deepReasons : null, deepSkipped: s.skipDeep || null,
    },
    market: s.market ? {
      pool: m.pool, dex: m.dex, url: m.url, source: m.source, priceUsd: m.priceUsd, fdv: m.fdv, marketCap: m.marketCap,
      liquidity: m.liquidity, realUsd: m.realUsd ?? null, volume24h: m.volume.h24, volumeLevel: volumeLevel(m.volume.h24 || 0, m.std), volume6h: m.volume.h6, buys1h: m.txns.h1.buys, sells1h: m.txns.h1.sells, buys24h: (m.txns.h24 || {}).buys, sells24h: (m.txns.h24 || {}).sells,
      change1h: m.change.h1, change24h: m.change.h24, drawdownPct: m.drawdownPct, createdAt: m.createdAt,
    } : null,
    contract: s.gp ? { holders: s.gp.holders, tax: s.gp.tax, ...(s.gp.b20 ? { b20: s.gp.b20 } : {}), ...(s.gp.evm ? { evm: s.gp.evm } : {}) } : null,
    dev: d.mint ? {
      address: d.dev || d.mint.signer, status: d.devStatus || null, cluster: cluster.size, burns: d.burned || 0,
      toContracts: (d.moved || []).filter(x => x.note === 'contract').length, soldTx: (d.sold || []).map(x => x.tx.split(':')[0]).slice(0, 3),
      launchBlock: d.mint.block, launchTx: d.mint.tx,
    } : null,
    deep: dp.status ? {
      status: dp.status, linked: dp.linked ?? null, byVia: dp.byVia || null, holdPct: dp.holdPct ?? null,
      soldTx: (dp.sold || []).map(x => x.tx).slice(0, 3), soldVia: [...new Set((dp.sold || []).map(x => x.via))],
      hours: [D.PRE_HOURS, D.POST_HOURS], reused: !!dp.reused, why: dp.why || null,
    } : null,
    ...(FACTORY.info(s) ? { factory: FACTORY.info(s) } : {}),
    ...(watch.length ? { watch } : {}),
    ...(s.nm ? { name_: s.nm } : {}), ...(s.fw ? { fell: s.fw } : {}),
    ...(s.hands && s.hands.lv ? { hands: { lv: s.hands.lv, it: s.hands.it } } : {}),
    map: s.map && s.map.at ? s.map : null, mapWhy: s.map && s.map.w ? s.map.w : null,
    ...(s.p2 ? { phase2: { links: s.lk && s.lk.links ? s.lk.links.slice(0, 20) : null, of: LINKS.SITE.size, place: s.place && s.place.st ? s.place : null } } : {}),
    sellers24h: s.trades ? new Set(s.trades.rows.filter(t => t.kind === 'sell' && !cluster.has(t.from)).map(t => t.from)).size : null,
    traders24h: s.trades ? new Set(s.trades.rows.filter(t => !cluster.has(t.from)).map(t => t.from)).size : null,
    lastTradeAt: s.trades ? s.trades.last : null,
    policy: DATA.policyVersion, observedAt: new Date().toISOString(),
    note: L.NET.goplus ? 'Not approved, not a buy signal: the on-chain sale simulation and the Honeypot.is review are still pending.'
      : 'Not approved, not a buy signal: GoPlus and Honeypot.is do not read this chain; the contract and a simulated sale were read on chain.',
  };
}

// The job ran past the queue's time limit: close it with what was checked, fail closed (it cannot pass).
function abort(job) {
  const s = job.s || (job.s = { stage: 0, reasons: { market: [], contract: [], trades: [], dev: [], deep: [] } });
  s.reasons = s.reasons || { market: [], contract: [], trades: [], dev: [], deep: [] };
  if (s.stage > STAGES.indexOf('deep') || (s.mapOnly && s.stage === STAGES.indexOf('deep'))) {
    // The verdict was ready and only the map (or the rest of FASE 2) was missing: the result stands, without it.
    if (s.mapOnly && !(s.deep && s.deep.status)) { s.deep = null; s.skipDeep = 'failed earlier checks'; }
    if (!s.map) s.map = { w: 'analysis timed out' };
    return finish(job);
  }
  if (s.stage <= STAGES.indexOf('deep') && !s.skipDeep) {
    if (s.stage < STAGES.indexOf('deep')) s.skipDeep = 'analysis timed out';
    else s.deep = { ...(s.deep || {}), status: 'ERROR', why: 'analysis timed out' };
  }
  if (s.stage <= STAGES.indexOf('dev') && !(s.reasons.dev || []).length) {
    // A sale already read is a fact, even when the rest of the check did not finish.
    const sold = s.dev && (s.dev.sold || []).length;
    if (sold) s.dev.devStatus = 'SOLD';
    s.reasons.dev = [sold ? 'DEV_SOLD' : 'DEV_CHECK_FAILED'];
  }
  s.reasons.timeout = ['SCAN_TIMEOUT'];
  return finish(job);
}

// One tick of work. Returns {done, result?}. job.s holds the state between ticks.
const step = (job, ctx) => L.within(ctx.deadline, () => (job.s && job.s.old ? L.past(L.CHAIN, { token: job.address, coin: POOL.coin((job.s.market || {}).quote), store: ctx.store, k: ctx.k, asked: job.s.old.asked,
  note: (n, of) => { job.s.old.n = n; job.s.old.of = of; } }, () => run(job, ctx)) : run(job, ctx)));
async function run(job, ctx) {
  const s = job.s || (job.s = { stage: 0, reasons: { market: [], contract: [], trades: [], dev: [], deep: [] } });
  while (s.stage < STAGES.length) {
    const name = STAGES[s.stage];
    if (ctx.deadline.over(name === 'contract' ? 18500 : 3500)) return { done: false };
    job.stage = name;
    const ts = job.ts || (job.ts = {});            // when each phase started (the live screen shows the times)
    if (!ts[name]) ts[name] = Date.now();
    if (name === 'finish') return { done: true, result: finish(job) };
    try {
      const fn = { meta, market, contract, trades, dev, deep, links, map, place }[name];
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
      if (s.fails < 4) return { done: false };
      // Four failures in a row: the stage ends as "not checked" (fail closed: the token cannot pass without it).
      if (name === 'meta') { s.meta = s.meta || { symbol: null, name: null, decimals: 18, supply: null }; }
      else if (name === 'dev') { s.reasons.dev = ['DEV_CHECK_FAILED']; s.skipDeep = 'dev check failed'; }
      else if (name === 'deep') { s.deep = { ...(s.deep || {}), status: 'ERROR', why: s.lastError }; }
      else if (name === 'map') { s.map = { w: 'map failed' }; }
      else if (name === 'links') { s.lk = { w: 'links failed' }; }
      else if (name === 'place') { s.place = { w: 'place failed' }; }
      else if (name === 'contract') { s.reasons.contract = [L.NET.goplus ? 'GOPLUS_NO_DATA' : 'CONTRACT_UNREAD']; }
      else if (name === 'market') { s.reasons.market = ['NO_PAIR']; s.skipDeep = 'no market data'; }
      else if (name === 'trades') { s.trades = null; }
    }
    s.stage++;
    s.fails = 0;
    delete s.memo;
    if (name === 'deep') { delete s.pm; if (s.dev) delete s.dev.outs; }
    if (STAGES.indexOf(name) <= STAGES.indexOf('deep')) {
      sayPhase(job, ctx, name);
      if (name !== 'meta') sayEarly(job, ctx);
    }
    if (ctx.save) ctx.save();
    if (name === 'contract' && s.old) return { done: false };      // from here on the chain is read with its old node (step)
  }
  return { done: true, result: finish(job) };
}

// Share of the work done, for the progress bar (the deep window dominates when it runs).
function progress(job) {
  const s = job.s;
  if (!s) return 0;
  const base = { meta: 0.01, market: 0.04, contract: 0.07, trades: 0.09, dev: 0.12, deep: 0.25, links: 0.84, map: s.p2 ? 0.9 : 0.95, place: 0.98, finish: 1 }[STAGES[s.stage]] || 0;
  const dp = s.deep;
  if (STAGES[s.stage] === 'deep' && dp && dp.hi > dp.lo) {
    const scan = dp.phase === 'scan' || dp.phase === 'fast' ? (dp.scanned || 0) / (dp.hi - dp.lo) : 1;
    const back = dp.phase === 'backfill' && dp.pass && dp.until > dp.lo ? Math.min(1, (dp.bcur - dp.lo) / (dp.until - dp.lo)) : dp.phase === 'scan' || dp.phase === 'fast' ? 0 : 1;
    const tail = dp.status ? 1 : dp.funding ? 0.4 + 0.6 * (dp.funding.i / Math.max(1, dp.funding.tasks.length)) : 0;
    return Math.min(P2 ? 0.83 : 0.95, 0.24 + (P2 ? 0.83 : 1) * (0.5 * scan + 0.1 * back + 0.11 * tail));
  }
  if (STAGES[s.stage] === 'links' && s.lk && s.lk.tasks) return base + 0.05 * s.lk.i / Math.max(1, s.lk.tasks.length);
  return base;
}

// What the page shows of an analysis while it runs (the 5 side TVs and the live screen, 22/12/2026): each phase with its
// state and the facts read so far. Only what was read on the chain or the market; nothing about how a result is weighed.
const r0 = (v, d = 0) => (v == null || !Number.isFinite(Number(v)) ? null : Math.round(Number(v) * 10 ** d) / 10 ** d);
function live(job) {
  const s = job.s;
  if (!s) return null;
  const at = s.stage || 0, R = s.reasons || {}, d = s.dev || {}, dp = s.deep || {}, ts = job.ts || {};
  const cluster = new Set(Object.keys(d.cluster || {}));
  const ph = PHASES.map((k, i) => {
    const o = { k, st: 'wait' };
    if (ts[k]) o.t = ts[k];
    if (k === 'deep' && s.skipDeep && !dp.status) { o.st = 'skip'; o.w = s.skipDeep; return o; }
    if (i > at) return o;
    if (k === 'trades' && s.skipTrades) { o.st = 'skip'; o.w = 'failed earlier checks'; return o; }
    if ((k === 'links' && s.lk && s.lk.w) || (k === 'place' && s.place && s.place.w)) { o.st = 'skip'; o.w = (k === 'links' ? s.lk : s.place).w; return o; }
    if (k === 'place' && s.place) { o.st = s.place.st === 'gone' ? 'no' : 'ok'; if (s.place.why) o.r = s.place.why; return o; }
    if (k === 'map' && s.map) { o.st = s.map.at ? 'ok' : 'skip'; if (s.map.w) o.w = s.map.w; return o; }
    if (i === at) { o.st = 'run'; return o; }
    let r = [];
    if (k === 'market') r = R.market || [];
    else if (k === 'contract') r = R.contract || [];
    else if (k === 'trades') r = tradeReasons(s.trades, cluster, s.p2).filter(c => c !== 'DEV_SOLD');
    else if (k === 'dev') r = R.dev || [];
    else if (k === 'deep') {
      if (dp.status === 'SOLD') r = [deepWhy(dp)];
      else if (dp.status === 'TOO_WIDE') r = ['DEEP_TOO_WIDE'];
      else if (dp.status === 'ERROR') r = ['DEEP_INCOMPLETE'];
    }
    o.st = !r.length ? 'ok' : r.every(c => UNREAD.has(c)) ? 'cut' : 'no';        // cut = could not be read, not a fault
    if (r.length) o.r = r.slice(0, 4);
    return o;
  });
  const f = {};
  if (s.meta) { f.sym = s.meta.symbol || null; f.name = s.meta.name || null; }
  const m = s.market;
  if (m) {
    f.m = { fdv: r0(m.fdv), liq: r0(m.liquidity), v24: r0(m.volume && m.volume.h24), vl: volumeLevel((m.volume && m.volume.h24) || 0, m.std), v6: r0(m.volume && m.volume.h6),
      b1: m.txns && m.txns.h1 ? m.txns.h1.buys : null, s1: m.txns && m.txns.h1 ? m.txns.h1.sells : null,
      dd: r0(m.drawdownPct, 1), age: m.createdAt || null };
  } else if (at > 1) f.m = null;
  if (s.gp) f.c = { h: s.gp.holders || null, tax: (s.gp.tax || []).map(t => r0(t, 4)), ...(s.gp.b20 ? { b20: 1 } : {}), ...(s.gp.evm ? { sale: [s.gp.evm.sale.sold || 0, s.gp.evm.sale.tried || 0] } : {}) };
  else if (at > 2) f.c = null;
  if (s.trades) {
    const rows = s.trades.rows || [];
    f.tr = { n: rows.length, sel: new Set(rows.filter(t => t.kind === 'sell' && !cluster.has(t.from)).map(t => t.from)).size,
      trd: new Set(rows.filter(t => !cluster.has(t.from)).map(t => t.from)).size, last: s.trades.last || null };
  } else if (at > 3) f.tr = null;
  if (d.mint || d.dev) {
    const head = s.head || 0, read = Object.keys(d.scannedTo || {}).filter(w => head && d.scannedTo[w] >= head).length;
    f.dv = { a: d.dev || (d.mint && d.mint.signer) || null, st: d.devStatus || null, cl: cluster.size || null, read,
      burn: d.burned || 0, sold: (d.sold || []).length, radar: !!d.fromRadar };
  }
  if (dp.phase || dp.status) {
    const members = dp.members ? Object.keys(dp.members).length : dp.tracked ? Object.keys(dp.tracked).length : null;
    f.dp = { ph: dp.phase === 'fast' ? 'scan' : dp.phase || null, st: dp.status || null, b: dp.scanned || (dp.phase && dp.phase !== 'scan' && dp.phase !== 'fast' ? dp.hi - dp.lo : 0),
      of: dp.hi > dp.lo ? dp.hi - dp.lo : null, w: members, lk: dp.linked ?? null, sold: (dp.sold || []).length,
      hold: r0(dp.holdPct, 2), reused: !!dp.reused };
    if (dp.funding && dp.funding.tasks) f.dp.fund = [dp.funding.i || 0, dp.funding.tasks.length];
  }
  const lk = s.lk;
  if (lk && lk.links) f.lk = { of: LINKS.SITE.size, n: lk.links.length, h: lk.links.filter(x => x.h > 0).length };
  else if (lk && lk.tasks) f.lk = { of: LINKS.SITE.size, b: Math.max(0, lk.to - (lk.tasks[lk.i] ? lk.tasks[lk.i][1] : lk.from - 1)), to: lk.to - lk.from + 1, seen: lk.seen || 0 };
  else if (lk && lk.sub) f.lk = { of: LINKS.SITE.size, seen: lk.seen || 0, tx: lk.sub.s.txs.length };
  if (s.place && s.place.st) f.pl = s.place;
  if (s.map && s.map.at) f.mp = { n: s.map.moves, side: s.map.side };
  else if (at === PHASES.indexOf('map') && s.win && s.win.hi > s.win.lo) f.mp = { b: s.win.scanned || 0, of: s.win.hi - s.win.lo };
  if (s.old && s.old.of) f.old = [s.old.n || 0, s.old.of, s.old.days || null];
  const v = tape(s, cluster);
  return { ph, f, ...(v ? { v } : {}), ...(s.p2 ? { p2: 1 } : {}) };
}

// What the TVs draw (27/12/2026, owner: "mostrar ele trabalhando em tempo real"), a few letters each, only what was read:
//   t  the pool's last trades, oldest first, two characters each: b/s (buy, sell; D = a sale by the dev's group) + size (base 36, log of US$)
//   g  the wallets of the dev's group, in the order they came in: how it is linked (d = the dev, e = got ETH, f = funded the dev, s = sibling,
//      w/u = WETH/USDG, t = got the token, q = still being followed), where in the launch window (base 36) and ! when it sold
//   l  the wallets of the site that traded it: the first letters of the address and ! when it still holds
const VIA = { seed: 'd', eth: 'e', funder: 'f', sibling: 's', weth: 'w', usdg: 'u', quote: 'u', token: 't' };
const LOTS = 48, GROUP = 28;
function tape(s, cluster) {
  const v = {}, d = s.dev || {}, dp = s.deep || {};
  if (s.trades && s.trades.rows && s.trades.rows.length) {
    v.t = s.trades.rows.slice().sort((a, b) => a.at - b.at).slice(-LOTS)
      .map(r => (r.kind === 'sell' ? (cluster.has(r.from) ? 'D' : 's') : 'b') + Math.min(35, Math.max(0, Math.round(7 * Math.log10(1 + (r.usd || 0))))).toString(36)).join('');
  }
  const pos = b => (dp.hi > dp.lo && b ? Math.max(0, Math.min(35, Math.floor(36 * (b - dp.lo) / (dp.hi - dp.lo + 1)))).toString(36) : '-');
  const mint = d.mint && d.mint.block;
  const sold = new Set([...(d.sold || []), ...(dp.sold || [])].map(x => x.wallet).filter(Boolean));
  const list = dp.members ? Object.entries(dp.members).map(([a, m]) => [a, VIA[m.via] || 'q', m.via === 'seed' ? mint : m.block])
    : dp.tracked ? Object.entries(dp.tracked).map(([a, x]) => [a, x[2] === 'seed' ? 'd' : x[2] === 'funder' ? 'f' : 'q', x[2] === 'seed' ? mint : x[1]])
      : [...cluster].map(a => [a, 'd', mint]);
  // the dev and whoever sold are never left out of the picture
  const first = list.filter(x => x[1] === 'd' || sold.has(x[0])), rest = list.filter(x => !first.includes(x));
  const g = [...first, ...rest].slice(0, GROUP).map(([a, k, b]) => k + pos(b) + (sold.has(a) || (k === 'd' && a === d.dev && d.devStatus === 'SOLD') ? '!' : '.')).join('');
  if (g) v.g = g;
  if (dp.hi > dp.lo && mint) v.m = pos(mint);
  if (s.lk && s.lk.links && s.lk.links.length) v.l = s.lk.links.slice(0, 16).map(x => String(x.a).slice(2, 10) + (x.h > 0 ? '!' : '.')).join('');
  return Object.keys(v).length ? v : null;
}

module.exports = { kin, HANDED, unproven, erc20Funding, say, links, place, deepScan, groupTransfers, firstMint, step, abort, progress, STAGES, PHASES, live, tape, VETO, UNREAD, tradesAgain, splitSales, pairRow, marketStandard, marketReasons, tradeReasons, soldIn, ethCluster, eat, track };

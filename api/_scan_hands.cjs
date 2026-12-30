'use strict';
// Whose hands a token is in, for the scan queue: the same rules as scripts/radar/hands.py (28/12/2026; the robots of the three networks). Groups that pass the token to one
// another, trade in the same block more often than chance would or got their first money from the same wallet; snipers still inside; the dev with the wallets tied to him; and who
// put the money of the climb. What counts is who receives and sends the token, never who signs. An address is not a person.
const L = require('./_scan_lib.cjs');
const {ENTRY} = require('./_scan_trades.cjs');

const ZERO = '0x' + '0'.repeat(40), DEAD = '0x' + '0'.repeat(36) + 'dead';
const BPS = {robinhood: 10, base: 5, ink: 1}, TIMES = {robinhood: 2, base: 2, ink: 3}, SPAN = {robinhood: 5e6, base: 45000, ink: 50000};
const SNIPE_S = 60, SPRAY = 25, BURST = 3, FAN = 3, CRUMB = 20n;
const REFUSE = {GROUP: 20, DEV_GROUP: 20, SNIPER: 15}, SLICE = 15, SLICE_USD = 20000, OBS = {GROUP: 10, DEV_GROUP: 10, SNIPER: 10}, ALERT = {GROUP: 10, DEV_GROUP: 10, SNIPER: 5}, PAID = 5, SEEN = 2;
const LOOK = 20, WIDE = 60, READ = 10, HALF = 0.5, SOME = 5, RISEN = 35, CLIMB = 2;
const SINCE = {base: 30 * 43200}, SERVICE = 1000, MOST = 500000;      // MOST: transfers of one token, what a function can hold
const CODES = {PAYER: 'ONE_PAYER_HOLDS_SUPPLY', GROUP: 'GROUP_HOLDS_SUPPLY', DEV_GROUP: 'DEV_HOLDS_SUPPLY', SNIPER: 'SNIPER_HOLDS_SUPPLY'};
const pct = (v, s) => Math.round(Number(v * 1000000n / s) / 100) / 100;

function tail(n, mean) {
  if (mean <= 0) return 0;
  let t = Math.exp(-mean), left = 1 - t;
  for (let k = 1; k < n; k++) { t *= mean / k; left -= t; }
  return Math.max(0, left);
}

const add = (m, k, v) => { let s = m.get(k); if (!s) m.set(k, s = new Set()); s.add(v); };
// ev = the blocks where each wallet bought or sold, first = its first one. The other side is a contract. Left out: a contract that hands the token to many wallets at once (the rewards
// of the holders, a multisender: $INKAT), the deliveries of several wallets in one transaction, which only share the deliverer, and who only takes a commission of the buys of others ($PRISM)
function trades(d) {
  const P = d.people, pools = d.pools || new Set(), per = new Map(), crowd = new Map(), rows = [], ev = new Map(), first = new Map(), most = new Map();
  for (const [, , h, x, y, v] of d.T) if (P.has(x) !== P.has(y) && v > (most.get(h) || 0n)) most.set(h, v);
  for (const [b, , h, x, y, v] of d.T) {
    if (v * CRUMB < (most.get(h) || 0n)) continue;
    if (P.has(y) && !P.has(x) && x !== ZERO) {
      if (!per.has(x)) per.set(x, new Map());
      add(per.get(x), h, y); add(crowd, h, y); rows.push([b, h, x, y]);
    } else if (P.has(x) && !P.has(y) && y !== ZERO && y !== DEAD) { add(crowd, h, x); rows.push([b, h, y, x]); }
  }
  const out = new Set([...per].filter(([c, t]) => !pools.has(c) && [...t.values()].filter(v => v.size >= FAN).length >= Math.max(1, 0.2 * t.size)).map(([c]) => c));
  for (const [b, h, c, w] of rows) {
    if (!first.has(w)) first.set(w, b);      // bought for several at the launch, through a contract: each one is still a sniper
    if (out.has(c)) continue;
    if (crowd.get(h).size < FAN) add(ev, w, b);
  }
  return {ev, first};
}

// T = [[block, log, hash, from, to, value (BigInt)]] in order; people = wallets (not contracts) that ever held 0.02% or more
function groups(d, times, paid = {}) {
  const P = d.people, {ev, first} = trades(d), by = new Map();
  for (const [w, bs] of ev) for (const b of bs) add(by, b, w);
  const pair = new Map(), up = new Map(), tie = new Map();
  for (const ws0 of by.values()) {
    if (ws0.size < 2 || ws0.size > 60) continue;
    const ws = [...ws0].sort();
    for (let i = 0; i < ws.length; i++) for (let j = i + 1; j < ws.length; j++) { const k = ws[i] + ws[j]; pair.set(k, (pair.get(k) || 0) + 1); }
  }
  const top = x => { while (up.has(x) && up.get(x) !== x) x = up.get(x); return x; };
  const bind = (a, b, how) => { up.set(top(a), top(b)); add(tie, a + b, how); };
  const many = Math.max(1, ev.size * (ev.size - 1) / 2), near = (s, b) => { let n = 0; for (const x of s) if (Math.abs(x - b) <= d.near) n++; return n; };
  for (const [k, n] of pair) {
    const a = k.slice(0, 42), b = k.slice(42), A = ev.get(a), B = ev.get(b);
    if (n < times || n < 0.4 * Math.min(A.size, B.size) || n < 0.25 * Math.max(A.size, B.size)) continue;      // for both: a robot that trades in every block meets everybody
    let chance = 0;
    for (const x of A) chance += near(B, x);
    if (many * tail(n, BURST * chance / (2 * d.near)) > 0.05) continue;
    bind(a, b, 'together');
  }
  // one transaction of the first minute that takes the token out of the pool for several wallets: one order, not several buyers ($PAWN: five wallets, 32%). A contract that already
  // had it and hands it out is a sale made before the launch, and those are its customers ($BRAIN: 21 wallets)
  const launch = new Map(), bought = new Set(), pools = d.pools || new Set();
  for (const [b, , h, x, y] of d.T) {
    if (b - d.birth > d.near * SNIPE_S / 300) break;
    if (pools.has(x)) bought.add(h);
    if (P.has(y) && !P.has(x)) add(launch, h, y);
  }
  for (const [h, ws] of launch) if (bought.has(h) && ws.size >= FAN && ws.size <= SPRAY) { const [a, ...rest] = [...ws].sort(); for (const c of rest) bind(a, c, 'together'); }
  const sent = new Map(), got = new Map();
  for (const [, , , x, y, v] of d.T) if (P.has(x) && P.has(y) && x !== y && v * 5000n > d.supply) { add(sent, x, y); add(got, y, x); }
  for (const [x, ys] of sent) if (ys.size <= SPRAY) for (const y of ys) if (got.get(y).size <= SPRAY) bind(x, y, 'token');
  const fed = new Map();
  for (const [w, f] of Object.entries(paid)) if (f && P.has(w)) add(fed, f, w);
  for (const [f, ws] of fed) { const [a, ...rest] = [...new Set([...ws, ...(P.has(f) ? [f] : [])])]; for (const c of rest) bind(a, c, 'payer'); }
  const g = new Map(), how = new Map();
  for (const [k, h] of tie) { const a = k.slice(0, 42), r = top(a); add(g, r, a); add(g, r, k.slice(42)); for (const q of h) add(how, r, q); }
  return {list: [...g].filter(([, v]) => v.size >= 2).map(([r, v]) => [v, [...how.get(r)].sort()]), first};
}

// the wallets of an item, for the map of the rejected tokens: not part of what is compared or told (non-enumerable)
const mark = (x, W, by) => Object.defineProperty(x, 'ws', {value: {W: [...W], by}});
function facts(d, W) {
  let now = 0n, most = 0n;
  for (const [, , , x, y, v] of d.T) {
    if (W.has(y) && !W.has(x)) now += v;
    if (W.has(x) && !W.has(y)) now -= v;
    if (now > most) most = now;
  }
  const holds = [...W].filter(a => (d.bal.get(a) || 0n) * 10000n >= d.supply).length;
  return {n: holds || W.size, now: pct(now, d.supply), peak: pct(most, d.supply)};
}

const median = a => a.sort((x, y) => x - y)[a.length >> 1];
// the climb to the top: {up: {wallet: share of its money}, times}. '?' = nobody could be told
function rise(d) {
  const S = d.S || [], who = new Map(), amt = new Map(), none = {up: new Map(), times: null}, abs = v => (v < 0n ? -v : v);
  if (S.length < 20) return none;
  for (const [, , h, x, y, v] of d.T) { add(amt, h, v); if (d.people.has(y) && !d.people.has(x) && x !== ZERO) add(who, h, y); }
  let side = 0;
  for (const [, , h, a, b] of S) { const m = amt.get(h); if (m) side += m.has(abs(a)) - m.has(abs(b)); }
  const tok0 = side > 0, px = S.map(x => { const r = Number(x[5]) / 2 ** 96; return r ? tok0 ? r * r : 1 / (r * r) : 0; });
  const med = px.map((_, i) => { const w = px.slice(Math.max(0, i - 1), i + 2); return w.length === 2 ? (w[0] + w[1]) / 2 : median(w); });
  let hi = 0, lo = 0;
  med.forEach((v, i) => { if (v > med[hi]) hi = i; });
  for (let i = 0; i <= hi; i++) if (med[i] < med[lo]) lo = i;
  if (hi - lo < 5 || !med[lo]) return none;
  const money = new Map();
  let all = 0;
  for (const [, , h, a, b] of S.slice(lo, hi + 1)) {
    const [t, q] = tok0 ? [a, b] : [b, a];
    if (!(t > 0n && q < 0n)) continue;                  // v4 speaks for the swapper: + = received
    const ws = who.has(h) ? [...who.get(h)] : ['?'], part = Number(abs(q)) / ws.length;
    for (const w of ws) money.set(w, (money.get(w) || 0) + part);
    all += Number(abs(q));
  }
  return {up: new Map([...money].map(([w, v]) => [w, v / (all || 1)])), times: Math.round(med[hi] / med[lo] * 10) / 10};
}

// the wallets with most of it now, from 0.1% of the supply on
const largest = (d, n) => [...d.bal].filter(([a, v]) => d.people.has(a) && v * 1000n >= d.supply).sort((a, b) => (b[1] > a[1] ? 1 : b[1] < a[1] ? -1 : 0)).map(x => x[0]).slice(0, n);
const most = m => [...m.values()].reduce((a, s) => Math.max(a, s.size), 0);
const byPayer = (list, paid) => { const m = new Map(); for (const a of list) if (paid[a]) add(m, paid[a], a); return m; };

// `value` = what the whole token is worth, in US$: a slice worth more than SLICE_USD refuses it sooner (owner, 29/12/2026)
function judge(chain, d, dev0 = [], paid = {}, value = 0) {
  const P = d.people, dev = new Set([...dev0].filter(a => P.has(a))), {list, first: start} = groups(d, TIMES[chain], paid), items = [], inside = new Set();
  for (const [g, how] of list) {
    const f = {k: 'GROUP', ...facts(d, g), how}, fed = most(byPayer(g, paid));
    if (fed >= 3) f.fed = fed;
    g.forEach(a => inside.add(a));
    if ([...g].some(a => dev.has(a))) f.dev = 1;
    mark(f, g, fed >= 3 ? [...byPayer(g, paid)].sort((a, b) => b[1].size - a[1].size)[0][0] : null);
    if (f.peak >= 2) items.push(f);
  }
  for (const w of P) {
    const first = start.has(w) ? start.get(w) - d.birth : Infinity;
    if (first > SNIPE_S * BPS[chain] || dev.has(w) || inside.has(w)) continue;
    const f = facts(d, new Set([w]));
    if (f.peak >= 2) items.push(mark({k: 'SNIPER', ...f}, [w]));
  }
  if (dev.size) items.push(mark({k: 'DEV_GROUP', ...facts(d, dev)}, dev));
  const {up, times} = rise(d);
  for (const [g, how] of [...list, [dev, null], ...[...up.keys()].filter(w => w !== '?' && !inside.has(w) && !dev.has(w)).map(w => [new Set([w]), null])]) {
    const share = Math.round([...g].reduce((a, w) => a + (up.get(w) || 0), 0) * 1000) / 10;
    if (share >= RISEN && times >= CLIMB) items.push({k: 'RISE', ...facts(d, g), ...(how ? {how} : {}), ...([...g].some(a => dev.has(a)) ? {dev: 1} : {}), rise: share, up: times});
  }
  const top = largest(d, LOOK).filter(a => a in paid), [f, ws] = [...byPayer(top, paid)].sort((a, b) => b[1].size - a[1].size)[0] || [];
  if (f && ws.size >= 3) { const all = new Set(Object.keys(paid).filter(a => paid[a] === f && P.has(a))); items.push(mark({k: 'PAYER', ...facts(d, all), n: ws.size, of: top.length, how: ['payer']}, all, f)); }
  if (value) for (const x of items) x.usd = Math.floor(x.now * value / 100);
  return items.sort((a, b) => b.now - a.now);
}

// {lv: 'refuse' | 'alert' | null, it, codes, obs}: a common suspicion says nothing; obs = it passes, and stays under observation (hands.heavy)
const limit = x => (x.k !== 'SNIPER' && x.usd > SLICE_USD ? SLICE : REFUSE[x.k]);
function verdict(items) {
  const fits = (x, ruler) => (x.k === 'PAYER' ? x.of >= READ && x.n >= (ruler === REFUSE ? HALF * x.of : SOME) : x.k === 'RISE' ? ruler === ALERT && x.now >= SEEN
    : x.now >= (ruler === ALERT && x.fed ? PAID : ruler === REFUSE ? limit(x) : ruler[x.k]));
  for (const [lv, ruler] of [['refuse', REFUSE], ['alert', ALERT]]) {
    const hit = items.filter(x => fits(x, ruler)).sort((a, b) => (a.k === 'RISE') - (b.k === 'RISE')).slice(0, 3);
    if (hit.length) return {lv, ...(lv === 'alert' && items.some(x => x.now >= (OBS[x.k] || 101)) ? {obs: 1} : {}), it: hit.map(({fed, usd, ...x}) => x), codes: lv === 'refuse' ? [...new Set(hit.map(x => CODES[x.k]))].sort() : []};
  }
  return {lv: null, it: [], codes: []};
}

// a transfer as it is kept: the same address and the same transaction come many times, and are held once
const slimmer = () => {
  const seen = new Map(), same = s => { const k = seen.get(s); if (k) return k; seen.set(s, s); return s; };
  return x => (x.topics.length === 3 && x.data && x.data !== '0x' ? [parseInt(x.blockNumber, 16), parseInt(x.logIndex, 16), same(x.transactionHash), same(L.unpad(x.topics[1])), same(L.unpad(x.topics[2])), BigInt(x.data)] : null);
};

function world(chain, logs, birth) {
  const slim = slimmer(), T = logs.map(x => (Array.isArray(x) ? x : slim(x))).filter(Boolean).sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  const bal = new Map(), most = new Map();
  for (const [, , , a, b, v] of T) {
    bal.set(a, (bal.get(a) || 0n) - v);
    const n = (bal.get(b) || 0n) + v;
    bal.set(b, n);
    if (n > (most.get(b) || 0n)) most.set(b, n);
  }
  let supply = 0n;
  for (const [a, v] of bal) if (v > 0n && a !== ZERO && a !== DEAD) supply += v;
  supply = supply || 1n;
  return {T, bal, supply, birth, near: 300 * BPS[chain], big: [...most].filter(([a, v]) => v * 5000n >= supply && a !== ZERO && a !== DEAD).map(([a]) => a), people: new Set()};
}

// Who gave each wallet its first money, kept in `memo` ({pay: {wallet: payer, 0 = a service, a bridge or nobody that can be told, '' = there long before the token}, half: {wallet: [lo, hi]}}), so a scan cut in the
// middle goes on from there. By halves on the nodes that keep the old state. On Base only the 30 days before the first token are searched. Returns how many are still to read.
async function payers(wallets, head, first, deadline, memo) {
  const pay = memo.pay || (memo.pay = {}), half = memo.half || (memo.half = {}), back = SINCE[L.CHAIN], hex = L.hex, urls = L.NET.state, slow = L.CHAIN === 'base';
  const ask = async list => {
    const r = await L.batch(list.flatMap(([a, b]) => [['eth_getTransactionCount', [a, hex(b)]], ['eth_getBalance', [a, hex(b)]]]), {size: 48, workers: slow ? 1 : 6, timeout: 9000, tries: 3, urls});
    return list.map((_, i) => (r[2 * i] == null || r[2 * i + 1] == null ? null : BigInt(r[2 * i]) > 0n || BigInt(r[2 * i + 1]) > 0n));
  };
  const todo = () => wallets.filter(a => !(a in pay)), fresh = todo().filter(a => !half[a]);
  if (fresh.length) {
    const hi = a => (back ? first.get(a) || head : head), lo = a => (back ? Math.max(0, hi(a) - back) : 0);
    const now = await ask(fresh.map(a => [a, hi(a)])), was = back ? await ask(fresh.map(a => [a, lo(a)])) : fresh.map(() => false);
    fresh.forEach((a, i) => { if (now[i] == null || was[i] == null) return; if (was[i] || !now[i]) pay[a] = was[i] ? '' : 0; else half[a] = [lo(a), hi(a)]; });      // there long before, or without a cent of its own
  }
  for (;;) {
    const act = todo().filter(a => half[a] && half[a][1] - half[a][0] > 1);
    if (!act.length || deadline.over(7000)) break;
    const cuts = act.map(a => { const [lo, hi] = half[a], n = slow ? 4 : 12; return [...new Set(Array.from({length: n - 1}, (_, i) => lo + Math.floor((hi - lo) * (i + 1) / n)))].filter(b => b > lo && b < hi); });
    const got = await ask(act.flatMap((a, i) => cuts[i].map(b => [a, b])));
    let k = 0, moved = 0;
    act.forEach((a, i) => {
      const said = cuts[i].map(() => got[k++]), at = said.findIndex(v => v !== false);      // the first cut where it had something, or one nobody answered for
      if (at) { half[a][0] = cuts[i][(at < 0 ? said.length : at) - 1]; moved = 1; }
      if (at >= 0 && said[at]) { half[a][1] = cuts[i][at]; moved = 1; }
    });
    if (!moved) break;
  }
  const born = todo().filter(a => half[a] && half[a][1] - half[a][0] === 1);
  if (born.length && !deadline.over(5000)) {
    const nums = [...new Set(born.map(a => half[a][1]))], got = await L.batch(nums.map(n => ['eth_getBlockByNumber', [hex(n), true]]), {size: 4, workers: 4}), B = new Map(got.map((b, i) => [nums[i], b])), lc = x => String(x || '').toLowerCase(), by = {};
    for (const a of born) {
      const b = B.get(half[a][1]);
      if (!b) continue;
      const tx = b.transactions || [], t = tx.find(x => lc(x.to) === a && BigInt(x.value) > 0n) || tx.find(x => !ENTRY.has(lc(x.to)) && lc(x.to) !== a && lc(x.input).includes(a.slice(2)));
      by[a] = t && lc(t.from) !== a ? lc(t.from) : 0;
    }
    const who = [...new Set(Object.values(by).filter(Boolean))], n = who.length ? await L.batch(who.map(f => ['eth_getTransactionCount', [f, 'latest']])) : [];
    for (const [a, f] of Object.entries(by)) { const k = f ? n[who.indexOf(f)] : 0; if (k != null) { pay[a] = f && Number(k) < SERVICE ? f : 0; delete half[a]; } }
  }
  return todo().length;
}

const signed = h => BigInt.asIntN(256, BigInt('0x' + h));
async function read(token, birth, head, dev, deadline, memo, pool, value) {
  const chain = L.CHAIN, logs = await L.logs(birth, head, [L.T.TRANSFER], {address: token, span: SPAN[chain], deadline, workers: 3, memo, most: MOST, slim: slimmer()});
  const d = world(chain, logs, birth), code = await L.batch(d.big.map(a => ['eth_getCode', [a, 'latest']]), {workers: 4});
  d.pools = new Set([L.A.POOL_MANAGER, pool]);
  if (code.some(c => c == null)) throw new L.Incomplete('hands: what some addresses are was not read');
  d.big.forEach((a, i) => { if (code[i] === '0x' || String(code[i]).startsWith('0xef0100')) d.people.add(a); });
  // who paid the largest holders: many of them with the same payer, and the search goes further down
  const first = new Map();
  for (const [b, , , , y] of d.T) if (!first.has(y)) first.set(y, b);
  let left = 0;
  for (const n of [LOOK, WIDE]) {
    const some = largest(d, n);
    if (deadline.over(9000)) { left = left || some.filter(a => !(a in (memo.pay || {}))).length; break; }
    left = await payers(some, head, first, deadline, memo);
    if (left || most(byPayer(some, memo.pay)) < 3) break;
  }
  if (left && (memo.payTry = (memo.payTry || 0) + 1) < 3) throw Object.assign(new L.Incomplete('hands: who paid the largest holders was not read'), {soft: true});
  // the trades of the pool, to see who made the price rise: only when there is time for them
  if (pool && pool.length === 66 && !L.NET.old && !deadline.over(20000)) {
    const spare = {left: () => deadline.left() - 12000, over: (m = 0) => deadline.over(m + 12000)};
    const S = await L.logs(birth, head, [L.T.SWAP_V4, pool], {address: L.A.POOL_MANAGER, span: SPAN[chain], deadline: spare, workers: 3, most: MOST, slim: x => [parseInt(x.blockNumber, 16), parseInt(x.logIndex, 16), x.transactionHash, signed(x.data.slice(2, 66)), signed(x.data.slice(66, 130)), BigInt('0x' + x.data.slice(130, 194))]}).catch(() => []);
    d.S = S.sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  }
  const items = judge(chain, d, dev, memo.pay || {}, value), v = verdict(items);
  return {...v, ...(v.lv === 'refuse' ? {wl: behind(d, items, v)} : {}), ...(left ? {nopay: left} : {})};
}

// the wallets behind a refusal: [address, role (g group, d of the dev, p paid the others), % of the supply now], the ones with most of it first
function behind(d, items, v) {
  const M = new Map(), of = a => pct(d.bal.get(a) || 0n, d.supply);
  for (const x of items) if (x.ws && x.k !== 'RISE' && v.codes.includes(CODES[x.k]) && v.it.some(y => y.k === x.k && y.now === x.now)) {
    for (const a of x.ws.W) M.has(a) || M.set(a, [a, x.k === 'DEV_GROUP' ? 'd' : 'g', of(a)]);
    x.ws.by && M.set(x.ws.by, [x.ws.by, 'p', of(x.ws.by)]);
  }
  return [...M.values()].sort((a, b) => (b[1] === 'p') - (a[1] === 'p') || b[2] - a[2]).slice(0, 40);
}

module.exports = {behind, read, world, judge, verdict, groups, payers, rise, tail, REFUSE, ALERT, SLICE, SLICE_USD, OBS};

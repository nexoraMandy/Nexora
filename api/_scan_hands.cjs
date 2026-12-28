'use strict';
// Whose hands a token is in, for the scan queue: the same rules as scripts/radar/hands.py (28/12/2026; the robots of the three networks), without who paid each wallet
// (the robot reads that later). Groups that pass the token to one another or trade in the same block more often than chance would, snipers still inside, and the dev with
// the wallets tied to him. What counts is who receives and sends the token, never who signs. An address is not a person.
const L = require('./_scan_lib.cjs');

const ZERO = '0x' + '0'.repeat(40), DEAD = '0x' + '0'.repeat(36) + 'dead';
const BPS = {robinhood: 10, base: 5, ink: 1}, TIMES = {robinhood: 2, base: 2, ink: 3}, SPAN = {robinhood: 5e6, base: 45000, ink: 9000};
const SNIPE_S = 60, SPRAY = 25, BURST = 3, FAN = 3, CRUMB = 20n;
const REFUSE = {GROUP: 20, DEV_GROUP: 20, SNIPER: 15}, ALERT = {GROUP: 10, DEV_GROUP: 10, SNIPER: 5};
const CODES = {GROUP: 'GROUP_HOLDS_SUPPLY', DEV_GROUP: 'DEV_HOLDS_SUPPLY', SNIPER: 'SNIPER_HOLDS_SUPPLY'};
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
function groups(d, times) {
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
  const g = new Map(), how = new Map();
  for (const [k, h] of tie) { const a = k.slice(0, 42), r = top(a); add(g, r, a); add(g, r, k.slice(42)); for (const q of h) add(how, r, q); }
  return {list: [...g].filter(([, v]) => v.size >= 2).map(([r, v]) => [v, [...how.get(r)].sort()]), first};
}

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

function judge(chain, d, dev0 = []) {
  const P = d.people, dev = new Set([...dev0].filter(a => P.has(a))), {list, first: start} = groups(d, TIMES[chain]), items = [], inside = new Set();
  for (const [g, how] of list) {
    const f = {k: 'GROUP', ...facts(d, g), how};
    g.forEach(a => inside.add(a));
    if ([...g].some(a => dev.has(a))) f.dev = 1;
    if (f.peak >= 2) items.push(f);
  }
  for (const w of P) {
    const first = start.has(w) ? start.get(w) - d.birth : Infinity;
    if (first > SNIPE_S * BPS[chain] || dev.has(w) || inside.has(w)) continue;
    const f = facts(d, new Set([w]));
    if (f.peak >= 2) items.push({k: 'SNIPER', ...f});
  }
  if (dev.size) items.push({k: 'DEV_GROUP', ...facts(d, dev)});
  return items.sort((a, b) => b.now - a.now);
}

// {lv: 'refuse' | 'alert' | null, it, codes}: a common suspicion says nothing
function verdict(items) {
  for (const [lv, ruler] of [['refuse', REFUSE], ['alert', ALERT]]) {
    const hit = items.filter(x => x.now >= ruler[x.k]).slice(0, 3);
    if (hit.length) return {lv, it: hit, codes: lv === 'refuse' ? [...new Set(hit.map(x => CODES[x.k]))].sort() : []};
  }
  return {lv: null, it: [], codes: []};
}

function world(chain, logs, birth, codeOf) {
  const T = logs.filter(x => x.topics.length === 3 && x.data && x.data !== '0x')
    .map(x => [parseInt(x.blockNumber, 16), parseInt(x.logIndex, 16), x.transactionHash, L.unpad(x.topics[1]), L.unpad(x.topics[2]), BigInt(x.data)]).sort((a, b) => a[0] - b[0] || a[1] - b[1]);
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

async function read(token, birth, head, dev, deadline, memo, pool) {
  const chain = L.CHAIN, logs = await L.logs(birth, head, [L.T.TRANSFER], {address: token, span: SPAN[chain], deadline, workers: 3, memo});
  const d = world(chain, logs, birth), code = await L.batch(d.big.map(a => ['eth_getCode', [a, 'latest']]), {workers: 4});
  d.pools = new Set([L.A.POOL_MANAGER, pool]);
  if (code.some(c => c == null)) throw new L.Incomplete('hands: what some addresses are was not read');
  d.big.forEach((a, i) => { if (code[i] === '0x' || String(code[i]).startsWith('0xef0100')) d.people.add(a); });
  return verdict(judge(chain, d, dev));
}

module.exports = {read, world, judge, verdict, groups, tail, REFUSE, ALERT};

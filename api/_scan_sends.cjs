'use strict';
// The ETH moves of a few wallets in the launch window, without reading its ~140 000 blocks (22/12/2026, owner: "Sim").
// The Robinhood nodes have no "transaction by sender and nonce", but two public ones keep old state: the nonce of a wallet goes
// up with everything it signs, and with the same nonce its balance can only go up. So (nonce, balance) is equal at the two ends of
// a range only when the wallet neither sent nor received ETH there: halving the ranges that differ gives the exact blocks, and
// only those are read. Same rows as the full read of the window (deepScan in _scan_token.cjs), which stays as the plan B.
const L = require('./_scan_lib.cjs');
const DATA = require('./_scan_data.json');

const D = DATA.deep;
const lc = a => String(a || '').toLowerCase();
const nodes = () => L.NET.state;                          // of the chain being read
const two = () => nodes().slice(0, 2);
const MAX_MOVES = 2500;                                  // one wallet that moved more than this in 4 hours: read the blocks instead
const MAX_WALLETS = 800;
const GROUP = 12;                                        // wallets read together (what was read is saved after each group)

class TooMany extends Error {}                           // not worth it, or the nodes do not agree: the caller reads every block

// [nonce, balance or null] of each [address, block, withBalance].
async function states(list, urls = nodes()) {
  const calls = [];
  for (const [a, b, bal] of list) {
    calls.push(['eth_getTransactionCount', [a, L.hex(b)]]);
    if (bal) calls.push(['eth_getBalance', [a, L.hex(b)]]);
  }
  const res = await L.batch(calls, { size: 50, workers: 6, timeout: 12000, urls });
  if (res.some(r => r == null)) throw new L.Incomplete('old state unread');
  let k = 0;
  return list.map(([, , bal]) => [L.int(res[k++]), bal ? L.big(res[k++]) : null]);
}

// Last block, on a grid of `span` blocks, where the token did not exist yet (no code): its first mint is after it. Null when
// the nodes do not answer or do not agree. One small batch instead of reading every log window since block 0.
async function before(token, head, span) {
  const at = [];
  for (let b = span; b < head; b += span) at.push(b);
  if (!at.length) return 0;
  const calls = at.map(b => ['eth_getCode', [token, L.hex(b)]]);
  const got = await Promise.all(two().map(u => L.batch(calls, { workers: 1, tries: 2, timeout: 8000, urls: [u] })));
  const has = got.map(r => r.map(c => (c == null ? null : c.length > 2)));
  if (has.some(r => r.some(v => v == null)) || (has[1] && has[0].some((v, i) => v !== has[1][i]))) return null;
  const n = has[0].indexOf(true), none = n < 0 ? at.length : n;
  if (has[0].slice(none).some(v => !v)) return null;     // code that came and went: read everything
  return none ? at[none - 1] : 0;
}
const same = (x, y) => x[0] === y[0] && x[1] === y[1];

// Blocks in [lo, hi] where each wallet moved: {address: {blocks, sent}}. wants = [[address, withBalance]].
async function moves(wants, lo, hi) {
  const edges = wants.flatMap(([a, bal]) => [[a, Math.max(0, lo - 1), bal], [a, hi, bal]]);
  const both = await Promise.all(two().map(u => states(edges, [u])));
  if (both.length > 1 && both[0].some((s, k) => !same(s, both[1][k]))) throw new TooMany('the two nodes disagree');
  const out = {};
  let open = [];
  wants.forEach(([a, bal], k) => {
    const s0 = both[0][2 * k], s1 = both[0][2 * k + 1];
    out[a] = { blocks: [], sent: s1[0] - s0[0] };
    if (out[a].sent > MAX_MOVES) throw new TooMany('too many transactions: ' + a + ' ' + out[a].sent);
    if (!same(s0, s1)) open.push([a, bal, Math.max(0, lo - 1), s0, hi, s1]);
  });
  while (open.length) {
    const parts = open.length > 60 ? 3 : 8, ask = [], next = [];
    const cuts = open.map(([a, bal, b0, , b1]) => {
      const c = [];
      for (let i = 1; i < parts; i++) { const b = b0 + Math.floor((b1 - b0) * i / parts); if (b > b0 && b < b1 && b !== c[c.length - 1]) c.push(b); }
      c.forEach(b => ask.push([a, b, bal]));
      return c;
    });
    const got = ask.length ? await states(ask) : [];
    let k = 0;
    open.forEach(([a, bal, b0, s0, b1, s1], i) => {
      const pts = [[b0, s0], ...cuts[i].map(b => [b, got[k++]]), [b1, s1]];
      for (let j = 1; j < pts.length; j++) {
        const [p, sp] = pts[j - 1], [q, sq] = pts[j];
        if (sq[0] < sp[0]) throw new TooMany('the state goes backwards');
        if (same(sp, sq)) continue;
        if (q - p === 1) out[a].blocks.push(q); else next.push([a, bal, p, sp, q, sq]);
      }
      if (out[a].blocks.length > MAX_MOVES * 2) throw new TooMany('too many moves');
    });
    open = next;
  }
  return out;
}

// Money that travels inside a contract (27/12/2026; the same rules as scripts/radar/inside_pay.py, where the case that asked for it is told).
// The addresses written in the data of a call, also inside a call that carries another one.
function named(data) {
  const d = String(data || '').slice(2).toLowerCase(), out = new Set(), zero = '0'.repeat(24);
  for (const first of [8, 16]) for (let i = first; i + 64 <= d.length; i += 64) {
    const w = d.slice(i, i + 64);
    if (w.startsWith(zero) && !/^0{8}/.test(w.slice(24)) && !w.endsWith('00000000')) out.add('0x' + w.slice(24));
  }
  return [...out];
}
const TRANSFER = '0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef', CRUMB = 100n, NAMES = 60;
// Rows of the ETH these transactions gave to addresses that are only in their data: those whose balance went up in that very block. A fee is
// not a payment: with a trade only a new and empty wallet counts, and without one not a crumb (1/100) beside what the wallet already had.
async function paid(list, only) {
  const look = [];
  for (const [n, i, tx] of list) {
    const v = L.big(tx.value || '0x0'), f = lc(tx.from), t = lc(tx.to);
    if (v < BigInt(D.DUST_WEI) || String(tx.input || '').length < 74) continue;
    const names = named(tx.input).filter(a => a !== f && a !== t);
    if (names.length && names.length <= NAMES && (!only || names.includes(only))) look.push({ n, i, tx, v, f, names });
  }
  if (!look.length) return [];
  const rc = await L.batch(look.map(x => ['eth_getTransactionReceipt', [x.tx.hash]]), { size: 25, workers: 4, timeout: 12000 });
  if (rc.some(r => r == null)) throw new L.Incomplete('receipt missing');
  const st = await states(look.flatMap(x => x.names.flatMap(a => [[a, x.n - 1, true], [a, x.n, true]]))), out = [];
  let k = 0;
  look.forEach((x, j) => {
    const trade = (rc[j].logs || []).some(g => g.topics && g.topics[0] === TRANSFER), got = [];
    x.names.forEach((a, m) => { const [n0, had] = st[k], up = st[k + 1][1] - had, dust = BigInt(D.DUST_WEI), fee = trade ? n0 > 0 || had >= dust : up * CRUMB < had && a !== only; k += 2; if (up >= dust && !fee) got.push([x.n, x.f, a, '0x' + (up < x.v ? up : x.v).toString(16), x.i + (m + 1) / 1000]); });
    if (!only || got.some(g => g[2] === only)) out.push(...got);
  });
  return out;
}

// Base: the block where the code of a contract appeared; 'old' = it was already there in the oldest state the public nodes keep.
async function born(address) {
  const at = async bs => {
    const r = await L.batch(bs.map(b => ['eth_getCode', [address, L.hex(b)]]), { size: 10, workers: 1, tries: 4, urls: nodes() });
    if (r.some(x => x == null)) throw new L.Incomplete('old state unread');
    return r.map(x => x.length > 2);
  };
  let hi = await L.head(), lo = L.oldest();
  const [was, is] = await at([lo, hi]);
  if (was) return 'old';
  if (!is) return null;
  while (hi - lo > 1) {
    const cut = [...new Set(Array.from({ length: 9 }, (_, i) => lo + Math.floor((hi - lo) * (i + 1) / 10)))].filter(b => b > lo && b < hi);
    const got = await at(cut), i = got.indexOf(true);
    if (i < 0) lo = cut[cut.length - 1]; else { hi = cut[i]; if (i) lo = cut[i - 1]; }
  }
  return hi;
}

// The row of the first ETH this wallet ever got, when it came by a plain transfer in the FUNDER_DAYS before the window (null = older, or
// it came through a contract).
const FUNDER_DAYS = 4;
async function funder(a, lo, hi) {
  let b0 = Math.max(L.oldest(), hi - Math.round(FUNDER_DAYS * 86400 / L.NET.sec)), b1 = hi;
  const [[n0, v0], [n1, v1]] = await states([[a, b0, true], [a, b1, true]]);
  if (n0 || v0 > 0n || (!n1 && !v1)) return null;
  while (b1 - b0 > 1) {
    const cut = []; for (let i = 1; i < 8; i++) { const b = b0 + Math.floor((b1 - b0) * i / 8); if (b > b0 && b < b1 && b !== cut[cut.length - 1]) cut.push(b); }
    const st = await states(cut.map(b => [a, b, true])), at = st.findIndex(([n, v]) => n > 0 || v > 0n);
    if (at < 0) b0 = cut[cut.length - 1]; else { b1 = cut[at]; if (at) b0 = cut[at - 1]; }
  }
  if (b1 >= lo) return null;                                 // inside the window: already read there
  const [bl] = await L.batch([['eth_getBlockByNumber', [L.hex(b1), true]]], { workers: 1 });
  if (!bl) throw new L.Incomplete('block missing');
  const i = (bl.transactions || []).findIndex(tx => lc(tx.to) === a && L.big(tx.value || '0x0') >= BigInt(D.DUST_WEI));
  return i < 0 ? null : [b1, lc(bl.transactions[i].from), a, bl.transactions[i].value, i];
}

// The hand behind the payer (29/12/2026, $SKRIMP on Ink). One wallet gave 0.09 ETH to a new one; within a minute the new one split it between the dev and two
// others, and these two sent theirs to the dev: "three payers", all of the same money. Only the first step was followed, so nobody saw that the wallet behind them
// had bought the token and was selling it. A wallet made only to pass money on is a pipe: empty a few days before, and with next to nothing signed before it paid.
// Whoever filled it (half of its money or more: a drop sent to a wallet proves nothing) counts as the one that paid the dev, with the same limits: never a contract
// nor a service. Up to PIPES pipes in a row. payers = [[wallet, block where it paid]]; gives [{a, from, block, eth, rows}], rows = what `a` sent in the window.
const FEW = 5, PIPES = 6;      // it was 3: the money of a pool that was emptied went through four new wallets before it launched $CORHEALTH (30/12/2026)
async function filled(payers, lo, hi, { kinds, nonces, infra }) {
  const out = [], seen = new Set(payers.map(p => p[0])), todo = payers.map(([f, b]) => [f, b, 1]), dust = BigInt(D.DUST_WEI);
  while (todo.length) {
    const [f, b, deep] = todo.shift(), from = Math.max(1, L.oldest(), b - Math.round(FUNDER_DAYS * 86400 / L.NET.sec));
    const [[n0, had], [n1]] = await states([[f, from, true], [f, b - 1, true]]);
    if (n0 || had >= dust || n1 > FEW) continue;             // a wallet with a life of its own
    const by = new Map();
    let all = 0n;
    for (const r of await rowsOf([[f, true]], from, b)) if (r[2] === f && r[1] !== f) { const x = by.get(r[1]) || [r[0], 0n], v = L.big(r[3]); by.set(r[1], [Math.min(x[0], r[0]), x[1] + v]); all += v; }
    const cand = [...by.keys()].filter(a => !seen.has(a) && !infra.has(a) && !L.BURN.has(a) && by.get(a)[1] * 2n >= all);
    const k = await kinds(cand), eoas = cand.filter(a => k[a] === 'eoa'), n = eoas.length ? await nonces(eoas) : {};
    for (const a of eoas) {
      if ((n[a] || 0) >= D.SERVICE_NONCE) continue;
      const rows = (await rowsOf([[a, false]], lo, hi)).filter(r => r[1] === a);
      if (new Set(rows.map(r => r[2])).size > D.SERVICE_FANOUT) continue;
      seen.add(a);
      out.push({ a, from: f, block: by.get(a)[0], eth: Number(by.get(a)[1] / 10n ** 12n) / 1e6, rows });
      if (deep < PIPES) todo.push([a, by.get(a)[0], deep + 1]);
    }
  }
  return out;
}

// Rows [block, from, to, value, place] of the ETH sent by the wallets, and received by those asked with the balance.
async function rowsOf(wants, lo, hi) {
  const mv = await moves(wants, lo, hi);
  const nums = [...new Set(Object.values(mv).flatMap(m => m.blocks))].sort((a, b) => a - b);
  const res = await L.batch(nums.map(n => ['eth_getBlockByNumber', [L.hex(n), true]]), { size: 25, workers: 6, timeout: 12000 });
  if (res.some(b => b == null)) throw new L.Incomplete('blocks missing');
  const blocks = new Map(nums.map((n, i) => [n, res[i].transactions || []]));
  const rows = [], from = new Set(wants.map(w => w[0])), into = new Set(wants.filter(w => w[1]).map(w => w[0]));
  for (const [a] of wants) {
    // Every transaction the nonce counts must be in the blocks found (an EIP-7702 authorization counts too, without being one).
    let seen = 0, auth = false;
    for (const n of mv[a].blocks) for (const tx of blocks.get(n)) { if (lc(tx.from) === a) seen++; if (tx.type === '0x4') auth = true; }
    if (seen > mv[a].sent || (seen < mv[a].sent && !auth)) throw new TooMany('transactions missing');
  }
  const theirs = [], todev = [], dev = [...into][0];                   // only the dev is asked with the balance
  for (const n of nums) blocks.get(n).forEach((tx, i) => {
    const f = lc(tx.from), t = lc(tx.to), v = tx.value || '0x0';
    if (t && (from.has(f) || into.has(t)) && L.big(v) >= BigInt(D.DUST_WEI)) rows.push([n, f, t, v, i]);
    if (from.has(f)) theirs.push([n, i, tx]); else if (dev && lc(tx.input).includes(dev.slice(2))) todev.push([n, i, tx]);
  });
  rows.push(...await paid(theirs), ...(todev.length ? await paid(todev, dev) : []));
  return rows;
}

// The rows the ETH graph needs: seeds, the wallets they paid (2 hops) and the wallets that paid the dev. Resumable: false = out of time.
async function scan(dp, ctx, { seeds, kinds, nonces }) {
  const q = dp.fast || (dp.fast = { step: 0, todo: dp.devOnly ? [[dp.dev, true]] : [...new Set([dp.dev, ...seeds])].map(a => [a, a === dp.dev]), done: [], rows: [], tries: 0 });
  const infra = new Set(dp.infra), of = dp.hi - dp.lo + 1;
  for (;;) {
    while (q.todo.length) {
      if (ctx.deadline.over(15000)) return false;
      if (++q.tries > 4) throw new TooMany('no progress');
      if (ctx.save) ctx.save();
      const part = q.todo.slice(0, q.step ? GROUP : 4);
      q.rows.push(...await rowsOf(part, dp.lo, dp.hi));
      q.done.push(...part.map(w => w[0]));
      q.todo = q.todo.slice(part.length);
      q.tries = 0;
      dp.scanned = Math.round(of * Math.min(0.97, (q.step + q.done.length / (q.done.length + q.todo.length)) / 3));
      if (ctx.save) ctx.save();
    }
    if (dp.devOnly || q.step >= D.ETH_HOPS) break;
    // Who comes next: paid by a seed (or by a side wallet that is not a service), and whoever paid the dev.
    const done = new Set(q.done), next = new Set(), out = {};
    for (const [, f, t] of q.rows) (out[f] || (out[f] = new Set())).add(t);
    for (const [, f, t] of q.rows) {
      const paid = done.has(f) && !(q.funders || []).includes(f) && (seeds.includes(f) || out[f].size <= D.SERVICE_FANOUT) ? t : null;
      for (const a of [paid, q.step === 0 && t === dp.dev && !seeds.includes(f) ? f : null]) if (a && !done.has(a) && !infra.has(a) && !L.BURN.has(a)) next.add(a);
    }
    if (next.size > MAX_WALLETS) throw new TooMany('too many wallets');
    if (ctx.deadline.over(15000)) return false;
    const k = await kinds([...next]), eoas = [...next].filter(a => k[a] === 'eoa');
    const n = eoas.length ? await nonces(eoas) : {};
    if (q.step === 0) {
      const paid = new Set(q.rows.filter(r => seeds.includes(r[1])).map(r => r[2]));
      q.funders = eoas.filter(a => !paid.has(a));
    }
    q.todo = eoas.filter(a => (n[a] || 0) < D.SERVICE_NONCE).map(a => [a, false]);
    q.step++;
  }
  // Base, Ink: the first ETH of the dev can be a few days older than the window (base_tokens.py looks 4 days back)
  if (L.NET.lists && !dp.devOnly && !q.first) {
    if (ctx.deadline.over(15000)) return false;
    const f = await funder(dp.dev, dp.lo, dp.hi);
    if (f && !infra.has(f[1]) && !q.done.includes(f[1])) {
      const k = await kinds([f[1]]), n = k[f[1]] === 'eoa' ? await nonces([f[1]]) : {};
      q.rows.push(f, ...(k[f[1]] === 'eoa' && n[f[1]] < D.SERVICE_NONCE ? await rowsOf([[f[1], false]], dp.lo, dp.hi) : []));
    }
    q.first = 1;
    if (ctx.save) ctx.save();
  }
  const uniq = new Map(q.rows.map(r => [r[0] + ':' + r[4], r]));
  dp.rows = [...uniq.values()].sort((a, b) => a[0] - b[0] || a[4] - b[4]).map(r => r.slice(0, 4));
  if (dp.devOnly) dp.rows = dp.rows.filter(r => r[1] === dp.dev || r[2] === dp.dev);
  dp.scanned = of;
  dp.fast = undefined;
  dp.method = 'state';
  return true;
}

module.exports = { before, scan, filled, moves, rowsOf, states, named, paid, TooMany, funder, born };

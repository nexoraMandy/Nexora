'use strict';
// The last movements of an address the scan queue is reading, for the live screen (27/12/2026, owner: "a fila do scan deve ter mais detalhes piscando na
// tela… algo mostrando ligações ou pontos piscando como sendo movimentações"). Every dot of that screen is one transfer read here. Nothing is stored.
//   token : the last transfers of the token, who sent and who received.
//   wallet: the token transfers of the wallet in ~2.5 hours of blocks, going back from `b`; the page asks for the next piece.
const L = require('./_scan_lib.cjs');

const SPAN = 29000, PIECES = 3, MAX = 160, NODES = 60;
const lc = a => String(a || '').toLowerCase();
const POOLS = new Map();                                    // address -> is it a pool (asked once)
const HEADS = {}, headOf = () => HEADS[L.CHAIN] || (HEADS[L.CHAIN] = { b: 0, ts: 0, at: 0 });     // of each chain
const rpc = () => L.NET.logs[0];

async function head(ask) {
  const HEAD = headOf();
  if (HEAD.b && Date.now() - HEAD.at < 4000) return HEAD;
  const [b] = await ask([['eth_getBlockByNumber', ['latest', false]]]);
  if (!b) throw new L.Incomplete('head unread');
  return Object.assign(HEAD, { b: L.int(b.number), ts: L.int(b.timestamp), at: Date.now() });
}
// 1 for a buy or sell place: Uniswap V4's manager, or a contract that says which tokens it trades (token0 of V2 and V3)
async function isPool(a, ask) {
  if (a === L.A.POOL_MANAGER) return 1;
  const id = L.CHAIN + a;
  if (!POOLS.has(id)) {
    const [r] = await ask([['eth_call', [{ to: a, data: '0x0dfe1681' }, 'latest']]], [rpc()]);
    if (POOLS.size > 500) POOLS.clear();
    POOLS.set(id, r && r.length === 66 && !/^0x0+$/.test(r) ? 1 : 0);
  }
  return POOLS.get(id);
}

// batch: for the tests
async function moves(address, kind, from, batch = L.batch) {
  const ask = (calls, urls) => batch(calls, { size: 6, workers: 1, tries: 3, timeout: 7000, urls: urls || [rpc()] });
  const h = await head(ask), at0 = b => h.ts - (h.b - b) * h.pace;
  h.pace = h.pace || await ask([['eth_getBlockByNumber', [L.hex(Math.max(1, h.b - 200000)), false]]]).then(([o]) => (o ? (h.ts - L.int(o.timestamp)) / 200000 : .1));
  const out = { version: 1, block: h.b, kind };
  let rows = [];
  if (kind === 'token' && L.NET.days) {                    // Base: 50 000 blocks per question (~2.8 h), going back while there is little
    for (let i = 0, hi = h.b; i < 3 && rows.length < 60; i++) {
      const part = await ask(Array.from({ length: i ? 4 : 1 }, (_, n) => { const to = hi - n * L.NET.span; return ['eth_getLogs', [{ fromBlock: L.hex(to - L.NET.span + 1), toBlock: L.hex(to), address, topics: [L.T.TRANSFER] }]]; }));
      if (!i && !part[0]) throw new L.Incomplete('logs unread');
      rows = rows.concat(...part.map(x => x || []));
      hi -= part.length * L.NET.span;
    }
  } else if (kind === 'token') {
    const read = span => ask([['eth_getLogs', [{ fromBlock: L.hex(Math.max(0, h.b - span)), toBlock: 'latest', address, topics: [L.T.TRANSFER] }]]]).then(x => x[0]);
    for (const span of [60000, 1200000, 9000000]) {
      const r = await read(span);
      if (!r) {                                            // too many in this window (what the smaller one had is enough), or the node is busy
        if (span === 60000 && !(rows = await read(5000))) throw new L.Incomplete('logs unread');       // never an empty list in place of an answer
        break;
      }
      rows = r;
      if (r.length >= 60) break;
    }
  } else {
    const to = from > 0 && from < h.b ? from : h.b, calls = [];
    for (let i = 0; i < PIECES; i++) {
      const hi = to - i * SPAN, w = { fromBlock: L.hex(Math.max(0, hi - SPAN + 1)), toBlock: L.hex(hi) };
      calls.push(['eth_getLogs', [{ ...w, topics: [L.T.TRANSFER, null, L.pad(address)] }]], ['eth_getLogs', [{ ...w, topics: [L.T.TRANSFER, L.pad(address)] }]]);
    }
    const r = await ask(calls);
    if (r.every(x => !x)) throw new L.Incomplete('logs unread');
    rows = r.flatMap(x => x || []);
    out.next = Math.max(0, to - PIECES * SPAN);
    out.since = Math.round(at0(out.next));
  }
  const seen = new Set(), M = [];
  for (const g of rows) {
    if (!g.topics || g.topics.length !== 3 || g.data === '0x' || L.empty(g)) continue;
    const id = g.transactionHash + g.logIndex;
    if (seen.has(id)) continue;
    seen.add(id);
    M.push({ b: L.int(g.blockNumber), i: L.int(g.logIndex), f: L.unpad(g.topics[1]), t: L.unpad(g.topics[2]), tk: lc(g.address), q: Number(L.big(g.data)), tx: g.transactionHash });
  }
  M.sort((x, y) => x.b - y.b || x.i - y.i);
  const last = M.slice(-MAX), top = Math.max(1, ...last.map(x => x.q)), deg = new Map(), N = [], ix = new Map();
  const node = a => { if (!ix.has(a)) { ix.set(a, N.length); N.push(a); } return ix.get(a); };
  const size = q => Math.max(0, Math.min(9, Math.round(9 + 1.5 * Math.log10(Math.max(1e-9, q / top)))));       // only its order of size: 0 to 9
  if (kind === 'token') {
    for (const x of last) for (const a of [x.f, x.t]) deg.set(a, (deg.get(a) || 0) + 1);
    const keep = new Set([...deg].sort((x, y) => y[1] - x[1]).slice(0, NODES).map(x => x[0]));
    out.m = last.filter(x => keep.has(x.f) && keep.has(x.t) && x.f !== x.t).map(x => [Math.round(at0(x.b)), node(x.f), node(x.t), size(x.q), x.tx.slice(0, 10)]);
    const hub = [...deg].sort((x, y) => y[1] - x[1]).map(x => x[0]).filter(a => !L.BURN.has(a)).slice(0, 2);
    for (const a of hub) if (ix.has(a) && await isPool(a, ask).catch(() => 0)) (out.pool = out.pool || []).push(ix.get(a));
    out.total = M.length;
  } else out.m = last.filter(x => x.f !== x.t).map(x => [Math.round(at0(x.b)), x.t === address ? 1 : 0, node(x.tk), 0, x.tx.slice(0, 10)]);     // in or out, and the token
  out.n = N;
  return out;
}

module.exports = { moves, isPool, HEAD: headOf(), SPAN, PIECES };

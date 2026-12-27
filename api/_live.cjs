'use strict';
// What the wallets of the map did in the last minutes, read from the chain when somebody asks (27/12/2026, owner: "o mapa de neurônios deve
// atualizar mais vezes"). The robot (scripts/radar/watch.py) reads every minute but delivers every ~4: this reads only what came after its
// last block, in one request of ~0.1 s, with the same rules (a swap the wallet signed, priced by the legs of the swap). Nothing is stored:
// the function keeps in memory what it already read, and an answer is good for a few seconds for everybody.
const L = require('./_scan_lib.cjs');
const { makePricer, steps } = require('./_scan_wallet.cjs');
const DATA = require('./_scan_data.json');

const NODE = 'https://rpc.mainnet.chain.robinhood.com';      // the only one that answers logs of a list of wallets
const SPAN = 29000;                                          // blocks one query without a contract accepts (~48 minutes)
const GAP_MS = 2500, KEEP_BLOCKS = 9000, MAX_EVENTS = 150, MAX_TXS = 160;
const lc = a => String(a || '').toLowerCase();

class Live {
  // state: reader of the files of the robots; o.batch, o.now: for the tests
  constructor(state, o = {}) {
    this.state = state; this.batch = o.batch || L.batch; this.now = o.now || Date.now; this.pools = o.pools || steps.pools;
    Object.assign(this, { to: 0, events: [], seen: new Set(), pairs: {}, v4: {}, meta: { [L.A.NATIVE]: { sym: 'ETH', dec: 18 } }, at: 0, last: null, pending: null });
  }

  read() {
    if (this.last && this.now() - this.at < GAP_MS) return Promise.resolve(this.last);
    if (!this.pending) this.pending = this.go().finally(() => { this.pending = null; });
    return this.pending;
  }

  async go() {
    const [act, rot] = await Promise.all([this.state('activity.json'), this.state('wallets.json').catch(() => null)]);
    const robot = (act && L.num(act.lastBlock)) || 0;
    const who = new Set((DATA.site || []).map(x => x[0]));
    if (rot && rot.scoresAt === DATA.scoresAt) for (const x of rot.swaps || []) if (x && x.in && L.ADDRESS.test(lc(x.in.a))) who.add(lc(x.in.a));
    const key = [...who].sort().join();
    if (key !== this.who) { this.who = key; this.to = 0; }                       // another map: read again from the robot's last block
    const pads = [...who].map(L.pad);
    let from = Math.max(this.to, robot) + 1;
    const ask = b => this.batch([['eth_blockNumber', []], ['eth_getLogs', [{ fromBlock: L.hex(b), toBlock: 'latest', topics: [L.T.TRANSFER, null, pads] }]],
      ['eth_getLogs', [{ fromBlock: L.hex(b), toBlock: 'latest', topics: [L.T.TRANSFER, pads] }]]], { size: 3, workers: 1, tries: 2, timeout: 6000, urls: [NODE] });
    let r = robot || this.to ? await ask(from) : [null, null, null];
    const head = r[0] ? L.int(r[0]) : L.int((await this.batch([['eth_blockNumber', []]], { size: 1, workers: 1, tries: 2, timeout: 6000, urls: [NODE] }))[0]);
    if (!head) throw new L.Incomplete('head unread');
    let short = false;
    if ((!r[1] || !r[2]) && from <= head) {                                      // too far back for one query: the newest part
      if (head - from > SPAN) { from = head - SPAN; short = true; }
      r = [r[0], ...(await ask(from)).slice(1)];
      if (!r[1] || !r[2]) throw new L.Incomplete('logs unread');
    }
    const rows = [...(r[1] || []), ...(r[2] || [])].filter(g => g.topics && g.topics.length === 3);
    const fresh = [...new Set(rows.map(g => g.transactionHash))].filter(h => !this.seen.has(h)).slice(-MAX_TXS);
    if (fresh.length) await this.decode(fresh, rows, who, act, head);
    this.to = Math.max(this.to, head);
    // the robot already has the older ones; a few minutes stay for the pages that got its list a moment ago
    this.events = this.events.filter(e => e.block > robot - KEEP_BLOCKS).sort((a, b) => b.at - a.at || b.block - a.block).slice(0, MAX_EVENTS);
    if (this.seen.size > 5000) this.seen = new Set(this.events.map(e => e.tx));
    this.at = this.now();
    return (this.last = { version: 1, at: Math.round(this.at / 1000), block: head, watched: who.size, ...(short ? { short: 1 } : {}), events: this.events.map(({ block, ...e }) => e) });
  }

  async decode(hashes, rows, who, act, head) {
    const got = await this.batch(hashes.map(h => ['eth_getTransactionReceipt', [h]]), { size: 40, workers: 4, tries: 3, timeout: 6000 });
    const rc = {};
    hashes.forEach((h, k) => {
      const x = got[k];
      if (x) rc[h] = { from: lc(x.from), block: L.int(x.blockNumber), ok: x.status === '0x1', logs: (x.logs || []).filter(g => g.topics && L.SWAPS.has(g.topics[0])).map(g => [lc(g.address), g.topics[0], g.topics[1] || null, g.data]) };
    });
    // only what a wallet of the map signed and that went through a pool
    const mine = Object.entries(rc).filter(([, x]) => x.ok && who.has(x.from) && x.logs.length);
    const ps = new Set(), ids = new Set();
    for (const [, x] of mine) for (const [a, t0, t1] of x.logs) if (t0 === L.T.SWAP_V4) { if (a === L.A.POOL_MANAGER) ids.add(t1); } else if (!(a in this.pairs)) ps.add(a);
    for (const [id, c] of Object.entries((act && act.v4) || {})) if (ids.has(id) && Array.isArray(c)) this.v4[id] = c.map(lc);
    if (ps.size) {
      const list = [...ps], res = await this.batch(list.flatMap(p => [['eth_call', [{ to: p, data: '0x0dfe1681' }, 'latest']], ['eth_call', [{ to: p, data: '0xd21220a7' }, 'latest']]]), { workers: 2, tries: 3, timeout: 6000 });
      list.forEach((p, k) => { const a = res[2 * k], b = res[2 * k + 1]; if (a && b) this.pairs[p] = a.length >= 66 && b.length >= 66 ? [L.unpad(a), L.unpad(b)] : null; });
    }
    const todo = [...ids].filter(id => !this.v4[id]);
    if (todo.length) await this.pools({ s: { rc: {}, pairs: this.pairs, v4: this.v4, v4todo: todo, end: head } }, { deadline: new L.Deadline(12000) });
    const toks = new Set([L.A.WETH]);
    for (const [, x] of mine) for (const [a, t0, t1] of x.logs) for (const c of (t0 === L.T.SWAP_V4 ? this.v4[t1] : this.pairs[a]) || []) toks.add(c);
    const inn = rows.filter(g => rc[g.transactionHash] && mine.some(([h]) => h === g.transactionHash));
    inn.forEach(g => toks.add(lc(g.address)));
    const need = [...toks].filter(a => !this.meta[a]);
    if (need.length) {
      const res = await this.batch(need.flatMap(a => [['eth_call', [{ to: a, data: '0x95d89b41' }, 'latest']], ['eth_call', [{ to: a, data: '0x313ce567' }, 'latest']]]), { workers: 3, tries: 3, timeout: 6000 });
      need.forEach((a, k) => { const d = res[2 * k + 1]; if (res[2 * k] && d) this.meta[a] = { sym: L.decodeString(res[2 * k]) || '?', dec: d.length > 2 ? L.int(d) : 18 }; });
    }
    const nums = [...new Set(mine.map(([, x]) => x.block))], bt = await this.batch(nums.map(n => ['eth_getBlockByNumber', [L.hex(n), false]]), { workers: 3, tries: 3, timeout: 6000 }), times = {};
    nums.forEach((n, k) => { if (bt[k]) times[n] = L.int(bt[k].timestamp); });
    const eth = L.num(act && act.ethUsd), pr = makePricer({ meta: this.meta, pairs: this.pairs, v4: this.v4, eth: eth ? { 0: eth } : {} });
    const quote = new Set([L.A.WETH, L.A.NATIVE, ...pr.stables]);
    for (const [h, x] of mine) {
      if (!times[x.block]) continue;                                             // read again next time
      const legs = pr.legs(x.logs), traded = new Set(legs.flatMap(l => [l[0], l[2]])), delta = {}, once = new Set();
      for (const g of inn) {
        if (g.transactionHash !== h || once.has(g.logIndex)) continue;
        once.add(g.logIndex);
        const a = lc(g.address), v = L.big(g.data);
        if (L.unpad(g.topics[1]) === x.from) delta[a] = (delta[a] || 0n) - v;
        if (L.unpad(g.topics[2]) === x.from) delta[a] = (delta[a] || 0n) + v;
      }
      for (const [tok, d] of Object.entries(delta)) {
        if (!d || quote.has(tok) || !traded.has(tok)) continue;
        const m = this.meta[tok] || { sym: '?', dec: 18 }, px = eth ? pr.usdPrice(tok, legs, times[x.block]) : null;
        this.events.push({ at: times[x.block], tx: h, wallet: x.from, side: d > 0n ? 'buy' : 'sell', token: tok, symbol: L.cleanSymbol(m.sym) || '?', usd: px ? Math.round(Number(d < 0n ? -d : d) / 10 ** m.dec * px * 100) / 100 : null, block: x.block });
      }
      this.seen.add(h);
    }
    for (const [h, x] of Object.entries(rc)) if (!mine.some(([m]) => m === h)) this.seen.add(h);      // not a trade of the map
  }
}

module.exports = { Live, SPAN, KEEP_BLOCKS };

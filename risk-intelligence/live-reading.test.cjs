// The fast reading of the wallets (api/_live.cjs), the movements of an address (api/_moves.cjs) and the last movements a wallet analysis sends to its screen.
const test = require('node:test'), assert = require('node:assert/strict');
const L = require('../api/_scan_lib.cjs'), { Live, SPAN } = require('../api/_live.cjs'), DATA = require('../api/_scan_data.json');
const W = DATA.site[1][0], POOL = '0x' + 'aa'.repeat(20), TOK = '0x' + 'cc'.repeat(20), OTHER = '0x' + 'bb'.repeat(20), w32 = v => BigInt.asUintN(256, BigInt(v)).toString(16).padStart(64, '0');
const E18 = 10n ** 18n, str = s => '0x' + w32(32) + w32(s.length) + Buffer.from(s).toString('hex').padEnd(64, '0');

// a chain with one buy (1000 TOK for 0.1 ETH in a V3 pool), one transfer that is not a trade and one trade signed by somebody else
function chain(o = {}) {
  const calls = [], tr = (tx, from, to, amt, block, i, token = TOK) => ({ address: token, topics: [L.T.TRANSFER, L.pad(from), L.pad(to)], data: '0x' + w32(amt), blockNumber: L.hex(block), logIndex: L.hex(i), transactionHash: tx });
  const T1 = '0x' + '11'.repeat(32), T2 = '0x' + '22'.repeat(32), T3 = '0x' + '33'.repeat(32), sw = { address: POOL, topics: [L.T.SWAP_V3], data: '0x' + w32(E18 / 10n) + w32(-1000n * E18) + w32(0) + w32(0) + w32(0), logIndex: '0x9' };
  const inn = [tr(T1, POOL, W, 1000n * E18, 1010, 3), tr(T2, OTHER, W, 5n * E18, 1011, 1), tr(T3, POOL, W, 7n * E18, 1012, 1)];
  const rc = { [T1]: { from: W, status: '0x1', blockNumber: L.hex(1010), logs: [inn[0], sw] }, [T2]: { from: OTHER, status: '0x1', blockNumber: L.hex(1011), logs: [inn[1]] }, [T3]: { from: OTHER, status: '0x1', blockNumber: L.hex(1012), logs: [inn[2], sw] } };
  const batch = async list => list.map(([m, p]) => {
    calls.push([m, p]);
    if (m === 'eth_blockNumber') return L.hex(o.head || 1020);
    if (m === 'eth_getLogs') { const f = L.int(p[0].fromBlock); if ((o.head || 1020) - f > SPAN + 5) return null; return p[0].topics[1] ? [] : inn.filter(g => L.int(g.blockNumber) >= f); }
    if (m === 'eth_getTransactionReceipt') return rc[p[0]];
    if (m === 'eth_getBlockByNumber') return { timestamp: L.hex(1.79e9 + L.int(p[0])), number: p[0] };
    if (m === 'eth_call') return p[0].data === '0x0dfe1681' ? '0x' + w32(L.A.WETH) : p[0].data === '0xd21220a7' ? '0x' + w32(TOK) : p[0].data === '0x95d89b41' ? str(p[0].to === TOK ? 'TST' : 'WETH') : '0x' + w32(18);
    return null;
  });
  return { batch, calls };
}
const state = act => async f => f === 'activity.json' ? act : null;

test('a swap the wallet signed is read, priced by its legs, once; the other transfers are not trades', async () => {
  const c = chain(); let t = 1e12; const l = new Live(state({ lastBlock: 1000, ethUsd: 3000, v4: {} }), { batch: c.batch, now: () => t });
  const d = await l.read();
  assert.equal(d.events.length, 1);
  assert.deepEqual(d.events[0], { at: 1.79e9 + 1010, tx: '0x' + '11'.repeat(32), wallet: W, side: 'buy', token: TOK, symbol: 'TST', usd: 300 });
  assert.ok(!('block' in d.events[0]) && !('score' in d.events[0]), 'nothing of the server goes out');
  const n = c.calls.length; await l.read(); assert.equal(c.calls.length, n, 'asked again at once: the same answer, no reading');
  t += 3000; const e = await l.read(); assert.equal(e.events.length, 1);
  assert.deepEqual(c.calls.slice(n).map(x => x[0]), ['eth_blockNumber', 'eth_getLogs', 'eth_getLogs'], 'nothing new: one request');
  assert.equal(L.int(c.calls[n + 1][1][0].fromBlock), 1021, 'and only what came after the last block it read');
});
test('many pages at the same time make one reading, and a robot that stopped hours ago leaves only the newest part', async () => {
  const c = chain(), l = new Live(state({ lastBlock: 1000, ethUsd: 3000 }), { batch: c.batch });
  const a = await Promise.all([l.read(), l.read(), l.read()]); assert.equal(a[0], a[2]); assert.equal(c.calls.filter(x => x[0] === 'eth_blockNumber').length, 1);
  const f = chain({ head: 90000 }), m = new Live(state({ lastBlock: 1000, ethUsd: 3000 }), { batch: f.batch }), d = await m.read();
  assert.equal(d.short, 1); assert.equal(d.events.length, 0); assert.equal(d.block, 90000);
});
test('without the price of ETH a trade has no value, never an invented one', async () => {
  const d = await new Live(state({ lastBlock: 1000 }), { batch: chain().batch }).read(); assert.equal(d.events.length, 1); assert.equal(d.events[0].usd, null);
});

const { moves, HEAD } = require('../api/_moves.cjs');
function net(logs, o = {}) {
  HEAD.b = 0; HEAD.pace = 0; const asked = [];
  return { asked, batch: async list => list.map(([m, p]) => {
    if (m === 'eth_getBlockByNumber') return p[0] === 'latest' ? { number: L.hex(500000), timestamp: L.hex(1.79e9) } : { number: p[0], timestamp: L.hex(1.79e9 - 20000) };
    if (m === 'eth_call') return p[0].to === POOL ? '0x' + w32(L.A.WETH) : null;
    asked.push(p[0]); const f = L.int(p[0].fromBlock), t = p[0].toBlock === 'latest' ? 1e9 : L.int(p[0].toBlock), k = p[0].topics;
    return logs.filter(g => { const b = L.int(g.blockNumber); return b >= f && b <= t && (!k[1] || g.topics[1] === k[1]) && (!k[2] || g.topics[2] === k[2]) && (!p[0].address || g.address === p[0].address); });
  }) };
}
const mv = (from, to, b, i = 1, q = 1n) => ({ address: TOK, topics: [L.T.TRANSFER, L.pad(from), L.pad(to)], data: '0x' + w32(q * E18), blockNumber: L.hex(b), logIndex: L.hex(i), transactionHash: '0x' + w32(b * 100 + i) });
test('the movements of a token: who sent, who received, in order, and which one is the pool', async () => {
  const n = net([mv(POOL, W, 499990), mv(W, POOL, 499995, 2, 50n), mv(POOL, OTHER, 499980)]), d = await moves(TOK, 'token', 0, n.batch);
  assert.deepEqual(d.m.map(x => [d.n[x[1]], d.n[x[2]]]), [[POOL, OTHER], [POOL, W], [W, POOL]]);
  assert.deepEqual(d.pool.map(i => d.n[i]), [POOL]); assert.equal(d.m[2][3], 9); assert.ok(d.m[1][3] < 9); assert.equal(d.m[2][0], Math.round(1.79e9 - .5));
});
test('a node that is busy is an error, never an empty list; one with too many transfers gets a smaller window', async () => {
  const n = net([mv(POOL, W, 499990)]);
  await assert.rejects(moves(TOK, 'token', 0, async list => (await n.batch(list)).map((x, i) => list[i][0] === 'eth_getLogs' ? null : x)), /unread/);
  HEAD.b = 0; const d = await moves(TOK, 'token', 0, async list => (await n.batch(list)).map((x, i) => list[i][0] === 'eth_getLogs' && 500000 - L.int(list[i][1][0].fromBlock) > 5000 ? null : x)); assert.equal(d.m.length, 1);
});
test('the movements of a wallet come in pieces, going back, in or out', async () => {
  const n = net([mv(OTHER, W, 499000), mv(W, POOL, 499500), mv(OTHER, W, 420000 - 10000)]), d = await moves(W, 'wallet', 0, n.batch);
  assert.deepEqual(d.m.map(x => [x[1], d.n[x[2]]]), [[1, TOK], [0, TOK]]); assert.equal(n.asked.length, 6); assert.ok(n.asked.every(q => !q.address));
  const e = await moves(W, 'wallet', d.next, n.batch); assert.equal(e.m.length, 1); assert.ok(e.next < d.next);
});
test('a wallet analysis sends its last movements to its own screen only', () => {
  const { live } = require('../api/_scan_wallet.cjs'), { Queue } = require('../api/_scan_queue.cjs'), row = (b, i, from, to) => [b, i, '0x' + w32(b), TOK, from, to, '0x1'];
  const job = { id: 'x', kind: 'wallet', status: 'running', address: W, s: { stage: 3, start: 0, end: 1000, endTs: 1.79e9, inRows: [row(500, 1, POOL, W), row(500, 2, POOL, W), row(900, 1, POOL, W)], outRows: [row(1000, 1, W, POOL)] }, ts: {} };
  const v = live(job).v.mv; assert.deepEqual(v.n, [TOK.slice(2, 12)]); assert.deepEqual(v.m, [5000, 1, 0, 8999, 1, 0, 9999, 0, 0]); assert.equal(v.t[1] - v.t[0], 30 * 86400);
  job.live = live(job); const pub = Queue.prototype.pub.call({}, job, false); assert.ok(pub.live.v.i); assert.ok(!pub.live.v.mv, 'the lists stay small'); assert.ok(job.live.v.mv);
});

// the page: which reasons are only a token that stopped (soft red) and which ones are an alert
test('soft red is only for a token without movement; anything else is an alert', () => {
  const s = require('node:fs').readFileSync(__dirname + '/../scripts/wallets_v3.js', 'utf8'), src = s.match(/const nxV3Still = [^\n]+\n/)[0] + s.match(/const nxV3Calm = [^\n]+\n/)[0];
  const calm = new Function('nxV3', src + 'return nxV3Calm')({ calm: 1 }), q = (k, ...why) => calm({ k, why });
  assert.ok(q('mkt', 'POOL_MONEY_LOW', 'VALUATION_BELOW_MIN', 'VOLUME_24H_LOW', 'NO_BUYS_LAST_60_MIN') && q('mkt', 'NO_QUOTE') && q('obs', 'NO_BUYS_LAST_60_MIN') && q('mkt', 'LIQUIDITY_TO_VALUATION_LOW'));
  for (const w of ['DRAWDOWN_ABOVE_MAX', 'PRICE_COLLAPSE', 'WASH_TRADING', 'DEV_SOLD', 'HONEYPOT', 'SOMETHING_NEW']) assert.ok(!q('mkt', 'NO_BUYS_LAST_60_MIN', w), w);
  assert.ok(!q('perm', 'VOLUME_24H_LOW')); assert.ok(!new Function('nxV3', src + 'return nxV3Calm')({})({ k: 'obs', why: [] }), 'without the key, the colours of before');
});

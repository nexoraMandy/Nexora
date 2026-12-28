'use strict';
// Base in the scan queue (28/12/2026) and the owner's two rules of that day: every pasted address is scanned again, also one already
// refused; and a refused token still gets the whole report.
const test = require('node:test');
const assert = require('node:assert/strict');
const L = require('../api/_scan_lib.cjs');
const B20 = require('../api/_scan_b20.cjs');
const S = require('../api/_scan_sends.cjs');
const T = require('../api/_scan_token.cjs');
const W = require('../api/_scan_wallet.cjs');
const Q = require('../api/_scan_queue.cjs');
const { createMockRedis } = require('./scan-mock-redis.cjs');

const A = n => '0x' + n.toString(16).padStart(40, '0');
const H = n => '0x' + n.toString(16).padStart(64, '0');
const TOKEN = '0xb200000000000000000000000000000000000abc', ADMIN = '0x' + '0'.repeat(64);
async function swap(obj, fn) {
  const keep = Object.fromEntries(Object.keys(obj).map(k => [k, L[k]]));
  Object.assign(L, obj);
  try { return await fn(); } finally { Object.assign(L, keep); }
}

test('chains: inside on(base) everything is of Base, outside nothing changes, and two at a time do not mix', async () => {
  assert.equal(L.CHAIN, 'robinhood');
  const seen = await Promise.all(['base', 'robinhood', 'base', undefined].map(c => L.on(c, async () => { await L.sleep(5); return [L.CHAIN, L.A.WETH, L.CHAIN_ID]; })));
  assert.deepEqual(seen.map(x => x[0]), ['base', 'robinhood', 'base', 'robinhood']);
  assert.equal(seen[0][1], '0x4200000000000000000000000000000000000006');
  assert.equal(seen[0][2], 8453);
  assert.notEqual(seen[1][1], seen[0][1]);
  assert.equal(L.CHAIN, 'robinhood');
});

test('B20: who holds each role after grants and revocations, in the order of the chain', () => {
  const row = (t0, role, who, b, i = 0) => ({ topics: [t0, role, L.pad(who)], blockNumber: L.hex(b), logIndex: L.hex(i) });
  const h = B20.holders([row(B20.T_REVOKED, ADMIN, A(1), 9), row(B20.T_GRANTED, ADMIN, A(1), 5), row(B20.T_GRANTED, ADMIN, A(2), 9, 3)]);
  assert.deepEqual([...h[ADMIN]], [A(2)]);
});

test('B20: a token nobody controls passes; an administrator, a list or a pause does not; what was not read whole is never clean', async () => {
  const run = (o = {}) => L.on('base', () => swap({
    head: async () => 1000,
    logs: async (lo, hi, topics) => (topics[0] === B20.T_CREATED ? (o.unborn ? [] : [{ blockNumber: '0x64' }]) : (o.roles || []).map(([role, who], i) => ({ topics: [B20.T_GRANTED, role, L.pad(who)], blockNumber: L.hex(100 + i), logIndex: '0x0' }))),
    batch: async calls => calls.map(([, [c]], i) => (o.dead ? null : i === 0 ? '0x' + H(32).slice(2) + H(o.paused || 0).slice(2) : c.data.startsWith('0x91d14854') ? H(1) : H(i === 1 ? o.list || 0 : 0))),
  }, async () => { const r = await B20.read(TOKEN, 'born' in o ? o.born : 100, new L.Deadline(5000), {}); return r && B20.reasons(r); }));
  assert.deepEqual(await run(), []);
  assert.deepEqual(await run({ roles: [[ADMIN, A(7)]] }), ['ISSUER_POWERS']);
  assert.deepEqual(await run({ roles: [[H(99), A(7)]] }), ['ISSUER_POWERS'], 'a role that is not of the standard');
  assert.deepEqual(await run({ roles: [['0xe97b137254058bd94f28d2f3eb79e2d34074ffb488d042e3bc958e0a57d2fa22', A(7)]] }), [], 'burning its own tokens hurts nobody');
  assert.deepEqual(await run({ list: 5 }), ['ISSUER_POWERS']);
  assert.deepEqual(await run({ paused: 1 }), ['ISSUER_POWERS']);
  assert.equal(await run({ unborn: 1 }), null);
  assert.equal(await run({ born: 'old' }), null);
  assert.equal(await run({ dead: 1 }), null);
  assert.equal(L.on('base', () => B20.is(TOKEN)), true);
  assert.equal(B20.is(TOKEN), false, 'only on Base');
  assert.ok(T.VETO.has('ISSUER_POWERS'));
});

test('birth of a token: the exact block; one older than the state the nodes keep is "old"', async () => {
  const run = at => L.on('base', () => swap({ head: async () => 5000000, oldest: () => 1000,
    batch: async calls => calls.map(([, [, b]]) => (Number(b) >= at ? '0xef01' : '0x')) }, () => S.born(TOKEN)));
  assert.equal(await run(2345678), 2345678);
  assert.equal(await run(500), 'old');
  assert.equal(await run(9e9), null);
});

test('queue: an address already refused goes in again at once; the same one still waiting does not; each chain has its own', async () => {
  const redis = createMockRedis(), url = await redis.listen(), keep = Q.MOD.token;
  const chains = [];
  Q.MOD.token = { progress: () => 0, step: async job => { chains.push(L.CHAIN); return { done: true, result: { kind: 'token', address: job.address, verdict: 'REJECTED', passed: false, reasons: ['DEV_SOLD'] } }; } };
  try {
    const q = new Q.Queue(new L.RestStore(url, 'test-token'), { VERCEL_ENV: 'preview' });
    const a = await q.submit({ address: A(1), kind: 'token', ip: 'x', chain: 'base' });
    assert.equal((await q.submit({ address: A(1), kind: 'token', ip: 'x', chain: 'base' })).job.id, a.job.id);
    const rh = await q.submit({ address: A(1), kind: 'token', ip: 'x', chain: 'robinhood' });
    assert.notEqual(rh.job.id, a.job.id);
    assert.equal(rh.job.chain, undefined);
    await q.tick(new L.Deadline(20000)); await q.tick(new L.Deadline(20000));
    assert.deepEqual(chains, ['base', 'robinhood']);
    const st = await q.status(a.job.id);
    assert.equal(st.status, 'done');
    assert.equal(st.chain, 'base');
    const again = await q.submit({ address: A(1), kind: 'token', ip: 'x', chain: 'base' });
    assert.equal(again.reused, false);
    assert.notEqual(again.job.id, a.job.id);
    assert.equal((await q.lastOf(A(1))).id, rh.job.id);
    assert.equal(await q.lastOf(A(2)), null);
  } finally { Q.MOD.token = keep; await redis.close(); }
});

test('whole report: a visitor\'s token that already failed still asks for its trades', async () => {
  const asked = [], T0 = Math.floor(Date.now() / 1000);
  const job = { kind: 'token', address: A(50), stage: 'trades', s: { stage: T.STAGES.indexOf('trades'), meta: { symbol: 'X' }, reasons: { market: ['VOLUME_24H_LOW'], contract: ['BLACKLIST'] },
    market: { pool: A(60), volume24h: 1, liquidity: 1, source: 'dexscreener' } } };
  await swap({ fetchJson: async url => { asked.push(url); return { data: [{ attributes: { kind: 'sell', tx_from_address: A(9), block_timestamp: new Date(1000 * T0).toISOString(), volume_in_usd: '5' } }] }; },
    batch: async () => { throw Object.assign(new L.Incomplete('stop here'), { soft: true }); }, call: async () => { throw Object.assign(new L.Incomplete('stop here'), { soft: true }); } },
  () => T.step(job, { deadline: new L.Deadline(9000), store: null, k: x => x, save() {}, log() {} }).catch(() => null));
  assert.ok(asked.some(u => /geckoterminal.*trades/.test(u)), 'the trades are read');
  assert.ok(job.s.trades, 'and kept for the report');
});

test('wallet on Base: the signed transactions are the history, and a coin of a V4 pool is never guessed from one side', async () => {
  const me = A(77), pm = L.on('base', () => L.A.POOL_MANAGER), tok = A(900), other = A(800), id1 = H(1), id2 = H(2);
  const mv = (a, f, t, v, i) => ({ address: a, topics: [L.T.TRANSFER, L.pad(f), L.pad(t)], data: H(v), logIndex: L.hex(i) });
  const sw = (id, a0, a1) => ({ address: pm, topics: [L.T.SWAP_V4, id, L.pad(A(5))], data: '0x' + H(a0).slice(2) + H(a1).slice(2) + H(0).slice(2).repeat(4), logIndex: '0x9' });
  const rc = { [H(11)]: [mv(tok, pm, me, 50, 1), mv(other, me, pm, 30, 2), sw(id1, 30, 50)], [H(12)]: [mv(tok, pm, me, 70, 1), sw(id2, 999, 70)], [H(13)]: [] };
  const job = { address: me, kind: 'wallet', s: { txs: Object.keys(rc), rows: [], start: 1, end: 100 } };
  await L.on('base', () => swap({ batch: async calls => calls.map(([, [h]]) => ({ from: me, status: '0x1', blockNumber: '0xa', gasUsed: '0x1', effectiveGasPrice: '0x2', l1Fee: '0x3', logs: rc[h] })) },
    () => W.steps.receipts(job, { deadline: new L.Deadline(9000) })));
  assert.equal(job.s.rows.length, 3);
  assert.equal(job.s.rc[H(11)].gas, '5', 'the fee of the main chain counts');
  assert.equal(job.s.rc[H(13)], undefined, 'nothing moved: not kept');
  assert.deepEqual(job.s.coins, { [id1]: [other, tok] });
});

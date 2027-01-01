'use strict';
// Tokens whose contract stays with the factory that made them, and the launches of Bankr (api/_scan_factory.cjs, _scan_old.cjs), with the real answers of $FYP (30/12/2026).
const test = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const { execFileSync } = require('node:child_process');
const L = require('../api/_scan_lib.cjs');
const F = require('../api/_scan_factory.cjs');
const O = require('../api/_scan_old.cjs');
const P = require('../api/_scan_pool.cjs');
const X = require('./factory-fyp.json');
const read = f => fs.readFileSync(path.join(__dirname, '..', f), 'utf8');
const word = (h, i, v) => h.slice(0, 2 + 64 * i) + v.padStart(64, '0') + h.slice(66 + 64 * i);
const BY = '0xd0016a5760c74c9def689f1c9e2e59b70c13441b', FEES = '0x5664540c02f7fa2a9251bc9b22fa45c4a6f98951', RELAY = '0x7d0ee670819225d8718631019e43836a0f91e64b';

function net(t, answer) {
  const real = globalThis.fetch;
  globalThis.fetch = async (url, o = {}) => { const v = await answer(String(url), o.body ? JSON.parse(o.body) : null); return { ok: v !== undefined, status: v === undefined ? 429 : 200, json: async () => v }; };
  t.after(() => { globalThis.fetch = real; });
}
const chain = (q, more = {}) => (Array.isArray(q) ? q : [q]).map(x => ({ jsonrpc: '2.0', id: x.id, result: more[x.method] ? more[x.method](x.params) : { eth_getTransactionByHash: X.tx, eth_getTransactionReceipt: X.rc }[x.method] ?? null }));

test('the factory of $FYP is shown to be unable to mint, and each thing left open keeps the alarm', () => {
  const j = (a = X.asset, m = X.mint, v = X.move) => F.judge(a, m, v);
  assert.strictEqual(j(), '');
  assert.strictEqual(j(undefined, { no: '0x' }), '', 'a token that never had a mint');
  assert.strictEqual(j(undefined, undefined, { no: F.WRONG_STATUS + '1'.padStart(64, '0') + '1'.padStart(64, '0') }), 'pool', 'a pool that can still move on');
  assert.strictEqual(j(undefined, undefined, { ok: '0x' }), 'pool');
  assert.strictEqual(j(undefined, { ok: '0x' }), 'mint', 'the mint answered: it can be used');
  assert.strictEqual(j(undefined, { no: '0x12345678' }), 'mint', 'a refusal that is not known proves nothing');
  assert.strictEqual(j({ ok: word(X.asset.ok, 1, BY.slice(2)) }), 'governance');
  assert.strictEqual(j({ ok: '0x' + '0'.repeat(640) }), 'not of the factory');
  assert.strictEqual(j(null), 'unread');
  const seal = { ok: 1 };
  assert.deepStrictEqual(F.clear(['MINTABLE_BY_OWNER', 'HONEYPOT', 'TRANSFER_PAUSABLE'], seal), ['HONEYPOT']);
  assert.deepStrictEqual(seal.cleared, ['MINTABLE_BY_OWNER', 'TRANSFER_PAUSABLE']);
  assert.deepStrictEqual(F.clear(['MINTABLE_BY_OWNER'], { no: 'pool' }), ['MINTABLE_BY_OWNER']);
  assert.deepStrictEqual(F.clear(['MINTABLE_BY_OWNER'], null), ['MINTABLE_BY_OWNER']);
});

test('who asked Bankr for the launch counts only when the launch transaction names them', async t => {
  let api = X.api;
  net(t, (url, q) => (url.includes('api.bankr.bot') ? api : q && chain(q)));
  const r = await L.on('base', () => F.record(X.token));
  assert.deepStrictEqual([r.era, r.by, r.byX, r.fees, r.feesX, r.mint.signer, r.mint.block], ['old', BY, 'alkuap', [FEES], 'HolgerD77', RELAY, L.int(X.tx.blockNumber)]);
  const other = '0x' + 'ab'.repeat(20);
  api = { launch: { ...X.api.launch, feeRecipient: { walletAddress: other, xUsername: 'somebody' } } };
  const s = await L.on('base', () => F.record(X.token));
  assert.deepStrictEqual([s.fees, s.feesX, s.unseen], [[], null, 1], 'a name that the chain does not show is not repeated');
  api = { launch: { ...X.api.launch, tokenAddress: other } };
  assert.strictEqual(await L.on('base', () => F.record(X.token)), null, 'the record of another token');
  api = { launch: { ...X.api.launch, deployer: { walletAddress: other }, feeRecipient: null } };
  assert.deepStrictEqual(await L.on('base', () => F.record(X.token)), { no: 'wallets' });
});

test('a wallet that asks for launch after launch is not the dev: the one who gets the fees is, or nobody', async t => {
  const rec = { by: BY, fees: [FEES] };
  let many = {}, nonce = {};
  net(t, (url, q) => {
    const a = (url.match(/q=(0x\w+)/) || [])[1];
    if (a) return { groups: { byDeployer: { hasMore: !!many[a], results: [1, 2, 3, 4].map(() => ({ deployer: { walletAddress: a } })) } } };
    return q && chain(q, { eth_getTransactionCount: p => L.hex(nonce[p[0]] ?? 3) });
  });
  const who = () => L.on('base', () => F.people(rec));
  assert.deepStrictEqual(await who(), { dev: BY, all: [BY, FEES], n: 4, more: 0 });
  many = { [BY]: 1 };
  assert.deepStrictEqual(await who(), { dev: FEES, all: [FEES], n: 4, more: 1 });
  nonce = { [FEES]: 500000 };
  assert.strictEqual((await who()).robot, 1, 'nobody left: the dev cannot be known');
});

test('the money of a pool that the factory holds is counted from the launch itself', async t => {
  net(t, (url, q) => q && chain(q));
  const b = await L.on('base', () => P.bornIn(X.pool, X.tx.hash));
  assert.strictEqual(b.init.length, 1);
  assert.ok(b.ev.length >= 1 && b.ev.every(e => e.pool === X.pool && e.delta > 0n));
  assert.strictEqual(await L.on('base', () => P.bornIn('0x' + '1'.repeat(64), X.tx.hash)), null, 'not the pool of the launch');
  assert.strictEqual(await L.on('base', () => P.bornIn('0x' + '1'.repeat(40), X.tx.hash)), null);
});

const A = '0x' + 'a'.repeat(40), B = '0x' + 'b'.repeat(40);
const log = (block, from, to, v = '0x1', address = X.token) => ({ address, topics: [L.T.TRANSFER, L.pad(from), L.pad(to)], data: v, blockNumber: L.hex(block), logIndex: '0x1', transactionHash: '0x' + block.toString(16).padStart(64, '0') });

test('old logs are read whole, once, and a piece that did not come is never taken for empty', async t => {
  const all = [log(1000005, A, B), log(1240000, B, A), log(1260000, A, B, '0x0'), log(1499999, A, A)], kept = new Map();
  let asked = 0, refuse = 3;
  net(t, (url, q) => {
    if (!Array.isArray(q)) return { jsonrpc: '2.0', id: 1, result: L.hex(30000000) };
    asked++;
    return q.map((x, i) => {
      if (i === 2 && refuse-- > 0) return { id: x.id, error: { message: 'block range exceeds maximum 500' } };
      const p = x.params[0];
      return { id: x.id, result: all.filter(g => L.int(g.blockNumber) >= L.int(p.fromBlock) && L.int(g.blockNumber) <= L.int(p.toBlock)) };
    });
  });
  const store = { cmd: async (c, k, ...a) => (c === 'MGET' ? [k, ...a].map(x => kept.get(x) ?? null) : c === 'SET' ? (kept.set(k, a[0]), 'OK') : null) };
  const ask = (topics, o = {}) => L.past('base', { token: X.token, store, k: x => x, asked: {}, pub: 1500000 }, () => O.logs(1000000, 1499999, topics, { address: X.token, ...o }));
  assert.deepStrictEqual((await ask([L.T.TRANSFER])).map(g => L.int(g.blockNumber)), [1000005, 1240000, 1499999], 'the empty transfer (address poisoning) is out');
  assert.ok(asked >= 4 && kept.size === 2);
  const n = asked;
  assert.deepStrictEqual((await ask([L.T.TRANSFER, L.pad(A)])).map(g => L.int(g.blockNumber)), [1000005, 1499999]);
  assert.deepStrictEqual((await ask([L.T.TRANSFER, null, [L.pad(A)]])).length, 2);
  O.MEM.clear();
  assert.strictEqual((await ask([L.T.TRANSFER, L.pad(B)])).length, 1);
  assert.strictEqual(asked, n, 'nothing is asked of the node twice, not even by a new process');
  O.MEM.clear(); kept.clear();
  await assert.rejects(ask([L.T.TRANSFER], { deadline: new L.Deadline(100) }), e => e.soft === true);
});

test('the robots and the page say the same as the server', () => {
  const py = read('scripts/radar/factory.py');
  for (const a of Object.values(F.AIRLOCK)) assert.ok(py.includes(a), a);
  assert.match(py, /LOCKED, NO_HEIR = .* 2, /);
  const js = execFileSync('python3', ['-c', 'import sys; sys.path.insert(0, "scripts"); import networks; print(networks.apply("<head></head>"))'], { cwd: path.join(__dirname, '..') }).toString();
  const w = {}; w.self = w;
  vm.runInNewContext(js.match(/<script id="nx-net">([\s\S]*)<\/script>/)[1], w);
  const s = { fac: { seal: { ok: 1, factory: F.AIRLOCK.base, cleared: ['MINTABLE_BY_OWNER'] }, rec: { era: 'old', by: BY, byX: 'alkuap', fees: [FEES], feesX: 'HolgerD77', mint: { signer: RELAY } } }, dev: { by: { n: 4, more: 0 } } };
  const f = JSON.parse(JSON.stringify(F.info(s)));
  for (const pt of [true, false]) {
    const t = [...w.nxBankr(f, pt)];
    assert.strictEqual(t.length, 4);
    assert.ok(!/undefined|null|NaN/.test(t.join()), t.join());
    assert.ok(t[1].includes('0xd001…441b (@alkuap') && t[2].includes('0x5664…8951 (@HolgerD77'), t.join());
    assert.ok(pt ? t[1].includes('segundo a Bankr') : t[1].includes('says Bankr'), 'an address is not a person: the name is Bankr\'s word');
  }
  assert.strictEqual(w.nxBankr(null, true).length, 0);
  assert.strictEqual(F.info({}), null);
  assert.strictEqual(F.info({ fac: { seal: { no: 'pool' } } }), null);
  const clean = require('../api/_stories.cjs').clean({ dev: { a: BY, fac: { ...f, byX: '<b>', fees: [FEES, 'x'] } } });
  assert.deepStrictEqual([clean.dev.fac.byX, clean.dev.fac.fees], [null, [FEES]]);
});

test('a stretch in which the wallets did not move is not asked for; an end that was not read proves nothing', async () => {
  const OLD = require('../api/_scan_old.cjs'), real = globalThis.fetch, who = ['0x' + '1'.repeat(40), '0x' + '2'.repeat(40)];
  const nonce = b => (b >= 5e5 ? 8 : 7), holds = b => (b >= 9e5 ? '0xaa' : '0xbb');              // one signs in the piece of 500 000, the other is paid in the one of 900 000 (its nonce stays)
  let deaf = -1, asked = 0;
  globalThis.fetch = async (_u, o) => ({ ok: true, json: async () => JSON.parse(o.body).map(q => {
    if (q.method === 'eth_getLogs') return { id: q.id, result: [] };
    asked++;
    const b = parseInt(q.params[1], 16);
    if (b === deaf) return { id: q.id, error: { code: -32000 } };
    return { id: q.id, result: q.method === 'eth_call' ? holds(b) : '0x' + (q.params[0] === who[0] ? nonce(b) : 3).toString(16) };
  }) });
  try {
    await L.past('base', { token: '0x' + '9'.repeat(40) }, async () => {
      const starts = [1e5, 2e5, 5e5, 7e5, 9e5];
      assert.deepEqual(await OLD.still(who, ['0x' + 'c'.repeat(40)], starts, 1e5, null), [1e5, 2e5, 7e5]);
      assert.equal(asked, 3 * 9, 'one look at each end');
      deaf = 2e5 - 1;
      assert.deepEqual(await OLD.still(who, ['0x' + 'c'.repeat(40)], starts, 1e5, { over: () => false }), [7e5], 'asked the slow way, never taken for empty');
      // what one server looked at is not looked at again by the next one
      deaf = -1;
      const kept = new Map(), store = { cmd: async (c, k, v) => (c === 'SET' ? (kept.set(k, v), 'OK') : c === 'MGET' ? [k, v].map(x => kept.get(x) ?? null) : kept.get(k) ?? null) };
      Object.assign(L.NET.old, { store, k: x => x });
      const all = { address: ['0x' + 'c'.repeat(40)], topics: [L.T.TRANSFER, who.map(L.pad)] }, size = OLD.PER * L.NET.old.span;
      const calm = who.slice(1);
      await OLD.family(all, 0, 3 * size - 1, null, null, calm);
      const looks = asked;
      OLD.MEM.clear();
      await OLD.family(all, 0, 3 * size - 1, null, null, calm);
      assert.equal(asked, looks);
    });
  } finally { globalThis.fetch = real; }
});

test('a list of one question answered without the list is an answer (Pocket)', async () => {
  const real = globalThis.fetch;
  let n = 0;
  globalThis.fetch = async (_u, o) => { n++; const q = JSON.parse(o.body); return { ok: true, status: 200, json: async () => (q.length === 1 ? { id: q[0].id, result: '0x5' } : q.map(x => ({ id: x.id, result: '0x5' }))) }; };
  try {
    assert.deepEqual(await L.batch([['eth_blockNumber', []]]), ['0x5']);
    assert.deepEqual(await L.batch([['a', []], ['b', []]]), ['0x5', '0x5']);
    assert.equal(n, 2);
  } finally { globalThis.fetch = real; }
});

test('a busy wallet is a launch robot only when it launched many tokens ($KIT, 01/01/2027)', async t => {
  const me = '0x' + '40'.repeat(20), token = '0x' + '8b'.repeat(20), factory = '0x' + '57'.repeat(20), ev = '0x' + '20'.repeat(32), tx = '0x' + 'a9'.repeat(32);
  const log = (who, tk, hash) => ({ address: factory, topics: [ev, L.pad(tk), '0x' + '1'.repeat(64), L.pad(who)], data: '0x', blockNumber: '0x10', logIndex: '0x0', transactionHash: hash });
  let receipt = { logs: [log(me, token, tx)] }, others = 0, asked = null;
  net(t, (url, q) => q && (Array.isArray(q) ? q : [q]).map(x => ({ jsonrpc: '2.0', id: x.id, result: x.method === 'eth_getTransactionReceipt' ? receipt : x.method === 'eth_blockNumber' ? '0x20' : x.method === 'eth_getLogs' ? (asked = x.params[0], [log(me, token, tx), ...Array.from({ length: others }, (_, i) => log(me, '0x' + String(i + 10).repeat(20), '0x' + String(i + 10).repeat(32)))]) : null })).slice(0, Array.isArray(q) ? 999 : 1).reduce((a, x) => Array.isArray(q) ? [...a, x] : x, []));
  const n = () => L.on('ink', () => F.launchesBy({ signer: me, tx, block: 16 }, token, 32, new L.Deadline(5000)));
  assert.strictEqual(await n(), 1);
  assert.deepStrictEqual([asked.address, asked.topics], [factory, [ev, null, null, L.pad(me)]], 'the same event, with the same wallet in the same place');
  others = 5; assert.strictEqual(await n(), 6);
  receipt = { logs: [log(RELAY, token, tx)] };
  assert.strictEqual(await n(), null, 'the launch does not name who signed it: a robot may have signed it for somebody else');
  assert.match(read('api/_scan_token.cjs'), /const busy = n => n == null \|\| n >= DATA\.gate\.SHARED_DEPLOYER;/);
});

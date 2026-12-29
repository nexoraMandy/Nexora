'use strict';
// No wallet is linked to the dev without a proof: address poisoning (29/12/2026), with the real transactions of the attack on $HYDRA of 22/12/2026. The same facts and the same rules
// as scripts/radar/test_proof.py.
const { test } = require('node:test');
const assert = require('node:assert');
const L = require('../api/_scan_lib.cjs'), TOKEN = require('../api/_scan_token.cjs'), MAP = require('../api/_scan_map.cjs'), POOL = require('../api/_scan_pool.cjs');
const REAL = require('./poison-hydra.json');
const DEV = '0x148cabc4f32283f4e844d29dead2de4613db5b16', TOK = '0xb20000000000000000000065ed91aad9b9c8a833', ANTC = '0xb20000000000000000000016e38fd364d271ba28';
const SIDE = '0x4d6155e119415af4b61b4356c04d2befb13fe9e9', FAKE = '0x4d61062862cfa6f5159108037df0f8e2eb38e9e9', CASH = '0xf8dc4f7cad2b8cf9b36e987fd9e3f789832d20ae', QCASH = '0x075de1936ad633bd5139d8898e24584da43a1263';
const LOGS = Object.values(REAL).flatMap(r => r.logs), byTx = Object.fromEntries(Object.values(REAL).map(r => [r.transactionHash, r]));
const lc = s => String(s).toLowerCase();

// The node of Base, with only the transactions of the example.
function answer(m, p) {
  if (m === 'eth_getLogs') {
    const q = p[0];
    return LOGS.filter(g => lc(g.address) === q.address && L.int(g.blockNumber) >= L.int(q.fromBlock) && L.int(g.blockNumber) <= L.int(q.toBlock) &&
      q.topics.every((w, i) => w == null || (g.topics[i] && (Array.isArray(w) ? w : [w]).includes(g.topics[i]))));
  }
  if (m === 'eth_getTransactionReceipt') return byTx[p[0]] || null;
  if (m === 'eth_getCode') return '0x';
  if (m === 'eth_getTransactionCount') return '0x1';
  if (m === 'eth_blockNumber') return L.hex(73700000);
  if (m === 'eth_getTransactionByHash') return { from: DEV, to: byTx[p[0]] && byTx[p[0]].to, value: '0x0' };
  if (m === 'eth_call') {
    const { to, data } = p[0];
    if (data === '0x313ce567') return L.hex(to === ANTC ? 8 : to === TOK ? 18 : 6);
    if (data === '0x95d89b41') return '0x' + '20'.padStart(64, '0') + '4'.padStart(64, '0') + Buffer.from('ANTc').toString('hex').padEnd(64, '0');
    return '0x0';
  }
  throw new Error(m);
}
async function onBase(fn) {
  const real = global.fetch;
  global.fetch = async (url, o) => {
    const b = JSON.parse(o.body), one = q => ({ jsonrpc: '2.0', id: q.id, result: answer(q.method, q.params) });
    return { ok: true, status: 200, headers: { get: () => null }, json: async () => (Array.isArray(b) ? b.map(one) : one(b)) };
  };
  try { return await L.on('base', fn); } finally { global.fetch = real; }
}
const deadline = () => new L.Deadline(40000);

test('an empty transfer never comes out of the reader', async () => {
  const zero = REAL.poison.logs.find(g => /^0x0+$/.test(g.data));
  assert.equal(L.empty(zero), true);
  assert.equal(L.empty({ ...zero, data: '0x' }), true);
  assert.equal(L.empty({ ...zero, data: '0x5' }), false);
  assert.equal(L.empty({ ...zero, topics: [...zero.topics, '0x1'] }), false);      // an NFT: its number is a topic
  const usdc = await onBase(() => L.logs(72821000, 73700000, [L.T.TRANSFER, L.pad(DEV)], { address: L.A.USDG, deadline: deadline() }));
  assert.deepEqual(new Set(usdc.map(g => L.unpad(g.topics[2]))), new Set([SIDE, CASH]));
  const memo = {}, key = [L.NETS.base.A.USDG, [L.T.TRANSFER, L.pad(DEV)].join(), 73650001, 73700000].join('|');
  memo[key] = [zero];                                     // a reading saved before the rule goes through it too
  const kept = await onBase(() => L.logs(73650001, 73700000, [L.T.TRANSFER, L.pad(DEV)], { address: L.A.USDG, deadline: deadline(), memo }));
  assert.deepEqual(kept, []);
});

test('only who was really paid is linked to the dev, in the coin of the pool too', async () => {
  const dp = { members: { [DEV]: { via: 'seed', hop: 0 } } };
  await onBase(async () => {
    assert.equal(await TOKEN.erc20Funding(dp, 72821000, 73700000, new Set(), deadline(), () => {}, undefined, ANTC), true);
    assert.deepEqual(Object.fromEntries(Object.entries(dp.members).map(([a, m]) => [a, m.via])), { [DEV]: 'seed', [SIDE]: 'usdg', [CASH]: 'usdg', [QCASH]: 'quote' });
    assert.deepEqual(await TOKEN.unproven(dp.members, TOK, ANTC), []);
    dp.members[FAKE] = { via: 'usdg', from: DEV, hop: 1, tx: REAL.poison.transactionHash };      // the fake token of that transaction gives it 5
    assert.deepEqual(await TOKEN.unproven(dp.members, TOK, ANTC), [FAKE]);
  });
});

test('the coin of the pool is only read when it is not read already', () => {
  assert.equal(POOL.coin(ANTC), ANTC);
  for (const q of [null, undefined, '', L.A.NATIVE, L.A.WETH, L.A.USDG, 'x']) assert.equal(POOL.coin(q), null);
});

test('copies of a real address', () => {
  assert.equal(L.alike(SIDE, FAKE), true);
  assert.equal(L.alike(SIDE, CASH), false);
  assert.deepEqual([...L.copies({ [SIDE]: 5, [FAKE]: .00005, [CASH]: 1 })], [FAKE]);
  const ev = [{ k: 'usdg_out', a: SIDE, amt: 5 }, { k: 'usdg_in', a: FAKE, amt: .00005 }, { k: 'usdg_in', a: FAKE, amt: 1 }, { k: 'usdg_in', a: CASH, amt: 1 }, { k: 'usdg_in', a: QCASH, amt: .001 }, { k: 'eth_in', a: CASH, eth: .02 }];
  assert.deepEqual(MAP.dropCrumbs(ev), [[ev[0], ev[3], ev[5]], 3]);
  const free = { k: 'launch', a: SIDE, eth: 0, pct: null };
  assert.deepEqual(MAP.dropCrumbs([{ k: 'swap_in', a: SIDE, amt: 0 }, free]), [[free], 1]);
});

test('the map says the fees, the coin of the pool, and nothing of the fakes', async () => {
  const job = { address: TOK, s: { head: 73700000, mp: { lo: 72279367, hi: 72351367 }, meta: { supply: String(10n ** 27n) }, lp: { quote: ANTC }, deep: {},
    dev: { mint: { block: 72821000, tx: REAL.real.transactionHash, signer: DEV, factory: '0x006da367654a487bb277fe25ff54f0fe0f741377' } } } };
  const c = await onBase(() => MAP.core(job, { deadline: deadline() }, [], { [DEV]: { via: 'seed', hop: 0 }, [SIDE]: { via: 'token', hop: 1 } }, TOKEN.soldIn));
  const said = c.events.filter(e => e.k !== 'launch').map(e => [e.k, e.asset, e.amt, e.pct, e.a]);
  assert.deepEqual(said.find(e => e[0] === 'fee'), ['fee', 'ANTc', 26.723073, 5.5806, '0x006da367654a487bb277fe25ff54f0fe0f741377']);
  assert.deepEqual(said.find(e => e[0] === 'quote_out'), ['quote_out', 'ANTc', 26.723073, undefined, QCASH]);
  assert.equal(c.quote, 'ANTc');
  assert.equal(said.some(e => e[4] === FAKE), false);
  assert.ok(c.crumbs >= 1);
});

test('an address is never called a burn for the letters in it', () => {
  const payer = '0x91121b7c6af1ddeada04923200b5ec86b7ae28e4';      // the launch contract of $MK90
  const page = require('node:fs').readFileSync(require('node:path').join(__dirname, '../scripts/dev_wallet.js'), 'utf8');
  const rule = eval(page.match(/k === "burn" \|\| (\/.*?\/i)\.test\(n\.a\)/)[1]);
  assert.equal(rule.test(payer), false);                  // …ddeada…
  assert.equal(rule.test('0x' + '0'.repeat(36) + 'dead'), true);
  assert.equal(rule.test('0x' + '0'.repeat(40)), true);
});

test('an old map leaves the server without the wallets that were never the dev\'s', () => {
  const { cleanMap } = require('../api/activity.js');
  const old = { token: TOK, dev: DEV, nodes: {}, side: [{ a: SIDE, via: 'token' }, { a: FAKE, via: 'usdg' }], events: [{ k: 'launch', a: CASH, eth: 0, pct: null }, { k: 'usdg_out', a: FAKE, amt: 0 }, { k: 'usdg_out', a: SIDE, amt: 5 }] };
  const m = cleanMap(old, TOK);
  assert.deepEqual([m.side.map(x => x.a), m.events.map(e => e.k), m.crumbs], [[SIDE], ['launch', 'usdg_out'], 1]);
  const now = { ...old, rd: 2 };
  assert.equal(cleanMap(now, TOK), now);                 // a map of today is shown as the robot wrote it
  assert.equal(cleanMap(old, SIDE), null);
});

test('the launchpad that sells for the dev (pool_lp, rule 5): counted, and only that', async () => {
  const LAUNCH = '0x91121b7c6af1ddeada04923200b5ec86b7ae28e4', OTHER = '0x' + '5'.repeat(40), WETH = L.NETS.base.A.WETH;
  const ev = (by, delta, tx) => ({ by, delta, tx, block: 5 }), pay = (f, to, tx) => ({ address: WETH, topics: [L.T.TRANSFER, L.pad(f), L.pad(to)], data: L.hex(10 ** 15), transactionHash: tx, blockNumber: '0x5', logIndex: '0x1' });
  const run = async (evs, rows) => {
    const before = LOGS.length; LOGS.push(...rows); byTx['0x1'] = { logs: [] };
    try { return await onBase(() => POOL.autoSales({ ev: evs }, { tx: '0xlaunch', signer: DEV, block: 1 }, new Set([DEV, SIDE]), 9, WETH, deadline(), {})); } finally { LOGS.length = before; delete byTx['0x1']; }
  };
  const out = [ev(LAUNCH, 9n, '0xlaunch'), ev(LAUNCH, -9n, '0x1')];
  assert.deepEqual((await run(out, [pay(LAUNCH, DEV, '0x1')])).map(g => [g.tx, g.wallet, g.by, g.raw]), [['0x1', DEV, LAUNCH, String(10 ** 15)]]);
  assert.deepEqual(await run(out, [pay(LAUNCH, OTHER, '0x1')]), []);
  assert.deepEqual(await run(out, [pay(OTHER, DEV, '0x1')]), []);
  assert.deepEqual(await run([out[0], ev(OTHER, 9n, '0x0'), ev(OTHER, -9n, '0x1')], [pay(OTHER, DEV, '0x1')]), []);
  assert.ok(TOKEN.VETO.has('DEV_AUTO_SALE'));
  const fs = require('node:fs'), path = require('node:path'), read = f => fs.readFileSync(path.join(__dirname, '..', f), 'utf8');
  for (const [f, n] of [['scripts/scan_queue.js', 2], ['scripts/wallets_v3.js', 2], ['scripts/rejected_map.js', 1], ['api/_card.cjs', 1]]) assert.equal(read(f).split('DEV_AUTO_SALE: [').length - 1, n, f);
});

test('the robots of the house (pool_lp, rule 6): the launch contract that makes most of the trades', () => {
  const c = (n, h, hb) => ({ n, h, hb });
  assert.ok(POOL.house(c(281, 176, 79)) && POOL.house(c(366, 321, 162)) && POOL.house(c(550, 478, 150)));      // $RUNNER, $FROSH, $MCAT
  assert.ok(!POOL.house(c(569, 0, 0)) && !POOL.house(c(85, 49, 49)) && !POOL.house(c(19, 19, 9)));
  const fs = require('node:fs'), path = require('node:path'), read = f => fs.readFileSync(path.join(__dirname, '..', f), 'utf8');
  const py = read('scripts/radar/pool_lp.py').match(/HOUSE_DAYS, HOUSE_MIN, HOUSE_SHARE, HOUSE_SIDE, HOUSE_S = (\S+), (\S+), (\S+), (\S+),/).slice(1).map(Number);
  const js = read('api/_scan_pool.cjs').match(/const HOUSE = \{ DAYS: (\S+), MIN: (\S+), SHARE: (\S+), SIDE: (\S+), NET/).slice(1).map(Number);
  assert.deepEqual(js, py);                                 // one ruler for the robots and for the queue
  assert.equal(POOL.HOUSE.NET, Number(read('scripts/radar/pool_lp.py').match(/^HOUSE_NET = (\S+)/m)[1]));
  assert.ok(POOL.soldOwn({ buy: .2552, sell: .3315 }) && !POOL.soldOwn({ buy: .7518, sell: .6997 }) && !POOL.soldOwn(null) && TOKEN.VETO.has('HOUSE_SOLD'));      // rule 7: $RUNNER, $MCAT
  for (const code of ['HOUSE_BOTS', 'HOUSE_SOLD', 'FELL_SINCE_FOUND']) for (const [f, n] of [['scripts/scan_queue.js', 2], ['scripts/wallets_v3.js', 2], ['scripts/rejected_map.js', 1], ['api/_card.cjs', 1]]) assert.equal(read(f).split(code + ': [').length - 1, n, f + ' ' + code);
});

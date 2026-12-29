'use strict';
// The launch window read by old state (api/_scan_sends.cjs) gives the same wallets as reading every block (22/12/2026).
const test = require('node:test');
const assert = require('node:assert');
const L = require('../api/_scan_lib.cjs');
const S = require('../api/_scan_sends.cjs');
const T = require('../api/_scan_token.cjs');

const A = n => '0x' + n.toString(16).padStart(40, 'a');
const DEV = A(1), FUND = A(2), SIB = A(3), SIDE = A(4), SIDE2 = A(5), SHOP = A(6), BUSY = A(7), POOL = A(8), LO = 10000, HI = 14000, E15 = 10n ** 15n;
// [block, from, to, value in 0.001 ETH]
const TXS = [[10000, FUND, DEV, 900], [10050, FUND, SIB, 40], [10400, DEV, SIDE, 100], [10401, DEV, SIDE, 7], [10402, DEV, POOL, 0], [11111, DEV, BUSY, 3], [11500, SIDE, SIDE2, 50],
  [12000, SIDE2, DEV, 10], [13999, DEV, SHOP, 5], [14000, DEV, SIDE2, 1], [14001, DEV, A(9), 1], ...Array.from({ length: 14 }, (_, i) => [11200 + i, BUSY, A(100 + i), 1])];

const word = a => a.slice(2).padStart(64, '0'), call = list => '0x24856bc3' + word('0x40') + word('0x' + list.length) + list.map(word).join('');
function chain(o = {}) {
  const txs = o.txs || TXS, keep = { batch: L.batch, codeKinds: L.codeKinds }, seen = { blocks: 0 };
  const at = (a, b) => txs.reduce((s, [n, f, t, v, x4]) => (n > b ? s : [s[0] + (f === a), s[1] + (t === a ? BigInt(v) * E15 : 0n) + (x4 && x4[a] ? BigInt(x4[a]) * E15 : 0n) - (f === a ? BigInt(v) * E15 + 1n : 0n)]), [0, txs.some(x => x[1] === a) && !(o.empty || []).includes(a) ? 10n ** 21n : 0n]);          // whoever signs had money; the others start empty
  L.batch = async (calls, opt = {}) => calls.map(([m, p]) => {
    if (m === 'eth_getBlockByNumber') {
      seen.blocks++;
      const n = Number(p[0]);
      return { transactions: txs.filter(x => x[0] === n && !(o.hide && x[2] === o.hide)).map(([, f, t, v, x4]) => ({ from: f, to: t, value: '0x' + (BigInt(v) * E15).toString(16), type: '0x2', hash: '0x' + n, input: x4 ? call(Object.keys(x4)) : '0x' })) };
    }
    if (m === 'eth_getTransactionReceipt') return { logs: (o.trades || []).includes(p[0]) ? [{ topics: ['0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef'] }] : [] };
    const b = p[1] === 'latest' ? 1e9 : Number(p[1]), s = at(p[0], b);
    if (o.lie && opt.urls && opt.urls[0] === S.URLS[1]) return '0x1';
    if (o.down && opt.urls) return null;
    return '0x' + (m === 'eth_getBalance' ? s[1] : s[0]).toString(16);
  });
  L.codeKinds = async list => Object.fromEntries(list.map(a => [a, a === POOL ? 'contract' : 'eoa']));
  return { seen, back: () => Object.assign(L, keep) };
}
async function scan(full, o) {
  process.env.SCAN_FULL_WINDOW = full ? '1' : '';
  const c = chain(o), job = { address: A(50), s: { head: 20000, dev: { mint: { block: 12000, signer: DEV, tx: '0x1' }, cluster: { [DEV]: 0 } }, deep: { status: null } } };
  const dp = job.s.deep;
  Object.assign(dp, { phase: full ? 'scan' : 'fast', lo: LO, hi: HI, cursor: LO, dev: DEV, infra: [A(50)], tracked: { [DEV]: [0, 0, 'seed'] }, rows: [], fan: {}, back: [], pass: null });
  try {
    assert.equal(await T.deepScan(job, { deadline: new L.Deadline(60000) }), true);
    const g = await T.ethCluster([DEV], DEV, dp.rows, new Set(dp.infra));
    return { g, dp, blocks: c.seen.blocks };
  } finally { c.back(); delete process.env.SCAN_FULL_WINDOW; }
}

test('same wallets, same services and same dev rows as the full read, with a few blocks', async () => {
  const fast = await scan(false), full = await scan(true);
  assert.equal(fast.dp.method, 'state');
  assert.deepEqual(fast.g, full.g);
  // The full read can repeat a row in its second pass (a wallet paid again later by a closer one): compared once each.
  const mine = r => [...new Set(r.dp.rows.filter(x => x[1] === DEV || x[2] === DEV).map(String))].sort();
  assert.deepEqual(mine(fast), mine(full));
  assert.deepEqual(Object.keys(fast.g.members).sort(), [DEV, FUND, SIB, SIDE, SIDE2, SHOP].sort());       // BUSY paid 14 wallets: a service
  assert.ok(fast.blocks < 60 && full.blocks > 3900, fast.blocks + ' / ' + full.blocks);
});

test('the two nodes disagree, or a transaction the nonce counts is missing: every block is read instead', async () => {
  for (const o of [{ lie: true }, { down: true }]) {
    const r = await scan(false, o);
    assert.ok(r.dp.slow && !r.dp.method);
    assert.ok(r.g.members[SIDE] && r.g.members[SIB]);
  }
  assert.match((await scan(false, { hide: SHOP })).dp.slow, /transactions missing/);
});

test('a wallet found only in the second pass of the full read keeps the fan-out of its later sends (the $Mike case)', async () => {
  // MID paid HUB before the dev paid MID, and HUB then paid 14 wallets: HUB is a service, not a wallet of the dev.
  const MID = A(20), HUB = A(21);
  const txs = [[10500, MID, HUB, 30], ...Array.from({ length: 14 }, (_, i) => [10600 + i, HUB, A(200 + i), 1]), [13000, DEV, MID, 30]];
  for (const full of [false, true]) {
    const r = await scan(full, { txs });
    assert.deepEqual(Object.keys(r.g.members).sort(), [DEV, MID].sort(), full ? 'full' : 'fast');
  }
});

test('money inside a contract: who paid the dev that way, who else was paid with it, and whom the dev paid (the launches of 18/12/2026)', async () => {
  const PAYER = A(30), SIDE3 = A(31), KID = A(32), SEEN = A(33), BOT = A(34), OTHER = A(35), SAFE = A(36), BABY = A(37), DROP = POOL;
  const txs = [[10001, OTHER, BOT, 9000], [10002, OTHER, SAFE, 9000], [10900, PAYER, DROP, 3170, { [DEV]: 10, [SIDE3]: 3110 }], [11800, DEV, DROP, 40, { [KID]: 30, [SEEN]: 0, [SAFE]: 1 }], [11900, DEV, DROP, 1000, { [BOT]: 200, [BABY]: 20 }]];
  const r = await scan(false, { txs, trades: ['0x11900'] });
  assert.deepEqual(Object.fromEntries(Object.entries(r.g.members).map(([a, m]) => [a, m.via])), { [DEV]: 'seed', [KID]: 'eth', [BABY]: 'eth', [PAYER]: 'funder', [SIDE3]: 'sibling' });
  assert.equal(r.g.members[SIDE3].eth, 3.11);                  // SEEN is only mentioned; BOT and SAFE got the fee of a service
  assert.deepEqual(S.named('0x24856bc3' + word('0x40') + word(DEV) + word('0xde0b6b3a7640000')), [DEV]);
});

// $SKRIMP (29/12/2026): HAND gave money to PIPE, a new wallet; PIPE split it between the dev and two more, and these two gave theirs to the dev
const HAND = A(20), PIPE = A(21), KID1 = A(22), KID2 = A(23), PAL = A(24), LAUNCH = 10700;
const SKRIMP = [[9000, HAND, PAL, 5], [10100, HAND, PIPE, 91], [10130, PIPE, DEV, 30], [10140, PIPE, KID1, 30], [10150, PIPE, KID2, 30], [10300, KID1, DEV, 20], [10400, KID2, DEV, 29], [10900, HAND, PAL, 18]];
const all = async list => Object.fromEntries(list.map(a => [a, 'eoa'])), few = async list => Object.fromEntries(list.map(a => [a, a === BUSY ? 5000 : 9]));
const fill = async (txs, payers = [[PIPE, 10130]], o = {}) => {
  const c = chain({ txs, empty: [PIPE], ...o });
  try { return await L.on('ink', () => S.filled(payers, LO, HI, { kinds: L.codeKinds, nonces: few, infra: new Set() })); } finally { c.back(); }
};

test('whoever filled an empty wallet that paid the dev is the one that paid him', async () => {
  const got = await fill(SKRIMP);
  assert.deepEqual(got.map(x => [x.a, x.from, x.block, x.eth]), [[HAND, PIPE, 10100, 0.091]]);
  assert.deepEqual(got[0].rows.map(r => r[2]), [PIPE, PAL]);                      // and who else it paid in the window, not before it
});

test('a payer with a life of its own, a service, a contract and a drop of money are nobody behind the dev', async () => {
  const lived = Array.from({ length: 6 }, (_, i) => [10102 + i, PIPE, SHOP, 0]);
  assert.deepEqual(await fill([...SKRIMP, ...lived]), []);                        // it had signed other things before it paid
  assert.deepEqual(await fill(SKRIMP, [[PIPE, 10130]], { empty: [] }), []);       // it had money of its own
  assert.deepEqual(await fill(SKRIMP.map(x => x.map(v => (v === HAND ? BUSY : v)))), []);        // an exchange
  assert.deepEqual(await fill(SKRIMP.map(x => x.map(v => (v === HAND ? POOL : v)))), []);        // a contract
  const drop = [[10099, PAL, PIPE, 1], ...SKRIMP];                               // anybody can send a cent to a wallet to stain a token
  assert.deepEqual((await fill(drop)).map(x => x.a), [HAND]);
  const wide = Array.from({ length: 12 }, (_, i) => [10500 + i, HAND, A(200 + i), 1]);
  assert.deepEqual(await fill([...SKRIMP, ...wide]), []);                         // it pays many: a service
});

test('the money of the launch ties a wallet to the dev; a friend that only got tokens is not tied', () => {
  const rows = SKRIMP.map(([b, f, t, v]) => [b, f, t, '0x' + (BigInt(v) * E15).toString(16)]), mem = { [DEV]: { via: 'seed' }, [KID1]: { via: 'seed' }, [KID2]: { via: 'seed' }, [PAL]: { via: 'seed' }, [PIPE]: { via: 'funder' } };
  assert.deepEqual([...T.kin(rows, mem, DEV, LAUNCH)].sort(), [KID1, KID2, PIPE].sort());
  assert.deepEqual([...T.kin([[LAUNCH + 1, PAL, DEV, '0x1']], mem, DEV, LAUNCH)], []);         // money after the launch pays for nothing
  assert.ok(T.VETO.has('DEV_SAME_HAND') && T.HANDED > 0);
});

test('every screen says why, and the robots know it is for good', () => {
  const read = f => require('node:fs').readFileSync(require('node:path').join(__dirname, '..', f), 'utf8');
  for (const [f, n] of [['scripts/scan_queue.js', 2], ['scripts/wallets_v3.js', 2], ['scripts/rejected_map.js', 1], ['api/_card.cjs', 1]]) assert.equal(read(f).split('DEV_SAME_HAND: [').length - 1, n, f);
  assert.match(read('scripts/radar/top10.py'), /PERMANENT = .*'DEV_SAME_HAND'/);
  const py = read('scripts/radar/deep_dev.py'), js = read('api/_scan_sends.cjs') + read('api/_scan_token.cjs'), num = (s, r) => r.exec(s).slice(1).map(Number);
  assert.deepEqual(num(js, /const FEW = (\d+), PIPES = (\d+)/), num(py, /PIPES, PIPE_TXS, PIPE_DAYS = (\d+), (\d+), \d+/).reverse());
  assert.deepEqual(num(js, /const FUNDER_DAYS = (\d+)/), num(py, /PIPE_DAYS = \d+, \d+, (\d+)/));
  assert.deepEqual(num(js, /const HANDED = ([\d.]+)/), num(py, /\nHANDED = ([\d.]+)/));
});

'use strict';
// Ink (28/12/2026): the third network of the site. Nobody answers for the contracts there, so the queue reads the code itself and tries a
// real sale with real holders; the lists of its robot reach the page field by field; and one address is one wallet, on every network.
const test = require('node:test');
const assert = require('node:assert/strict');
const L = require('../api/_scan_lib.cjs');
const EVM = require('../api/_scan_evm.cjs');
const T = require('../api/_scan_token.cjs');
const LINKS = require('../api/_scan_links.cjs');
const activity = require('../api/activity.js');

const A = n => '0x' + n.toString(16).padStart(40, '0');
const swap = async (obj, fn) => {
  const keep = Object.fromEntries(Object.keys(obj).map(k => [k, L[k]]));
  Object.assign(L, obj);
  try { return await fn(); } finally { Object.assign(L, keep); }
};
// a dispatcher that compares these selectors: PUSH4 sel, EQ
const code = (...names) => '0x' + names.map(n => '63' + EVM.sel(n).slice(2) + '14').join('') + '00';
const ERC20 = ['transfer(address,uint256)', 'balanceOf(address)', 'totalSupply()'];

test('Ink: its own chain, dollars, explorer and V4 vaults (two), next to the others', async () => {
  assert.deepEqual(L.CHAINS, ['robinhood', 'base', 'ink']);
  await L.on('ink', async () => {
    assert.equal(L.CHAIN_ID, 57073);
    assert.equal(L.vaults().length, 2);
    assert.equal(L.EXPLORERS.ink, 'https://explorer.inkonchain.com');
  });
  assert.equal(L.vaults().length, 1);
});

test('the code: the name of a function says what it lets somebody do', () => {
  for (const [f, why] of [['pause()', 'TRANSFER_PAUSABLE'], ['setTradingEnabled(bool)', 'TRANSFER_PAUSABLE'], ['addBlacklist(address)', 'BLACKLIST'], ['blockAccount(address)', 'BLACKLIST'], ['isBot(address)', 'BLACKLIST'], ['setBots(address[],bool)', 'BLACKLIST'], ['freezeAccount(address)', 'BLACKLIST'], ['isFrozen(address)', 'BLACKLIST'],
       ['mint(address,uint256)', 'MINTABLE_BY_OWNER'], ['setSellTax(uint256)', 'TAX_MODIFIABLE'], ['upgradeTo(address)', 'UPGRADEABLE_PROXY'], ['burn(address,uint256)', 'OWNER_CAN_CHANGE_BALANCE']]) assert.equal(EVM.powerOf(f), why, f);
  for (const f of ['transfer(address,uint256)', 'burn(uint256)', 'mintingFinished()', 'setFeeReceiver(address)', 'blockNumber()', 'setTokenURI(string)', 'robot()', 'bottom()', 'bandwidth()']) assert.equal(EVM.powerOf(f), null, f);
});

test('the code: a power counts while somebody can use it, and not after the owner was burned', async () => {
  const read = (names, owner) => L.on('ink', () => swap({
    call: async (m, p) => m === 'eth_getCode' ? code(...ERC20, ...names) : m === 'eth_call' && p[0].data === EVM.sel('owner()') ? L.pad(owner) : null,
    batch: async c => c.map(() => '0x' + '0'.repeat(64)), fetchJson: async () => ({ result: { function: { [EVM.sel('pause()')]: [{ name: 'pause()' }] } } }),
  }, () => EVM.readCode(A(1), 0)));
  assert.deepEqual((await read(['owner()', 'pause()'], A(9))).bad, ['TRANSFER_PAUSABLE']);
  assert.deepEqual((await read(['owner()', 'pause()'], A(0))).bad, []);
  assert.deepEqual((await read(['owner()'], A(9))).bad, []);
  assert.deepEqual((await read(['owner()', 'somethingNobodyKnows(uint256)'], A(9))).bad, ['CONTRACT_UNREAD']);     // never passes unread
});

// $PRIM and $GPU, refused by mistake (1/1/2027)
test('the code: freezing the art of a token is not blocking a wallet', () => {
  for (const f of ['freezeRenderer()', 'rendererFrozen()', 'freezeMetadata()', 'isMetadataFrozen()', 'metadata_frozen()', 'freezeBaseURI()', 'freezeTokenURI(uint256)', 'freezeArt()']) assert.equal(EVM.powerOf(f), null, f);
  for (const f of ['freeze(address)', 'freeze()', 'frozen(address)', 'freezeAccount(address)', 'freezeRenderer(address)', 'freezeParty(address)', 'freezeTransfers()', 'accountFrozen(address)', 'isFrozen(address)']) assert.equal(EVM.powerOf(f), 'BLACKLIST', f);
});

test('the code: a number compared in a sum is not a function; whatever decides where to go is', () => {
  const s = (code, k) => [...EVM.scanCode(code)[k]];
  assert.deepEqual(s('0x8404633b9aca001490151715', 'sums'), ['0x3b9aca00']);                   // x * 1e9 / x == 1e9, of $GPU
  assert.deepEqual(s('0x8404633b9aca001490151715', 'sels'), []);
  assert.deepEqual(s('0x80633b9aca0014610100575b', 'sels'), ['0x3b9aca00']);                   // the same number in the list of functions
  assert.deepEqual(s('0x8063a9059cbb1490', 'sels'), ['0xa9059cbb']);                           // not a round number: it counts as a function, as before
});

test('the code: a "mint..." that only answers makes no tokens, and one that writes still counts', async () => {
  const MINE = ['owner()', 'mintTimeOf(uint256)', 'mint(address,uint256)'], word = n => '0x' + n.toString(16).padStart(64, '0');
  const read = (names, said) => L.on('ink', () => swap({
    call: async (m, p) => m === 'eth_getCode' ? code(...ERC20, ...names) : p[0].data === EVM.sel('owner()') ? L.pad(A(9)) : p[2] ? said(p[0].data, p[2]) : null,
    batch: async c => c.map(() => word(0)), fetchJson: async () => ({ result: { function: Object.fromEntries(names.map(n => [EVM.sel(n), [{ name: n }]])) } }),
  }, () => EVM.readCode(A(1), 0)));
  const real = (d, over) => { assert.deepEqual(Object.keys(over), [A(9)]); return word(d.includes(EVM.sel('mintTimeOf(uint256)').slice(2)) ? 32 : 0); };      // asked from the address of the owner; who writes gives nothing back
  assert.deepEqual((await read(MINE.slice(0, 2), real)).bad, []);
  assert.deepEqual((await read(MINE, real)).powers, { MINTABLE_BY_OWNER: ['mint(address,uint256)'] });
  assert.deepEqual((await read(MINE.slice(0, 2), () => word(0))).bad, ['MINTABLE_BY_OWNER']);   // the name alone proves nothing
  assert.deepEqual((await read(MINE.slice(0, 2), () => null)).bad, ['CONTRACT_UNREAD']);        // the node did not say: not a fault, and it does not pass
});

test('the sale: a holder whose lock he can undo alone is not blocked; any other one is', async () => {
  const PROBE = require('../api/_probe.json'), tok = A(1), me = A(5), nft = A(6), LOCK = EVM.sel('lock(uint256[])'), OPEN = EVM.sel('unlock(uint256[])'), w = n => BigInt(n).toString(16).padStart(64, '0');
  const ids = n => w(32) + w(1) + w(n), undo = { [LOCK]: [OPEN, 'uint256[]'] }, out = step => '0x' + [32, 0, 0, 0, 0, 1, 1, step === 4 ? 7 : 0, step, 288, 0].map(w).join('');
  const free = (o = {}) => { let asked = null; return L.on('ink', () => swap({
    head: async () => 100,
    logs: async (a, b, t, x) => x.address === nft ? [{ topics: [L.T.TRANSFER, L.pad(A(8)), L.pad(me), '0x' + w(1201)], blockNumber: '0x5', transactionHash: '0x1' }]
      : t[0] ? (o.nft ? [{ topics: [L.T.TRANSFER, L.pad(A(8)), L.pad(me)], blockNumber: '0x5', transactionHash: '0x1' }] : []) : o.signed ? [{ topics: ['0x' + w(77), L.pad(me)], blockNumber: '0x6', transactionHash: '0x2' }] : [],
    batch: async c => c.map(([m]) => m === 'eth_getTransactionByHash' ? { from: o.by || me, to: tok, input: LOCK + ids(33) } : { logs: [{ address: nft, topics: [L.T.TRANSFER, L.pad(A(8)), L.pad(me), '0x' + w(1201)] }] }),
    call: async (m, p) => { asked = p[0]; return out(o.works === false ? 2 : 4); },
  }, () => EVM.canFree(tok, me, '0x12345678', { undo: o.pair === false ? {} : undo, born: 1 }))).then(r => [!!r, asked && asked.from === me && asked.data.startsWith(PROBE.undo) ? [33, 1201].filter(n => asked.data.includes(OPEN.slice(2) + ids(n))) : null]); };
  assert.deepEqual(await free({ signed: 1 }), [true, [33]]);                   // he locked it himself: undone with the same arguments
  assert.deepEqual(await free({ nft: 1 }), [true, [1201]]);                    // he bought a piece that was already locked
  assert.deepEqual(await free({ signed: 1, works: false }), [false, [33]]);    // unlocking does not free him: blocked
  assert.deepEqual(await free({ signed: 1, by: A(9) }), [false, null]);        // somebody else locked him
  assert.deepEqual(await free({}), [false, null]);                             // nothing of his is locked: blocked by the contract
  assert.deepEqual(await free({ signed: 1, pair: false }), [false, null]);     // a contract with no way to undo it
});

test('the code: a clone that always runs the same contract is fine; code from an unknown address is not read as safe', () => {
  const to = 'ab'.repeat(20);
  assert.equal(EVM.cloneOf('0x363d3d373d3d3d363d73' + to + '5af43d82803e903d91602b57fd5bf3'), '0x' + to);
  assert.equal(EVM.cloneOf('0x3660008037600080366000600054' + '5af4' + '3d6000803e3d6000f3'), null);        // the address comes from the storage
  assert.equal(EVM.scanCode('0x6000545af4').delegate, true);
});

test('what was not read is never a fault and never passes', () => {
  for (const c of ['CONTRACT_UNREAD', 'SELL_TEST_UNREAD']) assert.ok(T.UNREAD.has ? T.UNREAD.has(c) : T.UNREAD[c] || T.UNREAD.includes(c), c);
  for (const c of ['HONEYPOT', 'BLACKLIST', 'MINTABLE_BY_OWNER']) assert.ok(T.VETO.has ? T.VETO.has(c) : T.VETO.includes(c), c);
});

test('the wallets of the site in a token: how much of what they bought they already sold', () => {
  const [w] = LINKS.SITE.keys(), W = require('../api/_scan_wallet.cjs'), tok = A(7), keep = W.makePricer;
  const row = (h, from, to, v) => [1, 0, h, tok, from, to, '0x' + v.toString(16)];
  W.makePricer = () => ({ legs: () => [[tok, 1, A(8), 1]], usdPrice: () => 1 });
  try {
    const s = { meta: { [tok]: { dec: 0 } }, times: { 5: 1000, 6: 2000 }, rc: { a: { ok: 1, from: w, block: 5, logs: [] }, b: { ok: 1, from: w, block: 6, logs: [] } }, rows: [row('a', A(3), w, 100), row('b', w, A(3), 25)] };
    const [p] = LINKS.positions(tok, s, 1, 1e6, { [w]: 75 });
    assert.deepEqual([p.u, p.s, p.q, p.h, p.bq], [100, 25, .25, 75, undefined]);
  } finally { W.makePricer = keep; }
});

test('activity: the networks of each wallet and the sale test reach the page, cleaned', () => {
  const life = activity.cleanLife({ version: 1, at: 1, eth: 2000, count: {}, w: { [A(5)]: { k: 'on', c: 10, nt: { robinhood: [3, 1.5], ink: [7, 20], solana: [1, 1], base: ['x', 0] } } }, moves: [], eyes: {} });
  assert.deepEqual(life.w[A(5)].nt.ink, [7, 20]);
  assert.equal(life.w[A(5)].nt.solana, undefined);
  const top = activity.cleanTop({ version: 1, at: 1, list: [{ token: A(6), sym: '$X', g: { dev: 'CLEAN', sl: 9, ts: [6, 6] } }, { token: A(7), sym: '$Y', g: { dev: 'CLEAN', ts: '<b>' } }], rejected: [], events: [] });
  assert.deepEqual(top.list[0].g.ts, [6, 6]);
  assert.equal(top.list[1].g.ts, undefined);
});

test('who trades it: read on the chain, buys and sales by the side of the token, who signed counted; unread is null, never "nobody"', async () => {
  const L = require('../api/_scan_lib.cjs'), TR = require('../api/_scan_trades.cjs'), POOL = require('../api/_scan_pool.cjs');
  const pool = '0x' + 'a1'.repeat(20), tok = A(7), now = Math.floor(Date.now() / 1000), w = n => BigInt.asUintN(256, BigInt(n)).toString(16).padStart(64, '0');
  // the token is the second coin of a V3 pool: into the pool (+) = a sale, out of it (-) = a buy
  const row = (h, b, a0, a1) => ({ transactionHash: h, blockNumber: '0x' + b.toString(16), logIndex: '0x1', topics: [L.T.SWAP_V3], data: '0x' + w(a0) + w(a1) });
  const keep = { call: L.call, logs: L.logs, batch: L.batch, blockTimes: L.blockTimes }; let miss = 0;
  Object.assign(L, { call: async () => L.pad(A(3)), logs: async (lo, hi) => [row('0xaa', 1000, -5n, 10n ** 18n), row('0xbb', 990, 5n, -2n * 10n ** 18n)].filter(r => parseInt(r.blockNumber, 16) >= lo && parseInt(r.blockNumber, 16) <= hi),
    batch: async c => c.map((x, i) => (miss ? null : { from: A(20 + i) })), blockTimes: async bs => Object.fromEntries(bs.map(b => [b, now - 60])) });
  try {
    const r = await TR.read({ pool, token: tok, quote: A(3), priceUsd: 3, decimals: 18, createdAt: now - 9e5, head: 1000 });
    assert.deepEqual(r.rows.map(x => [x.kind, x.usd, x.from]), [['sell', 3, A(20)], ['buy', 6, A(21)]]);
    miss = 1; assert.equal(await TR.read({ pool, token: tok, quote: A(3), priceUsd: 3, createdAt: now - 9e5, head: 1000 }), null);
  } finally { Object.assign(L, keep); }
});

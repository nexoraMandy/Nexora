// One hand behind the wallets that trade a token (api/_scan_trades.cjs, 28/12/2026): 11,802 wallets of Ink fed by a single one made 27 tokens look like winners.
const {test} = require('node:test');
const assert = require('node:assert/strict');
const L = require('../api/_scan_lib.cjs');
const {oneHand} = require('../api/_scan_trades.cjs');
const TOKEN = require('../api/_scan_token.cjs');
const wallet = i => '0x' + i.toString(16).padStart(40, '0'), HEAD = 1000;
// a small chain: wallet i got its first money in block 100 + i, from payer(i)
function chain(payer, {nonce = 40, code = '0x', inside = false} = {}) {
  const born = a => 100 + parseInt(a.slice(2), 16);
  L.head = async () => HEAD;
  L.batch = async calls => calls.map(([m, p]) => {
    if (m === 'eth_getBalance') return parseInt(p[1], 16) >= born(p[0]) ? '0x1' : '0x0';
    if (m === 'eth_getTransactionCount') return p[1] === 'latest' ? '0x' + nonce.toString(16) : '0x0';
    if (m === 'eth_getCode') return code;
    const i = parseInt(p[0], 16) - 100, w = wallet(i);
    return {transactions: [inside ? {to: wallet(9999), value: '0x5', input: '0xe63d38ed' + w.slice(2).padStart(64, '0'), from: payer(i)} : {to: w, value: '0x5', input: '0x', from: payer(i)}]};
  });
}
const rows = n => Array.from({length: n}, (_, i) => ({at: 5000 + i, kind: 'sell', from: wallet(i + 1), usd: 5}));
const keep = {head: L.head, batch: L.batch};
test('one hand fed most of the wallets that trade it', async () => {
  chain(i => i % 5 ? wallet(7777) : wallet(8000 + i));
  assert.deepEqual(await oneHand(rows(20)), {n: 20, k: 16, by: wallet(7777)});
  chain(() => wallet(7777), {inside: true});                                   // paid through a contract that divides the money
  assert.equal((await oneHand(rows(20))).by, wallet(7777));
});
test('a bridge, a contract, different hands and few wallets are not a farm', async () => {
  chain(() => wallet(7777), {nonce: 1051246}); assert.equal((await oneHand(rows(20))).by, null);
  chain(() => wallet(7777), {code: '0x6080'}); assert.equal((await oneHand(rows(20))).by, null);
  chain(i => wallet(8000 + i)); assert.equal((await oneHand(rows(20))).by, null);
  chain(() => wallet(7777)); assert.equal((await oneHand(rows(6))).by, null);
  chain(() => wallet(7777)); L.batch = async c => c.map(() => null); assert.equal(await oneHand(rows(20)), null);        // not read: nothing is said
  Object.assign(L, keep);
});
test('the farm is a veto of the filter', () => {
  const now = Date.now() / 1000, tr = {last: now - 60, rows: rows(40).map((r, i) => ({...r, at: now - i}))};
  assert.ok(!TOKEN.tradeReasons({...tr, hand: {n: 24, k: 3, by: null}}, new Set()).includes('WALLET_FARM'));
  assert.ok(TOKEN.tradeReasons({...tr, hand: {n: 24, k: 24, by: wallet(7777)}}, new Set()).includes('WALLET_FARM'));
  assert.ok(TOKEN.VETO.has('WALLET_FARM'));
});

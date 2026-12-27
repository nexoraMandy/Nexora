'use strict';
// What the server tells the TVs while it works (27/12/2026): a few letters, only what was really read, and none of the method.
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const L = require('../api/_scan_lib.cjs');
const T = require('../api/_scan_token.cjs');
const W = require('../api/_scan_wallet.cjs');

const A = n => '0x' + n.toString(16).padStart(40, '0');
const WALLET = A(7), DEV = A(1), E1 = A(2), E2 = A(3), FUNDER = A(4);

test('wallet: the half days of the 30 days, in and out, oldest first, one letter each', () => {
  const s = { start: 0, end: 5999, rows: [[0, 0, '0xa', 't', A(9), WALLET], [10, 0, '0xa', 't', A(9), WALLET], [20, 0, '0xb', 't', A(9), WALLET], [5999, 0, '0xc', 't', WALLET, A(9)]] };
  const v = W.tape(WALLET, s);
  assert.equal(v.i.length, 60); assert.equal(v.o.length, 60);
  assert.equal(v.i[0], '2');                                   // two transactions, not three transfers
  assert.equal(v.i.slice(1), '0'.repeat(59));
  assert.equal(v.o, '0'.repeat(59) + '1');
});

test('wallet: while only what came in was read, nothing is said about what went out; nothing read = nothing sent', () => {
  const v = W.tape(WALLET, { start: 0, end: 100, inRows: [[50, 0, '0xa', 't', A(9), WALLET]] });
  assert.ok(v.i && !('o' in v));
  assert.equal(W.tape(WALLET, {}), null);
  assert.equal(W.tape(WALLET, { inRows: [], start: 5, end: 5 }), null);
});

test('wallet: a busy half day stops at the last letter', () => {
  const rows = Array.from({ length: 80 }, (_, i) => [1, 0, '0x' + i, 't', A(9), WALLET]);
  assert.equal(W.tape(WALLET, { start: 0, end: 5999, inRows: rows }).i[0], 'z');
});

test('token: the trades in order, the sale of the group marked, the size on a log scale', () => {
  const rows = [{ at: 3, kind: 'sell', from: E1, usd: 100 }, { at: 1, kind: 'buy', from: A(20), usd: 0 }, { at: 2, kind: 'sell', from: A(21), usd: 9 }];
  assert.equal(T.tape({ trades: { rows } }, new Set([E1])).t, 'b0s7De');
  const many = T.tape({ trades: { rows: Array.from({ length: 300 }, (_, i) => ({ at: i, kind: 'buy', from: A(20), usd: 1e9 })) } }, new Set()).t;
  assert.equal(many.length, 96); assert.equal(many.slice(-2), 'bz');
});

test('token: the group of the dev, how each wallet is linked, where in the window, and who sold', () => {
  const s = { dev: { dev: DEV, devStatus: 'CLEAN', mint: { block: 150 } }, deep: { lo: 100, hi: 199, members: { [DEV]: { via: 'seed' }, [E1]: { via: 'eth', block: 100 }, [E2]: { via: 'eth', block: 199 }, [FUNDER]: { via: 'funder', block: 125 } }, sold: [{ wallet: E2 }] } };
  const v = T.tape(s, new Set([DEV]));
  assert.equal(v.m, 'i');                                      // the launch, half way
  assert.equal(v.g, 'di.' + 'ez!' + 'e0.' + 'f9.');            // whoever sold comes right after the dev
});

test('token: a big group is cut, but the dev and who sold always stay in the picture', () => {
  const members = { [DEV]: { via: 'seed' } };
  for (let i = 0; i < 90; i++) members[A(100 + i)] = { via: 'token', block: i };
  const v = T.tape({ dev: { dev: DEV, mint: { block: 5 } }, deep: { lo: 0, hi: 99, members, sold: [{ wallet: A(189) }] } }, new Set([DEV]));
  assert.equal(v.g.length, 28 * 3); assert.ok(v.g.startsWith('d1.t') && v.g.slice(3, 6).endsWith('!'));
});

test('token: the wallets of the site only by the first letters, with who still holds; nothing read = nothing sent', () => {
  const v = T.tape({ lk: { links: [{ a: '0xabcdef0123456789abcdef0123456789abcdef01', h: 3 }, { a: '0x1234567890123456789012345678901234567890', h: 0 }] } }, new Set());
  assert.equal(v.l, 'abcdef01!12345678.');
  assert.equal(T.tape({}, new Set()), null);
});

test('live() carries the drawing next to the phases, small enough to be saved every few seconds', () => {
  const members = { [DEV]: { via: 'seed' } }; for (let i = 0; i < 200; i++) members[A(100 + i)] = { via: 'token', block: i };
  const rows = Array.from({ length: 300 }, (_, i) => ({ at: i, kind: i % 3 ? 'buy' : 'sell', from: A(100 + i % 40), usd: i }));
  const job = { address: A(50), kind: 'token', status: 'running', stage: 'deep', s: { dev: { dev: DEV, mint: { block: 5 }, cluster: [DEV] }, deep: { lo: 0, hi: 99, members }, trades: { rows } }, ts: {} };
  const o = T.live(job);
  assert.ok(o.v && o.v.t && o.v.g && Array.isArray(o.ph));
  assert.ok(JSON.stringify(o.v).length < 320, String(JSON.stringify(o.v).length));
});

test('the page says nothing of the method and never writes to another module', () => {
  const js = fs.readFileSync(path.join(__dirname, '../scripts/tv_live.js'), 'utf8').split('\n').filter(l => !/^\s*\/\//.test(l)).join('\n');
  for (const w of [/\bweights?\b/i, /\bpesos?\b/i, /minScore|MIN_SCORE/, /Math\.random/]) assert.doesNotMatch(js, w);   // no invented movement
  assert.ok(L.T.TRANSFER);
});

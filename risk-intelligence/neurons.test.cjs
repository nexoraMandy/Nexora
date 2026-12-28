'use strict';
// The neurons (27/12/2026, scripts/neurons.js): the owner's rule is that nothing on that screen is invented. The model is built here from a small feed.
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const read = f => fs.readFileSync(path.join(__dirname, '..', 'scripts', f), 'utf8');
const A = n => '0x' + n.toString(16).padStart(8, '0') + '0'.repeat(32);

function screen(events, holds) {
  const now = Math.floor(Date.now() / 1000), noop = () => {}, wallets = [1, 2, 3, 4].map(i => ({ full: A(i), a: A(i).slice(0, 6), rank: i, s: 70, net: i === 4 ? 'base' : 'robinhood', off: i === 3 }));
  const box = { self: {}, performance: { now: () => 1000 }, location: { hash: '' }, document: { addEventListener: noop }, setTimeout: noop, setInterval: noop, clearInterval: noop, NXWLS: {}, NXWL: { still: {} },
    ee: wallets, te: [{ full: A(100), sym: '$GOOD', id: 'g' }, { full: A(101), sym: '$OUT', id: 'o' }], nxV3LiveFail: t => t.sym === '$OUT' ? 'buys' : '', nxV3T: a => a, nxWlH: (s, i) => ((String(s).length * 7 + i * 13) % 97) / 97, nxWlAgo: () => '1 h ago', nxV3Usd: v => '$' + v,
    nxV3Act: { data: { events: events.map(e => ({ usd: 10, symbol: 'X', tx: '0x' + e.at + e.wallet, ...e, at: now - e.at })), holds, updatedAt: new Date().toISOString() } } };
  box.window = box.self; vm.createContext(box); vm.runInContext(read('neurons.js') + '\nglobalThis.N = NXNU; globalThis.D = nxNuData; globalThis.L = nxNuLay;', box);
  return box;
}

test('one pulse for each trade of an active wallet, in the real order, and nothing else', () => {
  const s = screen([{ at: 100, wallet: A(1), token: A(100), side: 'sell' }, { at: 9000, wallet: A(1), token: A(100), side: 'buy' }, { at: 500, wallet: A(3), token: A(100), side: 'buy' }, { at: 50, wallet: A(9), token: A(100), side: 'buy' }]);
  assert.equal(s.D(), 2);                                      // wallet 3 is under observation, wallet 9 is not of the map
  assert.deepEqual([...s.N.ev.map(v => v.buy)], [true, false]);
  assert.deepEqual([...s.N.W.map(w => w.n)], [2, 0, 0]);
  assert.equal(s.N.E.length, 1); assert.equal(s.N.T.length, 1);
  const lay = s.L(1.5); assert.equal(lay.P.size, 4);
  for (const n of lay.P.values()) assert.ok(Number.isFinite(n.x) && Number.isFinite(n.y) && Math.abs(n.x) <= 1.5 && Math.abs(n.y) <= 1);
});

test('a synapse burns only with two wallets buying within six hours; who is still in comes from the balances', () => {
  const buy = (w, at, t = A(100)) => ({ at, wallet: A(w), token: t, side: 'buy' });
  const one = screen([buy(1, 100), buy(1, 200)]); one.D(); assert.equal(one.N.hot.length, 0);
  const old = screen([buy(1, 100), buy(2, 7 * 3600)]); old.D(); assert.equal(old.N.hot.length, 0); assert.equal(old.N.met.length, 0);   // almost seven hours apart: they never met
  const was = screen([buy(1, 9 * 3600), buy(2, 7 * 3600), { ...buy(1, 60), side: 'sell' }]); was.D(); assert.equal(was.N.hot.length, 0); assert.equal(was.N.met.length, 1);
  assert.ok(Math.abs(Date.now() / 1000 - was.N.met[0].mt - 7 * 3600) < 5);                       // the hour of the meeting, not of the sale a minute ago
  const two = screen([buy(1, 100), buy(2, 5 * 3600)], { t: { [A(100)]: { i: [[A(2).slice(0, 10), 50]] } } }); two.D();
  assert.equal(two.N.hot.length, 1); assert.equal(two.N.hot[0].still, 1);
  assert.deepEqual([...two.N.E.map(e => e.hold)].sort(), [false, true]);
});

test('a token outside the filter keeps no name and no link', () => {
  const s = screen([{ at: 100, wallet: A(1), token: A(101), side: 'buy', symbol: 'OUT' }, { at: 90, wallet: A(1), token: A(150), side: 'buy', symbol: 'NEW' }]); s.D();
  const words = s.N.ev.map(v => vm.runInContext('nxNuWords', s)(v).s).join(' ');
  assert.ok(!/OUT|NEW/.test(words), words); assert.ok(s.N.T.every(t => t.t === null));
});

test('no random shapes on any TV, and the screen says it is not a buy signal', () => {
  for (const f of ['neurons.js', 'tv_live.js']) assert.ok(!/Math\.random/.test(read(f)), f);
  assert.match(read('neurons.js'), /Not a buy signal/); assert.match(read('neurons.js'), /Não é sinal de compra/);
});

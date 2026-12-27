'use strict';
// The wallets, live (27/12/2026): what /api/activity lets through of the robot's reading, the place of a wallet that left the map, and the
// wallets the money went to in the scan queue.
const test = require('node:test');
const assert = require('node:assert');
const {cleanLife} = require('../api/activity.js');
const {mapNow} = require('../api/_share.cjs');
const auto = require('../api/_scan_auto.cjs');

const A = '0x' + 'a'.repeat(40), B = '0x' + 'b'.repeat(40), C = '0x' + 'c'.repeat(40), TX = '0x' + '1'.repeat(64), now = Math.floor(Date.now() / 1e3);
const life = over => ({version: 1, at: now, eth: 1500, count: {zero: 99}, w: {
  [A]: {k: 'zero', c: 0, h: 0, la: now - 9e5, at: now - 9e5, s: 88, ch: 'robinhood', low: 1, go: [{a: B, u: 15.6, k: 'wallet', at: now - 9e5, tx: TX, ch: 'robinhood', x: 'wallet', n: 4, c: 900, new: 1, note: '<b>'}, {a: 'javascript:1', u: 1, k: 'wallet'}]},
  [B]: {k: 'on', c: 70, h: null, la: now, at: now}, [C]: {k: 'boss', c: 1}, x: {k: 'on'}}, moves: [], next: [{a: B}], ...over});

test('only well-formed fields of the reading go to the page', () => {
  const d = cleanLife(life());
  assert.deepEqual(d.count, {on: 1, side: 0, zero: 1, idle: 0, box: 0, copy: 0});            // counted here, not taken from the file
  assert.deepEqual(Object.keys(d.w), [A, B]);
  assert.deepEqual(d.w[A].go, [{a: B, u: 15.6, k: 'wallet', at: now - 9e5, ch: 'robinhood', tx: TX, x: 'wallet', n: 4, c: 900, new: 1}]);
  assert.ok(!('s' in d.w[A]) && !('low' in d.w[A]) && !('next' in d));                // nothing of the score or of the robot's own notes
  assert.equal(cleanLife(life({version: 2})), null);
  assert.equal(cleanLife(null), null);
  assert.equal(cleanLife(life()).stale, false);
  assert.equal(cleanLife(life({at: now - 3600})).stale, true);
});

test('the wallets kept in sight are shown only while they are off the map', () => {
  const log = [{at: now - 60, from: B, a: C, u: 300000, k: 'wallet', x: 'wallet', m: 200, tx: TX, ch: 'robinhood'}, {at: now, from: 'x', a: C, u: 1, k: 'wallet'}];
  const d = cleanLife(life({eyes: {[A]: {w: [{a: A, c: 1}, {a: B, c: 5}], log}, [B]: {w: [{a: B, c: 9}], log}}}));
  assert.deepEqual(Object.keys(d.eyes), [A]);
  assert.equal(d.eyes[A].n, 2);
  assert.equal(d.eyes[A].c, 6);
  assert.deepEqual(d.eyes[A].log.map(m => [m.from, m.a, m.m]), [[B, C, 200]]);
});

test('a wallet off the map has no place, and the ones below go up', () => {
  const built = {scoresAt: 1, list: [[A, 90, 'robinhood', 5, 9, 1, 10], [B, 80, 'robinhood', 5, 9, 1, 10], [C, 70, 'base', 5, 9, 1, 10]]};
  assert.deepEqual(mapNow(built, null).map(w => [w.a, w.off]), [[A, 0], [B, 0], [C, 0]]);
  assert.deepEqual(mapNow(built, null, cleanLife(life())).map(w => [w.a, w.off]), [[B, 0], [C, 0], [A, 1]]);
  assert.equal(mapNow(built, null, cleanLife(life({at: now - 7200})))[0].a, A);       // an old reading does not take anybody off
});

test('one of the wallets the money went to is analysed in every batch, once', async () => {
  const src = {freshTokens: async () => [], tokenRows: async () => [], heirs: async () => [B, C]}, data = {auto: {tokens: [], wallets: [A], review: [], skip: []}};
  const one = await auto.pick({}, Date.now(), src, data);
  assert.equal(one.items[0].address, B);
  const two = await auto.pick(one.state, Date.now(), src, data);
  assert.equal(two.items[0].address, C);
  const three = await auto.pick(two.state, Date.now(), src, data);
  assert.ok(!three.items.some(x => x.address === B || x.address === C));
});

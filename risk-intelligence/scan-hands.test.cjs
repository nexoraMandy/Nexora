'use strict';
// Whose hands a token is in (28/12/2026): api/_scan_hands.cjs says the same as scripts/radar/hands.py (scripts/radar/test_hands.py), and the page explains it.
const test = require('node:test'), assert = require('node:assert'), fs = require('node:fs'), path = require('node:path');
const H = require('../api/_scan_hands.cjs'), TOKEN = require('../api/_scan_token.cjs'), { cleanTop } = require('../api/activity.js');
const POOL = '0x' + 'f'.repeat(40), w = i => '0x' + i.toString(16).padStart(40, '0');
const T = '0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef', pad = a => '0x' + '0'.repeat(24) + a.slice(2);
// the supply is 1000: the pool keeps what nobody bought
const world = (moves, people) => {
  const mint = [100, '0x' + '0'.repeat(40), POOL, 1000], logs = [mint, ...moves].map(([b, x, y, v], i) => ({topics: [T, pad(x), pad(y)], data: '0x' + v.toString(16), blockNumber: '0x' + b.toString(16), logIndex: '0x' + i.toString(16), transactionHash: 'h' + i}));
  const d = H.world('robinhood', logs, 100);
  people.forEach(a => d.people.add(a));
  return d;
};
const say = (d, dev) => H.verdict(H.judge('robinhood', d, dev || []));

test('the same block once is chance, twice is a group; a group with 24% is refused', () => {
  const P = [1, 2].map(w);
  assert.deepEqual(H.groups(world([[50500, POOL, P[0], 60], [50500, POOL, P[1], 60]], P), 2).list, []);
  const v = say(world([[50500, POOL, P[0], 60], [50500, POOL, P[1], 60], [90900, POOL, P[0], 60], [90900, POOL, P[1], 60]], P));
  assert.deepEqual([v.lv, v.codes, v.it[0].n, v.it[0].now, v.it[0].how], ['refuse', ['GROUP_HOLDS_SUPPLY'], 2, 24, ['together']]);
});
test('wallets that pass the token on are tied; a prize to many is not', () => {
  const P = Array.from({length: 45}, (_, i) => w(i + 1));
  assert.equal(say(world([[50500, POOL, P[0], 120], [50600, P[0], P[1], 40]], P)).lv, 'alert');
  assert.deepEqual(H.groups(world([[50500, POOL, P[0], 80], ...P.slice(1).map((a, i) => [50600 + i, P[0], a, 1])], P), 2).list, []);
});
test('a sniper still inside is an alert, one that left is nothing; the dev with most of it is refused', () => {
  assert.equal(say(world([[110, POOL, w(1), 70]], [w(1)])).lv, 'alert');
  assert.equal(say(world([[110, POOL, w(1), 170], [4000, w(1), POOL, 170]], [w(1)])).lv, null);
  assert.deepEqual(say(world([[110, POOL, w(1), 701]], [w(1)]), [w(1)]).codes, ['DEV_HOLDS_SUPPLY']);
});
test('the page has words for each reason, in both languages, and never the limits', () => {
  const read = f => fs.readFileSync(path.join(__dirname, '..', f), 'utf8');
  for (const c of ['DEV_HOLDS_SUPPLY', 'GROUP_HOLDS_SUPPLY', 'SNIPER_HOLDS_SUPPLY']) {
    assert.ok(TOKEN.VETO.has(c), c);
    for (const [f, n] of [['scripts/wallets_v3.js', 2], ['scripts/scan_queue.js', 2], ['api/_card.cjs', 1]]) {
      const lines = read(f).match(new RegExp(c + ': \\[(?:"[^"]+", "[^"]+"|\'[^\']+\', \'[^\']+\')\\]', 'g')) || [];
      assert.equal(lines.length, n, f + ' ' + c);
      for (const l of lines) assert.ok(!/\d/.test(l), l);
    }
  }
});
test('only a strong suspicion goes to the page, field by field', () => {
  const x = {token: w(9), sym: '$X', g: {}, hd: {lv: 'alert', ck: 5, w: [w(1)], it: [{k: 'GROUP', n: 3, now: 11.9, peak: 12, how: ['token', '<b>']}, {k: 'KNOWN', n: 1, now: 1}]}};
  const top = h => cleanTop({version: 1, at: 1, list: [{...x, hd: h}]}).list[0].hd;
  assert.deepEqual(top(x.hd), {lv: 'alert', ck: 5, it: [{k: 'GROUP', n: 3, now: 11.9, peak: 12, how: ['token']}]});
  for (const h of [undefined, {lv: null, at: 1}, {lv: 'watch', it: x.hd.it}]) assert.equal(top(h), undefined);
});
test('the two refused on the day of the rule leave the list at once, and stay out until a robot has read that very token', () => {
  const [hop] = Object.keys(require('../api/_held.json')), d = {version: 1, at: 1, list: [{token: hop, sym: '$HOP', g: {}}, {token: w(9), sym: '$X', g: {}}], rejected: []};
  const a = cleanTop(d), b = cleanTop({...d, list: d.list.map(x => ({...x, hr: 1}))});
  assert.deepEqual([a.list.map(x => x.sym), a.rejected[0].sym, a.rejected[0].rk, a.rejected[0].why, a.rejected[0].hd.it[0].now], [['$X'], '$HOP', 'mkt', ['DEV_HOLDS_SUPPLY'], 70.11]);
  assert.deepEqual([b.list.length, b.rejected.length], [2, 0]);
});

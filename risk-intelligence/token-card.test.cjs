'use strict';
// The card of a token (28/12/2026): the best moment is never told alone, a token that left says so, and nothing leaves the card.
const test = require('node:test');
const assert = require('node:assert/strict');
const C = require('../api/_card.cjs');
const { since } = require('../api/_share.cjs');

const T = 1_798_000_000, H = 3600;
const line = v => v.map((p, i) => [T + i * H, p]);
const d = (o = {}) => ({ a: '0x' + 'a'.repeat(40), chain: 'ink', name: '$CAT', fdv: 150000, liq: 20000, c24: 5, S: 1e6, at: T, st: 'on', g: { dev: 'CLEAN', dl: 0, ts: [6, 6], sl: 9 }, nw: 2, line: line([1, 2, 4, 3]), p: { at: T, v0: 1, top: 4, topAt: T + 2 * H, max: 300, end: 200 }, ...o });

test('since: the price when it entered, the most after it, and now', () => {
  const p = since({ in: T + H }, null, line([1, 2, 5, 3]), 3);
  assert.deepEqual([p.v0, p.top, Math.round(p.max), Math.round(p.end)], [2, 5, 150, 50]);
  assert.equal(since({ in: T + H, ip: 2.5 }, null, line([1, 2, 5, 3]), 3).v0, 2.5);                      // the price the server kept rules
  assert.equal(since({}, null, line([1, 2]), 2), null);                                                    // never on the list: no mark
  assert.equal(since({ in: T + H }, null, null, 2), null);                                                 // no candles and no price kept: nothing made up
  assert.deepEqual([since({ in: T, ip: 1, mp: 6, ma: T + 9 }, null, null, 2)].map(x => [x.max, x.end])[0], [500, 100]);
});

test('since: for one that left, only while it was on the list', () => {
  const p = since({ in: T, ip: 1 }, { rk: 'perm', rj: T + 2 * H }, line([1, 2, 1.5, 9]), 9);
  assert.deepEqual([p.top, Math.round(p.end)], [2, 50]);
});

test('hero: max pnl when it made something, else the day; a loss is never dressed as a gain', () => {
  const w = C.words('en');
  assert.deepEqual([C.hero(d(), w).lab, C.hero(d(), w).v], ['MAX PNL', '+300%']);
  const just = d({ p: { ...d().p, max: 0, end: -1 }, c24: 562 });
  assert.deepEqual([C.hero(just, w).lab, C.hero(just, w).v], ['LAST 24 HOURS', '+562%']);
  const down = C.hero(d({ p: null, c24: -40 }), w);
  assert.equal(down.v, '−40%');
  assert.notEqual(down.c, C.hero(d(), w).c);
});

test('the card: value now beside the max, both languages, a refused one is stamped, and texts stay inside', () => {
  const f = C.front(d(), null, 'en');
  for (const s of ['MAX PNL', '+300%', 'VALUE NOW', '$150K', '+200%', 'since we found it']) assert.ok(f.includes(s), s);
  assert.ok(C.front(d(), null, 'pt').includes('US$ 150 mil'));
  const no = C.front(d({ no: true, out: true, st: 'perm', why: ['DEV_SOLD'] }), null, 'en');
  assert.ok(no.includes('>REJECTED<') && no.includes('when it left'));
  assert.ok(C.back(d({ no: true, out: true, st: 'perm', why: ['DEV_SOLD'] }), null, 'pt').includes('O dev vendeu tokens'));
  assert.ok(C.back(d(), null, 'en').includes('Sale tested: 6 of 6 holders can sell'));
  for (const t of [C.wrap('word '.repeat(80), 'l', 40, 500, 3), C.wrap('A'.repeat(20) + ' ' + 'b'.repeat(20), 'l', 40, 900, 2)]) assert.ok(t.length <= 3 && t.every(l => C.wide(l, 'l', 40) <= 900));
  assert.ok(!C.front(d({ name: '$<b>&' }), null, 'en').includes('<b>'));
});

test('a token with a red flag carries it, and no row leaves the card', () => {
  const said = require('../api/_share_tokens.json').th;
  for (const th of Object.values(said)) for (const l of ['en', 'pt']) {
    const svg = C.back(d({ th }), null, l), i = l === 'pt' ? 1 : 0;
    if (th.con) { assert.ok(svg.includes('Red flag: ')); assert.ok(C.wide('Red flag: ' + th.con[i], 'l', 31) <= 890, th.con[i]); }
    const ys = [...svg.matchAll(/<text[^>]* y="([\d.]+)"[^>]*>([^<]*)</g)].map(m => [+m[1], m[2]]), h = ys.findIndex(t => /NEXORA CHECKED|NEXORA CONFERIU/.test(t[1]));
    assert.ok(ys[h][0] - Math.max(...ys.slice(0, h).map(t => t[0])) >= 34, th.line[0]);
    assert.ok(!/NaN|undefined/.test(svg));
  }
  assert.ok(Object.values(said).some(t => t.con));
});

test('no method on the card', () => {
  const all = C.front(d(), null, 'en') + C.back(d(), null, 'en') + C.back(d(), null, 'pt');
  assert.ok(!/score|nota|weight|peso|threshold|m[ií]nimo/i.test(all.replace(/<[^>]*>/g, ' ')));
});

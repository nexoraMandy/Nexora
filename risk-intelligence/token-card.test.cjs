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

test('the numbers: found at, the highest since then in % and in times, and now; a loss is never dressed as a gain', () => {
  const w = C.words('en'), h = C.hero(d(), w);
  assert.deepEqual([h.found.lab, h.found.v, h.lab, h.v, h.x, h.sub], ['FOUND BY NEXORA AT', w.usd(1e6), 'ATH SINCE FOUND', '+300%', '4.0x', 'TOP ' + w.usd(4e6)]);
  assert.deepEqual([C.times(10.2), C.times(3001)], ['10x', '3,001x']);
  const just = d({ p: { ...d().p, max: 0, end: -1 }, c24: 562 }), j = C.hero(just, w);                    // found a moment ago: its last 24 hours, by their name, and no arrow to them
  assert.deepEqual([j.lab, j.v, j.sub], ['LAST 24 HOURS', '+562%', 'JUST FOUND']);
  assert.deepEqual(C.facts(just, w, j)[1].slice(0, 2), ['SINCE FOUND', '−1%']);
  const down = C.hero(d({ p: null, c24: -40 }), w);
  assert.deepEqual([down.v, down.found], ['−40%', null]);
  assert.notEqual(down.c, h.c);
});

test('the card: what it is worth now and the dev under the numbers; a refused one is stamped; texts stay inside', () => {
  const f = C.front(d(), null, 'en');
  for (const s of ['FOUND BY NEXORA AT', 'ATH SINCE FOUND', '+300%', '4.0x', 'VALUE NOW', '$150K', 'NEVER SOLD', 'LIQUIDITY']) assert.ok(f.includes(s), s);
  const no = C.front(d({ no: true, out: true, st: 'perm', why: ['DEV_SOLD'], g: { dev: 'SOLD' } }), null, 'en');
  assert.ok(no.includes('>REJECTED<') && no.includes('WHEN IT LEFT') && !no.includes('NEVER SOLD'));
  assert.ok(!C.front(d({ no: true, out: true, st: 'perm', why: ['DEV_SIDE_WALLET_SOLD'] }), null, 'en').includes('NEVER SOLD'));      // a side wallet sold: the card does not praise the dev
  assert.ok(C.back(d({ no: true, out: true, st: 'perm', why: ['DEV_SOLD'] }), null, 'en').includes('The dev sold tokens'));
  assert.ok(C.back(d(), null, 'en').includes('Sale tested: 6 of 6 holders can sell'));
  for (const t of [C.wrap('word '.repeat(80), 'l', 40, 500, 3), C.wrap('A'.repeat(20) + ' ' + 'b'.repeat(20), 'l', 40, 900, 2)]) assert.ok(t.length <= 3 && t.every(l => C.wide(l, 'l', 40) <= 900));
  assert.ok(!C.front(d({ name: '$<b>&' }), null, 'en').includes('<b>'));
  assert.ok(C.link(d(), null).includes('FOUND AT'));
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

test('the back tells a strong suspicion of now, in one line that fits, and never says that they sold', () => {
  for (const [hd, en, pt] of [[{k: 'GROUP', n: 7, now: 12.53}, 'Alert: 7 linked wallets hold 12.5% of the supply', 'Alerta: 7 carteiras ligadas seguram 12,5% do supply'], [{k: 'DEV_GROUP', n: 1, now: 15, was: 25.07}, 'Alert: its launcher had 25.1% of the supply, now 15%', 'Alerta: quem lançou tinha 25,1% do supply, agora 15%'],
    [{k: 'SNIPER', n: 1, now: 6}, 'Alert: a sniper holds 6% of the supply', 'Alerta: um sniper segura 6% do supply'], [{k: 'PAYER', n: 7, of: 20, now: 13}, 'Alert: one wallet paid for 7 of the 20 largest holders', 'Alerta: uma carteira bancou 7 dos 20 maiores donos'],
    [{k: 'RISE', n: 1, now: 8, rise: 41.2, up: 4}, 'Alert: one hand made 41% of the climb and holds 8%', 'Alerta: uma mão só fez 41% da subida e segura 8%']]) {
    assert.ok(C.back(d({ hd }), null, 'en').includes(en), en);
    assert.ok(C.back(d({ hd }), null, 'pt').includes(pt), pt);
  }
  assert.ok(!C.back(d(), null, 'en').includes('Alert:'));
});

test('a project with a website is never said to have none ($KIT, 01/01/2027)', () => {
  const plain = x => C.back(d({ th: null, ds: null, ...x })).replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ');
  assert.match(plain({ hs: 1 }), /The project has a website\. NEXORA has not summed it up yet\./);
  assert.doesNotMatch(plain({ hs: 1 }), /has not published a website/);
  assert.match(plain({ hs: 0 }), /has not published a website/);
});

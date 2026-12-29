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
test('what a contract hands out to its holders is not a trade of theirs, and a robot that trades in every block does not tie the others', () => {
  const P = Array.from({length: 12}, (_, i) => w(i + 1)), R = '0x' + 'e'.repeat(40), pay = [];
  const own = P.map((a, i) => [50000 + 9001 * i, POOL, a, 60]);                       // each one bought alone
  for (let k = 0; k < 9; k++) P.forEach(a => pay.push([200000 + 7000 * k, R, a, 0]));      // and the contract pays them all, nine times
  const d = world([...own, ...pay], P);
  d.T.forEach(x => { if (x[3] === R) x[2] = 'pay' + x[0]; });
  assert.deepEqual([H.groups(d, 2).list, say(d).lv], [[], null]);
  const bot = w(30), all = [];                                                      // the robot trades in the block of everybody
  P.slice(0, 4).forEach((a, i) => { for (let k = 0; k < 3; k++) { const b = 300000 + 40000 * i + 9000 * k; all.push([b, POOL, a, 20], [b, POOL, bot, 1]); } });
  for (let k = 0; k < 40; k++) all.push([600000 + 9000 * k, POOL, bot, 1]);
  assert.deepEqual(H.groups(world(all, [...P, bot]), 2).list, []);
});
test('one order that puts the token in several wallets in the first minute is a group; later it is a delivery', () => {
  const P = Array.from({length: 5}, (_, i) => w(i + 1)), R = '0x' + 'e'.repeat(40);
  const bought = (at, n, from = POOL) => { const d = world([[at, from, R, 48 * n], ...P.slice(0, n).map(a => [at, R, a, 48])], P); d.pools = new Set([POOL]); d.T.forEach(x => { x[2] = 'one'; }); return H.groups(d, 2).list.map(g => g[0].size); };
  assert.deepEqual([bought(150, 5), bought(150, 2), bought(90000, 5), bought(150, 5, w(77))], [[5], [], [], []]);      // the last one: a sale made before the launch ($BRAIN)
});
test('who takes a crumb of every buy made through one robot ties nobody ($PRISM)', () => {
  const P = [w(1), w(2), w(3)], fee = w(50), all = [];
  P.forEach((a, i) => { for (let k = 0; k < 3; k++) { const b = 50000 + 40000 * i + 9000 * k; all.push([b, POOL, a, 100], [b, POOL, fee, 1]); } });
  const d = world(all, [...P, fee]);
  d.T.forEach(x => { x[2] = 'tx' + x[0]; });
  assert.deepEqual(H.groups(d, 2).list, []);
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

test('one payer behind the largest holders: half of them refuses, five are an alert, and it needs enough of them read', () => {
  const P = Array.from({length: 20}, (_, i) => w(i + 1)), d = world(P.map((a, i) => [50000 + 977 * i, POOL, a, 3]), P);      // 0.3% each
  const lv = (n, of = 20) => H.verdict(H.judge('robinhood', d, [], Object.fromEntries(P.slice(0, of).map((a, i) => [a, i < n ? w(99) : 0]))));
  assert.deepEqual([lv(10).lv, lv(9).lv, lv(5).lv, lv(4).lv, lv(9, 9).lv], ['refuse', 'alert', 'alert', null, null]);
  assert.deepEqual([lv(10).codes, lv(10).it[0]], [['ONE_PAYER_HOLDS_SUPPLY'], {k: 'PAYER', n: 10, now: 3, peak: 3, of: 20, how: ['payer']}]);
});

test('who put the money of the climb is told, and never refuses by itself; nobody is accused when it cannot be told', () => {
  const rest = [2, 3, 4, 5, 6, 7, 8].map(i => [w(i), 10]);
  const climb = buys => {
    const n = buys.length * 6, moves = [], S = [];
    for (let i = 0; i < n; i++) { const [a, q] = buys[i % buys.length], b = 50000 + 4001 * i; moves.push([b, POOL, a || '0x' + 'c'.repeat(40), 5 + i % 3]); S.push([b, i, '', BigInt(5 + i % 3), BigInt(-q), BigInt(Math.floor(Math.sqrt(1 + 8 * i / n) * 2 ** 96))]); }
    const d = world(moves, buys.map(b => b[0]).filter(Boolean));
    d.S = S.map(x => { const t = d.T.find(y => y[0] === x[0]); return [x[0], x[1], t[2], x[3], x[4], x[5]]; });
    return d;
  };
  const find = (d, dev) => H.judge('robinhood', d, dev || []).filter(x => x.k === 'RISE');
  const one = find(climb([[w(1), 60], ...rest]));
  assert.deepEqual([one.length, one[0].n, one[0].rise > 40, one[0].up >= 2, H.verdict([{...one[0], now: 60}]).lv, H.verdict([{...one[0], now: 1}]).lv], [1, 1, true, true, 'alert', null]);
  assert.deepEqual([find(climb([[null, 60], ...rest])).length, find(climb([[w(1), 12], ...rest])).length, find(climb([[w(1), 60], ...rest]), [w(1)])[0].dev], [0, 0, 1]);
});

test('first money by halves, kept between two tries, and never from who only delivers', async () => {
  const L = require('../api/_scan_lib.cjs'), keep = L.batch, born = {[w(1)]: 700, [w(2)]: 700, [w(3)]: 40000, [w(4)]: 9}, entry = '0x0000000071727de22e5e9d8baf0edac6f37da032';
  const tx = {700: [{to: w(1), value: '0x1', from: w(90), input: '0x'}, {to: '0x' + 'd'.repeat(40), value: '0x2', from: w(90), input: '0x' + w(2).slice(2)}],
    40000: [{to: entry, value: '0x0', from: w(91), input: '0x' + w(3).slice(2)}], 9: [{to: w(4), value: '0x1', from: w(92), input: '0x'}]};
  let asked = 0;
  L.batch = async calls => { asked++; return calls.map(([m, [a, b]]) => (m === 'eth_getBlockByNumber' ? {transactions: tx[parseInt(a, 16)]} : m === 'eth_getBalance' ? parseInt(b, 16) >= born[a] ? '0x1' : '0x0' : b === 'latest' ? a === w(92) ? '0x1388' : '0x3' : '0x0')); };
  try {
    const memo = {}, all = Object.keys(born), limit = n => ({over: () => asked >= n, left: () => 9e9});
    assert.equal(await H.payers(all, 50000000, new Map(), limit(3), memo), 4);      // cut in the middle
    const half = JSON.parse(JSON.stringify(memo));
    assert.ok(Object.values(half.half).every(([lo, hi]) => hi - lo < 50000000 / 11));
    assert.equal(await H.payers(all, 50000000, new Map(), limit(1e9), half), 0);
    assert.deepEqual(half.pay, {[w(1)]: w(90), [w(2)]: w(90), [w(3)]: 0, [w(4)]: 0});
    const base = {};
    await L.on('base', () => H.payers([w(3), w(4)], 50000000, new Map([[w(3), 2000000], [w(4), 5]]), limit(1e9), base));
    assert.deepEqual(base.pay, {[w(3)]: '', [w(4)]: 0});      // Base: there long before the token is not the same as nobody told
  } finally { L.batch = keep; }
});

test('a token with more transfers than a function can hold is not read, and not asked for again', async () => {
  const L = require('../api/_scan_lib.cjs'), real = global.fetch, log = {topics: ['t', pad(w(1)), pad(w(2))], data: '0x5', blockNumber: '0x64', logIndex: '0x0', transactionHash: 'h'};
  let asked = 0;
  global.fetch = async (u, o) => { asked++; const q = JSON.parse(o.body); return {status: 200, ok: true, headers: new Map(), text: async () => JSON.stringify({id: q.id, result: Array(10).fill(log)}), json: async () => ({id: q.id, result: Array(10).fill(log)})}; };
  try { await assert.rejects(L.logs(0, 1e6, [T], {address: w(5), span: 10000, workers: 1, most: 25}), e => e.many === true && !e.soft); assert.ok(asked < 12, asked); } finally { global.fetch = real; }
});

test('the API passes only what is public of the new kinds, and "was" only when they hold less now', () => {
  const x = {token: '0x' + 'a'.repeat(40), sym: '$X', g: {dev: 'CLEAN'}}, of = it => (cleanTop({version: 1, at: 1, list: [{...x, hd: {lv: 'alert', ck: 5, it}}]}).list[0].hd || {}).it;
  assert.deepEqual(of([{k: 'GROUP', n: 7, now: 9, was: 15, peak: 16, how: ['token'], ix: [1], lo: 9, lt: 1, fed: 7, w: ['x']}]), [{k: 'GROUP', n: 7, now: 9, peak: 16, was: 15, how: ['token']}]);
  assert.deepEqual(of([{k: 'PAYER', n: 7, of: 20, now: 9}, {k: 'PAYER', n: 7, now: 9}, {k: 'RISE', n: 1, now: 8, rise: 41.2, up: 4.2, was: 8}, {k: 'RISE', n: 1, now: 8}]), [{k: 'PAYER', n: 7, now: 9, of: 20}, {k: 'RISE', n: 1, now: 8, rise: 41.2, up: 4.2}]);
});

test('the words: leaving, never sold; what the creator parts with is only two numbers; both languages', () => {
  const src = fs.readFileSync(path.join(__dirname, '../scripts/wallets_v3.js'), 'utf8'), a = src.indexOf('function nxV3HandText(h) {'), b = src.indexOf('self.nxV3HandText', a);
  const say = pt => new Function('nxV3T', 'nxV3Num', `return (${src.slice(a, b).replace('function nxV3HandText', 'function')})`)((e, p) => (pt ? p : e), v => String(Math.round(v * 10) / 10));
  const all = [{k: 'GROUP', n: 7, now: 9, was: 15, how: ['token']}, {k: 'SNIPER', n: 1, now: 6, was: 12}, {k: 'PAYER', n: 16, of: 20, now: 16}, {k: 'RISE', n: 1, now: 8, rise: 41, up: 4.2}, {k: 'DEV_GROUP', n: 1, now: 15, was: 25}, {k: 'GROUP', n: 3, now: 15, was: 25, dev: 1, how: ['payer']}];
  const [en, pt] = [0, 1].map(k => all.map(say(k)));
  assert.match(en[0], /held 15% .* now hold 9%: they are leaving/); assert.match(pt[0], /seguravam 15% .* agora seguram 9%: estão saindo/);
  assert.match(pt[1], /segurava 12% .* agora segura 6%: está saindo/);
  assert.match(en[2], /16 of the 20 largest holders/); assert.match(pt[3], /41% do dinheiro que fez o preço subir 4.2×, e ainda segura 8%/);
  for (const t of [en[4], en[5], pt[4], pt[5]]) assert.doesNotMatch(t, /leaving|saindo/);
  for (const t of [...en, ...pt]) assert.doesNotMatch(t, /sold|vendeu|venderam|undefined|NaN/);
});

test('every reason of the rule has its words on the page, in the scan report and on the card', () => {
  const read = f => fs.readFileSync(path.join(__dirname, '..', f), 'utf8');
  for (const c of ['ONE_PAYER_HOLDS_SUPPLY', 'GROUP_HOLDS_SUPPLY', 'DEV_HOLDS_SUPPLY', 'SNIPER_HOLDS_SUPPLY']) {
    assert.equal(read('scripts/wallets_v3.js').split(' ' + c + ':').length - 1, 2, c);
    assert.equal(read('scripts/scan_queue.js').split(' ' + c + ':').length - 1, 2, c);
    assert.ok(read('api/_card.cjs').includes(' ' + c + ':') && read('scripts/radar/hands.py').includes(c) && read('api/_scan_token.cjs').includes(c), c);
  }
});

test('from 10% on it is under observation, and a slice worth a lot refuses it sooner (the owner, 29/12/2026); the same numbers as the robots', () => {
  const one = (k, now, usd) => H.verdict([{k, now, peak: now, n: 2, how: ['token'], ...(usd ? {usd} : {})}]);
  assert.deepEqual([one('GROUP', 18.7, 11000), one('GROUP', 18.7, 20001), one('DEV_GROUP', 14.9, 9e5), one('SNIPER', 5.5), one('SNIPER', 12), one('GROUP', 20)].map(v => [v.lv, v.obs || 0]),
    [['alert', 1], ['refuse', 0], ['alert', 1], ['alert', 0], ['alert', 1], ['refuse', 0]]);
  assert.equal('usd' in one('GROUP', 12, 5000).it[0], false);
  const P = [1, 2].map(w), d = world([[50500, POOL, P[0], 170], [50600, P[0], P[1], 40]], P);
  assert.deepEqual([H.verdict(H.judge('robinhood', d, [], {}, 100000)).lv, H.verdict(H.judge('robinhood', d, [], {}, 130000)).lv], ['alert', 'refuse']);
  const py = fs.readFileSync(path.join(__dirname, '../scripts/radar/hands.py'), 'utf8'), gate = fs.readFileSync(path.join(__dirname, '../scripts/radar/token_gate.py'), 'utf8');
  const read = n => JSON.parse(py.match(new RegExp('^' + n + ' = (\\{.*?\\})', 'm'))[1].replace(/'/g, '"'));
  assert.deepEqual([read('REFUSE'), read('OBS'), read('ALERT')], [H.REFUSE, H.OBS, H.ALERT]);
  assert.match(py, new RegExp(`^SLICE, SLICE_USD = ${H.SLICE}, 20_000 `, 'm')); assert.equal(H.SLICE_USD, 20000);
  assert.equal(+gate.match(/^MIN_PEOPLE = (\d+)/m)[1], require('../api/_scan_pool.cjs').HOUSE.PEOPLE);
});

test('the page says why a token that passed everything is under observation', () => {
  const src = fs.readFileSync(path.join(__dirname, '../scripts/wallets_v3.js'), 'utf8'), D = '0x' + 'd'.repeat(40);
  const out = cleanTop({version: 1, at: 5, list: [], rejected: [{token: D, sym: '$A', rj: 5, rk: 'obs', why: ['SUPPLY_WATCH', 'FEW_PEOPLE'], hd: {lv: 'alert', it: [{k: 'GROUP', n: 3, now: 12, peak: 13, how: ['token'], usd: 9}]}}],
    phase2: [{token: D, sym: '$A', at: 5, st: 'obs', why: ['SUPPLY_WATCH']}]});
  assert.deepEqual([out.rejected[0].rk, out.rejected[0].why, out.rejected[0].ob, out.rejected[0].hd.lv, 'usd' in out.rejected[0].hd.it[0], out.phase2[0].st], ['obs', ['SUPPLY_WATCH', 'FEW_PEOPLE'], null, 'alert', false, 'obs']);
  for (const c of ['SUPPLY_WATCH', 'FEW_PEOPLE']) assert.equal(src.split(c + ': [').length, 3, c);      // both lists of reasons
  assert.doesNotMatch(src.slice(src.indexOf('function nxV3WatchText'), src.indexOf('function nxV3RejBanner')), /\b(10|15|20|25)\b/);      // the limits are not said
});

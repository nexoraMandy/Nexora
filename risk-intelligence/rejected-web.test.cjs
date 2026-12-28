// The web between the rejected tokens (28/12/2026): what the server crosses, what the page draws and what it says.
const test = require('node:test'), assert = require('node:assert'), fs = require('fs'), path = require('path');
const {web} = require('../api/_cross.cjs'), S = f => fs.readFileSync(path.join(__dirname, '..', f), 'utf8'), src = S('scripts/rejected_web.js');
const a = n => '0x' + n.toString(16).padStart(40, 'a'), t = n => '0x' + n.toString(16).padStart(40, 'c');
const page = (...L) => [{rejected: L.map(x => ({why: ['DEV_SOLD'], ...x}))}], book = o => [{tokens: Object.fromEntries(Object.entries(o).map(([k, w]) => [k, {w}]))}];
const none = {tokens: {}};

test('only wallets that are in two or more of the tokens refused now', () => {
  const B = book({[t(1)]: [[a(1), .4], [a(2), 3]], [t(2)]: [[a(1), 9.26]], [t(3)]: [[a(2), 1]]});
  assert.deepEqual(web(page({token: t(1)}, {token: t(2)}), B, none), {version: 1, w: [a(1)], t: {[t(1)]: [[0, .4]], [t(2)]: [[0, 9.3]]}});      // t(3) is a good token: the same wallet inside it is not told
  assert.deepEqual(web(page({token: t(1)}, {token: t(2), rk: 'obs'}), B, none).w, []); assert.deepEqual(web(page({token: t(1)}, {token: t(2), why: ['VALUATION_ABOVE_MAX']}), B, none).w, []);
  assert.deepEqual(web([null, {}], [null, {}], none), {version: 1, w: [], t: {}});
});
test('what the robots have not read yet comes from the build, and strange data never passes', () => {
  const seed = {tokens: {[t(1)]: {w: [[a(1), 1]]}, [t(2)]: {w: [[a(1), 2]]}}}, L = page({token: t(1)}, {token: t(2)});
  assert.equal(web(L, [null], seed).w.length, 1); assert.equal(web(L, book({[t(2)]: []}), seed).w.length, 0);
  assert.deepEqual(web(L, book({[t(1)]: [['<b>', 1], [a(1), 'x'], [a(1), 99], null], [t(2)]: [[a(1), 1]]}), none).w, []);
  const real = require('../api/_cross_seed.json'); for (const [k, x] of Object.entries(real.tokens)) { assert.match(k, /^0x[0-9a-f]{40}$/); for (const [w, s] of x.w) { assert.match(w, /^0x[0-9a-f]{40}$/); assert.ok(s >= 0 && s <= 60); } }
});
test('few lines for each token, and nobody left with only one', () => {
  const W = Array.from({length: 60}, (_, i) => [a(i + 1), i]), o = web(page({token: t(1)}, {token: t(2)}, {token: t(3)}), book({[t(1)]: W, [t(2)]: W, [t(3)]: W.slice(0, 5)}), none), n = {};
  for (const L of Object.values(o.t)) { assert.ok(L.length <= 12); for (const [i] of L) n[i] = (n[i] || 0) + 1; }
  assert.equal(Object.keys(n).length, o.w.length); assert.ok(Object.values(n).every(x => x > 1)); assert.equal(o.w[0], a(1));
});

const run = (by, wl = {}) => new Function('nxRjWal', 'nxRjHash', 'by', src.slice(src.indexOf('const NXRW = '), src.indexOf('function nxRwLoad')) + src.slice(src.indexOf('// every wallet that is in two'), src.indexOf('const nxRwCol')) + ';NXRW.by = by; return {nxRwTies, nxRwKnots}')(x => wl[x.id] || [], () => .5, new Map(Object.entries(by).map(([k, m]) => [k, new Map(m)])));
const T = [1, 2, 3, 4].map(n => ({id: 't' + n, full: t(n), sym: '$T' + n}));
test('wallets in the same tokens are one knot; the ones found behind a token come first', () => {
  const F = run({[a(1)]: [[t(1), 1], [t(2), 2]], [a(2)]: [[t(1), 3], [t(2), 4]], [a(3)]: [[t(3), 1]]}, {t3: [[a(9), 'd', 1, 1]], t4: [[a(9), 's', 0, 0]]}), X = F.nxRwTies(T);
  assert.deepEqual(X.map(x => x.a).sort(), [a(1), a(2), a(9)].sort());                    // a(3) is in one token only
  const K = F.nxRwKnots(X, 9); assert.equal(K.length, 2); assert.deepEqual([K[0].bad, K[0].W[0].a, K[1].W.length, K[1].L.map(x => x.sym)], [1, a(9), 2, ['$T1', '$T2']]); assert.equal(F.nxRwKnots(F.nxRwTies(T), 1).length, 1);
});
test('the page says what the wallet did and when, never what it is', () => {
  assert.ok(!/fraudul|criminos|\bscammer|\bladr|golpista/i.test(src.replace(/^\s*\/\/.*$/gm, ''))); assert.match(src, /Comprar cedo não prova golpe/); assert.match(src, /Buying early does not prove a scam/);
  const html = S('index.html'); for (const s of ['function nxRwDraw(', 'function nxRwArt(', 'if (nxRwDraw(c, k, k0, ox, oy, T, w1, z)) busy = 1;']) assert.equal(html.split(s).length, 2, s);
  assert.match(S('api/activity.js'), /k !== 'x'/);
});

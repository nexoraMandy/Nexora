// Two tokens of the live lists never share a bubble (28/12/2026: $HYDRA and $MK90, both B20 tokens of Base, begin with 0xb2000000 and the page gave them one id:
// the link of one opened the other, with the CA of the other in the buy menu).
const test = require('node:test'), assert = require('node:assert'), fs = require('fs'), path = require('path');
const src = fs.readFileSync(path.join(__dirname, '../scripts/wallets_v3.js'), 'utf8');
const body = src.match(/^function nxV3Inject\([\s\S]*?^}/m)[0];
test('two B20 tokens of Base get two ids, each with its own address', () => {
  const te = [{id: 't0', v3: 1, sym: '$A', full: '0x' + '1'.repeat(40), s: 1, c: '#fff', e: []}], se = {t0: te[0]}, nodes = [];
  const inject = new Function('te', 'se', 'nxV3Node', body + '; return nxV3Inject;')(te, se, t => nodes.push(t.id));
  const a = '0xb20000000000000000000065ed91aad9b9c8a833', b = '0xb200000000000000000000961c11c75267756911';
  const x = inject({token: a, sym: '$HYDRA'}, 'base'), y = inject({token: b, sym: '$MK90'}, 'base');
  assert.notEqual(x.id, y.id);
  assert.equal(se[x.id].full, a); assert.equal(se[y.id].full, b);
  assert.deepEqual(nodes, [x.id, y.id]);
});

// A token that arrives after the build is made from a mould (another token). What the mould carries about ITSELF must not come along: when the
// mould was a refused token, every new token was shown as REJECTED with no buy button, and the list lost the ones of Base and Ink
// (02/01/2027, seen on the published site: $NEXORA and the number 2 of the list; the mould of that day, $VEYR, was among the refused).
test('a token made from a refused mould is not refused itself', () => {
  const mould = {id: 't0', v3: 1, sym: '$VEYR', full: '0x' + '1'.repeat(40), s: 1, c: '#fff', e: [], gate: {dev: 'CLEAN'},
    kr: {rk: 'perm', why: ['DEV_SOLD'], rj: 5}, hd: {lv: 'refuse', it: [{k: 'GROUP'}]}, nm: {v: 'copy', n: 3}, fw: {at: 1, d: 60}, fl: {why: ['X_GONE']}, pj: {at: 1, x: 0}};
  const te = [mould], se = {t0: mould};
  const inject = new Function('te', 'se', 'nxV3Node', body + '; return nxV3Inject;')(te, se, () => {});
  const t = inject({token: '0x' + 'c'.repeat(40), sym: '$NEW'}, 'robinhood');
  for (const k of ['kr', 'hd', 'nm', 'fw', 'fl', 'pj']) assert.strictEqual(t[k], null, k + ' came from the mould');
  assert.deepEqual(t.gate, {});
  assert.deepEqual(mould.kr, {rk: 'perm', why: ['DEV_SOLD'], rj: 5});      // and the mould keeps what is its own
});

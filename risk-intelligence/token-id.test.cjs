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

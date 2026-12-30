'use strict';
// The price that was checked (27/12/2026): candles of another price are never used, and a token far below its own top is out.
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const P = require('../api/_price_path.cjs');
const TH = JSON.parse(fs.readFileSync(path.join(__dirname, 'policy.json'))).thresholds;
const NOW = 1798336000, H = 3600, POOL = '0x' + 'ab'.repeat(32), TOK = '0x' + '1'.repeat(40), QUO = '0x' + '2'.repeat(40);
const flat = (n, v, end = NOW) => Array.from({length: n}, (_, i) => [end - (n - i) * H, v, v, v]);

test('$RATTLE: a flat line at US$ 420 thousand does not match a quote that fell 38% to US$ 28 thousand', () => {
  assert.equal(P.agrees(flat(114, .00043), 2.85e-5, {h1: 1.26, h6: -30.7, h24: -38.3}, NOW), false);
  assert.equal(P.agrees(flat(114, 1), 1, {h1: 0, h6: 0, h24: 0}, NOW), true);
  assert.equal(P.agrees(flat(50, 1), .3, {h1: -70, h6: -70, h24: -70}, NOW), true);       // a crash of the last minutes is not a wrong candle
  assert.equal(P.agrees([], 1, {}, NOW), false);
});

test('far below its own top = out: three days, or its whole life; one wick is not a top', () => {
  assert.equal(P.fall([...flat(60, 1, NOW - 6 * H), ...flat(6, .15)], .15, NOW, TH).out, true);
  assert.equal(P.fall([...flat(200, 1, NOW - 80 * H), ...flat(80, .12)], .12, NOW, TH).out, false);
  assert.equal(P.fall([...flat(200, 1, NOW - 80 * H), ...flat(80, .09)], .09, NOW, TH).out, true);
  const c = flat(100, 1); c[50] = [c[50][0], 40, 40, 1];
  assert.equal(P.fall(c, 1, NOW, TH).out, false);
  assert.deepEqual(P.fall(flat(3, 1), 1, NOW, TH), {day3: null, life: null, out: false});
});

test('the same thresholds as the robots', () => {
  const py = fs.readFileSync(path.join(__dirname, '../scripts/radar/price_path.py'), 'utf8');
  for (const t of [P.SWAP_V4, P.SWAP_V3, P.SYNC_V2, P.NET.base.pm]) assert.ok(py.includes(t), t);
  assert.equal(TH.max_drawdown_pct, 80); assert.equal(TH.critical_drawdown_pct, 90);
  const d = JSON.parse(fs.readFileSync(path.join(__dirname, '../api/_scan_data.json')));
  assert.equal(d.policy.critical_drawdown_pct, 90);
});

test('the swaps of the pool become the line, and the last one is worth the price of now', async () => {
  const real = global.fetch, word = v => BigInt(Math.floor(v)).toString(16).padStart(64, '0'), head = 1e7, T0 = Math.floor(Date.now() / 1000);
  const lg = (b, x) => ({topics: [P.SWAP_V4], blockNumber: '0x' + b.toString(16), data: '0x' + word(0) + word(0) + word(2 ** 96 * Math.sqrt(x)) + word(0) + word(0)});
  let asked = 0;
  global.fetch = async (u, o) => { const q = JSON.parse(o.body), ok = r => ({ok: true, json: async () => ({result: r})}); asked++;
    if (q.method === 'eth_blockNumber') return ok('0x' + head.toString(16));
    if (q.method === 'eth_getBlockByNumber') return ok({timestamp: '0x' + Math.round(T0 - (head - parseInt(q.params[0], 16)) * .2).toString(16)});
    const [a, b] = [parseInt(q.params[0].fromBlock, 16), parseInt(q.params[0].toBlock, 16)];
    return ok([lg(head - 72000, 50), lg(head - 71000, 60), lg(head - 100, 5)].filter(l => { const n = parseInt(l.blockNumber, 16); return n >= a && n <= b; })); };
  try {
    const S = await P.swaps({chain: 'base', pool: POOL, token: TOK, quote: QUO, price: .001}, T0 - 86400), c = P.candles(S, 3600);
    assert.equal(S.length, 3); assert.ok(asked > 3);
    assert.ok(Math.abs(S[2][1] - .001) < 1e-9 && Math.abs(S[1][1] - .012) < 1e-6);
    assert.equal(c[c.length - 1][1], .001);
    assert.equal(P.raw(lg(1, 4), false).toFixed(4), '0.2500');
  } finally { global.fetch = real; }
});

test('a server that does not have the newest block yet is no reason to fall, and a failed reading never ends the program', async () => {
  const real = global.fetch, head = 1e7, T0 = Math.floor(Date.now() / 1000), word = v => BigInt(Math.floor(v)).toString(16).padStart(64, '0'), loose = [], hear = e => loose.push(e);
  const lg = b => ({topics: [P.SWAP_V4], blockNumber: '0x' + b.toString(16), data: '0x' + word(0) + word(0) + word(2 ** 96) + word(0) + word(0)});
  const q = {chain: 'robinhood', pool: POOL, token: TOK, quote: QUO, price: 1};
  let late = 1, down = false;
  global.fetch = async (u, o) => {
    const c = JSON.parse(o.body), ok = r => ({ok: true, json: async () => ({result: r})});
    if (c.method === 'eth_blockNumber') return ok('0x' + head.toString(16));
    if (c.method === 'eth_getLogs') { if (down) throw Error('down'); return ok([lg(head - 10)]); }
    const b = parseInt(c.params[0], 16);
    return ok(down || (b === head && late-- > 0) ? null : {timestamp: '0x' + Math.floor(T0 - (head - b) * P.NET.robinhood.sec).toString(16)});
  };
  process.on('unhandledRejection', hear);
  try {
    assert.equal((await P.swaps(q, T0 - 3600, 4000)).length, 1);
    down = true;
    await assert.rejects(P.swaps(q, T0 - 3600, 400));
    await new Promise(ok => setTimeout(ok, 2800));
    assert.deepEqual(loose, []);
  } finally { global.fetch = real; process.off('unhandledRejection', hear); }
});

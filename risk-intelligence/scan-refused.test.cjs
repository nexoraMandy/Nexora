// The tokens that somebody sent to the scan and that were refused go to the map of the rejected ones (28/12/2026).
const test = require('node:test'), assert = require('node:assert'), fs = require('fs'), path = require('path');
const R = require('../api/_scan_refused.cjs'), Q = require('../api/_scan_queue.cjs'), L = require('../api/_scan_lib.cjs'), H = require('../api/_scan_hands.cjs'), { createMockRedis } = require('./scan-mock-redis.cjs');
const a = n => '0x' + n.toString(16).padStart(40, 'b'), T = a(1), DEV = a(2), SIDE = a(3), PAID = a(4);
const job = (reasons, more = {}, res = {}) => ({ id: '0123456789ab', kind: 'token', address: T, doneAt: 1.7985e12, result: { symbol: 'BAD', verdict: 'REJECTED', passed: false, unchecked: false, reasons, market: { fdv: 9000, liquidity: 4000, createdAt: 5, volumeLevel: 1 }, ...res }, ...more });
const state = () => ({ dev: { dev: DEV, sold: [] }, deep: { members: { [DEV]: { via: 'seed' }, [SIDE]: { via: 'eth' }, [PAID]: { via: 'funder' } }, sold: [{ wallet: SIDE, via: 'eth', tx: '0x1' }] } });

test('who is told: only what was read against it', () => {
  assert.deepEqual(R.row(job(['DEV_SIDE_WALLET_SOLD', 'TRADES_UNAVAILABLE', 'VOLUME_24H_LOW']), state()).why, ['DEV_SIDE_WALLET_SOLD', 'VOLUME_24H_LOW']);
  for (const j of [job([], {}, { passed: true }), job(['TRADES_UNAVAILABLE'], {}, { unchecked: true }), job(['VALUATION_ABOVE_MAX']), job(['SCAN_TIMEOUT', 'VALUATION_ABOVE_MAX']), job(['DEV_SOLD'], { kind: 'wallet' })]) assert.equal(R.row(j, state()), null);
  assert.equal(R.put(job(['DEV_SOLD']), state(), 'k', true).length, 0);                                  // the server's own rounds do not count
  assert.deepEqual(R.put(job(['DEV_SOLD']), state(), 'k', false)[0].slice(0, 3), ['HSET', 'k', T]);
  assert.deepEqual(R.put(job([], {}, { passed: true }), state(), 'k', false), [['HDEL', 'k', T]]);         // read again and clean: it leaves
  assert.deepEqual(R.put(job(['DEV_SOLD']), null, 'k', false).length, 1);
});

test('its wallets: the dev, who sold, who was fed, and the group only when it is a reason', () => {
  assert.deepEqual(R.wallets(state()), [[DEV, 'd', null, 0], [SIDE, 's', null, 1], [PAID, 'f', null, 0]]);
  const own = state(); own.dev.sold = [{ tx: '0x2' }]; own.deep.sold = [{ wallet: SIDE, via: 'lp' }];
  assert.deepEqual(R.wallets(own).map(w => w[3]), [1, 0, 0]);                                              // taking the liquidity out is not a sale of the token
  const g = lv => ({ ...state(), hands: { lv, it: [{ k: 'GROUP', n: 3, now: 40, peak: 41, how: ['payer'] }], wl: [[a(9), 'p', 0], [a(7), 'g', 20.123], [SIDE, 'g', 5]] } });
  const w = R.wallets(g('refuse')); assert.deepEqual([w[0], w.find(x => x[0] === a(7)), w.find(x => x[0] === SIDE)], [[a(9), 'p', 0, 0], [a(7), 'g', 20.12, 0], [SIDE, 'g', 5, 1]]);
  assert.deepEqual(R.wallets(g('alert')), R.wallets(state())); assert.equal(R.row(job(['DEV_SOLD']), g('alert')).hd, undefined);      // a suspicion that refuses nobody stays inside
});

test('the group of a refusal is known by address, and the public result does not carry it', () => {
  const P = Array.from({ length: 20 }, (_, i) => a(i + 100)), S = 10n ** 20n, d = { supply: S, birth: 1, near: 1, big: [], people: new Set(P), bal: new Map(P.map(p => [p, S * 3n / 1000n])), T: P.map((p, i) => [50000 + 977 * i, i, '0x' + i, a(50), p, S * 3n / 1000n]) };
  const items = H.judge('robinhood', d, [], Object.fromEntries(P.map((p, i) => [p, i < 12 ? a(99) : 0]))), v = H.verdict(items), W = H.behind(d, items, v);
  assert.equal(v.lv, 'refuse'); assert.deepEqual(W[0].slice(0, 2), [a(99), 'p']); assert.equal(W.filter(w => w[1] === 'g').length, 12);
  assert.ok(!JSON.stringify(v).includes(a(100)));
});

test('the list of the page: newest first, a day and a bit, one line per token, and it goes with the accepted ones', async () => {
  const redis = createMockRedis(), url = await redis.listen();
  try {
    const q = new Q.Queue(new L.RestStore(url, 'test-token'), { VERCEL_ENV: 'preview' }), now = Math.floor(Date.now() / 1000), put = (n, at) => q.cmd('HSET', q.k('ref'), a(n), JSON.stringify({ sym: 'T' + n, at, why: ['DEV_SOLD'], wl: [] }));
    for (let n = 10; n < 30; n++) await put(n, now - n); await put(5, now - 40 * 3600);
    const r = await q.passed();
    assert.deepEqual([r.refused.length, r.refused[0].token, r.tokens], [R.KEEP_N, a(10), []]);
    assert.equal((await q.cmd('HGETALL', q.k('ref'))).length, 2 * R.KEEP_N);
  } finally { await redis.close(); }
});

test('the page: what the site says of a token comes first, and nothing raw gets in', () => {
  const src = fs.readFileSync(path.join(__dirname, '..', 'scripts/rejected_map.js'), 'utf8'), fn = n => { const i = src.indexOf('function ' + n + '('); return src.slice(i, src.indexOf('\n}\n', i) + 3); };
  const te = [{ full: a(20), id: 'x', kl: 1 }], now = Date.now() / 1000, P2 = { data: [{ token: a(22), at: now }] };
  const F = new Function('te', 'nxV3P2', 'NXRJ', 'NXRJK', 'NXRJS', 'NXRJR', 'NXNETS', 'nxV3P2Sym', 'nxV3Inject', 'const NXRF = {raw: null, by: new Map()};' + fn('nxRjRef') + fn('nxRjSent') + 'return {NXRF, nxRjRef, nxRjSent}')(te, P2, {}, { scan: 8, day: 86400 }, {}, { p: 1, d: 1, g: 1, s: 1, f: 1 }, { robinhood: 1, base: 1, ink: 1 },
    s => '$' + String(s || 'TOKEN').replace(/^\$/, '').replace(/[^\w .$#·-]/g, '').slice(0, 20), (x, ch) => { const t = { full: x.token, sym: x.sym, chain: ch, id: 'n' + x.token }; te.push(t); return t; });
  const x = (n, o = {}) => ({ token: a(n), sym: 'S' + n, ch: 'base', at: now - 60, id: '0123456789ab', why: ['DEV_SOLD'], rj: 1, wl: [[a(9), 'd', 1, 1], ['<b>', 'd'], [a(8), 'zz']], ...o });
  F.nxRjRef([x(20), x(21, { sym: '<img onerror=1>', why: ['DEV_SOLD', '<script>'], id: '"><x' }), x(22, { at: now - 99 }), x(23, { at: now - 2 * 86400 }), x(24, { ch: 'bnb' }), x(25, { why: ['<b>'] }), null, { token: 'no' }]);
  const L1 = F.nxRjSent(); assert.deepEqual(L1.map(t => [t.full, t.sym, t.chain, t.sr.id, t.sr.r.why, t.sr.r.list, t.sr.r.k]), [[a(21), '$img onerror1', 'base', null, ['DEV_SOLD'], 0, 'perm']]);
  assert.deepEqual(F.NXRF.by.get(a(21)).wl, [[a(9), 'd', 1, 1, []]]);
  F.nxRjRef(undefined); assert.equal(F.nxRjSent().length, 1);                                               // an older server says nothing of them: what is there stays
});

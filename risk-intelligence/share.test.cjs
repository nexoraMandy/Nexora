// The picture, the price and the link of a token or a wallet (api/logo.js, chart.js, share.js, card.js): only what is on the site, and nothing a project
// writes in its name or its picture can reach the page as code.
const test = require('node:test'), assert = require('node:assert/strict');
const {logoId, logoUrl} = require('../api/_logo.cjs');
const {rows, range} = require('../api/chart.js');
const {mapNow, usd, short} = require('../api/_share.cjs');
const {svg} = require('../api/card.js');
const W = require('../api/_share_wallets.json');
const TOK = '0x' + 'ab'.repeat(20), OUT = '0x' + 'cd'.repeat(20);

const answer = b => ({ok: true, status: 200, json: async () => b, headers: new Map([['content-type', 'application/json']]), arrayBuffer: async () => new ArrayBuffer(0)});
function world(list, pair) {
  for (const k of Object.keys(require.cache)) if (/\/api\//.test(k)) delete require.cache[k];        // (the functions keep the last answers in memory)
  const asked = [], real = global.fetch;
  global.fetch = async u => { asked.push(String(u)); u = String(u); return /top10\.json/.test(u) ? answer({list, rejected: []}) : /base\.json|wallets\.json/.test(u) ? answer({list: [], rejected: []}) : /dexscreener\.com\/tokens/.test(u) ? answer(pair ? [pair] : []) : {ok: false, status: 404, json: async () => ({})}; };
  return {asked, back: () => { global.fetch = real; }};
}
function call(file, query, method = 'GET') {
  const res = {h: {}, code: 200, setHeader(k, v) { this.h[k] = v; return this; }, status(c) { this.code = c; return this; }, send(b) { this.body = b; return this; }, json(b) { this.body = b; return this; }, end() { return this; }};
  return Promise.resolve(require(file)({method, query, headers: {}}, res)).then(() => res);
}

test('a picture comes only from the picture server of DEX Screener', () => {
  assert.equal(logoId('https://cdn.dexscreener.com/cms/images/AbC_12-x9?width=800', TOK), 'AbC_12-x9');
  for (const u of ['https://evil.example/cms/images/AbC_12-x9', 'http://cdn.dexscreener.com/cms/images/AbC_12-x9', 'https://cdn.dexscreener.com/cms/images/../../x', 'https://cdn.dexscreener.com/cms/images/a"onload=1', 'javascript:alert(1)', null, 5]) assert.equal(logoId(u, TOK), null);
  assert.match(logoUrl('AbC_12-x9', 256, 'png'), /^https:\/\/cdn\.dexscreener\.com\/cms\/images\/AbC_12-x9\?/);
});
test('the price is only what the candles say: no hole is filled', () => {
  const d = {data: {attributes: {ohlcv_list: [[300, 1, 3, 1, 2, 9], [100, 1, 1, 1, 1, 9], [200, null, null, null, null, 0], [300, 1, 9, 9, 9, 9], [400, 1, 1, 1, 0, 0]]}}};
  assert.deepEqual(rows(d), [[100, 1, 1, 1], [300, 2, 3, 1]]);
  assert.deepEqual(rows({}), []);
});
test('the periods of the chart: a day every 15 min, a week and a month every hour, the life hour by hour while it fits', () => {
  assert.deepEqual(range('d', 500).slice(0, 2), [86400, 900]); assert.deepEqual(range('w', 500).slice(0, 2), [604800, 3600]); assert.deepEqual(range('m', 500).slice(0, 2), [2592000, 3600]);
  assert.deepEqual([20, 500, 2000, 5000].map(age => range('a', age).slice(0, 2)), [[0, 900], [0, 3600], [0, 14400], [0, 43200]]);
  for (const [r, age] of [['d', 9], ['w', 9], ['m', 9], ['a', 20], ['a', 980], ['a', 3800], ['a', 9000], ['', 100], ['', 900]]) assert.ok(+range(r, age)[2].match(/limit=(\d+)/)[1] <= 1000, 'GeckoTerminal gives 1000 at most');
});
test('a line of another price is never sent', async () => {
  const S = require('../api/_market_tokens.json'), k = (Array.isArray(S) ? S : S.tokens || []).find(t => t.chain === 'robinhood' && t.pool) , real = global.fetch, now = Math.floor(Date.now() / 1000), at = v => Array.from({length: 40}, (_, i) => [now - i * 3600, v, v, v, v, 1]);
  const pair = {chainId: 'robinhood', baseToken: {address: k.token || k.address}, quoteToken: {address: '0x0bd7d308f8e1639fab988df18a8011f41eacad73'}, pairAddress: k.pool, priceUsd: '0.001', liquidity: {usd: 9000}, priceChange: {h1: 0, h6: 0, h24: 0}, pairCreatedAt: (now - 40 * 3600) * 1000};
  let v = .015;
  global.fetch = async u => /dexscreener/.test(u) ? answer([pair]) : /ohlcv/.test(u) ? answer({data: {attributes: {ohlcv_list: at(v)}}}) : {ok: false, status: 503, json: async () => ({})};
  const wait = global.setTimeout; global.setTimeout = (f, ms, ...a) => wait(f, Math.min(ms, 5), ...a);
  try {
    assert.equal((await call('../api/chart.js', {t: k.token || k.address, r: 'w'})).code, 503);
    v = .0011; const r = await call('../api/chart.js', {t: k.token || k.address, r: 'w'}); assert.equal(r.code, 200); assert.equal(r.body.step, 3600); assert.equal(r.body.src, 'gecko');
    assert.equal((await call('../api/chart.js', {t: k.token || k.address, r: 'x'})).code, 400);
  } finally { global.fetch = real; global.setTimeout = wait; }
});
test('what is not on the site has no picture, no chart and no card', async () => {
  const w = world([]);
  try {
    assert.equal((await call('../api/logo.js', {t: OUT})).code, 404);
    assert.equal((await call('../api/chart.js', {t: OUT})).code, 404);
    const c = await call('../api/card.js', {k: 't', a: OUT}); assert.equal(c.code, 302); assert.equal(c.h.Location, '/og.jpg');
    assert.equal(await require('../api/_share.cjs').info('w', OUT), null);
    assert.ok(!w.asked.some(u => /dexscreener|geckoterminal/.test(u)), 'nobody was asked about a token from outside');
  } finally { w.back(); }
});
test('a token that just passed the scan has its picture at once, and "no picture" is never kept for long', async () => {
  const pair = img => ({chainId: 'robinhood', baseToken: {address: TOK, symbol: 'NEW'}, info: img ? {imageUrl: 'https://cdn.dexscreener.com/cms/images/' + img + '?width=64'} : {}});
  let img = null, passed = [], t = Date.now(); const w = world([]), was = global.fetch, now = Date.now; Date.now = () => t;
  global.fetch = async u => /passed=1/.test(u) ? answer({tokens: passed}) : /dexscreener\.com\/tokens/.test(u) ? answer([pair(img)]) : /cms\/images/.test(u) ? {ok: true, status: 200, headers: new Map([['content-type', 'image/webp']]), arrayBuffer: async () => new Uint8Array([1, 2, 3]).buffer} : was(u);
  try {
    let r = await call('../api/logo.js', {t: TOK}); assert.equal(r.code, 404); assert.match(r.h['Vercel-CDN-Cache-Control'], /s-maxage=20$/); assert.match(r.h['Cache-Control'], /max-age=10$/);
    passed = [{token: TOK}]; t += 21000; r = await call('../api/logo.js', {t: TOK}); assert.equal(r.code, 404, 'on the map, and the project has no picture yet');
    img = 'AbCdEf123'; t += 16000; r = await call('../api/logo.js', {t: TOK}); assert.equal(r.code, 200, 'the picture came');
    img = 'Other98765'; t += 16000; r = await call('../api/logo.js', {t: TOK, v: 'Other98765'}); assert.equal(r.code, 200); assert.match(r.h['Cache-Control'], /max-age=604800/, 'the new picture, not the old one');
  } finally { Date.now = now; global.fetch = was; w.back(); }
});
test('a token of the page keeps its name on the card when the price source does not answer', async () => {
  // (seen on the test site on 02/01/2027: the card of a token of Solana came out with its address for a name; its robot does not run there, and DEX Screener did not answer)
  const S = require('../api/_share_tokens.json'), M = require('../api/_market_tokens.json');
  assert.ok(S.sy && Object.keys(S.sy).length >= M.length - 1, 'the build writes the name of every token of the page');
  const pick = chain => { const t = M.find(t => t.chain === chain && S.sy[t.chain === 'solana' ? t.address : t.address.toLowerCase()]); return t && (t.chain === 'solana' ? t.address : t.address.toLowerCase()); };
  const w = world([]);          // the lists of the robots are empty and DEX Screener answers nothing
  try {
    const {info} = require('../api/_share.cjs');
    for (const a of [pick('robinhood'), pick('solana')].filter(Boolean)) {
      const d = await info('t', a);
      assert.ok(d, a); assert.equal(d.name, '$' + S.sy[a]); assert.equal(d.fdv, null, 'and no number is made up');
    }
  } finally { w.back(); }
});

test('a wrong request is refused', async () => {
  for (const q of [{t: 'x'}, {}, {t: TOK, url: 'https://evil.example'}]) { assert.equal((await call('../api/logo.js', q)).code, 400); assert.equal((await call('../api/chart.js', q)).code, 400); }
  for (const q of [{k: 'x', a: TOK}, {k: 't', a: '0x1'}, {k: 't', a: TOK, d: '<svg>'}, {k: 't', a: TOK, u: '1'}]) assert.equal((await call('../api/card.js', q)).code, 400);
  assert.equal((await call('../api/share.js', {k: 't', a: TOK}, 'POST')).code, 405);
});
test('the wallets of a card are the ones of the map now: read again and changed at midnight', () => {
  const built = {scoresAt: 'A', styles: [5, 60], list: [['0xa', 90, 'robinhood', 2, 9, .9, 100], ['0xb', 80, 'base', 30, 5, .8, 50], ['0xc', 70, 'robinhood', 90, 5, .6, 20]]};
  const rot = {scoresAt: 'A', now: [{a: '0xb', s: 95.04, n: 10, w: 7, pnl: 60, hd: 3}], swaps: [{out: {a: '0xc'}, in: {a: '0xd', s: 85, n: 4, w: 4, pnl: 7, hd: 70}}]};
  const L = mapNow(built, rot);
  assert.deepEqual(L.map(w => [w.a, w.score]), [['0xb', 95], ['0xa', 90], ['0xd', 85]]);
  assert.equal(L[0].won, .7); assert.equal(L[2].held, 70);
  assert.deepEqual(mapNow(built, {...rot, scoresAt: 'B'}).map(w => w.a), ['0xa', '0xb', '0xc'], 'the changes of another build are not used');
});
test('the file of the wallets has only what the page shows, in the order of the page', () => {
  assert.deepEqual(Object.keys(W).sort(), ['list', 'scoresAt', 'styles']);
  const {ADDR, isSol} = require('../api/_addr.cjs');
  assert.ok(W.list.length && W.list.every(w => w.length === 7 && ADDR.test(w[0]) && isSol(w[0]) === (w[2] === 'solana')));
  // one map, one order: the wallets of Solana have their places among the others (02/01/2027)
  for (let i = 1; i < W.list.length; i++) assert.ok(W.list[i - 1][1] >= W.list[i][1]);
});
test('a name with code in it is written as text, in the page and in the picture', async () => {
  const w = world([{token: TOK, sym: '"><svg/a=1>', fdv: 26300, liq: 12000, chg24: -13.5}]);
  try {
    const r = await call('../api/share.js', {k: 't', a: TOK});
    assert.equal(r.code, 200); assert.ok(!r.body.includes('"><svg/a=1>'), 'escaped'); assert.match(r.body, /&quot;&gt;&lt;svg\/a=1&gt;/);
    assert.match(r.body, /property="og:image" content="https:\/\/nexorapons\.app\/api\/card\?k=t&amp;a=0x(ab){20}&amp;d=\d{10}"/);
    assert.match(r.body, new RegExp('#/t/' + TOK)); assert.match(r.body, /not a recommendation/);
    const d = await require('../api/_share.cjs').info('t', TOK); assert.equal(d.state, 'PASSED THE FILTER · WATCH'); assert.ok(!svg(d, null).includes('<svg/a=1>'));
  } finally { w.back(); }
});
test('numbers of a card', () => {
  assert.deepEqual([usd(null), usd(8879), usd(26300), usd(12000), usd(1.25e6), usd(-313)], ['—', '$8,879', '$26.3K', '$12K', '$1.25M', '−$313']);
  assert.equal(short('0xe6d48a2da6107f3e0ed72191072a25236f575994'), '0xE6D4…5994');
});
test('the link of the site has its picture: the whole address (X shows a grey box without it), and a new one when the picture changes', () => {
  const fs = require('fs'), path = require('path'), root = path.join(__dirname, '..'), jpg = fs.readFileSync(path.join(root, 'og.jpg'));
  const v = require('crypto').createHash('sha256').update(jpg).digest('hex').slice(0, 8), page = fs.readFileSync(path.join(root, 'index.html'), 'utf8');
  assert.deepEqual([...page.matchAll(/<meta property="og:image" content="([^"]*)"/g)].map(m => m[1]), ['https://nexorapons.app/og.jpg?v=' + v]);
  assert.ok(jpg.length < 300e3, 'WhatsApp skips heavy pictures');
});

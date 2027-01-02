// The record of every token that entered the list, as the page SIGNALS gets it (api/_record.cjs, /api/activity?sg=1).
const test = require('node:test'), assert = require('node:assert');
const R = require('../api/_record.cjs'), seed = require('../api/_record_seed.json');
const A = '0x' + 'a'.repeat(40), B = '0x' + 'b'.repeat(40), C = '0x' + 'c'.repeat(40);
const feed = (quotes, status) => () => async () => ({queriedAt: 1700000000000, quotes, status});

test('a row goes out field by field, and nothing else', () => {
  const r = R.clean(A, {c: 'base', s: 'TKN<script>', i: 100.4, ip: 1e-5, mp: 3e-5, ma: 150, sp: 1e9, p: 2e-5, pa: 190, u: '0x' + '1'.repeat(64), on: 0, o: 180, w: ['DEV_SOLD', 'bad code', 7], k: 'perm', n: 2, ri: 170, e: 1,
    secret: 'x', weights: [1, 2]});
  assert.deepStrictEqual(r, {t: A, c: 'base', s: 'TKNscript', i: 100, ip: 1e-5, mp: 3e-5, on: 0, n: 2, ma: 150, sp: 1e9, p: 2e-5, pa: 190, u: '0x' + '1'.repeat(64), e: 1, ri: 170, o: 180, w: ['DEV_SOLD'], k: 'perm'});
  assert.strictEqual(R.clean('0xzz', {c: 'base', i: 1, ip: 1}), null);
  assert.strictEqual(R.clean(A, {c: 'solana', i: 1, ip: 1}), null);
  // Solana (02/01/2027): its address goes out with its own capital and small letters, and never under the name of another network
  const S = '7yV9JzdVQoE5NA6A9fpU82kHoZhYJ5YV7ejuND6Kpump';
  assert.deepStrictEqual(R.clean(S, {c: 'solana', s: 'PIXEL', i: 10, ip: 2e-5, on: 1, n: 1, u: 'Fm1zoHFhzSnvXxGzWq5dQRDWvbN1Jp1vNf4yp6G8pump'}), {t: S, c: 'solana', s: 'PIXEL', i: 10, ip: 2e-5, mp: 2e-5, on: 1, n: 1, u: 'Fm1zoHFhzSnvXxGzWq5dQRDWvbN1Jp1vNf4yp6G8pump'});
  assert.strictEqual(R.clean(S, {c: 'base', i: 1, ip: 1}), null);
  assert.strictEqual(R.clean(S.toLowerCase().replace(/l/g, 'L') + '0', {c: 'solana', i: 1, ip: 1}), null);      // 0 is not a letter of base58
  assert.strictEqual(R.clean(A, {c: 'base', i: 1}), null);                 // without the price at the entry there is nothing to tell
  assert.strictEqual(R.clean(A, {c: 'base', i: 1, ip: 2, mp: 1}).mp, 2);   // the highest is never below the entry
});

test('what a robot wrote is newer than the seed, and the newest entry comes first', () => {
  const rows = R.merge({tokens: {[A]: {c: 'base', i: 100, ip: 1, on: 1, n: 1}, [B]: {c: 'ink', i: 300, ip: 1, on: 1, n: 1}}},
    [null, {version: 1, tokens: {[A]: {c: 'base', i: 100, ip: 1, on: 0, o: 500, w: ['DEV_SOLD'], k: 'perm', n: 1}, [C]: {c: 'base', i: 200, ip: 1, on: 1, n: 1}}}, {version: 2, tokens: {[B]: {c: 'ink', i: 1, ip: 9, on: 0}}}]);
  assert.deepStrictEqual(rows.map(r => r.t), [B, C, A]);
  assert.strictEqual(rows[2].on, 0);
  assert.strictEqual(rows[0].ip, 1);                                       // a file of another version is not read
});

test('the price of now: a quote, no market left, or the last price the robot saw', async () => {
  const s = {at: 50, tokens: {[A]: {c: 'base', i: 100, ip: 1e-5, p: 2e-5, pa: 120, on: 1, n: 1}, [B]: {c: 'ink', i: 100, ip: 1e-5, p: 5e-6, pa: 130, on: 0, o: 140, n: 1},
    [C]: {c: 'robinhood', i: 90, ip: 1e-5, p: 7e-6, pa: 95, on: 0, o: 99, n: 1}}};
  const d = await R.signals(s, [], {make: feed({['base:' + A]: {priceUsd: 4e-5, fdv: 40000, liquidityUsd: 9000}}, {['base:' + A]: 'available', ['ink:' + B]: 'unavailable', ['robinhood:' + C]: 'provider_error'}), now: () => 1700000100000});
  const by = Object.fromEntries(d.tokens.map(r => [r.t, r]));
  assert.deepStrictEqual([by[A].p, by[A].q, by[A].v, by[A].l, by[A].pa], [4e-5, 1, 40000, 9000, 1700000000]);
  assert.deepStrictEqual([by[B].x, by[B].p, by[B].q], [1, 5e-6, undefined]);      // no pair any more: said so, with the last price seen
  assert.deepStrictEqual([by[C].x, by[C].p, by[C].pa], [undefined, 7e-6, 95]);    // the provider did not answer: nothing is claimed
  assert.strictEqual(d.version, 1);
  assert.match(d.note, /Not a buy signal/);
});

test('a token of Solana gets the price of now too: the feed names it in small letters, the row keeps its own', async () => {
  const S = '7yV9JzdVQoE5NA6A9fpU82kHoZhYJ5YV7ejuND6Kpump';
  const d = await R.signals({at: 1, tokens: {}}, [{version: 1, tokens: {[S]: {c: 'solana', s: 'PIXEL', i: 100, ip: 1e-5, p: 1e-5, pa: 100, on: 1, n: 1}}}],
    {make: rows => { assert.deepStrictEqual(rows, [{chain: 'solana', address: S}]); return async () => ({queriedAt: 1700000000000, quotes: {['solana:' + S.toLowerCase()]: {priceUsd: 3e-5, fdv: 30000}}, status: {}}); }, now: () => 1700000100000});
  assert.deepStrictEqual([d.tokens[0].t, d.tokens[0].p, d.tokens[0].q, d.tokens[0].v], [S, 3e-5, 1, 30000]);
});

test('the seed of the project: every token with its entry, and the ones that left are there', () => {
  const rows = R.merge(seed, []);
  assert.ok(rows.length > 100);
  assert.ok(rows.some(r => !r.on) && rows.some(r => r.on));
  for (const r of rows) {
    assert.ok(r.ip > 0 && r.mp >= r.ip && r.i > 1797000000);
    if (!r.on) assert.ok(r.o >= r.i, r.s);
    assert.deepStrictEqual(Object.keys(r).filter(k => !['t', 'c', 's', 'i', 'ip', 'mp', 'ma', 'sp', 'p', 'pa', 'u', 'on', 'o', 'w', 'k', 'n', 'ri', 'e'].includes(k)), []);
  }
});

test('the robots and the page read the same file names', () => {
  const fs = require('fs'), path = require('path'), root = path.join(__dirname, '..');
  const act = fs.readFileSync(path.join(root, 'api/activity.js'), 'utf8');
  assert.match(act, /readState\('record_' \+ f \+ '\.json'\)/);
  for (const [file, name] of [['top10.py', 'top10'], ['base_live.py', 'base'], ['ink_live.py', 'ink']])
    assert.match(fs.readFileSync(path.join(root, 'scripts/radar', file), 'utf8'), new RegExp("record\\.keep\\(\\w+, '" + name + "'"));
  assert.match(fs.readFileSync(path.join(root, 'scripts/radar/record.py'), 'utf8'), /f'record_\{name\}\.json'/);
});

'use strict';
// Tests of NEXORA PREMIUM on the server (21/12/2026): the $NEXORA balance check (api/_premium.cjs) and the scan queue refusing a
// submission without it (api/scan.js). No network: the RPC call (L.batch) is replaced and the queue runs on an in-memory Redis.
//   node --test risk-intelligence/premium.test.cjs
const test = require('node:test');
const assert = require('node:assert/strict');
const path = require('node:path');
const { createMockRedis } = require('./scan-mock-redis.cjs');

const API = path.join(__dirname, '..', 'api');
const L = require(path.join(API, '_scan_lib.cjs'));
const P = require(path.join(API, '_premium.cjs'));

const HOLDER = '0x5ffc2cb505ee26777ccd847b23a57b3361acd068';
const UNIT = 10n ** 18n;
const hex = n => '0x' + n.toString(16).padStart(64, '0');

async function withBalance(value, fn) {
  const saved = L.batch;
  const seen = [];
  L.batch = async calls => { seen.push(calls); return calls.map(() => (value == null ? null : hex(value))); };
  try { await fn(seen); } finally { L.batch = saved; }
}

test('config comes from the build: $NEXORA on Robinhood, 250,000 minimum', () => {
  assert.equal(P.CFG.on, true);
  assert.equal(P.CFG.token, '0xe3dc40f3951b4a4079ec689e6e59e57be2707fd6');
  assert.equal(P.CFG.min, 250000);
  assert.equal(P.CFG.dec, 18);
  assert.equal(P.CFG.chain, 4663);
});

test('no holder or a bad address = no_wallet, without calling the RPC', async () => {
  await withBalance(0n, async seen => {
    for (const h of [undefined, null, '', '0x123', 'abc', HOLDER + '00']) {
      assert.deepEqual(await P.check(h), { ok: false, reason: 'no_wallet' });
    }
    assert.equal(seen.length, 0);
  });
});

test('balanceOf of the holder on the $NEXORA contract', async () => {
  await withBalance(250000n * UNIT, async seen => {
    const r = await P.check(HOLDER.toUpperCase().replace('0X', '0x'));
    assert.equal(r.ok, true);
    const [[method, [call, tag]]] = seen[0];
    assert.equal(method, 'eth_call');
    assert.equal(call.to, P.CFG.token);
    assert.equal(call.data, '0x70a08231' + HOLDER.slice(2).padStart(64, '0'));
    assert.equal(tag, 'latest');
  });
});

test('exactly the minimum passes; one wei less does not', async () => {
  await withBalance(250000n * UNIT, async () => {
    assert.deepEqual(await P.check(HOLDER), { ok: true, reason: null, tokens: 250000 });
  });
  await withBalance(250000n * UNIT - 1n, async () => {
    const r = await P.check(HOLDER);
    assert.equal(r.ok, false);
    assert.equal(r.reason, 'low_balance');
    assert.ok(r.tokens > 249999.9 && r.tokens <= 250000);
  });
  await withBalance(1234n * UNIT + UNIT / 2n, async () => {
    assert.deepEqual(await P.check(HOLDER), { ok: false, reason: 'low_balance', tokens: 1234.5 });
  });
});

test('RPC without an answer = unavailable (never lets it through)', async () => {
  await withBalance(null, async () => {
    assert.deepEqual(await P.check(HOLDER), { ok: false, reason: 'unavailable' });
  });
});

test('turned off in the build = no check', async () => {
  const saved = P.CFG.on;
  P.CFG.on = false;
  try {
    await withBalance(0n, async seen => {
      assert.deepEqual(await P.check(null), { ok: true, off: true });
      assert.equal(seen.length, 0);
    });
  } finally { P.CFG.on = saved; }
});

// The handler of /api/scan, with the queue on an in-memory Redis.
async function post(body, seed) {
  const redis = createMockRedis();
  const url = await redis.listen();
  for (const [k, v] of Object.entries(seed || {})) await new L.RestStore(url, 'test-token').cmd('SET', k, v);
  const env = { ...process.env };
  process.env.KV_REST_API_URL = url;
  process.env.KV_REST_API_TOKEN = 'test-token';
  process.env.VERCEL_ENV = 'preview';
  const handler = require(path.join(API, 'scan.js'));
  const out = { code: 0, body: null, headers: {} };
  const res = {
    setHeader(k, v) { out.headers[k.toLowerCase()] = v; },
    status(c) { out.code = c; return this; },
    json(b) { out.body = b; return this; },
  };
  try {
    await handler({ method: 'POST', body, query: {}, headers: {}, socket: {} }, res);
  } finally {
    for (const k of ['KV_REST_API_URL', 'KV_REST_API_TOKEN', 'VERCEL_ENV']) {
      if (env[k] == null) delete process.env[k]; else process.env[k] = env[k];
    }
    await redis.close();
  }
  return out;
}

test('/api/scan: no holder = 403 premium_required, nothing queued', async () => {
  await withBalance(0n, async seen => {
    const r = await post({ address: '0x4e25ae79a1bba3a3aed68e9aa0ee2437ba70f086' });
    assert.equal(r.code, 403);
    assert.deepEqual(r.body, { error: 'premium_required', reason: 'no_wallet', min: 250000, have: null, ...(P.FREE ? { free: { day: P.FREE } } : {}) });
    assert.equal(seen.length, 0);
  });
});

test('/api/scan: holder below the minimum = 403 with the balance (and, with the free scan of the day on, when the next one comes)', async () => {
  await withBalance(1000n * UNIT, async () => {
    if (!P.FREE) {
      const r = await post({ address: '0x4e25ae79a1bba3a3aed68e9aa0ee2437ba70f086', holder: HOLDER });
      assert.equal(r.code, 403);
      return assert.deepEqual(r.body, { error: 'premium_required', reason: 'low_balance', min: 250000, have: 1000 });
    }
    // the free scan of this wallet was used 3 hours ago: refused, with the moment the next one opens (nothing is read on the chain for it)
    const used = Date.now() - 3 * 3600e3;
    const r = await post({ address: '0x4e25ae79a1bba3a3aed68e9aa0ee2437ba70f086', holder: HOLDER.toUpperCase().replace('0X', '0x') }, { ['nx:scan:preview:free:w:' + HOLDER]: String(used) });
    assert.equal(r.code, 403);
    assert.deepEqual(r.body, { error: 'premium_required', reason: 'free_used', min: 250000, have: 1000, free: { day: P.FREE, next: used + 86400e3 } });
  });
});

test('/api/scan: balance cannot be read = 503, not queued', async () => {
  await withBalance(null, async () => {
    const r = await post({ address: '0x4e25ae79a1bba3a3aed68e9aa0ee2437ba70f086', holder: HOLDER });
    assert.equal(r.code, 503);
    assert.deepEqual(r.body, { error: 'unavailable' });
  });
});

test('/api/scan: a bad address is refused before the balance is read', async () => {
  await withBalance(0n, async seen => {
    const r = await post({ address: 'hello', holder: HOLDER });
    assert.equal(r.code, 400);
    assert.equal(seen.length, 0);
  });
});

// ONE FREE SCAN A DAY for a connected wallet without the minimum (02/01/2027; api/_scan_queue.cjs freeLook / freeTake). Counted by the wallet,
// by the visitor and for everybody in the day: nobody signs anything, so an address alone proves nothing.
const Q = require(path.join(API, '_scan_queue.cjs'));
async function withQueue(fn) {
  const redis = createMockRedis();
  const url = await redis.listen();
  try { await fn(new Q.Queue(new L.RestStore(url, 'test-token'), { VERCEL_ENV: 'preview' }), new L.RestStore(url, 'test-token')); } finally { await redis.close(); }
}
const W1 = '0x' + '1'.repeat(40), W2 = '0x' + '2'.repeat(40), W3 = '0x' + '3'.repeat(40);

test('free scan: one a day for a wallet; the pass is spent only when it is taken', async () => {
  await withQueue(async q => {
    const now = 1_800_000_000_000;
    assert.equal((await q.freeLook(W1, '1.1.1.1', now)).ok, true);
    assert.equal((await q.freeLook(W1, '1.1.1.1', now)).ok, true);          // looking spends nothing
    assert.deepEqual(await q.freeTake(W1, '1.1.1.1', now), { used: 1, next: now + 86400e3 });
    assert.deepEqual(await q.freeLook(W1, '1.1.1.1', now + 5000), { ok: false, reason: 'free_used', next: now + 86400e3 });
    assert.deepEqual(await q.freeLook(W1, '9.9.9.9', now + 5000), { ok: false, reason: 'free_used', next: now + 86400e3 });      // the same wallet from somewhere else
  });
});

test('free scan: typing another address gives nothing more to the same visitor, and another visitor has its own', async () => {
  await withQueue(async q => {
    const now = 1_800_000_000_000;
    await q.freeTake(W1, '1.1.1.1', now);
    assert.equal((await q.freeLook(W2, '1.1.1.1', now + 1000)).reason, 'free_used');
    assert.equal((await q.freeLook(W2, '2.2.2.2', now + 1000)).ok, true);
  });
});

test('free scan: all the free scans of a day have a ceiling, and the next day opens again', async () => {
  await withQueue(async (q, store) => {
    const now = 1_800_000_000_000, day = Math.floor(now / 86400e3);
    await store.cmd('SET', 'nx:scan:preview:free:d:' + day, '100000');
    assert.deepEqual(await q.freeLook(W3, '3.3.3.3', now), { ok: false, reason: 'free_full', next: (day + 1) * 86400e3 });
    assert.equal((await q.freeLook(W3, '3.3.3.3', (day + 1) * 86400e3 + 1)).ok, true);
  });
});

test('free scan: the build turns it on, and the page and the server say the same thing', () => {
  const fs = require('node:fs'), scan = fs.readFileSync(path.join(API, 'scan.js'), 'utf8');
  assert.match(scan, /queue\.freeLook\(holder, clientIp\(req\)\)/);
  assert.match(scan, /free && !r\.reused \? await queue\.freeTake/);          // a scan that did not enter the queue spends nothing
  if (!P.FREE) return;
  assert.equal(P.CFG.freeScan, 1);
  const page = fs.readFileSync(path.join(API, '..', 'index.html'), 'utf8');
  assert.match(page, /if \(why === "queue" && freeOk\(\)\) return false;/);
  assert.match(page, /nxPrFreeSeen\(r\); return r;/);
});

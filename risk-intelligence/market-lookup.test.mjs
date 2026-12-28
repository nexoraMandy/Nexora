// The lookup of Mandy's terminal (scripts/mandy_backend/market.mjs): a token whose only pools are Uniswap V4 was thrown away
// (the pool id has 64 characters, not the 40 of an address) and the terminal said it found nothing ($HYDRA on Base, 28/12/2026).
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { lookupMarket } from '../scripts/mandy_backend/market.mjs';

const CA = '0xb20000000000000000000065ed91aad9b9c8a833';
const V4 = '0x752ced47cbdf3795dfa203e94752986a328ac820c28c812f4712a565702c7292';
const pool = (pairAddress, extra = {}) => ({ chainId: 'base', pairAddress, baseToken: { address: CA, name: 'Hydra', symbol: 'HYDRA' },
  liquidity: { usd: 29877 }, volume: { h24: 5576 }, txns: { h24: { buys: 159, sells: 61 } }, fdv: 42607, ...extra });
const search = { kind: 'address', reference: CA, chain: 'unknown' };

async function withPairs(pairs, run) {
  const real = globalThis.fetch;
  globalThis.fetch = async () => new Response(JSON.stringify({ pairs }), { status: 200 });
  try { return await run(); } finally { globalThis.fetch = real; }
}

test('a token that only has Uniswap V4 pools is found', async () => {
  const r = await withPairs([pool(V4)], () => lookupMarket(search));
  assert.equal(r.outcome, 'match');
  assert.deepEqual([r.results[0].symbol, r.results[0].chain, r.results[0].pair, r.results[0].buys24h], ['HYDRA', 'base', V4, 159]);
});

test('V2 and V3 pools (an address) still work, and the deepest pool is the one shown', async () => {
  const v3 = '0x' + 'ab'.repeat(20);
  const r = await withPairs([pool(V4, { liquidity: { usd: 10 } }), pool(v3)], () => lookupMarket(search));
  assert.equal(r.outcome, 'match');
  assert.equal(r.results[0].pair, v3);
});

test('a pool id that is neither, or another network, is refused', async () => {
  for (const p of [pool('0x1234'), pool(V4 + '"><script>'), pool(V4, { chainId: 'bsc' })]) {
    assert.equal((await withPairs([p], () => lookupMarket(search))).outcome, 'not_found');
  }
});

test('the link of the pair in the terminal takes the V4 id too', () => {
  const js = fs.readFileSync(new URL('../scripts/mandy_backend/terminal.js', import.meta.url), 'utf8');
  const re = new Function('return ' + js.match(/const nxLookupPair = (\/.*\/i);/)[1])();
  assert.ok(re.test(V4) && re.test(CA) && !re.test('0x1234') && !re.test(V4 + '"'));
  assert.match(js, /result\.kind === "token" && nxLookupPair\.test\(result\.pair\)/);
});

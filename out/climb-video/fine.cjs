// The climb of a token whose pool GeckoTerminal has no candles for (its pair is $HKT): every swap of the pool, read on the chain by the code of the site, one close per minute → r.m in data.json.   node fine.cjs
const fs = require('fs'), path = require('path'), PATH = require('../../api/_price_path.cjs'), F = path.join(__dirname, 'data.json'), d = JSON.parse(fs.readFileSync(F));
(async () => { for (const r of d.climb.slice(0, 3)) { if (r.m && r.m.length) continue;
  const q = await (await fetch(`https://api.dexscreener.com/tokens/v1/${r.net}/${r.t}`)).json(), p = q.sort((a, b) => ((b.liquidity || {}).usd || 0) - ((a.liquidity || {}).usd || 0))[0];
  const S = await PATH.swaps({chain: r.net, pool: p.pairAddress.toLowerCase(), token: r.t, quote: p.quoteToken.address.toLowerCase(), price: r.px}, r.born - 600, 50000), c = PATH.candles(S, 60).filter(x => x[0] <= d.at);
  const b = r.px / (1 + r.c24 / 100); r.m = c.map(x => [x[0], x[1], x[2]]); console.log(r.sym, S.length, 'swaps', c.length, 'minutes', c.slice(0, 45).map(x => [Math.round((x[0] - r.born) / 60), Math.round((x[1] / b - 1) * 100)]).join(' '), '… last', Math.round((c[c.length - 1][1] / b - 1) * 100)); }
  fs.writeFileSync(F, JSON.stringify(d)); })().catch(e => { console.error(e); process.exit(1); });

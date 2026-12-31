'use strict';
// Is each token the original? (api/_scan_name.cjs, the same rule as in the scan queue), for the robots of the three lists.   node scripts/radar/names.cjs JOBS.json OUT.json
// JOBS = {chain, until (ms epoch: no new token after this), tokens: [{token, sym, born: {block} | {at}, web, mint: {signer, tx, factory}, ask}]};   OUT = {token: {nm: verdict | null, fw: why it fell | null} | {error}}
//   ask = 'n' (is it the original), 'f' (why it fell: pool, quote, priceUsd, group, mine) or both
const fs = require('fs'), path = require('path'), API = path.join(__dirname, '../../api/'), L = require(API + '_scan_lib.cjs'), N = require(API + '_scan_name.cjs'), F = require(API + '_scan_fell.cjs');
const WORKERS = Number(process.env.NAME_WORKERS || 3), EACH_MS = 45000;
async function main(jobs, out) {
  const { chain, until, tokens } = JSON.parse(fs.readFileSync(jobs, 'utf8')), r = {};
  let next = 0;
  await Promise.all(Array.from({ length: Math.min(WORKERS, tokens.length) }, async () => {
    while (next < tokens.length && !(until && Date.now() > until)) {
      const x = tokens[next++], d = new L.Deadline(EACH_MS);
      const o = r[x.token] = {}, ask = x.ask || 'n';
      for (const [k, f] of [['n', () => N.read(x, d)], ['f', () => F.read({ ...x, born: (x.born || {}).at }, d)]]) {
        if (!ask.includes(k)) continue;
        try { o[k === 'n' ? 'nm' : 'fw'] = await L.on(chain, () => L.within(d, f)); } catch (e) { o.error = String((e && e.message) || e).slice(0, 160); }
      }
      fs.writeFileSync(out + '.part', JSON.stringify(r)); fs.renameSync(out + '.part', out);
    }
  }));
  if (!tokens.length) fs.writeFileSync(out, '{}');
}
process.on('unhandledRejection', e => console.error('  a reading nobody waited for failed:', String((e && e.message) || e).slice(0, 160)));
main(process.argv[2], process.argv[3]).then(() => process.exit(0), e => { console.error(e); process.exit(1); });

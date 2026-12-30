'use strict';
// Runs the token analysis of the scan queue (api/_scan_token.cjs) on a list of tokens, for a robot: the same code, so the same rules, as when a
// visitor pastes the address. Used by ink_live.py (28/12/2026): Ink has no GoPlus, and the contract reading and the simulated sale live there.
//
//   node scripts/radar/scan_tokens.cjs JOBS.json OUT.json
// JOBS = {chain, until (ms epoch: no new token after this), shared: [wallets that launched too many tokens], tokens: [{token, on}]}
//   on = it is on the site: read whole even when it fails, with the map of the dev. Without it, a token that fails stops there.
// OUT = {token: {result, row, gate, entry, links, map, secs} | {error}}, written after each token (a job cut half way keeps what it read).
const fs = require('fs'), path = require('path');
const API = path.join(__dirname, '../../api/');
const L = require(API + '_scan_lib.cjs');
const DATA = require(API + '_scan_data.json');
const T = require(API + '_scan_token.cjs');
// SCAN_STORE = a folder where the old logs of a launch are kept between two runs (api/_scan_old.cjs, 30/12/2026): they never change, and they take minutes to read.
const KEEP = process.env.SCAN_STORE || '';
const EACH_MS = Number(process.env.SCAN_EACH_MS || 5 * 60 * 1000), WORKERS = Number(process.env.SCAN_WORKERS || 3);

const store = () => {
  const mem = new Map(), old = k => KEEP && String(k).startsWith('old:') ? path.join(KEEP, k.replace(/:/g, '_')) : null;
  const get = k => { const f = old(k); if (!f) return mem.get(k) ?? null; try { const v = fs.readFileSync(f, 'utf8'); fs.utimesSync(f, new Date(), new Date()); return v; } catch { return null; } };
  const set = (k, v) => { const f = old(k); if (f) { fs.mkdirSync(KEEP, { recursive: true }); fs.writeFileSync(f + '.part', v); fs.renameSync(f + '.part', f); } else mem.set(k, v); return 'OK'; };
  return { mem, cmd: async (c, k, ...a) => (c === 'GET' ? get(k) : c === 'MGET' ? [k, ...a].map(get) : c === 'SET' ? set(k, a[0]) : null), pipe: async a => a.map(() => null) };
};

async function scan(chain, token, on) {
  const t0 = Date.now(), st = store(), job = { id: 'robot', kind: 'token', address: token, chain, startedAt: t0, robot: 1, ...(on ? {} : { auto: 1 }) };
  let r = null;
  while (!r || !r.done) {
    if (Date.now() - t0 > EACH_MS) { r = { done: true, result: L.on(chain, () => T.abort(job)), late: 1 }; break; }
    r = await L.on(chain, () => T.step(job, { deadline: new L.Deadline(50000), store: st, k: n => n, log: m => console.error('  ', token.slice(0, 10), m), save: () => {} }));
  }
  const s = job.s || {}, d = s.dev || {}, dp = s.deep || {}, m = s.market || {}, x = r.result, map = st.mem.get('map:' + token);
  return {
    result: x, secs: Math.round((Date.now() - t0) / 1000), ...(r.late ? { late: 1 } : {}),
    row: m.pool ? { drawdownPct: m.drawdownPct ?? null, lifeDropPct: m.lifeDropPct ?? null, floor: m.floor ?? null, realUsd: m.realUsd ?? null } : null,
    gate: { devStatus: d.devStatus === 'SOLD' ? 'SOLD' : x.dev && x.dev.status, sellers24h: x.sellers24h, traders24h: x.traders24h, lastTradeAt: x.lastTradeAt, holders: (s.gp || {}).holders ?? null,
      burns: d.burned || 0, checkedAt: Math.round(Date.now() / 1000), sale: ((s.gp || {}).evm || {}).sale || null },
    entry: d.mint ? { mint: d.mint, ...(s.lp && s.lp.crowd ? { lp: { crowd: s.lp.crowd } } : {}), devStatus: d.devStatus || null, burned: d.burned || 0,
      deep: dp.status ? { status: dp.status, members: { ...(d.cluster || {}), ...(dp.members || {}) }, sold: (dp.sold || []).slice(0, 10), linked: dp.linked ?? null, holdPct: dp.holdPct ?? null, checkedTo: s.head, checkedAt: Math.round(Date.now() / 1000) } : null } : null,
    links: ((x.phase2 || {}).links) || null, map: map ? JSON.parse(map) : null,
  };
}

async function main(jobsFile, outFile) {
  const { chain, until, shared, tokens } = JSON.parse(fs.readFileSync(jobsFile, 'utf8')), out = {}, big = (k, v) => (typeof v === 'bigint' ? v.toString() : v);
  if (shared) DATA[chain] = { ...(DATA[chain] || {}), sharedDeployers: [...new Set([...((DATA[chain] || {}).sharedDeployers || []), ...shared])] };
  let next = 0;
  await Promise.all(Array.from({ length: Math.min(WORKERS, tokens.length) }, async () => {
    while (next < tokens.length && !(until && Date.now() > until)) {
      const { token, on } = tokens[next++];
      try { out[token] = await scan(chain, token, on); } catch (e) { out[token] = { error: String((e && e.message) || e).slice(0, 200) }; }
      const o = out[token], x = o.result;
      console.error(token.slice(0, 10), ((x && x.symbol) || '?').padEnd(12), x ? (x.passed ? 'PASSED' : x.reasons.join(' ')) : 'ERROR ' + o.error, o.secs + 's');
      fs.writeFileSync(outFile + '.part', JSON.stringify(out, big));
      fs.renameSync(outFile + '.part', outFile);
    }
  }));
  if (!tokens.length) fs.writeFileSync(outFile, '{}');
}
module.exports = { scan };
if (require.main === module) process.on('unhandledRejection', e => console.error('  a reading nobody waited for failed:', String((e && e.message) || e).slice(0, 160)));      // never the end of the other tokens
if (require.main === module) main(process.argv[2], process.argv[3]).then(() => process.exit(0), e => { console.error(e); process.exit(1); });

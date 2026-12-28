// A real run of the scan queue for the film (the code of /api/scan, with the stand-in of Redis of the tests): one token of Ink, sent like a visitor sends it.
// Saves the job every half second, with its live phases, and the finished one: data/run_<SYM>.json.      Uso: node scan_run.cjs 0xTOKEN SYM
const fs = require('fs'), path = require('path'), ROOT = path.resolve(__dirname, '../..'), [address, sym] = process.argv.slice(2);
const {createMockRedis} = require(ROOT + '/risk-intelligence/scan-mock-redis.cjs'), L = require(ROOT + '/api/_scan_lib.cjs'), Q = require(ROOT + '/api/_scan_queue.cjs');
(async () => {
  const redis = createMockRedis(), url = await redis.listen(), q = new Q.Queue(new L.RestStore(url, 'test-token'), {VERCEL_ENV: 'preview', SCAN_LIVE_MS: '500'}), t0 = Date.now();
  const s = await q.submit({address, kind: 'token', chain: 'ink', symbol: sym, ip: 'film'}), id = s.job.id, snaps = []; let on = 1;
  const look = (async () => { while (on) { const j = await q.status(id).catch(() => null); j && snaps.push({t: Date.now() - t0, job: j}); await new Promise(r => setTimeout(r, 500)); } })();
  for (let n = 0; n < 60; n++) { await q.tick(new L.Deadline(50000), m => console.log('  ', String(m).slice(0, 140))); const j = await q.status(id); console.log(Math.round((Date.now() - t0) / 1000) + 's', j.status, j.stage, j.progress); if (j.status === 'done') break; }
  on = 0; await look; const job = await q.status(id);
  fs.writeFileSync(path.join(__dirname, 'data', `run_${sym}.json`), JSON.stringify({t0, snaps, job})); console.log(sym, job.result && job.result.verdict, (job.result || {}).reasons, 'snaps', snaps.length, Math.round((job.doneAt - job.startedAt) / 1000) + 's');
  await redis.close(); process.exit(0);
})().catch(e => { console.error(e); process.exit(1); });

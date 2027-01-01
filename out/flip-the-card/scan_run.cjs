// One real run of the scan queue (the code of /api/scan, with the Redis stand-in of the tests), kept moment by moment for the film: node scan_run.cjs CHAIN 0xTOKEN OUT.json
const path = require('path'), fs = require('fs'), ROOT = path.resolve(__dirname, '../..');
const { createMockRedis } = require(ROOT + '/risk-intelligence/scan-mock-redis.cjs'), L = require(ROOT + '/api/_scan_lib.cjs'), Q = require(ROOT + '/api/_scan_queue.cjs');
(async () => {
  const [, , chain, address, file] = process.argv, redis = createMockRedis(), url = await redis.listen(), q = new Q.Queue(new L.RestStore(url, 'test-token'), { VERCEL_ENV: 'preview', SCAN_LIVE_MS: '400' });
  const id = (await q.submit({ address, kind: 'token', chain, symbol: process.argv[5] || null, ip: 'film' })).job.id, out = { id, startedAt: Date.now(), at: [] }, t0 = Date.now(); let end = false;
  const look = (async () => { while (!end) { const [s, tv, live] = await Promise.all([q.status(id), q.tv ? q.tv().catch(() => null) : null, q.live ? q.live(id).catch(() => null) : null]); out.at.push({ t: Date.now() - t0, job: s, tv, live }); await new Promise(r => setTimeout(r, 350)); } })();
  for (let n = 0; n < 60; n++) { await q.tick(new L.Deadline(50000), m => console.log('  ', m)); const s = await q.status(id); console.log(Math.round((Date.now() - t0) / 1000) + 's', s.status, s.stage, s.progress); if (s.status === 'done') break; }
  end = true; await look; out.job = await q.status(id); out.tv = q.tv ? await q.tv().catch(() => null) : null; fs.writeFileSync(file, JSON.stringify(out)); const r = out.job.result || {}; console.log(r.verdict, r.passed, (r.reasons || []).join(','), out.at.length, 'moments'); await redis.close(); process.exit(0);
})().catch(e => { console.error(e); process.exit(1); });

// The site of this folder, for the recording: real files, the lists of the site (a copy), the real run of the queue (scan_run.cjs) played at the speed the recorder asks, and the card drawn by api/card.js.
//   NODE_PATH=…/node_modules node serve.cjs ACT.json MARKET.json RUN.json PORT
const http = require('http'), fs = require('fs'), path = require('path'), ROOT = path.resolve(__dirname, '../..'), [, , ACT, MARKET, RUN, PORT] = process.argv;
const J = f => JSON.parse(fs.readFileSync(f, 'utf8')), act = J(ACT), market = J(MARKET), run = J(RUN), card = require(ROOT + '/api/card.js'), chart = require(ROOT + '/api/chart.js'), T = { '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.webp': 'image/webp', '.png': 'image/png', '.jpg': 'image/jpeg', '.woff2': 'font/woff2', '.html': 'text/html; charset=utf-8', '.mp3': 'audio/mpeg', '.svg': 'image/svg+xml' };
const S = { on: false, t0: 0, speed: 1 }, shift = Date.now();
const now = () => S.on ? Math.min(run.at.at(-1).t, (Date.now() - S.t0) * S.speed) : 0;                                        // ms of the real run
const move = (x, d) => JSON.parse(JSON.stringify(x), (k, v) => typeof v === 'number' && v > 1.7e12 && v < 1.9e12 ? v + d : v);      // the hours of the run, moved to now
function job() { const t = now(), a = run.at.filter(x => x.t <= t).at(-1) || run.at[0], end = t >= run.at.at(-1).t - 50, j = end ? run.job : a.job; return move(j, Date.now() - (run.startedAt + (end ? run.at.at(-1).t : a.t))); }
const fresh = o => { const d = Math.round(Date.now() / 1000) - act.top.at, f = JSON.parse(JSON.stringify(o)); for (const k of ['top', 'base', 'ink', 'wallets', 'life', 'market', 'holds']) if (f[k] && f[k].at) f[k].at += Math.max(0, d); return f; };
http.createServer(async (q, r) => {
  const u = new URL(q.url, 'http://x'), p = u.pathname, json = (o, c = 200) => { r.writeHead(c, { 'content-type': 'application/json', 'cache-control': 'no-store' }); r.end(JSON.stringify(o)); };
  const res = { h: {}, c: 200, setHeader(k, v) { this.h[k] = v; }, status(c) { this.c = c; return this; }, send(b) { r.writeHead(this.c, this.h); r.end(b); }, json(o) { json(o, this.c); }, end(b) { r.writeHead(this.c, this.h); r.end(b); } };
  try {
    if (p === '/__go') { S.on = true; S.t0 = Date.now(); S.speed = +u.searchParams.get('x') || 1; return json({ ok: 1, end: run.at.at(-1).t }); }
    if (p === '/__t') return json({ t: now(), end: run.at.at(-1).t, stage: job().stage });
    if (p === '/api/activity') { if (u.searchParams.size) { const o = await fetch('https://nexorapons.app' + q.url); return json(await o.json(), o.status); } return json(fresh(act)); }
    if (p === '/api/market') return json(market);
    if (p === '/api/card' || p === '/api/chart' ) return (p === '/api/card' ? card : chart)({ method: 'GET', query: Object.fromEntries(u.searchParams), headers: {} }, res);
    if (p === '/api/scan') {
      if (q.method === 'POST') { S.on || (S.on = true, S.t0 = Date.now()); return json({ ok: true, job: job() }); }
      if (u.searchParams.has('tv')) { const j = job(), v = { enabled: true, at: Date.now(), idle: !S.on, slots: 5, waiting: 0, next: [], recent: [], running: null, runs: [] }; if (S.on && j.status === 'running') { const { log, ...m } = j; v.runs = [m]; v.running = m; } return json(v); }
      if (u.searchParams.has('live') || u.searchParams.has('id')) return json({ ok: true, job: job() });
      if (u.searchParams.has('passed')) return json({ enabled: true, at: Math.round(Date.now() / 1000), tokens: [], base: [], ink: [], refused: [] });
      if (u.searchParams.has('wallets')) return json({ enabled: true, wallets: [] });
      if (u.searchParams.has('of') || u.searchParams.has('map')) return json({ error: 'not_found' }, 404);
      const j = job(), { log, ...m } = j; return json({ ok: true, enabled: true, now: Date.now(), slots: 5, runs: S.on && j.status === 'running' ? [m] : [], running: S.on && j.status === 'running' ? m : null, waiting: [], recent: S.on && j.status === 'done' ? [m] : [], avgSec: { token: 40, wallet: 300 } });
    }
    if (p.startsWith('/api/')) { const o = await fetch('https://nexorapons.app' + q.url, { method: q.method }); const b = Buffer.from(await o.arrayBuffer()); r.writeHead(o.status, { 'content-type': o.headers.get('content-type') || 'application/json' }); return r.end(b); }
    let f = path.join(ROOT, decodeURIComponent(p)); if (!f.startsWith(ROOT)) return json({}, 403); if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = /\.\w+$/.test(p) ? null : ROOT + '/index.html'; if (!f) return json({}, 404);
    r.writeHead(200, { 'content-type': T[path.extname(f)] || 'application/octet-stream', 'cache-control': 'no-store' }); fs.createReadStream(f).pipe(r);
  } catch (e) { console.error(p, e.message); json({ error: 'x' }, 503); }
}).listen(+PORT, '127.0.0.1', () => console.log('up'));

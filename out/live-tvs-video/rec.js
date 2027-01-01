// The real site, recorded one frame at a time (clock.js), with the answers of the real server (stub.js).
//   node rec.js look 1.2,8,20          → $NXV_WORK/look/t_8.00.jpg        node rec.js dbg 8,20 'expression in the page'
//   JOBS=4 node rec.js all             → $NXV_WORK/film/p_00.mp4 … (pieces side by side), joined in $NXV_WORK/film/video.mp4
const {chromium} = require('playwright'), {spawn, execFileSync} = require('child_process'), http = require('http'), fs = require('fs'), path = require('path'), crypto = require('crypto');
const R = path.resolve(__dirname, '../..'), W = process.env.NXV_WORK, [, , mode, A, EX] = process.argv, FPS = 60, F = require('./film.js'), V = [1440, 810], N = Math.round(F.END * FPS);
const MIME = {'.js': 'text/javascript', '.mjs': 'text/javascript', '.html': 'text/html', '.json': 'application/json', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.png': 'image/png', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.css': 'text/css'};
const sleep = ms => new Promise(r => setTimeout(r, ms)), hooks = [
  ['BUSY_MS = 12000', 'BUSY_MS = 2600'], ['"queued" ? 8000 : 4000', '"queued" ? 2600 : 2600'],                                           // the page asks the server more often than usual: the answers are the same
  ['function i(e){if(we.ctx&&we.on)try{', 'function i(e){(window.__SFX=window.__SFX||[]).push([performance.now(),e]);if(we.ctx&&we.on)try{'],       // every sound of the site, with its moment: the sound of the film is put together from this list (mix.py)
  ['h = s.cv.clientHeight, r = Math.min(2, devicePixelRatio || 1);', 'h = s.cv.clientHeight, r = window.__TVR || 3;'],                     // the screens are filmed from very near: three dots for each one
  ['rest && !st ? 66 : 33, n = performance.now();', '16, n = performance.now();']];                                    // and drawn in every frame of the film
function serve() { return new Promise(r => { const s = http.createServer((q, a) => { let u = decodeURIComponent(q.url.split('?')[0]); if (u === '/') u = '/index.html'; fs.readFile(path.join(R, path.normalize(u)), (e, b) => { a.writeHead(e ? 404 : 200, {'content-type': MIME[path.extname(u)] || 'application/octet-stream', 'cache-control': 'max-age=9999'}); if (!e && u === '/index.html') { b = String(b); for (const [x, y] of hooks) { if (b.split(x).length !== 2) throw Error('hook not found: ' + x); b = b.replace(x, y); } } a.end(b); }); }).listen(0, '127.0.0.1', () => r(s)); }); }
async function page(b, O) {
  const x = await b.newContext({viewport: {width: V[0], height: V[1]}, deviceScaleFactor: 4 / 3}), run = JSON.parse(require('zlib').gunzipSync(fs.readFileSync(__dirname + '/data/run.json.gz')));
  await x.addInitScript(([B, run, H]) => { window.__BASE = B - 1300; window.__RUN = run; window.nxWallet = {address: H, connected: true}; try { localStorage.setItem('nx_lang', 'en'); localStorage.setItem('nx_fx2', 'high'); } catch (e) {} }, [F.base(run), run, F.HOLDER]);
  await x.addInitScript({path: __dirname + '/clock.js'}); await x.addInitScript({path: __dirname + '/stub.js'});
  await x.route('**/_vercel/**', r => r.fulfill({status: 200, contentType: 'text/javascript', body: ''})); const vo = []; await x.route('**/assets/vo/**', r => { vo.push([x.T || 0, r.request().url().split('/assets/')[1]]); r.abort(); }); await x.route(u => !String(u).startsWith(O), r => r.abort());
  fs.mkdirSync(W + '/net', {recursive: true});
  await x.route('**/api/**', async r => { const u = new URL(r.request().url()), k = W + '/net/' + crypto.createHash('md5').update(u.pathname + u.search).digest('hex'); if (!fs.existsSync(k)) { try { const q = execFileSync('curl', ['-s', '-m', '20', '-w', '\n%{http_code} %{content_type}', 'https://nexorapons.app' + u.pathname + u.search], {maxBuffer: 2e7}), i = q.lastIndexOf(10); fs.writeFileSync(k + '.b', q.subarray(0, i)); fs.writeFileSync(k, String(q.subarray(i + 1))); } catch (e) { return r.fulfill({status: 503, body: '{}'}); } } const [c, ...t] = fs.readFileSync(k, 'utf8').split(' '); r.fulfill({status: +c || 503, contentType: t.join(' '), body: fs.readFileSync(k + '.b')}); });
  const p = await x.newPage(), er = []; p.on('pageerror', e => er.push(e.message)); p.on('console', m => /^(timer|raf) /.test(m.text()) && er.push(m.text().slice(0, 300)));
  const fly = new Set(); p.on('request', r => { if (!/\/vo\/|_vercel/.test(r.url())) fly.add(r); }); for (const ev of ['requestfinished', 'requestfailed']) p.on(ev, r => fly.delete(r));
  const idle = async (n = 250) => { for (let k = 0; fly.size && k < n; k++) await sleep(8); };
  await p.goto(O + '/', {waitUntil: 'load'}); await p.evaluate(() => document.fonts.ready.then(() => 1)); await idle(); await p.addStyleTag({content: '*{cursor:none!important}#cur{display:none!important}'}); await p.evaluate(() => { for (let k = 0; k < 130; k++) __vc.advance(10); });      // the first screen is already there when the film begins
  await p.addScriptTag({path: __dirname + '/layer.js'}); await p.mouse.move(V[0] * .62, V[1] * .8);
  const cdp = await x.newCDPSession(p); return {p, er, idle, cdp, x, vo};
}
// one frame: what happens at this instant (film.js), the clock, the camera, the layer with the pointer and the words
async function frame(S, f) {
  const t = S.x.T = f / FPS; if (f === 0) { S.k = 0; S.steps = [...F.steps].sort((a, b) => a.t - b.t); await S.p.evaluate(E => __L.init(E), F.layer); }
  while (S.k < S.steps.length && S.steps[S.k].t <= t + 1e-6) { const s = S.steps[S.k++]; if (s.js) await S.p.evaluate(s.js, s.a); if (s.key) await S.p.keyboard.press(s.key); if (s.type) await S.p.keyboard.insertText(s.type); if (s.click) { const c = await S.p.evaluate(t => __L.cur(t), t); await S.p.mouse.move(c[0], c[1]); await S.p.mouse.down(); await S.p.mouse.up(); S.log && S.log.push([t, 'click', await S.p.evaluate(([x, y]) => { const e = document.elementFromPoint(x, y); return e ? (e.id || '') + '.' + String(e.className).slice(0, 40) + ' ' + e.textContent.trim().slice(0, 40) : ''; }, c)]); } await S.idle(); }
  const o = await S.p.evaluate(([t, d]) => { __vc.advance(d); return __L.frame(t); }, [t, 1000 / FPS]); if (o.move) await S.p.mouse.move(o.move[0], o.move[1]); await S.idle(); return o;
}
const shot = async (S, c, q) => Buffer.from((await S.cdp.send('Page.captureScreenshot', {format: 'jpeg', quality: q, optimizeForSpeed: true, clip: {x: c[0], y: c[1], width: c[2], height: c[2] * 9 / 16, scale: V[0] / c[2]}})).data, 'base64');
(async () => {
  if (mode === 'all') {
    const J = +process.env.JOBS || 4, K = +process.env.K || J, cut = F.cuts(K, N), q = process.env.ONLY ? process.env.ONLY.split(',').map(Number) : [...Array(K).keys()], P = i => `${W}/film/p_${String(i).padStart(2, '0')}.mp4`, t0 = Date.now(); fs.mkdirSync(W + '/film', {recursive: true});
    const one = async () => { while (q.length) { const i = q.shift(); await new Promise(ok => spawn('node', [__filename, 'video', P(i)], {env: {...process.env, SEG: `${cut[i]}-${cut[i + 1]}`}, stdio: 'inherit'}).on('close', c => { if (c) { console.log('piece', i, 'failed'); process.exit(1); } ok(); })); console.log('piece', i, Math.round((Date.now() - t0) / 1000) + 's'); } };
    await Promise.all([...Array(J)].map(one)); fs.writeFileSync(W + '/film/list.txt', [...Array(K).keys()].map(i => `file '${P(i)}'`).join('\n')); execFileSync('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', W + '/film/list.txt', '-c', 'copy', W + '/film/video.mp4']); return;
  }
  const s = await serve(), O = `http://127.0.0.1:${s.address().port}`, b = await chromium.launch({args: ['--force-color-profile=srgb', '--disable-gpu-vsync']}), S = await page(b, O), t0 = Date.now(); S.log = [];
  if (mode === 'look' || mode === 'dbg') { const w = A.split(',').map(t => Math.min(N - 1, Math.round(t * FPS))); fs.mkdirSync(W + '/look', {recursive: true});
    for (let f = 0; f <= Math.max(...w); f++) { const o = await frame(S, f); if (w.includes(f)) { if (mode === 'dbg') console.log((f / FPS).toFixed(2), JSON.stringify(await S.p.evaluate(EX))); else { const t1 = Date.now(); fs.writeFileSync(`${W}/look/t_${(f / FPS).toFixed(2)}.jpg`, await shot(S, o.cam, 88)); process.env.TIME && console.log(f, Date.now() - t1, 'ms'); } } }
    if (mode === 'dbg') fs.writeFileSync(W + '/sounds.json', JSON.stringify({sfx: await S.p.evaluate('self.__SFX || []'), t0: await S.p.evaluate('__L.v0'), vo: S.vo}));
    S.log.forEach(l => console.log(l[0].toFixed(2), l[1], l[2])); }
  else { const [a, z] = (process.env.SEG || `0-${N}`).split('-').map(Number), ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-', '-vf', 'scale=1920:1080:in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-g', '60', '-threads', '1', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv', A], {stdio: ['pipe', 'inherit', 'inherit']});
    for (let f = 0; f < z; f++) { const o = await frame(S, f); if (f >= a && !ff.stdin.write(await shot(S, o.cam, 95))) await new Promise(r => ff.stdin.once('drain', r)); } ff.stdin.end(); await new Promise(r => ff.on('close', r)); }
  console.log(mode, Math.round((Date.now() - t0) / 1000) + ' s', [...new Set(S.er)].slice(0, 4).join(' | ')); await b.close(); s.close(); process.exit(0);
})().catch(e => { console.error('FAILED', e.stack); process.exit(1); });

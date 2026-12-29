// node rec.js PASTA_TRABALHO look 3,20,45      -> quadros soltos em look/ (para conferir)
// node rec.js PASTA_TRABALHO video DE ATE saida.mp4   -> um pedaco (30 quadros por segundo; quadro igual ao anterior e reaproveitado)
const {chromium} = require('playwright'), http = require('http'), fs = require('fs'), path = require('path'), {spawn} = require('child_process');
const [D, mode, x, y, out] = process.argv.slice(2), FPS = 30;
(async () => {
  const T = {'.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.png': 'image/png', '.webp': 'image/webp', '.woff2': 'font/woff2'};
  const srv = http.createServer((q, r) => { const f = path.join(D, decodeURIComponent(q.url.split('?')[0])); if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, {'content-type': T[path.extname(f)] || 'application/octet-stream'}); fs.createReadStream(f).pipe(r); }).listen(0, '127.0.0.1'); await new Promise(k => srv.on('listening', k));
  const b = await chromium.launch(), p = await b.newPage({viewport: {width: 1920, height: 1080}}), err = []; p.on('pageerror', e => err.push(e.message)); p.on('console', m => m.type() === 'error' && err.push(m.text()));
  await p.goto(`http://127.0.0.1:${srv.address().port}/film.html`); const info = await p.evaluate(() => __init()); if (err.length) console.log('ERROS', err);
  const cdp = await p.context().newCDPSession(p), shot = async q => Buffer.from((await cdp.send('Page.captureScreenshot', {format: 'jpeg', quality: q, optimizeForSpeed: true})).data, 'base64');
  if (mode === 'info') { fs.writeFileSync(path.join(D, 'info.json'), JSON.stringify(info)); console.log(info.total, info.scenes.length, 'cenas', info.clicks.length, 'cliques'); }
  else if (mode === 'look') { fs.mkdirSync((process.env.LOOK || D + '/look'), {recursive: true}); for (const t of x.split(',').map(Number)) { await p.evaluate(t => __frame(t), t); await p.waitForTimeout(60); fs.writeFileSync(`${process.env.LOOK || D + '/look'}/${String(Math.round(t * 10)).padStart(5, '0')}.jpg`, await shot(82)); } }
  else { const a = Math.round(+x * FPS), z = Math.round(+y * FPS), ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', '-threads', '1', out]); ff.stderr.on('data', d => process.stderr.write(d)); let last = null, n = 0;
    for (let i = a; i < z; i++) { const c = await p.evaluate(t => __frame(t), i / FPS); if (c || !last) { last = await shot(93); n++; } if (!ff.stdin.write(last)) await new Promise(k => ff.stdin.once('drain', k)); } ff.stdin.end(); await new Promise(k => ff.on('close', k)); console.log(out, z - a, 'quadros,', n, 'desenhados'); }
  await b.close(); srv.close(); if (err.length) { console.log('ERROS', err); process.exit(1); } })();

// node rec.js preview 0.5,1.2,3   → prev/<t>.jpg      node rec.js video FROM TO   → seg_<FROM>.mp4 (frames FROM..TO of 1560; run the pieces at the same time)      node rec.js join
const {chromium} = require('playwright'), fs = require('fs'), path = require('path'), http = require('http'), {spawn, execFileSync} = require('child_process'), D = __dirname, ROOT = path.join(D, '..'), FPS = 60, NAME = 'NEXORA-One-Went-Up-The-Most.mp4';
const TY = {'.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.woff2': 'font/woff2', '.jpg': 'image/jpeg', '.webp': 'image/webp'};
const [mode, a, z] = process.argv.slice(2);
(async () => {
  if (mode === 'join') {
    const s = fs.readdirSync(D).filter(f => /^seg_\d+\.mp4$/.test(f)).sort((x, y) => parseInt(x.slice(4)) - parseInt(y.slice(4))); fs.writeFileSync(path.join(D, 'seg.txt'), s.map(f => `file '${f}'`).join('\n') + '\n');
    execFileSync('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', path.join(D, 'seg.txt'), '-i', path.join(D, 'audio/mix.wav'), '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-t', '26', '-movflags', '+faststart', path.join(D, NAME)]); return;
  }
  const srv = http.createServer((q, r) => { const f = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); if (!f.startsWith(ROOT) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, {'content-type': TY[path.extname(f)] || 'application/octet-stream'}); fs.createReadStream(f).pipe(r); }); await new Promise(r => srv.listen(0, r));
  const b = await chromium.launch({args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']}), p = await b.newPage({viewport: {width: 1920, height: 1080}, deviceScaleFactor: 1}); p.on('pageerror', e => console.error('PAGE', e.message)); p.on('console', m => m.type() === 'error' && console.error('LOG', m.text()));
  await p.goto(`http://127.0.0.1:${srv.address().port}/climb-video/film.html`); await p.waitForFunction('window.__ready', null, {timeout: 60000}); const t0 = Date.now(); let n = 0;
  if (mode === 'preview') { fs.mkdirSync(path.join(D, 'prev'), {recursive: true}); for (const t of a.split(',').map(Number)) { await p.evaluate(t => __frame(t), t); await p.screenshot({path: path.join(D, 'prev', t.toFixed(2) + '.jpg'), type: 'jpeg', quality: 90}); n++; } }
  else { const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'png', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-pix_fmt', 'yuv420p', '-g', '60', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-vf', 'scale=out_color_matrix=bt709', path.join(D, `seg_${a}.mp4`)], {stdio: ['pipe', 'inherit', 'inherit']});
    for (let i = +a; i < +z; i++) { await p.evaluate(t => __frame(t), i / FPS); const g = await p.screenshot({type: 'png'}); if (!ff.stdin.write(g)) await new Promise(r => ff.stdin.once('drain', r)); n++; } ff.stdin.end(); await new Promise(r => ff.on('close', r)); }
  console.log(mode, a, n, 'frames', ((Date.now() - t0) / n / 1000).toFixed(2), 's each'); await b.close(); srv.close();
})().catch(e => { console.error(e); process.exit(1); });

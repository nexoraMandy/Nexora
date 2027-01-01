// node rec.js board FOLDER 1 2 3 …   → one image for each scene of the storyboard
const {chromium} = require('playwright'), fs = require('fs'), path = require('path'), http = require('http'), ROOT = path.join(__dirname, '../..');
const TY = {'.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.woff2': 'font/woff2', '.webp': 'image/webp'}, [, , , out, ...list] = process.argv;
(async () => {
  const srv = http.createServer((q, r) => { const f = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); if (!f.startsWith(ROOT) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, {'content-type': TY[path.extname(f)] || 'application/octet-stream'}); fs.createReadStream(f).pipe(r); }); await new Promise(k => srv.listen(0, '127.0.0.1', k));
  const B = await chromium.launch({args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']}), p = await B.newPage({viewport: {width: 1080, height: 1920}, deviceScaleFactor: 1});
  p.on('pageerror', x => console.log('ERR', x.message)); p.on('console', m => m.type() === 'error' && console.log('con', m.text().slice(0, 900)));
  await p.goto(`http://127.0.0.1:${srv.address().port}/out/how-i-score/board.html`); await p.waitForFunction('window.__ready', null, {timeout: 60000}); fs.mkdirSync(out, {recursive: true});
  for (const s of list) { const t0 = Date.now(); await p.evaluate(s => __scene(s), +s); await p.screenshot({path: path.join(out, s + '.png')}); console.log(s, ((Date.now() - t0) / 1000).toFixed(1), 's'); }
  await B.close(); srv.close();
})().catch(x => { console.error(x); process.exit(1); });

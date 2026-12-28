// The real site on a phone, recorded frame by frame with a clock moved by hand (vclock.js), for the screen of the phone of the film.
//   node site.js look SCENE 0,1,2.5      → prev/site_<SCENE>_<t>.jpg      node site.js rec SCENE      → site/<SCENE>/00000.jpg … (30 a second)
// Scenes: scan = the terminal opens, the CA is pasted and the scan runs (a real one, data/run_DAWN.json: the hours run faster than the picture); token = the page of the token, SHARE, the card and its back.
// Needs the local copy of the site with the functions of api/ (PORT 8766).
const {chromium, devices} = require('playwright'), fs = require('fs'), path = require('path'), D = __dirname, BASE = 'http://127.0.0.1:' + (process.env.PORT || 8766);
const [mode, scene, arg] = process.argv.slice(2), FPS = 30, RUN = JSON.parse(fs.readFileSync(path.join(D, 'data/run_DAWN.json'))), CA = RUN.job.address, HOLDER = '0x' + '11'.repeat(20);
const LEN = {scan: 10.4, token: 6.5}[scene], GO = 2.0, SEE = 2.9, SPAN = 5.8, SPEED = 1.7;      // the scan: sent at GO, its screen opens at SEE and its 43 s pass in SPAN seconds (the page itself moves SPEED times faster there)
const jobAt = date => { const t = date - RUN.t0; let j = null; for (const s of RUN.snaps) if (s.t <= t) j = s.job; return RUN.job.doneAt <= date ? RUN.job : j || RUN.snaps[0].job; };
(async () => {
  const b = await chromium.launch(), c = await b.newContext({...devices['iPhone 13'], viewport: {width: 390, height: 844}, deviceScaleFactor: 2.5, locale: 'en-US'}), p = await c.newPage(); let date = 0, sent = false, busy = 0;
  p.on('pageerror', e => console.log('ERR', String(e).slice(0, 200))); p.on('request', () => busy++); p.on('requestfinished', () => busy--); p.on('requestfailed', () => busy--);
  const json = (r, o) => r.fulfill({status: 200, contentType: 'application/json', body: JSON.stringify(o)});
  await p.route('**/*', async r => { const u = new URL(r.request().url());
    if (u.hostname !== '127.0.0.1') { const q = r.request().postData() || ''; if (/70a08231/.test(q)) return json(r, {jsonrpc: '2.0', id: 1, result: '0x' + (300000n * 10n ** 18n).toString(16)}); return r.abort(); }
    if (u.pathname !== '/api/scan') return r.continue();
    const j = jobAt(date), run = j.status !== 'done';
    if (r.request().method() === 'POST') { sent = true; return json(r, {ok: true, job: RUN.snaps[0].job}); }
    if (u.searchParams.get('live') || u.searchParams.get('id')) return json(r, {ok: true, job: run ? {...j, etaSec: Math.max(1, Math.round((RUN.job.doneAt - date) / 1000))} : j});
    if (u.searchParams.get('map')) return r.fulfill({status: 404, contentType: 'application/json', body: '{"error":"no_map"}'});
    const slim = {...j, slot: 0, etaSec: Math.max(1, Math.round((RUN.job.doneAt - date) / 1000))}; delete slim.result; return json(r, {enabled: true, ok: true, now: date, slots: 5, avgSec: {token: 60, wallet: 300}, runs: sent && run ? [slim] : [], running: sent && run ? slim : null, waiting: [], recent: [], items: {}, list: []}); });
  // the day of the film = the moment the scan was sent
  const start = RUN.t0 - (scene === 'scan' ? 0 : -60000);
  await p.addInitScript(v => { window.__VBASE = v; localStorage.setItem('nx_lang', 'en'); localStorage.setItem('nx_open_seen', '1'); }, start - (scene === 'scan' ? 7000 + GO * 1000 : 9000)); await p.addInitScript({path: path.join(D, 'vclock.js')});
  const settle = async () => { for (let k = 0; k < 60 && busy > 0; k++) await new Promise(r => setTimeout(r, 15)); }, step = async ms => { await p.evaluate(ms => __vc.advance(ms), ms); await settle(); date = await p.evaluate(() => __vc.date); }, run = async sec => { for (let i = 0; i < sec * 20; i++) await step(50); };
  await p.goto(BASE + (scene === 'token' ? '/t/' + CA : '/'), {waitUntil: 'load'}); await run(1); await p.mouse.click(12, 62); await p.mouse.move(2, 2); await run(scene === 'token' ? 7 : 4.5);
  await p.evaluate(a => { window.nxWallet = {address: a}; dispatchEvent(new CustomEvent('nx-wallet', {detail: {address: a, status: 'connected'}})); }, HOLDER); await run(1.5);
  const tap = (sel, t) => p.evaluate(([s, t]) => { const e = [...document.querySelectorAll(s)].find(x => x.offsetParent && (!t || new RegExp(t, 'i').test(x.innerText))); e && e.click(); const r = e && e.getBoundingClientRect(); return r ? [r.x + r.width / 2, r.y + r.height / 2].map(Math.round) : null; }, [sel, t]);
  const taps = [], act = {scan: [[0.35, async () => taps.push([0.35, await tap('#nxab [data-ap="mandy"], #nxab .nxap-face, #nxab button:nth-of-type(3)')])],
      [1.25, async () => { await p.evaluate(a => { const e = document.querySelector('#mtin'); e.readOnly = false; e.focus(); e.value = a; e.dispatchEvent(new Event('input', {bubbles: true})); }, CA); taps.push([1.25, 'paste']); }],
      [GO, async () => { await p.evaluate(() => { const e = document.querySelector('#mtin'), f = e.form || e.closest('form'); f.requestSubmit ? f.requestSubmit() : f.dispatchEvent(new Event('submit', {cancelable: true, bubbles: true})); }); taps.push([GO, 'send']); }],
      [SEE, async () => taps.push([SEE, await tap('.nxqt-card, [data-scanq]', '')])]],
    token: [[1.6, async () => taps.push([1.6, await tap('#nxshr', '')])], [3.6, async () => taps.push([3.6, await tap('#nxca .nxca-turn, #nxca [data-ca="flip"], #nxca [data-k="flip"]')])]]}[scene];
  const N = Math.round(LEN * FPS), want = mode === 'look' ? new Set(arg.split(',').map(t => Math.round(+t * FPS))) : null, out = path.join(D, mode === 'look' ? 'prev' : 'site/' + scene); fs.mkdirSync(out, {recursive: true}); const t0 = Date.now(); let k = 0, rate = 0;
  for (let i = 0; i < N; i++) { const t = i / FPS; while (k < act.length && act[k][0] <= t + 1e-6) await act[k++][1]();
    const on = scene === 'scan' && t >= SEE && date < RUN.job.doneAt; if (on) { rate = rate || (RUN.job.doneAt - date) / (SPAN * FPS); await p.evaluate(ms => __vc.skew(ms), Math.max(0, rate - SPEED * 1000 / FPS)); }
    await step((on ? SPEED : 1) * 1000 / FPS); if (!want || want.has(i)) await p.screenshot({path: path.join(out, mode === 'look' ? `site_${scene}_${t.toFixed(2)}.jpg` : String(i).padStart(5, '0') + '.jpg'), type: 'jpeg', quality: 93}); if (want && i >= Math.max(...want)) break; }
  if (mode !== 'look') fs.writeFileSync(path.join(D, 'site', scene + '.json'), JSON.stringify({n: N, fps: FPS, taps})); console.log(scene, 'taps', JSON.stringify(taps), Math.round((Date.now() - t0) / 1000) + 's'); await b.close();
})().catch(e => { console.error(String(e).slice(0, 600)); process.exit(1); });

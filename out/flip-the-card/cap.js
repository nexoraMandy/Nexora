// The phone of the film: the real site (serve.cjs) used like a person does it, kept as pictures.   node cap.js OUT_FOLDER scan|card
const { chromium } = require('playwright'), fs = require('fs'), O = process.argv[2], CA = '0x8b6066fca432d178dcd4f8d924f6b9a54cf3cccc', U = 'http://127.0.0.1:8811';
(async () => {
  fs.mkdirSync(O, { recursive: true }); const b = await chromium.launch(), c = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2.8, isMobile: true, hasTouch: true, locale: 'en-US', userAgent: 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.5 Mobile/15E148 Safari/604.1' });
  await c.addInitScript(() => { try { localStorage.setItem('nx_lang', 'en'); } catch {} });
  await c.route(/rpc\.mainnet\.chain\.robinhood|robinhood-rpc/, (r, q) => { const p = JSON.parse(q.postData() || '{}'), one = x => ({ jsonrpc: '2.0', id: x.id, result: x.method === 'eth_call' ? '0x' + (260000n * 10n ** 18n).toString(16).padStart(64, '0') : '0x0' }); r.fulfill({ json: Array.isArray(p) ? p.map(one) : one(p) }); });      // a wallet that holds 260 000: what the scan asks for
  const p = await c.newPage(); p.on('pageerror', e => console.log('ERR', e.message.slice(0, 200))); let n = 0;
  const snap = async k => { await p.screenshot({ path: `${O}/${k}.jpg`, type: 'jpeg', quality: 93 }); console.log(k); };
  await p.goto(U + '/t/' + CA, { waitUntil: 'domcontentloaded' }); await p.waitForTimeout(3500);
  await p.evaluate(() => { self.nxWallet = { address: '0x1111111111111111111111111111111111111111' }; self.dispatchEvent(new CustomEvent('nx-wallet', { detail: self.nxWallet })); }); await p.waitForTimeout(1500);
  if (!await p.evaluate(() => self.NXPR && NXPR.ok)) throw Error('the wallet of the test did not open the scan');
  const idx = [], roll = async (k, fn, gap = 0) => { let end = false, n = 0; const t0 = Date.now(), shots = (async () => { while (!end) { const t = Date.now() - t0, f = `${k}-${String(n++).padStart(4, '0')}.jpg`; await p.screenshot({ path: `${O}/${f}`, type: 'jpeg', quality: 93, caret: 'initial' }); idx.push([f, t]); if (gap) await p.waitForTimeout(gap); } })(); await fn(); end = true; await shots; console.log(k, n, 'pictures'); };
  if (process.argv[3] !== 'card') {
  await p.tap('#nxtab .m, .m[aria-label*=MANDY], nav .m').catch(() => p.evaluate(() => [...document.querySelectorAll('button')].find(b => b.textContent.trim() === 'MANDY').click())); await p.waitForTimeout(2600); await snap('term0');
  await p.tap('#mtin'); await p.waitForTimeout(300); await snap('term1'); await p.fill('#mtin', CA); await p.waitForTimeout(250); await snap('term2');
  await roll('say', async () => { await fetch(U + '/__go?x=1'); await p.press('#mtin', 'Enter'); await p.waitForTimeout(3600); });
  await snap('term3'); await fetch(U + '/__go?x=1');
  await p.evaluate(() => self.NXSC.openQ('358f2d3f3347')); await p.waitForTimeout(150);
  await roll('scan', async () => { for (;;) { const s = await (await fetch(U + '/__t')).json(); if (s.t >= s.end) break; await p.waitForTimeout(250); } await p.waitForTimeout(5200); });
  await snap('done'); fs.writeFileSync(O + '/index.json', JSON.stringify(idx)); await b.close(); return; }
  await p.goto(U + '/t/' + CA, { waitUntil: 'domcontentloaded' }); await p.waitForTimeout(6500); await p.evaluate(() => scrollTo(0, 0)); await p.waitForTimeout(500); await snap('token');
  const r = await p.evaluate(() => { const q = document.querySelector('#nxshr').getBoundingClientRect(); return [q.x + q.width / 2, q.y + q.height / 2, q.width, q.height]; }); fs.writeFileSync(O + '/share.json', JSON.stringify(r));
  await roll('card', async () => { await p.tap('#nxshr'); await p.waitForTimeout(4200); }); await snap('card'); fs.writeFileSync(O + '/index2.json', JSON.stringify(idx));
  await b.close();
})().catch(e => { console.error(e); process.exit(1); });

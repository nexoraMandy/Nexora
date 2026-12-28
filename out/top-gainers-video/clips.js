// The pieces of the real site used by the film
const ARC = '0x6d58db89409106f26bbcf5bf31ad21c9b9bfb888', STAFFA = '0xa27fcf47e2fbf82c342f10ce57de7dee3c6bcccc', QY = '0x480400115cd265dea4f2e692537dcc3dc6378c27';
const view = n => async X => { await X.js(n => { const b = [...document.querySelectorAll('nav button,nav a,[data-view]')].find(e => e.textContent.includes(n)); b && b.click(); }, n); await X.adv(2500); };
const tab = n => X => X.js(n => { const b = [...document.querySelectorAll('.fig button')].find(e => e.textContent.trim() === n && e.offsetParent); if (!b) throw Error('no tab ' + n); b.click(); }, n);
const share = X => X.js(() => { const b = [...document.querySelectorAll('button')].find(e => (/^\W*SHARE$/.test(e.textContent.trim()) || /share/i.test(e.getAttribute('aria-label') || '')) && e.offsetParent); b.click(); });
const flip = X => X.js(() => document.querySelector('#nxca .nxca-c').click());
const ease = k => k * k * (3 - 2 * k), path = P => (X, t) => { let i = 0; while (i + 1 < P.length && P[i + 1][0] <= t) i++; const a = P[i], b = P[i + 1] || a, k = b[0] > a[0] ? ease(Math.max(0, Math.min(1, (t - a[0]) / (b[0] - a[0])))) : 1; return X.p.mouse.move(a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k); };
module.exports = {
  tok: {dur: 2.4, open: view('TOP TOKENS'), each: path([[0, 900, 620], [.7, 675, 449], [1.6, 675, 449], [2.3, 549, 468]])},
  wal: {dur: 1.2},
  arcm: {dur: 1.2, url: '/t/' + ARC},
  arcp: {dur: 1.6, url: '/t/' + ARC, open: tab('PRICE')},
  arct: {dur: 2, url: '/t/' + ARC, open: async X => { await tab('THESIS')(X); await X.adv(1500); }, steps: [{t: .5, f: X => X.p.keyboard.press('ArrowRight')}, {t: 1.2, f: X => X.p.keyboard.press('ArrowRight')}]},
  qyr: {dur: 1, url: '/t/' + QY, open: tab('RED FLAG')},
  neu: {dur: 1.6, url: '/#neuronios', open: X => X.adv(2500)},
  shr: {dur: 3, url: '/t/' + ARC, open: async X => { await share(X); await X.adv(1500); await X.idle(); await flip(X); await X.adv(1500); await X.idle(); await X.p.keyboard.press('Escape'); await X.adv(900); }, steps: [{t: .15, f: share}, {t: 1.5, f: flip}]},
  phs: {dur: 4.4, view: [390, 844], scale: 3, phone: 1, url: '/t/' + STAFFA, open: async X => { await share(X); await X.adv(1500); await X.idle(); await flip(X); await X.adv(1500); await X.idle(); await X.js(() => document.querySelector('#nxca [data-ca=x]').click()); await X.adv(900); }, steps: [{t: .7, f: tab('PRICE')}, {t: 1.9, f: share}, {t: 3.3, f: flip}]},
};

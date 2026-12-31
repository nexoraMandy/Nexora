// The pieces of the real site used by the film. t in seconds. The numbers are the ones of one reading, kept in $NXV_WORK/api
const D = require('./data/film.json'), T = s => [...D.five, D.hero].find(r => r.sym === '$' + s).t;
const view = n => async X => { await X.js(n => { const b = [...document.querySelectorAll('nav button,nav a,[data-view]')].find(e => e.textContent.includes(n)); b && b.click(); }, n); await X.adv(2500); };
const tab = n => X => X.js(n => { const b = [...document.querySelectorAll('.fig button')].find(e => e.textContent.trim() === n && e.offsetParent); if (!b) throw Error('no tab ' + n); b.click(); }, n);
const share = X => X.js(() => { const b = [...document.querySelectorAll('button')].find(e => (/^\W*SHARE$/.test(e.textContent.trim()) || /share/i.test(e.getAttribute('aria-label') || '')) && e.offsetParent); b.click(); });
const ease = k => k * k * (3 - 2 * k), path = P => (X, t) => { let i = 0; while (i + 1 < P.length && P[i + 1][0] <= t) i++; const a = P[i], b = P[i + 1] || a, k = b[0] > a[0] ? ease(Math.max(0, Math.min(1, (t - a[0]) / (b[0] - a[0])))) : 1; return X.p.mouse.move(a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k); };
// where the bubbles of the six are on the map, in points of the page → data/spots.json
const spots = async X => { const o = await X.js(L => { const r = document.querySelector('#nxcv').getBoundingClientRect(), T = Object.values(window.__T || {}), o = {}; for (const [s, a] of L) { const t = T.find(t => String(t.full || '').toLowerCase() === a), p = t && nxCvAt(t.id); o[s] = p ? {id: t.id, p, r: [r.x, r.y, r.width, r.height]} : null; } return o; }, [...D.five, D.hero].map(r => [r.sym, r.t])); require('fs').writeFileSync(__dirname + '/data/spots.raw.json', JSON.stringify(o)); return o; };
// what the page itself says of a token: the panel at the side
const says = X => X.js(() => ({t: (document.querySelector('.fig') || document.body).innerText.slice(0, 400), side: [...document.querySelectorAll('.nx-rejb,.sidep,aside,.pan,.panel')].map(e => e.innerText).filter(x => /STATUS|REJECT/.test(x)).map(x => x.slice(0, 420)).slice(0, 1)}));
module.exports = {
  ...Object.fromEntries([...D.five, D.hero].map(r => ['chk_' + r.sym.slice(1), {dur: .1, url: '/t/' + r.t, info: says}])),
  map: {dur: 5, open: async X => { await X.adv(36000, 250); await view('TOP TOKENS')(X); }, each: path([[0, 1050, 700], [1.2, 960, 660], [2.2, 690, 420], [3.0, 690, 420], [4.2, 1300, 760], [5, 1436, 896]]), info: spots},
  neu: {dur: 2, url: '/#neuronios', open: X => X.adv(2500)},
  fila: {dur: 2, url: '/#fila', open: X => X.adv(2500)},
  brain: {dur: 2.4, url: '/t/' + T('BRAIN'), open: async X => { await tab('THESIS')(X); await X.adv(1500); }, steps: [{t: .8, f: X => X.p.keyboard.press('ArrowRight')}, {t: 1.5, f: X => X.p.keyboard.press('ArrowRight')}], info: says},
  phone: {dur: 3.4, view: [390, 844], scale: 3, phone: 1, url: '/t/' + T('KIT'), open: async X => { await share(X); await X.adv(1500); await X.idle(); await X.js(() => document.querySelector('#nxca [data-ca=x]').click()); await X.adv(900); }, steps: [{t: .5, f: share}]},
};

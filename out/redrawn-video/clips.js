// The pieces of the real site used by the film, second by second (one beat = half a second; the first picture of each is on the beat written beside it). Nothing is drawn over the pages: the pointer is drawn by the film, on the same path (cur = [second, x, y, 1 = click]).
const fs = require('fs'), menu = n => X => X.js(n => { const e = document.querySelector(`#menu [data-menu="${n}"]`) || [...document.querySelectorAll('nav button,nav a')].find(e => e.textContent.toLowerCase().includes(n)); e.click(); }, n);
const open = (k, sym) => X => X.js(([k, sym]) => { const e = [...document.querySelectorAll(`#secs [data-open^="${k}:"]`)].find(e => e.textContent.includes(sym)); if (!e) throw Error('no row ' + sym); e.click(); }, [k, sym]);
const token = s => async X => { await menu('tokens')(X); await X.adv(1500); await open('t', s)(X); await X.adv(2500); }, tab = k => X => X.js(k => document.querySelector(`.fig [data-px="${k}"]`).click(), k);
const ease = k => k * k * (3 - 2 * k), at = (P, t) => { let i = 0; while (i + 1 < P.length && P[i + 1][0] <= t) i++; const a = P[i], b = P[i + 1] || a, k = b[0] > a[0] ? ease(Math.max(0, Math.min(1, (t - a[0]) / (b[0] - a[0])))) : 1; return [a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k]; };
const mouse = P => { const did = new Set(); return async (X, t) => { const [x, y] = at(P, t); await X.p.mouse.move(x, y); for (const q of P) if (q[3] && t >= q[0] && !did.has(q)) { did.add(q); await X.p.mouse.click(q[1], q[2]); } }; };
const notes = () => JSON.parse(fs.readFileSync(__dirname + '/data/notes.json')).notes, PER = [[.5, 852, 305], [1.25, 912, 305], [2, 977, 305], [2.75, 1051, 305]];
const C = {
  homeO: {old: 1, dur: 2.2}, homeN: {dur: 4.3, cur: [[0, 1330, 860], [2.3, 1330, 860], [3.0, 752, 462], [4.3, 752, 462]]},                    // 16
  tokO: {old: 1, dur: 2.2, open: async X => { await menu('tokens')(X); await X.adv(2500); }}, tokN: {dur: 4.3, open: async X => { await menu('tokens')(X); await X.adv(2500); }, cur: [[0, 1330, 860], [2.3, 1330, 860], [3.0, 880, 353], [4.3, 880, 353]]},   // 24
  list: {dur: 4.3, open: async X => { await menu('tokens')(X); await X.adv(2000); await X.js(() => { const e = document.querySelector('.nxrd'); window.__y = e.getBoundingClientRect().top + scrollY - 330; scrollTo({top: __y, behavior: 'instant'}); }); await X.adv(2500); }, each: (X, t) => X.js(b => { let y = window.__y; for (let k = 2; k < 8; k++) { const u = Math.max(0, Math.min(1, (b - k) / .8)); y += [130, 130, 150, 90, 90, 60][k - 2] * (1 - (1 - u) ** 4); } scrollTo({top: Math.round(y * 2) / 2, behavior: 'instant'}); }, t * 2)},   // 40
  gal: {dur: 6.2, steps: [{t: 0, f: open('w', '0x3944')}], cur: [[0, 660, 870], [1.5, 660, 870], [2.1, 930, 453], [2.9, 930, 453], [3.5, 660, 870], [6.2, 660, 870]]},   // 52
  price: {dur: 4.3, open: async X => { await token('$PRISM')(X); await tab('1')(X); await X.adv(2500); }, cur: [[0, 780, 262], ...PER.flatMap(([t, x, y]) => [[t - .08, x, y], [t, x, y, 1], [t + .22, x, y]])]},   // 72
  thes: {dur: 4.3, open: async X => { await token('$PRISM')(X); await tab('t')(X); await X.adv(2500); }, steps: [{t: 2, f: tab('r')}]},   // 80
  // every pulse leaves on a note of the music: the trades and their order are the real ones, only the pauses between them are the ones of the song
  neu: {dur: 6.7, open: async X => { await X.js(() => { self.nxNuOpen(); }); await X.adv(2500); const L = [...new Set(notes().filter(n => n[0] >= 91 && n[0] < 104).map(n => n[0]))]; await X.js(L => { window.__L = L; __ev('NXNU.t0 = performance.now(); NXNU.ts = NXNU.ev.map((e, i) => i < __L.length ? (__L[i] - 91) * 500 : 9e5 + i); NXNU.tt = 1e6'); }, L); }},   // 91
  tvs: {dur: 4.3, k: 5, scale: 2.25, r: [1420, 72, 172, 784], late: 150},   // 104
  scan: {dur: 8.6, fps: 30, k: 9, late: 78, open: async X => { const id = 'aa6c3e33c8a0b'; await X.js(id => NXSC.openQ(id), id); await X.adv(4200); }},   // 112
  phO: {old: 1, phone: 1, view: [390, 844], scale: 3, dur: 2.2}, phN: {phone: 1, view: [390, 844], scale: 3, dur: 6.3, steps: [{t: 3, f: X => X.tap('#nxab [data-ap="tokens"]')}, {t: 4, f: X => X.tap('#secs [data-open^="t:"]', '$PRISM')}, {t: 5, f: tab('1')}]},   // 120
};
for (const k in C) if (C[k].cur) { const m = mouse(C[k].cur), e = C[k].each; C[k].each = async (X, t, z) => { await m(X, t); if (e) await e(X, t, z); }; }
module.exports = C;

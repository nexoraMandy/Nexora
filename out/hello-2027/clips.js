// The pieces of the real site used by the two films (recorder: ../last-24-hours/site.js, CLIPS=this file). t in seconds.
const K = '0x8b6066fca432d178dcd4f8d924f6b9a54cf3cccc';
const view = n => async X => { await X.js(n => { const b = [...document.querySelectorAll('nav button,nav a,[data-view]')].find(e => e.textContent.includes(n)); b && b.click(); }, n); await X.adv(2500); };
const tab = n => X => X.js(n => { const b = [...document.querySelectorAll('.fig button')].find(e => e.textContent.trim() === n && e.offsetParent); if (!b) throw Error('no tab ' + n); b.click(); }, n);
const share = X => X.js(() => { const b = [...document.querySelectorAll('button')].find(e => (/^\W*SHARE$/.test(e.textContent.trim()) || /share/i.test(e.getAttribute('aria-label') || '')) && e.offsetParent); b.click(); });
const ease = k => k * k * (3 - 2 * k), path = P => (X, t) => { let i = 0; while (i + 1 < P.length && P[i + 1][0] <= t) i++; const a = P[i], b = P[i + 1] || a, k = b[0] > a[0] ? ease(Math.max(0, Math.min(1, (t - a[0]) / (b[0] - a[0])))) : 1; return X.p.mouse.move(a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k); };
const where = async X => { const p = await X.js(a => { const t = Object.values(window.__T || {}).find(t => String(t.full || '').toLowerCase() === a), p = t && nxCvAt(t.id); return p && [p.x, p.y, p.r]; }, K); return p; };
let at = [900, 570, 24];
module.exports = {
  // the map, the mouse goes to $KIT, the card of it, one click
  find: {dur: 4.6, open: async X => { await X.adv(36000, 250); await view('TOP TOKENS')(X); at = await where(X); console.log('KIT at', at); }, each: (X, t) => path([[0, 1180, 780], [.3, 1180, 780], [1.5, at[0], at[1]], [5, at[0], at[1]]])(X, t), steps: [{t: 2.7, f: async X => { await X.p.mouse.down(); await X.p.mouse.up(); }}], info: async X => ({at, now: await where(X)})},
  dev: {dur: 3, url: '/t/' + K, open: async X => { await tab('DEV')(X); await X.adv(1800); }, steps: [{t: 1.5, f: X => X.p.keyboard.press('ArrowRight')}]},
  thesis: {dur: 3, url: '/t/' + K, open: async X => { await tab('THESIS')(X); await X.adv(1800); }, steps: [{t: 1.5, f: X => X.p.keyboard.press('ArrowRight')}]},
  phone: {dur: 3.4, view: [390, 844], scale: 3, phone: 1, url: '/t/' + K, open: async X => { await share(X); await X.adv(1500); await X.idle(); await X.js(() => document.querySelector('#nxca [data-ca=x]').click()); await X.adv(900); }, steps: [{t: .5, f: share}]},
};

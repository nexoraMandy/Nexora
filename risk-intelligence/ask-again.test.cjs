// What the server refuses is asked for again (scripts/ask_again.js, 30/12/2026)
const test = require('node:test'), assert = require('node:assert/strict'), fs = require('node:fs'), path = require('node:path'), vm = require('node:vm');
const read = f => fs.readFileSync(path.join(__dirname, '..', f), 'utf8'), JS = read('scripts/ask_again.js');
function page(answer, more = {}) {
  const on = {}, w = { asked: [], waits: [] };
  class El { constructor(src) { this.src = src; this.at = {}; this.on = {}; this.sent = []; } get currentSrc() { return this.src; } hasAttribute(k) { return k in this.at; } removeAttribute(k) { delete this.at[k]; } addEventListener(k, f) { (this.on[k] ||= []).push(f); } dispatchEvent(e) { this.sent.push(e.type); w.fire(this); } }
  class Img extends El {} class Media extends El { constructor(s) { super(s); this.paused = false; this.loads = 0; this.plays = 0; } load() { this.loads++; } play() { this.plays++; return Promise.resolve(); } }
  const g = { console, URL: Object.assign(function (u, b) { return new URL(u, b); }, { createObjectURL: () => 'blob:x' }), HTMLImageElement: Img, HTMLMediaElement: Media, Event: class { constructor(t) { this.type = t; } }, performance: { now: () => 0 },
    location: { href: 'https://s.app/mandyfiles', origin: 'https://s.app' }, setTimeout: (f, ms) => { w.waits.push(ms); setImmediate(f); }, addEventListener: (k, f) => { (on[k] ||= []).push(f); },
    document: { styleSheets: [], fonts: null }, fetch: async (u, o) => { w.asked.push(u); return answer(w.asked.length, u, o); }, ...more };
  g.self = g; vm.createContext(g); vm.runInContext(JS, g);
  // → true: the code of the page would have heard of the failure
  w.fire = t => { let stop = false; const e = { target: t, stopImmediatePropagation() { stop = true; } }; (on.error || []).forEach(f => f(e)); return !stop; };
  return Object.assign(w, { g, Img, Media, rest: async () => { for (let i = 0; i < 40; i++) await new Promise(r => setImmediate(r)); } });
}
const no = { ok: false, status: 403, headers: { get: () => 'challenge' } }, yes = { ok: true, status: 200, headers: { get: () => null }, blob: async () => ({}) };
test('a file that is refused is asked for again, and the page never knows', async () => {
  const p = page(n => (n < 4 ? no : yes));
  assert.equal((await p.g.fetch('/assets/noir/c-idle1.mp4')).status, 200);
  assert.deepEqual([p.asked.length, p.waits.join()], [4, '250,700,1600']);
});
test('a connection that drops counts as refused; after four more times the page is told', async () => {
  const p = page(() => { throw new TypeError('off'); });
  await assert.rejects(p.g.fetch('/assets/x.json')); assert.equal(p.asked.length, 5);
  const q = page(() => no); assert.equal((await q.g.fetch('/assets/x.json')).status, 403); assert.equal(q.asked.length, 5);
});
test('what is not a file of the site is left alone: other sites, what is sent, a file that does not exist', async () => {
  for (const [u, o] of [['https://other.app/assets/a.js'], ['/api/scan', { method: 'POST' }], ['/og.jpg']]) { const p = page(() => no); await p.g.fetch(u, o); assert.equal(p.asked.length, 1, u); }
  const p = page(() => ({ ok: false, status: 404, headers: { get: () => null } })); await p.g.fetch('/assets/gone.js'); assert.equal(p.asked.length, 1);
});
test('the numbers of the site get one more try, and only when it was the guard that refused', async () => {
  const p = page(() => no); await p.g.fetch('/api/market'); assert.equal(p.asked.length, 2);
  const q = page(() => ({ ok: false, status: 503, headers: { get: () => null } })); await q.g.fetch('/api/market'); assert.equal(q.asked.length, 1);
});
test('a picture that was refused comes whole by another way; one that never comes is said to be missing', async () => {
  const p = page(n => (n < 2 ? no : yes)), i = new p.Img('https://s.app/assets/noir/o-her.webp');
  assert.equal(p.fire(i), false); await p.rest(); assert.equal(i.src, 'blob:x');
  const q = page(() => no), k = new q.Img('https://s.app/assets/noir/o-her.webp');
  assert.equal(q.fire(k), false); await q.rest(); assert.deepEqual(k.sent, ['error']); assert.equal(q.fire(k), true);
});
test('a film of the page is asked for again and goes on playing; one that takes care of itself is left to its code', async () => {
  const p = page(() => yes), v = new p.Media('https://s.app/assets/mf8/film.mp4');
  assert.equal(p.fire(v), false); await p.rest(); assert.deepEqual([v.src, v.loads, v.plays], ['/assets/mf8/film.mp4?again=1', 1, 1]);
  const o = new p.Media('https://s.app/assets/noir/o-one.mp4'); o.at['data-nxown'] = ''; assert.equal(p.fire(o), true);
});
test('the opening of MANDY FILES and Mandy at her desk do not give up at the first refusal', () => {
  const open = read('scripts/mandy_files_open.js'), act = read('scripts/mandy_files_act.js'), py = read('scripts/mandy_files.py');
  assert.match(open, /nxMiFont\("nxLime", 1200\)/);                                     // letters that did not come do not take the quick opening away
  assert.match(open, /if \(v\.nxw\) return void setTimeout\(go, 40\)/);                   // the film is waited for while it is asked for again
  assert.match(open, /if \(t > \.3\) first\(\)/);                                          // a browser that plays and never says so
  assert.match(act, /l\.blind = 1; watch\(\)/);
  assert.doesNotMatch(act, /nxMf\.on && m\.name\) setTimeout\(\(\) => run === m\.run && nxMnPlay\("idle1"/);      // also when it was the first clip of all
  assert.match(py, /v\.setAttribute\("data-nxown",""\)/);
  const page = read('index.html'); assert.ok(page.indexOf('id="nx-ag"') > 0 && page.indexOf('id="nx-ag"') < page.indexOf('id="nx-start"'));
});
test('the letters: one file that serves two weights was refused, and both weights come back with one more request', async () => {
  const added = []; let failed;
  const rule = w => ({ type: 5, style: { getPropertyValue: k => ({ 'font-family': '"Barlow Condensed"', 'font-weight': w, src: 'url("/assets/bc400.x.woff2")' })[k] || '' } });
  const p = page(() => ({ ...yes, arrayBuffer: async () => 'letters' }), {
    document: { styleSheets: [{ cssRules: [rule('400'), rule('500')] }], fonts: { addEventListener: (k, f) => { failed = f; }, add: f => added.push(f.weight) } },
    FontFace: class { constructor(family, bytes, o) { Object.assign(this, o, { family, bytes }); } async load() { return this; } } });
  failed({ fontfaces: ['400', '500'].map(weight => ({ family: '"Barlow Condensed"', weight, style: 'normal', unicodeRange: 'U+0-10FFFF' })) });
  await p.rest(); assert.deepEqual([added.sort().join(), p.asked.length], ['400,500', 1]);
});

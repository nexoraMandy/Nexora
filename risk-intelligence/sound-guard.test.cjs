// The sound never freezes the page (scripts/sound_guard.js and scripts/audio_wake.js, 28/12/2026)
const test = require('node:test'), assert = require('node:assert/strict'), fs = require('node:fs'), path = require('node:path'), vm = require('node:vm');
const read = f => fs.readFileSync(path.join(__dirname, '..', f), 'utf8');
function phone({ hold = 0 } = {}) {
  const on = {}, w = { t: 1e4, asked: 0 };
  class AudioContext { constructor() { this.state = 'suspended'; } resume() { w.asked++; w.t += hold; return Promise.resolve(); } }
  const g = { AudioContext, performance: { now: () => w.t }, addEventListener: (k, f) => { (on[k] ||= []).push(f); }, Math, Promise };
  g.self = g; vm.createContext(g); vm.runInContext(read('scripts/sound_guard.js'), g);
  return Object.assign(w, { c: new g.AudioContext(), touch: () => on.click.forEach(f => f()), G: g.NXSG });
}
test('a phone that does not give the sound is asked a few times, further and further apart', () => {
  const p = phone(); for (let i = 0; i < 6e4; i++) { p.t += 1; p.c.resume(); }
  assert.ok(p.asked >= 3 && p.asked <= 8, String(p.asked));
});
test('a request that held the page stops the ones made without a touch', () => {
  const p = phone({ hold: 300 }); for (let i = 0; i < 3e4; i++) { p.t += 1; p.c.resume(); } assert.equal(p.asked, 1);
  p.touch(); p.c.resume(); assert.equal(p.asked, 2);
});
test('a touch asks at once, and many requests in the same touch count as one', () => {
  const p = phone(); p.c.resume(); p.t += 400; p.c.resume(); assert.equal(p.asked, 1);
  p.touch(); for (let i = 0; i < 20; i++) p.c.resume(); assert.equal(p.asked, 2);
});
test('after playing for a while, a new stop is answered at once', () => {
  const p = phone(); for (let i = 0; i < 5e3; i++) { p.t += 1; p.c.resume(); } const n = p.asked;
  p.c.state = 'running'; p.c.resume(); p.t += 9e3; p.c.state = 'suspended'; const m = p.asked; p.c.resume(); assert.equal(p.asked, m + 1); assert.ok(n < m);
});
test('the warning that the sound changed never asks for it in the same breath, and the page carries the guard first', () => {
  const a = read('scripts/audio_wake.js'); assert.doesNotMatch(a, /arm\(\); wake\(\); \}/); assert.match(a, /S\.late \|\| \(S\.late = setTimeout/);
  const h = read('index.html'); assert.ok(h.indexOf('id="nx-sg"') > 0 && h.indexOf('id="nx-sg"') < h.indexOf('id="nx-start"')); assert.match(read('scripts/blackbox.js'), /diag=2\\b\/\.test\(location\.search\)\) return/);
});

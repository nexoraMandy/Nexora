// The start of the site on a slow or broken connection (scripts/start_sure.js, 28/12/2026)
const test = require('node:test'), assert = require('node:assert/strict'), fs = require('node:fs'), path = require('node:path'), vm = require('node:vm');
const read = f => fs.readFileSync(path.join(__dirname, '..', f), 'utf8'), JS = read('scripts/start_sure.js');
function page({ store = {}, net = true, status = 200 } = {}) {
  const on = {}, timers = [], cls = new Set(['intro-on']), label = { classList: { add() {} }, style: {}, textContent: 'START', setAttribute() {} }, w = { clicks: 0, reloads: 0, asked: 0, ctx: [], store };
  const cti = { click() { w.clicks++; } }, bag = { getItem: k => store[k] ?? null, setItem: (k, v) => { store[k] = String(v); }, removeItem: k => { delete store[k]; } };
  class AC { constructor() { this.state = 'suspended'; w.ctx.push(this); } resume() { this.state = 'running'; return Promise.resolve(); } createBuffer() { return {}; } createBufferSource() { return { connect() {}, start() {} }; } }
  const g = { console, AudioContext: AC, performance: { now: () => w.now || 900 }, setTimeout: (f, ms) => { timers.push({ f, ms }); return timers.length; }, clearTimeout() {}, sessionStorage: bag, localStorage: { getItem: () => null },
    document: { documentElement: { classList: { contains: c => cls.has(c), add: c => cls.add(c), remove: c => cls.delete(c), toggle: (c, v) => (v ? cls.add(c) : cls.delete(c)) } }, querySelector: q => (q === '#cti' ? cti : /#nxmf/.test(q) ? null : label), getElementById: () => null },
    getComputedStyle: () => ({ display: 'block' }), location: { href: 'https://x/#a', reload() { w.reloads++; } }, addEventListener: (k, f) => { (on[k] ||= []).push(f); },
    fetch: async (u, o) => { w.asked++; assert.equal(o.cache, 'reload'); if (w.answer) return w.answer(String(u)); if (!net) throw new Error('off'); return { ok: status === 200, status, headers: { get: () => w.head || null } }; } };
  g.self = g; vm.createContext(g); vm.runInContext(JS, g);
  const run = async max => { for (let i = 0; i < 12; i++) { const t = timers.splice(0).filter(x => (x.ms <= max ? (x.f(), 0) : 1)); timers.push(...t); await new Promise(r => setImmediate(r)); } };
  return Object.assign(w, { g, cls, label, touch: k => (on[k || 'click'] || []).forEach(f => f({ type: k || 'click' })), run });
}
test('a touch given before the code arrives is kept, with its sound, and opens the site as soon as it can', async () => {
  const p = page(); p.touch('touchend'); p.touch();
  assert.deepEqual([p.label.textContent, p.clicks, p.ctx.length], ['LOADING', 0, 1]);
  p.g.nxMain = 1; p.g.NXST.ready();
  assert.equal(p.clicks, 1);
  const c = p.g.NXST.take(); assert.equal(c.state, 'running'); assert.equal(p.g.NXST.take(), null);
});
test('nobody touches: it opens by itself, also when the code took longer than the seven seconds', async () => {
  const p = page(); p.now = 9000; p.g.nxMain = 1; p.g.NXST.ready(); assert.equal(p.clicks, 0); await p.run(1500); assert.equal(p.clicks, 1);
});
test('the code did not arrive: the page is asked for again, three times at most, and then the person decides', async () => {
  const store = {};
  for (let i = 1; i <= 3; i++) { const p = page({ store }); i === 1 && p.touch(); p.g.NXST.fail(); p.g.NXST.ready(); await p.run(4000); assert.deepEqual([p.reloads, store.nx_st], [1, String(i)]); }
  const p = page({ store }); p.g.NXST.ready(); await p.run(4000); assert.deepEqual([p.reloads, p.label.textContent], [0, 'TAP TO TRY AGAIN']);
  p.touch(); await p.run(4000); assert.deepEqual([p.reloads, store.nx_st], [1, '3'], 'one more try for each touch: it never goes back to loading by itself');
  const q = page({ store }); q.g.nxMain = 1; q.g.NXST.ready(); assert.equal(q.clicks, 1, 'the touch of before the reload still counts');
});
test('without a connection it does not reload into an error page: it waits', async () => {
  const p = page({ net: false }); p.g.NXST.fail(); await p.run(4000); assert.equal(p.reloads, 0); assert.ok(p.asked >= 1);
});
test('the server asks whether it is a robot: the page goes there to answer, it does not wait for ever', async () => {
  const p = page({ status: 403 }); p.g.NXST.fail(); await p.run(4000); assert.equal(p.reloads, 1);
  const q = page({ status: 500 }); q.g.NXST.fail(); await q.run(4000); assert.equal(q.reloads, 0);
});
test('refused in the middle of the visit: the page goes to answer once, not again and again', async () => {
  const p = page({ status: 403 }); p.g.nxMain = 1; p.g.NXST.ready();
  const hit = async h => { p.head = h; await p.g.fetch('/assets/vo/en/x.mp3', { cache: 'reload' }).catch(() => 0); await p.run(700); };
  await hit(null); assert.equal(p.reloads, 0, 'a common refusal is not the checkpoint');
  await hit('challenge'); await hit('challenge'); assert.equal(p.reloads, 1);
});
test('the page is loaded again only when it is refused three times in a row, and never over the opening of MANDY FILES (30/12/2026)', async () => {
  const p = page({ status: 403 }); p.g.nxMain = 1; p.g.NXST.ready(); let n = 0; const no = { ok: false, status: 403, headers: { get: () => 'challenge' } };
  p.answer = u => (u.includes('/assets/') || ++n < 3 ? no : { ok: true, status: 200, headers: { get: () => null } });
  await p.g.fetch('/assets/a.mp3', { cache: 'reload' }); await p.run(700); assert.deepEqual([p.reloads, n], [0, 3]);
  const q = page({ status: 403 }); q.head = 'challenge'; q.g.nxMain = 1; q.g.NXST.ready(); q.cls.add('nxmi-off');
  await q.g.fetch('/assets/a.mp3', { cache: 'reload' }); await q.run(700); assert.equal(q.reloads, 0);
});
test('refused, but the page itself comes: loading it again answers nothing, so it stays, and the numbers wait before asking again', async () => {
  const p = page({ status: 403 }); p.g.nxMain = 1; p.g.NXST.ready(); let n = 0;
  p.answer = u => (u.startsWith('/api/') ? (n++, { ok: false, status: 403, headers: { get: () => 'challenge' } }) : { ok: true, status: 200, headers: { get: () => null } });
  await p.g.fetch('/api/market', { cache: 'reload' }); await p.run(400); assert.equal(p.reloads, 0);
  await assert.rejects(p.g.fetch('/api/market', { cache: 'reload' })); await assert.rejects(p.g.fetch('/api/activity', { cache: 'reload' })); assert.equal(n, 1);
});
test('START was touched and the entrance does not leave: the site opens without it', async () => {
  const p = page(); let opened = 0; p.g.nxMain = 1; p.g.nxOpen = () => { opened++; throw new Error('sound'); }; p.g.NXST.ready(); p.touch('touchend'); p.touch();
  await p.run(4000); assert.equal(opened, 0); await p.run(5000); assert.equal(opened, 1); assert.equal(p.cls.has('intro-on'), false);
});
test('the page and the deploy use it', () => {
  const h = read('index.html');
  assert.ok(h.indexOf('id="nx-start"') < h.indexOf('id="cti"')); assert.ok(h.includes('self.nxMain=1,self.nxOpen=K,X("#cti")')); assert.ok(h.indexOf('<script>NXST.ready()</script>') > h.indexOf('self.nxMain=1,self.nxOpen=K,')); assert.doesNotMatch(read('wallet-rainbow/slim.mjs'), /writeFileSync|script[^\n]*src=/, 'the code of the site stays inside the page');
});

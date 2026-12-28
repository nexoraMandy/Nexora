// The music of the site does not stop (scripts/music_flow.js): the scheduler run against a clock moved by hand.
const test = require('node:test'), assert = require('node:assert'), fs = require('fs'), path = require('path'), vm = require('vm');
const read = f => fs.readFileSync(path.join(__dirname, '..', f), 'utf8');

function engine({ua = 'Windows', hidden = false} = {}) {
  const played = [], gain = () => ({on: 1, gain: {value: 1, setTargetAtTime() {}, cancelScheduledValues() {}}, connect() {}, disconnect() { this.on = 0; }});
  const doc = {hidden, addEventListener() {}}, ctx = {currentTime: 0, state: 'running', createGain: gain};
  const box = {document: doc, navigator: {userAgent: ua, platform: '', maxTouchPoints: 0}, performance: {now: () => ctx.currentTime * 1000}, setTimeout() {}, setInterval() {}, Math, console,
    we: {ctx, on: true}, Ee: .125, xe: {on: true, run: true, step: 0, t: .2, g: gain(), bus: gain(), rv: gain(), dl: gain()}, NXR: {i: 0, st: []}, Ht: {spk: false}, Oe: {}, Tt: false, d() {}, h() {}, r() {}};
  box.self = box;
  box.u = () => { box.xe.run = false; };
  const st = (n, f) => ({n, e: .125, sw: 1, f: (s, t) => { played.push({n, s, t, at: ctx.currentTime, bus: box.xe.bus}); f && f(s); }});
  box.NXR.st = [st('A'), st('B'), st('BAD', s => { if (s === 5) throw new Error('note'); })];
  box.c = () => { const S = box.NXR.st[box.NXR.i]; box.nxSfRun(ctx, S, S.e, S.sw); };
  vm.createContext(box);
  vm.runInContext(read('scripts/music_flow.js') + '\n;self.M = nxSf; self.nxSfRun = nxSfRun; self.leave = nxSfLeave; self.from = nxSfFrom;', box);
  const run = (sec, step = .07) => { for (const end = ctx.currentTime + sec; ctx.currentTime < end;) { ctx.currentTime += step; box.c(); } };
  return {box, ctx, played, run, heard: () => played.filter(x => x.bus.on)};
}

test('a page that stands still for 1.4 s leaves no hole and no note late', () => {
  const e = engine(); e.run(4); e.ctx.currentTime += 1.4; e.box.c(); e.run(2);
  assert.equal(e.played.filter((x, i) => i > 2 && x.t < x.at).length, 0);
  for (let i = 4; i < e.played.length; i++) assert.ok(Math.abs(e.played[i].t - e.played[i - 1].t - .125) < 1e-6);
  assert.equal(e.box.M.lost, 0);
});
test('after a longer stop it goes on from the same note, without the late ones together', () => {
  const e = engine(); e.run(4); const n = e.played.length, last = e.played[n - 1].s; e.ctx.currentTime += 6; e.box.c();
  assert.equal(e.played[n].s, last + 1);
  assert.ok(e.played[n].t > e.ctx.currentTime && e.played[n + 1].t - e.played[n].t > .1);
  assert.equal(e.box.M.late, 1);
});
test('another station is heard at once, at the bar where the music is', () => {
  const e = engine(); e.run(4); const now = e.ctx.currentTime, bus = e.box.xe.bus; e.box.NXR.i = 1; e.box.c();
  const first = e.played.find(x => x.n === 'B');
  assert.ok(first.t - now < .1);
  assert.notEqual(first.bus, bus);
  const beat = e.played.filter(x => x.n === 'A' && x.t > now + .06)[0].s;
  assert.equal(first.s, beat);
});
test('one note with an error does not stop the music', () => {
  const e = engine(); e.box.NXR.i = 2; e.run(4);
  assert.equal(e.box.M.bad, 1);
  assert.ok(e.played[e.played.length - 1].s > 20);
});
test('hidden: a computer goes on with 4 s ready; a telephone stops and comes back to the same two bars', () => {
  const pc = engine(); pc.run(4); pc.box.document.hidden = true; pc.box.leave();
  assert.ok(pc.box.xe.run && pc.box.xe.t - pc.ctx.currentTime >= 4);
  const tel = engine({ua: 'iPhone'}); tel.run(6); const heard = tel.played.filter(x => x.t <= tel.ctx.currentTime).pop().s; tel.box.document.hidden = true; tel.box.leave();
  assert.equal(tel.box.xe.run, false);
  assert.equal(tel.box.from(), (heard + 1) & ~31);
  assert.equal(tel.box.from(), 0);
});

// ---- the telephone: the bars are drawn ahead (OfflineAudioContext) and what plays is their recording
function phone(slow = 0) {
  const e = engine({ua: 'Android'}), drawn = [], out = [], node = () => ({gain: {value: 1}, delayTime: {}, frequency: {}, connect(x) { return x; }});
  e.box.OfflineAudioContext = class {
    constructor(ch, len, rate) { this.sec = len / rate; for (const k of ['Gain', 'Delay', 'BiquadFilter', 'Convolver']) this['create' + k] = node; drawn.push(this); }
    startRendering() { return {then: f => { const at = e.ctx.currentTime + slow, go = () => f({sec: this.sec}); this.done = () => { if (go.did || e.ctx.currentTime < at) return; go.did = 1; go(); }; }}; }
  };
  e.ctx.sampleRate = 48000;
  e.ctx.createBufferSource = () => ({connect(x) { this.bus = x; }, start(t) { out.push({t: t + .05, bus: this.bus, now: e.ctx.currentTime}); }});
  const c0 = e.box.c;
  e.box.c = () => { drawn.forEach(o => o.done && o.done()); c0(); };
  const run = (sec, step = .07) => { for (const end = e.ctx.currentTime + sec; e.ctx.currentTime < end;) { e.ctx.currentTime += step; e.box.c(); } };
  return {...e, run, drawn, out, on: () => out.filter(x => x.bus.on)};
}
test('telephone: every note goes into the drawing, in order, and the recordings follow each other without a hole', () => {
  const e = phone(); e.run(20);
  assert.ok(e.out.length >= 4);
  assert.deepEqual(e.played.map(x => x.s).slice(0, 100), Array.from({length: 100}, (_, i) => i));
  assert.equal(e.out[0].now < 1, true);
  for (let i = 1; i < e.out.length; i++) { const d = e.out[i].t - e.out[i - 1].t; assert.ok(Math.abs(d - (i === 1 ? 2 : i === 2 ? 4 : 8)) < 1e-6, i + ' ' + d); assert.ok(e.out[i].t - e.out[i].now > 1); }
  assert.equal(e.box.M.wait, 0); assert.equal(e.box.M.bad, 0);
  assert.equal(e.box.we.ctx, e.ctx);                                    // the engine of the site is back in its place after each drawing
});
test('telephone: another station cuts the recording at once and begins; a slow drawing only makes it wait', () => {
  const e = phone(.6); e.run(8); const old = e.out[e.out.length - 1].bus, cuts = e.box.M.cuts; e.box.NXR.i = 1; const now = e.ctx.currentTime; e.run(3);
  assert.equal(old === e.box.xe.bus, false); assert.equal(e.box.M.cuts, cuts + 1);
  const first = e.out.find(x => x.bus === e.box.xe.bus);
  assert.ok(first.t - now < 1);
  assert.ok(e.played.filter(x => x.n === 'B').length >= 16);
});
test('telephone: if the browser cannot draw it, the music plays note by note', () => {
  const e = phone(); e.box.OfflineAudioContext = class { constructor() { throw new Error('no'); } }; e.run(4);
  assert.equal(e.box.M.plain, 1); assert.equal(e.out.length, 0); assert.ok(e.played.length > 25);
  const slow = phone(1e9); slow.run(14); assert.equal(slow.box.M.plain, 1); assert.ok(slow.played.length > 20);
});
test('an iPhone never draws the music ahead: there startRendering() froze the whole page', () => {
  for (const ua of ['iPhone', 'iPad', 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_7 like Mac OS X)']) {
    let asked = 0; const e = engine({ua}); e.box.OfflineAudioContext = class { constructor() { asked++; } startRendering() { asked++; return new Promise(() => 0); } };
    e.run(6); assert.equal(asked, 0, ua); assert.ok(e.played.length > 20, 'the music plays, note by note');
  }
});
test('the echo of the room goes in by small pieces, one at each turn, and together they are the whole room at the volume the browser gives it', () => {
  const e = phone(), len = 144000, ch = [0, 1].map(k => Float32Array.from({length: len}, (_, i) => (1 - i / len) ** 3 * (i % 2 ? 1 : -1) * (k ? .8 : 1))), room = {numberOfChannels: 2, length: len, sampleRate: 48000, getChannelData: k => ch[k]}, set = [];
  e.ctx.createBuffer = (n, l, r) => { const d = Array.from({length: n}, () => new Float32Array(l)); return {numberOfChannels: n, length: l, sampleRate: r, getChannelData: k => d[k]}; };
  e.ctx.createConvolver = () => ({connect() {}, disconnect() {}}); e.box.xe.rv = Object.assign(e.box.xe.rv, {buffer: room});
  const O = e.box.OfflineAudioContext; e.box.OfflineAudioContext = class extends O { constructor(...a) { super(...a); this.t = []; const o = this; this.createConvolver = () => ({connect() {}, n: null, set buffer(b) { assert.equal(this.n, b === room); o.t.push(e.ctx.currentTime); set.push(b); }, set normalize(v) { this.n = v; }}); } };
  e.run(16); assert.deepEqual(e.drawn.slice(0, 2).map(d => d.t.length), [1, 1]); const o = e.drawn[2];      // the short ones at the beginning are in a hurry: whole assert.ok(o.t.length >= 5 && o.t.length <= 12);
  assert.equal(new Set(o.t).size, o.t.length);                                        // never two in the same turn
  let q = 0; for (const d of ch) for (const v of d) q += v * v; const g = .00125 * 44100 / 48000 / Math.sqrt(q / (2 * len));
  const P = set.slice(2, 2 + o.t.length); assert.equal(P.reduce((n, b) => n + b.length, 0), len);
  let at = 0; for (const b of P) { for (const i of [0, 7, b.length - 1]) assert.ok(Math.abs(b.getChannelData(1)[i] - ch[1][at + i] * g) < 1e-9); at += b.length; }
});

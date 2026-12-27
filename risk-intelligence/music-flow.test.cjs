// The music of the site does not stop (scripts/music_flow.js): the scheduler run against a clock moved by hand.
const test = require('node:test'), assert = require('node:assert'), fs = require('fs'), path = require('path'), vm = require('vm');
const read = f => fs.readFileSync(path.join(__dirname, '..', f), 'utf8');

function engine({ua = 'Windows', hidden = false} = {}) {
  const played = [], gain = () => ({on: 1, gain: {value: 1, setTargetAtTime() {}, cancelScheduledValues() {}}, connect() {}, disconnect() { this.on = 0; }});
  const doc = {hidden, addEventListener() {}}, ctx = {currentTime: 0, state: 'running', createGain: gain};
  const box = {document: doc, navigator: {userAgent: ua, platform: '', maxTouchPoints: 0}, performance: {now: () => ctx.currentTime * 1000}, setTimeout() {}, setInterval() {}, Math, console,
    we: {ctx, on: true}, xe: {on: true, run: true, step: 0, t: .2, g: gain(), bus: gain(), rv: gain(), dl: gain()}, NXR: {i: 0, st: []}, Ht: {spk: false}, Oe: {}, Tt: false, d() {}, h() {}, r() {}};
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
test('hidden: a computer goes on with 4 s ready; a telephone stops and comes back to the same bar', () => {
  const pc = engine(); pc.run(4); pc.box.document.hidden = true; pc.box.leave();
  assert.ok(pc.box.xe.run && pc.box.xe.t - pc.ctx.currentTime >= 4);
  const tel = engine({ua: 'iPhone'}); tel.run(6); const heard = tel.played.filter(x => x.t <= tel.ctx.currentTime).pop().s; tel.box.document.hidden = true; tel.box.leave();
  assert.equal(tel.box.xe.run, false);
  assert.equal(tel.box.from(), (heard + 1) & ~15);
  assert.equal(tel.box.from(), 0);
});

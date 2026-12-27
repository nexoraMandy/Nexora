/* NEXORA · a música não para (27/12/2026; o dono: "às vezes a música trava, a música tem que tocar o tempo todo e todos os sons também").
   O que fazia a música falhar, e o que muda aqui (os remendos estão em music_flow.py):
   1. As notas eram pedidas ao navegador só 0,3 s antes de tocar: qualquer travada maior que isso na página virava um buraco, e depois todas as notas
      atrasadas saíam juntas. Agora ficam até 1,6 s prontas (4 s com a aba escondida), e depois de uma travada maior a música continua de onde estava.
      Trocar de estação corta na hora o que já estava pronto: cada estação toca nas suas próprias entradas (nxSfGen).
   2. Uma nota com erro parava a música para sempre (o relógio dela não andava mais). Agora só aquela nota se perde.
   3. A saída de som era pedida com o menor atraso possível (blocos de ~3 a 10 ms), que falha quando o aparelho está ocupado: agora "playback" (~20 ms).
   4. No computador a música continua com a aba escondida. No telefone ela para quando a pessoa sai do navegador e volta no mesmo compasso.
      Duas abas do site abertas: só toca a que está à vista.
   5. No iPhone o site toca como um tocador de música: a chave de silencioso não cala mais o site (só o MANDY FILES já era assim).
   6. A cada 1,5 s o som é conferido (nxSfWatch): parado, travado ou baixo demais, ele volta sozinho.
   Roda dentro do bloco principal do site (inserido antes de function P): usa we, xe, NXR, Ht, Oe, Tt, d(), u(), c(), h() e r(). Testes: nxSfDbg(). */
const nxSf = {A: 1.6, HID: 4, MIN: .3, base: null, gen: null, S: null, step: 0, t: 0, q: [], hold: 0, k: 0, n: 0, at: null, clk: -1, still: 0, off: 0, spk: 0, mic: 0,
  late: 0, lost: 0, bad: 0, cuts: 0, fix: 0, up: 0,
  tel: /iPhone|iPad|iPod|Android/.test(navigator.userAgent) || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1)};

// the engine of the sound, with blocks a busy machine can keep up with
function nxSfCtx(AC) {
  let c;
  try { c = new AC({latencyHint: "playback"}); } catch (e) { c = new AC(); }
  nxSfSession();
  self.nxAwHook && nxAwHook(c);
  return c;
}
// iPhone: "playback" is heard with the telephone in silent mode; the microphone needs the usual kind back
function nxSfSession() {
  try { const a = navigator.audioSession, k = we.on && !nxSf.mic ? "playback" : "auto"; if (a && a.type !== k) a.type = k; } catch (e) {}
}
function nxSfMic(on) {
  if (!on && (!nxSf.mic || Oe.listening || Ht.listening)) return;
  nxSf.mic = on ? 1 : 0;
  nxSfSession();
}

// new ways in for the notes from here on; those already asked for on the old ones are not heard
function nxSfGen(tc = .05) {
  const M = nxSf, c = we.ctx, old = M.gen, K = ["bus", "rv", "dl"];
  if (!M.base) M.base = {bus: xe.bus, rv: xe.rv, dl: xe.dl};
  M.gen = {};
  for (const k of K) { M.gen[k] = xe[k] = c.createGain(); xe[k].connect(M.base[k]); }
  M.q = [];
  if (!old) return;
  M.cuts++;
  for (const k of K) old[k].gain.setTargetAtTime(0, c.currentTime, tc);
  setTimeout(() => { for (const k of K) try { old[k].disconnect(); } catch (e) {} }, 300 + tc * 6000);
}
// what plays changes: the old one goes down, the new one begins from its first bar. Several changes in a row: only the last one begins
function nxSfSwap(rise) {
  const M = nxSf, c = we.ctx, G = xe.g.gain, k = ++M.k;
  M.hold = performance.now() + 900;
  G.cancelScheduledValues(c.currentTime);
  G.setTargetAtTime(1e-4, c.currentTime, .12);
  M.gen && nxSfGen(.12);
  M.S = null;
  setTimeout(() => {
    if (k !== M.k) return;
    M.hold = 0;
    if (!xe.run) return;
    xe.step = 0; xe.t = c.currentTime + .08;
    G.setTargetAtTime(Ht.spk ? .2 : .55, c.currentTime, rise);
    c === we.ctx && nxSfTick();
  }, 380);
}
function nxSfTick() { try { c(); } catch (e) { nxSf.bad++; } }

// the notes of the next moments (called every 70 ms by the engine of the site)
function nxSfRun(ctx, S, T, W) {
  const M = nxSf, now = ctx.currentTime, away = document.hidden;
  if (performance.now() < M.hold) return;
  if (!M.gen) nxSfGen();
  else if (M.S) {
    const moved = xe.step !== M.step || xe.t !== M.t;                     // somebody put the music at another point (a new station, the opening of MANDY FILES)
    if (moved || S !== M.S) {
      if (!moved) {                                                      // the tuner went by another station: it is heard now, at the bar where the music is
        const i = M.q.find(x => x[1] > now + .06);
        if (i) xe.step = i[0];
        xe.t = now + .06;
      }
      nxSfGen();
    }
  }
  if (xe.t < now - .01 && !S.early) { M.late++; M.lost += now - xe.t; xe.t = now + .05; }      // the page stood still for longer than what was ready: it goes on from the same note
  for (let n = 0; xe.t < now + M.MIN || ((away || n < 3) && xe.t < now + (away ? M.HID : M.A) && (away || !S.early || S.early(xe.step))); n++) {
    M.q.push([xe.step, xe.t]);
    try { S.f ? S.f(xe.step, xe.t) : r(xe.step, xe.t); } catch (e) { M.bad++; }
    xe.step++;
    xe.t += T * (xe.step % 2 ? W : 2 - W);
  }
  while (M.q.length && M.q[0][1] < now - 1) M.q.shift();
  M.S = S; M.step = xe.step; M.t = xe.t;
}

// ---- leaving the page and coming back
const nxSfSt = () => NXR.alt || NXR.st[NXR.i] || NXR.st[0];
function nxSfLeave() {
  const M = nxSf;
  if (!xe.run || !we.ctx) return;
  if (!M.tel) return nxSfTick();                                         // a computer: it goes on, with more notes ready (the browser slows the page down)
  const i = M.q.find(x => x[1] >= we.ctx.currentTime);
  M.at = [nxSfSt(), (i ? i[0] : xe.step) & ~15];
  u();
}
// the step from which the music begins (d()): the bar where it was left, or the first one
function nxSfFrom() {
  const a = nxSf.at;
  nxSf.at = null;
  return a && a[0] === nxSfSt() ? a[1] : 0;
}
// the music starts (d()): how slowly it comes up, the first time like a curtain and after that at once; the other tabs are told
const nxSfRise = () => { setTimeout(nxSf.say, 60); return nxSf.n++ ? .35 : 1.8; };
// two tabs of the site: the one in front plays
{
  let bc = null;
  const id = Math.random();
  try {
    bc = new BroadcastChannel("nx-music");
    bc.onmessage = e => { if (e.data !== id && document.hidden && xe.run) u(); };
  } catch (e) {}
  nxSf.say = () => { try { bc && !document.hidden && xe.run && bc.postMessage(id); } catch (e) {} };
  document.addEventListener("visibilitychange", () => document.hidden || setTimeout(nxSf.say, 60));
}

// ---- always on watch
function nxSfWatch() {
  const M = nxSf, c = we.ctx, t = performance.now();
  if (!c || c.state === "closed" || (document.hidden && M.tel)) { M.clk = -1; M.still = 0; return; }
  if (c.state !== "running") { M.clk = -1; M.still = 0; self.nxAwWake && nxAwWake(); return; }
  if (c.currentTime === M.clk) {                                         // it says it is playing, and its clock does not move (headphones pulled out, the machine woke up)
    if (++M.still >= 2) { M.still = -2; M.fix++; try { c.suspend().then(() => c.resume()).catch(() => {}); } catch (e) {} self.nxAwArm && nxAwArm(); }
  } else M.still = 0;
  M.clk = c.currentTime;
  if (!document.hidden && !Tt && we.on && xe.on && !xe.run) { if (++M.off > 2) { M.off = 0; M.up++; d(); } } else M.off = 0;      // it should be playing (the entrance starts it by itself, 1.3 s after the page comes)
  if (Ht.spk && !Oe.listening && !Ht.listening) {                        // the browser did not say that a voice ended: the music does not stay low for ever
    if (!M.spk) M.spk = t; else if (t - M.spk > 45e3) { M.spk = 0; h(0); }
  } else M.spk = 0;
}
setInterval(nxSfWatch, 1500);

self.nxSfDbg = () => {
  const c = we.ctx, M = nxSf, s = c && c.playbackStats;
  return {state: c ? c.state : "none", run: xe.run, on: xe.on && we.on, ahead: c && xe.run ? +(xe.t - c.currentTime).toFixed(2) : 0, step: xe.step, st: nxSfSt().n, g: xe.g ? +xe.g.gain.value.toFixed(3) : 0,
    late: M.late, lost: +M.lost.toFixed(2), bad: M.bad, cuts: M.cuts, fix: M.fix, up: M.up, tel: M.tel, lat: c ? [c.baseLatency || 0, c.outputLatency || 0].map(x => Math.round(x * 1000)) : null,
    under: s ? [s.underrunEvents, +(s.underrunDuration || 0).toFixed(3), +(s.totalDuration || 0).toFixed(0)] : null, rate: c ? c.sampleRate : 0};
};

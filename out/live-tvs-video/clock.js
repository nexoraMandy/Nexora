// The clock of the recorder (put in the page before any script of it). performance.now, timers, frames and CSS animations follow the clock of the film (vt).
// Date follows the clock of the real analyses: it runs faster while the film is sped up (__vc.warp), and so do the waits of 2.5 s or more (the page asking the server again).
(() => {
  let vt = 0, dt = 0, W = 1, seq = 0; const B = window.__BASE, LONG = 2500;
  let s = 20270101 >>> 0; Math.random = () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  performance.now = () => vt; const RD = Date;
  class VD extends RD { constructor(...a) { if (a.length) super(...a); else super(Math.round(B + dt)); } static now() { return Math.round(B + dt); } } VD.parse = RD.parse; VD.UTC = RD.UTC; window.Date = VD;
  const T = new Map(); let id = 1;
  const add = (fn, d, a, iv) => { d = Math.max(0, +d || 0); const k = id++, real = d >= LONG ? 1 : 0; T.set(k, {real, t: (real ? dt : vt) + d, fn, a, iv, q: ++seq}); return k; };
  window.setTimeout = (fn, d, ...a) => add(fn, d, a, 0); window.setInterval = (fn, d, ...a) => add(fn, d, a, Math.max(4, +d || 0));
  window.clearTimeout = window.clearInterval = k => { T.delete(k); };
  window.requestIdleCallback = fn => add(() => fn({didTimeout: false, timeRemaining: () => 8}), 1, [], 0); window.cancelIdleCallback = k => T.delete(k);
  const R = new Map(); let rid = 1; window.requestAnimationFrame = fn => { const k = rid++; R.set(k, fn); return k; }; window.cancelAnimationFrame = k => { R.delete(k); };
  const AC = window.AudioContext || window.webkitAudioContext;                      // the sound is put together later: here it exists and does not run
  if (AC) { AC.prototype.resume = () => Promise.resolve(); window.AudioContext = window.webkitAudioContext = class extends AC { constructor(o) { super(o); try { super.suspend(); } catch (e) {} } }; }
  HTMLMediaElement.prototype.play = () => Promise.resolve(); try { speechSynthesis.speak = () => {}; } catch (e) {}
  const seen = new WeakMap();
  const anims = () => { for (const a of document.getAnimations()) { let m = seen.get(a); if (!m) { m = {t0: vt, c0: a.currentTime || 0}; seen.set(a, m); try { a.pause(); } catch (e) {} }
    const ct = m.c0 + (vt - m.t0) * (a.playbackRate || 1); try { const tm = a.effect.getComputedTiming(); if (isFinite(tm.endTime) && ct >= tm.endTime) a.finish(); else a.currentTime = ct; } catch (e) {} } };
  const timers = () => { for (let g = 0; g < 4000; g++) { let b = null, k = 0; for (const [i, x] of T) { const left = x.t - (x.real ? dt : vt); if (left <= 1e-6 && (!b || x.q < b.q)) { b = x; k = i; } } if (!b) return;
    if (b.iv) { b.t += b.iv; b.q = ++seq; } else T.delete(k); try { typeof b.fn === 'function' && b.fn(...b.a); } catch (e) { console.error('timer ' + (e && e.stack)); } } };
  window.__vc = {get now() { return vt; }, set warp(w) { W = w; }, get warp() { return W; },
    advance(ms) { const end = vt + ms; while (vt < end - 1e-6) { const st = Math.min(8, end - vt); vt += st; dt += st * W; timers(); } anims(); const L = [...R.values()]; R.clear(); for (const f of L) { try { f(vt); } catch (e) { console.error('raf ' + (e && e.stack)); } } anims(); }};
})();

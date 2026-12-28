// The start never gets lost (28/12/2026, the owner, on Safari's phone: "a página não aparece, não aparece o som. Tem que reiniciar o site inteiro").
// START is on the screen before the code of the site has arrived. Until now a touch in that moment was lost, the page that was to open by itself after 7 s
// gave up when the code took longer, and a code that failed to arrive left a black screen with a START that did nothing.
// Here, in the <head>, before everything: the touch is kept (and the sound is opened inside it, which the iPhone only allows then), the site opens as soon as
// it can, and what fails to arrive is asked for again. Tests: NXST.dbg().
self.NXST = (() => {
  const KEY = "nx_st", H = document.documentElement, S = { ok: 0, tap: 0, c: null, bad: 0, slow: 0, busy: 0 };
  const get = k => { try { return sessionStorage.getItem(k); } catch (e) { return null; } }, put = (k, v) => { try { v === null ? sessionStorage.removeItem(k) : sessionStorage.setItem(k, v); } catch (e) {} };
  let pt = false;
  try { pt = localStorage.getItem("nx_lang") === "pt"; } catch (e) {}
  const T = { wait: ["LOADING", "CARREGANDO"], again: ["TAP TO TRY AGAIN", "TOQUE PARA TENTAR DE NOVO"] };
  const say = k => { const e = document.querySelector("#cti .nxck"); if (!e) return; e.setAttribute("data-noi18n", ""); e.textContent = k ? T[k][+pt] : "START"; H.classList.toggle("nxst-w", !!k); };
  const intro = () => { const b = document.querySelector("#cti"); return !!b && !document.getElementById("nxmi0") && getComputedStyle(b).display !== "none"; };
  // the sound: made and woken up inside the touch; the engine of the site takes it from here (nxSfCtx, music_flow.js)
  function sound() {
    if (S.c || self.nxMain) return;
    const A = self.AudioContext || self.webkitAudioContext;
    if (!A) return;
    try {
      try { S.c = new A({ latencyHint: "playback" }); } catch (e) { S.c = new A(); }
      const p = S.c.resume(), b = S.c.createBuffer(1, 1, 22050), s = S.c.createBufferSource();
      p && p.catch && p.catch(() => {});
      s.buffer = b; s.connect(S.c.destination); s.start(0);
    } catch (e) {}
  }
  function touch(e) {
    if (S.ok || self.nxMain || (e.type === "keydown" && !/^(Enter| )$/.test(e.key))) return;
    sound();
    if (!intro()) return;
    if (S.bad > 1 || S.slow) { put(KEY, null); put(KEY + "t", 1); S.bad = 1; S.slow = 0; say("wait"); return void again(0); }
    S.tap = 1;
    S.bad && put(KEY + "t", 1);
    say("wait");
  }
  for (const k of ["touchend", "click", "keydown"]) addEventListener(k, touch, { capture: true, passive: true });
  // the page once more, asking the server and not the memory of the telephone: an old page asks for a file that is not there any more
  async function again(ms) {
    if (S.busy) return;
    S.busy = 1;
    await new Promise(r => setTimeout(r, ms));
    for (let i = 0; ; i++) {
      try { const r = await fetch(location.href.split("#")[0], { cache: "reload" }); if (r.ok || r.status === 403) break; } catch (e) {}      // 403 = the server wants to see that this is a browser and not a robot (Vercel's checkpoint): only the page itself can answer, so it goes there
      await new Promise(r => { const t = setTimeout(r, Math.min(8000, 1500 * (i + 1))); addEventListener("online", () => { clearTimeout(t); r(); }, { once: true }); });      // no connection: as soon as there is one
    }
    location.reload();
  }
  function fail() {
    if (S.bad || S.ok) return;
    const n = +get(KEY) || 0;
    S.bad = 1;
    if (n >= 3) { S.bad = 2; return say("again"); }                 // three times in a row: the person decides
    put(KEY, n + 1);
    S.tap && put(KEY + "t", 1);
    S.tap && say("wait");
    again([200, 1500, 4000][n]);
  }
  // the server took this browser for a robot in the middle of the visit (403 + x-vercel-mitigated): sounds, voices and numbers stop coming, without a word. Only the page itself can
  // answer that question: it goes there, at most once every ten minutes, and never while something is being typed
  function refused() {
    const t = +get(KEY + "c") || 0, a = document.activeElement;
    if (S.busy || Date.now() - t < 6e5 || (a && /^(INPUT|TEXTAREA)$/.test(a.tagName) && a.value)) return;
    S.busy = 1;
    put(KEY + "c", Date.now());
    setTimeout(() => location.reload(), 400);
  }
  if (self.fetch) {
    const f0 = self.fetch;
    self.fetch = function (...a) {
      const p = f0.apply(this, a);
      p.then(r => { if (r && r.status === 403 && r.headers && r.headers.get("x-vercel-mitigated")) S.ok && refused(); }, () => {});
      return p;
    };
  }
  // the end of the page: every script has run
  function ready() {
    if (!self.nxMain) return fail();
    S.ok = 1;
    const was = S.tap || get(KEY + "t");
    put(KEY, null); put(KEY + "t", null);
    H.classList.contains("nxst-w") && !S.tap && say("");
    const go = () => { const c = document.querySelector("#cti"); c && H.classList.contains("intro-on") && getComputedStyle(c).display !== "none" && c.click(); };
    was ? go() : setTimeout(go, Math.max(1500, 7000 - performance.now()));      // nobody touches: it opens by itself 7 s after the page was asked for
  }
  setTimeout(() => { if (!S.ok && !S.bad && !self.nxMain) { S.slow = 1; say("again"); } }, 15000);      // the connection stopped in the middle
  return { ready, fail, get c() { return S.c; }, take() { const c = S.c; S.c = null; return c && c.state !== "closed" ? c : null; }, dbg: () => ({ ...S, c: S.c && S.c.state, main: self.nxMain, n: get(KEY) }) };
})();

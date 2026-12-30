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
  const say = k => { const e = document.querySelector("#cti .nxck"); if (!e) return; e.setAttribute("data-noi18n", ""); e.textContent = k ? T[k][+pt] : "START"; H.classList.toggle("nxst-w", !!k); why(k === "again"); };
  const why = on => { let e = document.getElementById("nxstw"); if (!on || !document.body) return void (e && e.remove()); if (!e) { e = document.createElement("small"); e.id = "nxstw"; e.setAttribute("data-noi18n", ""); document.body.append(e); } e.textContent = S.why || (S.slow ? "slow" : "stop") + " " + (get(KEY) || 0); };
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
    if (S.ok && e.type !== "keydown") rescue();
    if (S.ok || self.nxMain || (e.type === "keydown" && !/^(Enter| )$/.test(e.key))) return;
    sound();
    if (!intro()) return;
    if (S.bad > 1 || S.slow) { put(KEY, 3); put(KEY + "t", 1); S.bad = 1; S.slow = 0; say("wait"); return void again(0); }
    S.tap = 1;
    S.bad && put(KEY + "t", 1);
    say("wait");
  }
  for (const k of ["touchend", "click", "keydown"]) addEventListener(k, touch, { capture: true, passive: true });
  // (28/12/2026, the owner, on the iPhone: "ele não clica em nada, ele tá travado a tela inicial") The code is there and START was touched, but the entrance is still on the screen 5 s
  // later: whatever held it, the site opens without it
  function rescue() {
    if (S.res || !H.classList.contains("intro-on") || !intro()) return;
    S.res = setTimeout(() => {
      S.res = 0;
      if (!H.classList.contains("intro-on")) return;
      try { self.nxOpen && self.nxOpen(); } catch (e) { S.why = S.why || String(e && e.message || e); }
      if (H.classList.contains("intro-on")) { H.classList.remove("intro-on"); for (const q of ["#scene", "#app"]) { const e = document.querySelector(q); e && e.classList.add("on"); } }
      setTimeout(() => { const e = document.querySelector("#intro"); e && (e.style.display = "none"); }, 1600);
    }, 5000);
  }
  // what went wrong first, in a few letters under START: a picture of the screen is enough to know it
  addEventListener("error", e => { if (!S.ok && !S.why && e.message) S.why = String(e.message).slice(0, 90) + " " + String(e.filename || "").split("/").pop().slice(0, 18) + ":" + (e.lineno || 0); }, true);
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
    if (S.busy || Date.now() - t < 6e5 || (a && /^(INPUT|TEXTAREA)$/.test(a.tagName) && a.value) || opening()) return;
    S.busy = 1;
    put(KEY + "c", Date.now());
    // only if the page itself is asked too: when it comes without a question, loading it again answers nothing (and takes the person back to the first screen)
    // three times in a row (30/12/2026): the guard refuses about 1 request in 7 by chance, and one of those took the visitor out of the film of MANDY FILES and back to its door
    const ask = i => f0.call(self, location.href.split("#")[0], { cache: "reload" }).then(r => { if (r.status !== 403) S.busy = 0; else if (i < 2) setTimeout(() => ask(i + 1), 600); else opening() ? S.busy = 0 : location.reload(); }, () => { S.busy = 0; });
    ask(0);
  }
  const opening = () => H.classList.contains("nxmi-off") || !!(document.querySelector && document.querySelector("#nxmf.on .nxmi"));
  let f0 = self.fetch, quiet = 0, wait = 3e4;
  if (self.fetch) {
    // refused: the numbers of the site are not asked for again for a while (30 s, then 1, 2, 4 minutes). Asking every few seconds is what makes the server suspect the telephone more
    self.fetch = function (...a) {
      const own = typeof a[0] === "string" && a[0].startsWith("/api/") && !(a[1] && a[1].method && a[1].method !== "GET");
      if (own && Date.now() < quiet) return Promise.reject(new TypeError("later"));
      const p = f0.apply(this, a);
      p.then(r => { if (r && r.status === 403 && r.headers && r.headers.get("x-vercel-mitigated")) { if (Date.now() >= quiet) { quiet = Date.now() + wait; wait = Math.min(24e4, wait * 2); } S.ok && refused(); } else if (own && r && r.ok) wait = 3e4; }, () => {});
      return p;
    };
  }
  // the end of the page: every script has run
  function ready() {
    if (!self.nxMain) return fail();
    why(0);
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

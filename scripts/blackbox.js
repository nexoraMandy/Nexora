/* CAIXA-PRETA (28/12/2026). Só existe com ?diag=2 no endereço (e &mudo=1 abre o site sem som nenhum).
   O dono, no iPhone: a página congela, e daqui não dá para ver onde. Um painel que mede não serve: congelada, a página não escreve mais nada. Aqui cada coisa que a página começa a
   fazer é anotada ANTES, na memória do navegador; ao abrir de novo, o que ficou anotado por último diz onde ela parou. Nada é enviado para lugar nenhum. */
(() => {
  if (!/[?&]diag=2\b/.test(location.search)) return;
  const K = "nxbb", T0 = performance.now(), R = [], N = {}, now = () => Math.round(performance.now() - T0), short = f => { const n = f && f.name; return (n && n.length > 2 ? n : String(f && f.handleEvent || f).replace(/\s+/g, " ").slice(0, 46)); };
  let was = null, dead = 0, ctx = null, px = 0;
  try { was = JSON.parse(localStorage.getItem(K)); } catch (e) {}
  const save = x => { try { localStorage.setItem(K, JSON.stringify({ t: now(), at: Date.now(), n: N, l: R, bye: x || 0, a: ctx && ctx.state, px })); } catch (e) {} };
  const mark = s => { if (dead) return; R.push(now() + " " + s); R.length > 14 && R.shift(); save(); };
  const count = k => { N[k] = (N[k] || 0) + 1; };
  const run = (k, f) => typeof f !== "function" && !(f && f.handleEvent) ? f : function (...a) { mark("> " + k + " " + short(f)); try { return (f.handleEvent || f).apply(f.handleEvent ? f : this, a); } finally { mark("< " + k); } };
  const st = self.setTimeout, si = self.setInterval, ra = self.requestAnimationFrame;
  self.setTimeout = (f, ms, ...a) => st(run("tempo", f), ms, ...a);
  self.setInterval = (f, ms, ...a) => si(run("relógio", f), ms, ...a);
  const ch = new MessageChannel(); let wait = 0; ch.port1.onmessage = () => { wait = 0; mark("pintou"); };
  self.requestAnimationFrame = f => ra(function (t) { mark("> quadro " + short(f)); try { return f.call(this, t); } finally { mark("< quadro"); if (!wait) { wait = 1; ch.port2.postMessage(0); } } });
  const E = EventTarget.prototype, ad = E.addEventListener, rm = E.removeEventListener, W = new WeakMap();
  E.addEventListener = function (k, f, o) { if (!f) return ad.call(this, k, f, o); let m = W.get(f); m || W.set(f, m = {}); return ad.call(this, k, m[k] || (m[k] = run("aviso " + k, f)), o); };
  E.removeEventListener = function (k, f, o) { const m = f && W.get(f); return rm.call(this, k, m && m[k] || f, o); };
  for (const k of ["ResizeObserver", "IntersectionObserver", "MutationObserver"]) { const O = self[k]; if (O) self[k] = class extends O { constructor(f, o) { super(run(k.slice(0, 6), f), o); } }; }
  const call = (o, k, n) => { const f = o && o[k]; if (typeof f !== "function") return; o[k] = function (...a) { count(n || k); mark("> " + (n || k)); try { return f.apply(this, a); } finally { mark("< " + (n || k)); } }; };
  const make = (k, seen) => { const O = self[k]; if (!O) return; self[k] = class extends O { constructor(...a) { mark("> novo " + k); super(...a); count(k); mark("< novo " + k); seen && seen(this); } }; };
  if (/[?&]mudo=1/.test(location.search)) self.AudioContext = self.webkitAudioContext = self.OfflineAudioContext = undefined;
  else {
    const B = self.BaseAudioContext && BaseAudioContext.prototype, A = self.AudioContext && AudioContext.prototype;
    A && (call(A, "resume"), call(A, "suspend"), call(B, "createConvolver"));
    self.OfflineAudioContext && call(OfflineAudioContext.prototype, "startRendering");
    const d = self.ConvolverNode && Object.getOwnPropertyDescriptor(ConvolverNode.prototype, "buffer");
    d && d.set && Object.defineProperty(ConvolverNode.prototype, "buffer", { ...d, set(v) { mark("> eco"); d.set.call(this, v); mark("< eco"); } });
    make("AudioContext", c => { ctx = c; }); make("OfflineAudioContext");
    const s = navigator.audioSession, q = s && Object.getOwnPropertyDescriptor(Object.getPrototypeOf(s), "type");
    q && q.set && Object.defineProperty(s, "type", { get: () => q.get.call(s), set(v) { mark("> sessão " + v); q.set.call(s, v); mark("< sessão"); } });
  }
  const M = self.HTMLMediaElement && HTMLMediaElement.prototype; call(M, "play"); call(M, "load");
  call(self.CanvasRenderingContext2D && CanvasRenderingContext2D.prototype, "getImageData"); call(HTMLCanvasElement.prototype, "getContext"); call(HTMLCanvasElement.prototype, "toDataURL");
  call(self, "scrollTo"); call(self, "fetch"); call(history, "replaceState"); call(history, "pushState"); call(self.speechSynthesis && Object.getPrototypeOf(speechSynthesis), "speak", "fala");
  ad.call(self, "error", e => { mark("ERRO " + String(e.message || (e.target && (e.target.src || e.target.href)) || "").slice(0, 80)); }, true);
  ad.call(self, "pagehide", () => { mark("saiu"); save(1); dead = 1; });
  // the report of the visit before this one
  const show = () => {
    const b = document.createElement("div"), v = (document.querySelector('meta[name="nx-v"]') || {}).content || "-", ios = (navigator.userAgent.match(/OS (\d+[_\d]*)/) || [])[1] || "?";
    b.id = "nxbb"; b.setAttribute("data-noi18n", "");
    b.style.cssText = "position:fixed;left:6px;right:6px;top:64px;z-index:2147483000;background:#fff;color:#111;font:11px/1.35 monospace;padding:8px;border-radius:8px;white-space:pre-wrap;word-break:break-word;max-height:62vh;overflow:auto;cursor:auto";
    b.textContent = "CAIXA-PRETA " + v + " iOS " + ios + " " + innerWidth + "x" + innerHeight + "\n" + (was ? (was.bye ? "a visita anterior fechou normal" : "A VISITA ANTERIOR PAROU AOS " + was.t + " ms") + " · som " + was.a + "\n" + was.l.join("\n") + "\n" + Object.entries(was.n).map(x => x.join(" ")).join(" · ")
      : "gravando. Se travar, espere 5 segundos e recarregue a página: o motivo aparece aqui.") + "\n(toque aqui para fechar)";
    ad.call(b, "click", () => b.remove());
    document.body.append(b);
  };
  document.body ? show() : ad.call(document, "DOMContentLoaded", show);
  si(() => { px = document.querySelectorAll("canvas").length; }, 2000);
})();

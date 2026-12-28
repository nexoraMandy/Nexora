/* nx-dg: DIAGNÓSTICO DO APARELHO (26/12/2026). Só existe com ?diag no endereço.
   O dono: "Ainda trava". O ambiente de testes não tem placa de vídeo nem iPhone: este painel mede, no aparelho de quem
   abre, os quadros por segundo da tela e os desenhos por segundo do mapa em cada situação (abrindo o site, parado,
   rolando, mexendo no mapa, trocando de vista), as travadas com o que as causou, o custo de desenhar o mapa, a placa de
   vídeo e os erros da página, e monta um relatório em texto para copiar e colar. Nada é enviado para lugar nenhum. */
(() => {
  if (!/[?&]diag\b/.test(location.search)) return;
  const now = () => performance.now();
  // (o pedido de quadro de antes do portão do celular: no celular o requestAnimationFrame do site vira ~30 por segundo, e
  // o painel mediria o portão, não a tela)
  const raf = requestAnimationFrame.bind(self);
  const D = self.NXDG = {v: 4, t0: now(), fn: {}, b: {}, hit: [], err: [], ev: "", evT: -1e9, lt: [0, 0, 0], cur: "", dt: 0, hz: {a: 0, b: 0, c: 0, d: 0}, sec: 0, fps: 0, mps: 0, sl: "", hold: 0, test: null};
  const B = k => D.b[k] || (D.b[k] = {n: 0, s: 0, a: 0, b: 0, c: 0, mx: 0, d: 0, m: 0});
  // erros da página (um erro só do Safari, por exemplo, aparece aqui); um arquivo que não carregou diz qual
  addEventListener("error", e => {
    if (D.err.length > 7) return;
    const t = e.target, src = t && t !== self && (t.currentSrc || t.src || t.href);
    D.err.push(e.message ? String(e.message) + (e.filename ? " @" + String(e.filename).split("/").pop().slice(0, 40) + ":" + e.lineno + ":" + e.colno : "")
      : "não carregou: " + (t && t.tagName || "?") + " " + String(src || "").split("/").slice(-2).join("/").slice(0, 60));
  }, true);
  addEventListener("unhandledrejection", e => { D.err.length < 8 && D.err.push("promise: " + String(e.reason && e.reason.message || e.reason).slice(0, 160)); });
  // tarefas longas do fio principal (só o Chrome tem essa medida; no Safari valem os quadros)
  try { new PerformanceObserver(l => { for (const e of l.getEntries()) { D.lt[0]++; D.lt[1] += e.duration; e.duration > D.lt[2] && (D.lt[2] = e.duration); } }).observe({entryTypes: ["longtask"]}); } catch (e) { D.lt = null; }
  // o que a pessoa está fazendo
  let scT = -1e9, mvT = -1e9, down = 0, touches = 0, onMap = 0, vwT = -1e9, view = "";
  const fig = e => { const t = e.target; return !!(t && t.closest && t.closest(".fig")); };
  const note = e => { D.ev = e.type; D.evT = now(); };
  addEventListener("scroll", () => { scT = now(); }, {passive: true, capture: true});
  addEventListener("pointerdown", e => { note(e); onMap = fig(e); down = 1; }, true);
  addEventListener("pointerup", () => { down = 0; }, true);
  addEventListener("pointercancel", () => { down = 0; }, true);
  let moves = 0;
  addEventListener("pointermove", e => { fig(e) && (mvT = now(), moves++); }, {passive: true, capture: true});
  for (const t of ["touchstart", "touchend", "touchcancel"]) addEventListener(t, e => { touches = e.touches.length; t === "touchstart" && (onMap = fig(e)); }, {passive: true, capture: true});
  for (const t of ["click", "keydown", "hashchange", "popstate", "resize", "wheel"]) addEventListener(t, note, {passive: true, capture: true});
  // as funções pesadas do site avisam quando demoram (remendo do diag.py)
  D.slow = (n, d) => { D.sl.length < 120 && (D.sl += (D.sl ? ", " : "") + n + " " + Math.round(d) + "ms"); };
  // QUADROS: o intervalo entre um quadro da tela e o seguinte, e quantas vezes o mapa foi desenhado, separados pelo que
  // estava acontecendo
  const mapN = () => { try { return self.nxCvN ? nxCvN() : 0; } catch (e) { return 0; } };
  let last = 0, cnt = 0, secT = now(), m0 = 0, mSec = 0;
  const tick = t => {
    raf(tick);
    if (document.hidden) { last = 0; return; }
    const n = now(), m = mapN();
    if (last) {
      const dt = t - last, v = self.nxDgView ? nxDgView() : "";
      v !== view && (view && (vwT = n), view = v);
      const k = D.hold ? "teste" : n - D.t0 < 7000 ? "abrindo o site" : n - vwT < 1600 ? "trocando de vista" : touches > 1 && onMap ? "pinça no mapa" : (down || touches === 1) && onMap ? "arrastando o mapa" : n - scT < 180 ? "rolando a página" : n - mvT < 180 ? "mouse no mapa" : "parado";
      const o = B(k); o.n++; o.s += dt; dt > 34 && o.a++; dt > 50 && o.b++; dt > 100 && o.c++; dt > o.mx && (o.mx = dt);
      m >= m0 && (o.d += m - m0); o.m += moves;
      dt < 10 ? D.hz.a++ : dt < 14 ? D.hz.b++ : dt < 20 ? D.hz.c++ : dt > 28 && dt < 40 && D.hz.d++;
      D.cur = k; D.dt = dt;
      if (dt > 80 && k !== "teste") { D.hit.push([Math.round((n - D.t0) / 100) / 10, Math.round(dt), k, n - D.evT < 1500 ? D.ev : "", D.sl]); D.hit.length > 24 && D.hit.shift(); }
    }
    m0 = m; moves = 0; D.sl = ""; last = t; cnt++;
    if (n - secT >= 1000) { D.fps = Math.round(cnt * 1000 / (n - secT)); D.mps = Math.round((m - mSec) * 1000 / (n - secT)); mSec = m; cnt = 0; secT = n; }
  };
  raf(tick);

  const gpu = () => {
    try { const p = self.nxPcDbg && nxPcDbg(); if (p && p.gpu && p.gpu.name) return p.gpu.name + (p.gpu.soft ? " (SEM PLACA: desenho pelo processador)" : ""); } catch (e) {}
    try { const c = document.createElement("canvas"), g = c.getContext("webgl") || c.getContext("experimental-webgl"); if (!g) return "sem WebGL"; const x = g.getExtension("WEBGL_debug_renderer_info"); return String(g.getParameter(x ? x.UNMASKED_RENDERER_WEBGL : g.RENDERER)); } catch (e) { return "?"; }
  };
  const mq = q => { try { return matchMedia(q).matches; } catch (e) { return false; } };
  const f1 = x => (Math.round(x * 10) / 10).toString();
  // O RELATÓRIO, em texto
  const report = () => {
    const L = [], de = document.documentElement, nv = navigator, H = D.hz, top = Math.max(H.a, H.b, H.c, H.d),
      hz = !top ? "?" : top === H.d ? "30 Hz (o aparelho está economizando bateria? nesse modo o navegador só faz 30 quadros por segundo)" : top === H.a ? "120 Hz" : top === H.b ? "90 Hz" : "60 Hz";
    const ver = (document.querySelector('meta[name="nx-v"]') || {}).content || "local";
    L.push("NEXORA DIAG " + D.v + " · " + new Date().toISOString().slice(0, 16) + "Z · " + location.host + " · versão " + ver + " · " + Math.round((now() - D.t0) / 1000) + " s de uso");
    L.push("aparelho: " + nv.userAgent);
    L.push("tela " + screen.width + "x" + screen.height + " dpr " + f1(devicePixelRatio || 1) + " · janela " + innerWidth + "x" + innerHeight + " · núcleos " + (nv.hardwareConcurrency || "?") + " · memória " + (nv.deviceMemory || "?") + " GB · toque " + (nv.maxTouchPoints || 0) + " · tela de ~" + hz);
    let fx = ""; try { fx = localStorage.getItem("nx_fx2") || "auto"; } catch (e) {}
    let pc = ""; try { const p = self.nxPcDbg && nxPcDbg(); p && (pc = " · pontos " + p.score + (p.why ? " · motivo " + p.why : "")); } catch (e) {}
    L.push("placa: " + gpu());
    L.push("efeitos: " + (de.classList.contains("lite") ? "LEVE" : "ALTO") + " (botão: " + fx + ")" + pc + " · reduzir movimento: " + (mq("(prefers-reduced-motion: reduce)") ? "SIM" : "não") + " · economia de dados: " + (nv.connection && nv.connection.saveData ? "SIM" : "não") + " · Mandy " + (de.classList.contains("mandy-on") || document.querySelector("#mandy.on") ? "ligada" : "desligada") + " · portão de 30 qps do celular: " + (self.nxRaf0 ? "sim" : "não"));
    try {
      const c = self.nxCvDbg && nxCvDbg();
      L.push(c ? "mapa: canvas " + (c.on ? "LIGADO" : "DESLIGADO" + (c.err ? " (erro: " + c.err + ")" : "")) + " " + c.W + "x" + c.H + " dpr " + c.dpr + " · vista " + c.view + " · desenhos " + c.draws + " · " + c.ms + " ms cada (pior " + c.max + ") · " + c.vis + " bolhas à vista · figuras " + c.spr + " · textos " + c.tx + " · escritas no SVG " + c.wr
        + " · ritmo: " + (c.pace ? "1 a cada " + f1(c.pace) + " ms (a tela não acompanhou " + c.fail + "×)" : "toda atualização da tela") + " · tela a cada " + f1(c.base) + " ms" + (c.soft ? " · pintado pelo processador" : "") + (c.cap ? " · nitidez baixada para 2× (a tela não acompanhava)" : "")
        : "mapa: SVG (sem o canvas) · " + document.querySelectorAll("#g *").length + " elementos");
    } catch (e) { L.push("mapa: erro ao ler (" + e.message + ")"); }
    L.push("página: " + document.getElementsByTagName("*").length + " elementos (" + document.querySelectorAll("#g *").length + " no mapa) · altura " + de.scrollHeight + " px" + (performance.memory ? " · memória JS " + Math.round(performance.memory.usedJSHeapSize / 1048576) + " MB" : ""));
    L.push("QUADROS DA TELA por segundo · DESENHOS DO MAPA por segundo · (toques ou passos do mouse no mapa por segundo) · quadros acima de 34 / 50 / 100 ms · pior · tempo:");
    for (const k of ["abrindo o site", "parado", "rolando a página", "mouse no mapa", "arrastando o mapa", "pinça no mapa", "trocando de vista"]) {
      const o = D.b[k]; if (!o || !o.n) continue;
      L.push("  " + (k + "                  ").slice(0, 19) + f1(o.n * 1000 / o.s) + " · mapa " + f1(o.d * 1000 / o.s) + (o.m ? " · (" + f1(o.m * 1000 / o.s) + ")" : "") + " · " + o.a + " / " + o.b + " / " + o.c + " · " + Math.round(o.mx) + " ms · " + f1(o.s / 1000) + " s");
    }
    D.lt && L.push("tarefas longas: " + D.lt[0] + " · soma " + Math.round(D.lt[1]) + " ms · pior " + Math.round(D.lt[2]) + " ms");
    if (D.hit.length) { L.push("TRAVADAS (quando · quanto · situação · depois de · função):"); for (const h of D.hit) L.push("  +" + h[0] + "s " + h[1] + "ms · " + h[2] + (h[3] ? " · " + h[3] : "") + (h[4] ? " · " + h[4] : "")); }
    const fn = Object.entries(D.fn).filter(e => e[1][1] > 20).sort((a, b) => b[1][1] - a[1][1]).slice(0, 14);
    fn.length && L.push("FUNÇÕES (vezes · total · pior): " + fn.map(e => e[0] + " " + e[1][0] + "·" + Math.round(e[1][1]) + "·" + Math.round(e[1][2])).join(" | "));
    try {                                                               // o som (scripts/music_flow.js): folga das notas, vezes que a página parou por mais tempo que ela, falhas da saída de som
      const s = self.nxSfDbg && nxSfDbg(), w = self.nxAwDbg && nxAwDbg();
      s && L.push("SOM: " + s.state + " · música " + (s.run ? "tocando" : s.on ? "PARADA" : "desligada") + " (" + s.st + ") volume " + s.g + " · pronta " + s.ahead + " s · atrasos " + s.late + " (" + s.lost + " s) · notas com erro " + s.bad +
        (s.bars ? " · compassos gravados " + (s.bars.join ? s.bars[0] + " (" + s.bars[1] + " ms cada, " + s.bars[2] + " atrasados)" : "NÃO, nota por nota") : "") + " · religou " + s.fix + "+" + s.up + " · saída " + (s.lat ? s.lat.join("/") : "?") + " ms " + s.rate + " Hz" + (s.under ? " · falhas da saída " + s.under[0] + " (" + s.under[1] + " s em " + s.under[2] + " s)" : "") + (w ? " · acordou " + w.wakes + ", toques " + w.taps : ""));
    } catch (e) {}
    D.test && L.push("TESTE: " + D.test);
    L.push("erros: " + (D.err.length ? D.err.join(" || ") : "nenhum"));
    return L.join("\n");
  };
  D.report = report;

  // TESTE DE 6 s: quanto custa desenhar o mapa neste aparelho, e quantos quadros a tela faz sem e com o mapa sendo desenhado
  const frames = ms => new Promise(res => { let n = 0, mx = 0, l = 0; const t0 = now(), m = mapN(), f = t => { l && t - l > mx && (mx = t - l); l = t; n++; now() - t0 < ms ? raf(f) : res([Math.round(n * 1000 / (now() - t0)), Math.round(mx), Math.round((mapN() - m) * 1000 / (now() - t0))]); }; raf(f); });
  const bench = async say => {
    D.hold = 1;
    try {
      const out = [];
      if (self.nxCvBench && self.nxCvDbg && nxCvDbg().on) {
        say("1/4 desenho");
        nxCvBench(5); const a = nxCvBench(25);
        out.push("desenhar o mapa " + a + " ms por quadro");
        say("2/4 sem o mapa"); self.nxCvHold && nxCvHold(1);
        const b = await frames(1800); out.push("tela sem desenhar o mapa " + b[0] + " quadros/s (pior " + b[1] + " ms)");
        say("3/4 com o mapa"); self.nxCvHold && nxCvHold(0);
        let on = 1; const kick = () => { on && (nxCvSet("dirty", 1), raf(kick)); }; kick();
        const c = await frames(1800); on = 0; out.push("pedindo o mapa em todo quadro: tela " + c[0] + " quadros/s (pior " + c[1] + " ms), mapa " + c[2] + " desenhos/s");
      } else { say("1/2 quadros"); const b = await frames(1800); out.push("mapa em SVG · " + b[0] + " quadros/s (pior " + b[1] + " ms)"); }
      // a página rolando sozinha (o que a rolagem custa neste aparelho)
      say("rolagem");
      const y0 = scrollY, H = Math.min(1400, document.documentElement.scrollHeight - innerHeight);
      if (H > 200) {
        let on = 1; const t0 = now(), sc = () => { if (!on) return; const k = (now() - t0) / 1800; scrollTo(0, y0 + H * (.5 - .5 * Math.cos(k * 6.2832))); raf(sc); }; sc();
        const d = await frames(1800); on = 0; scrollTo(0, y0); out.push("rolando a página " + d[0] + " quadros/s (pior " + d[1] + " ms)");
      }
      D.test = out.join(" · ");
    } catch (e) { D.test = "erro no teste: " + e.message; self.nxCvHold && nxCvHold(0); }
    D.hold = 0;
  };

  const ui = () => {
    const el = document.createElement("div"); el.id = "nxdg";
    el.innerHTML = '<button type="button" data-a="t"></button><div class="p" hidden><pre></pre><div class="r"><button type="button" data-a="c">COPIAR RELATÓRIO</button><button type="button" data-a="b">TESTE DE 6 s</button><button type="button" data-a="x">FECHAR</button></div><p>Use o site por um minuto do jeito que trava (mexa no mapa, abra uma carteira, role a página), toque em TESTE DE 6 s, depois em COPIAR RELATÓRIO e cole no chat.</p></div>';
    const st = document.createElement("style");
    st.textContent = "#nxdg{position:fixed;left:50%;top:4px;transform:translateX(-50%);z-index:2147483000;max-width:calc(100vw - 8px);font:11px/1.35 ui-monospace,Menlo,Consolas,monospace;color:#b6ffd6;cursor:auto}" +
      "#nxdg button{font:inherit;color:inherit;background:rgba(0,8,4,.9);border:1px solid #2f8f5f;border-radius:4px;padding:5px 9px;cursor:pointer;min-height:30px}" +
      "#nxdg>button{display:block;margin:0 auto;white-space:nowrap}#nxdg .p{margin-top:4px;padding:8px;background:rgba(0,8,4,.96);border:1px solid #2f8f5f;border-radius:6px;width:min(720px,calc(100vw - 8px));box-sizing:border-box}" +
      "#nxdg pre{margin:0 0 8px;max-height:46vh;overflow:auto;white-space:pre-wrap;word-break:break-word;font:inherit;-webkit-user-select:text;user-select:text}#nxdg .r{display:flex;gap:6px;flex-wrap:wrap}#nxdg p{margin:8px 0 0;color:#8fd3b0}";
    document.head.appendChild(st); document.body.appendChild(el);
    const head = el.firstChild, pane = el.querySelector(".p"), pre = el.querySelector("pre");
    let msg = "";
    const line = () => { let n = 0, mx = 0; for (const h of D.hit) { n++; h[1] > mx && (mx = h[1]); } head.textContent = msg || "DIAG · tela " + D.fps + " · mapa " + D.mps + " por s · " + D.cur + " · travadas " + n + (n ? " (pior " + mx + " ms)" : "") + (pane.hidden ? " ▾" : " ▴"); pane.hidden || document.activeElement === pre || (pre.textContent = report()); };
    setInterval(line, 1000); line();
    el.addEventListener("click", async e => {
      const a = e.target.closest && e.target.closest("button"); if (!a) return;
      e.stopPropagation();
      const k = a.dataset.a;
      if (k === "t") { pane.hidden = !pane.hidden; line(); }
      else if (k === "x") { pane.hidden = true; line(); }
      else if (k === "b") { a.disabled = true; await bench(s => { msg = "DIAG · TESTANDO " + s + "…"; line(); }); msg = ""; a.disabled = false; pane.hidden = false; line(); }
      else if (k === "c") {
        const txt = report(); pre.textContent = txt; let ok = 0;
        try { await navigator.clipboard.writeText(txt); ok = 1; } catch (x) {}
        if (!ok) try { const r = document.createRange(); r.selectNodeContents(pre); const s = getSelection(); s.removeAllRanges(); s.addRange(r); ok = document.execCommand("copy") ? 1 : 0; } catch (x) {}
        a.textContent = ok ? "COPIADO ✓ (cole no chat)" : "SELECIONE O TEXTO ACIMA E COPIE"; setTimeout(() => { a.textContent = "COPIAR RELATÓRIO"; }, 4000);
      }
    }, true);
    // o site trata teclas e toques em vários lugares: o painel fica fora disso
    for (const t of ["pointerdown", "mousedown", "touchstart", "keydown", "wheel"]) el.addEventListener(t, e => e.stopPropagation());
  };
  document.readyState === "loading" ? addEventListener("DOMContentLoaded", ui) : ui();
})();

// THE STAGE IN 3D (27/12/2026, the owner's choice: "Quero o 1, Palco"). The set is a picture rendered in Blender (out/stage-lab), in the pixels of her own picture (732 x 1100, sole of the front
// foot at y = 1083), so it is hung from her: one place and one size for both, and her feet never slide. Her shadow is a piece of the floor of its own for every pose (the light met her shape there)
// and changes with her. Desktop only: on the phone she is not on the page, and the drawn background of before stays.
self.nxS3 = (() => {
  const D = document, de = D.documentElement, C = __CFG__, $ = s => D.querySelector(s), scene = $("#scene"), M = $("#mandy"), PL = $("#plinth");
  if (!scene || !M || !PL) return null;
  const BASE = 1235, HAND = 711, N = ["wave", "present", "count", "point", "arms_crossed", "finger_up", "invite", "idle"];
  let box = null, mov, set, ready = 0, dead = 0, going = 0, live = 0, pic = "present", vid = "", cur = "", last = "", zz = 1, mx = 0, my = 0;
  const P = {};

  function img(o, z) {
    const p = D.createElement("picture"); p.innerHTML = `<source type="image/avif" srcset="${o.av}"><img alt="" decoding="async" src="${o.webp}" style="left:${o.b[0]}px;top:${o.b[1]}px;width:${o.b[2]}px;height:${o.b[3]}px;z-index:${z}">`;
    const i = p.lastChild; if (z > 1) i.style.opacity = 0;
    set.appendChild(p);
    return i.decode().then(() => i, () => null);
  }
  function build() {
    box = D.createElement("div"); box.id = "nxs3"; box.innerHTML = '<div id="nxs3m"><div class="s"></div></div>'; scene.appendChild(box); mov = box.firstChild; set = mov.firstChild;
    going = 1;
    // the whole set and the shadow under her come in together
    Promise.all([img(C.w, 0), img(C.d, 1), patch(want())]).then(r => { if (!r[1]) { dead = 1; dispatchEvent(new Event("resize")); return; } ready = 1; swap(0); box.classList.add("on"); warm(); });
  }
  const patch = n => P[n] || (P[n] = img(C.p[n] || C.p.present, 2));
  const want = () => M.classList.contains("off") ? "present" : vid || pic;                                                  // turned off she is the dark figure of her first pose
  // the shadow of the pose on show: the new one appears over the old one, in the time her own picture takes to change
  function swap(s) {
    const n = want(); if (!live || !going || n === cur) return; cur = n;
    patch(n).then(i => {
      if (!i || cur !== n) return;
      set.querySelectorAll("img[data-on]").forEach(x => { x.style.zIndex = 2; });
      i.style.transition = `opacity ${ready ? s : 0}s linear`; i.style.zIndex = 3; i.offsetWidth; i.style.opacity = 1; i.dataset.on = 1;
      setTimeout(() => { cur === n && set.querySelectorAll("img[data-on]").forEach(x => { if (x !== i) { x.style.transition = "none"; x.style.opacity = 0; delete x.dataset.on; } }); }, s * 1e3 + 80);
    });
  }
  // the other shadows arrive when the page is quiet
  function warm() {
    try { if (navigator.connection && navigator.connection.saveData) return; } catch (e) {}
    const L = N.filter(n => !P[n]), go = () => { const n = L.shift(); n && live && patch(n).then(() => setTimeout(go, 250)); };
    setTimeout(() => (self.requestIdleCallback || setTimeout)(go), 4000);
  }

  // where each line of the menu ends: her hair and her sleeve stay clear of the words
  function rows() {
    const o = [];
    D.querySelectorAll("#hud .mi").forEach(b => {
      const w = D.createTreeWalker(b, NodeFilter.SHOW_TEXT); let t, r = 0, y0 = 1e9, y1 = 0;
      while (t = w.nextNode()) { if (!t.data.trim()) continue; const g = D.createRange(); g.selectNodeContents(t); const q = g.getBoundingClientRect(); if (q.width) { r = Math.max(r, q.right - 3); y0 = Math.min(y0, q.top); y1 = Math.max(y1, q.bottom); } }
      r && o.push([r, y0, y1]);
    });
    return o;
  }
  const left = (a, b) => { let m = 1e4; for (const [y, x] of C.l) if (y + 25 > a && y < b) m = Math.min(m, x); return m; };

  function fit(now) {
    const h = M.offsetHeight, desk = !dead && innerWidth > 860 && h > 120;                       // (the picture did not come: the drawn background of before)
    if (!desk) { live = 0; de.classList.remove("nxs3"); return false; }
    live = 1; de.classList.add("nxs3"); going || build();
    const lw = $("#hud").offsetWidth, foot = innerHeight - 14 - PL.offsetHeight + 6, l0 = M.offsetLeft, t0 = M.offsetTop, R = rows();
    // from the top of the place she always had to the edge of the stage, which rests on her panel
    const k0 = Math.max(.42 * h / 1100, (foot - t0) / (BASE - 4)), cx = l0 + .3323 * h - 8;
    const at = f => { const k = k0 * f, max = lw - 4 - HAND * k, t = foot - BASE * k; let need = -1e4; for (const [r, a, b] of R) { const m = left((a - t) / k, (b - t) / k); m < 1e4 && (need = Math.max(need, r + 5 - m * k)); } return { k, l: Math.min(max, Math.max(need, cx - 365.5 * k)), t, need }; };                                          // a little to the right when a line of the menu asks for it, never past the panel
    let g; for (let f = 1; f > .795; f -= .02) { g = at(f); if (g.l >= g.need) break; }
    if (g.l < g.need) { g = at(.9); g.l = Math.max(g.l, Math.min(g.need, cx - 365.5 * g.k + 24)); }                                                      // no room for both: the hand passes behind the panel, as before
    const key = [g.k.toFixed(4), g.l.toFixed(1), g.t.toFixed(1), h, l0, t0].join();
    if (key === last) return true;
    const jump = now || !last || last.split(",").slice(3).join() !== [h, l0, t0].join(); last = key;
    jump && de.classList.add("nxs3-now");
    const s = M.style, z = g.k * 1100 / h;                                                    // (her own scale keeps turning on the middle of her feet: the MANDY FILES opening counts on it)
    zz = z; nxS3P(mx, my); s.setProperty("--s3k", z.toFixed(5)); s.setProperty("--s3x", (g.l - l0 - M.offsetWidth / 2 * (1 - z)).toFixed(2) + "px"); s.setProperty("--s3y", (g.t - t0 - h * (1 - z)).toFixed(2) + "px");
    set.style.transform = `translate(${g.l.toFixed(2)}px,${g.t.toFixed(2)}px) scale(${g.k.toFixed(5)})`;
    if (jump) { M.offsetWidth; requestAnimationFrame(() => de.classList.remove("nxs3-now")); }
    swap(0);
    return true;
  }

  // which picture of her is on show
  const I = $("#mimg"), seen = () => { const m = /\/p(\d)[-.]/.exec(I.currentSrc || I.src); pic = m ? N[m[1] - 1] : "present"; vid || swap(.15); };
  if (I) { I.addEventListener("load", seen); seen(); }
  new MutationObserver(() => swap(.4)).observe(M, { attributes: true, attributeFilter: ["class"] });
  new MutationObserver(() => fit()).observe(de, { attributes: true, attributeFilter: ["lang"] });
  D.fonts && D.fonts.ready.then(() => live && fit());
  // the mouse moves her and the stage together
  // (her picture is drawn at her own scale, so what the mouse asks of her is that much smaller on the screen)
  self.nxS3P = (x, y) => { mx = x; my = y; mov && live && (mov.style.transform = `translate3d(${(x * zz).toFixed(2)}px,${(y * zz).toFixed(2)}px,0)`); };
  return { fit, vid(n, s) { vid = n; swap(s == null ? .35 : s); }, dbg: () => ({ live, ready, cur, pic, vid, last, on: set ? [...set.querySelectorAll("img")].map(i => [i.currentSrc.split("/").pop(), i.style.opacity, i.style.zIndex]) : [] }) };
})();

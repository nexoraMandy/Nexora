/*nx-in*/
// HOW THE PARTS OF THE PAGE COME IN (26/12/2026, idea 10 of the owner's choice): each part once, the first time it is seen, in under a second. The cards
// one after the other, the line of the price from left to right, the big numbers counting up. Whoever asked for less motion sees everything in place.
const NXIN = {seen: new Set(), io: null, on: 0};
function nxInCount(els, ms) {
  const L = [];
  for (const el of els) {
    const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT), T = []; while (w.nextNode()) w.currentNode.nodeValue.trim() && T.push(w.currentNode);
    const t = T.find(n => /\d/.test(n.nodeValue)), s = t && t.nodeValue, m = s && s.match(/\d[\d.,]*/g);
    if (!m || m.length !== 1 || /[/:#]/.test(s)) continue;                 // (dates, hours and lists of numbers stay as they are)
    const raw = m[0].replace(/[.,]$/, ""), dec = /[.,](\d{1,2})$/.exec(raw), n = dec ? dec[1].length : 0, sep = dec ? raw[raw.length - n - 1] : "", v = +raw.slice(0, n ? -n - 1 : undefined).replace(/[.,]/g, "") + (n ? +("0." + dec[1]) : 0), th = /(\d)([.,])\d{3}/.exec(n ? raw.slice(0, -n - 1) : raw);
    if (!(v > 0)) continue;
    const i = s.indexOf(raw), f = x => { let [a, b] = x.toFixed(n).split("."); th && (a = a.replace(/\B(?=(\d{3})+$)/g, th[2])); return s.slice(0, i) + a + (n ? sep + b : "") + s.slice(i + raw.length); };
    if (f(v) !== s) continue;
    L.push({t, s, v, f, was: t.nodeValue = f(0)});
  }
  if (!L.length) return;
  const t0 = performance.now(), go = now => {
    const k = Math.max(0, Math.min(1, (now - t0) / ms)), e = 1 - Math.pow(1 - k, 3); let live = 0;
    for (const o of L) { if (o.t.nodeValue !== o.was) continue; o.t.nodeValue = o.was = k < 1 ? o.f(o.v * e) : o.s; live = 1; }      // (a new number arrived meanwhile: it wins)
    k < 1 && live && requestAnimationFrame(go);
  };
  requestAnimationFrame(go);
  setTimeout(() => L.forEach(o => { if (o.t.nodeValue === o.was) o.t.nodeValue = o.s; }), ms + 400);       // the page went to the back halfway
}
function nxInShow(sec) {
  sec.classList.remove("nxin-w"); sec.classList.add("nxin");
  nxInCount(sec.querySelectorAll(".nxrd-k dd"), 650);
  setTimeout(() => sec.classList.remove("nxin"), 1500);
}
function nxInScan() {
  if (!NXIN.io) return;
  document.querySelectorAll("#secs > .sec:not([data-nxin])").forEach((s, i) => {
    const h = s.querySelector("h3"), key = ut.view + ":" + (h ? h.textContent : i);
    s.dataset.nxin = key;
    if (NXIN.seen.has(key)) return;
    // what waits to be seen is the list with the cards; what comes before it (the state of the live list, the case of the day) is there from the start,
    // so the foot of the first screen is never an empty box
    // (the list itself is drawn again at every quote: what is watched is the body of the part, which stays)
    const b = s.querySelector(".sb"); if (!b) return;
    b.nxSec = s; s.querySelector(".nxrd") && s.classList.add("nxin-c"); s.classList.add("nxin-w"); NXIN.io.observe(b);
  });
  nxInSide();
}
function nxInSide() {
  const s = X("#side"), key = "side:" + ut.view;
  if (!NXIN.on || !s || NXIN.seen.has(key)) return;
  NXIN.seen.add(key); s.classList.add("nxin"); nxInCount(s.querySelectorAll(".kv > :last-child"), 700);
  setTimeout(() => s.classList.remove("nxin"), 1300);
}
function nxInBoot() {
  if (j || typeof IntersectionObserver !== "function") return;
  NXIN.io = new IntersectionObserver(L => L.forEach(e => {
    if (!e.isIntersecting || document.documentElement.classList.contains("intro-on")) return;
    const s = e.target.nxSec, go = () => {
      const l = s.isConnected && s.classList.contains("nxin-c") && s.querySelector(".nxrd");
      if (l && l.getBoundingClientRect().top > innerHeight - 24) return;                    // the body came in, the cards did not yet
      removeEventListener("scroll", go); ro.disconnect();
      if (s.isConnected && s.classList.contains("nxin-w")) { NXIN.seen.add(s.dataset.nxin); nxInShow(s); }
    };
    // (a part out of the screen has no real height until it is drawn: after a jump to it the cards take their place without any scroll)
    const ro = new ResizeObserver(go);
    NXIN.io.unobserve(e.target); addEventListener("scroll", go, {passive: true}); ro.observe(e.target);
  }), {rootMargin: "0px 0px -24px 0px"});
  new MutationObserver(nxInScan).observe(X("#secs"), {childList: true});
  nxInScan();
  // after the opening: the panel by the map, the TVs one after the other
  const h = document.documentElement, go = () => { NXIN.on = 1; h.classList.add("nxin-go"); setTimeout(() => h.classList.remove("nxin-go"), 1700); nxInSide(); document.querySelectorAll("#secs > .nxin-w .sb").forEach(s => { NXIN.io.unobserve(s); NXIN.io.observe(s); }); };
  if (h.classList.contains("intro-on")) { const m = new MutationObserver(() => { if (!h.classList.contains("intro-on")) { m.disconnect(); setTimeout(go, 500); } }); m.observe(h, {attributes: true, attributeFilter: ["class"]}); } else go();
}

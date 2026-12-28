/*nx-px*/
// THE PRICE OF AN OPEN TOKEN (26/12/2026, idea 5 of the owner's choice): MAP | PRICE over the drawing. The line is what the token was worth hour by hour
// (api/chart.js: candles of its own pool, up to 30 days), the triangles are what the wallets of the map did in it: up and full = bought, down and hollow =
// sold. Only what is known goes on it: the first buy of each wallet and the sale that closed its position (its history), and every trade the live watch
// saw. It is what happened, never a signal, and the chart says so.
// 27/12/2026 ("opções para mostrar mais tempos do gráfico, 1 dia, 1 semana, 1 mês… all"): 1 DAY | 1 WEEK | 1 MONTH | ALL. The whole life is always read, and a
// period shows its slice of it at once until its own finer line comes. ENTERED AT, MAX PNL and NOW are always of the whole life, whatever is on the screen.
const NXPXR = 1, NXPXS = {d: 86400, w: 604800, m: 2592000, a: 0};
const NXPX = {on: 0, id: "", r: "a", el: null, seg: null, per: null, got: new Map(), wait: new Set(), bad: new Map(), M: [], P: null, q: 0, tip: null, go: 0};
function nxPxOn() { return NXPX.on && ut.view === "token" }
function nxPxShow(v) {
  NXPX.on = v ? 1 : 0;
  nxPxSync();
  typeof NXCV !== "undefined" && NXCV.on && (NXCV.dirty = 1, nxCvKick());
}
// called at every drawing of the page (R): the switch exists only with a token open
function nxPxSync() {
  const f = X("#g") && X("#g").parentElement, L = NXPX;
  if (!f) return;
  if (!L.el) {
    L.seg = document.createElement("div"); L.seg.id = "nxpxs"; L.seg.setAttribute("role", "group");
    L.el = document.createElement("div"); L.el.id = "nxpx";
    L.per = document.createElement("div"); L.per.id = "nxpxr"; L.per.setAttribute("role", "group");
    f.append(L.el, L.seg); NXPXR && f.append(L.per);
    L.per.addEventListener("click", e => { const b = e.target.closest("[data-pxr]"); if (!b || b.dataset.pxr === L.r) return; L.r = b.dataset.pxr; L.go = 1; L.tip = null; nxPxSync(); });
    L.seg.addEventListener("click", e => { const b = e.target.closest("[data-px]"); b && nxPxShow(b.dataset.px === "1"); });
    for (const k of ["pointerdown", "dblclick", "wheel", "click", "keydown"]) for (const b of [L.seg, L.per]) b.addEventListener(k, e => e.stopPropagation(), {passive: true});
    L.el.addEventListener("pointermove", nxPxHover); L.el.addEventListener("pointerdown", e => { e.stopPropagation(); nxPxHover(e); });
    L.el.addEventListener("pointerleave", () => nxPxHover(null)); L.el.addEventListener("dblclick", e => e.stopPropagation()); L.el.addEventListener("wheel", e => e.stopPropagation(), {passive: true});
    L.el.addEventListener("click", e => { if (e.target.closest("[data-again]")) { L.bad.clear(); nxPxLoad(); nxPxDraw(); } });
    typeof ResizeObserver === "function" && new ResizeObserver(() => nxPxOn() && nxPxLater()).observe(f);
  }
  const tok = ut.view === "token", on = nxPxOn();
  L.seg.hidden = !tok; L.el.hidden = !on; L.per.hidden = !on;
  f.classList.toggle("nxpx-on", !!on); f.classList.toggle("nxpx-r", !!on && !!NXPXR);
  if (!tok) return;
  const h = `<button type="button" data-px="0" aria-pressed="${!on}">${nxV3T("MAP", "MAPA")}</button><button type="button" data-px="1" aria-pressed="${!!on}">${nxV3T("PRICE", "PREÇO")}</button>`;
  L.seg.innerHTML !== h && (L.seg.innerHTML = h);
  if (!on) return;
  const w = [["d", nxV3T("1 DAY", "1 DIA")], ["w", nxV3T("1 WEEK", "1 SEMANA")], ["m", nxV3T("1 MONTH", "1 MÊS")], ["a", nxV3T("ALL", "TUDO")]].map(([k, s]) => `<button type="button" data-pxr="${k}" aria-pressed="${k === L.r}">${s}</button>`).join("");
  if (L.per.innerHTML !== w) { const had = L.per.contains(document.activeElement); L.per.innerHTML = w; L.per.setAttribute("aria-label", nxV3T("Period of the chart", "Período do gráfico")); had && L.per.querySelector("[aria-pressed=true]").focus({preventScroll: true}); }
  if (L.id !== ut.id) { L.id = ut.id; L.el.innerHTML = ""; L.tip = null; }
  nxPxLoad(); nxPxLater();
}
function nxPxLater() { cancelAnimationFrame(NXPX.q); NXPX.q = requestAnimationFrame(nxPxDraw); }
// a month hour by hour has more points than the screen: of each few neighbours the one that shapes the line most stays (largest triangle), the ends always
function nxPxThin(p, n) {
  if (p.length <= n || n < 3) return p;
  const out = [p[0]], k = (p.length - 2) / (n - 2); let a = p[0];
  for (let i = 0; i < n - 2; i++) {
    const s = Math.floor(i * k) + 1, e = Math.floor((i + 1) * k) + 1, nx = p.slice(e, Math.min(p.length, Math.floor((i + 2) * k) + 1)), m = nx.length ? nx : [p[p.length - 1]];
    const cx = m.reduce((q, c) => q + c[0], 0) / m.length, cy = m.reduce((q, c) => q + c[1], 0) / m.length; let b = p[s], big = -1;
    for (let j = s; j < e; j++) { const z = Math.abs((a[0] - cx) * (p[j][1] - a[1]) - (a[0] - p[j][0]) * (cy - a[1])); z > big && (big = z, b = p[j]); }
    out.push(b); a = b;
  }
  return out.concat([p[p.length - 1]]);
}
function nxPxLoad() {
  const L = NXPX, t = se[L.id], id = L.id;
  if (!t) return;
  nxPxAsk(t, id, "a");
  // the finer line of the period, only when the one of the whole life is coarser than it (or did not come)
  const A = L.got.get(id + "a"); L.r !== "a" && (A ? A.step > (L.r === "d" ? 900 : 3600) : L.bad.has(id + "a")) && nxPxAsk(t, id, L.r);
  // the trades of the wallets that are in it (one small file each, kept by the browser)
  if (L.asked === id) return;
  L.asked = id;
  const w = t.e.map(e => e.w).slice(0, 40);
  w.forEach(nxV3LoadPositions);
  Promise.allSettled(w.map(i => nxV3Pos.pending[i])).then(() => nxPxOn() && L.id === id && nxPxLater());
}
function nxPxAsk(t, id, r) {
  const L = NXPX, K = id + r, k = L.got.get(K), b = L.bad.get(K) || {};
  if (L.wait.has(K) || Date.now() - (b.ms || 0) < Math.min(60, 12 * (b.n || 0)) * 1000 || k && Date.now() - k.ms < 600000) return;
  L.wait.add(K);
  const here = () => nxPxOn() && L.id === id;
  fetch("/api/chart?t=" + t.full.toLowerCase() + (NXPXR ? "&r=" + r : ""), {headers: {Accept: "application/json"}}).then(r => r.ok ? r.json() : Promise.reject(Error(r.status)))
    .then(d => { if (!Array.isArray(d.o) || d.o.length < 2) throw Error("empty"); L.bad.delete(K); L.got.set(K, {o: d.o, step: d.step || 3600, ms: Date.now(), src: d.src}); r === "a" && here() && nxPxLoad(); })
    .catch(() => { if (k) return; const n = (b.n || 0) + 1; L.bad.set(K, {n, ms: Date.now()}); setTimeout(() => here() && nxPxLoad(), Math.min(60, 12 * n) * 1000 + 200); }).finally(() => { L.wait.delete(K); here() && nxPxLater(); });
}
// what the wallets did: [{w, buy, at, n, usd}]
function nxPxOps(t) {
  const out = [], has = (w, at) => out.some(o => o.w === w && Math.abs(o.at - at) < 90);
  for (const e of ((nxV3Act.data || {}).events || [])) { const w = e.token === t.full && nxV3WalletOf(e.wallet); w && out.push({w, buy: e.side === "buy", at: e.at, n: 1, usd: e.usd}); }
  for (const e of t.e) {
    const w = ae[e.w], r = w && (nxV3Pos.data[w.id] || []).find(r => r[1] === t.full);
    if (!r) continue;
    r[10] && !has(w, r[10]) && out.push({w, buy: true, at: r[10], n: r[3], usd: r[5], all: 1});
    r[14] && r[4] && r[11] && !has(w, r[11]) && out.push({w, buy: false, at: r[11], n: r[4], usd: r[6], all: 1});
  }
  return out.sort((a, b) => a.at - b.at);
}
// WHERE THE SITE SHOWED IT (the owner, 26/12/2026: "mostrar aonde o site deu o sinal e quanto de pnl máximo foi feito"): the first time the token entered
// the live list, as the server wrote it, and the most it was worth after that (while it was on the list, for one that left). The best moment is never told
// alone: beside it goes what it is worth now. pts = [[when, value], ...]; val(s) = the line at that moment. A token that was never on the list has none.
// The price of that moment is the one the server kept (S = tokens there are); before it kept one, the line of the chart tells. Without the candles (few, only the
// last 24 h) the numbers still come from the server, and only what falls inside the drawing is marked on it.
function nxPxSince(t, pts, val, S, few) {
  const k = t.kr || {in: t.kin, ip: t.kip, mp: t.kmp, ma: t.kma}, r = nxV3Rej(t), at = k.in || 0, out = r && r.list && r.k !== "obs" && r.at > at ? r.at : 0, last = pts[pts.length - 1], inside = at >= pts[0][0];
  if (!at || at >= last[0] || !inside && !(k.ip > 0)) return null;
  const v0 = k.ip > 0 ? k.ip * S : val(at), end = !out ? last[1] : out > pts[0][0] ? val(out) : 0;
  let top = pts.filter(c => c[0] > at && (!out || c[0] <= out)).reduce((a, c) => c[1] > a[1] ? c : a, [at, v0]);
  if (few && k.mp * S > top[1]) top = [k.ma, k.mp * S];
  return v0 > 0 && end > 0 ? {at, v0, out, top, max: (top[1] / v0 - 1) * 100, end: (end / v0 - 1) * 100} : null;
}
function nxPxAx(v) {
  const [d, u] = v >= 1e6 ? [1e6, nxV3T("M", " mi")] : v >= 1e3 ? [1e3, nxV3T("K", " mil")] : [1, ""], x = v / d;
  return nxV3T("$", "") + x.toLocaleString(nxV3T("en-US", "pt-BR"), {maximumFractionDigits: x < 10 && d > 1 ? 1 : 0}) + u;
}
const nxPxPct = c => (c >= 0 ? "+" : "−") + nxV3Num(Math.abs(c), Math.abs(c) >= 100 ? 0 : 1) + "%";
function nxPxTime(s, day) { return new Date(s * 1e3).toLocaleString(nxV3T("en-US", "pt-BR"), {...(day ? nxV3T(1, 0) ? {month: "short", day: "numeric"} : {day: "2-digit", month: "2-digit"} : {}), ...(day !== 1 ? {hour: "2-digit", minute: "2-digit", hour12: false} : {}), timeZone: nxV3Zone()[0]}); }
function nxPxDraw() {
  const L = NXPX, t = se[L.id], el = L.el;
  if (!nxPxOn() || !t || !el) return;
  const W = el.clientWidth, H = el.clientHeight, slim = W < 520, q = nxV3Quote(t) || {}, T1 = Date.now() / 1e3;
  if (W < 40 || H < 40) return;
  const px = Number.isFinite(q.priceUsd) ? q.priceUsd : +t.px, val = nxV3Value(t), S = px > 0 && val > 0 ? val / px : 0;
  // the line of the period: its own, or the slice of the whole life until it comes
  const A = L.got.get(L.id + "a"), len = NXPXS[L.r], cut = len ? T1 - len : 0;
  let K = L.got.get(L.id + L.r) || A, o = K && K.o, few = 0;
  if (o && cut) { const i = o.findIndex(c => c[0] + K.step >= cut); o = i < 0 ? o.slice(-1) : o.slice(Math.max(0, i - 1)); }
  if (!o) {
    if (L.wait.has(L.id + "a") || L.wait.has(L.id + L.r)) { el.innerHTML = `<p class="w"><i></i>${nxV3T("Reading the price…", "Lendo o preço…")}</p>`; return; }
    // no candles now: the five moments DEX Screener always tells
    o = px > 0 ? [[24, q.change24h ?? t.chg24], [6, q.change6h], [1, q.change1h], [.083, q.change5m]].filter(c => Number.isFinite(c[1]) && c[1] > -99.9 && (!t.born || T1 - t.born > c[0] * 3600)).map(c => [T1 - c[0] * 3600, px / (1 + c[1] / 100)]) : [];
    few = 1; K = {step: 0};
  }
  if (!S || !o.length) { el.innerHTML = `<p class="w">${nxV3T("The price history did not load now.", "O histórico de preço não carregou agora.")}<button type="button" data-again>${nxV3T("TRY AGAIN", "TENTAR DE NOVO")}</button></p>`; return; }
  let pts = o.map(c => [c[0] + K.step, c[1] * S]).filter(c => c[0] < T1); pts.push([T1, px * S]);
  // it starts exactly where the period starts: the point before it is brought to the edge
  if (cut && pts.length > 1 && pts[0][0] < cut) { const [p, n] = pts, k = Math.min(1, (cut - p[0]) / Math.max(1, n[0] - p[0])); pts[0] = [cut, p[1] + (n[1] - p[1]) * k]; }
  // everything read of this token, old to new: the numbers of its life come from here
  const life = few ? pts : ["a", "m", "w", "d"].flatMap(r => { const k = L.got.get(L.id + r); return k ? k.o.map(c => [c[0] + k.step, c[1] * S]) : []; }).filter(c => c[0] < T1).sort((a, b) => a[0] - b[0]).concat([[T1, px * S]]);
  const was = s => { let i = 1; while (i < life.length - 1 && life[i][0] < s) i++; const a = life[i - 1] || life[0], b = life[i] || a, k = Math.max(0, Math.min(1, (s - a[0]) / Math.max(1, b[0] - a[0]))); return a[1] + (b[1] - a[1]) * k; };
  const G0 = nxPxSince(t, life, was, S, few), t0 = pts[0][0], v = pts.map(p => p[1]).concat(G0 && G0.at >= t0 ? G0.v0 : []), mn = Math.min(...v), mx = Math.max(...v), log = mx / mn > 7, f = x => log ? Math.log(x) : x, lo = log ? f(mn) - .12 : mn - (mx - mn) * .1 - mx * .01, hi = log ? f(mx) + .2 : mx + (mx - mn) * .12 + mx * .01;
  const per = !!NXPXR, low = L.low || (per && slim ? 122 : slim ? 92 : W < 720 ? 76 : 56);
  const ax = slim ? nxV3T(46, 58) : nxV3T(58, 64), L0 = ax, R0 = W - (slim ? 12 : 22), Y0 = (slim ? 150 : 146) + (G0 && G0.at >= t0 ? 20 : 0), Y1 = H - low, xx = s => L0 + (s - t0) / Math.max(1, T1 - t0) * (R0 - L0), yy = a => Y1 - (f(a) - lo) / (hi - lo || 1) * (Y1 - Y0);
  const P = nxPxThin(pts.map(p => [xx(p[0]), yy(p[1]), p[0], p[1]]), Math.round((R0 - L0) / 2.4)), n1 = z => +z.toFixed(1);
  const at = s => { let i = 1; while (i < P.length - 1 && P[i][2] < s) i++; const a = P[i - 1], b = P[i], k = Math.max(0, Math.min(1, (s - a[2]) / Math.max(1, b[2] - a[2]))); return [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[3] + (b[3] - a[3]) * k]; };
  // horizontal lines at round values, the days (or the hours) below
  let G = [];
  if (log) { for (let e = Math.floor(Math.log10(mn)); e <= Math.log10(mx) + 1; e++) for (const m of mx / mn > 60 ? [1] : [1, 3]) G.push(m * 10 ** e); } else { const st = (mx - mn) / 3 || mx, p = 10 ** Math.floor(Math.log10(st)), s = [1, 2, 2.5, 5, 10].map(m => m * p).find(m => m >= st); for (let g = Math.ceil(mn / s) * s; g <= mx * 1.1; g += s) G.push(g); }
  G = G.filter(g => yy(g) < Y1 - 6 && yy(g) > Y0 - 8);
  const Z = nxV3Zone()[2], span = T1 - t0, dy = span > 2.2 * 86400, su = dy ? 86400 : span > 14 * 3600 ? 6 * 3600 : span > 5 * 3600 ? 2 * 3600 : 3600, D = [];
  for (let s = Math.ceil((t0 - Z) / su) * su + Z; s < T1; s += su) { const x = xx(s); x > L0 + 14 && x < R0 - 16 && (!D.length || x - D[D.length - 1][0] > (slim ? 52 : 64)) && D.push([x, s]); }
  const line = "M" + P.map(p => n1(p[0]) + "," + n1(p[1])).join("L"), last = P[P.length - 1];
  // the triangles: buys under the line, sales over it; when two fall in the same place the next one goes further away
  const put = [], z = slim ? 5.2 : 6; let old = 0;
  L.M = [];
  for (const op of nxPxOps(t)) {
    if (op.at < t0 - 1800) { old++; continue; }
    const a = at(op.at), x = Math.max(L0 + 2, Math.min(R0, a[0])); let y = a[1] + (op.buy ? 15 : -15);
    for (let i = 0; i < 16 && put.some(p => Math.abs(p[0] - x) < 2 * z && Math.abs(p[1] - y) < 2 * z - 1); i++) y += op.buy ? 2 * z : -2 * z;
    y = Math.max(Y0 - 26, Math.min(Y1 - 4, y)); put.push([x, y]); L.M.push({...op, x, y, v: a[2]});
  }
  // the moment it entered the list, and the best one after that
  const g0 = G0 && [xx(G0.at), yy(G0.v0)], g1 = G0 && at(G0.top[0]), gx = G0 && G0.out > t0 ? at(G0.out)[0] : 0; L.S = [];
  let since = "", cells = "";
  if (G0) {
    const right = g0[0] < (L0 + R0) / 2, seen = G0.at >= t0, up = G0.max >= .05, near = (x, y) => L.M.some(m => Math.abs(m.x - x) < 26 && Math.abs(m.y - y) < 11), lab = nxPxPct(G0.max), lx = G0.top[0] < t0 ? -99 : Math.max(L0 + 26, Math.min(R0 - 24, g1[0]));
    let ly = g1[1] - 15; for (let i = 0; i < 4 && near(lx, ly - 4); i++) ly -= 12;
    if (!seen) g0[0] = -999;
    if (G0.top[0] < t0) g1[0] = -99;
    // the standard mark (the owner, 28/12/2026: "marcar ali no 5.4 mil, às 16h46, falando que ele foi encontrado"): a line down to the moment, a line
    // across to the value, the value on the scale and, at the top, the words, the value and the time
    since = seen ? `<path class="in" d="M${n1(g0[0])},${Y0 - 34}V${n1(Y1)}M${L0},${n1(g0[1])}H${n1(g0[0])}"/><text class="in ax" x="${L0 - 8}" y="${n1(g0[1] + 4)}" text-anchor="end">${nxPxAx(G0.v0)}</text>
      <text class="in" x="${n1(g0[0] + (right ? 8 : -8))}" y="${Y0 - 25}" text-anchor="${right ? "start" : "end"}">${nxV3T("FOUND HERE", "ACHADO AQUI")} · ${nxV3Usd(G0.v0)}</text><text class="in sm" x="${n1(g0[0] + (right ? 8 : -8))}" y="${Y0 - 10}" text-anchor="${right ? "start" : "end"}">${_(nxV3When(G0.at))}${slim ? "" : " " + nxV3Zone()[1]}</text>` : "";
    since += `${gx ? `<path class="out" d="M${n1(gx)},${Y0 - 4}V${n1(Y1)}"/>` : ""}${up ? `<circle class="tp" cx="${n1(g1[0])}" cy="${n1(g1[1])}" r="5.5"/><text class="tp" x="${n1(lx)}" y="${n1(ly)}" text-anchor="middle">${lab}</text>` : ""}<circle class="in" cx="${n1(g0[0])}" cy="${n1(g0[1])}" r="5.5"/>`;
    L.S = [{x: g0[0], y: g0[1], b: nxV3T("The site found it here", "O site achou ele aqui"), s: nxV3Usd(G0.v0), at: G0.at}];
    up && L.S.push({x: g1[0], y: g1[1], b: nxV3T("Highest since then", "O mais alto desde então"), s: nxV3Usd(G0.top[1]) + " · " + lab, at: G0.top[0]});
    const cell = (k, v, c) => `<div><dt>${k}</dt><dd${c ? ` class="${c}"` : ""}>${v}</dd></div>`, sign = c => c >= .05 ? "up" : c <= -.05 ? "dn" : "";
    cells = `<dl class="i" title="${_(nxV3T("The most it was worth after the site found it, against what it was worth at that moment. Few people sell at the very top.", "O máximo que ele valeu depois de o site achar, contra o que valia naquele momento. Pouca gente vende bem no topo."))}">${cell(nxV3T("FOUND AT", "ACHADO COM"), nxV3Usd(G0.v0), "au")}${cell(nxV3T("MAX PNL", "PNL MÁXIMO"), lab, sign(G0.max))}${cell(G0.out ? nxV3T("WHEN IT LEFT", "QUANDO SAIU") : nxV3T("NOW", "AGORA"), nxPxPct(G0.end), sign(G0.end))}</dl>`;
  }
  const tri = m => m.buy ? `M${n1(m.x)},${n1(m.y - z)}l${z},${n1(1.8 * z)}h${-2 * z}z` : `M${n1(m.x)},${n1(m.y + z)}l${z},${n1(-1.8 * z)}h${-2 * z}z`, nb = L.M.filter(m => m.buy).length, ns = L.M.length - nb;
  L.P = {P, L0, R0, Y0, Y1, at, W, H};
  if (per) { const s = L.per.style; L.per.className = slim ? "slim" : W < 620 ? "mid" : ""; s.top = slim ? L.el.offsetTop + Y1 + 34 + "px" : ""; L.per.classList.toggle("wait", !few && L.wait.has(L.id + L.r)); }
  // the change of the period on the screen; the day is the one of the quote
  const young = cut && t.born && t.born > cut + 1800, late = !few && !cut && t.born && t0 - t.born > 2 * 86400, wk = L.r === "w" || L.r === "m";
  const c24 = wk && !few ? (px * S / pts[0][1] - 1) * 100 : Number.isFinite(q.change24h) ? q.change24h : t.chg24, in24 = !wk || few ? "24h" : young ? nxV3T("since the launch", "desde o lançamento") : L.r === "w" ? nxV3T("in 1 week", "em 1 semana") : nxV3T("in 1 month", "em 1 mês");
  const days = Math.max(1, Math.round(span / 86400));
  const top = pts.reduce((a, b) => b[1] > a[1] ? b : a);
  el.innerHTML = `<div class="h"><strong>${nxV3Usd(px * S)}</strong><span>${nxV3T("value now", "valor agora")}${Number.isFinite(c24) ? ` · <b class="${c24 >= 0 ? "up" : "dn"}">${c24 >= 0 ? "+" : "−"}${nxV3Num(Math.abs(c24), Math.abs(c24) >= 1000 ? 0 : 1)}%</b> ${in24}` : ""}${W < 340 || slim && wk ? "" : nxV3VolLevel(t) === 0 ? ` · ${nxV3T("no volume", "sem volume")}` : Number.isFinite(t.vol24) ? ` · ${nxV3T("volume", "volume")} ${nxV3Usd(t.vol24)}` : ""}${few || slim || wk && W < 620 ? "" : ` · ${nxV3T("highest", "máximo")} ${nxV3Usd(top[1])}`}</span></div>${cells}
    <svg${L.go ? ' class="go"' : ""} width="${W}" height="${H}" role="img" aria-label="${_(nxV3T(`Value of ${t.sym} in the last ${days} days: ${nxV3Usd(pts[0][1])} at the start, ${nxV3Usd(top[1])} at the highest, ${nxV3Usd(px * S)} now. ${nb} buys and ${ns} sales of wallets of the map.${G0 ? ` The site found it at ${nxV3Usd(G0.v0)}; the most it gained after that was ${nxPxPct(G0.max)}, and ${G0.out ? "it left at" : "now it is at"} ${nxPxPct(G0.end)}.` : ""}`, `Valor de ${t.sym} nos últimos ${days} dias: ${nxV3Usd(pts[0][1])} no começo, ${nxV3Usd(top[1])} no máximo, ${nxV3Usd(px * S)} agora. ${nb} compras e ${ns} vendas de carteiras do mapa.${G0 ? ` O site achou ele com ${nxV3Usd(G0.v0)}; o máximo que ganhou depois disso foi ${nxPxPct(G0.max)}, e ${G0.out ? "saiu com" : "agora está com"} ${nxPxPct(G0.end)}.` : ""}`))}"><defs><linearGradient id="nxpxg" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#6f8dff" stop-opacity=".4"/><stop offset="1" stop-color="#6f8dff" stop-opacity=".02"/></linearGradient></defs>
      ${G.map(g => `<path class="g" d="M${L0},${n1(yy(g))}H${n1(R0)}"/>${G0 && G0.at >= t0 && Math.abs(yy(g) - yy(G0.v0)) < 13 ? "" : `<text x="${L0 - 8}" y="${n1(yy(g) + 4)}" text-anchor="end">${nxPxAx(g)}</text>`}`).join("")}
      ${D.map(d => `<text x="${n1(d[0])}" y="${n1(Y1 + 21)}" text-anchor="middle">${_(nxPxTime(d[1], dy ? 1 : 0))}</text>`).join("")}${dy || slim ? "" : `<text x="${L0 - 8}" y="${n1(Y1 + 21)}" text-anchor="end">${nxV3T("UTC", "BRT")}</text>`}
      <path d="${line}L${n1(last[0])},${n1(Y1)}L${n1(P[0][0])},${n1(Y1)}Z" fill="url(#nxpxg)"/><path class="l" pathLength="1" d="${line}"/><circle class="n" cx="${n1(last[0])}" cy="${n1(last[1])}" r="4.5"/>${since}
      <path class="x" d=""/>${L.M.map(m => `<path class="${m.buy ? "b" : "s"}" data-open="w:${m.w.id}" d="${tri(m)}"/>`).join("")}</svg>
    <div class="k"><span><svg viewBox="0 0 12 12"><path class="b" d="M6,1l5,9H1z"/></svg>${W < 330 ? nxV3T("bought", "compraram") : slim ? nxV3T("wallets bought", "carteiras compraram") : nxV3T("map wallet bought", "carteira do mapa comprou")} · ${nb}</span><span><svg viewBox="0 0 12 12"><path class="s" d="M6,11l5,-9H1z"/></svg>${nxV3T("sold", slim ? "venderam" : "vendeu")} · ${ns}</span><em>${few ? nxV3T("Hour by hour is not available now: only the change of the last 24 h.", "O hora a hora não está disponível agora: só a variação das últimas 24 h.") : nxPxNote(t, {log, old, young, late, slim, t0, cut})}</em></div><div class="t" hidden></div>`;
  L.tip = el.querySelector(".t");
  // the room under the drawing is the one its words take (one line or two): measured once, and drawn again only when it was another
  const need = Math.ceil(el.querySelector(".k").offsetHeight) + (per && slim ? 88 : 34);
  if (Math.abs(need - low) > 2 && !L.twice) { L.low = need; L.twice = 1; nxPxDraw(); L.twice = 0; }
  L.go = 0;
}
// under the chart, in a few words: why the line starts where it starts, and that it is not a signal
function nxPxNote(t, o) {
  const d = Math.max(1, Math.round((Date.now() / 1e3 - (t.born || 0)) / 86400)), n = o.old;
  const a = o.young ? nxV3T(`The token is ${d} ${d === 1 ? "day" : "days"} old: the line starts at its launch. `, `O token tem ${d} ${d === 1 ? "dia" : "dias"}: a linha começa no lançamento. `)
    : o.late ? nxV3T(`The line starts on ${nxPxTime(o.t0, 1)}, the oldest price there is to read. `, `A linha começa em ${nxPxTime(o.t0, 1)}, o preço mais antigo que dá para ler. `) : "";
  if (o.slim) return o.young ? nxV3T(`Launched ${d} ${d === 1 ? "day" : "days"} ago. Not a signal.`, `Lançado há ${d} ${d === 1 ? "dia" : "dias"}. Não é sinal.`) : o.late ? nxV3T(`Oldest price to read: ${nxPxTime(o.t0, 1)}. Not a signal.`, `Preço mais antigo: ${nxPxTime(o.t0, 1)}. Não é sinal.`) : nxV3T("Map wallets. Not a signal.", "Carteiras do mapa. Não é sinal.");
  if (a) return a + nxV3T("Not a signal.", "Não é sinal.");
  return nxV3T(`${o.log ? "Log scale. " : ""}${n ? `${n} older ${n === 1 ? "trade is" : "trades are"} not on it. ` : ""}What they did, not a signal.`, `${o.log ? "Escala logarítmica. " : ""}${n ? `${n} ${n === 1 ? "operação mais antiga fica" : "operações mais antigas ficam"} fora. ` : ""}O que elas fizeram, não é sinal.`);
}
function nxPxHover(e) {
  const L = NXPX, G = L.P, tip = L.tip, x0 = L.el.querySelector(".x");
  if (!G || !tip || !tip.isConnected || !x0) return;
  if (!e) { tip.hidden = true; x0.setAttribute("d", ""); return; }
  const r = L.el.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top;
  let m = null, g = null, best = e.pointerType === "touch" ? 24 : 15;
  for (const o of L.M) { const d = Math.hypot(o.x - x, o.y - y); d < best && (best = d, m = o); }
  for (const o of L.S || []) { const d = Math.hypot(o.x - x, o.y - y); d < best && (best = d, g = o); }
  if (g) m = null;
  if (!m && !g && (y < G.Y0 - 30 || y > G.Y1 + 30)) { tip.hidden = true; x0.setAttribute("d", ""); return; }
  let tx, ty;
  if (g) { tip.innerHTML = `<b>${g.b}</b><span>${g.s}</span><small>${_(nxPxTime(g.at, 2))} ${nxV3Zone()[1]}</small>`; x0.setAttribute("d", ""); tx = g.x; ty = g.y; }
  else if (m) {
    const w = m.w, all = m.all && m.n > 1;
    tip.innerHTML = `<b>#${w.rank} · ${_(w.a)}</b><span>${m.buy ? nxV3T(all ? `first buy, of ${m.n}` : "bought", all ? `primeira compra, de ${m.n}` : "comprou") : nxV3T(all ? `last sale, of ${m.n}` : "sold", all ? `última venda, de ${m.n}` : "vendeu")}${Number.isFinite(m.usd) ? ` · ${nxV3Usd(m.usd)}${all ? nxV3T(" in all", " no total") : ""}` : ""}</span><small>${_(nxPxTime(m.at, 2))} ${nxV3Zone()[1]}</small>`;
    x0.setAttribute("d", ""); tx = m.x; ty = m.y;
  } else {
    const X1 = Math.max(G.L0, Math.min(G.R0, x)), P = G.P; let i = 0;
    for (let k = 1; k < P.length; k++) Math.abs(P[k][0] - X1) < Math.abs(P[i][0] - X1) && (i = k);
    tip.innerHTML = `<b>${nxV3Usd(P[i][3])}</b><small>${_(nxPxTime(P[i][2], 2))} ${nxV3Zone()[1]}</small>`;
    x0.setAttribute("d", `M${P[i][0].toFixed(1)},${G.Y0 - 14}V${G.Y1}`); tx = P[i][0]; ty = P[i][1];
  }
  tip.hidden = false;
  const w = tip.offsetWidth, h = tip.offsetHeight;
  tip.style.transform = `translate(${Math.round(Math.max(6, Math.min(G.W - w - 6, tx - w / 2)))}px,${Math.round(ty - h - 16 < 6 ? ty + 18 : ty - h - 16)}px)`;
}
function nxPxDbg() { return {on: !!nxPxOn(), id: NXPX.id, r: NXPX.r, src: (NXPX.got.get(NXPX.id + NXPX.r) || {}).src || "", n: ((NXPX.P || {}).P || []).length, from: (((NXPX.P || {}).P || [[]])[0] || [])[2], marks: NXPX.M.map(m => [m.w.rank, m.buy ? "b" : "s", Math.round(m.x), Math.round(m.y)]), bad: NXPX.bad.size, since: (NXPX.S || []).map(o => [o.s, Math.round(o.x), Math.round(o.y)])}; }

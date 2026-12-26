/*nx-px*/
// THE PRICE OF AN OPEN TOKEN (26/12/2026, idea 5 of the owner's choice): MAP | PRICE over the drawing. The line is what the token was worth hour by hour
// (api/chart.js: candles of its own pool, up to 30 days), the triangles are what the wallets of the map did in it: up and full = bought, down and hollow =
// sold. Only what is known goes on it: the first buy of each wallet and the sale that closed its position (its history), and every trade the live watch
// saw. It is what happened, never a signal, and the chart says so.
const NXPX = {on: 0, id: "", el: null, seg: null, got: new Map(), wait: new Set(), bad: new Map(), M: [], P: null, q: 0, tip: null};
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
    f.append(L.el, L.seg);
    L.seg.addEventListener("click", e => { const b = e.target.closest("[data-px]"); b && nxPxShow(b.dataset.px === "1"); });
    for (const k of ["pointerdown", "dblclick", "wheel", "click", "keydown"]) L.seg.addEventListener(k, e => e.stopPropagation(), {passive: true});
    L.el.addEventListener("pointermove", nxPxHover); L.el.addEventListener("pointerdown", e => { e.stopPropagation(); nxPxHover(e); });
    L.el.addEventListener("pointerleave", () => nxPxHover(null)); L.el.addEventListener("dblclick", e => e.stopPropagation()); L.el.addEventListener("wheel", e => e.stopPropagation(), {passive: true});
    L.el.addEventListener("click", e => { if (e.target.closest("[data-again]")) { L.bad.delete(L.id); nxPxLoad(); nxPxDraw(); } });
    typeof ResizeObserver === "function" && new ResizeObserver(() => nxPxOn() && nxPxLater()).observe(f);
  }
  const tok = ut.view === "token", on = nxPxOn();
  L.seg.hidden = !tok; L.el.hidden = !on;
  f.classList.toggle("nxpx-on", !!on);
  if (!tok) return;
  const h = `<button type="button" data-px="0" aria-pressed="${!on}">${nxV3T("MAP", "MAPA")}</button><button type="button" data-px="1" aria-pressed="${!!on}">${nxV3T("PRICE", "PREÇO")}</button>`;
  L.seg.innerHTML !== h && (L.seg.innerHTML = h);
  if (!on) return;
  if (L.id !== ut.id) { L.id = ut.id; L.el.innerHTML = ""; L.tip = null; }
  nxPxLoad(); nxPxLater();
}
function nxPxLater() { cancelAnimationFrame(NXPX.q); NXPX.q = requestAnimationFrame(nxPxDraw); }
function nxPxLoad() {
  const L = NXPX, t = se[L.id], id = L.id, k = L.got.get(id);
  if (!t || L.wait.has(id) || Date.now() - ((L.bad.get(id) || {}).ms || 0) < Math.min(60, 12 * ((L.bad.get(id) || {}).n || 0)) * 1000 || k && Date.now() - k.ms < 600000) return;
  L.wait.add(id);
  const again = () => { L.wait.delete(id); nxPxOn() && L.id === id && nxPxLater(); };
  fetch("/api/chart?t=" + t.full.toLowerCase(), {headers: {Accept: "application/json"}}).then(r => r.ok ? r.json() : Promise.reject(Error(r.status)))
    .then(d => { if (!Array.isArray(d.o) || d.o.length < 2) throw Error("empty"); L.bad.delete(id); L.got.set(id, {o: d.o, step: d.step || 3600, ms: Date.now()}); })
    .catch(() => { if (k) return; const n = ((L.bad.get(id) || {}).n || 0) + 1; L.bad.set(id, {n, ms: Date.now()}); setTimeout(() => nxPxOn() && L.id === id && nxPxLoad(), Math.min(60, 12 * n) * 1000 + 200); }).finally(again);
  // the trades of the wallets that are in it (one small file each, kept by the browser)
  const w = t.e.map(e => e.w).slice(0, 40);
  w.forEach(nxV3LoadPositions);
  Promise.allSettled(w.map(i => nxV3Pos.pending[i])).then(() => nxPxOn() && L.id === id && nxPxLater());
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
function nxPxTime(s, day) { return new Date(s * 1e3).toLocaleString(nxV3T("en-US", "pt-BR"), {...(day ? nxV3T(1, 0) ? {month: "short", day: "numeric"} : {day: "2-digit", month: "2-digit"} : {}), ...(day !== 1 ? {hour: "2-digit", minute: "2-digit", hour12: false} : {}), timeZone: "UTC"}); }
function nxPxDraw() {
  const L = NXPX, t = se[L.id], el = L.el;
  if (!nxPxOn() || !t || !el) return;
  const W = el.clientWidth, H = el.clientHeight, slim = W < 520, q = nxV3Quote(t) || {}, T1 = Date.now() / 1e3;
  if (W < 40 || H < 40) return;
  const px = Number.isFinite(q.priceUsd) ? q.priceUsd : +t.px, val = nxV3Value(t), S = px > 0 && val > 0 ? val / px : 0;
  let K = L.got.get(L.id), o = K && K.o, few = 0;
  if (!o) {
    if (L.wait.has(L.id)) { el.innerHTML = `<p class="w"><i></i>${nxV3T("Reading the price…", "Lendo o preço…")}</p>`; return; }
    // no candles now: the five moments DEX Screener always tells
    o = px > 0 ? [[24, q.change24h ?? t.chg24], [6, q.change6h], [1, q.change1h], [.083, q.change5m]].filter(c => Number.isFinite(c[1]) && c[1] > -99.9 && (!t.born || T1 - t.born > c[0] * 3600)).map(c => [T1 - c[0] * 3600, px / (1 + c[1] / 100)]) : [];
    few = 1; K = {step: 0};
  }
  if (!S || !o.length) { el.innerHTML = `<p class="w">${nxV3T("The price history did not load now.", "O histórico de preço não carregou agora.")}<button type="button" data-again>${nxV3T("TRY AGAIN", "TENTAR DE NOVO")}</button></p>`; return; }
  const pts = o.map(c => [c[0] + K.step, c[1] * S]).filter(c => c[0] < T1); pts.push([T1, px * S]);
  const t0 = pts[0][0], v = pts.map(p => p[1]), mn = Math.min(...v), mx = Math.max(...v), log = mx / mn > 7, f = x => log ? Math.log(x) : x, lo = log ? f(mn) - .12 : mn - (mx - mn) * .1 - mx * .01, hi = log ? f(mx) + .2 : mx + (mx - mn) * .12 + mx * .01;
  const ax = slim ? nxV3T(46, 58) : nxV3T(58, 64), L0 = ax, R0 = W - (slim ? 12 : 22), Y0 = slim ? 150 : 146, Y1 = H - (slim ? 92 : W < 720 ? 76 : 56), xx = s => L0 + (s - t0) / Math.max(1, T1 - t0) * (R0 - L0), yy = a => Y1 - (f(a) - lo) / (hi - lo || 1) * (Y1 - Y0);
  const P = pts.map(p => [xx(p[0]), yy(p[1]), p[0], p[1]]), n1 = z => +z.toFixed(1);
  const at = s => { let i = 1; while (i < P.length - 1 && P[i][2] < s) i++; const a = P[i - 1], b = P[i], k = Math.max(0, Math.min(1, (s - a[2]) / Math.max(1, b[2] - a[2]))); return [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[3] + (b[3] - a[3]) * k]; };
  // horizontal lines at round values, the days (or the hours) below
  let G = [];
  if (log) { for (let e = Math.floor(Math.log10(mn)); e <= Math.log10(mx) + 1; e++) for (const m of mx / mn > 60 ? [1] : [1, 3]) G.push(m * 10 ** e); } else { const st = (mx - mn) / 3 || mx, p = 10 ** Math.floor(Math.log10(st)), s = [1, 2, 2.5, 5, 10].map(m => m * p).find(m => m >= st); for (let g = Math.ceil(mn / s) * s; g <= mx * 1.1; g += s) G.push(g); }
  G = G.filter(g => yy(g) < Y1 - 6 && yy(g) > Y0 - 8);
  const span = T1 - t0, dy = span > 2.2 * 86400, su = dy ? 86400 : span > 14 * 3600 ? 6 * 3600 : span > 5 * 3600 ? 2 * 3600 : 3600, D = [];
  for (let s = Math.ceil(t0 / su) * su; s < T1; s += su) { const x = xx(s); x > L0 + 14 && x < R0 - 16 && (!D.length || x - D[D.length - 1][0] > (slim ? 52 : 64)) && D.push([x, s]); }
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
  const G0 = nxPxSince(t, pts, s => at(s)[2], S, few), g0 = G0 && at(G0.at), g1 = G0 && at(G0.top[0]), gx = G0 && G0.out ? at(G0.out)[0] : 0; L.S = [];
  let since = "", cells = "";
  if (G0) {
    const right = g0[0] < (L0 + R0) / 2, up = G0.max >= .05, near = (x, y) => L.M.some(m => Math.abs(m.x - x) < 26 && Math.abs(m.y - y) < 11), lab = nxPxPct(G0.max), lx = G0.top[0] < t0 ? -99 : Math.max(L0 + 26, Math.min(R0 - 24, g1[0]));
    let ly = g1[1] - 15; for (let i = 0; i < 4 && near(lx, ly - 4); i++) ly -= 12;
    if (G0.at < t0) g0[0] = -99;
    if (G0.top[0] < t0) g1[0] = -99;
    since = `<path class="in" d="M${n1(g0[0])},${Y0 - 20}V${n1(Y1)}"/><text class="in" x="${n1(g0[0] + (right ? 8 : -8))}" y="${Y0 - 12}" text-anchor="${right ? "start" : "end"}">${nxV3T("ENTERED THE LIST", "ENTROU NA LISTA")}</text>
      ${gx ? `<path class="out" d="M${n1(gx)},${Y0 - 4}V${n1(Y1)}"/>` : ""}${up ? `<circle class="tp" cx="${n1(g1[0])}" cy="${n1(g1[1])}" r="5.5"/><text class="tp" x="${n1(lx)}" y="${n1(ly)}" text-anchor="middle">${lab}</text>` : ""}<circle class="in" cx="${n1(g0[0])}" cy="${n1(g0[1])}" r="5.5"/>`;
    L.S = [{x: g0[0], y: g0[1], b: nxV3T("Entered the list", "Entrou na lista"), s: nxV3Usd(G0.v0), at: G0.at}];
    up && L.S.push({x: g1[0], y: g1[1], b: nxV3T("Highest after it entered", "O mais alto depois de entrar"), s: nxV3Usd(G0.top[1]) + " · " + lab, at: G0.top[0]});
    const cell = (k, v, c) => `<div><dt>${k}</dt><dd${c ? ` class="${c}"` : ""}>${v}</dd></div>`, sign = c => c >= .05 ? "up" : c <= -.05 ? "dn" : "";
    cells = `<dl class="i" title="${_(nxV3T("The most it was worth after it entered the list, against what it was worth at that moment. Few people sell at the very top.", "O máximo que ele valeu depois de entrar na lista, contra o que valia naquele momento. Pouca gente vende bem no topo."))}">${cell(nxV3T("ENTERED AT", "ENTROU COM"), nxV3Usd(G0.v0))}${cell(nxV3T("MAX PNL", "PNL MÁXIMO"), lab, sign(G0.max))}${cell(G0.out ? nxV3T("WHEN IT LEFT", "QUANDO SAIU") : nxV3T("NOW", "AGORA"), nxPxPct(G0.end), sign(G0.end))}</dl>`;
  }
  const tri = m => m.buy ? `M${n1(m.x)},${n1(m.y - z)}l${z},${n1(1.8 * z)}h${-2 * z}z` : `M${n1(m.x)},${n1(m.y + z)}l${z},${n1(-1.8 * z)}h${-2 * z}z`, nb = L.M.filter(m => m.buy).length, ns = L.M.length - nb;
  L.P = {P, L0, R0, Y0, Y1, at, W, H};
  const c24 = Number.isFinite(q.change24h) ? q.change24h : t.chg24, days = Math.max(1, Math.round(span / 86400));
  const top = pts.reduce((a, b) => b[1] > a[1] ? b : a);
  el.innerHTML = `<div class="h"><strong>${nxV3Usd(px * S)}</strong><span>${nxV3T("value now", "valor agora")}${Number.isFinite(c24) ? ` · <b class="${c24 >= 0 ? "up" : "dn"}">${c24 >= 0 ? "+" : "−"}${nxV3Num(Math.abs(c24), 1)}%</b> 24h` : ""}${W < 340 ? "" : nxV3VolLevel(t) === 0 ? ` · ${nxV3T("no volume", "sem volume")}` : Number.isFinite(t.vol24) ? ` · ${nxV3T("volume", "volume")} ${nxV3Usd(t.vol24)}` : ""}${few || slim ? "" : ` · ${nxV3T("highest", "máximo")} ${nxV3Usd(top[1])}`}</span></div>${cells}
    <svg width="${W}" height="${H}" role="img" aria-label="${_(nxV3T(`Value of ${t.sym} in the last ${days} days: ${nxV3Usd(pts[0][1])} at the start, ${nxV3Usd(top[1])} at the highest, ${nxV3Usd(px * S)} now. ${nb} buys and ${ns} sales of wallets of the map.${G0 ? ` It entered the list at ${nxV3Usd(G0.v0)}; the most it gained after that was ${nxPxPct(G0.max)}, and ${G0.out ? "it left at" : "now it is at"} ${nxPxPct(G0.end)}.` : ""}`, `Valor de ${t.sym} nos últimos ${days} dias: ${nxV3Usd(pts[0][1])} no começo, ${nxV3Usd(top[1])} no máximo, ${nxV3Usd(px * S)} agora. ${nb} compras e ${ns} vendas de carteiras do mapa.${G0 ? ` Entrou na lista com ${nxV3Usd(G0.v0)}; o máximo que ganhou depois disso foi ${nxPxPct(G0.max)}, e ${G0.out ? "saiu com" : "agora está com"} ${nxPxPct(G0.end)}.` : ""}`))}"><defs><linearGradient id="nxpxg" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#6f8dff" stop-opacity=".4"/><stop offset="1" stop-color="#6f8dff" stop-opacity=".02"/></linearGradient></defs>
      ${G.map(g => `<path class="g" d="M${L0},${n1(yy(g))}H${n1(R0)}"/><text x="${L0 - 8}" y="${n1(yy(g) + 4)}" text-anchor="end">${nxPxAx(g)}</text>`).join("")}
      ${D.map(d => `<text x="${n1(d[0])}" y="${n1(Y1 + 21)}" text-anchor="middle">${_(nxPxTime(d[1], dy ? 1 : 0))}</text>`).join("")}
      <path d="${line}L${n1(last[0])},${n1(Y1)}L${n1(P[0][0])},${n1(Y1)}Z" fill="url(#nxpxg)"/><path class="l" d="${line}"/><circle class="n" cx="${n1(last[0])}" cy="${n1(last[1])}" r="4.5"/>${since}
      <path class="x" d=""/>${L.M.map(m => `<path class="${m.buy ? "b" : "s"}" data-open="w:${m.w.id}" d="${tri(m)}"/>`).join("")}</svg>
    <div class="k"><span><svg viewBox="0 0 12 12"><path class="b" d="M6,1l5,9H1z"/></svg>${nxV3T("map wallet bought", "carteira do mapa comprou")} · ${nb}</span><span><svg viewBox="0 0 12 12"><path class="s" d="M6,11l5,-9H1z"/></svg>${nxV3T("sold", "vendeu")} · ${ns}</span><em>${few ? nxV3T("Hour by hour is not available now: only the change of the last 24 h.", "O hora a hora não está disponível agora: só a variação das últimas 24 h.") : nxV3T(`${log ? "Log scale. " : ""}${old ? `${old} older trades are not on it. ` : ""}What they did, not a signal.`, `${log ? "Escala logarítmica. " : ""}${old ? `${old} operações mais antigas ficam fora. ` : ""}O que elas fizeram, não é sinal.`)}</em></div><div class="t" hidden></div>`;
  L.tip = el.querySelector(".t");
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
  if (g) { tip.innerHTML = `<b>${g.b}</b><span>${g.s}</span><small>${_(nxPxTime(g.at, 2))} UTC</small>`; x0.setAttribute("d", ""); tx = g.x; ty = g.y; }
  else if (m) {
    const w = m.w, all = m.all && m.n > 1;
    tip.innerHTML = `<b>#${w.rank} · ${_(w.a)}</b><span>${m.buy ? nxV3T(all ? `first buy, of ${m.n}` : "bought", all ? `primeira compra, de ${m.n}` : "comprou") : nxV3T(all ? `last sale, of ${m.n}` : "sold", all ? `última venda, de ${m.n}` : "vendeu")}${Number.isFinite(m.usd) ? ` · ${nxV3Usd(m.usd)}${all ? nxV3T(" in all", " no total") : ""}` : ""}</span><small>${_(nxPxTime(m.at, 2))} UTC</small>`;
    x0.setAttribute("d", ""); tx = m.x; ty = m.y;
  } else {
    const X1 = Math.max(G.L0, Math.min(G.R0, x)), P = G.P; let i = 0;
    for (let k = 1; k < P.length; k++) Math.abs(P[k][0] - X1) < Math.abs(P[i][0] - X1) && (i = k);
    tip.innerHTML = `<b>${nxV3Usd(P[i][3])}</b><small>${_(nxPxTime(P[i][2], 2))} UTC</small>`;
    x0.setAttribute("d", `M${P[i][0].toFixed(1)},${G.Y0 - 14}V${G.Y1}`); tx = P[i][0]; ty = P[i][1];
  }
  tip.hidden = false;
  const w = tip.offsetWidth, h = tip.offsetHeight;
  tip.style.transform = `translate(${Math.round(Math.max(6, Math.min(G.W - w - 6, tx - w / 2)))}px,${Math.round(ty - h - 16 < 6 ? ty + 18 : ty - h - 16)}px)`;
}
function nxPxDbg() { return {on: !!nxPxOn(), id: NXPX.id, n: (NXPX.got.get(NXPX.id) || {o: []}).o.length, marks: NXPX.M.map(m => [m.w.rank, m.buy ? "b" : "s", Math.round(m.x), Math.round(m.y)]), bad: NXPX.bad.size, since: (NXPX.S || []).map(o => [o.s, Math.round(o.x), Math.round(o.y)])}; }

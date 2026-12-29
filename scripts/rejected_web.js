// THE WEB BETWEEN THE REJECTED TOKENS (28/12/2026, the owner: "aquela teia de ligações entre tokens e carteiras… a carteira fraudulenta do token A também está no token B e faz aquele
// cruzamento legal"). A wallet that is in two or more of them becomes a small knot between them, with a line to each one. What counts: it bought them in their first minute, signing
// the purchase itself (GET /api/activity?x=1, api/_cross.cjs), or the robot found it behind more than one (`wl`). A token that somebody sent to a wallet never counts.
// Buying first proves nothing by itself: the page says what the wallet did and when, never what it is. Few knots, on purpose: with all of them the map stood still on a phone.
const NXRW = {by: new Map(), at: 0, busy: 0, v: 0, K: [], key: "", hov: null, tab: 0, t0: 0}, NXRWK = {pc: 15, tel: 10, each: 6, col: "#cfd9ff", art: 9, near: [0, 9, 18, 28].flatMap(d => d ? [0, 1, 2, 3, 4, 5, 6, 7].map(a => [Math.cos(a * Math.PI / 4) * d, Math.sin(a * Math.PI / 4) * d]) : [[0, 0]])};
function nxRwLoad() {
  const L = NXRW, now = Date.now(); if (L.busy || now < L.at) return;
  L.busy = 1; L.at = now + 3e5;
  fetch("/api/activity?x=1", {headers: {Accept: "application/json"}, ...(self.AbortSignal && AbortSignal.timeout ? {signal: AbortSignal.timeout(9e3)} : {})}).then(r => r.ok ? r.json() : Promise.reject(Error("web"))).then(nxRwSet).catch(() => { L.at = Date.now() + 45e3; }).finally(() => { L.busy = 0; });
}
function nxRwSet(d) {
  const L = NXRW, by = new Map(); if (!d || !Array.isArray(d.w) || !d.t || typeof d.t !== "object") return;
  for (const [t, R] of Object.entries(d.t)) if (/^0x[0-9a-f]{40}$/.test(t) && Array.isArray(R)) for (const r of R) {
    const a = Array.isArray(r) && d.w[r[0]]; if (!/^0x[0-9a-f]{40}$/.test(a || "") || typeof r[1] !== "number" || !(r[1] >= 0)) continue;
    by.has(a) || by.set(a, new Map()); by.get(a).set(t, r[1]);
  }
  L.by = by; L.v++; L.key = "";
  if (nxRjOn()) { nxV3Map.at = 0; nxV3MapDraw(); NXCV.dirty = 1; nxCvWake(900); W(); H(); }
  else if (ut.view === "token" && NXTH.on === "r" && se[ut.id] && nxRjOf(se[ut.id])) nxThDraw();
}
// every wallet that is in two or more of the tokens T: [{a, L: [{t, s: seconds after the launch or null, w: what the robot found on it there or null}]}]
function nxRwTies(T) {
  const M = new Map(), of = new Map(T.map(t => [t.full, t])), put = (a, t, s, w) => { M.has(a) || M.set(a, new Map()); const m = M.get(a), e = m.get(t) || {t, s: null, w: null}; s == null || (e.s = s); w && (e.w = w); m.set(t, e); };
  for (const [a, m] of NXRW.by) for (const [k, s] of m) of.has(k) && put(a, of.get(k), s, null);
  for (const t of T) for (const w of nxRjWal(t)) w[0] && put(w[0], t, null, w);
  return [...M].filter(([, m]) => m.size > 1).map(([a, m]) => ({a, L: [...m.values()]}));
}
// wallets in exactly the same tokens are one knot: they went in together
function nxRwKnots(ties, max) {
  const G = new Map();
  for (const x of ties) {
    x.L.sort((p, q) => !!q.w - !!p.w || (p.s ?? 99) - (q.s ?? 99)); const L = x.L.slice(0, NXRWK.each), k = L.map(e => e.t.id).sort().join();
    G.has(k) || G.set(k, {k, L: L.map(e => e.t), W: [], bad: 0}); const g = G.get(k); g.W.push(x); x.L.some(e => e.w) && (g.bad = 1);
  }
  // first the ones the robot found behind a token, then the ones that say most: many tokens, many wallets, and tokens that nobody tied yet
  const all = [...G.values()], out = [], seen = new Set(), fast = g => Math.min(...g.W.map(x => x.L.reduce((p, e) => p + (e.s ?? 30), 0) / x.L.length)); for (const g of all) g.f = fast(g);
  while (out.length < max && all.length) {
    let b = -1, m = -1e9; all.forEach((g, i) => { const n = g.L.length + 1.8 * g.L.filter(t => !seen.has(t.id)).length + Math.log2(g.W.length) + (g.bad ? 6 : 0) - g.f / 40; n > m && (m = n, b = i); });
    const g = all.splice(b, 1)[0]; g.W.sort((p, q) => !!q.L[0].w - !!p.L[0].w); g.L.forEach(t => seen.add(t.id)); out.push(g);
  }
  return out;
}
const nxRwCol = g => { const w = g.bad && g.W[0].L.map(e => e.w).find(Boolean); return w ? nxRjCol(w) : NXRWK.col; };
const nxRwR = g => 4.4 + Math.min(4.6, .75 * (g.L.length - 2) + 1.1 * Math.log2(g.W.length)) + (g.bad ? 1 : 0);
// where each knot goes: the free place nearest to its tokens, away from the bubbles, from their words and from the other knots; lines that would run under another bubble cost
function nxRwPlace(K, W, H, k0) {
  const N = nxRjList().map(t => { const e = je[t.id], slim = W < 520, f = slim ? 9.5 * NXRJK.fs : 11 * NXRJK.fp; if (!e || e.tx == null) return null; const r = e.r * e.ts * k0 * .8, w = nxRjLw(t, f) / 2 + 3; return {t, x: (e.tx - 500) * k0 + W / 2, y: (e.ty - 280) * k0 + H / 2, r, w, h: 2.3 * f + 6}; }).filter(Boolean);
  const at = new Map(N.map(n => [n.t.id, n])), top = W < 520 ? 60 : 8, P = [], tl = NXLK.tl;
  for (let y = top, i = 0; y < H - 14; y += 11) for (let x = 14; x < W - 14; x += 11, i++) {
    const h = Math.imul(i + 11, 2654435761) >>> 0, u = x + (h & 65535) / 65536 * 7, v = y + (h >>> 16) / 65536 * 7;
    if (tl && u < tl[0] + 8 && v < tl[1] + 8 || v > H - 58 && u < 206) continue;
    N.some(n => Math.hypot(u - n.x, v - n.y) < n.r + 15 || Math.abs(u - n.x) < n.w + 9 && v > n.y && v < n.y + n.r + n.h + 9) || P.push([u, v]);
  }
  const under = (x, y, n, m) => { const dx = n.x - x, dy = n.y - y, l = dx * dx + dy * dy || 1, u = Math.max(0, Math.min(1, ((m.x - x) * dx + (m.y - y) * dy) / l)); return Math.hypot(x + dx * u - m.x, y + dy * u - m.y) < m.r + 3; }, out = [];
  for (const g of K) {
    const T = g.L.map(t => at.get(t.id)).filter(Boolean); if (T.length < 2) continue;
    const near = P.map(p => [T.reduce((s, n) => s + Math.hypot(p[0] - n.x, p[1] - n.y), 0) + out.reduce((s, o) => { const d = Math.hypot(p[0] - o.x, p[1] - o.y); return s + (d < 26 ? 400 : d < 70 ? (70 - d) * 1.5 : 0); }, 0), p]).sort((a, b) => a[0] - b[0]).slice(0, 36);
    let b = null, m = 1e9; for (const [c, p] of near) { const q = c + 70 * T.reduce((s, n) => s + N.filter(o => o !== n && under(p[0], p[1], n, o)).length, 0); q < m && (m = q, b = p); }
    b && out.push({...g, T: T.map(n => n.t), x: b[0], y: b[1], mx: 500 + (b[0] - W / 2) / k0, my: 280 + (b[1] - H / 2) / k0});
  }
  return out;
}
const nxRwRgb = c => { const n = parseInt(c.slice(1), 16); return `${n >> 16},${n >> 8 & 255},${n & 255}`; };
// a line from a knot to a token: bent a little, bright at the knot
function nxRwLine(c, x, y, x1, y1, r1, h, col, al, w, B) {
  const dx = x1 - x, dy = y1 - y, d = Math.hypot(dx, dy) || 1, e = Math.max(0, d - r1), b = (h - .5) * Math.min(46, d * .3), ex = x + dx / d * e, ey = y + dy / d * e, cx = (x + ex) / 2 - dy / d * b, cy = (y + ey) / 2 + dx / d * b;
  if (B) { B.moveTo(x, y); B.quadraticCurveTo(cx, cy, ex, ey); return [cx, cy, ex, ey]; }      // (a phone: every calm line in one stroke, without the fading colour, which cost more than all the bubbles)
  const g = c.createLinearGradient(x, y, ex, ey), k = nxRwRgb(col); g.addColorStop(0, `rgba(${k},${al})`); g.addColorStop(1, `rgba(${k},${al * .55})`); c.strokeStyle = g; c.lineWidth = w; c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(cx, cy, ex, ey); c.stroke(); return [cx, cy, ex, ey];
}
const nxRwOn = (e, u, p) => { const v = 1 - u; return [v * v * p[0] + 2 * v * u * e[0] + u * u * e[2], v * v * p[1] + 2 * v * u * e[1] + u * u * e[3]]; };
// the tokens tied to each other come closer: two bubbles of about the same size change places when that makes the lines shorter (called by nxRjPut, once everybody has a place)
function nxRwNearer(A, N, ok) {
  const at = new Map(N.map((e, i) => [e.d.id, i])), E = [], cost = i => E.reduce((s, e) => e[0] === i || e[1] === i ? s + e[2] * Math.hypot(A[e[0]].x - A[e[1]].x, A[e[0]].y - A[e[1]].y) : s, 0);
  for (const g of nxRwKnots(nxRwTies(N.map(e => e.d)), 24)) for (let i = 0; i < g.L.length; i++) for (let q = i + 1; q < g.L.length; q++) E.push([at.get(g.L[i].id), at.get(g.L[q].id), (1 + Math.log2(g.W.length)) / (g.L.length - 1)]);
  if (!E.length) return;
  // (the words under two bubbles are not equally wide: the new one may sit a little to the side)
  const sit = (o, x, y, B) => { for (const [u, v] of NXRWK.near) if (ok(o, x + u, y + v, B)) { o.x = x + u; o.y = y + v; return 1; } return 0; };
  for (let round = 0, moved = 1; moved && round < 12; round++) {
    moved = 0;
    for (let i = 0; i < A.length; i++) for (let q = i + 1; q < A.length; q++) {
      const a = A[i], b = A[q]; if (Math.abs(a.r - b.r) > 16) continue; const was = cost(i) + cost(q), ax = a.x, ay = a.y, bx = b.x, by = b.y;
      a.x = bx; a.y = by; b.x = ax; b.y = ay; let good = cost(i) + cost(q) < was - 6;
      if (good) { const rest = A.filter(o => o !== a && o !== b); good = sit(a, bx, by, rest) && sit(b, ax, ay, [...rest, a]) && cost(i) + cost(q) < was - 6; }
      if (good) moved = 1; else { a.x = ax; a.y = ay; b.x = bx; b.y = by; }
    }
  }
}
// the knot: a small lit sphere; how many wallets it stands for, when more than one
function nxRwDot(c, x, y, r, g, on, w1) {
  const q = r * 2.6, n = g.W.length; c.globalAlpha = 1; c.drawImage(nxRjSpr(nxRwCol(g)), x - q, y - q, 2 * q, 2 * q);
  if (on) { c.strokeStyle = "#fff"; c.lineWidth = 2 * w1; c.beginPath(); c.arc(x, y, r + 2, 0, 6.2832); c.stroke(); }
  if (n > 1) nxCvSay(c, String(n), 1, 600, Math.max(10, r * 1.5), 0, "#0a1030", "", 0, x, y + r * .06, .5, 1, 1);
}
// painted under the bubbles of the map (rejected_map.js, nxRjDraw)
function nxRwDraw(c, k, k0, ox, oy, T, w1, z) {
  const L = NXRW, fresh = T - (L.kt || -1e9) > 250 || !L.key; let key = L.key;
  if (fresh) { L.kt = T; nxRwLoad(); key = [L.v, NXCV.gw | 0, NXCV.gh | 0, NXRJS.at ? NXRJS.at.updatedAt || 1 : 0, nxRjList().map(t => t.id + (je[t.id] && je[t.id].tx != null ? (je[t.id].tx | 0) : "-")).join()].join("|"); }
  if (L.key !== key) { const n = L.K.length; L.key = key; L.K = nxRwPlace(nxRwKnots(nxRwTies(nxRjList()), (NXCV.gw || 600) < 520 ? NXRWK.tel : NXRWK.pc), NXCV.gw || 631, NXCV.gh || 500, k0); n || (L.t0 = T); }
  const p = j ? 1 : Math.max(0, Math.min(1, (T - Math.max(L.t0, NXRJS.t0 + 300)) / 900)), hit = L.hit = [], hl = L.hov || L.sel; if (p <= 0) return L.K.length ? 1 : 0;
  const B = (NXCV.gw < 520 || nxCvLite()) && self.Path2D ? new Map() : null;
  c.lineCap = "round";
  for (const g of L.K) {
    const x = ox + g.mx * k, y = oy + g.my * k, col = nxRwCol(g), on = hl === g.k, r = nxRwR(g) * w1; g.E = [];
    g.T.forEach((t, i) => {
      const e = je[t.id]; if (!e || e.dx == null) return; const x1 = ox + e.dx * k, y1 = oy + e.dy * k, tk = NXCV.hid === t.id;
      const al = hl ? on ? 1 : .2 : tk ? 1 : g.bad ? .95 : .8, w = on || tk ? 2.3 : g.bad ? 2 : 1.5, q = col + "|" + al + "|" + w; let P = null;
      if (B && !(on || tk)) { P = B.get(q); P || B.set(q, P = new Path2D()); }
      g.E.push(nxRwLine(c, x, y, x + (x1 - x) * p, y + (y1 - y) * p, p < 1 ? 0 : e.r * e.ts * k0 * .8 * z, (g.h ||= [])[i] ??= nxRjHash(g.k + i), col, al, w * w1, P));
    });
    hit.push([x, y, r, g]);
  }
  if (B) for (const [q, P] of B) { const [col, al, w] = q.split("|"); c.strokeStyle = `rgba(${nxRwRgb(col)},${al * .72})`; c.lineWidth = w * w1; c.stroke(P); }
  // on a computer a light runs from the wallet into each token it bought
  if (!j && p >= 1 && NXCV.gw >= 520 && !nxCvLite()) L.K.forEach((g, q) => g.E.forEach((e, i) => { const u = (T / 3400 + q * .37 + i * .21) % 2.2; if (u > 1) return; const [x, y] = nxRwOn(e, u, [ox + g.mx * k, oy + g.my * k]), s = 4 * w1; c.globalAlpha = Math.min(1, 6 * u, 6 * (1 - u)) * (hl && hl !== g.k ? .2 : .9); c.drawImage(nxRjSpr(nxRwCol(g)), x - s, y - s, 2 * s, 2 * s); }));
  for (const [x, y, r, g] of hit) { c.globalAlpha = 1; nxRwDot(c, x, y, r * p, g, hl === g.k, w1); }
  c.globalAlpha = 1; c.lineCap = "butt";
  return p < 1 ? 1 : 0;
}
// a tap on a knot of the map
function nxRwNear(e, at) {
  if (!nxRjOn() || !NXCV.cv || e.target.closest && e.target.closest("button,a,#nxrjs,#nxrjc")) return null;
  // `at`: where the finger went down. The place of the click itself is moved by the browser towards what it thinks was meant, and the invisible glow of a bubble reaches further than the bubble
  const b = NXCV.cv.getBoundingClientRect(), x = (at ? at[0] : e.clientX) - b.left, y = (at ? at[1] : e.clientY) - b.top, off = h => Math.hypot(h[0] - x, h[1] - y) - h[2];
  let m = Math.min(e.pointerType === "mouse" || !at ? 5 : 13, ...(NXRJS.hit || []).map(h => off(h) + 1)), o = null;
  for (const h of NXRW.hit || []) { const d = off(h); d < m && (m = d, o = h); } return o;
}
function nxRwWire(f) {
  if (NXRW.f === f) return; NXRW.f = f; let dn = null, up = null;
  f.addEventListener("pointerdown", e => { dn = [e.clientX, e.clientY]; up = null; }, {capture: true, passive: true});
  f.addEventListener("pointerup", e => { up = [e.clientX, e.clientY]; }, {capture: true, passive: true});
  f.addEventListener("click", e => {
    if (!nxRjOn() || dn && up && Math.hypot(up[0] - dn[0], up[1] - dn[1]) > 8) return; const h = nxRwNear(e, dn);
    if (h) { e.stopPropagation(); e.preventDefault(); F(); nxRwCard(h, f, "web"); } else if (NXRW.sel && !(e.target.closest && e.target.closest("#nxrjc"))) nxRjCard(null);
  }, true);
  f.addEventListener("pointermove", e => { if (e.pointerType !== "mouse") return; const h = e.buttons ? null : nxRwNear(e), k = h ? h[3].k : null; if (k === NXRW.hov) return; NXRW.hov = k; f.style.cursor = k ? "pointer" : ""; k && F(); NXCV.dirty = 1; nxCvKick(1); }, {passive: true});
}
const nxRwSec = s => s < 1 ? nxV3T("in under 1 s", "em menos de 1 s") : nxV3T(`after ${nxV3Num(s, s < 10 ? 1 : 0)} s`, `aos ${nxV3Num(s, s < 10 ? 1 : 0)} s`);
function nxRwDid(e) {
  const w = e.w, P = [];
  if (w) P.push(w[1] === "p" ? nxV3T("gave the first money to its holders", "deu o primeiro dinheiro a quem tem ele") : w[1] === "d" ? w[3] ? nxV3T("launched it and sold", "lançou e vendeu") : nxV3T("launched it", "lançou ele") : w[3] ? nxV3T("sold", "vendeu") : w[1] === "g" ? nxV3T("in the group that holds it", "no grupo que segura ele") : w[1] === "s" ? nxV3T("fed by its dev", "abastecida pelo dev dele") : nxV3T("paid its dev", "mandou dinheiro ao dev dele"));
  if (e.s != null) P.push(nxV3T("bought ", "comprou ") + nxRwSec(e.s));
  return P.join(" · ");
}
// what a knot is: how many wallets, in which tokens, and what the first of them did in each one
function nxRwCard(h, f, v) {
  const g = h[3], n = g.W.length, x = g.W[0], a = x.a, m = g.L.length, el = nxRjCardEl(); NXRW.sel = g.k; NXRJS.sel = {w: [g.k], v}; NXCV.dirty = 1; nxCvKick(1); NXRJS.art && NXRJS.art.go();
  el.parentElement !== f && f.append(el);
  const net = nxNet(x.L[0].t.chain);
  el.innerHTML = `<button type="button" data-x aria-label="${nxV3T("Close", "Fechar")}">×</button><b style="color:${nxRwCol(g)}">${n > 1 ? nxV3T(`${n} WALLETS IN THE SAME ${m} TOKENS`, `${n} CARTEIRAS NOS MESMOS ${m} TOKENS`) : nxV3T(`ONE WALLET IN ${m} REJECTED TOKENS`, `UMA CARTEIRA EM ${m} REJEITADOS`)}</b><span class="a">${a.slice(0, 8)}…${a.slice(-6)} <button type="button" data-cp="${a}">${nxV3T("COPY", "COPIAR")}</button></span>
    <ul class="rwl">${x.L.slice(0, NXRWK.each).map(e => `<li><button type="button" data-rwt="${e.t.id}"><strong>${_(e.t.sym)}</strong><span>${nxRwDid(e)}</span></button></li>`).join("")}</ul>
    <p class="n">${x.L.some(e => e.s != null) ? nxV3T("Time counted from the launch", "Tempo contado do lançamento") + (n > 1 ? nxV3T(", of the first of them", ", da primeira delas") : "") + ". " + nxV3T("Buying early does not prove a scam: it shows that the wallet is the same.", "Comprar cedo não prova golpe: mostra que a carteira é a mesma.") : ""}</p>
    <div><a href="${net.x}/address/${a}" target="_blank" rel="noopener noreferrer">${nxV3T("SEE IT ON THE BLOCKCHAIN ↗", "VER NA BLOCKCHAIN ↗")}</a></div>`;
  nxRjCardAt(el, h, f);
}
// ---- the web of one token, inside it: the token in the middle, the wallets it shares around it, and the other rejected tokens where each one also is
function nxRwOf(t) {
  if (!t || !nxRjOf(t)) return null; const T = nxRjList(1); T.includes(t) || T.push(t);
  const X = nxRwTies(T).filter(x => x.L.some(e => e.t === t)); if (!X.length) return null;
  const n = new Map(); for (const x of X) for (const e of x.L) e.t !== t && n.set(e.t, (n.get(e.t) || 0) + 1 + (e.w ? 3 : 0));
  const O = [...n].sort((a, b) => b[1] - a[1] || (a[0].id < b[0].id ? -1 : 1)).slice(0, NXRWK.art).map(e => e[0]), all = X.length, tok = n.size;
  const K = nxRwKnots(X.map(x => ({a: x.a, L: x.L.filter(e => e.t === t || O.includes(e.t))})).filter(x => x.L.length > 1).map(x => { const me = x.L.find(e => e.t === t); return {a: x.a, L: [me, ...x.L.filter(e => e !== me)]}; }), 11);
  return {t, O, K, all, tok};
}
const nxRwTabs = (t, Q) => Q ? `<div class="rwt" role="group" aria-label="${nxV3T("What the drawing shows", "O que o desenho mostra")}"><button type="button" data-rw="0" aria-pressed="${!NXRW.tab}">${nxV3T("WHO IS BEHIND IT", "QUEM ESTÁ POR TRÁS")}</button><button type="button" data-rw="1" aria-pressed="${!!NXRW.tab}">${nxV3T("THE WEB", "A TEIA")}<i>${Q.tok}</i></button></div>` : "";
const nxRwSay = Q => `<p class="rjk"><span>${Q.all > 1 ? nxV3T(`${Q.all} wallets of this token are also in ${Q.tok} other rejected ${Q.tok > 1 ? "ones" : "one"}`, `${Q.all} carteiras deste token também estão em ${Q.tok} ${Q.tok > 1 ? "outros rejeitados" : "outro rejeitado"}`) : nxV3T(`1 wallet of this token is also in ${Q.tok} other rejected ${Q.tok > 1 ? "ones" : "one"}`, `1 carteira deste token também está em ${Q.tok} ${Q.tok > 1 ? "outros rejeitados" : "outro rejeitado"}`)}</span><small>${nxV3T("tap a wallet to see when it went in, or a token to open it", "toque numa carteira para ver quando ela entrou, ou num token para abrir")}</small></p>`;
// where everybody goes: the other tokens around, the ones that share most side by side; each wallet towards its tokens
function nxRwLay(Q, W, H) {
  const n = Q.O.length, cx = W / 2, cy = H / 2 - 7, rx = Math.max(90, Math.min(W / 2 - 40, H * .95)), ry = H / 2 - 44, R = Math.max(22, Math.min(32, H * .095)), A = new Map(), left = Q.O.slice(), ord = [left.shift()], both = (a, b) => Q.K.filter(g => g.L.includes(a) && g.L.includes(b)).reduce((s, g) => s + g.W.length, 0);
  while (left.length) { const l = ord[ord.length - 1], f = ord[0]; let b = 0, m = -1, end = 1; left.forEach((t, i) => { const p = both(l, t), q = both(f, t); p > m && (m = p, b = i, end = 1); q > m && (m = q, b = i, end = 0); }); const t = left.splice(b, 1)[0]; end ? ord.push(t) : ord.unshift(t); }
  const a0 = -Math.PI / 2 + (n % 2 ? 0 : Math.PI / n) + (n === 2 ? Math.PI / 2 : 0); ord.forEach((t, i) => { const a = a0 + i / n * 2 * Math.PI, q = n > 5 && i % 2 ? .88 : 1; A.set(t, {t, a, x: cx + Math.cos(a) * rx * q, y: cy + Math.sin(a) * ry * q, r: Math.max(12, Math.min(18, H * .05))}); });
  const L = Q.K.map(g => { let sx = 0, sy = 0; for (const t of g.L) { const o = A.get(t); o && (sx += Math.cos(o.a), sy += Math.sin(o.a)); } const m = Math.hypot(sx, sy); return {g, a: m > .15 ? Math.atan2(sy, sx) : nxRjHash(g.k) * 6.2832, f: .4 + .2 * nxRjHash(g.k + "d"), r: nxRwR(g) * 1.12}; });
  for (let q = 0; q < 60; q++) for (const p of L) for (const o of L) if (p !== o) { let d = p.a - o.a; d = Math.atan2(Math.sin(d), Math.cos(d)); const need = .46 * (Math.abs(p.f - o.f) > .1 ? .6 : 1); if (Math.abs(d) < need) { const u = (need - Math.abs(d)) * .25 * (d < 0 || d === 0 && L.indexOf(p) < L.indexOf(o) ? -1 : 1); p.a += u; o.a -= u; } }
  for (const p of L) { const d = p.f, x = Math.max(R + p.r + 12, rx * d), y = Math.max(R + p.r + 12, ry * d); p.x = cx + Math.cos(p.a) * x; p.y = cy + Math.sin(p.a) * y; }
  return {cx, cy, R, A, L};
}
function nxRwArt(a, T) {
  const {cv, t} = a, W = cv.clientWidth, H = cv.clientHeight, d = Math.min(nxCvLite() ? 2 : 3, devicePixelRatio || 1), w0 = Math.round(W * d), h0 = Math.round(H * d), t1 = performance.now(); if (!W || !cv.isConnected) return 0;
  if (cv.width !== w0 || cv.height !== h0) { cv.width = w0; cv.height = h0; a.key = ""; a.Q = null; }
  a.t0 || (a.t0 = T); a.at = t1;
  const p = j ? 1 : Math.max(0, Math.min(1, (T - a.t0 - 120) / 900)), key = [NXRW.v, NXRJS.sel && NXRJS.sel.w[0], NXRJS.hov && NXRJS.hov.k, document.fonts && document.fonts.status].join();
  if (p >= 1 && a.lay && a.key === key) { a.c.setTransform(1, 0, 0, 1, 0, 0); a.c.clearRect(0, 0, w0, h0); a.c.drawImage(a.lay, 0, 0); if (j) return 0; a.c.setTransform(d, 0, 0, d, 0, 0); nxRjLive(a.c, a.N, T); a.ms = performance.now() - t1; return 1; }
  if (!a.Q || a.qv !== NXRW.v) { const Q = nxRwOf(t); if (!Q) return 0; a.qv = NXRW.v; a.Q = nxRwLay(Q, W, H); }
  let c = a.c; if (p >= 1) { a.lay || (a.lay = document.createElement("canvas")); a.lay.width = w0; a.lay.height = h0; c = a.lay.getContext("2d"); }
  NXCV.tq = NXCV.more = 0;   // (nxCvSay draws a few new words per frame: while one is missing, another frame comes)
  const {cx, cy, R, A, L} = a.Q, o = nxRjBack(p), S = [], hs = NXRJS.hov && NXRJS.hov.k || NXRJS.sel && NXRJS.sel.w[0], orb = (x, y, r, calm) => { const s = nxRjOrb(calm ? 1 : 0, r * d), q = r * s.f; c.drawImage(s.cv, x - q, y - q, 2 * q, 2 * q); }, ini = t => String(t.sym).replace(/^\$/, "").slice(0, 2).toUpperCase();
  c.setTransform(d, 0, 0, d, 0, 0); c.clearRect(0, 0, W, H); a.hit = []; c.lineCap = "round";
  const bg = c.createRadialGradient(cx, cy, R * .5, cx, cy, Math.max(R, Math.min(W, H) * .7)); bg.addColorStop(0, "rgba(226,40,66,.26)"); bg.addColorStop(1, "rgba(120,10,40,0)"); c.fillStyle = bg; c.fillRect(0, 0, W, H);
  for (const e of L) {
    const col = nxRwCol(e.g), x = cx + (e.x - cx) * Math.max(0, o), y = cy + (e.y - cy) * Math.max(0, o), dim = hs && L.some(q => q.g.k === hs) && hs !== e.g.k ? .16 : 1, w = e.g.bad ? 1.9 : 1.25; e.X = x; e.Y = y;
    nxRwLine(c, x, y, cx, cy, R, .5, col, .9 * dim * p, w);
    e.g.L.forEach((q, i) => { const b = A.get(q); if (!b) return; const v = nxRwLine(c, x, y, x + (b.x - x) * p, y + (b.y - y) * p, p < 1 ? 0 : b.r, nxRjHash(e.g.k + i), col, .8 * dim * p, w); dim === 1 && S.push([[x, y], [v[0], v[1]], [v[2], v[3], 0, {h: nxRjHash(e.g.k + q.id)}], col]); });
  }
  orb(cx, cy, R, nxRjCalm(t)); c.globalAlpha = 1; nxCvSay(c, ini(t), 1, 500, R * .72, .03, "#fff", "", 0, cx, cy + R * .04, .5, 1, 1);
  const f = Math.max(13, Math.min(16, H * .045)), col = b => nxRjCalm(b.t) ? "#e8cfd3" : "#ffb3ba";
  for (const b of A.values()) {
    c.globalAlpha = p; orb(b.x, b.y, b.r * Math.max(.01, o), nxRjCalm(b.t)); nxCvSay(c, ini(b.t), 1, 500, b.r * .8, .02, "#fff", "", 0, b.x, b.y + b.r * .05, .5, p, 1);
    const up = b.y < cy - R; nxCvSay(c, String(b.t.sym).slice(0, 11), 1, 500, f, .04, col(b), "rgba(4,6,20,.8)", .24, Math.max(4 + f * .28 * String(b.t.sym).length, Math.min(W - 4 - f * .28 * String(b.t.sym).length, b.x)), up ? b.y - b.r - f * .72 : b.y + b.r + f * .8, .5, p, 1);
    a.hit.push([b.x, b.y, b.r + 2, {rw: 1, tok: b.t, k: "t" + b.t.id}, t]);
  }
  for (const e of L) { nxRwDot(c, e.X, e.Y, e.r * Math.max(0, o), e.g, hs === e.g.k, 1); a.hit.push([e.X, e.Y, e.r, {rw: 1, g: e.g, k: e.g.k}, t]); }
  c.globalAlpha = 1; c.lineCap = "butt";
  if (p < 1) return 2;
  a.key = NXCV.more ? "" : key; a.N = {S, P: [], w1: 1}; a.c.setTransform(1, 0, 0, 1, 0, 0); a.c.clearRect(0, 0, w0, h0); a.c.drawImage(a.lay, 0, 0);
  return NXCV.more ? 2 : j || !S.length ? 0 : 1;
}
// a tap inside the web: a token opens, a wallet says what it did
function nxRwTap(h, v, f) { const e = h[3]; if (e.tok) { nxRjCard(null); P("t", e.tok.id); } else nxRwCard([h[0], h[1], h[2], e.g], f, v); }
addEventListener("click", e => {
  const q = e.target.closest && e.target.closest("[data-rwt]"); if (q) { const t = q.dataset.rwt; nxRjCard(null); if (se[t] && !(ut.view === "token" && ut.id === t)) { const s = self["NX" + "SC"]; s && s.close && q.closest("#nx" + "sc") && s.close(); P("t", t); } return; }
  const b = e.target.closest && e.target.closest("[data-rw]"), w = b && b.closest(".rjw"), cv = w && w.querySelector("canvas.rja"), t = cv && se[cv.dataset.t]; if (!t || !!NXRW.tab === (b.dataset.rw === "1")) return;
  const was = nxRjArtOf(t); NXRW.tab = b.dataset.rw === "1" ? 1 : 0; nxRjCard(null); const now = nxRjArtOf(t), up = w.parentElement; w.outerHTML = now; NXTH.html = NXTH.html.replace(was, now); nxRjArt(up.closest("#nxth") ? undefined : up); const n = up.querySelector(`[data-rw="${NXRW.tab}"]`); n && n.focus({preventScroll: true});
}, true);
self.nxRwDbg = () => { const b = NXCV.cv ? NXCV.cv.getBoundingClientRect() : {left: 0, top: 0}, A = NXRJS.art; return {v: NXRW.v, by: NXRW.by.size, K: NXRW.K.map(g => [g.L.map(t => t.sym), g.W.length, g.bad]), at: (NXRW.hit || []).map(h => [b.left + h[0], b.top + h[1], h[2]]), tab: NXRW.tab, art: A && A.cv.isConnected && NXRW.tab ? A.hit.map(h => [h[0], h[1], h[2], h[3].tok ? h[3].tok.sym : "w"]) : null}; };

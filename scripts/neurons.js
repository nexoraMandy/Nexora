/*nx-nu*/
// NEURONS (27/12/2026, the owner: "quero um exclusivo para a função de analisar as wallets em tempo real para dar sinais no telegram, algo no estilo neurônios
// que brilham nas conexões… foque em fazer algo bonito e estilizado"). The nervous system of the watch: each neuron is an active wallet of the map, each synapse
// a token, each axon a trade that happened, and each pulse is that trade being played in its real order: out to the token when it bought, back when it sold.
// RULE: nothing here is invented. The axons are the trades of /api/activity (the last ~26 hours); a neuron has as many dendrites as trades; gold = it still
// holds the token now (`holds`); a synapse burns when two or more wallets bought it in the last 6 hours. Only the pauses between trades are shortened.
// It is not a buy signal, and it says so. One TV is always this one; it opens over the page. Prefix nxNu / NXNU. Key neuronios.
const NXNU = {src: null, sg: "", ev: [], ts: [], tt: 0, W: [], T: [], E: [], hot: [], lay: new Map(), ly: new Map(), seen: null, fire: [], t0: performance.now(), on: 0, sel: null, hov: null, v: 0};
const NXNUC = {buy: "99,227,168", sell: "255,128,116", gold: "255,206,140", axon: "116,142,255", ink: "232,238,255", rh: "64,214,140", ba: "92,124,255", nk: "154,107,255", out: "126,132,178"};
const nxNuNet = c => c === "base" ? "ba" : c === "ink" ? "nk" : "rh", NXNUN = {ba: ["#b9c8ff", "#4664ff", "#121c66", "#3a57f0"], nk: ["#dfd0ff", "#8f5bff", "#2a0f6e", "#7a45ee"], rh: ["#c4ffdf", "#1fae6c", "#06321f", "#17975b"]};
const nxNuA = (k, a) => "rgba(" + NXNUC[k] + "," + Math.max(0, Math.min(1, a)).toFixed(3) + ")";
const NXNU_H = 6 * 3600;

function nxNuData() {
  const a = nxV3Act.data, L = a && a.events, sg = typeof NXLV === "object" ? NXLV.sig : "";
  if (!L || !L.length) return 0;
  if (NXNU.src === L && NXNU.sg === sg) return NXNU.ev.length;
  NXNU.src = L; NXNU.sg = sg;
  const now = Date.now() / 1e3, wal = new Map(ee.filter(w => !w.off).map(w => [w.full, w])), W = new Map(), T = new Map(), E = new Map();
  const hold = (t, w) => { const h = a.holds && a.holds.t && a.holds.t[t]; return h ? h.i.some(x => x[0] === w.slice(0, 10)) : null; };
  const ev = L.filter(e => wal.has(e.wallet) && e.token).slice().sort((x, y) => x.at - y.at);
  for (const w of wal.values()) W.set(w.full, {k: "w", w, n: 0, b: 0, s: 0, last: 0});
  for (const e of ev) {
    const w = W.get(e.wallet); w.n++; e.side === "buy" ? w.b++ : w.s++; w.last = e.at;
    let t = T.get(e.token);
    if (!t) { const s = te.find(x => x.full === e.token); T.set(e.token, t = {k: "t", a: e.token, t: s && !nxV3LiveFail(s) ? s : null, known: !!s, sym: e.symbol, w: new Set(), b6: new Map(), lb: new Map(), mt: 0, mw: [], usd: 0, last: 0}); }
    t.w.add(e.wallet); t.last = e.at;
    if (e.side === "buy") {                                                 // a meeting: this buy and those of other wallets up to six hours before it
      t.lb.set(e.wallet, e.at); const near = [...t.lb].filter(x => e.at - x[1] < NXNU_H).map(x => x[0]); if (near.length > 1) { t.mt = e.at; t.mw = near; }
    }
    if (e.side === "buy" && now - e.at < NXNU_H) { t.b6.set(e.wallet, e.at); t.usd += e.usd || 0; }
    const id = e.wallet + e.token; let x = E.get(id);
    if (!x) E.set(id, x = {id, w, t, n: 0, last: 0, side: "", hold: hold(e.token, e.wallet)});
    x.n++; x.last = e.at; x.side = e.side;
  }
  // newer than the last reading of the balances: a buy is inside; after a sale nobody knows yet how much is left
  const hAt = a.holds && a.holds.at || 0; for (const x of E.values()) if (hAt && x.last > hAt) x.hold = x.side === "buy" ? true : null;
  NXNU.hrs = ev.length ? Math.max(1, Math.round((now - ev[0].at) / 3600)) : 0;
  NXNU.W = [...W.values()]; NXNU.T = [...T.values()]; NXNU.E = [...E.values()];
  NXNU.ev = ev.map(e => ({e, x: E.get(e.wallet + e.token), buy: e.side === "buy"}));
  NXNU.hot = NXNU.T.filter(t => t.b6.size >= 2).sort((x, y) => y.b6.size - x.b6.size || y.last - x.last);
  NXNU.met = NXNU.T.filter(t => t.b6.size < 2 && t.mt).sort((x, y) => y.mt - x.mt);
  NXNU.hot.forEach(t => { t.hot = 1; t.still = [...t.b6.keys()].filter(w => hold(t.a, w)).length; });
  // the order is the real one; a pause of hours becomes at most a second and a half
  let s = 600; NXNU.ts = ev.map((e, i) => { if (i) s += Math.max(230, Math.min(1500, (e.at - ev[i - 1].at) * 1.1)); return s; }); NXNU.tt = s + 3200;
  // what arrived since the last look fires at once
  const key = e => e.tx + e.side + e.wallet, all = new Set(L.map(key));
  if (NXNU.seen) ev.filter(e => !NXNU.seen.has(key(e))).slice(-8).forEach((e, i) => NXNU.fire.push({x: E.get(e.wallet + e.token), buy: e.side === "buy", e, at: performance.now() + 700 * i}));
  NXNU.seen = all; NXNU.v++; NXNU.ly.clear();
  return ev.length;
}

// where each one lives: wallets and tokens that trade together end up together (springs), the silent wallets stay around
function nxNuLay(A) {
  const id = A.toFixed(1), old = NXNU.lay.get(id);
  if (old && old.v === NXNU.v) return old;
  const P = new Map(), act = NXNU.W.filter(w => w.n), idle = NXNU.W.filter(w => !w.n), N = [];
  const put = (k, x, y, m, r) => { const q = old && old.P.get(k), n = {k, x: q ? q.x : x, y: q ? q.y : y, m, r, fx: 0, fy: 0}; P.set(k, n); N.push(n); return n; };
  act.sort((x, y) => y.n - x.n).forEach((w, i) => { const a = i * 2.39996, r = .62 * Math.sqrt((i + .5) / act.length); put(w.w.full, Math.cos(a) * r * A, Math.sin(a) * r, 1.5, .1); });
  NXNU.T.forEach(t => { const ws = [...t.w].map(w => P.get(w)).filter(Boolean), h = nxWlH(t.a, 5) * 6.2832; let x = 0, y = 0; ws.forEach(w => { x += w.x / ws.length; y += w.y / ws.length; }); put(t.a, x + Math.cos(h) * .3, y + Math.sin(h) * .3, 1, t.t || t.hot ? .1 : .055); });
  const S = NXNU.E.map(e => [P.get(e.w.w.full), P.get(e.t.a), e.t.w.size > 1 ? .3 : .24]).filter(s => s[0] && s[1]);
  const it = old ? 90 : 320;
  for (let i = 0; i < it; i++) {
    const c = .06 * (1 - i / it) + .006;
    for (const n of N) { n.fx = -n.x / A * .5; n.fy = -n.y * .62; }
    for (let a = 0; a < N.length; a++) for (let b = a + 1; b < N.length; b++) {
      const p = N[a], q = N[b]; let dx = p.x - q.x, dy = p.y - q.y, d2 = dx * dx + dy * dy + 1e-4; if (d2 > .9) continue;
      const d = Math.sqrt(d2), f = .02 * p.m * q.m / d2 + (d < p.r + q.r + .05 ? 3 * (p.r + q.r + .05 - d) : 0); dx *= f / d; dy *= f / d; p.fx += dx; p.fy += dy; q.fx -= dx; q.fy -= dy;
    }
    for (const [p, q, l] of S) { const dx = q.x - p.x, dy = q.y - p.y, d = Math.hypot(dx, dy) || 1e-3, f = 2.4 * (d - l) / d; p.fx += dx * f * .5; p.fy += dy * f * .5; q.fx -= dx * f; q.fy -= dy * f; }
    for (const n of N) { const f = Math.hypot(n.fx, n.fy) || 1e-3, m = Math.min(f * .1, c) / f; n.x = Math.max(-A * .93, Math.min(A * .93, n.x + n.fx * m)); n.y = Math.max(-.9, Math.min(.86, n.y + n.fy * m)); }
  }
  const near = (x, y, L) => L.reduce((m, n) => Math.min(m, Math.hypot(n.x - x, n.y - y) - n.r * 1.6), 9), Z = [];
  idle.forEach((w, i) => {
    let q = null, m = -9;
    for (let j = 0; j < 40; j++) { const x = (2 * nxWlH(w.w.full, j) - 1) * A * .98, y = 1.92 * nxWlH(w.w.full, j + 50) - .96, d = Math.min(near(x, y, N), .7 * near(x, y, Z) + .1); if (d > m) { m = d; q = {k: w.w.full, x, y, r: .03, idle: 1}; } }
    Z.push(q); P.set(w.w.full, q);
  });
  const L = {v: NXNU.v, A, P, id}; NXNU.lay.set(id, L);
  if (NXNU.lay.size > 4) NXNU.lay.delete(NXNU.lay.keys().next().value);
  return L;
}
// one axon: from the wallet to the token, bent as a nerve
function nxNuCurve(e, G) { const p = G.at(e.w.w.full), q = G.at(e.t.a), b = (nxWlH(e.id, 9) - .5) * .7, mx = (p[0] + q[0]) / 2, my = (p[1] + q[1]) / 2, dx = q[0] - p[0], dy = q[1] - p[1]; return [p[0], p[1], mx - dy * b, my + dx * b, q[0], q[1]]; }
const nxNuOn = (c, u) => { const v = 1 - u; return [v * v * c[0] + 2 * v * u * c[2] + u * u * c[4], v * v * c[1] + 2 * v * u * c[3] + u * u * c[5]]; };
function nxNuGeo(b) {
  const A = b.w / b.h, L = nxNuLay(Math.max(.45, Math.min(3, A))), u = b.h / 2, cx = b.x + b.w / 2, cy = b.y + u, sx = u * A / L.A;
  return {L, u, at: k => { const n = L.P.get(k); return n ? [cx + n.x * sx, cy + n.y * u] : [cx, cy]; },
    rw: w => !w.n ? b.big ? 3.4 : 1.1 : b.big ? Math.max(8, Math.min(19, u * .034)) * (.74 + .62 * Math.min(1, w.n / 14)) : Math.max(1.8, u * .062) * (.8 + .5 * Math.min(1, w.n / 14)),
    rt: t => (t.t || t.hot ? b.big ? Math.max(11, Math.min(20, u * .042)) : Math.max(2.6, u * .095) : b.big ? 4.6 : 1.4) * (t.hot ? 1.15 : 1)};
}
// what does not move is painted once: the glow of the tissue, the axons, the dendrites, the cells
function nxNuStill(b, G, dpr) {
  const id = [Math.round(b.w), Math.round(b.h), dpr, b.big ? 1 : 0].join(); let z = NXNU.ly.get(id);
  if (z) return z;
  z = document.createElement("canvas"); z.width = Math.ceil((b.w + 80) * dpr); z.height = Math.ceil((b.h + 80) * dpr);
  const c = z.getContext("2d"), now = Date.now() / 1e3; c.setTransform(dpr, 0, 0, dpr, (40 - b.x) * dpr, (40 - b.y) * dpr); c.lineCap = "round";
  const photos = [];
  c.globalCompositeOperation = "lighter";
  for (const w of NXNU.W) if (w.n) { const [x, y] = G.at(w.w.full); nxNuGlow(c, x, y, G.u * .42, nxNuNet(w.w.net), .1); }
  for (const e of NXNU.E) {
    const q = nxNuCurve(e, G), fr = Math.max(.3, 1 - (now - e.last) / 93600), col = e.hold ? "gold" : "axon", P = new Path2D(); P.moveTo(q[0], q[1]); P.quadraticCurveTo(q[2], q[3], q[4], q[5]);
    const s = b.big ? 1 : .5;
    c.lineWidth = 7 * s; c.strokeStyle = nxNuA(col, .045 * fr); c.stroke(P); c.lineWidth = 2.6 * s; c.strokeStyle = nxNuA(col, .13 * fr); c.stroke(P); c.lineWidth = Math.max(.5, (e.hold ? 1.3 : .9) * s); c.strokeStyle = nxNuA(col, (e.hold ? .85 : .5) * fr); c.stroke(P);
    const m = nxNuOn(q, .26); c.beginPath(); c.moveTo(q[0], q[1]); c.quadraticCurveTo(q[0] + (q[2] - q[0]) * .26, q[1] + (q[3] - q[1]) * .26, m[0], m[1]); c.lineWidth = 3 * s; c.strokeStyle = nxNuA(col, .3 * fr); c.stroke();   // the axon leaves the cell thicker
  }
  for (const w of NXNU.W) {
    const [x, y] = G.at(w.w.full), r = G.rw(w), col = nxNuNet(w.w.net);
    if (!w.n) { c.globalCompositeOperation = "source-over"; c.beginPath(); c.arc(x, y, r, 0, 6.2832); c.fillStyle = nxNuA(col, b.big ? .4 : .45); c.fill(); c.globalCompositeOperation = "lighter"; continue; }
    const n = Math.min(b.big ? 13 : 7, w.n);                               // a dendrite for each trade
    for (let i = 0; i < n; i++) {
      const a = 6.2832 * (i + .7 * nxWlH(w.w.full, i)) / n, l = r * (1.7 + 1.5 * nxWlH(w.w.full, i + 30)), bend = (nxWlH(w.w.full, i + 60) - .5) * 1.1, ex = x + Math.cos(a + bend * .35) * l, ey = y + Math.sin(a + bend * .35) * l, kx = x + Math.cos(a - bend * .3) * l * .6, ky = y + Math.sin(a - bend * .3) * l * .6;
      c.beginPath(); c.moveTo(x + Math.cos(a) * r * .7, y + Math.sin(a) * r * .7); c.quadraticCurveTo(kx, ky, ex, ey); c.lineWidth = Math.max(.5, r * .15); c.strokeStyle = nxNuA(col, .42); c.stroke();
      if (!b.big) continue;
      for (const s of [-1, 1]) { const f = a + bend * .35 + s * (.45 + .3 * nxWlH(w.w.full, i + 90)), m = l * (.24 + .16 * nxWlH(w.w.full, i + 120)); c.beginPath(); c.moveTo(ex, ey); c.lineTo(ex + Math.cos(f) * m, ey + Math.sin(f) * m); c.lineWidth = Math.max(.5, r * .075); c.strokeStyle = nxNuA(col, .34); c.stroke(); }
    }
  }
  c.globalCompositeOperation = "source-over";
  for (const w of NXNU.W) if (w.n) {
    const [x, y] = G.at(w.w.full), r = G.rw(w), N = nxNuNet(w.w.net), K = NXNUN[N];
    nxNuGlow(c, x, y, r * 2.6, N, .5);
    const g = c.createRadialGradient(x - r * .35, y - r * .4, r * .05, x, y, r); g.addColorStop(0, "#fff"); g.addColorStop(.22, K[0]); g.addColorStop(.62, K[1]); g.addColorStop(1, K[2]);
    c.beginPath(); c.arc(x, y, r, 0, 6.2832); c.fillStyle = g; c.fill();
    if (b.big) { c.font = "600 " + Math.max(9, r * .86).toFixed(1) + "px 'Barlow Condensed',sans-serif"; c.textAlign = "center"; c.textBaseline = "middle"; c.lineWidth = 3; c.strokeStyle = "rgba(4,8,24,.72)"; c.strokeText(w.w.rank, x, y + r * .06); c.fillStyle = "#fff"; c.fillText(w.w.rank, x, y + r * .06); }
  }
  for (const t of NXNU.T) {
    const [x, y] = G.at(t.a), r = G.rt(t);
    if (t.t || t.hot) {
      if (t.hot) nxNuGlow(c, x, y, r * 3.2, "gold", .5);
      if (t.t) { const n = typeof nxLgPic === "function" ? nxLgPic(t.t) : null; n && !n.rd && !n.img && photos.push(1); nxWlPic(c, t.t, x, y, r); } else { c.beginPath(); c.arc(x, y, r, 0, 6.2832); c.fillStyle = "#0b1238"; c.fill(); if (b.big) { c.font = "600 " + (r * .8).toFixed(1) + "px 'Barlow Condensed',sans-serif"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillStyle = nxNuA("ink", .8); c.fillText("?", x, y + 1); } }
      c.beginPath(); c.arc(x, y, r + (b.big ? 1.6 : .8), 0, 6.2832); c.lineWidth = b.big ? 1.8 : .9; c.strokeStyle = nxNuA(t.hot ? "gold" : "axon", .95); c.stroke();
    } else { c.beginPath(); c.arc(x, y, r, 0, 6.2832); c.fillStyle = "#0b1130"; c.fill(); c.lineWidth = b.big ? 1.2 : .7; c.strokeStyle = nxNuA("out", .8); c.stroke(); }
    if (b.big && (t.t || t.hot)) { const s = t.t ? t.t.sym : nxV3T("not analysed", "sem análise"); c.font = "500 13px 'Barlow Condensed',sans-serif"; c.textAlign = "center"; c.textBaseline = "top"; c.lineWidth = 3.4; c.strokeStyle = "rgba(4,8,24,.82)"; c.strokeText(s, x, y + r + 5); c.fillStyle = nxNuA(t.hot ? "gold" : "ink", 1); c.fillText(s, x, y + r + 5); }
  }
  z._at = performance.now(); NXNU.ly.set(id, z);
  if (NXNU.ly.size > 4) NXNU.ly.delete(NXNU.ly.keys().next().value);
  return z;
}
const NXNUG = {};
function nxNuGlow(c, x, y, r, k, a) {
  let q = NXNUG[k];
  if (!q) { q = NXNUG[k] = document.createElement("canvas"); q.width = q.height = 96; const z = q.getContext("2d"), g = z.createRadialGradient(48, 48, 0, 48, 48, 48); g.addColorStop(0, nxNuA(k, 1)); g.addColorStop(.2, nxNuA(k, .46)); g.addColorStop(.55, nxNuA(k, .1)); g.addColorStop(1, nxNuA(k, 0)); z.fillStyle = g; z.fillRect(0, 0, 96, 96); }
  if (a <= .01) return;
  const o = c.globalAlpha; c.globalAlpha = Math.min(1, a) * o; c.drawImage(q, x - r, y - r, 2 * r, 2 * r); c.globalAlpha = o;
}

// where the tape is: [ms inside the loop, index of the trade that was just played or -1]
function nxNuTape(now) {
  const t = NXNU.tt ? (now - NXNU.t0) % NXNU.tt : 0; let i = -1;
  for (let a = 0, z = NXNU.ts.length - 1; a <= z;) { const m = a + z >> 1; NXNU.ts[m] <= t ? (i = m, a = m + 1) : z = m - 1; }
  return [t, i];
}
function nxNuDraw(c, b, now, dpr) {
  const G = nxNuGeo(b), z = nxNuStill(b, G, dpr), [t, i] = nxNuTape(now), k = b.big ? 1 : .42, still = NXWL.still.matches, foc = b.big && (NXNU.hov || NXNU.sel);
  // photos arrive after the first drawing: paint it again once they are here
  if (performance.now() - z._at > 1500 && !z._re) { z._re = 1; const id = [Math.round(b.w), Math.round(b.h), dpr, b.big ? 1 : 0].join(); setTimeout(() => { NXNU.ly.delete(id); const n = nxNuStill(b, G, dpr); n._re = 1; }, 0); }
  c.globalAlpha = foc ? .34 : 1; c.drawImage(z, b.x - 40, b.y - 40, b.w + 80, b.h + 80); c.globalAlpha = 1;
  c.save(); c.globalCompositeOperation = "lighter"; c.lineCap = "round";
  // the synapses where wallets met: they burn
  for (const h of NXNU.hot) { const [x, y] = G.at(h.a), r = G.rt(h), p = still ? .5 : .5 + .5 * Math.sin(now / 420 + h.b6.size); nxNuGlow(c, x, y, r * (2.6 + 1.4 * p), "gold", .34 + .3 * p); c.beginPath(); c.arc(x, y, r + (5 + 5 * p) * k, 0, 6.2832); c.lineWidth = 1.2 * k; c.strokeStyle = nxNuA("gold", .55 * (1 - p)); c.stroke(); }
  const pulse = (x, buy, u, live) => {                                      // u: 0 leaves · .74 arrives · 1 the light is gone
    const q = nxNuCurve(x, G), col = buy ? "buy" : "sell", run = Math.min(1, u / .74), v = buy ? nxWlE(run) * .5 + run * .5 : 1 - (nxWlE(run) * .5 + run * .5), dir = buy ? -1 : 1, s = live ? 1.6 : 1;
    const fade = u < .74 ? 1 : 1 - (u - .74) / .26;
    c.beginPath(); c.moveTo(q[0], q[1]); c.quadraticCurveTo(q[2], q[3], q[4], q[5]); c.lineWidth = (b.big ? 2 : 1) * s; c.strokeStyle = nxNuA(col, .62 * fade * Math.min(1, u * 5)); c.stroke(); c.lineWidth = (b.big ? 8 : 3) * s; c.strokeStyle = nxNuA(col, .12 * fade); c.stroke();
    if (u < .8) for (let n = 0; n < 9; n++) { const w = v + dir * n * .022; if (w < 0 || w > 1) continue; const [px, py] = nxNuOn(q, w); nxNuGlow(c, px, py, (b.big ? 13 : 5) * s * (1 - n / 11), n ? col : "ink", (n ? .55 : 1) * (1 - n / 9)); }
    const [ox, oy] = buy ? [q[0], q[1]] : [q[4], q[5]], [ex, ey] = buy ? [q[4], q[5]] : [q[0], q[1]];
    if (u < .3) nxNuGlow(c, ox, oy, (b.big ? 46 : 13) * s, col, .8 * (1 - u / .3));
    if (u > .66) { const f = (u - .66) / .34; nxNuGlow(c, ex, ey, (b.big ? 54 : 15) * s, col, .95 * (1 - f)); c.beginPath(); c.arc(ex, ey, ((b.big ? 12 : 3.4) + (b.big ? 34 : 9) * f) * s, 0, 6.2832); c.lineWidth = (b.big ? 1.8 : .9) * s; c.strokeStyle = nxNuA(col, .8 * (1 - f)); c.stroke(); }
  };
  if (still) i >= 0 && pulse(NXNU.ev[i].x, NXNU.ev[i].buy, .5);
  else {
    for (let n = i; n >= 0 && t - NXNU.ts[n] < 5200; n--) {
      const d = t - NXNU.ts[n], v = NXNU.ev[n];
      if (d < 1250) pulse(v.x, v.buy, d / 1250);
      else { const q = nxNuCurve(v.x, G), f = 1 - (d - 1250) / 3950; c.beginPath(); c.moveTo(q[0], q[1]); c.quadraticCurveTo(q[2], q[3], q[4], q[5]); c.lineWidth = b.big ? 1.6 : .8; c.strokeStyle = nxNuA(v.buy ? "buy" : "sell", .42 * f); c.stroke(); }     // the path stays warm for a moment
    }
    NXNU.fire = NXNU.fire.filter(f => now - f.at < 2200);
    for (const f of NXNU.fire) if (now > f.at) pulse(f.x, f.buy, Math.min(1, (now - f.at) / 2100), 1);
  }
  c.restore();
  if (foc) nxNuFocus(c, G, foc);
  return {G, i, t};
}
// one cell chosen: only what is linked to it is lit
function nxNuFocus(c, G, n) {
  const L = NXNU.E.filter(e => e.w === n || e.t === n);
  c.save(); c.globalCompositeOperation = "lighter";
  for (const e of L) { const q = nxNuCurve(e, G); c.beginPath(); c.moveTo(q[0], q[1]); c.quadraticCurveTo(q[2], q[3], q[4], q[5]); c.lineWidth = 2; c.strokeStyle = nxNuA(e.hold ? "gold" : "axon", .95); c.stroke(); c.lineWidth = 8; c.strokeStyle = nxNuA(e.hold ? "gold" : "axon", .13); c.stroke(); }
  c.restore();
  for (const k of new Set([n, ...L.map(e => e.w === n ? e.t : e.w)])) {
    const w = k.k === "w", [x, y] = G.at(w ? k.w.full : k.a), r = w ? G.rw(k) : G.rt(k), col = w ? nxNuNet(k.w.net) : k.hot ? "gold" : "axon";
    nxNuGlow(c, x, y, r * 2.7, col, .6); c.beginPath(); c.arc(x, y, r, 0, 6.2832); c.fillStyle = w ? NXNUN[col][3] : "#0d1540"; c.fill(); c.lineWidth = k === n ? 2.4 : 1.4; c.strokeStyle = k === n ? "#fff" : nxNuA(col, 1); c.stroke();
    if (!w && k.t) nxWlPic(c, k.t, x, y, r);
    if (!w && !k.t && k !== n) continue;                                     // the same words many times say nothing
    const s = w ? "#" + k.w.rank : nxNuSym(k), y2 = y + r + 6;
    c.font = "600 14px 'Barlow Condensed',sans-serif"; c.textAlign = "center"; c.textBaseline = "top"; c.lineWidth = 4; c.strokeStyle = "rgba(4,8,24,.9)"; c.strokeText(s, x, y2); c.fillStyle = "#fff"; c.fillText(s, x, y2);
  }
}
function nxNuSym(t) { return t.t ? t.t.sym : t.known ? nxV3T("outside the filter", "fora do filtro") : nxV3T("token not analysed", "token sem análise"); }
function nxNuWords(v) { const w = v.x.w.w, t = v.x.t; return {side: v.buy ? "ok" : "no", a: "#" + w.rank, s: (v.buy ? nxV3T("bought ", "comprou ") : nxV3T("sold ", "vendeu ")) + nxNuSym(t), u: v.e.usd ? nxV3Usd(v.e.usd >= 10 ? Math.round(v.e.usd) : v.e.usd).replace(/[.,]00$/, "") : "", at: nxWlAgo(v.e.at)}; }

// ---- the TV that is always this one (scripts/tv_live.js asks)
self.nxNuTv = (now, s) => {
  if (!nxNuData()) return null;
  const [, i] = nxNuTape(now), f = NXNU.fire.find(x => now > x.at), v = f || NXNU.ev[Math.max(0, i)], h = NXNU.hot[0], say = h && !f && Math.floor(now / 5200) % 3 === 2, w = nxNuWords(v);
  return {q: {now}, nm: nxV3T("NEURONS", "NEURÔNIOS"), sub: s && s.W && s.W < 190 ? "" : NXNU.W.length + nxV3T(" wallets", " carteiras"), at: Date.parse(nxV3Act.data.updatedAt) / 1e3, cls: say ? "watch" : w.side,
    tx: say ? h.b6.size + nxV3T(" wallets met in ", " carteiras em ") + (h.t ? h.t.sym : nxV3T("a token not analysed", "um token sem análise")) : (f ? nxV3T("NOW · ", "AGORA · ") : "") + w.a + " " + w.s + (w.u ? " · " + w.u : "")};
};
// on a TV that has just come into sight the three heavy parts (where each one lives, the size, the still picture) take one frame each
function nxNuReady(b) {
  const A = Math.max(.45, Math.min(3, b.w / b.h)), l = NXNU.lay.get(A.toFixed(1)), d = Math.min(2, devicePixelRatio || 1), id = [Math.round(b.w), Math.round(b.h), d, 0].join();
  if (NXNU.rz === id) return 1;                                             // only the first time at this size: later there is a picture to keep
  if (!l || l.v !== NXNU.v) { nxNuLay(A); return 0; }
  if (!NXNU.ly.get(id)) { nxNuStill(b, nxNuGeo(b), d); return 0; }
  NXNU.rz = id; return 1;
}
NXWLS.neu = (c, b, t, q) => { nxNuData() && (b.big || nxNuReady(b)) && nxNuDraw(c, b, q.now || performance.now(), Math.min(2, devicePixelRatio || 1)); };

// ---- over the page
function nxNuOpen() {
  if (NXNU.on || !nxNuData()) return;
  let o = document.getElementById("nxnu");
  if (!o) {
    o = document.createElement("section"); o.id = "nxnu"; o.setAttribute("role", "dialog"); o.setAttribute("aria-modal", "true"); document.body.appendChild(o);
    o.innerHTML = `<div class="nxnu-c"><canvas></canvas><div class="nxnu-tip" hidden></div></div><header><h2></h2><p></p><button type="button" class="nxnu-x">✕</button></header><aside></aside>`;
    const cv = o.querySelector("canvas");
    o.addEventListener("click", ev => {
      if (ev.target.closest(".nxnu-x")) return nxNuClose();
      const g = ev.target.closest("[data-nxnu]"); if (g) { const n = nxNuNode(g.dataset.nxnu); NXNU.sel = NXNU.sel === n ? null : n; nxNuSide(1); return; }
      if (ev.target.closest("[data-open]")) { nxNuClose(1); return; }
      if (ev.target === cv) { const n = nxNuHit(ev); if (n === "bar") return; NXNU.sel = n && NXNU.sel !== n ? n : null; nxNuSide(1); }
    });
    cv.addEventListener("pointermove", ev => { if (ev.pointerType !== "mouse" && !ev.buttons) return; if (ev.buttons && NXNU.drag) return nxNuSeek(ev); const n = nxNuHit(ev); NXNU.hov = n && n !== "bar" ? n : null; cv.style.cursor = n ? "pointer" : ""; });
    cv.addEventListener("pointerdown", ev => { if (nxNuHit(ev) === "bar") { NXNU.drag = 1; cv.setPointerCapture(ev.pointerId); nxNuSeek(ev); } });
    cv.addEventListener("pointerup", () => { NXNU.drag = 0; }); cv.addEventListener("pointerleave", () => { NXNU.hov = null; });
    new ResizeObserver(() => { NXNU.fit = 1; }).observe(cv);
    document.addEventListener("keydown", ev => {
      if (!NXNU.on) return;
      if (ev.key === "Escape") { ev.stopImmediatePropagation(); ev.preventDefault(); NXNU.sel ? (NXNU.sel = null, nxNuSide(1)) : nxNuClose(); }
      else if (ev.key === "Tab") { const f = [...o.querySelectorAll("button, a[href]")].filter(x => x.offsetParent), a = document.activeElement, i = f.indexOf(a); ev.preventDefault(); ev.stopImmediatePropagation(); f.length && f[(i + (ev.shiftKey ? -1 : 1) + f.length) % f.length].focus(); }
    }, true);
  }
  NXNU.back = document.activeElement; NXNU.on = 1; NXNU.sel = NXNU.hov = null; NXNU.fit = 1; NXNU.sd = "";
  o.setAttribute("aria-label", nxV3T("Neurons: the wallets trading, live", "Neurônios: as carteiras operando, ao vivo"));
  o.querySelector("h2").textContent = nxV3T("NEURONS", "NEURÔNIOS");
  o.querySelector("header p").textContent = nxV3T("Each neuron is an active wallet of the map. Each pulse is a trade that happened, in its real order.", "Cada neurônio é uma carteira ativa do mapa. Cada pulso é uma operação que aconteceu, na ordem real.");
  o.querySelector(".nxnu-x").setAttribute("aria-label", nxV3T("Close", "Fechar"));
  document.documentElement.classList.add("nxnu-on"); requestAnimationFrame(() => o.classList.add("on")); nxNuSide(1); o.querySelector(".nxnu-x").focus({preventScroll: true}); nxNuLoop();
}
function nxNuClose(go) {
  if (!NXNU.on) return;
  NXNU.on = 0; const o = document.getElementById("nxnu"); o.classList.remove("on"); document.documentElement.classList.remove("nxnu-on"); clearTimeout(NXNU.tm);
  if (/^#neuro/.test(location.hash)) history.replaceState(null, "", location.pathname + location.search);
  !go && NXNU.back && NXNU.back.isConnected && NXNU.back.focus({preventScroll: true});
}
function nxNuNode(k) { return NXNU.W.find(w => w.w.full === k) || NXNU.T.find(t => t.a === k) || null; }
function nxNuPt(ev) { const r = ev.currentTarget.tagName === "CANVAS" ? ev.currentTarget.getBoundingClientRect() : document.querySelector("#nxnu canvas").getBoundingClientRect(); return [ev.clientX - r.left, ev.clientY - r.top]; }
function nxNuHit(ev) {
  const [x, y] = nxNuPt(ev), d = NXNU.dr, B = NXNU.bar; if (!d) return null;
  if (B && y > B.y - 14 && y < B.y + B.h + 16 && x > B.x - 6 && x < B.x + B.w + 6) return "bar";
  let best = null, m = 1e9;
  for (const n of [...NXNU.W, ...NXNU.T]) { const w = n.k === "w", p = d.G.at(w ? n.w.full : n.a), r = (w ? d.G.rw(n) : d.G.rt(n)) + 9, q = Math.hypot(p[0] - x, p[1] - y); if (q < r && q < m) { m = q; best = n; } }
  return best;
}
function nxNuSeek(ev) { const [x] = nxNuPt(ev), B = NXNU.bar, at = B.t0 + Math.max(0, Math.min(1, (x - B.x) / B.w)) * (B.t1 - B.t0), i = NXNU.ev.findIndex(v => v.e.at >= at); NXNU.t0 = performance.now() - (i < 0 ? NXNU.tt - 2500 : NXNU.ts[i] - 60); }
// the ribbon of the day: buys up, sells down, half an hour each; the line is what is playing
function nxNuBar(c, B, i, t) {
  const n = 52, L = NXNU.ev, t1 = Date.now() / 1e3, t0 = Math.min(L[0].e.at, t1 - 3600), w = B.w / n, y = B.y + B.h * .56, H = NXNU.hist && NXNU.hist.v === NXNU.v ? NXNU.hist : (NXNU.hist = {v: NXNU.v, b: new Float32Array(n), s: new Float32Array(n)});
  if (!H.ok) { H.ok = 1; for (const v of L) { const k = Math.min(n - 1, Math.floor((v.e.at - t0) / (t1 - t0) * n)); H[v.buy ? "b" : "s"][k]++; } H.m = Math.max(3, ...H.b, ...H.s); }
  Object.assign(B, {t0, t1}); const at = i >= 0 ? L[i].e.at : t0, nx = i + 1 < L.length ? L[i + 1].e.at : t1, p0 = NXNU.ts[Math.max(0, i)] || 0, p1 = i + 1 < L.length ? NXNU.ts[i + 1] : NXNU.tt - 2200, px = B.x + B.w * (at + (nx - at) * Math.max(0, Math.min(1, (t - p0) / Math.max(1, p1 - p0))) - t0) / (t1 - t0);
  for (let k = 0; k < n; k++) { const x = B.x + (k + .5) * w, on = x < px ? 1 : .42; c.fillStyle = nxNuA("axon", .35); c.fillRect(x - w * .32, y, w * .64, 1); if (H.b[k]) { c.fillStyle = nxNuA("buy", .92 * on); const h = B.h * .52 * Math.sqrt(H.b[k] / H.m); c.fillRect(x - w * .32, y - 1 - h, w * .64, h); } if (H.s[k]) { c.fillStyle = nxNuA("sell", .92 * on); const h = B.h * .4 * Math.sqrt(H.s[k] / H.m); c.fillRect(x - w * .32, y + 2, w * .64, h); } }
  nxNuGlow(c, px, y, 26, "ink", .5); c.fillStyle = "#fff"; c.fillRect(px - .75, B.y - 6, 1.5, B.h + 10);
  c.font = "400 11px 'IBM Plex Mono',monospace"; c.textBaseline = "top"; c.fillStyle = "rgba(170,184,226,.95)"; c.textAlign = "left"; c.fillText(nxV3T(NXNU.hrs + " h ago", "há " + NXNU.hrs + " h"), B.x, B.y + B.h + 4); c.textAlign = "right"; c.fillText(nxV3T("now", "agora"), B.x + B.w, B.y + B.h + 4);
  if (px > B.x + 60 && px < B.x + B.w - 60) { c.textAlign = "center"; c.fillStyle = "#fff"; c.fillText(i >= 0 ? nxWlAgo(at) : "", px, B.y + B.h + 4); }
}
function nxNuLoop() {
  if (!NXNU.on) return;
  const o = document.getElementById("nxnu"), cv = o.querySelector("canvas"), c = cv.getContext("2d"), lite = document.documentElement.classList.contains("lite"), dpr = Math.min(lite ? 1.5 : 2, devicePixelRatio || 1), now = performance.now(), v = NXNU.v;
  nxNuData(); if (v !== NXNU.v) { NXNU.sel = NXNU.sel && nxNuNode(NXNU.sel.k === "w" ? NXNU.sel.w.full : NXNU.sel.a); NXNU.hov = null; nxNuSide(1); }
  if (NXNU.fit) { NXNU.fit = 0; cv.width = Math.round(cv.clientWidth * dpr); cv.height = Math.round(cv.clientHeight * dpr); NXNU.ly.clear(); }
  const W = cv.clientWidth, H = cv.clientHeight, ph = matchMedia("(max-width:860px)").matches;
  if (W && H) {
    c.setTransform(dpr, 0, 0, dpr, 0, 0); c.clearRect(0, 0, W, H);
    const b = {x: ph ? 26 : 56, y: ph ? 30 : W < 700 ? 150 : 104, w: W - (ph ? 52 : 112), h: H - (ph ? 108 : W < 700 ? 266 : 220), big: 1};
    NXNU.dr = nxNuDraw(c, b, now, dpr); NXNU.bar = Object.assign(NXNU.bar || {}, {x: ph ? 18 : 56, y: H - (ph ? 62 : 78), w: W - (ph ? 36 : 112), h: ph ? 34 : 44}); nxNuBar(c, NXNU.bar, NXNU.dr.i, NXNU.dr.t);
    if (NXNU.i !== NXNU.dr.i) { NXNU.i = NXNU.dr.i; nxNuNow(); }
    nxNuTip();
  }
  NXNU.tm = setTimeout(() => (self.nxRaf0 || requestAnimationFrame)(nxNuLoop), document.hidden ? 700 : NXWL.still.matches ? 800 : lite ? 40 : 4);
}
function nxNuTip() {
  const e = document.querySelector("#nxnu .nxnu-tip"), n = NXNU.hov; if (!n || !NXNU.dr) { e.hidden || (e.hidden = true); return; }
  const w = n.k === "w", p = NXNU.dr.G.at(w ? n.w.full : n.a), h = w ? `<b>#${n.w.rank} · ${n.w.a}</b>${n.n ? nxV3T(`${n.n} trades in ${NXNU.hrs} h`, `${n.n} operações em ${NXNU.hrs} h`) : nxV3T(`quiet in the last ${NXNU.hrs} h`, `quieta nas últimas ${NXNU.hrs} h`)}` : `<b>${_(nxNuSym(n))}</b>${n.w.size} ${n.w.size > 1 ? nxV3T("wallets traded it", "carteiras negociaram") : nxV3T("wallet traded it", "carteira negociou")}`;
  if (e._h !== h) e.innerHTML = e._h = h; e.hidden = false; const W = e.parentNode.clientWidth; e.style.transform = `translate(${Math.max(8, Math.min(W - e.offsetWidth - 8, p[0] + 18)).toFixed(0)}px,${Math.max(8, p[1] - 54).toFixed(0)}px)`;
}
// the words: what is playing, the synapses where wallets met, and the cell that was chosen
function nxNuNow() {
  const e = document.querySelector("#nxnu .nxnu-now"); if (!e) return;
  const v = NXNU.ev[Math.max(0, NXNU.i || 0)], w = nxNuWords(v), h = `<em class="${w.side}">${w.a}</em><span>${_(w.s)}${w.u ? ` <b>${w.u}</b>` : ""}</span><i>${w.at}</i>`; if (e._h !== h) e.innerHTML = e._h = h;
}
function nxNuHot(t) {
  const f = t.t ? null : t.known ? nxV3LiveFail(te.find(x => x.full === t.a)) : "new", ws = [...t.b6.keys()].map(a => ee.find(w => w.full === a)).filter(Boolean).sort((x, y) => x.rank - y.rank);
  return `<li><button type="button" data-nxnu="${t.a}">${t.t && typeof nxLgImg === "function" ? nxLgImg(t.t) : '<i class="nxnu-q">?</i>'}<b>${_(nxNuSym(t))}</b><small>${nxV3T(`${ws.length} wallets bought`, `${ws.length} carteiras compraram`)}: ${ws.map(w => "#" + w.rank).join(" ")}</small></button>
    <ul><li>${nxV3T("last buy ", "última compra ")}${nxWlAgo(Math.max(...t.b6.values()))}</li><li class="${t.still ? "ok" : "no"}">${t.still} ${nxV3T("still in", "ainda dentro")}</li><li class="${f ? f === "new" ? "" : "no" : "ok"}">${f ? f === "new" ? nxV3T("not analysed yet", "ainda sem análise") : nxV3T("outside the filter", "fora do filtro") : nxV3T("passes the filter", "passa no filtro")}</li></ul></li>`;
}
// who traded the most in the tape: buys and sells, side by side
function nxNuBusy() {
  const L = NXNU.W.filter(w => w.n).sort((x, y) => y.n - x.n).slice(0, 5), m = Math.max(1, ...L.map(w => w.n));
  return `<section><h3>${nxV3T("WHO TRADES MOST", "QUEM MAIS OPEROU")}<small>${nxV3T(`last ${NXNU.hrs} h`, `últimas ${NXNU.hrs} h`)}</small></h3><ul class="t">${L.map(w => `<li><button type="button" data-nxnu="${w.w.full}" aria-label="${nxV3T(`wallet ${w.w.rank}: ${w.b} buys, ${w.s} sells`, `carteira ${w.w.rank}: ${w.b} compras, ${w.s} vendas`)}"><b>#${w.w.rank}</b><span><i style="width:${(100 * w.b / m).toFixed(1)}%"></i><i class="s" style="width:${(100 * w.s / m).toFixed(1)}%"></i></span><em>${w.n}</em></button></li>`).join("")}</ul></section>`;
}
function nxNuSide(f) {
  const a = document.querySelector("#nxnu aside"), n = NXNU.sel; if (!a || !f) return;
  const E = n ? NXNU.E.filter(e => e.w === n || e.t === n).sort((x, y) => y.last - x.last) : [];
  const card = !n ? "" : n.k === "w" ? `<section class="nxnu-s"><h3>${nxV3T("WALLET", "CARTEIRA")} #${n.w.rank}</h3><p><b>${n.w.a}</b> · ${nxV3T("score", "nota")} ${n.w.s.toFixed(1)}</p><ul class="l">${E.slice(0, 6).map(e => `<li><span>${_(nxNuSym(e.t))}</span><em class="${e.hold ? "g" : ""}">${e.hold ? nxV3T("still in", "ainda dentro") : e.hold === !1 ? nxV3T("left", "já saiu") : e.side === "buy" ? nxV3T("bought", "comprou") : nxV3T("sold", "vendeu")}</em><i>${nxWlAgo(e.last)}</i></li>`).join("") || `<li>${nxV3T(`no trade in the last ${NXNU.hrs} hours`, `nenhuma operação nas últimas ${NXNU.hrs} horas`)}</li>`}</ul><button type="button" class="b" data-open="w:${n.w.id}" data-nav>${nxV3T("OPEN THE WALLET ›", "ABRIR A CARTEIRA ›")}</button></section>`
    : `<section class="nxnu-s"><h3>${_(nxNuSym(n))}</h3><p>${n.w.size} ${n.w.size > 1 ? nxV3T("wallets of the map traded it", "carteiras do mapa negociaram") : nxV3T("wallet of the map traded it", "carteira do mapa negociou")}</p><ul class="l">${E.slice(0, 7).map(e => `<li><span>#${e.w.w.rank} · ${e.w.w.a}</span><em class="${e.hold ? "g" : ""}">${e.hold ? nxV3T("still in", "ainda dentro") : e.hold === !1 ? nxV3T("left", "já saiu") : ""}</em><i>${nxWlAgo(e.last)}</i></li>`).join("")}</ul>${n.t ? `<button type="button" class="b" data-open="t:${n.t.id}" data-nav>${nxV3T("OPEN THE TOKEN ›", "ABRIR O TOKEN ›")}</button>` : ""}</section>`;
  a.innerHTML = `<section><h3>${nxV3T("PLAYING", "PASSANDO")}</h3><p class="nxnu-now"></p></section>${card}<section><h3>${nxV3T("WHERE THEY MET", "ONDE SE ENCONTRARAM")}<small>${nxV3T("two or more in 6 hours", "duas ou mais em 6 horas")}</small></h3>${NXNU.hot.length ? `<ol>${NXNU.hot.slice(0, n ? 2 : 5).map(nxNuHot).join("")}</ol>` : `<p>${nxV3T("No token with two wallets in the last 6 hours. When it happens, the synapse burns here.", "Nenhum token com duas carteiras nas últimas 6 horas. Quando acontecer, a sinapse acende aqui.")}</p>`}
    ${!n && NXNU.met.length ? `<h4>${nxV3T("EARLIER", "MAIS CEDO")}</h4><ul class="m">${NXNU.met.slice(0, NXNU.hot.length ? 2 : 4).map(t => `<li><button type="button" data-nxnu="${t.a}"><b>${_(nxNuSym(t))}</b><span>${t.mw.map(a => ee.find(w => w.full === a)).filter(Boolean).sort((x, y) => x.rank - y.rank).map(w => "#" + w.rank).join(" ")}</span><i>${nxWlAgo(t.mt)}</i></button></li>`).join("")}</ul>` : ""}</section>
    ${!n ? nxNuBusy() : ""}
    <section class="k"><p><i class="r"></i>Robinhood <i class="s"></i>Base</p><p><i class="u"></i>${nxV3T("bought", "comprou")} <i class="v"></i>${nxV3T("sold", "vendeu")} <i class="g"></i>${nxV3T("still holds", "ainda segura")}</p><p class="n">${nxV3T("Not a buy signal. The pauses between trades are shortened.", "Não é sinal de compra. As pausas entre as operações são encurtadas.")}</p></section>`;
  nxNuNow();
}
self.nxNuOpen = nxNuOpen;
// the way in from the live activity (tablets have no TVs)
function nxNuGo() { return `<button type="button" class="nxnu-go" data-nxnu-go><i></i><span><b>${nxV3T("SEE IT AS NEURONS", "VER COMO NEURÔNIOS")}</b><small>${nxV3T("each trade, one pulse, in its real order", "cada operação, um pulso, na ordem real")}</small></span><em>›</em></button>`; }
document.addEventListener("click", ev => { ev.target.closest && ev.target.closest("[data-nxnu-go]") && nxNuOpen(); });
self.nxNuDbg = k => k ? NXNU.dr && NXNU.dr.G.at(k) : ({on: NXNU.on, first: NXNU.hot[0] && NXNU.hot[0].a, ev: NXNU.ev.length, W: NXNU.W.length, act: NXNU.W.filter(w => w.n).length, T: NXNU.T.length, E: NXNU.E.length, hot: NXNU.hot.map(t => [nxNuSym(t), t.b6.size, t.still]), tt: NXNU.tt, i: NXNU.i, fire: NXNU.fire.length, sel: NXNU.sel && NXNU.sel.k});
if (/^#neuro/.test(location.hash)) { let n = 0; const go = setInterval(() => { if (nxNuData() || ++n > 40) { clearInterval(go); nxNuOpen(); } }, 500); }

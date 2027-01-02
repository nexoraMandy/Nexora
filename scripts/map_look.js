/*nx-lk*/
// THE LOOK OF THE BUBBLE MAP (26/12/2026, ideas 1 and 3 of the owner's choice), on top of the canvas (map_canvas.js).
//  - NXLK.lg (key logos_tokens): the picture of each token inside its sphere, lit like every sphere of the map, with a halo of the picture's own
//    colour. On TOP TOKENS the ten first are bigger, with a gold ring and their place in a badge; the others are around them.
//  - NXLK.pd (key mapa_podio): on TOP WALLETS the best scores are in the middle (before: the wallets with more tokens), the ten first with their
//    place inside the sphere and a gold ring, every wallet in view when the map opens, names only for the ten (the others under the mouse or with
//    zoom). A wallet or a token that is open fills the frame too (nxLkGal), with its names under the bubbles, in a size one can read. When a wallet of the map buys, its bubble sends out rings and says what it bought, how much and how long ago.
// THE PLACES ARE WORKED OUT IN PIXELS OF THE FRAME (nxLkPlace), so the map fills a wide frame and the tall frame of a phone alike; the same list in the
// same frame always gives the same map. A new list or a new size of the frame makes the bubbles glide to their new places.
const NXLK = {lg: /*lg*/0, pd: /*pd*/0, gx: /*lg*/0 || /*pd*/0, gr: null, base: null, sx: 0, sy: 0, sig: "", keep: new Map(), pg: new Map(), order: [], gl: new Map(), q: [], pl: null, seen: null, at: 0, W: 0, H: 0, to: 0};
function nxLkOn(v) { return NXCV.on ? v === "wallets" ? NXLK.pd : v === "tokens" ? NXLK.lg : 0 : 0 }
// how big a bubble is by its place, in px of a frame of 631 × 500
function nxLkSize(v, i, n, obs) {
  if (v === "tokens") return i === 0 ? 37 : i < 3 ? 32 : i < 6 ? 28 : i < 10 ? 25 : obs ? 15 : 17.5;
  return obs ? n > 60 ? 9.5 : 11.5 : i === 0 ? 31 : i < 3 ? 27 : i < 10 ? 21.5 : i < 30 ? 14.5 : 11;
}
function nxLkList(v) {
  if (v === "tokens") return nxV3MapList().map(t => je[t.id]).filter(n => n && n.to > 0);
  return ee.map(w => je[w.id]).filter(n => n && n.to > 0).sort((a, b) => a.d.rank - b.d.rank);
}
// pushed apart until no two touch, each one keeping free the room of its name, inside the frame and off the zoom buttons. A[0] keeps the middle; the
// first tp hold their ground against the others
function nxLkPush(A, W, H, cx, cy, gap, tp, bx, by) {
  const n = A.length;
  let hit = 0;
  // the name of p (a box under it) against the sphere of q, and, once for each pair, against its name
  const word = (p, q, both) => {
    if (!p.lh) return;
    const ty = p.y + p.r + p.lh / 2, ox = Math.max(0, Math.abs(q.x - p.x) - p.lw / 2), oy = Math.max(0, Math.abs(q.y - ty) - p.lh / 2), dd = Math.sqrt(ox * ox + oy * oy), nd = q.r + 4;
    if (dd < nd) { const m = (nd - dd) * .3, sx = Math.sign(q.x - p.x) || 1, sy = Math.sign(q.y - ty) || 1; const wp = p.i < tp && q.i >= tp ? .3 : 1, wq = 2 - wp; ox > oy ? (q.x += sx * m * wq, p.x -= sx * m * wp) : (q.y += sy * m * wq, p.y -= sy * m * wp); hit = 1; }
    if (q.lh && both) { const uy = q.y + q.r + q.lh / 2, hx = (p.lw + q.lw) / 2 + 4 - Math.abs(q.x - p.x), hy = (p.lh + q.lh) / 2 + 1 - Math.abs(uy - ty);
      if (hx > 0 && hy > 0) { hit = 1; if (hx < hy) { const s = Math.sign(q.x - p.x) || 1; q.x += s * hx * .25; p.x -= s * hx * .25; } else { const s = Math.sign(uy - ty) || 1; q.y += s * hy * .25; p.y -= s * hy * .25; } } }
  };
  for (let z = 0; z < 460; z++) {
    hit = 0;
    for (let i = 0; i < n; i++) {
      const a = A[i];
      for (let j = i + 1; j < n; j++) {
        const b = A[j];
        let dx = b.x - a.x, dy = b.y - a.y, need = a.r + b.r + gap;
        if (Math.abs(dx) < need + 60 && Math.abs(dy) < need + 60) {
          const d = Math.sqrt(dx * dx + dy * dy) || .01;
          if (d < need) { const m = (need - d) / d, wa = i < tp && j >= tp ? .16 : .5; a.x -= dx * m * wa; a.y -= dy * m * wa; b.x += dx * m * (1 - wa); b.y += dy * m * (1 - wa); hit = 1; }
          word(a, b, 1); word(b, a, 0);
        }
      }
      if (!i) { a.x += (cx - a.x) * .3; a.y += (cy - a.y) * .3; }
      const sd = Math.max(a.r, a.lw / 2) + 5;
      a.x = Math.min(W - sd, Math.max(sd, a.x)); a.y = Math.min(H - a.r - a.lh - 6, Math.max(a.r + 8, a.y));
      if (bx) { const nx = Math.min(a.x, bx), ny = Math.max(a.y + a.lh * .7, by), d = Math.hypot(a.x - nx, a.y + a.lh * .7 - ny); if (d < a.r + 4) { a.x > bx - 30 ? a.x += (a.r + 4 - d) * .6 : a.y -= (a.r + 4 - d) * .6; hit = 1; } }
    }
    if (!hit && z > 2) break;
  }
}
function nxLkPlace(snap) {
  const S = NXCV, L = NXLK, v = ut.view, W = S.gw || 631, H = S.gh || 500, k = Math.min(W / 1e3, H / 560), N = nxLkList(v), n = N.length, slim = W < 520;
  L.W = W; L.H = H; L.order = N; L.sx = Math.max(0, (W / k - 1e3) / 2); L.sy = Math.max(0, (H / k - 560) / 2);
  // what else the site expects from an arrangement of the bubbles (galaxy_physics.js, nxRelax)
  NXPH.dg = NXPH.cand = null; NXPH.L = N; NXPH.on = 0;
  for (const id in je) { const e = je[id]; e.px = e.py = e.vx = e.vy = 0; e.pk = 0; e.nm = 0; e.fm = 1; e.far = 0; }
  if (!n) return;
  // (wallets: the ones under observation of Solana come after the last with a place, small, with no number and no name until the mouse or the zoom asks)
  const top = v === "tokens" ? nxV3RadarList(100).length : N.filter(e => !e.d.off).length, all = v === "tokens" || n <= 24, sig = v + W.toFixed(0) + "x" + H.toFixed(0) + top + N.map(e => e.id).join();
  let P = L.keep.get(sig);
  if (!P) {
    const s0 = Math.max(slim ? .74 : .8, Math.min(1.45, Math.sqrt(W * H / 315500))), A = N.map((e, i) => {
      const obs = i >= top, r = nxLkSize(v, i, n, obs) * s0, nm = v === "tokens" || (all || i < 10) && !obs, f = (slim ? 9.5 : 11) * (i < 10 ? 1.27 : 1);
      return {i, r, nm, lh: nm ? v === "tokens" ? 1.25 * f + 3 : 2.3 * f + 3 : 0, lw: nm ? v === "tokens" ? Math.min(9, String(e.d.sym).length) * .5 * f + 6 : 5.7 * f : 0, x: 0, y: 0};
    });
    // too many for the frame: all of them a little smaller
    let area = 0; for (const a of A) area += Math.PI * (a.r + 7) * (a.r + 7) + a.lh * 40;
    const f = Math.min(1, Math.sqrt((slim && v === "tokens" ? .6 : .74) * W * H / area)); if (f < 1) for (const a of A) a.r *= f;
    const cx = W / 2, cy = H / 2 - (slim ? 4 : 8), gap = slim ? 7 : 11;
    if (v === "tokens") {
      const m1 = Math.min(9, n - 1), m2 = n - 1 - m1;
      A.forEach((a, i) => {
        if (!i) { a.x = cx; a.y = cy; return; }
        if (i <= m1) { const t = -1.2 + (i - 1) / m1 * 6.2832; a.x = cx + Math.cos(t) * W * (slim ? .245 : .2); a.y = cy + Math.sin(t) * H * (slim ? .25 : .215); return; }
        const j = i - 1 - m1, o = j % 2, t = j / m2 * 6.2832 + .3; a.x = cx + Math.cos(t) * W * (o ? .42 : slim ? .37 : .335); a.y = cy + Math.sin(t) * H * (o ? slim ? .43 : .4 : slim ? .385 : .345);
      });
    } else {
      // the first in the middle, four around it, five further out, and the rest like the seeds of a sunflower, outwards by score
      const w1 = n > 24 ? 1 : n > 12 ? .86 : .72, in4 = Math.min(4, n - 1), in5 = Math.min(5, n - 1 - in4), m = n - 1 - in4 - in5;
      A.forEach((a, i) => {
        if (!i) { a.x = cx; a.y = cy; return; }
        let q, t, y = 1;
        if (i <= in4) { q = .235; t = -.62 + (i - 1) / in4 * 6.2832; y = 1.16; }
        else if (i <= in4 + in5) { q = .37; t = -1.5708 + (i - 1 - in4) / in5 * 6.2832; y = .96; }
        else { const z = i - 1 - in4 - in5; q = .5 * Math.sqrt(.12 + .88 * (z + .5) / m); t = z * 2.39996 + .9; }
        a.x = cx + Math.cos(t) * q * W * w1; a.y = cy + Math.sin(t) * q * H * w1 * y;
      });
    }
    nxLkPush(A, W, H, cx, cy, gap, 10, slim ? H > W ? 178 : 0 : 172, H - (slim ? H > W ? 42 : 0 : 52));
    P = A.map(a => [a.x, a.y, a.r]);
    L.keep.size > 14 && L.keep.delete(L.keep.keys().next().value);
    L.keep.set(sig, P);
  }
  N.forEach((e, i) => {
    const [x, y, r] = P[i];
    e.tx = 500 + (x - W / 2) / k; e.ty = 280 + (y - H / 2) / k; e.ts = r / (k * e.r * (e.k === "w" ? 1 : .8));
    e.pk = i < 10 && i < top ? i + 1 : 0; e.nm = (v === "tokens" || i < top) && (all || e.pk) ? 1 : 0; e.fm = e.pk ? v === "tokens" ? 1.27 : 1.16 : 1; e.fa = v === "wallets" && i >= 30 ? .82 : 1;
    if (snap) { e.x = e.tx; e.y = e.ty; e.s = e.ts; e.wx = null; }
  });
  L.sig = sig; S.lbQ = 1;
}
// ONE WALLET OR ONE TOKEN OPEN: the same bubbles, with the angle the site gave each one, on a ring as big as the frame allows. In a frame taller than
// it is wide (a phone, the tall panel of a token) the ring turns: what was at the sides goes up and down.
function nxLkTxt(e) {
  if (e.t1 == null) {
    const ch = e.g && e.g.children, tx = el => el ? el.textContent.replace(/\s+/g, " ").trim() : "";
    e.t1 = tx(ch && ch[0]); e.t2 = tx(ch && ch[1]); e.al = e.g && e.g.classList.contains("al") ? 1 : 0;
  }
  if (e.tw == null || e.tg !== NXCV.gen) { e.tw = Math.max(nxCvMeas(e.t1, 1, 500, .05) * 16, nxCvMeas(e.t2, 2, 400, .1) * 11); e.wa = Math.max(nxCvMeas(e.t1, 1, 500, .05), nxCvMeas(e.t2, 2, 400, .04) * .8); e.tg = NXCV.gen; }
  return e;
}
function nxLkF() { return (NXCV.gw || 631) < 520 ? 12 : 13.5 }
function nxLkGal(again, snap) {
  const S = NXCV, L = NXLK, C = je[ut.id], W = S.gw || 631, H = S.gh || 500;
  if (!L.gx || !C || !(C.to > 0)) return false;
  if (!again) { const o = []; for (const id in je) { const e = je[id]; if (e.k !== C.k && e.to > 0) o.push([e, e.tx - C.tx, e.ty - C.ty, e.r * e.ts / (C.r * C.ts)]); } L.base = {id: C.id, v: ut.view, o}; }
  if (!L.base || L.base.id !== C.id || L.base.v !== ut.view) return false;
  const B = L.base.o, n = B.length, k = Math.min(W / 1e3, H / 560), slim = W < 520, tall = H > W * .92, f = nxLkF(), bar = X("#nxgal"), low = slim ? 6 : bar && bar.offsetHeight ? bar.offsetHeight + 12 : 52;
  L.W = W; L.H = H; L.sx = Math.max(0, (W / k - 1e3) / 2); L.sy = Math.max(0, (H / k - 560) / 2);
  // the second ring (map_web.js): what the bubbles of this one are linked to
  const web = typeof nxWbPick === "function", G = web ? nxWbPick(C, B.map(b => b[0]), W, H - low) : [], m = G.length;
  web && nxWbSet(G, B.map(b => b[0]));
  NXPH.dg = NXPH.cand = null; NXPH.on = 0; NXPH.L = [C, ...B.map(b => b[0]), ...G.map(g => g.n)];
  for (const id in je) { const e = je[id]; e.px = e.py = e.vx = e.vy = 0; }
  // (the MAP | PRICE switch of a token sits at the top left)
  L.bh = bar ? bar.offsetHeight : 0;
  const up = X("#nxpxs") && ut.view === "token" ? m ? slim ? 60 : 50 : 40 : 0, H2 = H - low - up, r0 = Math.max(slim ? 27 : 32, Math.min(62, .095 * Math.sqrt(W * H2))) * (n > 24 ? .8 : 1) * (m ? .82 : 1), by = new Map(Qe.map(e => [e.n, nxLkTxt(e)])),
    mx = Math.max(1, ...B.map(b => Math.abs(b[1]))), my = Math.max(1, ...B.map(b => Math.abs(b[2]))), cx = W / 2, cy = H2 / 2 - (n ? 4 : 14);
  const A = [{i: 0, r: r0, lw: 104, lh: 2.35 * f + 6 + r0 * (C.k === "w" ? .16 : .42), x: cx, y: cy}];
  B.forEach((b, i) => { const e = by.get(b[0]); A.push({i: i + 1, r: Math.max(slim ? 9 : 10, r0 * Math.min(.74, b[3] * (n <= 8 ? 1.1 : 1))), lw: (e ? e.wa : 5) * f + 6, lh: (nxLkOne(e, slim, m) ? 1 : 1.95) * f + 5, x: 0, y: 0}); });
  const f2 = m ? nxWbF() : 0;
  G.forEach((g, j) => { const co = g.up.length; A.push({i: 1 + n + j, r: (slim ? 6.5 : 8) + Math.min(slim ? 3 : 4.5, 1.5 * (co - 1)), lw: nxCvMeas(g.n.wt1 + (co > 1 ? "  ×" + co : ""), 1, 500, .04) * f2 + 5, lh: 1.15 * f2 + 3, x: 0, y: 0}); });
  let area = 0; for (const a of A) area += Math.PI * (a.r + 8) * (a.r + 8) + a.lh * a.lw;
  const q = Math.min(1, Math.sqrt((m ? .7 : .8) * W * H2 / area)); if (q < 1) A.forEach((a, i) => { a.r *= i > n ? 1 : i ? Math.max(.6, q) : Math.max(.75, q); });
  const w1 = m ? n < 5 ? .5 : n < 9 ? .56 : n < 13 ? .62 : .7 : n < 4 ? .74 : n < 9 ? .86 : 1, lwm = Math.max(40, ...A.slice(1, 1 + n).map(a => Math.max(a.lw / 2, a.r))), ax = (W / 2 - lwm - 8) * w1, ay = (H2 / 2 - 44) * w1;
  B.forEach((b, i) => {
    const u = b[1] / mx, v = b[2] / my, d = Math.min(1, Math.hypot(u, v) / (Math.abs(b[1]) >= mx * .999 || Math.abs(b[2]) >= my * .999 ? Math.max(1, Math.hypot(u, v)) : 1)), t = n < 2 ? (tall ? 1.5708 : 0) : Math.atan2(v, u) + (tall ? 1.5708 : 0), a = A[i + 1];
    a.x = cx + Math.cos(t) * d * ax; a.y = cy + Math.sin(t) * d * ay - a.lh * .3; a.t = t;
    // (with the second ring the first one is closer: never over the one in the middle, nor over its name, nor the name of one over it)
    const o = A[0]; for (let z = 0; m && z < 16; z++) {
      const X0 = a.x - cx, Y0 = a.y - cy, ny = o.r + o.lh / 2, hx = Math.max(0, Math.abs(X0) - o.lw / 2), hy = Math.max(0, Math.abs(Y0 - ny) - o.lh / 2), ly = a.y + a.r + a.lh - cy;
      if (Math.hypot(X0, Y0) > o.r + a.r + 12 && Math.hypot(hx, hy) > a.r + 5 && !(Y0 < 0 && Math.hypot(Math.max(0, Math.abs(X0) - a.lw / 2), Math.max(0, -ly)) < o.r + 5)) break;
      a.x += Math.cos(t) * 9; a.y += Math.sin(t) * 9;
    }
  });
  const bx = W / 2 - 34, by2 = H2 / 2 - 22;
  if (m) {
    nxWbTurn(G, A.slice(1, 1 + n).map(a => a.t));
    G.forEach((g, j) => { const a = A[1 + n + j]; a.x = cx + Math.cos(g.a) * bx * g.in; a.y = cy + Math.sin(g.a) * by2 * g.in - a.lh * .3; });
  }
  // (the places of a view that was already open are kept: pushing 40 bubbles apart takes some milliseconds on a phone)
  const key = [C.id, W.toFixed(0), H2.toFixed(0), ...B.map(b => b[0].id), "/", ...G.map(g => g.n.id), ...A.map(a => a.r.toFixed(1) + "," + a.lw.toFixed(0))].join(), P0 = L.pg.get(key);
  if (P0) A.forEach((a, i) => { [a.x, a.y] = P0[i]; });
  else { nxLkPush(A, W, H2, cx, cy, slim ? 7 : 12, 1, 0, 0); L.pg.size > 23 && L.pg.delete(L.pg.keys().next().value); L.pg.set(key, A.map(a => [a.x, a.y])); }
  L.gr = m ? [bx / k, by2 / k, 500 + (cx - W / 2) / k, 280 + (cy + up - H / 2) / k, ax / bx] : [ax / k, ay / k, 500 + (cx - W / 2) / k, 280 + (cy + up - H / 2) / k];
  A.forEach(a => { a.y += up; });
  [C, ...B.map(b => b[0]), ...G.map(g => g.n)].forEach((e, i) => {
    const a = A[i]; e.tx = 500 + (a.x - W / 2) / k; e.ty = 280 + (a.y - H / 2) / k; e.ts = a.r / (k * e.r * (e.k === "w" ? 1 : .8));
    if (snap) { e.x = e.tx; e.y = e.ty; e.s = e.ts; e.wx = null; }
  });
  return true;
}
// on a phone, with the second ring around it, a token that was only traded has its name alone (its line is already dashed)
function nxLkOne(e, slim, m) { return slim && m && e && !e.al && e.n.k === "t" }
// the row of buttons under the map took one line more or less (another wallet, another language): the bubbles make room for it
function nxLkBar() {
  const L = NXLK, b = X("#nxgal");
  if (!L.gx || !L.base || !b || dt(ut.view) || (NXCV.gw || 0) < 520 || Math.abs(b.offsetHeight - (L.bh || 0)) < 4) return;
  nxLkGal(1) && (nxCvWake(400), NXCV.dirty = 1, nxCvKick());
}
// the name of a bubble of the ring, under it, and what it does there (how much of the wallet, only traded, already left…)
function nxLkTag(c, e, k, ox, oy, al, lit, still, qf) {
  const S = NXCV, n = e.n, f = nxLkF(), R = n.r * n.s * k * (n.k === "t" ? .8 : 1) * (n.ch || 1), w = nxLkTxt(e).wa * f, x = Math.max(w / 2 + 4, Math.min(S.W - w / 2 - 4, ox + n.dx * k)), y = oy + n.dy * k + R + f * .82, hc = "rgba(3,5,16,.88)";
  let tu = 1, busy = 0;
  if (!lit) for (const u of S.ui) if (x - w / 2 < u[2] && x + w / 2 > u[0] && y - f * .6 < u[3] && y + f * 1.4 > u[1]) { tu = 0; break; }
  e.cu == null && (e.cu = tu);
  if (e.cu !== tu) { e.cu += (tu - e.cu) * qf; Math.abs(tu - e.cu) > .02 ? busy = 1 : e.cu = tu; }
  if (e.cu < .03) return busy;
  nxCvSay(c, e.t1, 1, 500, f, .05, lit ? "#fff" : "#eef2ff", hc, 3.2, x, y, .5, al * e.cu, still);
  (lit || !nxLkOne(e, S.W < 520, typeof NXWB !== "undefined" && NXWB.F.length)) && nxCvSay(c, e.t2, 2, 400, f * .8, .04, e.al ? "#ffd8ac" : "rgba(176,192,236,.95)", hc, 3, x, y + f * 1.04, .5, al * e.cu, still);
  return busy;
}
// the frame has another size (the window, a phone turned, the first measure of the page)
function nxLkFit() {
  const S = NXCV, L = NXLK;
  const gal = !nxLkOn(ut.view) && L.gx && S.on && !dt(ut.view);
  if (!gal && !nxLkOn(ut.view) || Math.abs(S.gw - L.W) < 2 && Math.abs(S.gh - L.H) < 2) return;
  const first = !L.n0; L.n0 = 1;
  // (the first drawing of the page came before the canvas: the map opens with everything in view, and with its own legend)
  if (first) { NXvb = [0, 0, 1000, 560]; nxSetVB(); typeof H === "function" && H(); }
  clearTimeout(L.to);
  const go = () => { if (nxLkOn(ut.view)) nxLkPlace(first || j); else if (!nxLkGal(1, first || j)) return; nxCvWake(400); S.dirty = 1; nxCvKick(); };
  first || !L.at || performance.now() - L.at > 250 ? (L.at = performance.now(), go()) : L.to = setTimeout(() => { L.at = performance.now(); go(); }, 160);
}
// how far the map goes beyond the drawing area of the site (1000 × 560) in a frame of another shape: the drag and the zoom reach it (nxClampV)
function nxLkOver(i) { return NXCV.on && (nxLkOn(ut.view) || NXLK.gx && !dt(ut.view)) ? i ? NXLK.sy : NXLK.sx : 0 }
// ---- pictures
function nxLkPic(n) {
  const p = NXLK.lg && n.k === "t" ? nxLgPic(n.d) : null;
  if (p && !p.sp && NXCV.pq >= 4) { NXCV.more = 1; return null; }
  return p;
}
// the pictures of the tokens of the list, asked for while nobody is in a hurry, so that TOP TOKENS opens with them
function nxLkWarm() {
  const o = navigator.connection || {};
  if (!NXLK.lg || o.saveData || /2g|3g/.test(o.effectiveType || "")) return;
  const L = nxV3RadarList(60);
  let i = 0, n = 0;
  const go = () => { if (document.hidden) return setTimeout(go, 3000); if (performance.now() > (self.nxHotT || 0) + 400) { const p = nxLgPic(L[i]); if (p) { nxLgCol(p); i++; n = 0; } else if (++n > 6) { i++; n = 0; } i + 1 < L.length && nxLgPic(L[i + 1]); i + 2 < L.length && nxLgPic(L[i + 2]); } i < L.length && setTimeout(go, 90); };
  go();
}
// the picture of a token as a sphere: light from the top left, a darker edge. Drawn once per size, like every sphere (nxCvSpr)
// (no more than 4 new ones per frame, 27/12/2026: the map of the tokens has 40, and all of them at once was a stop; one that waits
// shows its letters, or the size it already had)
function nxLkSpr(p, rpx) {
  let b = 16; while (b < rpx && b < 256) b *= 2;
  const key = p.u + ":" + b, S = NXCV; let s = S.spr.get(key);
  if (!s && S.pq >= 4 && p.sp) { S.more = 1; return p.sp; }
  if (!s) {
    S.pq = (S.pq || 0) + 1; nxLgCol(p);
    const Z = 2 * b + 4, m = Z / 2, cv = document.createElement("canvas"); cv.width = cv.height = Z;
    const c = cv.getContext("2d"); c.imageSmoothingQuality = "high";
    c.beginPath(); c.arc(m, m, b, 0, 6.2832); c.fillStyle = "#0b1130"; c.fill(); c.save(); c.clip();
    c.drawImage(p.img, m - b, m - b, 2 * b, 2 * b);
    let g = c.createRadialGradient(m, m, b * .55, m, m, b); g.addColorStop(0, "rgba(2,4,16,0)"); g.addColorStop(1, "rgba(2,4,16,.55)"); c.fillStyle = g; c.fillRect(0, 0, Z, Z);
    g = c.createRadialGradient(m - b * .38, m - b * .5, 0, m - b * .38, m - b * .5, b * .95); g.addColorStop(0, "rgba(255,255,255,.4)"); g.addColorStop(.45, "rgba(255,255,255,.07)"); g.addColorStop(1, "rgba(255,255,255,0)"); c.fillStyle = g; c.fillRect(0, 0, Z, Z);
    c.restore();
    s = {cv, f: m / b}; S.spr.set(key, s);
  }
  return p.sp = s;
}
function nxLkGlow(col) {
  const key = col.join(); let s = NXLK.gl.get(key);
  if (!s) {
    const Z = 96, c = (s = document.createElement("canvas"), s.width = s.height = Z, s.getContext("2d")), g = c.createRadialGradient(Z / 2, Z / 2, 0, Z / 2, Z / 2, Z / 2);
    g.addColorStop(0, `rgba(${key},.62)`); g.addColorStop(.5, `rgba(${key},.24)`); g.addColorStop(1, `rgba(${key},0)`); c.fillStyle = g; c.fillRect(0, 0, Z, Z); NXLK.gl.set(key, s);
  }
  return s;
}
// the wallets of the podium: a light from behind at the bottom right, part of the picture of the sphere (nxCvSpr)
function nxLkRim(c, m, b, id) {
  if (!NXLK.pd || !/^g[WB]/.test(id)) return;
  c.save(); c.beginPath(); c.arc(m, m, b, 0, 6.2832); c.clip();
  const g = c.createRadialGradient(m - b * .3, m - b * .36, b * .95, m - b * .3, m - b * .36, b * 1.5); g.addColorStop(0, "rgba(255,255,255,0)"); g.addColorStop(1, id === "gWr" ? "rgba(110,255,190,.6)" : id === "gWk" ? "rgba(190,150,255,.65)" : "rgba(140,170,255,.7)");
  c.fillStyle = g; c.fillRect(m - b, m - b, 2 * b, 2 * b); c.restore();
}
// ---- what the ten first have over the sphere, and the letters of a token without a picture. x, y, R in px; al = how much of the bubble shows
function nxLkOver10(c, n, x, y, R, al, v, k, rest, lg) {
  const w = n.k === "w", pk = n.pk && nxLkOn(v) ? n.pk : 0;
  if (NXLK.gx && n.id === ut.id && !dt(v) && al > .02) {
    // the one in the middle: a wallet with its place inside, a token with its picture; the name under it, bigger than the others
    const f = nxLkF() * 1.3, yy = y + R + (w ? R * .16 : R * .42) + f * .78, o = n.cv, hc = "rgba(3,5,16,.88)";
    if (w) { nxCvSay(c, n.d.off ? "OBS" : String(n.d.rank), 1, 500, R * (n.d.off ? .56 : .92), 0, "#fff", "rgba(3,5,16,.55)", R * .1, x, y + R * .05, .5, al, rest); nxCvSay(c, nxV3S(n.d), 2, 400, f * .78, .06, "#ffd6a6", hc, 3, x, yy + f * 1.04, .5, al, rest); }
    nxCvSay(c, o.t1, 1, 500, f, .05, !w && o.st !== NXCVK.tok ? o.st.tx : "#fff", hc, 3.4, x, yy, .5, al, rest);
  }
  if (!w && NXLK.lg && !lg && R > 7) nxCvSay(c, nxLgIni(n.d), 1, 500, R * .82, .02, "#cfe0ff", "", 0, x, y + R * .04, .5, al * .95 * (1 - (n.ct || 0)), rest);
  if (!pk || al < .02) return;
  if (w) {
    c.globalAlpha = al; c.strokeStyle = "rgba(255,214,166,.95)"; c.lineWidth = Math.max(1.1, R * (pk < 4 ? .066 : .055));
    c.beginPath(); c.arc(x, y, R + Math.max(2.4, R * .13), 0, 6.2832); c.stroke();
    if (pk < 4) { c.globalAlpha = al * .36; c.lineWidth = Math.max(.8, R * .034); c.beginPath(); c.arc(x, y, R + Math.max(5, R * .31), 0, 6.2832); c.stroke(); }
    nxCvSay(c, String(pk), 1, 500, R * .95, 0, "#fff", "rgba(3,5,16,.55)", R * .12, x, y + R * .05, .5, al, rest);
    return;
  }
  if (pk < 4) { c.globalAlpha = al * .36; c.strokeStyle = "rgba(255,214,166,1)"; c.lineWidth = Math.max(.8, R * .03); c.beginPath(); c.arc(x, y, R + Math.max(4, R * .17), 0, 6.2832); c.stroke(); }
  const b = Math.max(7.6, R * .33), bx = x + R * .74, by = y - R * .74;
  c.globalAlpha = al; c.fillStyle = "#ffd6a6"; c.beginPath(); c.arc(bx, by, b, 0, 6.2832); c.fill(); c.strokeStyle = "#0a1030"; c.lineWidth = Math.max(1.4, b * .17); c.stroke();
  nxCvSay(c, String(pk), 1, 600, b * 1.22, 0, "#23160a", "", 0, bx, by + b * .06, .5, al, rest);
}
// ---- A WALLET OF THE MAP BOUGHT: the newest buys of the live activity (radar-wallets.yml), one at a time. Only tokens of the site, the same rule as
// the live list, and always with how long ago it was. It is what happened, not a signal.
function nxLkLive() {
  const L = NXLK, d = nxV3Act.data;
  if (!L.pd || !d || !Array.isArray(d.events)) return;
  const now = Date.now() / 1e3, first = !L.seen, by = Object.fromEntries(te.map(t => [t.full, t])), got = new Map();
  L.seen = L.seen || new Set();
  for (const e of d.events) {
    if (L.seen.has(e.tx)) continue;
    L.seen.add(e.tx);
    const t = by[e.token], w = nxV3WalletOf(e.wallet);
    if (e.side !== "buy" || !w || !t || !(e.usd >= 1) || now - e.at > (first ? 6 * 3600 : 1800) || nxV3LiveFail(t) || (nxV3Rej(t) || {}).k) continue;
    const key = w.id + t.id, g = got.get(key) || {w: w.id, t, usd: 0, at: 0};
    g.usd += e.usd; g.at = Math.max(g.at, e.at); got.set(key, g);
  }
  // when the page opens: the three last ones; later: the new ones, the latest last
  L.q.push(...[...got.values()].sort((a, b) => b.at - a.at).slice(0, first ? 3 : 6).reverse());
  L.q.splice(0, Math.max(0, L.q.length - 8));
  nxLkNext();
}
function nxLkNext() {
  const L = NXLK;
  clearTimeout(L.nt);
  if (L.pl || !L.q.length) return;
  // nobody is looking at the wallets now: it waits
  if (ut.view !== "wallets" || nxCvOff() || document.documentElement.classList.contains("nxhold")) { L.nt = setTimeout(nxLkNext, 2500); return; }
  const e = L.q.shift(), n = je[e.w];
  if (!n || !(n.to > 0)) return nxLkNext();
  L.pl = {n, t: e.t, t0: performance.now(), s1: nxV3T("BOUGHT ", "COMPROU ") + e.t.sym, s2: nxV3Usd(Math.round(e.usd)) + " · " + nxV3Ago(e.at), at: -1};
  NXLK.lg && nxLgPic(e.t); NXCV.dirty = 1; nxCvKick();
}
// draws the buy that is showing; says whether there is one
function nxLkBeat(c, t) {
  const L = NXLK, p = L.pl, S = NXCV;
  if (!p) return 0;
  const a = performance.now() - p.t0, D = 5400, n = p.n, end = () => { L.pl = null; L.nt = setTimeout(nxLkNext, 900); return 0; };
  if (a > D || ut.view !== "wallets" || !(n.to > 0) || n.dx == null) return end();
  const k = S.k, x = S.ox + n.dx * k, y = S.oy + n.dy * k, R = n.r * n.s * k * (n.ch || 1), sh = Math.min(1, a / 260, (D - a) / 420), e = 1 - Math.pow(1 - Math.min(1, a / 320), 3);
  if (x < -R || y < -R || x > S.W + R || y > S.H + R) return 1;
  c.lineWidth = 2;
  for (let i = 0; i < 3; i++) {
    const q = j ? (i + 1) / 3.4 : ((a / 1500 + i / 3) % 1);
    c.globalAlpha = sh * .85 * Math.pow(1 - q, 1.4); c.strokeStyle = "#78ffbe"; c.beginPath(); c.arc(x, y, R * (1.08 + 1.5 * q) + 3 * q, 0, 6.2832); c.stroke();
  }
  // the words: beside the bubble, on the side where they cover fewer others (chosen once)
  const f = S.W < 520 ? 13 : 15, w1 = nxCvMeas(p.s1, 1, 500, .06) * f, w2 = nxCvMeas(p.s2, 2, 400, 0) * f * .72, pic = nxLkPic({k: "t", d: p.t}), ic = 2.0 * f, W = Math.max(w1, w2) + ic + 30, H = 2.75 * f,
    at = [[x + R + 14, y - H / 2], [x - R - 14 - W, y - H / 2], [x - W / 2, y - R - 14 - H], [x - W / 2, y + R + (n.nm && n.cl ? n.cl.h + 8 : 14)]], fit = q => q[0] > 5 && q[0] + W < S.W - 5 && q[1] > 5 && q[1] + H < S.H - 5;
  if (p.at < 0 || !fit(at[p.at])) {
    let best = 1e9;
    at.forEach((q, i) => {
      let s = fit(q) ? 0 : 50;
      for (const o of et) if (o !== n && o.to > 0 && o.dx != null) { const ax = S.ox + o.dx * k, ay = S.oy + o.dy * k, nx = Math.max(q[0], Math.min(ax, q[0] + W)), ny = Math.max(q[1], Math.min(ay, q[1] + H)); Math.hypot(nx - ax, ny - ay) < o.r * o.s * k + 3 && (s += o.pk ? 4 : 1); }
      // and the names of the ten first (its own too)
      for (const o of et) if (o.pk && o.cl && o.cl.a > .5 && o.cl.bx < q[0] + W && o.cl.bx + o.cl.w > q[0] && o.cl.by < q[1] + H && o.cl.by + o.cl.h > q[1]) s += 3;
      s < best && (best = s, p.at = i);
    });
  }
  let [X0, Y0] = at[p.at];
  X0 = Math.max(5, Math.min(S.W - W - 5, X0)); Y0 = Math.max(5, Math.min(S.H - H - 5, Y0)); X0 += (p.at === 0 ? -1 : p.at === 1 ? 1 : 0) * 10 * (1 - e); Y0 += (p.at === 2 ? 1 : p.at === 3 ? -1 : 0) * 10 * (1 - e);
  c.globalAlpha = sh; c.fillStyle = "rgba(7,12,34,.96)"; c.strokeStyle = "rgba(120,255,190,.62)"; c.lineWidth = 1.2; c.beginPath(); c.roundRect ? c.roundRect(X0, Y0, W, H, H / 2) : c.rect(X0, Y0, W, H); c.fill(); c.stroke();
  const ix = X0 + 7 + ic / 2, iy = Y0 + H / 2;
  if (pic) { const s = nxLkSpr(pic, ic / 2 * S.dpr), z = ic / 2 * s.f; c.drawImage(s.cv, ix - z, iy - z, 2 * z, 2 * z); }
  else { c.fillStyle = "#1a2a6c"; c.beginPath(); c.arc(ix, iy, ic / 2, 0, 6.2832); c.fill(); NXLK.lg && nxCvSay(c, nxLgIni(p.t), 1, 500, f * .8, 0, "#cfe0ff", "", 0, ix, iy, .5, sh, 1); }
  nxCvSay(c, p.s1, 1, 500, f, .06, "#eafff4", "", 0, X0 + ic + 15, Y0 + H * .36, 0, sh, 1);
  nxCvSay(c, p.s2, 2, 400, f * .72, 0, "#8ff0c0", "", 0, X0 + ic + 15, Y0 + H * .7, 0, sh, 1);
  c.globalAlpha = 1;
  return 1;
}
self.nxLkDbg = () => ({lg: NXLK.lg, pd: NXLK.pd, W: NXLK.W, H: NXLK.H, sx: +NXLK.sx.toFixed(0), sy: +NXLK.sy.toFixed(0), n: NXLK.order.length, q: NXLK.q.length, now: NXLK.pl ? NXLK.pl.s1 + " " + NXLK.pl.s2 : "", pics: [...(typeof NXLG === "undefined" ? [] : NXLG.by.values())].filter(p => p.ok).length});
self.nxLkTest = (id, sym, usd, ago) => { const w = ee.find(w => w.id === id) || ee[4], t = te.find(t => t.sym === sym) || nxV3RadarList(3)[1] || te[0]; NXLK.q.unshift({w: w.id, t, usd: usd || 247, at: Date.now() / 1e3 - (ago || 180)}); NXLK.pl = null; nxLkNext(); return w.a + " " + t.sym; };
{ const go = () => { Tt || !nxV3Act.data ? setTimeout(go, 1500) : setTimeout(nxLkWarm, 2500); }; setTimeout(go, 1500); }

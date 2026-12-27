/*nx-wb*/
// THE SECOND RING OF AN OPEN TOKEN OR WALLET (27/12/2026, the owner: "o mapa de bolhas no terminal é mais completo, ele mostra mais conexões, de tokens e
// carteiras conectadas, menor"). Around a token: its wallets, and smaller, further out, the other tokens these wallets traded. Around a wallet: its tokens,
// and further out the other wallets of the map that are in them. Only real trades: every line is one the site already has (the e lists of ae and se).
// What several share comes first, in gold, with how many. A click opens it, like any bubble. nxLkGal (map_look.js) gives the room.
const NXWB = {F: [], E: [], of: new Map()};
const nxWbCut = n => n.k === "t" ? String(n.d.sym) : (NXCV.gw || 631) < 520 ? n.d.off ? "OBS" : "#" + n.d.rank : n.d.a;
// B = the ring that is there (nodes). Says who goes further out: [{n, co, up: [indexes in B], w, f}]
function nxWbPick(C, B, W, H) {
  const b = NXWB; for (const n of b.F) { n.far = 0; if (n !== C && !B.includes(n)) n.to = 0; }
  b.F = []; b.E = []; b.of.clear();
  const slim = W < 520, room = Math.round(W * H / (slim ? 6800 : 12000)), cap = Math.max(0, Math.min(slim ? 14 : 26, room - B.length)), key = C.k === "t" ? "t" : "w";
  if (!B.length || cap < 2) return [];
  const near = new Set([C, ...B]), all = new Map();
  B.forEach((n, i) => { for (const e of n.d.e || []) { const o = je[e[key]]; if (!o || near.has(o)) continue; const g = all.get(o) || {n: o, up: [], h: 0}; g.up.push([i, e.rc > .5]); e.rc > .5 && g.h++; all.set(o, g); } });
  // shared by more of them first; then held, then the better place; a rejected token last
  const bad = g => g.n.k === "t" && (nxV3Rej(g.n.d) || {}).k ? 1 : 0, rk = g => g.n.k === "t" ? nxV3Rank(g.n.d) || 900 : g.n.d.rank, L = [...all.values()].sort((x, y) => bad(x) - bad(y) || y.up.length - x.up.length || y.h - x.h || rk(x) - rk(y));
  const out = L.filter(g => g.up.length > 1).slice(0, Math.ceil(cap * .6)), got = new Set(out), mine = B.map(() => 0);
  out.forEach(g => g.up.forEach(u => mine[u[0]]++));
  // the rest one by one, so that every bubble of the ring shows some of what it has
  for (let r = 0; r < 12 && out.length < cap; r++) { let any = 0; B.forEach((n, i) => { if (out.length >= cap) return; if (mine[i] > r) { any = 1; return; } const g = L.find(g => !got.has(g) && g.up.some(u => u[0] === i)); if (g) { got.add(g); out.push(g); g.up.forEach(u => mine[u[0]]++); any = 1; } }); if (!any) break; }
  return out;
}
// where each one starts: on the outer ring, in the direction of what it is linked to, with the same room for all. th = the angle of each bubble of the ring
function nxWbTurn(G, th) {
  const kids = th.map(() => 0), n = G.length, gap = Math.min(n < 7 ? .5 : 9, 6.2832 / n * .93);
  const P = G.map(g => { let x = 0, y = 0; for (const [i] of g.up) { x += Math.cos(th[i]); y += Math.sin(th[i]); } const i = g.up[0][0], q = kids[i]++; return {g, a: Math.atan2(y, x) + (g.up.length > 1 ? 0 : (q % 2 ? 1 : -1) * Math.ceil(q / 2) * .17 + .02)}; }).sort((p, q) => p.a - q.a);
  for (let z = 0; z < 240; z++) { let hit = 0; for (let i = 0; i < n && n > 1; i++) { const p = P[i], q = P[(i + 1) % n], d = q.a + (i === n - 1 ? 6.2832 : 0) - p.a; if (d < gap - .002) { const m = (gap - d) * .26; p.a -= m; q.a += m; hit = 1; } } if (!hit) break; }
  P.forEach((p, i) => { p.g.a = p.a; p.g.in = n > 9 && i % 2 ? .86 : 1; });
}
function nxWbSet(G, B) {
  NXWB.F = G.map(g => g.n);
  G.forEach(g => { const n = g.n; n.far = g.up.length; n.to = 1; n.wt1 = nxWbCut(n); for (const [i, h] of g.up) NXWB.E.push({a: B[i], b: n, h, f: 1}); });
  for (const e of NXWB.E) for (const [p, q] of [[e.a, e.b], [e.b, e.a]]) { const s = NXWB.of.get(p.id) || []; s.push(q.id); NXWB.of.set(p.id, s); }
}
// the lines between the two rings, under everything
function nxWbLines(c, k, ox, oy, hl, dim) {
  let busy = 0;
  if (dt(ut.view)) return 0;
  for (const e of NXWB.E) {
    const a = e.a, b = e.b; if (a.dx == null || b.dx == null) continue;
    const on = hl && hl.has(a.id) && hl.has(b.id), tf = on ? 1 : dim; e.f += (tf - e.f) * .2; Math.abs(tf - e.f) > .02 ? busy = 1 : e.f = tf;
    const al = Math.min(1, a.o, b.o) * e.f; if (al < .03) continue;
    const dx = b.dx - a.dx, dy = b.dy - a.dy, d = Math.hypot(dx, dy) || 1, ra = a.r * a.s, rb = b.r * b.s; if (d <= ra + rb) continue;
    c.globalAlpha = al * (on ? .95 : e.h ? .5 : .34); c.strokeStyle = e.h ? "#ffd6a6" : on ? "#c9d4ff" : "#8fa3ff"; c.lineWidth = on ? 1.5 : 1; c.setLineDash(e.h ? [] : [3, 5]);
    c.beginPath(); c.moveTo(ox + (a.dx + dx / d * ra) * k, oy + (a.dy + dy / d * ra) * k); c.lineTo(ox + (b.dx - dx / d * rb) * k, oy + (b.dy - dy / d * rb) * k); c.stroke();
  }
  c.setLineDash([]); c.globalAlpha = 1;
  return busy;
}
function nxWbF() { return (NXCV.gw || 631) < 520 ? 10 : 11 }
// their names, small, under each one; what several share says how many
function nxWbNames(c, k, ox, oy, hl, still, qf) {
  const S = NXCV; let busy = 0;
  if (dt(ut.view)) return 0;
  for (const n of NXWB.F) {
    if (n.dx == null || !n.vz) continue;
    const lit = hl && hl.has(n.id), f = nxWbF(), R = n.r * n.s * k * (n.k === "t" ? .8 : 1) * (n.ch || 1), s = n.wt1 + (n.far > 1 ? "  ×" + n.far : ""), w = nxCvMeas(s, 1, 500, .04) * f, x = Math.max(w / 2 + 3, Math.min(S.W - w / 2 - 3, ox + n.dx * k)), y = oy + n.dy * k + R + f * .82;
    let tu = 1;
    if (!lit) for (const u of S.ui) if (x - w / 2 < u[2] && x + w / 2 > u[0] && y - f * .6 < u[3] && y + f * .6 > u[1]) { tu = 0; break; }
    n.wu == null && (n.wu = tu); if (n.wu !== tu) { n.wu += (tu - n.wu) * qf; Math.abs(tu - n.wu) > .02 ? busy = 1 : n.wu = tu; }
    const al = Math.min(1, n.o) * (n.cd == null ? 1 : n.cd) * n.wu; if (al < .04) continue;
    nxCvSay(c, s, 1, 500, f, .04, lit ? "#fff" : n.far > 1 ? "#ffdcb2" : "rgba(214,224,255,.92)", "rgba(3,5,16,.88)", 2.8, x, y, .5, al, still);
  }
  c.globalAlpha = 1;
  return busy;
}
function nxWbLeg() { return NXWB.F.length ? [["size", ut.view === "token" ? "OUTER RING = OTHER TOKENS OF THESE WALLETS" : "OUTER RING = OTHER WALLETS IN THESE TOKENS"]] : [] }
self.nxWbDbg = () => ({n: NXWB.F.length, e: NXWB.E.length, held: NXWB.E.filter(e => e.h).length, shared: NXWB.F.filter(n => n.far > 1).length, L: NXWB.F.map(n => [n.wt1, n.far, Math.round(n.r * n.s * NXCV.k * (n.k === "t" ? .8 : 1))])});
self.nxWbTest = q => typeof q === "number" ? (ee.find(w => w.rank === q) || ee[0]).id : (te.find(t => t.sym === "$" + q) || te[0]).id;
self.nxWbAt = () => NXWB.F.map(n => ({id: n.id, t: n.wt1, far: n.far, x: NXCV.ox + (n.x + (n.px || 0)) * NXCV.k, y: NXCV.oy + (n.y + (n.py || 0)) * NXCV.k}));
self.nxWbFlag = () => Object.values(je).filter(n => n.far).length;

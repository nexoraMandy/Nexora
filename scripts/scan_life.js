/*nx-sl*/
// THE SCAN SCREEN WITH LIFE (27/12/2026). The owner, with a photo of the live investigation almost empty: "a fila do scan deve ter mais detalhes piscando na
// tela, mais estilos de animações na mesma tela variando, talvez algo mostrando ligações ou pontos piscando como sendo movimentações". The big screen is now
// three drawings at once that keep changing: the links, the line of the movements, the hours of the day, who moved the most, the record being written, and the
// phase being read (scripts/tv_live.js). The same movement lights up in all of them at the same moment.
// RULE: every dot is a real transfer (api/moves.js, the 30 days the server already read, or the trades the page has of a wallet of the map). They play in the
// real order; only the pauses are shortened. Before the first ones arrive the screen shows the phase alone. Prefix nxSl / NXSL. Key fila_viva.
const NXSL = {by: new Map(), step: 230, hop: 900};

// ---- the movements of one address
function nxSlOf(j) {
  let r = NXSL.by.get(j.address);
  if (!r) { r = {a: j.address, kind: j.kind, ch: j.chain || "", M: [], N: new Map(), seen: new Set(), next: 0, cur: 0, n: 0, v: 0, t0: performance.now(), pool: new Set(), lay: new Map()}; NXSL.by.set(j.address, r); if (NXSL.by.size > 12) NXSL.by.delete(NXSL.by.keys().next().value); }
  return r;
}
// L: [at, from or token, to, size 0-9, tx, in (wallet: 1 it received, 0 it sent)]
function nxSlAdd(r, L) {
  let on = 0;
  for (const [at, f, t, z, tx, dir] of L) {
    const id = tx + f.slice(0, 12) + (t || "").slice(0, 12) + dir; if (r.seen.has(id)) continue;
    r.seen.add(id); r.M.push({at, f, t, z, tx, dir}); on++;
  }
  if (!on) return;
  r.M.sort((x, y) => x.at - y.at); if (r.M.length > 260) r.M.splice(0, r.M.length - 260);
  r.N = new Map();
  const hit = (a, k) => { let n = r.N.get(a); if (!n) r.N.set(a, n = {a, i: 0, o: 0}); n[k]++; };
  for (const m of r.M) if (r.kind === "token") { hit(m.f, "o"); hit(m.t, "i"); } else hit(m.f, m.dir ? "i" : "o");
  r.top = [...r.N.values()].sort((x, y) => y.i + y.o - x.i - x.o); r.v++; r.lay.clear();
  // the hours of the day of whoever is looking
  r.H = new Array(24).fill(0); for (const m of r.M) r.H[m.h = new Date(m.at * 1e3).getHours()]++;
}
function nxSlNeed(j, now, first) {
  const r = nxSlOf(j), v = j.live && j.live.v;
  if (v && v.mv && v.mv !== r.mv) {                                         // what the analysis itself read, from the server
    r.mv = v.mv; const [a, z] = v.mv.t, m = v.mv.m, L = []; for (let i = 0; i + 2 < m.length; i += 3) L.push([Math.round(a + (z - a) * m[i] / 9999), "0x" + v.mv.n[m[i + 2]], "", 4, "s" + m[i] + "_" + i, m[i + 1]]);
    r.M = []; r.seen.clear(); nxSlAdd(r, L);
  }
  if (r.kind === "wallet" && !r.own && !r.mv) {                                    // a wallet of the map: the page already has its 30 days
    const w = ee.find(x => x.full === r.a), P = w && nxV3Pos.data[w.id];
    if (!w || nxV3Pos.failed[w.id]) r.own = 1; else if (!P) nxV3LoadPositions(w.id);
    else { r.own = 1; nxSlAdd(r, P.flatMap(p => p[16] ? [] : [p[3] && [p[10], p[1], "", nxSlSize(p[5] / p[3]), String(p[12] || "").slice(0, 10), 1], p[4] && [p[11], p[1], "", nxSlSize(p[6] / p[4]), String(p[13] || p[12] || "").slice(0, 10), 0]].filter(Boolean))); }
  }
  if (!first && (NXSL.fly || 0) > 1) return r;                               // the big screen goes first; the others two at a time
  if (r.busy || now < r.next || r.mv && r.M.length > 24 || document.hidden) return r;
  if (r.kind === "wallet" && (r.ch || r.n > 20 || r.M.length > 150)) return r;     // the nodes of Base do not answer for a wallet: only what the analysis reads
  r.busy = 1; NXSL.fly = (NXSL.fly || 0) + 1;
  fetch("/api/moves?a=" + r.a + "&k=" + r.kind + (r.ch ? "&c=" + r.ch : "") + (r.cur ? "&b=" + r.cur : ""), {signal: AbortSignal.timeout(12000)}).then(x => x.ok ? x.json() : Promise.reject()).then(d => {
    r.block = Math.max(r.block || 0, d.block || 0); r.n++; r.bad = 0;
    if (r.kind === "token") { r.pool = new Set((d.pool || []).map(i => d.n[i])); nxSlAdd(r, d.m.map(([at, f, t, z, tx]) => [at, d.n[f], d.n[t], z, tx, r.pool.has(d.n[f]) ? 1 : r.pool.has(d.n[t]) ? 0 : 2])); r.next = performance.now() + 25e3; }
    else { r.cur = d.next; r.since = d.since; nxSlAdd(r, d.m.map(([at, dir, t, z, tx]) => [at, d.n[t], "", 4, tx, dir])); r.next = performance.now() + (r.M.length < 40 ? 1600 : 5e3); }
  }).catch(() => { r.bad = (r.bad || 0) + 1; r.next = performance.now() + Math.min(60e3, 1800 * r.bad * r.bad); }).finally(() => { r.busy = 0; NXSL.fly--; });
  return r;
}
const nxSlSize = u => Math.max(0, Math.min(9, Math.round(2.2 * Math.log10(Math.max(1, u || 1)))));

// ---- words. A token outside the filter has no name on this site: only its address
function nxSlName(r, a) {
  if (r.kind === "token") return r.pool.has(a) ? "POOL" : /^0x0+$/.test(a) ? "0x0" : a.slice(0, 6) + "…" + a.slice(-3);
  const t = nxSlTok(a); return t && !nxV3LiveFail(t) ? t.sym : a.slice(0, 8);
}
function nxSlTok(a) { NXSL.te !== te.length && (NXSL.te = te.length, NXSL.tk = new Map(te.map(t => [t.full.slice(0, 12), t]))); return NXSL.tk.get(a.slice(0, 12)); }
const nxSlCol = m => m.dir === 1 ? "ok" : m.dir === 0 ? "no" : "cy";
// which movement is playing: the whole list in a loop, with a short rest at the end
function nxSlAt(r, now) { const n = r.M.length, T = now - r.t0, i = Math.floor(T / NXSL.step) % (n + 6); return {n, i, u: k => (T % (NXSL.step * (n + 6)) - k * NXSL.step) / NXSL.hop}; }

// ---- the drawings: d(c, b, r, p, now). b = the cell; p = nxSlAt
const NXSLD = {
  // the links: the address in the middle, everybody it moved something with around it; each movement runs along its line
  net: {t: r => [nxV3T("LINKS", "LIGAÇÕES"), r.N.size + (r.kind === "token" ? nxV3T(" addresses", " endereços") : " tokens")], d(c, b, r, p, now) {
    const id = Math.round(b.w / b.h * 4), G = r.lay.get(id) || nxSlLay(r, b.w / b.h, id), S = b.h / 2, X = q => [b.x + b.w / 2 + q.x * S, b.y + b.h / 2 + q.y * S], K = b.k;
    const P = m => r.kind === "token" ? [G.P.get(m.f), G.P.get(m.t)] : m.dir ? [G.P.get(m.f), G.c] : [G.c, G.P.get(m.f)];
    const bend = (A, B, h) => [(A[0] + B[0]) / 2 - (B[1] - A[1]) * h, (A[1] + B[1]) / 2 + (B[0] - A[0]) * h];
    for (const e of G.E) { const A = X(e.a), B = X(e.b), q = bend(A, B, e.h); c.beginPath(); c.moveTo(A[0], A[1]); c.quadraticCurveTo(q[0], q[1], B[0], B[1]); c.lineWidth = Math.min(1.6, .5 + .14 * e.n) * K; c.strokeStyle = nxWlA("blue", .13 + Math.min(.2, .03 * e.n)); c.stroke(); }
    const lit = new Map();
    for (let k = p.i; k > p.i - 5 && k >= 0; k--) {
      const m = r.M[k]; if (!m) continue; const [f, t] = P(m), u = p.u(k); if (!f || !t || u < 0 || u > 1.6) continue;
      const A = X(f), B = X(t), q = bend(A, B, nxSlBend(f, t)), col = nxSlCol(m), s = Math.min(1, u);
      if (u < 1.15) {
        c.beginPath(); for (let i = 0; i <= 10; i++) { const w = Math.max(0, s - .34 * (1 - i / 10)), z = 1 - w, x = z * z * A[0] + 2 * z * w * q[0] + w * w * B[0], y = z * z * A[1] + 2 * z * w * q[1] + w * w * B[1]; i ? c.lineTo(x, y) : c.moveTo(x, y); if (i === 10) lit.x = [x, y]; }
        c.lineWidth = 1.8 * K; c.strokeStyle = nxWlA(col, .85); c.stroke(); nxWlGlow(c, lit.x[0], lit.x[1], (6 + m.z) * K, col, .95); nxWlDot(c, lit.x[0], lit.x[1], (1.4 + .16 * m.z) * K, "#fff");
      }
      if (u < .4) lit.set(f, Math.max(lit.get(f) || 0, 1 - u / .4)); if (u >= .9) lit.set(t, Math.max(lit.get(t) || 0, 1 - (u - .9) / .7)); (f.c = f.c || {})[0] = col; (t.c = t.c || {})[0] = col;
    }
    const f1 = Math.max(8.5, Math.min(12, 7.5 * K)), names = b.h < 60 ? 0 : b.h < 150 ? 4 : b.w > 380 ? 9 : 6;
    for (const q of G.L) {
      const [x, y] = X(q), l = lit.get(q) || 0, tw = .5 + .5 * Math.sin(now / 700 + q.ph), R = q.r * S * (1 + .25 * l), tk = r.kind === "wallet" && nxSlTok(q.a);
      if (l) nxWlGlow(c, x, y, R * 3.4, (q.c || ["cy"])[0], l);
      if (q.pool) { nxWlGlow(c, x, y, R * 2.6, "deep", .55); nxWlPic(c, nxWlTok(r.a), x, y, R); nxWlRing(c, x, y, R + 2.5 * K, 1.1 * K, nxWlA("gold", .55 + .4 * l), now / 900, now / 900 + 4.4); }
      else if (tk && R > 5) { nxWlPic(c, tk, x, y, R, .92); nxWlRing(c, x, y, R, 1 * K, nxWlA(l ? (q.c || ["cy"])[0] : "blue", .45 + .5 * l)); }
      else { nxWlDot(c, x, y, R, nxWlA(q.i && !q.o ? "ok" : q.o && !q.i ? "no" : "blue", .3 + .25 * tw + .45 * l)); nxWlRing(c, x, y, R + 1.6 * K, .7 * K, nxWlA("blue", .16 + .2 * tw)); }
      if (names && (q.nm <= names || l > .5)) nxWlTxt(c, nxSlName(r, q.a), Math.max(b.x + 24, Math.min(b.x + b.w - 24, x)), Math.min(b.y + b.h - f1 * .5, y + R + f1 * .85), f1, nxWlA("ink", q.nm <= names ? .82 : l), "center");
    }
    if (r.kind === "wallet") {
      const [x, y] = X(G.c), l = lit.get(G.c) || 0, R = G.c.r * S; nxWlGlow(c, x, y, R * 2.8, "deep", .8 + .2 * l); nxWlDot(c, x, y, R, "#0c1233"); nxWlRing(c, x, y, R, 1.5 * K, nxWlA("gold", 1)); nxWlRing(c, x, y, R + 4 * K, 1.1 * K, nxWlA("cy", .8), now / 420, now / 420 + 1.7);
      const w = ee.find(x => x.full === r.a); nxWlTxt(c, w ? "#" + w.rank : r.a.slice(2, 6), x, y + .5, R * (w ? .95 : .78), nxWlA("gold", 1), "center", w ? 1 : 0);
    }
  }},
  // every movement on one line, the oldest at the left: in goes up, out goes down
  line: {t: r => [nxV3T("MOVEMENTS", "MOVIMENTAÇÕES"), r.M.length + nxV3T(" read", " lidas")], d(c, b, r, p, now) {
    const n = p.n, y0 = b.y + b.h * .5, w = b.w / n, H = b.h * .4;
    c.fillStyle = nxWlA("blue", .28); c.fillRect(b.x, y0 - .5, b.w, 1);
    for (let i = 0; i < n; i++) {
      const m = r.M[i], x = b.x + w * (i + .5), up = m.dir === 1 ? -1 : m.dir === 0 ? 1 : nxWlH(m.tx, 3) < .5 ? -1 : 1, h = H * (.18 + .82 * (.35 * m.z / 9 + .65 * nxWlH(m.tx, 7))), y = y0 + up * h, d = p.i - i, l = d >= 0 && d < 7 ? 1 - d / 7 : 0, tw = Math.pow(.5 + .5 * Math.sin(now / 420 + 6.28 * nxWlH(m.tx, 1)), 6), col = nxSlCol(m);
      nxWlLine(c, x, y0, x, y, Math.max(.6, Math.min(2, w * .3)), nxWlA(col, .16 + .5 * l)); if (l || tw > .7) nxWlGlow(c, x, y, (4 + 9 * l + 2.5 * tw) * b.k, col, .3 * tw + .9 * l);
      nxWlDot(c, x, y, Math.max(1.1, Math.min(3.2 * b.k, w * .5)) * (1 + .7 * l), nxWlA(l > .8 ? "ink" : col, .5 + .5 * Math.max(l, tw)));
    }
    if (p.i < n) nxWlHead(c, b.x + w * (p.i + .5), b.y, b.y + b.h, now, -1, "cy", .7);
    const f = Math.max(9, 7 * b.k); if (b.h > 60) nxWlTxt(c, nxWlAgo(r.M[0].at), b.x, b.y + b.h - 2, f, nxWlA("blue", .85), "left"); if (b.h > 60) nxWlTxt(c, nxWlAgo(r.M[n - 1].at), b.x + b.w, b.y + b.h - 2, f, nxWlA("blue", .85), "right");
  }},
  // the 24 hours: when it moves
  hours: {t: r => [nxV3T("HOURS OF THE DAY", "HORAS DO DIA"), nxV3T("your time", "no seu horário")], d(c, b, r, p, now) {
    const x = b.x + b.w / 2, y = b.y + b.h / 2, R = Math.min(b.h * .47, b.w * .4), r0 = R * .42, mx = Math.max(1, ...r.H), m = r.M[Math.min(p.i, p.n - 1)], a1 = -1.5708 + (now / 5200 * 6.2832) % 6.2832, f = Math.max(8, R * .15);
    for (let h = 0; h < 24; h++) {
      const a = -1.5708 + 6.2832 * h / 24, v = r.H[h] / mx, d = (a1 - a + 12.5664) % 6.2832, sw = Math.max(0, 1 - d / 1.3), on = m && m.h === h && p.i < p.n, L = r0 + (R - r0) * (.08 + .92 * v);
      nxWlRing(c, x, y, (r0 + L) / 2, L - r0, nxWlA(on ? nxSlCol(m) : v ? "cy" : "blue", on ? .95 : v ? .3 + .4 * v + .25 * sw : .12 + .15 * sw), a + .03, a + .2318);
      if (on) nxWlGlow(c, x + Math.cos(a + .13) * L, y + Math.sin(a + .13) * L, 9 * b.k, nxSlCol(m), .9);
      if (h % 6 === 0) nxWlTxt(c, h + "h", x + Math.cos(a) * r0 * .72, y + Math.sin(a) * r0 * .72, f, nxWlA("ink", .7));
    }
    nxWlLine(c, x + Math.cos(a1) * r0, y + Math.sin(a1) * r0, x + Math.cos(a1) * R, y + Math.sin(a1) * R, 1.2 * b.k, nxWlA("ink", .55));
    // each movement, one dot outside the ring, at its minute
    for (let i = Math.max(0, p.n - 90); i < p.n; i++) { const q = r.M[i], D = new Date(q.at * 1e3), a = -1.5708 + 6.2832 * (q.h + D.getMinutes() / 60) / 24, z = R * (1.05 + .5 * nxWlH(q.tx, 2)), l = i === p.i ? 1 : 0, xx = x + Math.cos(a) * z * Math.min(1.5, b.w / b.h * .8), yy = y + Math.sin(a) * z; if (yy < b.y || yy > b.y + b.h || xx < b.x || xx > b.x + b.w) continue; nxWlDot(c, xx, yy, (1 + 1.4 * l) * b.k, nxWlA(nxSlCol(q), .35 + .3 * Math.sin(now / 500 + i) + .5 * l)); }
  }},
  // who moved the most
  bars: {t: r => [r.kind === "token" ? nxV3T("MOST ACTIVE", "MAIS ATIVOS") : nxV3T("MOST TRADED", "MAIS MEXIDOS"), nxV3T("in / out", "entrou / saiu")], d(c, b, r, p, now) {
    const L = r.top.filter(n => !r.pool.has(n.a)).slice(0, Math.max(3, Math.min(8, Math.floor(b.h / 17)))), h = b.h / L.length, mx = Math.max(1, ...L.map(n => n.i + n.o)), f = Math.max(9, Math.min(13, h * .62)), lw = Math.min(b.w * .36, f * 6.2), m = p.i < p.n ? r.M[p.i] : null;
    L.forEach((n, i) => {
      const y = b.y + h * (i + .5), w = b.w - lw - f * 2, s = w * (n.i + n.o) / mx, wi = s * n.i / (n.i + n.o), on = m && (m.f === n.a || m.t === n.a), bh = Math.max(3, h * .42);
      nxWlTxt(c, nxSlName(r, n.a), b.x, y, f, nxWlA("ink", on ? 1 : .72), "left"); c.fillStyle = nxWlA("blue", .1); c.fillRect(b.x + lw, y - bh / 2, w, bh);
      c.fillStyle = nxWlA("ok", on ? 1 : .7); c.fillRect(b.x + lw, y - bh / 2, wi, bh); c.fillStyle = nxWlA("no", on ? 1 : .7); c.fillRect(b.x + lw + wi, y - bh / 2, s - wi, bh);
      if (on) nxWlGlow(c, b.x + lw + s, y, h * .8, nxSlCol(m), .9); const g = (now / 1400 + i * .17) % 1; c.fillStyle = "rgba(255,255,255," + (.35 * (1 - g)).toFixed(2) + ")"; c.fillRect(b.x + lw + s * g, y - bh / 2, 2, bh);
      nxWlTxt(c, String(n.i + n.o), b.x + b.w, y, f, nxWlA("ink", .8), "right");
    });
  }},
  // the record: one line written for each movement, with its transaction
  log: {t: r => [nxV3T("RECORD", "REGISTRO"), r.block ? nxV3T("block ", "bloco ") + nxV3NF(nxV3T("en-US", "pt-BR"), {maximumFractionDigits: 0}, "wl0").format(r.block) : ""], d(c, b, r, p, now) {
    const f = Math.max(8.5, Math.min(11.5, 7.2 * b.k)), h = f * 1.62, n = Math.floor(b.h / h), at = Math.min(p.i, p.n - 1), cw = f * .6, room = Math.floor((b.w - 12) / cw);
    for (let k = 0; k < n && at - k >= 0; k++) {
      const m = r.M[at - k], y = b.y + b.h - h * (k + .5), D = new Date(m.at * 1e3), z = x => String(x).padStart(2, "0"), u = k ? 1 : Math.min(1, Math.max(0, p.u(at) * 1.9));
      const s0 = (room > 48 ? z(D.getDate()) + "/" + z(D.getMonth() + 1) + " " : "") + z(D.getHours()) + ":" + z(D.getMinutes()) + (r.kind === "token" ? "  " + nxSlName(r, m.f).padEnd(10) + " → " + nxSlName(r, m.t).padEnd(10) : (m.dir ? "  + " : "  − ") + nxSlName(r, m.f).slice(0, 11).padEnd(11)), s = s0 + (/^0x/.test(m.tx) && s0.length + 2 + m.tx.length <= room ? "  " + m.tx : "");
      const al = Math.max(.12, 1 - k / (n + 1)); if (!k) { c.fillStyle = nxWlA(nxSlCol(m), .16); c.fillRect(b.x - 4, y - h / 2, b.w + 8, h); }
      const q = s.slice(0, Math.min(room, Math.ceil(s.length * u))); nxWlDot(c, b.x + 2, y, 1.7 * Math.min(1.4, b.k) * (k ? 1 : 1.5), nxWlA(nxSlCol(m), al)); nxWlTxt(c, q + (u < 1 ? "▌" : ""), b.x + 10, y, f, nxWlA(k ? "ink" : nxSlCol(m), al * (k ? .8 : 1)), "left", 0);
    }
  }},
  // one square for each movement; the last ones of each address blink together
  grid: {t: r => [nxV3T("ONE BY ONE", "UMA A UMA"), nxV3T("same address, same blink", "mesmo endereço, mesmo piscar")], d(c, b, r, p, now) {
    const n = p.n, s = Math.max(6, Math.min(24, Math.sqrt(b.w * b.h / n) * .96)), C = Math.max(1, Math.floor(b.w / s)), R = Math.ceil(n / C), S = Math.min(s, b.h / R), ox = b.x + (b.w - C * s) / 2, oy = b.y + (b.h - R * S) / 2, m = p.i < n ? r.M[p.i] : null, who = m && (r.pool.has(m.f) ? m.t : m.f);
    for (let i = 0; i < n; i++) {
      const q = r.M[i], x = ox + (i % C) * s, y = oy + Math.floor(i / C) * S, on = i === p.i, mate = who && (q.f === who || q.t === who), tw = .5 + .5 * Math.sin(now / 600 + 6.28 * nxWlH(q.f, 4)), g = Math.min(s, S) - 2;
      c.fillStyle = nxWlA(on ? "ink" : nxSlCol(q), on ? 1 : mate ? .9 : (i < p.i ? .34 : .16) + .16 * tw); c.fillRect(x + 1, y + 1, g, g); if (on || mate) nxWlGlow(c, x + s / 2, y + S / 2, g * (on ? 1.7 : 1.1), nxSlCol(q), on ? .9 : .4);
    }
  }}
};
const nxSlBend = (f, t) => (nxWlH((f.a || "") + (t.a || ""), 9) - .5) * .6;
// where each one lives: the pool (or the wallet) in the middle, the busiest closer
function nxSlLay(r, A, id) {
  const P = new Map(), c = {a: r.a, x: 0, y: 0, r: .15, ph: 0}, L = r.top.slice(0, r.kind === "token" ? 44 : 34), hub = r.kind === "token" && (L.find(n => r.pool.has(n.a)) || L[0]), O = L.filter(n => n !== hub), n = O.length;
  if (hub) { const q = {a: hub.a, x: 0, y: 0, r: r.pool.has(hub.a) ? .17 : .07, pool: r.pool.has(hub.a), nm: 1, i: hub.i, o: hub.o, ph: 0}; P.set(hub.a, q); }
  // the busiest closer, the angles evenly shared (in the order of the golden angle, so that two neighbours are never both close)
  const slot = O.map((o, i) => [i * 2.39996 % 6.28318, i]).sort((x, y) => x[0] - y[0]).reduce((M, [, i], k) => (M[i] = k, M), []), wx = Math.max(.8, A - .16);
  O.forEach((o, i) => {
    const a = .5 + 6.28318 * slot[i] / n, d = n < 3 ? .7 : .5 + .42 * Math.sqrt((i + .5) / n) - (n > 18 && slot[i] % 2 ? .14 : 0), w = o.i + o.o, x = Math.cos(a) * d * wx, y = Math.sin(a) * d * .88, tk = r.kind === "wallet" && nxSlTok(o.a);
    P.set(o.a, {a: o.a, x, y, r: tk ? .085 : Math.min(.055, .018 + .008 * Math.sqrt(w)), nm: i + 1, i: o.i, o: o.o, ph: 6.28 * nxWlH(o.a, 8)});
  });
  const E = new Map(); for (const m of r.M) { const f = r.kind === "token" ? P.get(m.f) : m.dir ? P.get(m.f) : c, t = r.kind === "token" ? P.get(m.t) : m.dir ? c : P.get(m.f); if (!f || !t) continue; const k = f.a + t.a, e = E.get(k); e ? e.n++ : E.set(k, {a: f, b: t, n: 1, h: nxSlBend(f, t)}); }
  const G = {P, c, E: [...E.values()], L: [...P.values()]}; r.lay.set(id, G); return G;
}

// ---- the screen: three cells (two on a phone), each with its own list of drawings and its own time to change
const NXSLP = {main: [["phase", 8200], ["net", 10400], ["phase", 6400], ["line", 7600], ["net", 9000], ["grid", 6200]], a: [["net", 7200], ["hours", 6800], ["bars", 6400], ["line", 6600]], b: [["log", 9800], ["bars", 6000], ["line", 7000], ["log", 8400], ["hours", 6400]]};
function nxSlPick(k, T, no) {
  const L = NXSLP[k], all = L.reduce((s, x) => s + x[1], 0); let u = T % all, i = 0; while (u >= L[i][1]) u -= L[i++][1];
  let s = L[i][0]; if (no.includes(s)) { const o = ["hours", "bars", "grid", "log", "line"].find(x => !no.includes(x)); s = o; }
  return {s, u, key: k + Math.floor(T / all) + "_" + i};
}
// says whether it drew: called by nxWlPaint (scripts/tv_live.js) for an analysis that is running
function nxSlPaint(s, c, b, t, q, now, phase) {
  const r = nxSlNeed(q.j, now, s.big), n = r.M.length, still = NXWL.still.matches;
  if (n < 4) return 0;
  const p = still ? {n, i: n - 1, u: () => 2} : nxSlAt(r, now), T = still ? 0 : now - r.t0;
  if (!s.big) {                                                             // a side TV: the phase, then the links or the line of the same address
    const u = T % 21e3; if (still || u < 8e3) return 0;
    const k = u < 15e3 ? "net" : "line"; nxSlTune(s, "tv", k, now); NXSLD[k].d(c, b, r, p, now); nxSlSweep(c, b, s.sl.tv, now); return 1;
  }
  const wide = b.w >= 520, gap = 18, th = 15, main = {x: b.x, y: b.y, w: wide ? Math.round(b.w * .59) : b.w, h: wide ? b.h : Math.round(b.h * .58)};
  const cells = wide ? [["main", main], ["a", {x: b.x + main.w + gap, y: b.y, w: b.w - main.w - gap, h: (b.h - gap) / 2}], ["b", {x: b.x + main.w + gap, y: b.y + (b.h + gap) / 2, w: b.w - main.w - gap, h: (b.h - gap) / 2}]] : [["main", main], ["b", {x: b.x, y: b.y + main.h + 14, w: b.w, h: b.h - main.h - 14}]];
  const had = [];
  for (const [id, z] of cells) {
    const o = nxSlPick(id, T, had);
    if (o.s === "phase" && (phase === "wait" || /^(dev|deep|map)$/.test(phase) && nxWlGroup(q).length < 2)) { o.s = ["net", "line", "net", "grid"][Math.floor(T / 8e3) % 4]; o.key += o.s; }      // a phase that has nothing to draw yet
    had.push(o.s); nxSlTune(s, id, o.key, now);
    const ph = o.s === "phase", W = ph ? [NXWLP[q.k] ? nxV3T(NXWLP[q.k][0], NXWLP[q.k][1]) : "", nxV3T("reading now", "lendo agora")] : NXSLD[o.s].t(r), i = {x: z.x + 4, y: z.y + th + 4, w: z.w - 8, h: z.h - th - 8 - (ph && wide ? 14 : 0)};
    // the title of the cell, its blinking light and its corners
    c.fillStyle = nxWlA("deep", .07); c.fillRect(z.x, z.y, z.w, z.h); c.strokeStyle = nxWlA("cy", .3); c.lineWidth = 1; for (const [x, y, dx, dy] of [[z.x, z.y, 7, 7], [z.x + z.w, z.y, -7, 7], [z.x, z.y + z.h, 7, -7], [z.x + z.w, z.y + z.h, -7, -7]]) { c.beginPath(); c.moveTo(x + dx, y); c.lineTo(x, y); c.lineTo(x, y + dy); c.stroke(); }
    nxWlDot(c, z.x + 9, z.y + 9, 2.2, nxWlA(ph ? "ok" : "cy", .35 + .65 * (Math.sin(now / 260 + had.length) > 0 ? 1 : 0))); nxWlTxt(c, W[0], z.x + 16, z.y + 9.5, 11, nxWlA("ink", .92), "left"); if (z.w > 190) nxWlTxt(c, W[1], z.x + z.w - 8, z.y + 9.5, 10.5, nxWlA("blue", .85), "right");
    c.save(); c.beginPath(); c.rect(z.x, z.y + th, z.w, z.h - th); c.clip();
    i.k = Math.max(.8, Math.min(1.7, i.h / 90));
    ph ? NXWLS[phase](c, {...i, big: wide ? 1 : 0, k: Math.max(.8, Math.min(2.2, i.h / 72))}, t, q) : NXSLD[o.s].d(c, i, r, p, now);
    c.restore(); nxSlSweep(c, z, s.sl[id], now);
  }
  return 1;
}
// ---- the list of the queue: in each analysis that is running, a strip with its movements (the card is written again with every copy of the queue, the canvas stays)
self.nxSlCards = (o, runs) => {
  const C = NXSL.cards || (NXSL.cards = new Map()), on = new Set();
  o && o.querySelectorAll(".nxsc-cur[data-id]").forEach((b, i) => {
    const j = (runs || []).find(x => x.id === b.dataset.id); if (!j) return; on.add(j.id);
    let s = C.get(j.id); if (!s) { const cv = document.createElement("canvas"); cv.className = "nxsl-s"; cv.setAttribute("aria-hidden", "true"); C.set(j.id, s = {cv, c: cv.getContext("2d"), i, big: 0, fit: 1, t0: performance.now() + 500 * i}); }
    s.j = j; s.i = i; const at = b.querySelector(".nxsc-go"); s.cv.parentNode !== b && b.insertBefore(s.cv, at); s.fit = 1;
  });
  for (const k of C.keys()) if (!on.has(k)) C.delete(k);
  on.size && nxWlKick();
};
const nxSlCardsOn = () => !!NXSL.cards && [...NXSL.cards.values()].some(s => s.cv.isConnected);
function nxSlCardsDraw(now) {
  if (!nxSlCardsOn()) return;
  for (const s of NXSL.cards.values()) {
    if (!s.cv.isConnected || now < s.t0) continue;
    const y = s.cv.getBoundingClientRect(); if (y.bottom < 0 || y.top > innerHeight) continue;
    if (s.fit || s.W !== s.cv.clientWidth) nxWlFit(s); if (!s.W || !s.H) continue;
    const c = s.c, r = nxSlNeed(s.j, now), n = r.M.length; c.setTransform(s.R, 0, 0, s.R, 0, 0); c.clearRect(0, 0, s.W, s.H);
    const b = {x: 4, y: 3, w: s.W - 8, h: s.H - 6, k: .85};
    if (n < 4) { for (let i = 0; i < 46; i++) { const x = b.x + b.w * (i + .5) / 46, u = Math.max(0, 1 - Math.abs(((now / 1900) % 1.2) - (i + .5) / 46) * 9); nxWlDot(c, x, b.y + b.h / 2, 1 + u, nxWlA(u ? "cy" : "blue", .16 + .8 * u)); } continue; }
    const p = NXWL.still.matches ? {n, i: n - 1, u: () => 2} : nxSlAt(r, now), k = NXWL.still.matches || n < 60 || (Math.floor(now / 7000) + s.i) % 3 ? "line" : "grid"; nxSlTune(s, "c", k, now); NXSLD[k].d(c, b, r, p, now); nxSlSweep(c, b, s.sl.c, now);
  }
}
function nxSlTune(s, id, key, now) { const m = s.sl || (s.sl = {}), o = m[id]; if (!o || o.key !== key) m[id] = {key, at: o ? now : -1e4}; }
function nxSlSweep(c, b, o, now) {
  const z = (now - o.at) / 340; if (z >= 1 || z < 0) return;
  c.fillStyle = nxWlA("ink", .55 * (1 - z)); c.fillRect(b.x, b.y + b.h * z, b.w, 1.5); for (let i = 0; i < 20; i++) { c.fillStyle = nxWlA("cy", .5 * (1 - z) * nxWlH(now, i)); c.fillRect(b.x + b.w * .9 * nxWlH(now, i + 50), b.y + b.h * nxWlH(now, i + 90), b.w * .1 * nxWlH(now, i + 7), 1); }
}
self.nxSlDbg = a => { const r = NXSL.by.get(a) || [...NXSL.by.values()].pop(); return r ? {a: r.a, kind: r.kind, M: r.M.length, N: r.N.size, n: r.n, pool: [...r.pool], bad: r.bad || 0, own: r.own, mv: !!r.mv} : null; };

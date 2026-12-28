/*nx-wl*/
// THE TVs THAT SHOW THE WORK (27/12/2026). The owner: "quero agora uma reformulação nas tvs, o sistema enquanto funciona deve ter alguma forma de
// mostrar ele trabalhando em tempo real". Before, each TV was a card of words that changed every 12 seconds. Now each one draws what is being read,
// as it is read: the 30 days of a wallet going back block by block, the buys and sells of a token, the dev and the wallets around it. A TV without
// an analysis shows one of the robots that is really running: the watch of the wallets, the TOP 10, Base, the prices, the last results.
// RULES: nothing on a TV is invented. The bars are transactions, the dots are wallets, the photos are the tokens of the list; a number between two
// looks moves at the speed measured in the last ones and never passes what the server said it will read. What is only decoration has no number.
// Data: the copy of the queue (scripts/scan_tvs.js, job.live with `v`, the drawing data of api/_scan_wallet.cjs and _scan_token.cjs), /api/activity and
// /api/market, which the page already reads. No request of its own. One loop paints every screen in sight (30 per second; 15 in LITE or with
// nobody moving; none covered, hidden or out of sight). Prefix nxWl / NXWL. Key tvs_vivas.
const NXWL = {on: 0, w: [], raf: 0, tm: 0, job: new Map(), d: null, use: new Map(), px: new Map(), q: null, qAt: 0, st: null, ph: null, n: 0, ms: 0, lang: "", still: matchMedia("(prefers-reduced-motion:reduce)")};
const NXWLC = {ink: "228,234,255", nk: "154,107,255", blue: "143,163,255", deep: "79,109,255", ok: "99,227,168", no: "255,110,130", gold: "255,214,166", cy: "127,214,255", amb: "255,190,96"};
const nxWlA = (k, a) => "rgba(" + NXWLC[k] + "," + (a < 0 ? 0 : a > 1 ? 1 : Math.round(a * 100) / 100) + ")";
const nxWlE = x => x <= 0 ? 0 : x >= 1 ? 1 : 1 - (1 - x) * (1 - x) * (1 - x);
const nxWlH = (s, n) => { let h = 2166136261 ^ n; for (const c of String(s)) h = Math.imul(h ^ c.charCodeAt(0), 16777619); h ^= h >>> 13; return ((h >>> 0) % 10007) / 10007; };
const nxWlN = c => parseInt(c || "0", 36) || 0;
const nxWlShort = a => a ? a.slice(0, 6) + "…" + a.slice(-4) : "";
function nxWlAgo(at) {
  const s = Math.max(0, Date.now() / 1000 - at), x = s < 60 ? Math.round(s) + " s" : s < 3600 ? Math.round(s / 60) + " min" : s < 86400 ? Math.round(s / 3600) + " h" : Math.round(s / 86400) + " d";
  return nxV3T(x + " ago", "há " + x);
}

// ---- small pieces of the drawings
const NXWLG = {};
function nxWlGlow(c, x, y, r, k, a) {
  let q = NXWLG[k];
  if (!q) {
    q = NXWLG[k] = document.createElement("canvas"); q.width = q.height = 64;
    const z = q.getContext("2d"), g = z.createRadialGradient(32, 32, 0, 32, 32, 32);
    g.addColorStop(0, nxWlA(k, .9)); g.addColorStop(.25, nxWlA(k, .38)); g.addColorStop(1, nxWlA(k, 0)); z.fillStyle = g; z.fillRect(0, 0, 64, 64);
  }
  if (a <= .01) return;
  c.globalAlpha = Math.min(1, a); c.drawImage(q, x - r, y - r, 2 * r, 2 * r); c.globalAlpha = 1;
}
function nxWlDot(c, x, y, r, fill) { c.beginPath(); c.arc(x, y, Math.max(0, r), 0, 6.2832); c.fillStyle = fill; c.fill(); }
function nxWlRing(c, x, y, r, w, col, a0 = 0, a1 = 6.2832) { c.beginPath(); c.arc(x, y, Math.max(0, r), a0, a1); c.lineWidth = w; c.strokeStyle = col; c.stroke(); }
function nxWlLine(c, x0, y0, x1, y1, w, col) { c.beginPath(); c.moveTo(x0, y0); c.lineTo(x1, y1); c.lineWidth = w; c.strokeStyle = col; c.stroke(); }
function nxWlTxt(c, s, x, y, px, col, al = "center", f = 1) { c.font = "500 " + px + "px " + (f ? "'Barlow Condensed',sans-serif" : "'IBM Plex Mono',monospace"); c.textAlign = al; c.textBaseline = "middle"; c.fillStyle = col; c.fillText(s, x, y); }
// the token the page knows (its photo) or only its two letters
function nxWlTok(a, sym) { return te.find(t => t.full === a) || {full: a, sym: sym ? "$" + String(sym).replace(/^\$/, "") : "?", out: 1}; }
function nxWlPic(c, t, x, y, r, al = 1) {
  const p = t.out || typeof nxLgDisc !== "function" ? null : nxLgDisc(t);
  c.globalAlpha = al;
  if (p) c.drawImage(p, x - r, y - r, 2 * r, 2 * r);
  else { nxWlDot(c, x, y, r, "#0d1540"); nxWlRing(c, x, y, r - .5, 1, nxWlA("blue", .4)); nxWlTxt(c, typeof nxLgIni === "function" ? nxLgIni(t) : t.sym.slice(1, 3), x, y + r * .06, r * .95, nxWlA("ink", .95)); }
  c.globalAlpha = 1;
}
function nxWlMark(c, x, y, r, k) {                                         // ✓ ✕ – drawn, so that every device shows the same
  const col = k === "ok" ? "ok" : k === "no" ? "no" : k === "watch" ? "amb" : "blue";
  nxWlDot(c, x, y, r, "#070c22"); nxWlRing(c, x, y, r, Math.max(1, r * .16), nxWlA(col, 1));
  c.beginPath(); c.lineWidth = Math.max(1.2, r * .24); c.strokeStyle = nxWlA(col, 1); c.lineCap = "round";
  if (k === "ok") { c.moveTo(x - r * .42, y + r * .04); c.lineTo(x - r * .1, y + r * .36); c.lineTo(x + r * .45, y - r * .34); }
  else if (k === "no") { c.moveTo(x - r * .34, y - r * .34); c.lineTo(x + r * .34, y + r * .34); c.moveTo(x + r * .34, y - r * .34); c.lineTo(x - r * .34, y + r * .34); }
  else { c.moveTo(x - r * .36, y); c.lineTo(x + r * .36, y); }
  c.stroke(); c.lineCap = "butt";
}
// the head that reads: a line of light, with the blocks it has just read flying off behind it
function nxWlHead(c, x, y0, y1, t, dir, k, a = 1) {
  const g = c.createLinearGradient(0, y0, 0, y1);
  g.addColorStop(0, nxWlA(k, 0)); g.addColorStop(.5, nxWlA(k, a)); g.addColorStop(1, nxWlA(k, 0));
  c.fillStyle = g; c.fillRect(x - .75, y0, 1.5, y1 - y0);
  nxWlGlow(c, x, (y0 + y1) / 2, (y1 - y0) * .5, k, .5 * a);
  for (let n = 0; n < 9; n++) {
    const u = (t / (620 + 90 * (n % 4)) + n / 9) % 1, yy = y0 + (y1 - y0) * (.12 + .76 * nxWlH("b", n + 9 * Math.floor(t / (620 + 90 * (n % 4)) + n / 9)));
    c.fillStyle = nxWlA(k, .85 * (1 - u) * a); c.fillRect(x + dir * (3 + 30 * u) - 1, yy, 2, 2);
  }
}

// ---- the scenes: s(c, b, t, q). b = the box {x, y, w, h, k: scale, big}; t = ms in this scene; q = what is drawn: {j, f, v, p: 0 to 1, k: phase, st, m}
const NXWLS = {
  // A WALLET ------------------------------------------------------------------------------------------------------------------------------
  addr(c, b, t, q) {                                                        // the address comes out of the noise
    const A = q.j.address.slice(2), n = 10, cw = b.w / n, rh = b.h / 4, z = Math.min(cw * 1.5, rh * .82), k = nxWlE(t / 1100) * 40;
    for (let i = 0; i < 40; i++) {
      const on = nxWlH(A, i) * 40 < k, ch = on ? A[i] : "0123456789abcdef"[Math.floor(16 * nxWlH(A + Math.floor(t / 70), i))];
      nxWlTxt(c, ch, b.x + cw * (i % n + .5), b.y + rh * (Math.floor(i / n) + .5), z, on ? nxWlA("ink", .95) : nxWlA("blue", .35), "center", 0);
    }
  },
  days(c, b, t, q) {                                                        // the 30 days: what came in goes up, what went out goes down
    const v = q.v || {}, I = v.i || "", O = v.o || "", N = 60, cw = b.w / N, late = q.k !== "days", y0 = b.y + b.h * (late ? .56 : b.big ? .97 : .82), H = b.h * (late ? .5 : b.big ? .9 : .74);
    const m = q.m, G = m.g || (m.g = new Float32Array(N * 2)), hx = b.x + b.w * (1 - (late ? 1 : q.p));
    let mx = 4; for (let n = 0; n < N; n++) mx = Math.max(mx, nxWlN(I[n]), nxWlN(O[n]));
    const lv = x => x ? .16 + .84 * Math.log(1 + x) / Math.log(1 + mx) : 0;
    const sw = q.k === "sales" ? (q.p > 0 && q.p < 1 ? q.p : (t / 2200) % 1.25) : q.k === "prices" ? (t / 1700) % 1.25 : 2;    // the second pass, left to right
    for (let n = 0; n < N; n++) {
      const x = b.x + (n + .5) * cw, read = x >= hx, a = read ? lv(nxWlN(I[n])) : 0, o = read && (q.k !== "sales" || q.st === "run" || n / N < sw || m.sold) ? lv(nxWlN(O[n])) : 0;
      G[n] += (a - G[n]) * .2; G[n + N] += (o - G[n + N]) * .2;
      if (!read) {                                                          // the blocks still to read: a field of dots that lights up as the head gets there
        if (!b.big && n % 2) continue;
        const d = (hx - x) / (b.w * .2), near = d < 1 ? (1 - d) * (1 - d) : 0, R = b.big ? 14 : 11;
        for (let r = 0; r < R; r++) { const z = nxWlH("f" + n, r), tw = near * (.35 + .65 * nxWlH(Math.floor(t / 130) + n, r)); c.fillStyle = nxWlA(near ? "cy" : "blue", .12 + .12 * z + .75 * tw); const s = 1.1 + .9 * tw; c.fillRect(x - s / 2, y0 - H * (.04 + .92 * r / (R - 1)) - s / 2, s, s); }
        continue;
      }
      c.fillStyle = nxWlA("blue", .34); c.fillRect(x - cw * .3, y0, cw * .6, 1);
      const gold = q.k === "prices" && n / N < sw, bw = Math.max(1.4, cw * .62);
      if (G[n] > .01) { c.fillStyle = nxWlA(gold ? "gold" : "ok", .92); c.fillRect(x - bw / 2, y0 - 1.5 - H * G[n], bw, H * G[n]); }
      if (G[n + N] > .01) { c.fillStyle = nxWlA(gold ? "gold" : "no", .92); c.fillRect(x - bw / 2, y0 + 2.5, bw, b.h * .4 * G[n + N]); }
    }
    if (sw >= 1.2 && sw < 2) m.sold = 1;
    if (!late) nxWlHead(c, Math.max(b.x + 1, hx), b.y, y0 + 4, t, 1, "cy");
    else if (sw < 1) nxWlHead(c, b.x + b.w * sw, b.y, b.y + b.h, t, -1, q.k === "sales" ? "no" : "gold", .8);
    if (b.big) { nxWlTxt(c, nxV3T("30 DAYS AGO", "HÁ 30 DIAS"), b.x, b.y + b.h + 12, 12, nxWlA("blue", .8), "left"); nxWlTxt(c, nxV3T("NOW", "AGORA"), b.x + b.w, b.y + b.h + 12, 12, nxWlA("blue", .8), "right"); }
  },
  txs(c, b, t, q) {                                                         // each square is a transaction being opened
    const rc = (q.f && q.f.rc) || [0, (q.f && q.f.txs) || 24], tot = Math.max(1, rc[1]);
    let s = Math.min(b.big ? 22 : 13, Math.sqrt(b.w * b.h / Math.min(tot, 400))); s = Math.max(5, s);
    const cols = Math.max(1, Math.floor(b.w / s)), rows = Math.max(1, Math.floor(b.h / s)), n = Math.min(tot, cols * rows), done = q.p * n, ox = b.x + (b.w - Math.min(n, cols) * s) / 2, oy = b.y + (b.h - Math.ceil(n / cols) * s) / 2;
    for (let i = 0; i < n; i++) {
      const x = ox + (i % cols) * s, y = oy + Math.floor(i / cols) * s, on = i < done, hot = i === Math.floor(done);
      c.fillStyle = hot ? nxWlA("ink", .95) : on ? nxWlA("ok", .35 + .5 * nxWlH("t", i)) : nxWlA("blue", .16); c.fillRect(x + 1, y + 1, s - 2, s - 2);
      if (hot) nxWlGlow(c, x + s / 2, y + s / 2, s * 1.6, "ok", .7);
    }
  },
  // A TOKEN -------------------------------------------------------------------------------------------------------------------------------
  meta(c, b, t, q) {
    const x = b.x + b.w / 2, y = b.y + b.h / 2, r = b.h * .34, e = nxWlE(t / 700), T = nxWlTok(q.j.address, q.j.symbol || (q.f && q.f.sym));
    nxWlGlow(c, x, y, r * 2.3, "deep", .55); nxWlPic(c, T, x, y, r * (.7 + .3 * e), e);
    nxWlRing(c, x, y, r + 5 * b.k, 1.2 * b.k, nxWlA("cy", .8), t / 500, t / 500 + 1.6); nxWlRing(c, x, y, r + 5 * b.k, 1.2 * b.k, nxWlA("cy", .8), t / 500 + 3.1, t / 500 + 4.7);
    const sy = y - r + 2 * r * ((t / 900) % 1); c.fillStyle = nxWlA("cy", .55); c.fillRect(x - r, sy, 2 * r, 1.2);
  },
  market(c, b, t, q) {                                                      // value, liquidity and volume fill their tubes (log scale)
    const m = (q.f && q.f.m) || {}, L = [[nxV3T("VALUE", "VALOR"), m.fdv, 5e3, 1e6], [nxV3T("LIQ.", "LIQ."), m.liq, 1e3, 2e5], [nxV3T("VOL.", "VOL."), m.v24, 5e2, 2e5]], cw = b.w / 3;
    L.forEach(([n, val, lo, hi], i) => {
      const x = b.x + cw * (i + .5), w = Math.min(26 * b.k, cw * .5), h = b.h * .62, y = b.y + b.h * .82, p = val > 0 ? Math.max(.05, Math.min(1, Math.log(val / lo) / Math.log(hi / lo))) : 0, e = nxWlE((t - 130 * i) / 800);
      c.fillStyle = nxWlA("blue", .13); c.fillRect(x - w / 2, y - h, w, h);
      const g = c.createLinearGradient(0, y - h, 0, y); g.addColorStop(0, nxWlA("cy", .95)); g.addColorStop(1, nxWlA("deep", .85)); c.fillStyle = g; c.fillRect(x - w / 2, y - h * p * e, w, h * p * e);
      if (p * e > 0) { c.fillStyle = "#fff"; c.fillRect(x - w / 2, y - h * p * e, w, 1.2); }
      nxWlTxt(c, n, x, y + 8 * b.k, 8.5 * b.k, nxWlA("ink", .7)); nxWlTxt(c, val == null ? "—" : nxV3Usd(val).replace(/\s?mil/, "k"), x, b.y + 5 * b.k, 9.5 * b.k, nxWlA("ink", .95));
    });
  },
  contract(c, b, t, q) {                                                    // the 19 checks of the contract, one by one
    const x = b.x + b.w / 2, y = b.y + b.h / 2, r = b.h * .4, N = 19, on = Math.min(N, t / 60), bad = q.st === "no" ? Math.max(1, (q.r || []).length) : 0;
    for (let i = 0; i < N; i++) {
      const a = -1.5708 + i * 6.2832 / N, no = bad && i >= N - bad;
      nxWlRing(c, x, y, r, 4 * b.k, nxWlA(i < on ? no ? "no" : "ok" : "blue", i < on ? .9 : .18), a + .05, a + 6.2832 / N - .05);
    }
    c.beginPath(); const s = r * .52; c.moveTo(x, y - s); c.lineTo(x + s * .8, y - s * .6); c.quadraticCurveTo(x + s * .8, y + s * .55, x, y + s); c.quadraticCurveTo(x - s * .8, y + s * .55, x - s * .8, y - s * .6); c.closePath();
    c.fillStyle = nxWlA("deep", .3); c.fill(); c.lineWidth = 1.2 * b.k; c.strokeStyle = nxWlA("blue", .9); c.stroke();
    if (on >= N) nxWlMark(c, x, y, s * .5, q.st === "no" ? "no" : q.st === "ok" ? "ok" : "q");
  },
  trades(c, b, t, q) {                                                      // the last trades of the pool: buys up, sells down, size = US$
    const v = (q.v && q.v.t) || "", n = v.length / 2, f = (q.f && q.f.tr) || {}, y = b.y + b.h * .5;
    c.fillStyle = nxWlA("blue", .3); c.fillRect(b.x, y - .5, b.w, 1);
    if (!n) {                                                               // (a server from before the drawing data: one dot for each real seller)
      const s = Math.min(40, f.sel || 0);
      for (let i = 0; i < s; i++) { const e = nxWlE((t - i * 45) / 420); nxWlDot(c, b.x + b.w * (i + .5) / s, y + b.h * .2 * e, 2 * b.k * e, nxWlA("no", .9)); }
      return;
    }
    const cw = b.w / n, now = Math.floor(t / 90) % (n + 26);
    for (let i = 0; i < n; i++) {
      const k = v[2 * i], u = nxWlN(v[2 * i + 1]) / 30, e = nxWlE((t - i * 28) / 380), x = b.x + cw * (i + .5), buy = k === "b", h = b.h * .46 * (.14 + .86 * Math.min(1, u)) * e, y1 = buy ? y - h : y + h, col = buy ? "ok" : "no";
      nxWlLine(c, x, y, x, y1, Math.max(1, cw * .34), nxWlA(col, .42)); nxWlDot(c, x, y1, Math.max(1.3, Math.min(4 * b.k, cw * (.34 + .3 * u))) * (i === now ? 1.5 : 1), nxWlA(col, i === now ? 1 : .92));
      if (i === now) nxWlGlow(c, x, y1, 10 * b.k, col, .9);
      if (k === "D") nxWlRing(c, x, y1, 6 * b.k, 1.2, nxWlA("no", 1));
    }
  },
  dev(c, b, t, q) {                                                         // the dev in the middle, the wallets of its group around; red = sold
    const g = nxWlGroup(q), x = b.x + b.w / 2, y = b.y + b.h / 2, n = Math.max(0, g.length - 1), f = (q.f && q.f.dv) || {}, R = Math.min(b.h * .4, b.w * .3), sq = Math.min(2.1, b.w / b.h * .82), read = f.read || 0, me = g[0] || {k: "d"};
    const cur = q.st === "run" && read < g.length ? read : -1;
    for (let i = 0; i < n; i++) {
      const o = g[i + 1], ring = n > 16 && i % 2 ? .66 : 1, a = -1.5708 + 6.2832 * i / n + t / 16000, e = nxWlE((t - 60 * i) / 500), px = x + Math.cos(a) * R * sq * ring * e, py = y + Math.sin(a) * R * ring * e, col = o.sold ? "no" : i + 1 < read || q.st !== "run" ? "blue" : "deep";
      nxWlLine(c, x, y, px, py, o.sold ? 1.3 : .8, nxWlA(col, o.sold ? .75 : .35)); nxWlDot(c, px, py, (o.sold ? 3.4 : 2.6) * b.k, nxWlA(col, .95));
      if (o.sold) nxWlGlow(c, px, py, (9 + 3 * Math.sin(t / 240 + i)) * b.k, "no", .75);
      if (i + 1 === cur) { nxWlRing(c, px, py, 6 * b.k, 1.2, nxWlA("cy", .95), t / 200, t / 200 + 4); const u = (t / 700) % 1; nxWlDot(c, px + (x - px) * u, py + (y - py) * u, 1.6 * b.k, nxWlA("cy", 1)); }
    }
    const col = me.sold ? "no" : "gold", r = b.h * .15; nxWlGlow(c, x, y, r * 3, col, .6); nxWlDot(c, x, y, r, "#0c1233"); nxWlRing(c, x, y, r, 1.6 * b.k, nxWlA(col, 1));
    nxWlTxt(c, "DEV", x, y + .5, r * .95, nxWlA(col, 1)); if (q.st === "run") nxWlRing(c, x, y, r + 4 * b.k, 1.2 * b.k, nxWlA("cy", .8), t / 420, t / 420 + 1.7);
  },
  deep(c, b, t, q) {                                                        // the hours around the launch: who moved money with the dev, and when
    const g = nxWlGroup(q), y = b.y + b.h * .84, m = q.v && q.v.m && q.v.m !== "-" ? (nxWlN(q.v.m) + .5) / 36 : .72, X = p => b.x + b.w * p, mx = X(m), f = (q.f && q.f.dp) || {}, scan = !q.f || !f.ph || f.ph === "scan", p = scan && q.st === "run" ? q.p : 1;
    for (let i = 0; i < 72; i++) { const u = (i + .5) / 72; c.fillStyle = nxWlA(u < p ? "cy" : "blue", u < p ? .5 : .18); c.fillRect(X(u) - .5, y - (i % 6 ? 1.5 : 3), 1, i % 6 ? 3 : 6); }
    nxWlLine(c, mx, b.y + b.h * .1, mx, y, 1, nxWlA("gold", .35)); if (b.big) nxWlTxt(c, nxV3T("LAUNCH", "LANÇAMENTO"), mx, b.y + 2, 12, nxWlA("gold", .95));
    const dy = b.y + b.h * .24, dr = b.h * .11, at = [];
    const many = {}; g.slice(1).forEach(o => { many[o.pos] = (many[o.pos] || 0) + 1; });    // wallets of the same moment open like a fan
    g.slice(1).forEach((o, i) => { const u = o.pos < 0 ? .06 + .88 * nxWlH("d", i) : (o.pos + .5) / 36, w = Math.min(.24, .03 * (many[o.pos] - 1)); if (o.pos < 0) { at.push([mx + (i - (g.length - 2) / 2) * Math.min(9 * b.k, b.w * .5 / g.length), dy + dr * 2.4, o, i]); return; } if (u > p + .01) return; at.push([X(Math.max(.02, Math.min(.98, u + w * (2 * nxWlH("j", i) - 1)))), b.y + b.h * (.34 + .4 * nxWlH("y", i)), o, i]); });     // a wallet whose moment is not known stays by the dev, off the line of time
    for (const [x, yy, o, i] of at) {
      const col = o.sold ? "no" : o.k === "f" ? "gold" : "blue"; c.beginPath(); c.moveTo(mx, dy); c.quadraticCurveTo((mx + x) / 2, dy - b.h * .06, x, yy); c.lineWidth = o.sold ? 1.3 : .8; c.strokeStyle = nxWlA(col, o.sold ? .8 : .34); c.stroke();
      if (o.pos >= 0) nxWlLine(c, x, yy, x, y, .8, nxWlA(col, .22)); nxWlDot(c, x, yy, (o.sold ? 3.4 : 2.7) * b.k, nxWlA(col, 1)); if (o.sold) nxWlGlow(c, x, yy, (10 + 3 * Math.sin(t / 240 + i)) * b.k, "no", .8);
      const u = (t / 1500 + i * .37) % 1; if (q.st === "run" && u < .7) { const w = u / .7, z = 1 - w; nxWlDot(c, z * z * mx + 2 * z * w * (mx + x) / 2 + w * w * x, z * z * dy + 2 * z * w * (dy - b.h * .06) + w * w * yy, 1.2 * b.k, nxWlA("ink", .8)); }
    }
    const me = g[0] || {}, col = me.sold ? "no" : "gold"; nxWlGlow(c, mx, dy, dr * 2.6, col, .6); nxWlDot(c, mx, dy, dr, "#0c1233"); nxWlRing(c, mx, dy, dr, 1.4 * b.k, nxWlA(col, 1)); nxWlTxt(c, "DEV", mx, dy + .5, dr * .92, nxWlA(col, 1));
    if (q.st === "run") nxWlHead(c, scan ? X(p) : X((t / 2600) % 1), b.y + b.h * .06, y + 3, t, -1, scan ? "cy" : "gold", scan ? 1 : .7);
    if (b.big) { nxWlTxt(c, nxV3T("3 H BEFORE", "3 H ANTES"), b.x, b.y + b.h + 12, 12, nxWlA("blue", .8), "left"); nxWlTxt(c, nxV3T("1 H AFTER", "1 H DEPOIS"), b.x + b.w, b.y + b.h + 12, 12, nxWlA("blue", .8), "right"); }
  },
  links(c, b, t, q) {                                                       // the wallets of the map in a ring; the ones that traded it light up
    const x = b.x + b.w / 2, y = b.y + b.h / 2, W = nxWlRob(), n = W.length || 1, rx = Math.min(b.w * .46, b.h * 1.15), ry = b.h * .44, l = (q.v && q.v.l) || "", hit = new Map(), a0 = (t / 2400 * 6.2832) % 6.2832;
    for (let i = 0; i + 8 < l.length; i += 9) hit.set(l.slice(i, i + 8), l[i + 8] === "!");
    W.forEach((w, i) => {
      const a = -1.5708 + 6.2832 * i / n, px = x + Math.cos(a) * rx, py = y + Math.sin(a) * ry, h = hit.get(w.full.slice(2, 10)), d = (a0 - 6.2832 * i / n + 12.5664) % 6.2832, near = q.st === "run" ? Math.max(0, 1 - d / 1.1) : 0;
      if (h != null) { nxWlLine(c, px, py, x, y, 1.1, nxWlA(h ? "gold" : "cy", .6)); nxWlDot(c, px, py, 3.4 * b.k, nxWlA(h ? "gold" : "cy", 1)); nxWlGlow(c, px, py, 9 * b.k, h ? "gold" : "cy", .7); }
      else nxWlDot(c, px, py, (1.3 + near) * b.k, nxWlA(near ? "ink" : "blue", .3 + .7 * near));
    });
    nxWlGlow(c, x, y, b.h * .42, "deep", .5); nxWlPic(c, nxWlTok(q.j.address, q.j.symbol), x, y, b.h * .19);
  },
  map(c, b, t, q) {                                                         // the money of the dev: one line for each wallet linked to it
    const x = b.x + b.w / 2, y = b.y + b.h / 2, A = q.j.address, G = nxWlGroup(q).slice(1), n = G.length;
    for (let i = 0; i < n; i++) {
      const a = 6.2832 * (i + .5 * nxWlH(A, i)) / n, r = b.h * (.3 + .16 * nxWlH(A, i + 40)), px = x + Math.cos(a) * r * Math.min(2, b.w / b.h), py = y + Math.sin(a) * r, u = Math.min(1, ((t / 2600 + i / n) % 1) * 1.6), z = 1 - u, mxx = (x + px) / 2 - (py - y) * .3, my = (y + py) / 2 + (px - x) * .15;
      c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(mxx, my, px, py); c.lineWidth = .9; c.strokeStyle = nxWlA("blue", .28); c.stroke(); const o = G[i]; nxWlDot(c, px, py, 2.6 * b.k, nxWlA(o.sold ? "no" : "blue", .9));
      nxWlDot(c, z * z * x + 2 * z * u * mxx + u * u * px, z * z * y + 2 * z * u * my + u * u * py, 1.6 * b.k, nxWlA("gold", 1 - u * .4));
    }
    nxWlGlow(c, x, y, b.h * .4, "gold", .5); nxWlDot(c, x, y, b.h * .14, "#0c1233"); nxWlRing(c, x, y, b.h * .14, 1.5 * b.k, nxWlA("gold", 1)); nxWlTxt(c, "DEV", x, y + .5, b.h * .13, nxWlA("gold", 1));
  },
  place(c, b, t, q) {                                                       // the ladder of the list
    const p = (q.f && q.f.pl) || {}, N = 14, at = p.p ? Math.min(N, p.p) : N, e = nxWlE(t / 1300), rh = b.h / N, y = b.y + rh * (N - (N - at + 1) * e + .5);
    for (let i = 0; i < N; i++) { c.fillStyle = nxWlA(i < 10 ? "gold" : "blue", i < 10 ? .5 : .25); c.fillRect(b.x + b.w * .2, b.y + rh * (i + .5), b.w * .6, 1); }
    nxWlGlow(c, b.x + b.w / 2, y, b.h * .3, at <= 10 ? "gold" : "blue", .7); nxWlPic(c, nxWlTok(q.j.address, q.j.symbol), b.x + b.w / 2, y, b.h * .13);
    if (p.p) nxWlTxt(c, "#" + p.p, b.x + b.w / 2 + b.h * .3, y, 14 * b.k, nxWlA("ink", 1), "left");
  },
  wait(c, b, t, q) {
    const x = b.x + b.w / 2, y = b.y + b.h / 2, r = b.h * .28;
    q.j.kind === "token" ? nxWlPic(c, nxWlTok(q.j.address, q.j.symbol), x, y, r, .8) : nxWlTxt(c, q.j.address.slice(2, 6), x, y, r, nxWlA("ink", .8), "center", 0);
    for (let i = 0; i < 12; i++) nxWlDot(c, x + Math.cos(i * .5236) * r * 1.5, y + Math.sin(i * .5236) * r * 1.5, 1.6 * b.k, nxWlA("gold", .2 + .8 * Math.max(0, 1 - ((t / 90 - i + 1200) % 12) / 6)));
  },
  res(c, b, t, q) {                                                         // the answer
    const x = b.x + b.w / 2, y = b.y + b.h / 2, r = b.h * .3, k = q.vd || "q", col = k === "ok" ? "ok" : k === "no" ? "no" : k === "watch" ? "amb" : "blue", e = nxWlE(t / 480);
    if (q.fresh && t < 1300) nxWlRing(c, x, y, r + b.h * .9 * nxWlE(t / 1300), 2 * b.k, nxWlA(col, .8 * (1 - t / 1300)));
    nxWlGlow(c, x, y, r * 2.5, col, .4 * e + .08 * Math.sin(t / 700));
    if (q.j.kind === "token") nxWlPic(c, nxWlTok(q.j.address, q.j.symbol), x, y, r * (.8 + .2 * e), e); else { nxWlDot(c, x, y, r, "#0d1540"); nxWlTxt(c, q.j.address.slice(2, 6), x, y, r * .72, nxWlA("ink", .95 * e), "center", 0); }
    nxWlRing(c, x, y, r + 2.5 * b.k, 1.8 * b.k, nxWlA(col, .95), -1.5708, -1.5708 + 6.2832 * e); nxWlMark(c, x + r * .82, y + r * .78, r * .36 * e + .1, k === "nc" ? "q" : k);
  },
  // THE ROBOTS ----------------------------------------------------------------------------------------------------------------------------
  vig(c, b, t, q) {                                                         // the watch: every wallet of the map on a scope; a trade makes one ring
    const x = b.x + b.w / 2, y = b.y + b.h / 2, rx = Math.min(b.w * .49, b.h * 1.3), ry = b.h * .49, W = nxWlRob(), n = W.length || 1, a0 = (t / 3600 * 6.2832) % 6.2832, ev = q.ev;
    [1, .66, .33].forEach(k => { c.beginPath(); c.ellipse(x, y, rx * k, ry * k, 0, 0, 6.2832); c.lineWidth = .8; c.strokeStyle = nxWlA("blue", .2); c.stroke(); });
    for (let i = 0; i < 14; i++) nxWlLine(c, x, y, x + Math.cos(a0 - i * .05) * rx, y + Math.sin(a0 - i * .05) * ry, 1.4, nxWlA("cy", .5 * (1 - i / 14) * (1 - i / 14)));
    W.forEach((w, i) => {
      const a = 6.2832 * nxWlH(w.full, 3), r = .14 + .82 * Math.sqrt((i + .5) / n), px = x + Math.cos(a) * rx * r, py = y + Math.sin(a) * ry * r, d = (a0 - a + 12.5664) % 6.2832, lit = Math.max(0, 1 - d / 2.4), me = ev && ev.wallet === w.full;
      if (me) { const col = ev.side === "buy" ? "ok" : "no", u = (q.et / 1100) % 1; nxWlGlow(c, px, py, 13 * b.k, col, .85); nxWlRing(c, px, py, (3 + 13 * u) * b.k, 1.4, nxWlA(col, 1 - u)); nxWlDot(c, px, py, 3.4 * b.k, nxWlA(col, 1)); }
      else nxWlDot(c, px, py, (1.3 + .9 * lit) * b.k, nxWlA(lit > .05 ? "ink" : "blue", .32 + .68 * lit));
    });
  },
  top(c, b, t, q) {                                                         // the list being read again and again: the ring says how fresh each reading is
    const L = q.list, n = L.length, cols = b.big ? Math.max(1, n) : Math.ceil(n / 2), rows = b.big ? 1 : 2, cw = b.w / Math.max(1, cols), rh = b.h / rows, r = Math.min(cw * .36, rh * .36), now = Date.now() / 1000;
    L.forEach((o, i) => {
      const x = b.x + cw * (i % cols + .5), y = b.y + rh * (Math.floor(i / cols) + .5), hot = i === q.hot, age = o.rf ? (now - o.rf) / 3600 : 1, fr = Math.max(.04, 1 - Math.min(1, age)), col = q.col || "ok";
      if (hot) nxWlGlow(c, x, y, r * 2.3, "cy", .7);
      nxWlPic(c, o.t, x, y, r * (hot ? 1.06 : .94), q.want ? .25 : hot ? 1 : .82); if (q.want) return; nxWlRing(c, x, y, r + 1.8 * b.k, 1.6 * b.k, nxWlA("blue", .18)); nxWlRing(c, x, y, r + 1.8 * b.k, 1.6 * b.k, nxWlA(col, .9), -1.5708, -1.5708 + 6.2832 * fr);
      if (hot) { nxWlRing(c, x, y, r + 4.6 * b.k, 1.3 * b.k, nxWlA("cy", .95), t / 260, t / 260 + 2.2); const sy = y - r + 2 * r * ((t / 700) % 1); c.fillStyle = nxWlA("cy", .6); c.fillRect(x - r, sy, 2 * r, 1.2); }
    });
    if (q.want) NXWLS.meta(c, b, q.et, {j: {address: q.want.token, symbol: q.want.sym}});
  },
  px(c, b, t, q) {                                                          // the prices: each column is the change in an hour; it flashes when the quote moves
    const L = q.list, n = Math.max(1, L.length), cw = b.w / n, y = b.y + b.h * .4, H = b.h * .36, now = performance.now(), mx = Math.max(5, ...L.map(o => Math.abs(o.v || 0)));
    c.fillStyle = nxWlA("blue", .3); c.fillRect(b.x, y - .5, b.w, 1);
    L.forEach((o, i) => {
      const x = b.x + cw * (i + .5), g = q.m.b || (q.m.b = {}), to = Math.sign(o.v || 0) * Math.sqrt(Math.abs(o.v || 0) / mx), fl = o.at ? Math.max(0, 1 - (now - o.at) / 2600) : 0, col = to >= 0 ? "ok" : "no", w = Math.min(9 * b.k, cw * .5);
      g[o.t.id] = (g[o.t.id] || 0) + (to - (g[o.t.id] || 0)) * .12; const h = H * g[o.t.id];
      c.fillStyle = nxWlA(col, .55 + .45 * fl); c.fillRect(x - w / 2, h >= 0 ? y - h : y, w, Math.max(1.5, Math.abs(h)));
      if (fl > 0) { nxWlGlow(c, x, y - h, 13 * b.k, o.d > 0 ? "ok" : "no", fl); nxWlTxt(c, o.d > 0 ? "▲" : "▼", x, y - h + (o.d > 0 ? -7 : 7) * b.k - 4 * (1 - fl) * o.d, 8 * b.k, nxWlA(o.d > 0 ? "ok" : "no", fl), "center", 0); }
      nxWlPic(c, o.t, x, b.y + b.h - 5.5 * b.k, Math.min(5.5 * b.k, cw * .42), .9);
    });
  },
};
function nxWlRob() { return ee.length ? ee : []; }
// the dev's group: first the dev. Without the drawing data (a server from before it) only as many as it said, with no place in time
function nxWlGroup(q) {
  const s = (q.v && q.v.g) || "", L = [];
  for (let i = 0; i + 2 < s.length; i += 3) L.push({k: s[i], pos: s[i + 1] === "-" ? -1 : nxWlN(s[i + 1]), sold: s[i + 2] === "!"});
  if (!L.length) { const f = q.f || {}, n = Math.min(28, (f.dp && f.dp.w) || (f.dv && f.dv.cl) || 1); for (let i = 0; i < n; i++) L.push({k: i ? "q" : "d", pos: -1, sold: !i && f.dv && f.dv.st === "SOLD"}); }
  return L;
}

// the name of the phase in one or two words (the queue screen keeps the long ones)
const NXWLP = {addr: ["ADDRESS", "ENDEREÇO"], days: ["30 DAYS", "30 DIAS"], sales: ["SALES", "VENDAS"], txs: ["RECEIPTS", "RECIBOS"], prices: ["PRICES", "PREÇOS"], meta: ["TOKEN", "TOKEN"], market: ["MARKET", "MERCADO"], contract: ["CONTRACT", "CONTRATO"],
  trades: ["TRADES", "NEGÓCIOS"], dev: ["THE DEV", "O DEV"], deep: ["LAUNCH", "LANÇAMENTO"], links: ["WALLETS", "CARTEIRAS"], map: ["DEV MAP", "MAPA DO DEV"], place: ["PLACE", "LUGAR"]};

// ---- what each analysis is doing. A phase that ended between two looks is played once, fast, with what it found; then the one of now.
const NXWLB = {days: "days", sales: "days", prices: "days"};               // phases that share a drawing
function nxWlWork(j, k) {                                                   // [done, total] of the phase of now
  const f = (j.live && j.live.f) || {}, d = j.detail || {};
  if (k === "days") return d.of ? [d.blocks, d.of] : f.days != null ? [f.days, f.of || 30] : null;
  if (k === "sales") return f.out || null;
  if (k === "txs") return f.rc || null;
  if (k === "deep") return f.dp && f.dp.of && (!f.dp.ph || f.dp.ph === "scan") ? [f.dp.b, f.dp.of] : null;
  if (k === "links") return f.lk && f.lk.to ? [f.lk.b, f.lk.to] : null;
  if (k === "map") return f.mp && f.mp.of ? [f.mp.b, f.mp.of] : null;
  return null;
}
function nxWlSee(j, at) {
  let m = NXWL.job.get(j.id);
  if (!m) { NXWL.job.set(j.id, m = {seen: new Set(), q: [], k: "", kt: 0, w: null, sh: 0, at: 0, born: performance.now()}); if (NXWL.job.size > 60) NXWL.job.delete(NXWL.job.keys().next().value); }
  m.j = j; if (j.slot != null) m.slot = j.slot;
  if (m.at === at) return m;
  m.at = at;
  const L = self.NXSC && NXSC.phases ? NXSC.phases(Object.assign({status: "running"}, j)) : [], run = L.find(p => p.st === "run");
  for (const p of L) if (p.st !== "wait" && p.st !== "run" && !m.seen.has(p.k)) { m.seen.add(p.k); p.st !== "skip" && m.q.push(p.k); }
  m.L = L;
  const k = run ? run.k : "", w = nxWlWork(j, k), now = performance.now();
  if (m.run !== k || !w || !m.w || m.w.of !== w[1]) { m.run = k; m.w = w ? {b: w[0], of: w[1], at: now, r: j.startedAt && k !== "links" ? w[0] / Math.max(5e3, Date.now() - ((run && run.t) || j.startedAt)) : 0} : null; m.sh = w ? w[0] : 0; }
  else if (w[0] !== m.w.b) { const dt = Math.max(3e3, now - m.w.at); m.w = {b: w[0], of: w[1], at: now, r: Math.max(0, .5 * m.w.r + .5 * (w[0] - m.w.b) / dt)}; }
  return m;
}
// how far the reading is right now: at the speed measured in the last looks, for at most 25 s, and never past the end
function nxWlNow(m) {
  if (!m.w) return 0;
  const to = Math.min(m.w.of * .995, m.w.b + m.w.r * Math.min(25e3, performance.now() - m.w.at));
  m.sh += (Math.max(m.sh, to) - m.sh) * .12;
  return m.sh / m.w.of;
}
function nxWlPhase(m, now) {
  if (m.q.length && (!m.k || !m.re || now - m.kt > (m.q.length > 3 ? 1150 : 1700))) { m.k = m.q.shift(); m.kt = now; m.re = 1; }
  else if (m.re && now - m.kt > 1700 || !m.k || !m.re && m.k !== m.run) { m.re = 0; if (m.k !== m.run) { m.k = m.run; m.kt = now; } }
  return m.k;
}

// ---- which TV shows what: the analysis of its slot; the answer, for 14 seconds; the next in the line; else a robot
function nxWlRobots() {
  const L = [], a = typeof nxV3Act === "object" && nxV3Act.data;
  if (a && Array.isArray(a.events) && a.events.length) { self.nxNuTv && L.push("neu"); L.push("vig"); }
  if (typeof nxV3Top === "function" && nxV3Top()) L.push("top");
  if (typeof nxV3Base === "function") for (const c of NXV3OWN) if (nxV3Base(c) && nxV3Base(c).list.length) L.push(c);
  if (NXWL.px.size) L.push("px");
  if (NXWL.d && NXWL.d.recent && NXWL.d.recent.length) L.push("last");
  return L;
}
self.nxWlTvOf = slot => Math.min(slot + 1 + (NXWL.neu || 0), NXWL.w.length || 5);         // the number of the screen where an analysis is (also said by the queue)
function nxWlAssign() {
  const d = NXWL.d || {}, n = NXWL.w.length, out = new Array(n), now = performance.now(), runs = self.NXTV && NXTV.runs ? NXTV.runs(d).slice() : [], R = nxWlRobots();
  NXWL.neu = R.includes("neu") ? 1 : 0;
  if (NXWL.neu) { out[0] = {k: "rob", r: "neu", id: "neu"}; R.splice(R.indexOf("neu"), 1); }      // the first screen is always the neurons
  if (runs.length > n - NXWL.neu) runs.splice(n - 2, 2, runs[n - 2 + Math.floor(now / 11e3) % 2]);            // five analyses and four screens left: the last two take turns
  for (const r of runs) { const w = r.slot != null ? nxWlTvOf(r.slot) - 1 : -1, i = w >= 0 && w < n && !out[w] ? w : out.findIndex((x, k) => !out[k]); if (i >= 0) { out[i] = {k: "run", j: r, id: r.id}; nxWlSee(r, d.at || 0).tv = i; } }
  for (const r of d.recent || []) {
    const m = NXWL.job.get(r.id);
    if (!m || m.gone) continue;
    if (!m.end) m.end = now;
    if (now - m.end > 14e3) { m.gone = 1; continue; }
    const i = m.tv != null && !out[m.tv] ? m.tv : -1; if (i >= 0) out[i] = {k: "res", j: r, id: "r" + r.id, fresh: 1};
  }
  const next = d.waiting ? (d.next || []).slice() : [];
  for (let i = 0; i < n && next.length; i++) if (!out[i] && i < (d.slots || 1) + NXWL.neu) { const j = next.shift(); out[i] = {k: "wait", j, id: "w" + j.id}; }
  // the robots: each free TV keeps its own; when there are more robots than TVs, one of them changes every 11 seconds
  const free = []; for (let i = 0; i < n; i++) out[i] || free.push(i);
  const has = new Set();
  for (const i of free) { const s = NXWL.w[i]; if (s.rob && R.includes(s.rob) && !has.has(s.rob)) has.add(s.rob); else s.rob = ""; }
  const rest = () => R.filter(k => !has.has(k)).sort((x, y) => (NXWL.use.get(x) || 0) - (NXWL.use.get(y) || 0));
  for (const i of free) if (!NXWL.w[i].rob) { const k = rest()[0]; if (k) { has.add(k); NXWL.w[i].rob = k; NXWL.use.set(k, now); } }
  if (free.length && rest().length && now - (NXWL.turn || 0) > 11e3) {
    const i = free.slice().sort((x, y) => (NXWL.use.get(NXWL.w[x].rob) || 0) - (NXWL.use.get(NXWL.w[y].rob) || 0))[0], k = rest()[0];
    if (NXWL.turn) { NXWL.w[i].rob = k; NXWL.use.set(k, now); }
    NXWL.turn = now;
  }
  for (const i of free) out[i] = NXWL.w[i].rob ? {k: "rob", r: NXWL.w[i].rob, id: NXWL.w[i].rob} : {k: "off", id: "off"};
  return out;
}

// ---- the robots: what they are really doing, from the data the page already has
function nxWlEvents() {
  const a = nxV3Act.data, by = NXWL.ev && NXWL.ev.src === a.events ? null : new Set(ee.map(w => w.full));
  const seen = new Set();                                                   // one of each wallet, the newest first
  if (by) NXWL.ev = {src: a.events, L: a.events.filter(e => by.has(e.wallet) && !seen.has(e.wallet) && seen.add(e.wallet)).slice(0, 9), at: performance.now()};
  return NXWL.ev;
}
function nxWlRobot(s, now) {
  const r = s.a.r, t = Math.max(0, now - s.t0);
  if (r === "neu") return nxNuTv(now, s) || {q: {}, nm: "", tx: "", at: 0};
  if (r === "vig") {
    const E = nxWlEvents(), n = E.L.length, i = n ? Math.floor(Math.max(0, now - E.at) / 3400) % n : 0, e = E.L[i];
    if (!e) return {q: {}, nm: nxV3T("WATCH", "VIGIA"), tx: nxV3T("no trade in the last hours", "nenhuma operação nas últimas horas"), at: Date.parse(nxV3Act.data.updatedAt) / 1000};
    const w = ee.find(x => x.full === e.wallet), tk = te.find(x => x.full === e.token), ok = tk && !nxV3LiveFail(tk);
    return {q: {ev: e, et: Math.max(0, now - E.at) % 3400}, nm: nxV3T("WATCH", "VIGIA"), sub: ee.length + nxV3T(" wallets", " carteiras"), cls: e.side === "buy" ? "ok" : "no", at: Date.parse(nxV3Act.data.updatedAt) / 1000,
      tx: (w.off ? "OBS" : "#" + w.rank) + (e.side === "buy" ? nxV3T(" bought ", " comprou ") : nxV3T(" sold ", " vendeu ")) + (ok ? tk.sym : nxV3T("outside the filter", "fora do filtro")) + " · " + nxV3Usd(e.usd >= 10 ? Math.round(e.usd) : e.usd).replace(/[.,]00$/, "") + " · " + nxWlAgo(e.at).replace(/^há | ago$/g, "")};
  }
  if (r === "top" || NXNETS[r]) {
    const T = r === "top" ? nxV3Top() : nxV3Base(r), L = (r === "top" ? T.list.filter(x => x.mk === 1) : T.list).slice(0, 10).map(x => ({t: nxWlTok(x.token, x.sym), rf: x.rf || x.sc, k: x.token, s: x.sym})), sc = T.scanning, i0 = sc ? L.findIndex(o => o.k === sc.token) : -1;
    const by = L.map((o, i) => i).sort((x, y) => (L[y].rf || 0) - (L[x].rf || 0)), step = Math.floor(t / 2600), show = sc && step % 3 === 0, hot = show ? i0 : by[step % Math.max(1, by.length)], o = L[hot], ev = (T.events || []).find(e => Date.now() / 1000 - e.at < 5400 && (e.k === "in" || e.k === "out")), tell = ev && step % 6 === 5;
    const tx = show ? nxV3T("reading ", "lendo ") + sc.sym + (i0 < 0 ? nxV3T(", which wants in", ", que quer entrar") : nxV3T(" again now", " de novo agora"))
      : tell ? (ev.k === "in" ? "↑ " : "↓ ") + "$" + String(ev.sym).replace(/^\$/, "") + (ev.k === "in" ? nxV3T(" came in ", " entrou ") : nxV3T(" went out ", " saiu ")) + nxWlAgo(ev.at)
      : o ? o.s + nxV3T(": dev and contract read ", ": dev e contrato lidos ") + nxWlAgo(o.rf) : "";
    return {q: {list: L, hot, col: r === "base" ? "blue" : r === "ink" ? "nk" : "ok", want: show && i0 < 0 ? sc : null, et: t % 2600}, nm: r === "top" ? "TOP 10" : nxNet(r).s.toUpperCase(), sub: r === "top" ? "ROBINHOOD" : nxV3T(L.length + " tokens", L.length + " tokens"), cls: tell ? ev.k === "in" ? "ok" : "no" : show ? "cy" : "", tx, at: T.at};
  }
  if (r === "px") {
    const L = [...NXWL.px.values()].filter(o => o.on).slice(0, 10), mv = L.filter(o => o.at && now - o.at < 9e3).sort((x, y) => Math.abs(y.p) - Math.abs(x.p)), o = mv.length ? mv[Math.floor(t / 2300) % mv.length] : L[Math.floor(t / 2300) % Math.max(1, L.length)];
    return {q: {list: L, m: s}, nm: nxV3T("PRICES", "PREÇOS"), sub: nxV3T("EVERY 10 S", "A CADA 10 S"), cls: o && o.at && now - o.at < 9e3 ? o.d > 0 ? "ok" : "no" : "", at: NXWL.qAt / 1000,
      tx: !o ? "" : o.at && now - o.at < 9e3 ? o.t.sym + (o.d > 0 ? " ▲ " : " ▼ ") + nxWlPct(o.p) + nxV3T(" just now", " agora") : o.t.sym + " " + (o.v == null ? nxV3Usd(nxV3Value(o.t)) : (o.v > 0 ? "+" : "") + nxWlPct(o.v) + nxV3T(" in 1 h", " em 1 h"))};
  }
  const R = (NXWL.d.recent || []).slice(0, 6), i = Math.floor(t / 4200) % R.length, j = R[i], v = self.NXTV && NXTV.verdict ? NXTV.verdict(j.v, j.kind) : ["q", "", ""];
  return {q: {j, vd: j.v, m: {}}, scene: "res", tt: t % 4200, nm: self.NXTV && NXTV.label ? NXTV.label(j) : nxWlShort(j.address), sub: nxV3T("RESULT", "RESULTADO"), cls: v[0], tx: v[2] + " · " + nxWlAgo(j.doneAt / 1000), at: 0, job: j.id};
}
const nxWlPct = v => { const a = Math.abs(v); return (v < 0 && a >= .005 ? "−" : "") + nxV3NF(nxV3T("en-US", "pt-BR"), {maximumFractionDigits: a < 1 ? 2 : 1}, a < 1 ? "w2" : "w1").format(a) + "%"; };
// the quotes of every 10 s: what moved since the last one
function nxWlQuotes() {
  if (typeof nxMarket !== "object" || NXWL.q === nxMarket.quotes || typeof nxV3RadarList !== "function") return;
  NXWL.q = nxMarket.quotes;
  const L = nxV3RadarList(10), on = new Set(), now = performance.now(); let at = 0;
  for (const t of L) {
    const q = nxV3Quote(t); if (!q || !(q.priceUsd > 0)) continue;
    const o = NXWL.px.get(t.id) || {t, px: 0, d: 0, p: 0, at: 0}; at = Math.max(at, q.queriedAt); on.add(t.id);
    if (o.px && o.px !== q.priceUsd) { o.p = 100 * (q.priceUsd / o.px - 1); o.d = o.p > 0 ? 1 : -1; o.at = now; }
    o.t = t; o.px = q.priceUsd; o.v = Number.isFinite(q.change1h) ? q.change1h : null; NXWL.px.delete(t.id); NXWL.px.set(t.id, o);
  }
  if (at) NXWL.qAt = at;
  for (const [k, o] of NXWL.px) { o.on = on.has(k); if (!o.on && !on.size) NXWL.px.delete(k); }
}

// ---- one screen: the canvas and the few words over it
function nxWlScreen(el, i) {
  const s = {el, i, cv: el.querySelector("canvas"), hd: el.querySelector(".h b"), tm: el.querySelector(".h time"), nm: el.querySelector(".n b"), sb: el.querySelector(".n small"), tx: el.querySelector(".t"), pg: el.querySelector(".p i"), a: null, t0: 0, see: 1, rob: ""};
  s.c = s.cv.getContext("2d");
  const ro = new ResizeObserver(() => { s.fit = 1; nxWlKick(); }); ro.observe(s.cv);
  s.fit = 1;
  return s;
}
const NXWLH = '<canvas aria-hidden="true"></canvas><span class="h"><i></i><b></b><time></time></span><span class="n"><b></b><small></small></span><span class="t"></span><span class="p"><i></i></span>';
const nxWlFirst = s => { const L = String(s || "").split(" · "); return L[0] + (L.length > 1 ? " · +" + (L.length - 1) : ""); };   // a TV has room for one reason; the list is in the live investigation
function nxWlJob(s, job) { if (s.job !== job) { s.job = job; job ? s.el.setAttribute("data-scanq", job) : s.el.removeAttribute("data-scanq"); } }
function nxWlSet(el, v) { if (el._v !== v) { el._v = v; el.textContent = v; } }
function nxWlFit(s) {
  const w = s.cv.clientWidth, h = s.cv.clientHeight, r = Math.min(2, devicePixelRatio || 1);
  s.fit = 0; s.W = w; s.H = h; s.R = r;
  if (w && (s.cv.width !== Math.round(w * r) || s.cv.height !== Math.round(h * r))) { s.cv.width = Math.round(w * r); s.cv.height = Math.round(h * r); }
}
function nxWlPaint(s, now) {
  const a = s.a; if (!a) return;
  if (s.fit) nxWlFit(s);
  if (!s.W || !s.H) return;
  const c = s.c, big = s.big, pad = big ? 22 : 10, foot = big ? 20 : 0;
  let scene = "", q = {}, t = Math.max(0, now - s.t0), hd = "TV " + (big && self.nxWlTvOf ? nxWlTvOf(s.i) : s.i + 1), tm = "", nm = "", sb = "", tx = "", cls = "", bar = -1, job = "", dot = "rob";
  if (a.k === "run") {
    const m = NXWL.job.get(a.j.id), j = m.j, k = nxWlPhase(m, now) || "wait", p = (m.L || []).find(x => x.k === k) || {}, re = m.re;
    if (s.pk !== k) { s.pk = k; s.pt = m.kt || now; }
    t = Math.max(0, now - s.pt);
    q = {j, m, f: (j.live && j.live.f) || {}, v: (j.live && j.live.v) || null, k, st: p.st || "run", r: p.r, p: re ? 1 : m.w ? nxWlNow(m) : 0};
    scene = NXWLS[k] ? k : NXWLB[k] || "wait"; job = j.id; dot = "run";
    const two = self.NXSC && NXSC.two && NXSC.two(j), l = NXTV.live && NXWL.d ? NXTV.live(NXWL.d, j) : null, fact = self.NXSC && NXSC.phaseFact ? NXSC.phaseFact(j, p) : "", why = p.st === "no" && NXSC.phaseWhy ? nxWlFirst(NXSC.phaseWhy(p)) : "", er = NXSC.early && NXSC.early(Object.assign({status: "running"}, j));
    if (two) hd += nxV3T(" · PHASE 2", " · FASE 2"); else hd += nxV3T(" · LIVE", " · AO VIVO");
    tm = j.startedAt ? NXSC.clock(Date.now() - j.startedAt) : ""; nm = NXTV.label(j); sb = NXWLP[k] ? nxV3T(NXWLP[k][0], NXWLP[k][1]) : p.short || "";
    tx = !re && k === "sales" && q.f.out && q.f.out[1] > 1 ? nxV3T("sales read ", "vendas lidas ") + q.f.out[0] + "/" + q.f.out[1] + (q.f.tok ? " · " + q.f.tok + " tokens" : "") : re ? (p.st === "no" ? "✕ " : p.st === "ok" ? "✓ " : "") + (why || fact || p.name || "") : k === "days" && m.w && m.w.of > 1e3 ? nxV3NF(nxV3T("en-US", "pt-BR"), {maximumFractionDigits: 0}, "wl0").format(Math.round(m.sh)) + nxV3T(" blocks read", " blocos lidos") + ((q.f.txs != null) ? " · " + q.f.txs + nxV3T(" trades", " transações") : "")
      : k === "deep" && m.w ? nxV3NF(nxV3T("en-US", "pt-BR"), {maximumFractionDigits: 0}, "wl0").format(Math.round(m.sh)) + nxV3T(" blocks of the launch", " blocos do lançamento") + (q.f.dp && q.f.dp.w > 1 ? " · " + q.f.dp.w + nxV3T(" wallets", " carteiras") : "") : fact || p.name || nxV3T("starting", "começando");
    cls = re ? p.st === "no" ? "no" : p.st === "ok" ? "ok" : "" : er ? er[0] : ""; if (!re && er && Math.floor(now / 3500) % 2) tx = er[1];
    bar = l ? l.p : j.progress || 0;
  } else if (a.k === "res" || a.k === "wait") {
    const j = a.j, v = a.k === "res" ? NXTV.verdict(j.v, j.kind) : null; job = j.id; q = {j, vd: j.v, fresh: a.fresh, m: {}}; scene = a.k; nm = NXTV.label(j); dot = a.k === "res" ? v[0] : "next";
    hd += a.k === "res" ? nxV3T(" · DONE", " · FEITO") : nxV3T(" · STARTING", " · COMEÇANDO"); tm = a.k === "res" ? nxWlAgo(j.doneAt / 1000) : ""; cls = v ? v[0] : ""; tx = v ? v[2] : nxV3T("next in the queue", "próximo da fila");
  } else if (a.k === "rob") {
    const r = nxWlRobot(s, now); q = r.q; scene = r.scene || (NXNETS[a.r] ? "top" : a.r); t = r.tt != null ? r.tt : t; nm = r.nm; sb = r.sub; tx = r.tx; cls = r.cls; job = r.job || "";
    if (r.at) tm = nxWlAgo(r.at);
    hd += a.r === "px" ? nxV3T(" · LIVE", " · AO VIVO") : a.r === "last" ? nxV3T(" · DONE", " · FEITO") : nxV3T(" · ROBOT", " · ROBÔ");
  }
  // words
  nxWlSet(s.hd, hd); nxWlSet(s.tm, big || NXWL.ph ? tm : tm.replace(/ (min|h) ago$/, (x, u) => u[0] + " ago")); nxWlSet(s.nm, nm); nxWlSet(s.sb, sb || "");
  if (s.tv !== tx) { s.tv = tx; s.tw = now; }
  const n = NXWL.still.matches || a.k === "run" && !(NXWL.job.get(a.j.id) || {}).re && s.cls === cls && s.last === scene ? 999 : Math.floor((now - s.tw) / 14); nxWlSet(s.tx, n >= tx.length ? tx : tx.slice(0, n) + "▌");
  s.last = scene;
  if (s.cls !== cls) { s.cls = cls; s.tx.className = "t " + (cls || ""); }
  const wl = /^0x/.test(nm); if (s.wl !== wl) { s.wl = wl; s.nm.className = wl ? "w" : ""; }
  if (s.dot !== dot) { s.dot = dot; s.el.dataset.d = dot; }
  nxWlJob(s, job);
  const bw = bar >= 0 ? Math.round(1000 * bar) / 10 : 0; if (s.bw !== bw) { s.bw = bw; s.pg.style.transform = "scaleX(" + bw / 100 + ")"; }
  // drawing
  c.setTransform(s.R, 0, 0, s.R, 0, 0); c.clearRect(0, 0, s.W, s.H);
  const f = NXWLS[scene]; if (!f) return;
  const b = {x: pad, y: big ? 14 : 3, w: s.W - 2 * pad, h: s.H - (big ? 14 : 6) - foot, big}; b.k = Math.max(.8, Math.min(2.2, b.h / 72));
  if (b.h > 14) f(c, b, NXWL.still.matches ? Math.max(t, 6e3) : t, q);
  // the change of what is on: a short sweep, as a set that tunes
  const z = (now - s.sw) / 260;
  if (z < 1 && !NXWL.still.matches) { c.fillStyle = nxWlA("ink", .5 * (1 - z)); c.fillRect(0, s.H * z, s.W, 1.5); for (let i = 0; i < 26; i++) { c.fillStyle = nxWlA("blue", .5 * (1 - z) * nxWlH(now, i)); c.fillRect(s.W * nxWlH(now, i + 50), s.H * nxWlH(now, i + 90), 14 * nxWlH(now, i + 7), 1); } }
}

// ---- the loop
function nxWlTick() {
  NXWL.raf = 0;
  const now = performance.now(), t0 = now, st = NXWL.st;
  nxWlQuotes();
  if (NXWL.on && now - (NXWL.asg || 0) > 400) { NXWL.asg = now; nxWlApply(); }
  const cov = self.nxCov && nxCov();
  // the TVs one after the other; when they do not fit in this frame, the rest of them wait for the next one (27/12/2026)
  if (!cov && !nxWlHid()) for (let k = 0, n = NXWL.w.length; k < n; k++) {
    const i = ((NXWL.rr || 0) + k) % n, s = NXWL.w[i];
    if (!s.see) continue;
    nxWlPaint(s, now);
    if (performance.now() - t0 > 9) { NXWL.rr = (i + 1) % n; break; }
  }
  if (st && st.a && st.cv.isConnected) nxWlPaint(st, now);
  NXWL.n++; NXWL.ms += (performance.now() - t0 - NXWL.ms) * .05;
  nxWlArm();
}
function nxWlHid() { return /\b(nxnu-on|mt-on|nxmf-on|fm-on)\b/.test(document.documentElement.className); }
function nxWlArm() {
  clearTimeout(NXWL.tm);
  if (document.hidden) return;
  const lite = document.documentElement.classList.contains("lite"), rest = self.nxPcRest && nxPcRest(), st = NXWL.st && NXWL.st.a && NXWL.st.cv.isConnected, idle = !st && ((self.nxCov && nxCov()) || nxWlHid() || !NXWL.w.some(s => s.see));
  const hot = !st && performance.now() < nxWlBusy(), ms = idle ? 700 : hot ? 200 : NXWL.still.matches ? 1000 : lite ? st ? 66 : 132 : rest && !st ? 66 : 33, n = performance.now();
  // on the same beat as the other slow drawings of the page: fewer different frames to put together
  NXWL.tm = setTimeout(() => { if (!NXWL.raf) NXWL.raf = (self.nxRaf0 || requestAnimationFrame)(nxWlTick); }, Math.max(1, ms - n % ms));
}
// a view is opening (or the map is in the hand): the page needs its frames, the TVs come back a moment later
function nxWlBusy() { return Math.max(self.nxHotT || 0, typeof NXCV !== "undefined" && NXCV.pc ? NXCV.pc.skip - 250 : 0); }
function nxWlKick() { if (NXWL.w.length || NXWL.st) { if (!NXWL.raf && !document.hidden) NXWL.raf = (self.nxRaf0 || requestAnimationFrame)(nxWlTick); } }

// ---- putting it on the page
function nxWlApply() {
  const A = nxWlAssign(), now = performance.now();
  NXWL.w.forEach((s, i) => {
    const a = A[i], key = a.k + a.id;
    if (s.key !== key) { s.key = key; s.t0 = now; s.sw = now; s.pk = ""; s.b = null; s.last = ""; s.el.dataset.k = a.k; }
    s.a = a;
    const l = a.k === "run" ? nxV3T("analysing ", "analisando ") + NXTV.label(a.j) + nxV3T(". Open the live investigation.", ". Abrir a investigação ao vivo.") : a.j ? NXTV.label(a.j) + nxV3T(". Open.", ". Abrir.")
      : ({neu: nxV3T("the neurons: the wallets trading, live. Open.", "os neurônios: as carteiras operando, ao vivo. Abrir."), vig: nxV3T("the watch of the wallets. Open the live activity.", "a vigia das carteiras. Abrir a atividade ao vivo."), top: nxV3T("the TOP 10 being read again. Open the tokens.", "o TOP 10 sendo relido. Abrir os tokens."), base: nxV3T("the Base tokens being read again. Open the tokens.", "os tokens da Base sendo relidos. Abrir os tokens."), px: nxV3T("the prices, every 10 seconds. Open the tokens.", "os preços, a cada 10 segundos. Abrir os tokens."), last: nxV3T("the last results. Open.", "os últimos resultados. Abrir.")})[a.r] || "";
    if (a.j) nxWlJob(s, a.j.id); else if (a.r !== "last") nxWlJob(s, "");    // also on a screen nobody has scrolled to yet
    if (s.lb !== l) { s.lb = l; s.el.setAttribute("aria-label", "TV " + (i + 1) + ": " + l); }
  });
  if (NXWL.ph) {
    const box = NXWL.ph.lastChild;                                          // the analyses come first, unless somebody is already moving the row
    if (box.scrollLeft < 8) NXWL.w.forEach(s => { const o = s.a.r === "neu" ? "-1" : s.a.k === "run" || s.a.k === "res" ? "0" : "1"; if (s.el.style.order !== o) s.el.style.order = o; });
    const r = self.NXTV && NXTV.runs ? NXTV.runs(NXWL.d || {}).length : 0; nxWlSet(NXWL.ph.querySelector("b"), nxV3T("WORKING NOW", "TRABALHANDO AGORA")); nxWlSet(NXWL.ph.querySelector("small"), r ? r + nxV3T(r === 1 ? " analysis running" : " analyses running", r === 1 ? " análise rodando" : " análises rodando") : nxV3T("robots on", "robôs ligados"));
  }
}
function nxWlPhone() { return typeof nxApOn === "function" && nxApOn(); }
function nxWlBuild() {
  const pc = !matchMedia("(max-width:1240px)").matches, ph = !pc && nxWlPhone(), mode = pc ? "pc" : ph ? "ph" : "";
  if (NXWL.mode === mode) return mode;
  NXWL.mode = mode;
  document.documentElement.classList.toggle("nxwl-pc", pc); document.documentElement.classList.toggle("nxwl-ph", ph);
  for (const s of NXWL.w) s.el.remove();
  NXWL.w = []; NXWL.ph && NXWL.ph.remove(); NXWL.ph = null;
  const mk = () => { const b = document.createElement("button"); b.type = "button"; b.className = "nxwl"; b.innerHTML = NXWLH; b.addEventListener("click", nxWlClick); return b; };
  if (pc) {
    const crt = X("#crt"); if (!crt) return "";
    crt.removeAttribute("aria-hidden");
    crt.querySelectorAll(".tv").forEach((t, i) => { const b = mk(); t.classList.add("nxwl-tv"); t.appendChild(b); NXWL.w.push(nxWlScreen(b, i)); });
  } else if (ph) {
    const at = X("#console .gwrap .fig"); if (!at) return "";
    const o = NXWL.ph = document.createElement("section"); o.id = "nxwlm"; o.setAttribute("aria-label", nxV3T("The system working now", "O sistema trabalhando agora"));
    o.innerHTML = '<header><i></i><b></b><small></small></header><div class="r"></div>'; at.after(o);
    const r = o.lastChild; for (let i = 0; i < (self.nxNuTv ? 6 : 5); i++) { const b = mk(); r.appendChild(b); NXWL.w.push(nxWlScreen(b, i)); }
  }
  if (NXWL.w.length && "IntersectionObserver" in self) {
    NXWL.io && NXWL.io.disconnect();
    NXWL.io = new IntersectionObserver(E => { for (const e of E) { const s = NXWL.w.find(x => x.el === e.target); if (s) s.see = e.isIntersecting ? 1 : 0; } nxWlKick(); }, {rootMargin: ph ? "-56px 0px -84px 0px" : "0px"});   // what is under the bars of the phone is not on the screen
    NXWL.w.forEach(s => NXWL.io.observe(s.el));
  }
  return mode;
}
// a TV with an analysis opens it (data-scanq, scripts/scan_queue.js); a robot opens the part of the page it feeds
function nxWlClick(ev) {
  const s = NXWL.w.find(x => x.el === ev.currentTarget), r = s && s.a && s.a.k === "rob" ? s.a.r : "";
  if (!r || r === "last") return;
  if (r === "neu") return nxNuOpen();
  if (r === "vig") {
    if (!dt(ut.view) || ut.list !== "wallets") X('#menu [data-menu="wallets"]').click();
    setTimeout(() => { const f = document.querySelector("[data-nx-v3-feed]"), o = f && (f.closest(".sec") || f); o && o.scrollIntoView({behavior: NXWL.still.matches ? "instant" : "smooth", block: "start"}); }, 120);
  } else { X('#menu [data-menu="tokens"]').click(); scrollTo({top: 0, behavior: "instant"}); }
}
// called by scripts/scan_tvs.js with each new copy of the queue. Says whether the screens are here (else the strip of before is drawn)
self.nxWlRender = d => {
  NXWL.d = d || null;
  const m = nxWlBuild(); NXWL.on = m ? 1 : 0;
  if (!m) return 0;
  NXWL.asg = 0; nxWlKick();
  return 1;
};
// the big screen inside the live investigation (scripts/scan_queue.js): one canvas that stays the same while the rest is written again
self.nxWlStage = (box, j) => {
  let s = NXWL.st;
  if (!box) { if (s) s.a = null; return; }
  if (!s) { const e = document.createElement("div"); e.className = "nxwl nxwl-big"; e.innerHTML = NXWLH; s = NXWL.st = nxWlScreen(e, 0); s.big = 1; }
  if (s.el.parentNode !== box) box.appendChild(s.el);
  const m = nxWlSee(j, j._at || Date.now());
  if (s.key !== j.id) { s.key = j.id; s.t0 = s.sw = performance.now(); s.pk = ""; }
  s.i = j.slot || 0; s.a = {k: "run", j: m.j}; s.fit = 1; nxWlKick();
};
self.nxWlDbg = (k, c, b, t, q) => k ? NXWLS[k](c, b, t, q) : ({mode: NXWL.mode, frames: NXWL.n, ms: Math.round(NXWL.ms * 100) / 100, shows: NXWL.w.map(s => s.a ? s.a.k + ":" + (s.a.r || (s.a.k === "run" ? (NXWL.job.get(s.a.j.id) || {}).k : "")) : ""), see: NXWL.w.map(s => s.see), px: NXWL.px.size});
document.addEventListener("visibilitychange", () => { document.hidden || nxWlKick(); });
// the robots do not wait for the queue
setTimeout(() => { if (!NXWL.on) nxWlRender(self.NXTV && NXTV.data); }, 3200);

/*nx-ui-game*/
// THE NEW DESIGN, STAGE 3 (02/01/2027, only on the work branch). The owner, after seeing stages 1 and 2 on the test site:
//   "Colocar o mapa de bolhas sendo o primeiro a abrir, tanto no mapa de tokens, quanto no mapa de wallets, quanto na parte de análises.
//    Ao clicar nas wallets o mapa vai se abrindo de leve e ao clicar em abrir ficha ele se revela mais, mesmo vale para tokens."
//   "O menu volta a ideia de parecer um menu de vídeo game… Efeitos sonoros ligados de fábrica. Mandy e música desligado com a opção da pessoa [ligar]."
//   "Ao ligar o alerta ligue a notificação… em breve terá também alertas no Telegram com base nas wallets que a pessoa segue."
//   "A parte da nota você fala sobre as 5 perguntas que o bot faz sem dar detalhes além disso."   "Troque beta por fase 1."
// This file: the map that opens in two steps, the card of the token that was picked, the game menu with its sound switches, the alerts that reach
// the person as a notification of the browser, and the five questions behind the score. Everything acts only with NXUI.on (key `redesenho`).

// ---- THE MAP OPENS IN TWO STEPS. A tap on a bubble of an overview opens the map lightly around it: the neighbours move away, the map comes a little
// closer, a few of its links come out of it (its tokens, or the wallets that traded it) and the card at the side says what it is. OPEN, or a second tap,
// reveals the rest: the page of the wallet or of the token, with its whole map. Only what the page already knows is drawn: the links of the site.
const NXUIK = {max: 8, maxS: 6, ms: 420, arc: 4.19};
// (the physics of the map is a key of its own, `fisica_bolhas`: without it the map still opens, the neighbours just do not move away)
const NXUIPH0 = {pk: null, pkk: 0, on: 0};
function nxUiPh() { return typeof NXPH === "object" ? NXPH : NXUIPH0; }
function nxUiPk() {
  const p = NXUI.pk, n = p && je[p.id];
  return NXUI.on && n && n.to > 0 && dt(ut.view) && nxUiMode() === "map" && !(typeof nxRjOn === "function" && nxRjOn()) ? p : null;
}
// the highlight of the map stays on the bubble that is open: the mouse leaving another one gives it back, and a bubble under the mouse is lit
// together with it. Right after the tap the map moves under a mouse that stands still: nothing else is lit until the mouse itself moves (NXUI.pq)
function nxUiPkHl(id) { const p = nxUiPk(); return p && (!id || NXUI.pq) ? p.id : id; }
function nxUiPkBoth(id) { const p = nxUiPk(); return p && p.id !== id ? [id, p.id] : [id]; }
function nxUiQuiet() { return !!(NXUI.pq && nxUiPk()); }
// what comes out of it: the links the site has, the ones it still holds first
function nxUiPkSats(n) {
  const w = n.k === "w", d = n.d, max = (NXCV.gw || 631) < 520 ? NXUIK.maxS : NXUIK.max;
  const L = (d.e || []).map(e => {
    const o = w ? se[e.t] : ae[e.w], c = !o || !je[o.id] ? null : typeof nxWiToken === "function" ? nxWiToken(w ? o : d) : null;
    return o && je[o.id] ? {o, m: je[o.id], hold: c && c.live ? !!(e.wi && e.wi.in) : e.rc > .5, rv: e.rv ?? e.al ?? 0} : null;
  }).filter(Boolean).sort((a, b) => b.hold - a.hold || (w ? b.rv - a.rv : (a.o.rank || 9999) - (b.o.rank || 9999)));
  return {L: L.slice(0, L.length > max ? max - 1 : max), more: L.length > max ? L.length - max + 1 : 0, n: L.length, held: L.filter(x => x.hold).length};
}
function nxUiPeek(id) {
  const n = id && je[id], S = NXCV, was = NXUI.pk;
  if (!n || !(n.to > 0)) {
    if (!was) return;
    NXUI.pk = null; nxUiPh().pk = null; nxUiPh().on = 1;
    if (dt(ut.view)) { try { nxGo(nxIV(ut.view), 420); NXusr = 0; } catch (e) {} nxCvHl(null); }
    return;
  }
  NXUI.pk = {id, at: performance.now(), s: null};
  NXUI.pq = [NXUI.mx || 0, NXUI.my || 0];
  nxUiPh().pk = n; nxUiPh().pkk = 2.2; nxUiPh().on = 1;
  // the map comes closer, lightly: the bubble at a size one can read, in the middle
  try {
    const k0 = Math.min((S.gw || 631) / 1e3, (S.gh || 500) / 560) || 1, slim = (S.gw || 631) < 520, R0 = n.r * n.ts * k0 * (n.k === "w" ? 1 : .8);
    const z = Math.max(1, Math.min(slim ? 3 : 2.4, (slim ? 27 : 38) / Math.max(1, R0))), wv = 1e3 / z, hv = 560 / z;
    nxGo(z < 1.08 ? nxIV(ut.view) : [n.tx - wv / 2, n.ty - hv / 2 + (slim ? 0 : hv * .02), wv, hv], 460); NXusr = 0;
  } catch (e) {}
  nxCvHl(id); typeof nxCvWake === "function" && nxCvWake(1200);
}
// how much room the neighbours leave around a bubble (the physics of the map asks): the open one keeps a clearing for what comes out of it
function nxUiPkK(a, hv) { return a === nxUiPh().pk ? nxUiPh().pkk || 2.2 : a === hv ? 1.25 : 1; }
// the name of the bubble that is open lightly goes under it: what comes out of it fans over its top and its sides, and a name
// that was up there ended under the first of them (seen with a wallet under observation, small, with its name above). A name
// inside the bubble stays inside, and one with no room under it (the foot of the map) stays where it was
function nxUiPkAt(n, s) {
  const p = nxUiPk();
  if (!p || p.id !== n.id || s === "c" || s === "b") return s;
  const S = NXCV, h = n.cl && n.cl.h || 0;
  return S.oy + n.dy * S.k + n.r * n.s * S.k + 3 + h > S.H - 2 ? s : "b";
}
// painted over the bubbles, in the frame of the map (x, y, radii in px). Returns 1 while something is still moving
function nxUiPkDraw(c, t, k, ox, oy, d) {
  const p = nxUiPk();
  if (!p) { if (nxUiPh().pk && !NXUI.pk) nxUiPh().pk = null; return 0; }
  const n = je[p.id];
  if (n.dx == null || n.o < .05) return 0;
  const w = n.k === "w", sk = n.s * k, R = Math.max(NXCVR.min, n.r * sk * (w ? 1 : .8) * (n.ch || 1)), x = ox + n.dx * k, y = oy + n.dy * k;
  const S = p.s || (p.s = nxUiPkSats(n)), m = S.L.length + (S.more ? 1 : 0);
  if (!m) return 0;
  const slim = (NXCV.gw || 631) < 520, rs = Math.max(slim ? 9 : 10.5, Math.min(slim ? 16 : 23, R * .42)), step = m > 1 ? NXUIK.arc / (m - 1) : 0;
  const orbit = Math.max(R + rs + Math.max(10, R * .32), m > 1 ? (2 * rs + (slim ? 5 : 8)) / (2 * Math.sin(Math.min(1.5, step / 2))) : 0), kk = (orbit + rs + (slim ? 18 : 30)) / R;
  if (Math.abs(kk - (nxUiPh().pkk || 0)) > .04 * kk) { nxUiPh().pkk = kk; nxUiPh().on = 1; }
  const el = t - p.at, f = slim ? 9 : 10.5, hc = "rgba(3,5,16,.86)";
  let busy = 0;
  // a soft clearing behind what comes out
  const q0 = j ? 1 : Math.max(0, Math.min(1, el / (NXUIK.ms + 120))), e0 = 1 - Math.pow(1 - q0, 3);
  if (e0 < 1) busy = 1;
  const g = c.createRadialGradient(x, y, R * .9, x, y, orbit + rs + 10);
  g.addColorStop(0, "rgba(143,163,255,0)"); g.addColorStop(.55, `rgba(143,163,255,${(.09 * e0).toFixed(3)})`); g.addColorStop(1, "rgba(143,163,255,0)");
  c.globalAlpha = 1; c.fillStyle = g; c.beginPath(); c.arc(x, y, orbit + rs + 10, 0, 6.2832); c.fill();
  c.lineCap = "round";
  for (let i = 0; i < m; i++) {
    const a = m > 1 ? -1.5708 - NXUIK.arc / 2 + i * step : -1.5708, q = j ? 1 : Math.max(0, Math.min(1, (el - i * 34) / NXUIK.ms)), e = 1 - Math.pow(1 - q, 3);
    if (q < 1) busy = 1;
    if (e <= .01) continue;
    const ca = Math.cos(a), sa = Math.sin(a), sx = x + ca * orbit * e, sy = y + sa * orbit * e, s = S.L[i], al = Math.min(1, e * 1.3);
    // the link: gold and solid = holds now, blue and dashed = only traded (the same words as the rest of the map)
    const hold = s ? s.hold : 0;
    c.globalAlpha = al * (hold ? .8 : .6); c.strokeStyle = hold ? "rgba(255,214,166,.95)" : "rgba(143,163,255,.85)"; c.lineWidth = hold ? 1.5 : 1.1;
    hold || !s ? c.setLineDash(s ? [] : [2, 4]) : c.setLineDash([3, 4]);
    c.beginPath(); c.moveTo(x + ca * (R + 1.5), y + sa * (R + 1.5)); c.lineTo(sx - ca * (rs + 1), sy - sa * (rs + 1)); c.stroke(); c.setLineDash([]);
    c.globalAlpha = al;
    if (!s) {
      // the ones that did not fit: how many
      c.fillStyle = "rgba(11,17,48,.96)"; c.beginPath(); c.arc(sx, sy, rs, 0, 6.2832); c.fill();
      c.lineWidth = 1; c.strokeStyle = "rgba(143,163,255,.55)"; c.stroke();
      nxCvSay(c, "+" + S.more, 1, 500, rs * .78, .02, "#dfe6ff", "", 0, sx, sy + rs * .05, .5, al, q >= 1);
      continue;
    }
    const o = s.m.cv || nxCvInfo(s.m), tok = s.m.k === "t", lg = tok && typeof nxLkPic === "function" ? nxLkPic(s.m) : null;
    if (lg) { const s2 = nxLkSpr(lg, rs * d), z2 = rs * s2.f; c.drawImage(s2.cv, sx - z2, sy - z2, 2 * z2, 2 * z2); }
    else { const sp = nxCvSpr(o.fill, rs * d), sz = rs * sp.f; c.drawImage(sp.cv, sx - sz, sy - sz, 2 * sz, 2 * sz); }
    if (tok) {
      c.lineWidth = 1.1; c.strokeStyle = o.st.ring; c.beginPath(); c.arc(sx, sy, rs, 0, 6.2832); c.stroke();
      lg || nxCvSay(c, nxLgIni(s.o), 1, 500, rs * .8, .02, "#cfe0ff", "", 0, sx, sy + rs * .04, .5, al * .95, q >= 1);
    } else nxCvSay(c, s.o.off ? "·" : String(s.o.rank), 1, 500, rs * (s.o.rank > 99 ? .66 : .84), 0, "#fff", "rgba(3,5,16,.5)", rs * .1, sx, sy + rs * .05, .5, al, q >= 1);
    // its name, on the far side of it
    const side = ca < -.25 ? 1 : ca > .25 ? 0 : .5, lx = sx + (side === .5 ? 0 : (side ? -1 : 1) * (rs + 4)), ly = side === .5 ? sy - rs - f * .55 : sy + f * .34;
    nxCvSay(c, tok ? String(s.o.sym) : s.o.a, tok ? 1 : 2, tok ? 500 : 400, tok ? f : f * .86, tok ? .04 : .02, hold ? "#ffe2bf" : "#dfe6ff", hc, 3, lx, ly, side, al * e, q >= 1);
  }
  c.globalAlpha = 1; c.lineCap = "butt";
  return busy;
}
// what came out of the bubble, in words, for the card at the side
function nxUiPkSay(n) {
  const T = nxUiT, S = nxUiPkSats(n), w = n.k === "w", W = w ? null : nxUiTokW(n.d);
  if (!S.n) return w ? T("None of its tokens is on the site right now.", "Nenhum token dela está no site agora.") : T("No wallet of the map traded it.", "Nenhuma carteira do mapa negociou ele.");
  return w ? T(`On the map: ${S.n} ${S.n === 1 ? "token" : "tokens"} of the site`, `No mapa: ${S.n} ${S.n === 1 ? "token" : "tokens"} do site`) + (S.held ? T(`, it still holds ${S.held}.`, `, ainda segura ${S.held}.`) : T(", it holds none of them now.", ", não segura nenhum agora."))
    : (W.o && !W.m ? T(`On the map: ${W.o} ${W.o === 1 ? "wallet" : "wallets"} under observation traded it`, `No mapa: ${W.o} ${W.o === 1 ? "carteira em observação negociou" : "carteiras em observação negociaram"} ele`)
      : W.o ? T(`On the map: ${W.m} ${W.m === 1 ? "wallet" : "wallets"} of the map and ${W.o} under observation traded it`, `No mapa: ${W.m} ${W.m === 1 ? "carteira" : "carteiras"} do mapa e ${W.o} em observação negociaram ele`)
      : T(`On the map: ${S.n} ${S.n === 1 ? "wallet" : "wallets"} of the map traded it`, `No mapa: ${S.n} ${S.n === 1 ? "carteira do mapa negociou" : "carteiras do mapa negociaram"} ele`)) + (S.held ? T(`, ${S.held} still ${S.held === 1 ? "holds" : "hold"}.`, `, ${S.held} ainda ${S.held === 1 ? "segura" : "seguram"}.`) : ".");
}
// the switch MAP OF LINKS | PROFIT sits over the corner of the wallet's map: no name of the map is painted under it
function nxUiOver() { return NXUI.on && ut.view === "wallet" ? X("#nxuitb .nxui-seg") : null; }
// a tap on a bubble of an overview: the first opens it lightly and picks it; the second (or OPEN) goes to its page
function nxUiTap2(id) {
  const n = je[id], v = ut.view;
  if (!NXUI.on || !n || !dt(v) || nxUiMode() !== "map" || typeof nxRjOn === "function" && nxRjOn()) return false;
  if (v === "wallets" ? n.k !== "w" : n.k !== "t") return false;
  const p = nxUiPk();
  if (p && p.id === id) return false;
  v === "wallets" ? (NXUI.sel = id, ut.sel = id) : NXUI.tsel = id;
  n.k === "t" && (typeof nxThLoad === "function" && nxThLoad(), typeof nxTyLoad === "function" && nxTyLoad(n.d));
  nxUiPeek(id);
  X("#side").innerHTML = q();
  document.querySelectorAll(".nxui-t tr.sel").forEach(r => r.classList.remove("sel"));
  const row = document.querySelector(`.nxui-t tr[data-hl="${id}"]`); row && row.classList.add("sel");
  i("metal");
  return true;
}
// the token that was picked on the map of the tokens: what it is, the three answers, and the way in
function nxUiTSel() {
  const L = typeof nxV3MapList === "function" ? nxV3MapList() : nxV3RadarList(100), t = NXUI.tsel && se[NXUI.tsel];
  return t && L.includes(t) ? t : L[0] || null;
}
function nxUiTSide() {
  const T = nxUiT, t = nxUiTSel();
  if (!t) return `<div class="nxui-sel"><div class="hd">${T("NO TOKEN", "NENHUM TOKEN")}</div><p class="nt">${nxUiTAny() ? T("No token of the list passes these filters right now. Take one filter off.", "Nenhum token da lista passa nesses filtros agora. Tire um filtro.") : T("No token on the list right now.", "Nenhum token na lista agora.")}</p></div>`;
  const rank = nxV3Rank(t), q = typeof nxMarket === "object" && nxMarket.quotes[nxMarketKey(t)] || {}, c = Number.isFinite(q.change24h) ? q.change24h : t.chg24, v = nxV3Value(t), w = typeof nxUiTokWhat === "function" ? nxUiTokWhat(t) : null, on = nxUiWatchOn(t), open = nxUiPk() && NXUI.pk.id === t.id, W = nxUiTokW(t);
  return `<div class="nxui-sel nxui-ts" data-noi18n>
    <div class="hd">${T("SELECTED", "ESCOLHIDO")}${rank ? " · #" + rank : ""}</div>
    <div class="top"><span class="lg">${typeof nxLgImg === "function" ? nxLgImg(t) : ""}</span>
      <div class="id"><strong>${_(t.sym)}</strong><small>${_(nxNet(t.chain).n)} · ${nxV3Age(t.born)} ${T("old", "de vida")}</small></div>
      <div class="vl">${v > 0 ? `<b>${nxV3Usd(v)}</b>` : ""}${Number.isFinite(c) ? `<i class="${c >= 0 ? "up" : "dn"}">${nxPxPct(c)} 24h</i>` : ""}</div></div>
    <div class="ch">${nxUiTokChipsL(t).map(([x, k]) => `<button type="button" class="c ${x[0]}" data-ui="topen" data-id="${t.id}" data-v="${k}">${x[1].replace(/\[([^\]]*)\]/g, "$1").replace(/\{[^}]*\}/g, "")}</button>`).join("")}</div>
    ${w && w.line ? `<p class="wt">${w.line}</p>` : ""}
    <div class="dt">${typeof nxV3FoundRows === "function" ? nxV3FoundRows(t) : ""}${st(T("LIQUIDITY", "LIQUIDEZ"), nxV3Usd(t.liq || null))}${W.o && !W.m ? st(T("UNDER OBSERVATION IN IT", "EM OBSERVAÇÃO NELE"), W.o) : st(T("TOP WALLETS IN IT", "CARTEIRAS DO MAPA NELE"), (W.m || "—") + (W.o ? " · +" + W.o + " OBS" : ""))}</div>
    <p class="nt">${open ? `<b class="pk">${nxUiPkSay(je[t.id])}</b> ` + T("Tap the bubble again, or OPEN, to see its whole map.", "Toque na bolha de novo, ou em ABRIR, para ver o mapa inteiro dele.") : T("Tap a bubble: the map opens lightly around it.", "Toque numa bolha: o mapa se abre de leve em volta dela.")} ${T("Observation only, not a signal to buy.", "Só observação, não é sinal de compra.")}</p>
    <div class="ac"><button type="button" class="nxui-b" data-ui="twatch2" data-id="${t.id}" aria-pressed="${on}">${on ? T("ALERT ON ✓", "ALERTA LIGADO ✓") : T("ALERT ME", "ME AVISE")}</button><button type="button" class="nxui-g" data-open="t:${t.id}" data-nav>${T("OPEN ›", "ABRIR ›")}</button></div>
  </div>`;
}
// the filters of the tokens act on the map too (it is the first thing on the page now)
function nxUiTMap(L) { return NXUI.on && nxUiTAny() && !(typeof nxRjOn === "function" && nxRjOn()) ? nxUiNewSort(L.filter(nxUiTOk)) : L; }
// with a filter on, the number on a bubble is still its real place on the list, and the big sizes are for the ones that are really on it
function nxUiTPk(e, i, top) { return NXUI.on && ut.view === "tokens" && nxUiTAny() ? (r => r && r <= 10 ? r : 0)(nxV3Rank(e.d)) : i < 10 && i < top ? i + 1 : 0; }
function nxUiTTop(N, n) { return NXUI.on && nxUiTAny() ? N.filter(e => nxV3Rank(e.d) > 0).length : n; }
function nxUiGameClick(k, v, b, e) {
  if (k === "opts") { nxUiOpt(); return true; }
  if (k === "nt") { const re = () => { NXUI.pop = null; nxUiPop("alert", X("#nxuia")); }; if (v === "1") nxUiNtAsk(() => { nxUiNtSeed(); re(); }); else { nxUiLS("nx_nt", "0"); re(); } return true; }
  if (k === "opt") { nxUiOptSet(b.dataset.k); return true; }
  if (k === "topen") { const id = b.dataset.id; if (se[id]) { P("t", id); setTimeout(() => typeof nxUiTokGo === "function" && nxUiTokGo(v), 520); } return true; }
  if (k === "twatch2") { const t = se[b.dataset.id]; t && (nxUiWatch(t), X("#side").innerHTML = q()); return true; }
  return false;
}
function nxUiGameBoot() {
  nxUiLS("nx_tv") === "1" && nxUiHtml.classList.add("nxui-tv");
  addEventListener("nx-wallet", () => setTimeout(nxUiOptPaint, 0));
  // the options of the menu: a touch outside closes them, Escape too, and the arrows change the row that has the focus
  document.addEventListener("click", e => { const el = X("#nxuiop"); el && el.classList.contains("on") && !e.target.closest("#nxuiop,#nxuiob") && nxUiOpt(false); });
  addEventListener("keydown", e => {
    const el = X("#nxuiop"), a = document.activeElement;
    if (e.key === "Escape" && el && el.classList.contains("on")) { nxUiOpt(false); X("#nxuiob").focus({preventScroll: !0}); e.preventDefault(); e.stopImmediatePropagation(); return; }
    if ((e.key === "ArrowLeft" || e.key === "ArrowRight") && a && a.matches && a.matches(".nxui-op .o")) { nxUiOptSet(a.dataset.k); e.preventDefault(); e.stopImmediatePropagation(); }
  }, true);
  document.addEventListener("mouseover", e => { const o = e.target.closest && e.target.closest(".nxui-op .o"); o && !o.contains(e.relatedTarget) && i("tick"); });
  addEventListener("pointermove", e => { NXUI.mx = e.clientX; NXUI.my = e.clientY; const q = NXUI.pq; q && Math.abs(e.clientX - q[0]) + Math.abs(e.clientY - q[1]) > 8 && (NXUI.pq = null); }, {passive: true});
  addEventListener("pointerdown", e => { NXUI.mx = e.clientX; NXUI.my = e.clientY; }, {passive: true, capture: true});
  // a tap on the empty map closes what was open lightly; so does Escape
  const g = X("#g");
  g && g.addEventListener("click", e => { if (!NXUI.pk || e.target.closest(".node") || typeof NXmoved !== "undefined" && NXmoved) return; nxUiPeek(null); X("#side").innerHTML = q(); });
  addEventListener("keydown", e => { if (e.key !== "Escape" || !nxUiPk() || NXUI.pop || typeof nxOvl === "function" && nxOvl()) return; nxUiPeek(null); X("#side").innerHTML = q(); e.preventDefault(); e.stopImmediatePropagation(); }, true);
}

// ---- THE SOUND, IN THREE SWITCHES (the owner: "Efeitos sonoros ligados de fábrica. Mandy e música desligado com a opção da pessoa [ligar]").
// The effects are on from the start; the music and Mandy's voice are off until the person turns them on; each choice is kept (nx_sfx, nx_mus, nx_voz).
// The site has one master (we.on): it is on while any of the three is on, and the effects ask their own switch too (nxUiSfx, inside i()).
const NXUIS = {sfx: 1, mus: 0, voz: 0, was: null, files: false, lock: 0};
function nxUiSfx() { try { return !NXUI.on || !!NXUIS.sfx; } catch (e) { return true; } }     // (asked by i(), which may run before this file does)
function nxUiSndAny() { return !!(NXUIS.sfx || NXUIS.mus || NXUIS.voz); }
function nxUiSoundOn() { return nxUiSndAny() && !!we.on; }
// inside the MANDY FILES the band of the films plays as it always did (its own MUSIC button turns it off), unless the person said no music in the options
function nxUiSndInFiles() { return NXUIS.files && nxUiSndAny() && nxUiLS("nx_mus") !== "0"; }
function nxUiSndApply() {
  const any = nxUiSndAny();
  NXUIS.lock = 1;
  xe.on = !!NXUIS.mus || nxUiSndInFiles();
  const mus = X("#mus"); mus && (mus.querySelector(".lbl").textContent = "MUSIC : " + (xe.on ? "ON" : "OFF"), mus.setAttribute("aria-pressed", xe.on));
  o(any);
  try { xe.on && we.on ? Tt || d() : u(); } catch (e) {}
  try { y(!!NXUIS.voz, !0); } catch (e) {}
  NXUIS.lock = 0;
  nxUiSndPaint();
}
function nxUiSndWake() { try { n(); we.ctx && /^(suspended|interrupted)$/.test(we.ctx.state) && we.ctx.resume(); } catch (e) {} }
function nxUiSndSet(k, on) {
  nxUiSndWake();
  NXUIS[k] = on ? 1 : 0; nxUiLS("nx_" + k, on ? "1" : "0");
  if (k === "voz" && on && typeof nxWake === "function") nxWake();
  nxUiSndApply();
  NXUIS.sfx && i(on ? "metal" : "tick");
}
// the button of the top bar (and the M key): everything quiet, or back to what it was
function nxUiMute() {
  nxUiSndWake();
  if (nxUiSndAny()) { NXUIS.was = {sfx: NXUIS.sfx, mus: NXUIS.mus, voz: NXUIS.voz}; NXUIS.sfx = NXUIS.mus = NXUIS.voz = 0; }
  else { const w = NXUIS.was || {sfx: 1, mus: 0, voz: 0}; NXUIS.sfx = w.sfx; NXUIS.mus = w.mus; NXUIS.voz = w.voz; }
  for (const k of ["sfx", "mus", "voz"]) nxUiLS("nx_" + k, NXUIS[k] ? "1" : "0");
  nxUiSndApply();
  NXUIS.sfx && i("metal");
}
// her voice switched somewhere else (the terminal, her panel): the option follows
function nxUiVozSeen() {
  try { if (!NXUI.on || NXUIS.lock) return; } catch (e) { return; }
  const v = Oe.voice ? 1 : 0;
  if (v === NXUIS.voz) return;
  NXUIS.voz = v; nxUiLS("nx_voz", v ? "1" : "0");
  v && !we.on && setTimeout(nxUiSndApply, 0);
  nxUiSndPaint();
}
function nxUiSndPaint() {
  const any = nxUiSndAny(), T = nxUiT;
  nxUiHtml.classList.toggle("nxui-son", any); nxUiHtml.classList.toggle("nxui-mus", !!NXUIS.mus);
  document.querySelectorAll("[data-ui=snd]").forEach(b => {
    b.setAttribute("aria-pressed", any);
    const s = b.querySelector("span");
    s && (s.textContent = any ? T("Sound on", "Som ligado") : b.dataset.long ? T("Sound off · tap to turn on", "Som desligado · toque para ligar") : T("Sound off", "Som desligado"));
  });
  nxUiOptPaint();
}
function nxUiSndBoot() {
  const files = /^\/mandyfiles/i.test(location.pathname);
  for (const k of ["sfx", "mus", "voz"]) { const v = nxUiLS("nx_" + k); v === "1" ? NXUIS[k] = 1 : v === "0" && (NXUIS[k] = 0); }
  NXUIS.files = files || nxUiHtml.classList.contains("nxmf-on");
  nxUiSndApply();
  // the first touch opens the sound of the browser (no browser gives sound before it)
  const go = () => { removeEventListener("pointerdown", go, !0); removeEventListener("keydown", go, !0); if (!nxUiSndAny()) return; nxUiSndWake(); try { xe.on && we.on && !Tt && d(); } catch (e) {} };
  addEventListener("pointerdown", go, !0); addEventListener("keydown", go, !0);
  // the music button of before (the radio, the MANDY FILES) still works: the option follows a real click on it
  const mus = X("#mus"); mus && mus.addEventListener("click", () => { if (NXUIS.files) return; NXUIS.mus = xe.on ? 1 : 0; nxUiLS("nx_mus", xe.on ? "1" : "0"); xe.on && !we.on && o(!0); nxUiSndPaint(); });
  // the way into the MANDY FILES and out of it
  document.addEventListener("click", e => { if (e.target.closest && e.target.closest("[data-mf]") && !NXUIS.files) { NXUIS.files = true; nxUiSndInFiles() && !xe.on && (NXUIS.lock = 1, xe.on = true, NXUIS.lock = 0); } }, true);
  new MutationObserver(() => { const f = nxUiHtml.classList.contains("nxmf-on") || nxUiHtml.classList.contains("nxmi-on"); if (f !== NXUIS.filesOn) { NXUIS.filesOn = f; NXUIS.files = f; nxUiSndApply(); } }).observe(nxUiHtml, {attributes: !0, attributeFilter: ["class"]});
}

// ---- THE MENU LOOKS LIKE THE MENU OF A VIDEO GAME AGAIN (the owner: "O menu volta a ideia de parecer um menu de vídeo game"), with its OPTIONS:
// the three switches of the sound, the language, the graphics and the live screens at the side. On the phone the options live in the sheet of MORE.
function nxUiOptRows() {
  const T = nxUiT, on = T("ON", "LIGADO"), off = T("OFF", "DESLIGADO"), tv = nxUiHtml.classList.contains("nxui-tv");
  const gfx = (Ie.auto ? "AUTO · " : "") + ("lite" === Ie.tier ? T("LIGHT", "LEVE") : T("HIGH", "ALTO")), wa = self.nxWallet && self.nxWallet.address || "";
  const row = (k, name, val, lit, cls) => `<button type="button" class="o${lit ? " on" : ""}${cls ? " " + cls : ""}" data-ui="opt" data-k="${k}" data-nav aria-pressed="${!!lit}"><span>${name}</span><b><i aria-hidden="true">◂</i><em>${val}</em><i aria-hidden="true">▸</i></b></button>`;
  return row("sfx", T("SOUND EFFECTS", "EFEITOS SONOROS"), NXUIS.sfx ? on : off, NXUIS.sfx)
    + row("mus", T("MUSIC", "MÚSICA"), NXUIS.mus ? on : off, NXUIS.mus)
    + row("voz", T("MANDY'S VOICE", "VOZ DA MANDY"), NXUIS.voz ? on : off, NXUIS.voz)
    + row("lang", T("LANGUAGE", "IDIOMA"), NXI.lang === "pt" ? "PORTUGUÊS" : "ENGLISH", 1, "k")
    + `<button type="button" class="o k al${NXUI.watch.length ? " on" : ""}" data-ui="alerts" data-nav><span>${T("ALERTS", "ALERTAS")}</span><b><em>${NXUI.watch.length ? T(`${NXUI.watch.length} WATCHED`, `${NXUI.watch.length} VIGIADOS`) : T("NONE YET", "NENHUM AINDA")}</em><i aria-hidden="true">▸</i></b></button>`
    + row("wal", T("WALLET", "CARTEIRA"), wa ? (document.querySelector("[data-nx-rainbow][data-premium]") ? "PREMIUM · " : "") + wa.slice(0, 6) + "…" + wa.slice(-4) : T("CONNECT", "CONECTAR"), !!wa, "k wl")
    + row("gfx", T("GRAPHICS", "GRÁFICOS"), gfx, 1, "k")
    + row("tv", T("LIVE SCREENS", "TELAS AO VIVO"), tv ? on : off, tv, "tv");
}
function nxUiOptHtml() {
  const T = nxUiT;
  return `<h4>${T("OPTIONS", "OPÇÕES")}</h4><div class="rows">${nxUiOptRows()}</div>
    <p class="ft">${T("Sound effects are on from the start. Music and Mandy's voice stay off until you turn them on.", "Os efeitos sonoros já vêm ligados. A música e a voz da Mandy ficam desligadas até você ligar.")}</p>`;
}
function nxUiOptPaint() {
  for (const id of ["nxuiop", "nxuiop2"]) { const el = document.getElementById(id); if (!el) continue; const h = nxUiOptHtml(); if (el._h !== h) { const f = el.contains(document.activeElement) ? document.activeElement.dataset.k : ""; el._h = h; el.innerHTML = h; f && el.querySelector(`[data-k="${f}"]`) && el.querySelector(`[data-k="${f}"]`).focus({preventScroll: !0}); } }
}
function nxUiOpt(open) {
  const el = X("#nxuiop"), b = X("#nxuiob");
  if (!el || !b) return;
  open = open === undefined ? !el.classList.contains("on") : !!open;
  el.classList.toggle("on", open); b.setAttribute("aria-expanded", open); b.classList.toggle("op", open);
  if (!open) return;
  nxUiOptPaint();
  const r = b.getBoundingClientRect();
  el.style.left = r.right + 14 + "px"; el.style.top = Math.max(12, Math.min(innerHeight - el.offsetHeight - 12, r.top - 12)) + "px";
  NXUIS.sfx && i("swoosh");
}
function nxUiOptSet(k) {
  if (k === "sfx" || k === "mus" || k === "voz") return void nxUiSndSet(k, !NXUIS[k]);
  if (k === "lang") return void nxSet(NXI.lang === "en" ? "pt" : "en");
  if (k === "wal") { nxUiOpt(false); typeof NXAP === "object" && NXAP.open && nxApMenu(false); const ic = X("[data-nx-rainbow]"); return void (typeof self.nxWalletConnect === "function" ? self.nxWalletConnect() : ic && ic.click()); }
  if (k === "gfx") { const f = X("#fxb"); f && f.click(); NXUIS.sfx && i("metal"); return void setTimeout(nxUiOptPaint, 60); }
  if (k === "tv") { const on = !nxUiHtml.classList.contains("nxui-tv"); nxUiHtml.classList.toggle("nxui-tv", on); nxUiLS("nx_tv", on ? "1" : "0"); NXUIS.sfx && i("metal"); nxUiOptPaint(); }
}
// the menu: 06 OPTIONS and the phase of the project under the name. (The line of keys under the menu, "↑ ↓ SELECT · ENTER OPEN · M MUTE", and the choosing of
// the menu with the arrow keys left at the owner's word, 02/01/2027: "Tire isso de selecionar menu com teclas".)
function nxUiKeysOff() { return !!NXUI.on; }          // the arrow keys do not walk the menu in the new design (they scroll, as on any page)
function nxUiMenu2() {
  const T = nxUiT, ul = X("#menu"), ph = T("PHASE 1", "FASE 1");
  if (!ul) return;
  let b = X("#nxuiob");
  if (!b) {
    const li = document.createElement("li"); li.className = "nxui-opl";
    li.innerHTML = '<button class="mi" id="nxuiob" type="button" data-nav data-ui="opts" data-noi18n aria-haspopup="dialog" aria-expanded="false"></button>';
    ul.appendChild(li); b = li.firstChild;
    const pop = document.createElement("div"); pop.id = "nxuiop"; pop.className = "nxui-op"; pop.setAttribute("role", "dialog"); pop.setAttribute("data-noi18n", ""); document.body.appendChild(pop);
    const hud = X("#hud"); if (hud) { const p2 = document.createElement("div"); p2.id = "nxuiop2"; p2.className = "nxui-op in"; p2.setAttribute("data-noi18n", ""); hud.appendChild(p2); }
    const lp = X(".logo p"); if (lp) { const s = document.createElement("span"); s.id = "nxuipb"; s.className = "nxui-ph"; s.setAttribute("data-noi18n", ""); lp.after(s); }
  }
  ul.appendChild(b.parentNode);
  b.innerHTML = `<span class="bul"></span><span class="no">0${ul.querySelectorAll(".mi").length}</span>${T("OPTIONS", "OPÇÕES")}`;
  const pb = X("#nxuipb"); pb && (pb.textContent = ph);
  const ft = X("#nxuiph"); ft && (ft.textContent = "NEXORA · " + ph);
  nxUiOptPaint();
}

// ---- ALERTS THAT REACH THE PERSON (the owner: "Ao ligar o alerta ligue a notificação para a pessoa receber notificação do site, e coloque uma observação
// dizendo que em breve terá também alertas no Telegram com base nas wallets que a pessoa segue"). A notification of the browser: it works while the site is
// open, also in a tab in the background (there the page reads the activity once a minute for it). Nothing is sent anywhere: the list lives in this browser.
// What is told: a wallet the person watches traded a token of the site; a wallet of the map traded a token the person watches; a token the person watches
// left the list, was rejected, or came back. Only what happens from now on (never old news), and never a token outside the filter.
const NXUIN = {seen: null, st: null, busy: 0, at: 0};
function nxUiNtCan() { return typeof Notification === "function"; }
function nxUiNtState() { return !nxUiNtCan() ? "none" : nxUiLS("nx_nt") === "0" ? "off" : Notification.permission; }
function nxUiNtAsk(after) {
  let done = 0; const end = p => { if (done++) return; after && after(p); };
  if (!nxUiNtCan()) return end("none");
  nxUiLS("nx_nt", "1");
  if (Notification.permission !== "default") return end(Notification.permission);
  try { const r = Notification.requestPermission(end); r && r.then && r.then(end, () => end("none")); } catch (e) { end("none"); }
}
// the row at the top of the alerts: are the notifications on, and the way to turn them on or off
function nxUiNtRow() {
  const T = nxUiT, s = nxUiNtState();
  const say = s === "granted" ? T("Notifications are on: you are told when something you watch moves, while the site is open in a tab.", "As notificações estão ligadas: você é avisado quando algo que você vigia se mexe, com o site aberto numa aba.")
    : s === "denied" ? T("Notifications are blocked for this site in the browser. Allow them in the settings of the browser to be told.", "As notificações deste site estão bloqueadas no navegador. Libere nas configurações do navegador para ser avisado.")
    : s === "none" ? T("This browser gives no notifications to a site in a tab (on the iPhone, add the site to the Home Screen first). The alerts stay on this page.", "Este navegador não dá notificações a um site numa aba (no iPhone, ponha o site na Tela de Início antes). Os alertas ficam nesta página.")
    : T("Notifications are off. Turn them on to be told when something you watch moves.", "As notificações estão desligadas. Ligue para ser avisado quando algo que você vigia se mexer.");
  const b = s === "granted" ? `<button type="button" class="nxui-b" data-ui="nt" data-v="0">${T("TURN OFF", "DESLIGAR")}</button>` : s === "off" || s === "default" ? `<button type="button" class="nxui-g" data-ui="nt" data-v="1">${T("TURN ON", "LIGAR")}</button>` : "";
  return `<div class="nt ${s === "granted" ? "on" : ""}"><p>${say}</p>${b}</div>`;
}
function nxUiNtKey(e) { return (e.tx || e.at) + ":" + e.side + ":" + String(e.token).slice(2, 10); }
function nxUiNtTokState(t) { const r = nxV3Rej(t); return r ? r.k : nxV3Rank(t) ? "list" : nxV3Unseen(t) ? "" : "off"; }
// what is there now is old news: only what comes after this is told
function nxUiNtSeed(data) {
  const d = data || nxV3Act.data;
  NXUIN.seen = NXUIN.seen || new Set(); NXUIN.st = NXUIN.st || {};
  d && (d.events || []).forEach(e => NXUIN.seen.add(nxUiNtKey(e)));
  for (const a of NXUI.watch) { const t = te.find(t => nxLow(String(t.full)) === a); t && NXUIN.st[a] === undefined && (NXUIN.st[a] = nxUiNtTokState(t)); }
}
function nxUiNtShow(title, body, k, id) {
  const vis = !document.hidden && document.hasFocus();
  vis && typeof nxToast === "function" && nxToast(title.toUpperCase());
  vis && NXUIS.sfx && i("chime");
  if (nxUiNtState() !== "granted") return;
  try {
    const n = new Notification(title, {body, tag: "nx" + k + id, icon: "/og.jpg", lang: NXI.lang === "pt" ? "pt-BR" : "en"});
    n.onclick = () => { try { window.focus(); } catch (e) {} nxUiLeave(); (k === "w" ? ae[id] : se[id]) && P(k, id); n.close(); };
  } catch (e) {}
}
function nxUiNtCheck(data) {
  if (!NXUI.watch.length) return;
  if (!NXUIN.seen) return void nxUiNtSeed(data);
  const T = nxUiT, d = data || nxV3Act.data, W = NXUI.watch, by = Object.fromEntries(ee.map(w => [nxLow(String(w.full)), w])), tk = Object.fromEntries(te.map(t => [nxLow(String(t.full)), t]));
  let sent = 0;
  for (const e of d ? d.events || [] : []) {
    const key = nxUiNtKey(e);
    if (NXUIN.seen.has(key)) continue;
    NXUIN.seen.add(key);
    const w = by[String(e.wallet).toLowerCase()], t = tk[String(e.token).toLowerCase()];
    if (!w || !t || nxV3Rej(t) || !(W.includes(String(e.wallet).toLowerCase()) || W.includes(String(e.token).toLowerCase())) || sent >= 3) continue;
    const who = w.off || !w.rank ? w.a : T(`Wallet #${w.rank}`, `Carteira nº ${w.rank}`), buy = e.side === "buy";
    nxUiNtShow(`${who} ${buy ? T("bought", "comprou") : T("sold", "vendeu")} ${t.sym}` + (e.usd ? " · " + nxV3Usd(e.usd) : ""), `${w.a} · ${nxV3Ago(e.at)}. ${T("What it did, not a signal to buy.", "O que ela fez, não é sinal de compra.")}`, W.includes(String(e.token).toLowerCase()) ? "t" : "w", W.includes(String(e.token).toLowerCase()) ? t.id : w.id);
    sent++;
  }
  // a token the person watches changed its place: it left the list, was rejected, or came back
  for (const a of W) {
    const t = tk[a];
    if (!t) continue;
    const now = nxUiNtTokState(t), was = NXUIN.st[a];
    if (now === "" || now === was) continue;                       // (no live list yet: nothing is said)
    NXUIN.st[a] = now;
    if (was === undefined || was === "") continue;
    const r = nxV3Rej(t), why = r && r.why && r.why.length ? nxV3WhyText(r.why, t, 1) : "";
    nxUiNtShow(now === "list" ? T(`${t.sym} is back on the list`, `${t.sym} voltou para a lista`) : now === "perm" ? T(`${t.sym} was rejected`, `${t.sym} foi rejeitado`) : now === "obs" ? T(`${t.sym} is under observation`, `${t.sym} está em observação`) : T(`${t.sym} left the list`, `${t.sym} saiu da lista`),
      (why ? nxV3Up(why) + ". " : "") + T("Open it to read why.", "Abra para ler o motivo."), "t", t.id);
  }
}
// every 20 s with the page in front (the page already has the fresh activity); once a minute in the background, reading it for the alerts only
function nxUiNtTick() {
  if (!NXUI.watch.length) return;
  if (!document.hidden) return void nxUiNtCheck();
  if (nxUiNtState() !== "granted" || NXUIN.busy || Date.now() - NXUIN.at < 55000) return;
  NXUIN.busy = 1; NXUIN.at = Date.now();
  fetch("/api/activity").then(r => r.ok ? r.json() : null).then(d => { NXUIN.busy = 0; d && Array.isArray(d.events) && nxUiNtCheck(d); }, () => { NXUIN.busy = 0; });
}

// ---- THE SCORE: THE FIVE QUESTIONS THE ROBOT ASKS, AND NOTHING BEYOND THEM (the owner: "A parte da nota você fala sobre as 5 perguntas que o bot faz
// sem dar detalhes além disso"). No weight, no cut, no part of the score: only the questions.
const NXUIQ = [["Did it make money?", "Ganhou dinheiro?"], ["Is it right often?", "Acerta com frequência?"], ["Does it get in early?", "Entra cedo?"],
  ["Does it keep its losses small?", "Segura as perdas?"], ["Does it leave in profit?", "Sai no lucro?"]];
function nxUiFive(open) {
  const T = nxUiT;
  return `<details class="nxui-5q"${open ? " open" : ""} data-noi18n><summary>${T("THE SCORE · 5 QUESTIONS THE ROBOT ASKS", "A NOTA · 5 PERGUNTAS QUE O ROBÔ FAZ")}</summary>
    <ol>${NXUIQ.map(q => `<li>${T(q[0], q[1])}</li>`).join("")}</ol><p>${T("The answers become the score. The rest stays with NEXORA.", "As respostas viram a nota. O resto fica com a NEXORA.")}</p></details>`;
}

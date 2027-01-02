/*nx-ui*/
// THE NEW DESIGN, step 1 (02/01/2027; the owner, with the concept "Nexora full redesign concept": "aqui está a imagem de como deve ficar").
// "The main problem is not style. It is order": the answer first, gold = the main action, and what is not known is said.
// This file: the bar on top (search, how old the data is, alerts, sound, language, wallet), the first visit, TOP WALLETS with Map | List,
// filters, the wallet that was picked and the short records marked, TOP TOKENS, and the phone with five places at the bottom. Since stage 3 the
// bubble map is the first thing on both pages (redesign_game.js); the list is one tap away.
// Nothing here changes a number, a rule of the filter or what the robots do. The way the score is made stays internal (Fase V): only public facts.
const NXUI = {on: document.documentElement.classList.contains("nxui"), mode: {wallets: "map", tokens: "map"}, f: {net: "", e20: 0, tnet: "", t3: 0, hold: 0, vol: 0, fresh: 0}, sel: null, all: 0,
  watch: [], pop: null, liveOpen: 0, fo: 0, short: 20, fresh: 48 * 3600};
const nxUiT = (en, pt) => nxV3T(en, pt);
function nxUiLS(k, v) { try { if (v === undefined) return localStorage.getItem(k); v === null ? localStorage.removeItem(k) : localStorage.setItem(k, v); } catch (e) {} return null; }
const nxUiHtml = document.documentElement;

// ---- sound: since stage 3 there are three switches (effects, music, her voice), in redesign_game.js

// the networks the site reads, by name, as a sentence says them: "Robinhood Chain, Base, Ink and Solana" (the ones that are not EVM last). pt = the word before each
// name in Portuguese ("a ", "na "); "" = English
function nxUiNetsSay(pt) {
  const L = Object.keys(NXNETS).sort((a, b) => (NXNETS[a].w ? 1 : 0) - (NXNETS[b].w ? 1 : 0)).map(k => pt + NXNETS[k].n);
  return L.length < 2 ? L.join("") : L.slice(0, -1).join(", ") + (pt ? " e " : " and ") + L[L.length - 1];
}

// ---- search: an address, a $TICKER or the number of a wallet. What the site has opens at once; an address it does not have goes to Mandy's scan
function nxUiMatch(q) {
  q = String(q || "").trim();
  const low = q.toLowerCase(), out = [];
  if (!q) return out;
  const addr = /^0x[0-9a-f]{4,40}$/.test(low);
  if (addr) {
    for (const t of te) if (t.full && t.full.toLowerCase().startsWith(low)) out.push(["t", t]);
    for (const w of ee) if (w.full && w.full.toLowerCase().startsWith(low)) out.push(["w", w]);
    return out;
  }
  const num = /^#?(\d{1,3})$/.exec(q);
  if (num) { const w = nxV3In().find(w => w.rank === +num[1]); w && out.push(["w", w]); }
  const sym = low.replace(/^\$/, "");
  if (sym.length >= 2 && /^[\w.·-]+$/.test(sym)) {
    const name = t => String(t.sym || "").toLowerCase().replace(/^\$/, "");
    const hit = te.filter(t => name(t).startsWith(sym)).sort((a, b) => (name(a).split("·")[0] === sym ? 0 : 1) - (name(b).split("·")[0] === sym ? 0 : 1) || (nxV3Rank(a) || 999) - (nxV3Rank(b) || 999));
    for (const t of hit) out.push(["t", t]);
  }
  // an address of Solana: its own letters, capital and small (never lowered), from the start of it
  if (/^[1-9A-HJ-NP-Za-km-z]{5,44}$/.test(q)) {
    for (const t of te) if (t.chain === "solana" && t.full && t.full.startsWith(q) && !out.some(x => x[1] === t)) out.push(["t", t]);
    for (const w of ee) if (w.net === "solana" && w.full && w.full.startsWith(q)) out.push(["w", w]);
  }
  return out;
}
// a whole address, of any network of the site (the ones of Solana are not 0x)
function nxUiFull(q) { return /^0x[0-9a-fA-F]{40}$/.test(q) || !/^0x/i.test(q) && nxAddr(q); }
function nxUiFind(q, box) {
  q = String(q || "").trim();
  const hit = nxUiMatch(q), full = nxUiFull(q);
  const exact = hit.find(x => x[1].full && nxLow(x[1].full) === nxLow(q)) || (!full && hit[0]);
  nxUiPop(null); nxUiDrop(null);
  if (exact) { nxUiLeave(); P(exact[0], exact[1].id); return true; }
  if (full) { nxUiLeave(); Ht.show(q); return true; }
  if (box) { box.classList.remove("bad"); void box.offsetWidth; box.classList.add("bad"); }
  typeof nxToast === "function" && nxToast(nxUiT("PASTE A TOKEN OR WALLET ADDRESS, A $TICKER OR A WALLET NUMBER", "COLE O ENDEREÇO DE UM TOKEN OU CARTEIRA, UM $TICKER OU O NÚMERO DE UMA CARTEIRA"));
  return false;
}
function nxUiDrop(input) {
  let el = X("#nxuio");
  if (!input) { el && (el.hidden = !0); return; }
  const q = input.value.trim(), hit = q.length >= 2 ? nxUiMatch(q).slice(0, 6) : [];
  if (!el) { el = document.createElement("div"); el.id = "nxuio"; el.setAttribute("data-noi18n", ""); document.body.appendChild(el); el.addEventListener("mousedown", e => e.preventDefault());
    el.addEventListener("click", e => { const b = e.target.closest("button[data-k]"); if (!b) return; nxUiDrop(null); nxUiLeave(); P(b.dataset.k, b.dataset.id); }); }
  const full = nxUiFull(q), sol = full && !/^0x/i.test(q);
  if (!hit.length && !full) { el.hidden = !0; return; }
  el.innerHTML = hit.map(([k, d]) => k === "t"
    ? `<button type="button" data-k="t" data-id="${d.id}">${typeof nxLgImg === "function" ? nxLgImg(d, "") : ""}<span>${_(d.sym)}</span><small>${nxNet(d.chain).s}${nxV3Rank(d) ? " · #" + nxV3Rank(d) : nxV3Rej(d) ? " · " + nxUiT("rejected", "rejeitado") : ""}</small></button>`
    : `<button type="button" data-k="w" data-id="${d.id}"><span>${_(d.a)}</span><small>${d.off ? nxUiT("under observation", "em observação") : "#" + d.rank + " · " + d.s.toFixed(1)}</small></button>`).join("")
    + (full && !hit.length ? `<p>${sol ? nxUiT("A Solana address that is not on the site yet. The live scan reads the EVM networks for now: SCAN asks Mandy, who tells you where to look at it.", "Um endereço da Solana que ainda não está no site. A análise ao vivo lê só as redes EVM por enquanto: SCAN pergunta à Mandy, que diz onde olhar.")
      : nxUiT("Not on the site yet. SCAN sends it to Mandy's live scan.", "Ainda não está no site. SCAN manda para a análise ao vivo da Mandy.")}</p>` : "");
  const r = input.closest("form").getBoundingClientRect();
  el.style.left = Math.max(8, r.left) + "px"; el.style.top = r.bottom + 6 + "px"; el.style.width = Math.min(r.width, innerWidth - 16) + "px";
  el.hidden = !1;
}

// ---- how old the data is
function nxUiAges() {
  const top = nxV3Top(), act = nxV3Act.data, now = Date.now() / 1e3, L = [];
  top && L.push([nxUiT("Token list · Robinhood", "Lista de tokens · Robinhood"), top.at]);
  for (const c of typeof NXV3OWN === "object" ? NXV3OWN : []) { const b = nxV3Base(c); b && b.at && L.push([nxUiT("Token list · ", "Lista de tokens · ") + nxNet(c).n, b.at]); }
  act && act.updatedAt && L.push([nxUiT("What the wallets did", "O que as carteiras fizeram"), Date.parse(act.updatedAt) / 1e3]);
  const newest = Math.max(0, ...L.map(x => x[1] || 0));
  return {L, newest, live: !!newest && now - newest < 45 * 60};
}
function nxUiAgePaint() {
  const a = nxUiAges(), m = a.newest ? Math.max(0, Math.round((Date.now() / 1e3 - a.newest) / 60)) : null;
  const ago = m === null ? "" : m < 1 ? nxUiT("just now", "agora") : m < 120 ? nxUiT(`${m} min ago`, `há ${m} min`) : nxUiT(`${Math.round(m / 60)} h ago`, `há ${Math.round(m / 60)} h`);
  const long = a.live ? nxUiT("Live", "Ao vivo") + `<span class="w"> · ${nxUiT("updated", "atualizado")} ${ago}</span>` : a.newest ? nxUiT("Data from ", "Dados de ") + ago : nxUiT("Reading the live lists…", "Lendo as listas ao vivo…");
  const b = X("#nxuil"), c = X("#nxuil2");
  b && (b.classList.toggle("old", !a.live), b.querySelector("span").innerHTML = long);
  c && (c.classList.toggle("old", !a.live), c.querySelector("span").textContent = a.newest ? ago.replace(/^há /, "") : "…");
}
function nxUiAgePop() {
  const a = nxUiAges(), row = (b, v, cls) => `<div class="row"><b>${b}</b><span class="${cls || ""}">${v}</span></div>`;
  return `<h4>${nxUiT("HOW OLD THE DATA IS", "DE QUANDO SÃO OS DADOS")}</h4>` + a.L.map(x => row(x[0], nxV3Mins(x[1]), Date.now() / 1e3 - x[1] < 45 * 60 ? "ok" : "care")).join("")
    + row(nxUiT("Prices", "Preços"), nxUiT("every 10 seconds", "a cada 10 segundos"), "ok")
    + row(nxUiT("Wallet scores", "Notas das carteiras"), nxResearchTime(Date.parse(nxV3.scoresAt) / 1e3))
    + (a.L.length ? "" : `<p>${nxUiT("The live lists did not answer yet. What you see is the last reading kept with the page.", "As listas ao vivo ainda não responderam. O que aparece é a última leitura guardada com a página.")}</p>`)
    + `<p>${nxUiT("The scores of the wallets are a reading of 30 days and do not change by themselves. The lists of tokens and the trades are read all the time.", "As notas das carteiras são uma leitura de 30 dias e não mudam sozinhas. As listas de tokens e as operações são lidas o tempo todo.")}</p>`
    + `<div class="acts"><button type="button" class="nxui-b" data-ui="tv">${nxUiHtml.classList.contains("nxui-tv") ? nxUiT("HIDE THE LIVE SCREENS", "ESCONDER AS TELAS AO VIVO") : nxUiT("SHOW THE LIVE SCREENS", "VER AS TELAS AO VIVO")}</button></div>`;
}

// ---- alerts: the wallets and tokens the person marked with WATCH / ALERT ME, and what changed. Since stage 3 turning one on also asks the browser for
// its notifications (redesign_game.js: nxUiNt…), so the person is told while the site is open in another tab
function nxUiWatchOn(w) { return !!w && NXUI.watch.includes(nxLow(String(w.full))); }
function nxUiWatch(w) {
  const k = nxLow(String(w.full)), at = NXUI.watch.indexOf(k), tok = !w.a, nm = w.a || w.sym;
  at < 0 ? NXUI.watch.push(k) : NXUI.watch.splice(at, 1);
  nxUiLS("nx_watch", JSON.stringify(NXUI.watch.slice(-40)));
  const say = p => typeof nxToast === "function" && nxToast(at < 0 ? nxUiT("WATCHING " + nm, (tok ? "DE OLHO NO " : "DE OLHO NA ") + nm) + " · " + (p === "granted" ? nxUiT("YOU WILL GET A NOTIFICATION", "VOCÊ VAI RECEBER NOTIFICAÇÃO") : p === "denied" ? nxUiT("NOTIFICATIONS ARE BLOCKED IN THIS BROWSER", "AS NOTIFICAÇÕES ESTÃO BLOQUEADAS NESTE NAVEGADOR") : nxUiT("SEE IT IN ALERTS", "VEJA EM ALERTAS")) : nxUiT("STOPPED WATCHING " + nm, (tok ? "PAROU DE VIGIAR O " : "PAROU DE VIGIAR A ") + nm));
  // turning an alert on turns the notifications of the site on (the browser asks the person once)
  at < 0 ? nxUiNtAsk(p => { say(p); nxUiNtSeed(); NXUI.pop === "alert" && (NXUI.pop = null, nxUiPop("alert", X("#nxuia"))); }) : say();
  nxUiAlertPaint();
}
function nxUiEvents() {
  const d = nxV3Act.data, by = Object.fromEntries(ee.map(w => [w.full, w])), tk = Object.fromEntries(te.map(t => [t.full, t]));
  const ev = d ? d.events.filter(e => by[e.wallet] && tk[e.token] && !nxV3Rej(tk[e.token])) : [];
  return {ev, by, tk, mine: ev.filter(e => NXUI.watch.includes(String(e.wallet).toLowerCase()) || NXUI.watch.includes(String(e.token).toLowerCase()))};
}
function nxUiAlertPaint() {
  const b = X("#nxuia b"), seen = +nxUiLS("nx_alseen") || 0, n = nxUiEvents().mine.filter(e => e.at > seen).length;
  b && (b.hidden = !n, b.textContent = n > 9 ? "9+" : n);
}
function nxUiAlertPop() {
  const E = nxUiEvents(), list = (E.mine.length ? E.mine : E.ev).slice(0, 6), top = nxV3Top();
  const moves = top ? (top.events || []).filter(e => e.k === "in" || e.k === "out" || e.k === "rej").slice(0, 4) : [];
  nxUiLS("nx_alseen", String(Math.round(Date.now() / 1e3)));
  const sym = x => _(String(x.sym || "").replace(/^\$?/, "$"));
  return `<h4>${nxUiT("ALERTS", "ALERTAS")}</h4>` + nxUiNtRow()
    + (NXUI.watch.length ? `<div class="wl">${NXUI.watch.map(a => { const w = ee.find(w => nxLow(String(w.full)) === a) || te.find(t => nxLow(String(t.full)) === a); return w ? `<button type="button" data-ui="open" data-k="${w.a ? "w" : "t"}" data-id="${w.id}">${_(w.a || w.sym)}<s data-ui="unwatch" data-id="${w.id}" role="button" aria-label="${nxUiT("Stop watching", "Parar de vigiar")}">✕</s></button>` : ""; }).join("")}</div>`
      : `<p>${nxUiT("Tap WATCH on a wallet or ALERT ME on a token, and what happens with it shows up here.", "Toque em VIGIAR numa carteira ou em ME AVISE num token, e o que acontecer com ele aparece aqui.")}</p>`)
    + (list.length ? `<p><b>${E.mine.length ? nxUiT("WHAT YOU WATCH", "O QUE VOCÊ VIGIA") : nxUiT("LATEST TRADES OF THE MAP", "ÚLTIMAS OPERAÇÕES DO MAPA")}</b></p>` + list.map(e => { const w = E.by[e.wallet], t = E.tk[e.token];
      return `<button type="button" class="ev" data-ui="open" data-k="t" data-id="${t.id}"><i class="${e.side === "buy" ? "buy" : "sell"}">${e.side === "buy" ? nxUiT("BOUGHT", "COMPROU") : nxUiT("SOLD", "VENDEU")}</i><span>${_(t.sym)} · ${nxV3Usd(e.usd)}</span><small>${nxV3Ago(e.at)}</small><small style="grid-column:1/-1">#${w.rank} · ${_(w.a)}</small></button>`; }).join("") : "")
    + (moves.length ? `<p><b>${nxUiT("TOKEN LIST", "LISTA DE TOKENS")}</b></p>` + moves.map(e => `<div class="ev"><i class="${e.k === "in" ? "buy" : e.k === "out" ? "warn" : "sell"}">${e.k === "in" ? nxUiT("ENTERED", "ENTROU") : e.k === "out" ? nxUiT("LEFT", "SAIU") : nxUiT("REJECTED", "REJEITADO")}</i><span>${sym(e)}${e.k === "in" ? "" : " · " + _(nxV3WhyText(e.why, e))}</span><small>${nxV3Mins(e.at)}</small></div>`).join("") : "")
    + `<p class="tg"><b>${nxUiT("SOON ON TELEGRAM", "EM BREVE NO TELEGRAM")}</b>${nxUiT("Alerts on Telegram too, from the wallets you follow here.", "Alertas também no Telegram, com base nas carteiras que você segue aqui.")}</p><p>${nxUiT("Observation, not a recommendation.", "Observação, não recomendação.")}</p>`;
}
function nxUiPop(kind, at) {
  let el = X("#nxuip");
  if (!kind || NXUI.pop === kind) { el && (el.hidden = !0); NXUI.pop = null; document.querySelectorAll("#nxuil,#nxuia,#nxuil2").forEach(b => b.setAttribute("aria-expanded", "false")); return; }
  if (!el) { el = document.createElement("div"); el.id = "nxuip"; el.className = "nxui-pop"; el.setAttribute("role", "dialog"); el.setAttribute("data-noi18n", ""); document.body.appendChild(el); }
  el.innerHTML = kind === "age" ? nxUiAgePop() : kind === "find" ? nxUiFindPop() : nxUiAlertPop();
  NXUI.pop = kind; el.hidden = !1;
  const r = at.getBoundingClientRect();
  el.style.top = r.bottom + 8 + "px"; el.style.left = Math.max(8, Math.min(innerWidth - el.offsetWidth - 12, r.right - el.offsetWidth)) + "px";
  at.setAttribute("aria-expanded", "true");
  kind === "alert" && nxUiAlertPaint();
  kind === "find" && setTimeout(() => { const q = el.querySelector("input"); q && q.focus(); }, 30);
}
function nxUiFindPop() {
  return `<h4>${nxUiT("SEARCH", "BUSCAR")}</h4><form class="nxui-s" data-ui="find" style="margin:0">${NXUIC.mag}<input type="search" autocomplete="off" spellcheck="false" enterkeyhint="search" placeholder="${nxUiT("Token or wallet address, $TICKER", "Endereço de token ou carteira, $TICKER")}" aria-label="${nxUiT("Search any token or wallet", "Buscar token ou carteira")}"><button class="nxui-g" type="submit">SCAN</button></form>
    <p>${nxUiT("What the site already has opens at once. A new address goes to Mandy's live scan.", "O que o site já tem abre na hora. Um endereço novo vai para a análise ao vivo da Mandy.")}</p>`;
}

// ---- the wallets: filters, the short records and the one that was picked
function nxUiShort(w) { return !!w && Number.isFinite(w.closed) && w.closed < NXUI.short; }
function nxUiWAny() { return !!(NXUI.on && (NXUI.f.net || NXUI.f.e20)); }
function nxUiWOk(w) { if (!NXUI.on) return true; const f = NXUI.f; return (!f.net || (typeof nxV3NtOf === "function" ? nxV3NtOf(w) : [w.net]).includes(f.net)) && (!f.e20 || !nxUiShort(w)); }
function nxUiWList() { const f = nxWiF(); return f ? nxWiList(f) : nxV3In(); }
function nxUiWSet() {
  nxUiPeek(null);
  R();
  try { nxGo(nxWiF() && !(typeof nxLkOn === "function" && nxLkOn("wallets")) ? nxWiView() : nxIV("wallets"), 420); NXusr = 0; } catch (e) {}      // the map already fills the frame with who is left (map_look.js)
  nxUiBar(); nxV3Sections(); X("#side").innerHTML = q();
}
// (a wallet under observation of Solana, off: "few", can be picked while it is on the map: with the filter of networks on Solana)
function nxUiFew(w) { return !!w && w.off === "few"; }
// the wallets that traded a token: how many are of the map (m) and how many are under observation (o). The second ones are not "wallets of
// the map": the page says of them that they are not on it yet, so no sentence counts them as such
function nxUiTokW(t) { let m = 0, o = 0; for (const e of t.e || []) nxUiFew(ae[e.w]) ? o++ : m++; return {m, o}; }
function nxUiSel() {
  const L = nxUiWList(), w = NXUI.sel && ae[NXUI.sel];
  return w && (L.includes(w) || typeof nxSoFewOn === "function" && nxSoFewOn(w)) ? w : L[0] || null;
}
function nxUiTag(w) { return `<span class="nxui-k${nxUiShort(w) ? " e" : ""}">${nxUiShort(w) ? nxUiT(`EARLY · ${w.closed} ${w.closed === 1 ? "TRADE" : "TRADES"}`, `CEDO · ${w.closed} ${w.closed === 1 ? "OPERAÇÃO" : "OPERAÇÕES"}`) : nxUiT(`${w.closed} TRADES`, `${w.closed} OPERAÇÕES`)}</span>`; }
function nxUiStyleWords(w) {
  const k = typeof nxWiStyle === "function" && nxWiStyle(w);
  return k ? nxUiT(...NXWI_K[k].n).replace(/^(.)(.*)$/, (m, a, b) => a + b.toLowerCase()) + " · " + nxUiT("stays ", "fica ") + nxWiTook(w.hd) : "—";
}
function nxUiWins(w) { return Number.isFinite(w.wr) && w.closed ? Math.round(w.wr * w.closed) + nxUiT(" of ", " de ") + w.closed : "—"; }
function nxUiTap(id) { return nxUiTap2(id); }
// the score in a ring, and the public facts of the record in bars (never the parts of the score: how it is made stays internal)
function nxUiRingH(w) {
  const C = 2 * Math.PI * 33;
  // under observation: no score on the page (the bar of the map did not come down for it)
  if (nxUiFew(w)) return `<div class="nxui-ring obs" role="img" aria-label="${nxUiT("Under observation, no score", "Em observação, sem nota")}"><svg viewBox="0 0 74 74"><circle class="t" cx="37" cy="37" r="33" stroke-dasharray="5 5"/></svg><b>OBS</b></div>`;
  return `<div class="nxui-ring" role="img" aria-label="NEXORA Score ${w.s.toFixed(1)}"><svg viewBox="0 0 74 74"><circle class="t" cx="37" cy="37" r="33"/><circle class="v" cx="37" cy="37" r="33" stroke-dasharray="${C.toFixed(1)}" stroke-dashoffset="${(C * (1 - Math.min(100, w.s) / 100)).toFixed(1)}"/></svg><b>${w.s.toFixed(1)}</b></div>`;
}
function nxUiBarsH(w) {
  const best = Math.max(1, ...nxV3In().map(x => x.rpnl || 0)), up = (w.rpnl || 0) >= 0, sh = nxUiShort(w);
  const bar = (l, v, cls, pct, bc) => `<div><span class="l">${l}</span><span class="v ${cls}">${v}</span><i><u class="${bc}" style="--w:${Math.max(0, Math.min(100, pct)).toFixed(0)}%"></u></i></div>`;
  return `<div class="nxui-bars">
      ${bar(nxUiT("Profit", "Lucro"), nxV3Pnl(w.rpnl), up ? "ok" : "red", 100 * Math.abs(w.rpnl || 0) / best, up ? "ok" : "red")}
      ${bar(nxUiT("Win rate", "Acertos"), nxUiWins(w), "bl", 100 * (w.wr || 0), "")}
      ${bar(nxUiT("Track record", "Histórico"), nxUiT(`${w.closed} ${w.closed === 1 ? "trade" : "trades"}`, `${w.closed} ${w.closed === 1 ? "operação" : "operações"}`), sh ? "care" : "ok", 100 * w.closed / NXUI.short, sh ? "care" : "ok")}
      <div><span class="l">${nxUiT("Acts alone", "Age sozinha")}</span><span class="v care">${nxUiT("Not verified", "Não verificado")}</span><i><u class="unk"></u></i></div>
    </div>`;
}
function nxUiSide() {
  const w = nxUiSel();
  if (!w) return `<div class="nxui-sel"><div class="hd">${nxUiT("NO WALLET", "NENHUMA CARTEIRA")}</div><p class="nt">${nxUiT("No wallet of the map passes these filters. Take one filter off.", "Nenhuma carteira do mapa passa nesses filtros. Tire um filtro.")}</p></div>`;
  const sh = nxUiShort(w);
  return `<div class="nxui-sel" data-noi18n>
    <div class="hd">${nxUiT("SELECTED", "ESCOLHIDA")} · ${nxUiFew(w) ? nxUiT("UNDER OBSERVATION", "EM OBSERVAÇÃO") : "#" + w.rank}</div>
    <div class="top">${nxUiRingH(w)}
      <div class="id"><strong>${_(w.a)}</strong><small>${nxUiStyleWords(w)}</small>${nxUiTag(w)}</div></div>
    <div class="hd">${nxUiT("ITS RECORD · 30 DAYS", "O HISTÓRICO DELA · 30 DIAS")}</div>
    ${nxUiBarsH(w)}
    <p class="nt">${nxUiMode() !== "map" ? "" : nxUiPk() && NXUI.pk.id === w.id ? `<b class="pk">${nxUiPkSay(je[w.id])}</b> ` + nxUiT("Tap the bubble again, or OPEN PROFILE, to see its whole map. ", "Toque na bolha de novo, ou em ABRIR FICHA, para ver o mapa inteiro dela. ") : nxUiT("Tap a bubble: the map opens lightly around it. ", "Toque numa bolha: o mapa se abre de leve em volta dela. ")}${nxUiFew(w) ? nxUiT("Not on the map yet: it moves alone and is in profit, but its record does not reach the bar. No score. What it did, not a signal to buy.", "Ainda fora do mapa: ela se mexe sozinha e está no lucro, mas o histórico não alcança a régua. Sem nota. O que ela fez, não é sinal de compra.")
      : (sh ? nxUiT(`Under ${NXUI.short} closed trades: treat it as early. `, `Menos de ${NXUI.short} operações fechadas: trate como cedo. `) : "") + nxUiT("Watchlist, not approved.", "Em observação, não aprovada.")}</p>
    ${nxUiFew(w) ? "" : nxUiFive(0)}
    <div class="ac"><button type="button" class="nxui-g w" data-ui="watch" data-id="${w.id}" aria-pressed="${nxUiWatchOn(w)}">${nxUiWatchOn(w) ? nxUiT("WATCHING ✓", "VIGIANDO ✓") : nxUiT("WATCH", "VIGIAR")}</button><button type="button" class="nxui-b" data-open="w:${w.id}" data-nav>${nxUiT("OPEN PROFILE", "ABRIR FICHA")}</button></div>
  </div>`;
}
function nxUiWalletRows() {
  const L = nxUiWList(), sel = nxUiSel(), cut = NXUI.mode.wallets === "map" && !NXUI.all ? 12 : 999, T = nxUiT;
  if (!L.length) return `<p class="nxui-empty">${T("No wallet of the map passes these filters.", "Nenhuma carteira do mapa passa nesses filtros.")}</p>`;
  return `<table class="nxui-t"><thead><tr><th>#</th><th>${T("WALLET", "CARTEIRA")}</th><th>${T("TRACK RECORD", "HISTÓRICO")}</th><th class="n">${T("WINS", "ACERTOS")}</th><th class="n">${T("PROFIT", "LUCRO")}</th><th>${T("STYLE", "ESTILO")}</th><th class="n">${T("SCORE", "NOTA")}</th></tr></thead><tbody>${L.slice(0, cut).map(w =>
    `<tr data-open="w:${w.id}" data-hl="${w.id}" data-nav tabindex="0"${sel && sel.id === w.id ? ' class="sel"' : ""}><td class="i">${w.rank}</td><td class="a"><i class="d" data-n="${w.net}"></i>${_(w.a)}</td><td class="k">${nxUiTag(w)}</td><td class="n wn">${nxUiWins(w)}</td>
      <td class="n p"><span class="${(w.rpnl || 0) >= 0 ? "up" : "dn"}">${nxV3Pnl(w.rpnl)}</span></td><td class="st">${nxUiStyleWords(w)}</td><td class="n s">${w.s.toFixed(1)}</td></tr>`).join("")}</tbody></table>`
    + (L.length > cut ? `<div class="nxui-more"><button type="button" class="nxui-b" data-ui="all">${T(`SHOW ALL ${L.length} WALLETS`, `VER AS ${L.length} CARTEIRAS`)}</button></div>` : "");
}
// the live lists change what is on the map and on the list: the line under the title, the counts of the filters and the first screen follow them
function nxUiFresh() {
  clearTimeout(NXUI.fr);
  NXUI.fr = setTimeout(() => {
    const rj = nxV3.rejOn ? nxV3RejList().length : 0, sig = [ut.view, nxV3In().length, nxV3In().filter(nxUiShort).length, nxV3RadarList(100).length, rj, te.length].join();
    if (sig === NXUI.sig) return;
    NXUI.sig = sig;
    nxUiHead();
    nxUiHtml.classList.contains("nxui-new") && !(document.activeElement && document.activeElement.closest && document.activeElement.closest("#nxuih")) && nxUiHero();
  }, 60);
}
// the sections of the wallets page: the case of the day, the list, what they are doing, the rotation, the ones under observation
function nxUiWalletSecs(feed, rot, lv) {
  const n = nxV3In().length, e = nxV3In().filter(nxUiShort).length;
  nxUiFresh();
  return it(nxUiT("WALLETS", "CARTEIRAS"), `<div data-nxui-wl>${nxUiWalletRows()}</div><p class="nt">${e ? nxUiT(`${e} of the ${n} wallets have under ${NXUI.short} closed trades in 30 days: a short record, marked EARLY. `, `${e} das ${n} carteiras têm menos de ${NXUI.short} operações fechadas em 30 dias: histórico curto, marcado CEDO. `) : ""}${nxUiT("Profit after fees and gas. Watchlist, not approved and not a recommendation.", "Lucro depois de taxas e gás. Em observação, não aprovadas e não é recomendação.")}</p>`, "nxui-wl")
    + (typeof nxMfBar === "function" && nxMfBar() ? `<section class="sec in nxui-mfb">${nxMfBar()}</section>` : "") + feed + rot + lv;
}

// ---- the tokens: the list first, plain, one line each
function nxUiTOk(t) {
  const f = NXUI.f;
  if (f.tnet && t.chain !== f.tnet) return false;
  if (f.t3 && !(t.born && Date.now() / 1e3 - t.born < 3 * 86400)) return false;
  if (f.fresh && !(Date.now() / 1e3 - ((t.kr || {}).in || t.kin || 0) < NXUI.fresh)) return false;
  if (f.vol && nxV3VolLevel(t) !== 2) return false;
  if (f.hold) { const c = typeof nxWiToken === "function" ? nxWiToken(t) : null; if (!(c && c.live ? c.i > 0 : t.e.some(e => e.rc > .5 && !nxUiFew(ae[e.w])))) return false; }
  return true;
}
function nxUiTAny() { const f = NXUI.f; return !!(f.tnet || f.t3 || f.vol || f.hold || f.fresh); }
function nxUiTokens(list, cut) {
  const T = nxUiT, L = list.filter(nxUiTOk), acc = new Set(nxV3P2List().map(x => x.token)), any = nxUiTAny();
  nxUiFresh();
  if (nxUiNewOn()) return nxUiNewHtml();                 // RECENTLY ADDED: the order of the signals in the place of the table
  if (!L.length) return `<p class="nxui-empty">${any ? T("No token of the list passes these filters right now.", "Nenhum token da lista passa nesses filtros agora.") : T("No token on the list right now.", "Nenhum token na lista agora.")}</p>`;
  return `<div class="nxrd"><div class="nxrd-w"><table class="nxrd-t"><thead><tr><th>#</th><th>TOKEN</th><th class="cv">${T("24 HOURS", "24 HORAS")}</th><th class="n">${T("CHANGE", "VARIAÇÃO")}</th><th class="n">${T("VALUE", "VALOR")}<small class="vo"><i class="ph">24h · </i>volume</small></th><th class="n l">${T("LIQUIDITY", "LIQUIDEZ")}</th><th class="n v">${T("VOLUME", "VOLUME")}</th><th class="n w">${T("TOP WALLETS", "CARTEIRAS")}</th><th class="a"><span class="sr">${T("OPEN", "ABRIR")}</span></th></tr></thead><tbody>${L.map(t => {
    const i = nxV3Rank(t) || 0;
    return `${cut && !any && i === 11 ? `<tr class="nxrd-x"><td colspan="9">${T("OUTSIDE THE TOP 10 · clean too: they move up when they gain strength or when one of the ten leaves", "FORA DO TOP 10 · limpos também: sobem quando ganham força ou quando um dos dez sai")}</td></tr>` : ""}<tr data-open="t:${t.id}" data-hl="${t.id}" data-nav tabindex="0"><td class="i">${i || "—"}</td>
      <td class="s"><span>${nxRdLogo(t, i && i <= 10 ? "g" : "")}<span><strong>${_(t.sym)}${acc.has(t.full) ? ` <span class="nx-v3-p2k">${T("PHASE 2", "FASE 2")}</span>` : ""}</strong>${nxRdSub(t)}</span></span></td>
      <td class="cv">${nxRdLine(t, 90, 30)}</td><td class="n">${nxRdChg(t)}</td><td class="n p">${nxV3Usd(nxV3Value(t))}<span class="ph">${nxRdChg(t)}</span><small class="vo">vol ${nxRdVol(t)}</small></td><td class="n l">${nxV3Usd(t.liq || null)}</td><td class="n v">${nxRdVol(t)}</td>
      <td class="n w">${t.e.length || "—"}${typeof nxWiToken === "function" && nxWiToken(t).i ? `<small class="in">${nxWiWords(nxWiToken(t))}</small>` : ""}</td>
      <td class="a"><span><button class="nxrd-b p" data-open="t:${t.id}" data-nav type="button">${T("OPEN ›", "ABRIR ›")}</button></span></td></tr>`;
  }).join("")}</tbody></table></div>${nxRdNote()}</div>`;
}
// what changed on the list, in one line; "See all changes" opens it
function nxUiLive() {
  const h = nxV3TopBar();
  if (!h || h.indexOf('class="nx-v3-live"') < 0) return h;
  return h.replace('class="nx-v3-live"', `class="nx-v3-live${NXUI.liveOpen ? " open" : ""}"`).replace(/<\/div>\s*$/, `<button type="button" class="nxui-all" data-ui="live">${NXUI.liveOpen ? nxUiT("Close", "Fechar") : nxUiT("See all changes", "Ver todas as mudanças")}</button></div>`);
}

// ---- the row over the map: Map | List and the filters of the page
function nxUiMode() { return dt(ut.view) ? NXUI.mode[ut.view] : "map"; }
function nxUiBar() {
  const con = X("#console"), v = ut.view, T = nxUiT;
  if (!con) return;
  let el = X("#nxuif");
  if (!el) { el = document.createElement("div"); el.id = "nxuif"; el.setAttribute("data-noi18n", ""); X(".gwrap").before(el); }
  el.hidden = !dt(v);
  nxUiHtml.dataset.nxv = v;
  nxUiHtml.classList.toggle("nxui-list", dt(v) && nxUiMode() === "list");
  if (!dt(v)) return;
  const p = (on, attrs, html, cls) => `<button type="button" class="nxui-p${cls ? " " + cls : ""}" aria-pressed="${!!on}" ${attrs}>${html}</button>`, f = NXUI.f, mode = nxUiMode();
  const modes = [["map", T("Map", "Mapa")], ["list", T("List", "Lista")]];
  const nets = k => [["", T("All chains", "Todas as redes")]].concat(Object.keys(NXNETS).filter(c => (v === "wallets" ? nxV3In().some(w => (typeof nxV3NtOf === "function" ? nxV3NtOf(w) : [w.net]).includes(c)) : te.some(t => t.chain === c))).map(c => [c, NXNETS[c].n.replace(/ Chain$/, "")]))
    .map(([c, n]) => p(f[k] === c, `data-ui="f" data-k="${k}" data-v="${c}"`, (c ? `<i class="d" data-n="${c}"></i>` : "") + n)).join("");
  let rest, right = "", count = 0;
  if (v === "wallets") {
    const m = typeof NXWI === "object" && NXWI ? NXWI.f : null;
    count = (f.net ? 1 : 0) + (m ? 1 : 0) + (f.e20 ? 1 : 0);
    rest = `<span class="g">${nets("net")}</span>` + (typeof nxWiStyle === "function" ? `<span class="g">${p(!m, 'data-ui="spd" data-v=""', T("Any speed", "Qualquer ritmo"))}${["f", "q", "p"].map(k => p(m === k, `data-ui="spd" data-v="${k}"`, T(...NXWI_K[k].n).replace(/^(.)(.*)$/, (x, a, b) => a + b.toLowerCase()) + " <b>" + ee.filter(w => !w.off && nxWiStyle(w) === k).length + "</b>")).join("")}</span>` : "")
      + `<span class="g">${p(f.e20, 'data-ui="f" data-k="e20" data-v="1"', `<i class="ck">✓</i>${T(`Hide wallets under ${NXUI.short} trades`, `Esconder carteiras com menos de ${NXUI.short} operações`)}`)}</span>`;
  } else {
    const rj = typeof nxRjList === "function" ? nxRjList().length : nxV3.rejOn ? nxV3RejList().length : 0, on = !(typeof NXRJ === "object" && NXRJ.on);
    count = (f.tnet ? 1 : 0) + (f.t3 ? 1 : 0) + (f.hold ? 1 : 0) + (f.vol ? 1 : 0) + (f.fresh ? 1 : 0);
    rest = `<span class="g">${nets("tnet")}</span><span class="g">${p(!f.t3, 'data-ui="f" data-k="t3" data-v=""', T("Any age", "Qualquer idade"))}${p(f.t3, 'data-ui="f" data-k="t3" data-v="1"', T("Under 3 days", "Menos de 3 dias"))}</span>`
      + `<span class="g">${p(f.fresh, 'data-ui="f" data-k="fresh" data-v="1" title="' + T("Entered the list in the last 48 hours, in the order of the signals", "Entraram na lista nas últimas 48 horas, na ordem dos sinais") + '"', T("Recently added", "Recém-adicionados"))}</span>`
      + `<span class="g">${p(f.hold, 'data-ui="f" data-k="hold" data-v="1"', T("Held by top wallets", "Nas carteiras do mapa"))}${p(f.vol, 'data-ui="f" data-k="vol" data-v="1"', T("High volume", "Volume alto"))}</span>`;
    right = `<span class="r">${p(on, 'data-ui="rj" data-v=""', T("On the list", "Na lista") + " <b>" + nxV3RadarList(100).length + "</b>")}${rj ? p(!on, 'data-ui="rj" data-v="1"', T("Rejected", "Rejeitados") + " <b>" + rj + "</b>", "rj") : ""}</span>`;
  }
  el.className = NXUI.fo ? "fo" : "";
  el.innerHTML = `<span class="g" id="nxuim" role="group" aria-label="${T("View", "Vista")}">${modes.map(([k, n]) => p(mode === k, `data-ui="mode" data-v="${k}"`, n)).join("")}</span>`
    + (innerWidth <= 860 ? p(NXUI.fo, 'data-ui="fo"', T("Filters", "Filtros") + (count ? " · " + count : "")) + right + `<span class="fl">${rest}</span>` : rest + right);
}
// the legend of the map says what the dashed ring is
function nxUiLegend() {
  const lg = X("#legend");
  if (!NXUI.on || !lg || ut.view !== "wallets") return;
  const say = nxUiT(`DASHED RING = UNDER ${NXUI.short} TRADES, TREAT AS EARLY`, `ANEL TRACEJADO = MENOS DE ${NXUI.short} OPERAÇÕES, TRATE COMO CEDO`), el = lg.querySelector(".nxui-early");
  if (el) { el.lastChild.nodeValue !== say && (el.lastChild.nodeValue = say); return; }
  lg.insertAdjacentHTML("beforeend", `<span class="nxui-early" data-noi18n><svg viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="6.2"/></svg>${say}</span>`);
}
function nxUiHead() {
  if (!NXUI.on) return;
  nxUiPgSee();
  const v = ut.view, n = nxV3In().length, all = nxV3.universe + (nxV3.base ? nxV3.base.checked : 0) + ((nxV3.ink || {}).wallets || 0), sub = X("#tsub"), rj = typeof nxRjOn === "function" && nxRjOn();
  // what was open lightly on a map closes when the person leaves it
  if (NXUI.pk && (!dt(v) || rj || je[NXUI.pk.id] && je[NXUI.pk.id].k !== (v === "wallets" ? "w" : "t"))) { NXUI.pk = null; nxUiPh().pk = null; }
  if (v === "wallets") sub.textContent = nxUiT(`${n} wallets kept out of ${nxV3Num(all)} checked. Bots, contracts, groups and losing wallets are removed.`, `${n} carteiras ficaram de ${nxV3Num(all)} analisadas. Robôs, contratos, grupos e carteiras no prejuízo saem.`);
  else if (v === "tokens" && !rj) sub.textContent = nxUiT("Tokens that pass every check right now. When one fails, it leaves the list and the reason is said.", "Tokens que passam em todas as checagens agora. Quando um falha, sai da lista e o motivo é dito.");
  dt(v) && sub.setAttribute("data-noi18n", ""); dt(v) || sub.removeAttribute("data-noi18n");
  nxUiBar();
  const nm = X("#nxat .nm");
  nm && !nxUiHtml.classList.contains("nxui-new") && (nm.textContent = v === "wallets" ? nxUiT("TOP WALLETS", "CARTEIRAS") : v === "tokens" ? rj ? nxUiT("REJECTED", "REJEITADOS") : nxUiT("TOP TOKENS", "TOKENS") : v === "wallet" ? nxUiT("WALLET", "CARTEIRA") : "TOKEN");
  typeof nxUiPages === "function" && nxUiPages();
  NXUI.pg.on && nxUiPgMenu();
}
function nxUiSetMode(m) {
  const v = ut.view;
  if (!dt(v) || NXUI.mode[v] === m) return;
  NXUI.mode[v] = m; NXUI.all = 0;
  m === "map" || nxUiPeek(null);
  nxUiLS("nx_uim2", JSON.stringify(NXUI.mode));
  nxUiBar(); nxV3Sections();
  m === "map" && (dispatchEvent(new Event("resize")), typeof nxCvWake === "function" && nxCvWake(600));
  i("metal");
}

// ---- first visit: what NEXORA does, a search, three ways in. Who comes back goes straight to the map
function nxUiHero() {
  const el = X("#nxuih"), T = nxUiT;
  if (!el) return;
  const all = nxV3.universe + (nxV3.base ? nxV3.base.checked : 0) + ((nxV3.ink || {}).wallets || 0), tr = nxV3RadarList(3), rj = nxV3.rejOn ? nxV3RejList().length : 0;
  const nu = (v, l) => `<div><b>${v}</b><span>${l}</span></div>`, c = (k, a, b) => `<button type="button" class="nxui-c" data-ui="go" data-v="${k}"><strong>${a}</strong><span>${b}</span></button>`;
  el.innerHTML = `<div class="hb"><span class="lg">NEXORA</span><button type="button" class="nxui-p" data-ui="snd" data-long="1" aria-pressed="false">${NXUIC.spk}<span></span></button><button type="button" class="nxui-p" data-ui="lang">${NXI.lang === "pt" ? "PT" : "EN"}</button><button type="button" class="nxui-p" data-ui="skip">${T("Skip, go to the map", "Pular, ir para o mapa")}</button></div>
    <div class="art" aria-hidden="true"><img src="${NXUIC.art}" alt="" decoding="async"></div>
    <div class="hm"><h2>${T("See what the best wallets do.<br>Check a token before you buy.", "Veja o que as melhores carteiras fazem.<br>Confira um token antes de comprar.")}</h2>
      <p class="ld">${T(`Nexora reads ${nxUiNetsSay("")} and explains what it finds in plain words.`, `A Nexora lê ${nxUiNetsSay("a ")} e explica o que acha em palavras simples.`)}</p>
      <form class="nxui-s" data-ui="find">${NXUIC.mag}<input type="search" autocomplete="off" spellcheck="false" enterkeyhint="search" placeholder="${T("Paste any token or wallet address", "Cole o endereço de um token ou carteira")}" aria-label="${T("Paste any token or wallet address", "Cole o endereço de um token ou carteira")}"><button class="nxui-g" type="submit">SCAN</button></form>
      <p class="try">${tr.length ? T("Try one: ", "Experimente: ") + tr.map(t => `<button type="button" data-ui="open" data-k="t" data-id="${t.id}">${_(t.sym)}</button>`).join(" · ") : ""}</p>
      <div class="cs">${c("scan", T("Check a token", "Conferir um token"), T("Paste an address. See if it is safe, in plain words.", "Cole um endereço. Veja se é seguro, em palavras simples."))}${c("map", T("Follow smart wallets", "Seguir carteiras boas"), T("The wallets with the best record, and what they hold.", "As carteiras com o melhor histórico, e o que elas seguram."))}${c("files", T("Read a case", "Ler um caso"), T("Mandy Files: real scams, explained step by step.", "Mandy Files: golpes reais, explicados passo a passo."))}</div>
      <div class="nu">${nu(nxV3Num(all), T("wallets checked", "carteiras analisadas"))}${nu(nxV3In().length, T("made the map", "entraram no mapa"))}${nu(te.length, T("tokens followed", "tokens acompanhados"))}${rj ? nu(rj, T("tokens rejected", "tokens rejeitados")) : ""}</div></div>
    <p class="hf">${T("Observation, not a recommendation. Nothing here is a buy signal.", "Observação, não recomendação. Nada aqui é sinal de compra.")}</p>`;
  nxUiSndPaint();
}
function nxUiLeave() {
  const el = X("#nxuih");
  if (!nxUiHtml.classList.contains("nxui-new")) return;
  nxUiLS("nx_seen", "1");
  el && el.classList.add("bye");
  setTimeout(() => { nxUiHtml.classList.remove("nxui-new"); el && el.classList.remove("bye"); nxUiHead(); dispatchEvent(new Event("resize")); }, j ? 0 : 300);
}
function nxUiOpen() {
  if (NXUI.opened) return;
  NXUI.opened = 1; bt = !0;
  try { K(); } catch (e) {}
}

// ---- every touch of the new pieces
function nxUiClick(e) {
  const b = e.target.closest("[data-ui]");
  if (!b) { NXUI.pop && !e.target.closest("#nxuip,#nxuil,#nxuia,#nxuil2,#nxuifb") && nxUiPop(null); return; }
  const k = b.dataset.ui, v = b.dataset.v, f = NXUI.f;
  if (k === "snd") return void nxUiMute();
  if (k === "lang") return void nxSet(NXI.lang === "en" ? "pt" : "en");
  if (k === "skip") return void nxUiLeave();
  if (k === "go") { nxUiLeave(); if (v === "scan") { const q = innerWidth > 860 ? X("#nxuiq") : null; q ? setTimeout(() => q.focus(), 340) : setTimeout(() => nxUiPop("find", X("#nxuifb") || X("#nxat")), 340); } else if (v === "files") { const m = X("#menu [data-mf]"); m && setTimeout(() => m.click(), 320); } else ut.view !== "wallets" && B("wallets"); return; }
  if (k === "open") { e.stopPropagation(); if (e.target.closest("[data-ui=unwatch]")) { const id = e.target.closest("[data-ui=unwatch]").dataset.id, w = ae[id] || se[id]; w && nxUiWatch(w); NXUI.pop = null; return void nxUiPop("alert", X("#nxuia")); } nxUiPop(null); nxUiLeave(); return void P(b.dataset.k, b.dataset.id); }
  if (k === "watch") { const w = ae[b.dataset.id]; w && nxUiWatch(w); ut.view === "wallets" && (X("#side").innerHTML = q()); return; }
  if (k === "all") { NXUI.all = 1; const el = X("[data-nxui-wl]"); el && (el.innerHTML = nxUiWalletRows()); return; }
  if (k === "mode") return void nxUiSetMode(v);
  if (typeof nxUiPageClick === "function" && nxUiPageClick(k, v, b, e)) return;
  if (nxUiGameClick(k, v, b, e)) return;
  if (nxUiMoreClick(k, v, b, e)) return;
  if (k === "fo") { NXUI.fo = NXUI.fo ? 0 : 1; return void nxUiBar(); }
  if (k === "live") { NXUI.liveOpen = NXUI.liveOpen ? 0 : 1; const el = X("[data-nx-v3-top]"); el && typeof nxRdPut === "function" && nxRdPut(el, nxV3TopTable()); return; }
  if (k === "tv") { nxUiHtml.classList.toggle("nxui-tv"); NXUI.pop = null; return void nxUiPop("age", X("#nxuil")); }
  if (k === "spd") { i("metal"); typeof NXWI === "object" && ((NXWI.f || "") !== v) && (NXWI.f = v || null); return void nxUiWSet(); }
  if (k === "rj") { i("metal"); typeof nxRjSet === "function" && nxRjSet(v ? 1 : 0); nxUiHtml.classList.toggle("nxui-rej", !!v); return void setTimeout(() => { nxUiHead(); nxV3Sections(); }, 0); }
  if (k === "f") {
    i("metal");
    if (b.dataset.k === "net" || b.dataset.k === "tnet") f[b.dataset.k] = v; else f[b.dataset.k] = v === "" ? 0 : f[b.dataset.k] && v === "1" && b.dataset.k !== "t3" ? 0 : 1;
    if (ut.view === "wallets") return void nxUiWSet();
    nxUiBar(); const el = X("[data-nx-v3-top]"); el && typeof nxRdPut === "function" && nxRdPut(el, nxV3TopTable());
    // the map of the tokens follows the filters too
    nxUiPeek(null); nxV3Map.at = 0; nxV3MapDraw(); X("#side").innerHTML = q();
  }
}
function nxUiLang() {
  nxUiHero(); nxUiSndPaint(); nxUiAgePaint(); nxUiMenu(); nxUiMenu2(); nxUiHead(); nxUiPhone(); nxUiLegend(); NXUI.pg.rows = null; nxUiPgPaint(); nxUiPgMenu();
  const inp = X("#nxuiq"); inp && (inp.placeholder = nxUiT("Search any token or wallet, or paste an address", "Busque um token ou carteira, ou cole um endereço"));
  const a = X("#nxuia span"); a && (a.textContent = nxUiT("Alerts", "Alertas"));
  ut.view === "wallets" && X("#side") && X("#side").firstChild && (X("#side").innerHTML = q());
}
// the menu: 03 SIGNALS (was MANDY FOMO), 04 MANDY FILES, 05 GUIDE (was ROADMAP)
function nxUiMenu() {
  const T = nxUiT, ul = X("#menu"), L = [[X('#menu [data-menu="wallets"]'), T("TOP WALLETS", "TOP CARTEIRAS")], [X('#menu [data-menu="tokens"]'), "TOP TOKENS"], [X("#nxfob"), T("SIGNALS", "SINAIS")], [X("#menu [data-mf]"), "MANDY FILES"], [X("#nxrtb"), T("GUIDE", "GUIA")]].filter(x => x[0]);
  L.forEach(([b, name], n) => {
    b.setAttribute("data-noi18n", "");
    b.innerHTML = `<span class="bul"></span><span class="no">0${n + 1}</span>${name}`;
    ul && b.parentNode.parentNode === ul && ul.appendChild(b.parentNode);
  });
}
// the phone: the name of the page and how old the data is on top; five places at the bottom, the last one is More
function nxUiPhone() {
  const top = X("#nxat"), tab = X("#nxab"), T = nxUiT;
  if (!top || !tab) return;
  if (!X("#nxuil2")) {
    const a = document.createElement("button"); a.type = "button"; a.id = "nxuil2"; a.className = "nxui-p"; a.setAttribute("data-noi18n", ""); a.setAttribute("aria-haspopup", "dialog"); a.innerHTML = '<i class="d"></i><span>…</span>';
    const s = document.createElement("button"); s.type = "button"; s.id = "nxuifb"; s.className = "nxui-p"; s.setAttribute("data-noi18n", ""); s.setAttribute("aria-label", "Search"); s.innerHTML = NXUIC.mag;
    const lg = X("#nxat .lg"); lg ? (lg.before(a), lg.before(s)) : (top.appendChild(a), top.appendChild(s));
    a.addEventListener("click", () => nxUiPop("age", a)); s.addEventListener("click", () => nxUiPop("find", s));
  }
  const more = tab.querySelector('[data-ap="radio"]');
  if (more) { more.setAttribute("data-noi18n", ""); more.innerHTML = `<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="5" cy="12" r="1.7"/><circle cx="12" cy="12" r="1.7"/><circle cx="19" cy="12" r="1.7"/></svg><span>${T("More", "Mais")}</span>`; more.setAttribute("aria-label", T("More", "Mais")); }
}
// the buy menu: a link that carries our referral code says so (the concept: "Label your referral links")
function nxUiPartner(b) { return NXUI.on && /[?&](start|startapp|ref)=/.test(b.u || "") ? `<span data-noi18n> · </span><i class="nxui-pl" data-noi18n>${nxUiT("PARTNER LINK", "LINK DE PARCEIRO")}</i>` : ""; }
function nxUiPartnerNote() { return NXUI.on ? `<p class="ft nxui-pn" data-noi18n>${nxUiT("Partner links carry our referral code. We may earn a fee. It does not change any check or score.", "Links de parceiro levam o nosso código de indicação. Podemos ganhar uma taxa. Isso não muda nenhuma checagem nem nota.")}</p>` : ""; }
// the scan: what each result word means, in plain words (the concept: "explain Watch, Outside, Quarantine, Rejected")
self.nxUiWords = function (kind) {
  if (!NXUI.on) return "";
  const T = nxUiT, row = (c, a, b) => `<div><dt class="${c}">${a}</dt><dd>${b}</dd></div>`;
  return `<details class="nxui-words" data-noi18n><summary>${T("What do these words mean?", "O que essas palavras querem dizer?")}</summary><dl>` + (kind === "wallet"
    ? row("ok", T("WATCHLIST", "EM OBSERVAÇÃO"), T("The wallet has a record that can be read and no sign of a robot or a group. Watched, not approved.", "A carteira tem um histórico que dá para ler e nenhum sinal de robô ou de grupo. Em observação, não aprovada."))
      + row("no", T("REJECTED", "REPROVADA"), T("A robot, a contract, a coordinated group or a losing record.", "Robô, contrato, grupo coordenado ou histórico no prejuízo."))
      + row("q", T("NOT ENOUGH DATA", "SEM DADOS SUFICIENTES"), T("Too few closed trades in 30 days to say anything.", "Poucas operações fechadas em 30 dias para dizer qualquer coisa."))
    : row("ok", T("PASSED · QUARANTINE", "PASSOU · QUARENTENA"), T("It passed every check of the filter. Quarantine means watched, not approved: nothing here is a buy signal.", "Passou em todas as checagens do filtro. Quarentena quer dizer em observação, não aprovado: nada aqui é sinal de compra."))
      + row("watch", T("OUTSIDE THE FILTER", "FORA DO FILTRO"), T("It failed something that can change, like volume or liquidity. It can pass later.", "Falhou em algo que pode mudar, como volume ou liquidez. Pode passar depois."))
      + row("no", T("REJECTED", "REPROVADO"), T("It failed something that does not change: the dev or a wallet tied to him sold, or the contract has a trap. Out for good.", "Falhou em algo que não muda: o dev ou uma carteira ligada a ele vendeu, ou o contrato tem uma armadilha. Fora de vez."))
      + row("q", T("COULD NOT CHECK", "NÃO DEU PARA CHECAR"), T("A source did not answer. It is not a defect of the token: send it again in a minute.", "Uma fonte não respondeu. Não é defeito do token: mande de novo em um minuto."))) + `</dl></details>`;
};
// the short records on the map: a dashed gold ring (under 20 closed trades: "treat as early")
function nxUiDash(c, n, R) { NXUI.on && n.k === "w" && nxUiShort(n.d) && c.setLineDash([Math.max(3, R * .34), Math.max(2.4, R * .26)]); }
function nxUiRing(c, n, x, y, R, al, v) {
  if (!NXUI.on || v !== "wallets" || n.k !== "w" || !nxUiShort(n.d) || R < 5) return;
  c.globalAlpha = al * .85; c.strokeStyle = "rgba(232,168,92,.95)"; c.lineWidth = Math.max(1, R * .055);
  c.setLineDash([Math.max(3, R * .34), Math.max(2.4, R * .26)]); c.beginPath(); c.arc(x, y, R + Math.max(2.4, R * .13), 0, 6.2832); c.stroke(); c.setLineDash([]);
}
function nxUiBoot() {
  if (!NXUI.on) return;
  try { NXUI.watch = JSON.parse(nxUiLS("nx_watch") || "[]").filter(a => nxAddr(a)); } catch (e) { NXUI.watch = []; }
  try { const m = JSON.parse(nxUiLS("nx_uim2") || "{}"); for (const k of ["wallets", "tokens"]) if (m[k] === "map" || m[k] === "list") NXUI.mode[k] = m[k]; } catch (e) {}
  nxUiMenu(); nxUiPhone(); nxUiHero();
  typeof nxUiPagesBoot === "function" && nxUiPagesBoot();
  nxUiGameBoot();
  nxUiSndBoot();
  nxUiMoreBoot();
  document.addEventListener("click", nxUiClick);
  document.addEventListener("submit", e => { const f = e.target.closest("#nxuis,[data-ui=find]"); if (!f) return; e.preventDefault(); const q = f.querySelector("input"); nxUiFind(q.value, f) && (q.value = "", q.blur()); });
  document.addEventListener("input", e => { e.target.closest("#nxuis") && nxUiDrop(e.target); });
  document.addEventListener("focusout", e => { e.target.closest && e.target.closest("#nxuis") && setTimeout(() => nxUiDrop(null), 120); });
  addEventListener("keydown", e => { if (e.key === "Escape" && (NXUI.pop || (X("#nxuio") && !X("#nxuio").hidden))) { nxUiPop(null); nxUiDrop(null); e.preventDefault(); e.stopImmediatePropagation(); } }, true);
  const L = X("#nxuil"), A = X("#nxuia"), S = X("#nxuisd");
  L && L.addEventListener("click", () => nxUiPop("age", L)); A && A.addEventListener("click", () => nxUiPop("alert", A));
  S && S.setAttribute("data-ui", "snd");
  // her card: a question opens the terminal with it (the small panel of before is not shown)
  const ch = X("#chips");
  ch && ch.addEventListener("click", e => { const c = e.target.closest(".chip"); if (!c || innerWidth <= 860) return; e.stopPropagation(); e.preventDefault(); Ht.show(c.textContent); }, !0);
  const face = X("#plinth .face"); face && face.addEventListener("click", () => X("#mtopen").click());
  const h1 = X(".logo h1"); h1 && h1.addEventListener("click", () => { nxUiHero(); nxUiHtml.classList.add("nxui-new"); scrollTo({top: 0}); });
  // the phone: the fifth place is More (the sheet with the rest); any place leaves the first screen
  const tab = X("#nxab");
  tab && tab.addEventListener("click", e => { nxUiLeave(); const b = e.target.closest('[data-ap="radio"]'); if (!b) return; e.stopPropagation(); e.preventDefault(); nxApMenu(!NXAP.open); }, !0);
  new MutationObserver(nxUiLang).observe(nxUiHtml, {attributes: !0, attributeFilter: ["lang"]});
  X("#legend") && new MutationObserver(nxUiLegend).observe(X("#legend"), {childList: !0});
  addEventListener("resize", () => { clearTimeout(NXUI.rz); NXUI.rz = setTimeout(nxUiBar, 160); });
  nxUiLang();
  setInterval(() => { document.hidden || (nxUiAgePaint(), nxUiAlertPaint()); nxUiNtTick(); }, 20000);
  setTimeout(() => { nxUiAgePaint(); nxUiAlertPaint(); nxUiHero(); }, 4000);
  requestAnimationFrame(() => setTimeout(nxUiOpen, 80));
}
function nxUiDbg() { return {on: NXUI.on, mode: NXUI.mode, f: NXUI.f, sel: (nxUiSel() || {}).id, sound: nxUiSoundOn(), hero: nxUiHtml.classList.contains("nxui-new"), watch: NXUI.watch.length, short: nxV3In().filter(nxUiShort).length, n: nxV3In().length, view: ut.view, pop: NXUI.pop}; }
self.nxUiDbg = nxUiDbg;

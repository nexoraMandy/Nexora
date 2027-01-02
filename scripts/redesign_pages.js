/*nx-ui-pages*/
// THE NEW DESIGN, STAGE 2 (02/01/2027, only on the work branch): the page of one token, of one wallet and of one dev, and the buy menu, in the order of the
// concept: the answer first, the red flags in sight, what is not known said out loud. Nothing here is new data: it is what the page already reads
// (nxV3Checks, nxThReds, nxWiToken, the wallet card, the dev map), in another order. Everything acts only with NXUI.on (key `redesenho`).

// ---- THE TOKEN PAGE (screen 05): three lines at the top (the checks, the red flags, who of the map still holds), the value since launch as the first view,
// the red flags never only in a tab, the checks in five groups with what was not checked, and one step to the story of the dev.
const NXUIG = [["market", "Market", "Mercado"], ["dev", "Dev", "Dev"], ["contract", "Contract", "Contrato"], ["project", "Project", "Projeto"], ["fresh", "Freshness", "Leitura"]];
function nxUiTokOn() { return NXUI.on && ut.view === "token" && !!se[ut.id]; }
// first thing of W(): every token opens on its bubble map (the owner, stage 3: "o mapa de bolhas sendo o primeiro a abrir"), not on the tab of the
// last one. A rejected token opens on its reasons (rejected_map), and the guided tour keeps the map it points at
function nxUiTokPre() {
  if (!NXUI.on) return;
  if (ut.view !== "token" || !se[ut.id]) { NXUI.tid = null; return; }
  if (NXUI.tid === ut.id) return;
  NXUI.tid = ut.id; NXUI.ck = {};
  if (typeof NXPX !== "object" || typeof NXRT === "object" && NXRT.mode) return;
  const rj = typeof nxRjOf === "function" && nxRjOf(se[ut.id]);
  typeof NXTH === "object" && !rj && (NXTH.on = "", NXTH.pg = 0);
  NXPX.on = 0;
}
function nxUiTabs(on) {
  return `<button type="button" data-px="0" aria-pressed="${!on}">${nxUiT("MAP", "MAPA")}</button><button type="button" data-px="1" aria-pressed="${!!on}">${nxUiT("PRICE", "PREÇO")}</button>`;
}
// the rows of the filter (nxV3Checks writes them; here they are only put in groups). A row nobody knows goes to the market
function nxUiGroupOf(r) {
  const is = re => re.test(r.en) || re.test(r.pt), dv = nxV3LiveWhy.dev || [];
  return is(/^(Contract|Contrato) /) ? "contract" : is(/^(Full scan|Scan completo) /) ? "fresh"
    : is(/^(Project online|Projeto no ar|It is the original|É o original|It is an imitation|É imitação|Nobody proves|Ninguém prova|It came first|Ele veio primeiro|No other token with this name|Nenhum outro token com esse nome|\d+ (other|outros?) tokens? |RED FLAG)/) ? "project"
    : is(/^(Dev |Side wallets|Carteiras laterais|Robots of the launch|Robôs do lançamento|The wallet that launched|A carteira que lançou|ALERT|ALERTA)/) || dv.includes(r.en) ? "dev" : "market";
}
function nxUiChecks(t) {
  const keep = nxV3._ck; let rows = [];
  nxV3Checks.rows = rows;
  try { nxV3Checks(t); } catch (e) { rows = []; }
  nxV3Checks.rows = null; nxV3._ck = keep;
  const G = NXUIG.map(([k, en, pt]) => { const L = rows.filter(r => nxUiGroupOf(r) === k); return {k, n: nxUiT(en, pt), rows: L, ok: L.filter(r => r.ok).length}; }).filter(g => g.rows.length);
  return {G, n: rows.length, ok: rows.filter(r => r.ok).length};
}
const nxUiCut = s => s.replace(/\s*\([^)]*\)\s*$/, "").replace(/^((?:Full scan|Scan completo)[^:]*):.*$/, "$1").replace(/ · .*$/, "");
function nxUiNotChecked(t) {
  const T = nxUiT, ink = t.chain === "ink" || t.chain === "solana", sim = ink && (t.gate || {}).ts;      // (ink = a network whose contracts we read ourselves, with the sale tested)
  return (sim ? "" : T("we did not simulate a sale on the chain", "não simulamos uma venda na blockchain") + (ink ? "" : T(" (the reading of the contract is from GoPlus)", " (a leitura do contrato é da GoPlus)")) + T(", and ", ", e ")) + T("public data cannot prove the buyers are independent people.", "dado público não prova que os compradores são pessoas independentes.");
}
function nxUiReds(t) { return typeof nxThReds === "function" ? nxThReds(t, nxThK(t)) : []; }
// the ones we wrote come with the pack of the theses; the ones the robot read on the site, with the story of the token
function nxUiRedsReady(t) {
  if (typeof NXTH !== "object") return true;
  const m = typeof NXTY === "object" && NXTY.by.get(nxThKey(t)) || {};
  return (!!NXTH.d || !nxThWr(t) || !!NXTH.bad) && (!!m.d || !!m.at);
}
function nxUiHolders(t) {
  const c = typeof nxWiToken === "function" ? nxWiToken(t) : {live: false, at: 0}, live = !!c.live;
  const L = t.e.map(e => {
    const w = ae[e.w], ev = (w.evidence || []).find(r => r.tokenId === t.id) || {};
    return {w, in: live ? !!(e.wi && e.wi.in) : e.rc > .5, known: live ? !!e.wi : true, usd: live && e.wi && Number.isFinite(e.wi.usd) ? e.wi.usd : Number.isFinite(ev.open) ? ev.open : null};
  }).sort((a, b) => (a.w.rank || 9999) - (b.w.rank || 9999));
  return {live, at: c.at, L, in: L.filter(x => x.in), out: L.filter(x => x.known && !x.in)};
}
function nxUiTokHead(t) {
  const q = typeof nxMarket === "object" && nxMarket.quotes[nxMarketKey(t)] || {}, c = Number.isFinite(q.change24h) ? q.change24h : t.chg24, v = nxV3Value(t);
  return `<span class="nxui-th">${typeof nxLgImg === "function" ? nxLgImg(t) : ""}<b>${_(t.sym)}</b>${v > 0 ? `<em>${nxV3Usd(v)}</em>` : ""}${Number.isFinite(c) ? `<i class="${c >= 0 ? "up" : "dn"}">${nxPxPct(c)} ${nxUiT("in 24h", "em 24h")}</i>` : ""}</span>`;
}
// what the token is, in one line: the thesis we wrote, or what the robot read
function nxUiTokWhat(t) {
  if (typeof NXTH !== "object" || typeof nxTyThesis !== "function") return null;
  const k = nxThK(t);
  if (k && k.line) return {line: _(nxThL(k.line)), is: k.is ? _(nxThL(k.is)) : "", must: k.must ? _(nxThL(k.must)) : "", src: nxUiT("Written by NEXORA from the project's site", "Escrito pela NEXORA a partir do site do projeto") + (k.at ? " · " + nxThDay(k.at) : "") + nxUiT(" · not a recommendation", " · não é recomendação")};
  if (nxThWr(t) && !NXTH.d && !NXTH.bad) return {wait: 1};
  const y = nxTyThesis(t);
  return {line: y.line, how: y.how, must: y.must ? _(nxThL(y.must)) : "", src: y.src};
}
function nxUiTokLine(t) {
  const T = nxUiT, w = nxUiTokWhat(t), a = t.full || "";
  return `${_(nxNet(t.chain).n)} · ${nxV3Age(t.born)} ${T("old", "de vida")}${a ? ` · <button type="button" class="ca" data-ui="copy" data-v="${_(a)}" title="${T("Copy the contract address", "Copiar o endereço do contrato")}">${a.slice(0, 6)}…${a.slice(-4)} ⧉</button>` : ""}${w && w.line ? ` · <span class="wt">${w.line}</span>` : ""}`;
}
function nxUiTokChipsL(t) {
  const T = nxUiT, C = nxUiChecks(t), rj = nxV3Rej(t), R = nxUiReds(t), H = nxUiHolders(t), n = t.e.length, kn = H.in.length + H.out.length, W = nxUiTokW(t);
  const a = rj ? [rj.k === "obs" ? "care" : "no", rj.k === "obs" ? T("UNDER OBSERVATION", "EM OBSERVAÇÃO") : T("REJECTED", "REJEITADO")]
    : nxV3LiveFail(t) ? ["no", T("OUT OF THE FILTER[ NOW]", "FORA DO FILTRO[ AGORA]")]
    : nxV3Unseen(t) ? ["care", nxV3Unseen(t) === "wait" ? T("WAITING[ FOR THE LIVE LIST]{…}", "ESPERANDO[ A LISTA AO VIVO]{…}") : T("OFF THE LIST[ NOW]", "FORA DA LISTA[ AGORA]")]
    : [C.ok === C.n ? "ok" : "care", T(`[PASSED ]${C.ok} OF ${C.n} CHECKS`, `[PASSOU EM ]${C.ok} DE ${C.n}[ CHECAGENS]{ ✓}`)];
  const b = R.length ? ["no", T(`${R.length} RED ${R.length === 1 ? "FLAG" : "FLAGS"}[ TO READ]`, `${R.length} RED ${R.length === 1 ? "FLAG" : "FLAGS"}[ PARA LER]`)]
    : ["", nxUiRedsReady(t) ? T("NO RED FLAG[ FOUND SO FAR]", "[NENHUMA]{SEM} RED FLAG[ ACHADA ATÉ AGORA]") : T("READING[ THE RED FLAGS]…", "LENDO[ AS RED FLAGS]…")];
  const c = !n ? ["", T("NO[ TOP] WALLET[ TRADED IT]", "[NENHUMA CARTEIRA DO MAPA NEGOCIOU]{SEM CARTEIRAS}")]
    : H.live && kn ? ["bl", T(`${H.in.length} OF ${kn}[ TOP WALLETS${kn < n ? " READ" : ""} STILL] HOLD`, `${H.in.length} DE ${kn}[ CARTEIRAS DO MAPA${kn < n ? " LIDAS" : ""} AINDA] SEGURAM`)]
    : W.m ? ["bl", T(`${W.m}[ TOP] ${W.m === 1 ? "WALLET" : "WALLETS"}[ TRADED IT]`, `${W.m} ${W.m === 1 ? "CARTEIRA[ DO MAPA NEGOCIOU]" : "CARTEIRAS[ DO MAPA NEGOCIARAM]"}`) + (W.o ? T(`[ · +${W.o} UNDER OBSERVATION]`, `[ · +${W.o} EM OBSERVAÇÃO]`) : "")]
    // (only wallets under observation traded it: they are not "of the map" yet)
    : ["bl", T(`${W.o} ${W.o === 1 ? "WALLET" : "WALLETS"}[ UNDER OBSERVATION TRADED IT]{ OBS}`, `${W.o} ${W.o === 1 ? "CARTEIRA" : "CARTEIRAS"}[ EM OBSERVAÇÃO ${W.o === 1 ? "NEGOCIOU" : "NEGOCIARAM"}]{ OBS}`)];
  return [[a, "checks"], [b, "flags"], [c, "hold"]];
}
// on the phone the three must fit in one row: the words in [brackets] are left out there, and the ones in {braces} only show there
function nxUiTokChips(t) {
  return nxUiTokChipsL(t).map(([x, v]) => `<button type="button" class="c ${x[0]}" data-ui="tgo" data-v="${v}">${x[1].replace(/\[([^\]]*)\]/g, "<i>$1</i>").replace(/\{([^}]*)\}/g, "<u>$1</u>")}</button>`).join("");
}
function nxUiTokActs(t) {
  const T = nxUiT, on = nxUiWatchOn(t), buy = nxV3BuyButton(t), can = /data-tr=/.test(buy);
  return `<button type="button" class="nxui-b" data-ui="twatch" aria-pressed="${on}">${on ? T("ALERT ON ✓", "ALERTA LIGADO ✓") : T("ALERT ME", "ME AVISE")}</button>`
    + (can ? `<button type="button" class="nxui-g nx-v3-shop" data-shop="${t.id}" data-tr="${t.id}" aria-haspopup="dialog">${T("BUY ▾", "COMPRAR ▾")}</button>` : buy ? buy.replace('class="nx-v3-shop', 'class="nxui-off nx-v3-shop') : "");
}
// under the chart: the red flags, what it does, who holds it
function nxUiTokBlocks(t) {
  const T = nxUiT, R = nxUiReds(t), src = c => c.live ? T("read by our robot", "lido pelo nosso robô") : c.src === "us" ? T("checked by NEXORA", "conferido pela NEXORA") : c.src === "dev" ? T("the dev says so", "o dev mesmo diz") : T("the project says so", "o projeto mesmo diz");
  const reds = R.length ? `<section class="nxui-bx rf" id="nxuirf"><h4>RED FLAGS<small>${R.length}</small></h4><ol>${R.slice(0, 4).map(c => `<li${c.al ? ' class="al"' : ""}>${_(c.live ? nxV3Up(c.t) : nxThL(c.t))}<small>${src(c)}</small></li>`).join("")}</ol>
      <button type="button" class="nxui-lk" data-thr>${R.length > 4 ? T(`AND ${R.length - 4} MORE · READ THEM ALL ›`, `E MAIS ${R.length - 4} · LER TODAS ›`) : T("READ THEM IN FULL ›", "LER POR INTEIRO ›")}</button></section>`
    : `<section class="nxui-bx nf" id="nxuirf"><h4>RED FLAGS</h4><p>${nxUiRedsReady(t) ? T("None found so far in what we read: the project's own site, the wallet of the dev and the contract. That is not the same as safe. ", "Nenhuma achada até agora no que lemos: o site do próprio projeto, a carteira do dev e o contrato. Isso não é o mesmo que seguro. ") + `<b>${T("Not checked:", "Não checado:")}</b> ${nxUiNotChecked(t)}`
      : T("Reading the project's site and what the wallet of the dev did…", "Lendo o site do projeto e o que a carteira do dev fez…")}</p></section>`;
  const w = nxUiTokWhat(t), hd = `<h4>${T("WHAT IT DOES", "O QUE ELE FAZ")}</h4>`;
  const what = !w ? "" : w.wait ? `<section class="nxui-bx wt">${hd}<p class="dim">${T("Reading…", "Lendo…")}</p></section>`
    : `<section class="nxui-bx wt">${hd}<p class="ld">${w.line}${w.is ? ` <span>${w.is}</span>` : ""}</p>${w.how || ""}${w.must ? `<p class="ms"><b>${T("What is missing:", "O que falta:")}</b> ${w.must}</p>` : ""}<p class="src">${w.src}</p><button type="button" class="nxui-lk" data-ui="ttab" data-v="t">${T("READ THE THESIS ›", "LER A TESE ›")}</button></section>`;
  const H = nxUiHolders(t), nm = x => x.w.off || !x.w.rank ? _(x.w.a) : "#" + x.w.rank, hh = `<h4>${T("WHO HOLDS IT", "QUEM SEGURA")}</h4>`;
  const who = !t.e.length ? `<section class="nxui-bx wh" id="nxuiwh">${hh}<p class="dim">${T("No wallet of the map traded it.", "Nenhuma carteira do mapa negociou ele.")}</p></section>`
    : `<section class="nxui-bx wh" id="nxuiwh">${hh}<p class="ln">${H.in.slice(0, 5).map(x => `<button type="button" data-open="w:${x.w.id}" data-nav>${nm(x)} ${H.live ? T("holds", "segura") : T("held", "segurava")}${x.usd ? " " + nxV3Usd(x.usd) : ""}</button>`).join("")}${H.in.length > 5 ? `<span>+${H.in.length - 5}</span>` : ""}${H.out.length ? `<span class="out">${H.out.length} ${T("sold", H.out.length === 1 ? "vendeu" : "venderam")}</span>` : ""}${H.in.length || H.out.length ? H.live && H.L.length > H.in.length + H.out.length ? `<span>${H.L.length - H.in.length - H.out.length} ${T("not read", H.L.length - H.in.length - H.out.length === 1 ? "não lida" : "não lidas")}</span>` : "" : `<span>${T("balances not read yet", "saldos ainda não lidos")}</span>`}</p>
      <small>${H.live ? T("Balances of the wallets of the map, read on the chain ", "Saldos das carteiras do mapa, lidos na blockchain ") + nxV3Mins(H.at) : T("From the last reading of the scores: it says nothing about now", "Da última leitura das notas: não diz nada sobre agora")}. ${T("What they did, not a signal.", "O que elas fizeram, não é sinal.")}</small><button type="button" class="nxui-lk" data-ui="tgo" data-v="wallets">${T("SEE EACH WALLET ›", "VER CADA CARTEIRA ›")}</button></section>`;
  return reds + what + who;
}
// the side of the page: the checks in groups, what was not checked, the step to the dev, and the numbers
function nxUiTokSide(t) {
  const T = nxUiT, C = nxUiChecks(t), rank = nxV3Rank(t), g = t.gate || {}, rj = nxV3Rej(t);
  const grp = G => {
    const bad = G.ok < G.rows.length, op = NXUI.ck && NXUI.ck[G.k] !== undefined ? NXUI.ck[G.k] : bad ? 1 : 0;
    return `<div class="g${bad ? " bad" : ""}${op ? " op" : ""}"><button type="button" data-ui="ck" data-v="${G.k}" data-o="${op ? 1 : 0}" aria-expanded="${!!op}"><i class="n">${G.ok} ${T("of", "de")} ${G.rows.length}</i><b>${G.n}</b><span>${_(G.rows.filter(r => !bad || !r.ok).map(r => nxUiCut(T(r.en, r.pt))).join(". "))}</span></button>
      ${op ? `<ul>${G.rows.map(r => `<li class="${r.ok ? "ok" : "no"}"><i aria-hidden="true">${r.ok ? "✓" : "✕"}</i>${_(T(r.en, r.pt))}</li>`).join("")}</ul>` : ""}</div>`;
  };
  const dev = typeof nxDvOk === "function" && nxDvOk(t);
  return `<div class="nxui-tk" data-noi18n><h3 id="nxuick">${T("CHECKS", "CHECAGENS")} · ${C.ok} ${T("OF", "DE")} ${C.n}</h3>
    ${nxV3RejBanner(t)}${typeof nxThAlarm === "function" ? nxThAlarm(t) : ""}
    <div class="nxui-cks">${C.G.map(grp).join("")}</div>
    <p class="nc"><b>${T("Not checked:", "Não checado:")}</b> ${nxUiNotChecked(t)}</p>
    ${dev ? `<button type="button" class="nxui-b dv" data-dv="${t.id}" aria-haspopup="dialog">${T("SEE WHAT THE DEV DID", "VER O QUE O DEV FEZ")}${nxDvBadge(t)}</button>` : ""}
    <p class="ob">${T("Observation only. Not approved and not a signal to buy.", "Só observação. Não aprovado e não é sinal de compra.")}</p>
    <div class="dt">${st(T("STATUS", "SITUAÇÃO"), `<span class="nx-v3-st">${rj ? rj.k === "obs" ? T("UNDER OBSERVATION", "EM OBSERVAÇÃO") : T("REJECTED", "REJEITADO") : nxV3Status(t)}</span>`)}
      ${rank ? st(T("PLACE ON THE LIST", "LUGAR NA LISTA"), "#" + rank + (nxV3Chosen(t) ? ` <small class="nx-v3-pick">${nxV3Chosen(t)}</small>` : "")) : ""}
      ${nxV3CatTags(t) !== "—" ? `<div class="kv nx-v3-mom"><b>${T("MOMENT", "MOMENTO")}</b><span>${nxV3CatTags(t)}</span></div>` : ""}
      ${nxV3FoundRows(t)}
      ${st(T("BUYS / SELLS · 1H", "COMPRAS / VENDAS · 1H"), nxV3Num(t.buys1) + " / " + nxV3Num(t.sells1))}
      ${Number.isFinite(t.dd) ? st(T("BELOW 72H TOP", "ABAIXO DO TOPO DE 72H"), nxV3Num(Math.max(0, t.dd), 1) + "%") : ""}
      ${Number.isFinite(t.ddl) ? st(T("BELOW ITS HIGHEST", "ABAIXO DO MÁXIMO"), nxV3Num(Math.max(0, t.ddl, t.dd || 0), 1) + "%") : ""}
      ${Number.isFinite(g.hc) && g.hc ? st(T("HOLDERS", "DONOS"), nxV3Num(g.hc)) : ""}
      <div class="nx-v3-act nx-v3-side">${nxV3Links(t, 1)}</div></div>
    ${nxMarketPanel(t)}</div>`;
}
// the head, the three lines and the blocks follow every reading of the page (nxThSync) and every drawing of the title (W)
function nxUiPut(el, h, k) { if (el && (NXUI["h" + k] !== h || !el.firstElementChild)) { NXUI["h" + k] = h; el.innerHTML = h; } }
function nxUiTok() {
  if (!nxUiTokOn() || !X("#nxuitk")) return;
  const t = se[ut.id], wide = innerWidth > 860, acts = nxUiTokActs(t);
  typeof nxThLoad === "function" && nxThLoad();
  wide && nxUiPut(X("#ttl"), nxUiTokHead(t), 1);
  wide && nxUiPut(X("#tsub"), nxUiTokLine(t), 2);
  X("#tsub").setAttribute("data-noi18n", "");
  nxUiPut(X("#nxuitk"), `<p class="ln">${nxUiTokLine(t)}</p><div class="ch">${nxUiTokChips(t)}</div>`, 3);
  nxUiPut(X("#nxuitb"), nxUiTokBlocks(t), 4);
  nxUiPut(X("#nxuitr"), acts, 5); nxUiPut(X("#nxuita"), acts, 6);
}
// a tap on one of the three lines goes to what it says
function nxUiTokGo(v) {
  const to = e => e && e.scrollIntoView({block: "center", behavior: j ? "auto" : "smooth"});
  if (v === "checks") return void to(X("#nxuick"));
  if (v === "flags") return void to(X("#nxuirf"));
  if (v === "wallets") return void to(X("[data-nx-v3-now]"));
  to(X("#nxuiwh"));
}

// ---- THE WALLET PROFILE (screen 03): one sentence first, the profit and the tokens in sight, WATCH as the main action, and what cannot be verified said
// out loud. The score is shown with the public facts of the record beside it, never its parts: how it is made stays internal.
function nxUiWalOn() { return NXUI.on && ut.view === "wallet" && !!ae[ut.id]; }
function nxUiWalMode() { return NXUI.wm === "profit" ? "profit" : "map"; }
// one sentence, from public facts only: how fast it trades, whether it is winning, how long its record is
function nxUiWalSay(w) {
  const T = nxUiT, k = typeof nxWiStyle === "function" ? nxWiStyle(w) : "", sh = nxUiShort(w), up = (w.rpnl || 0) > 0, n = w.closed || 0, wins = Number.isFinite(w.wr) && n ? Math.round(w.wr * n) : null;
  const who = k === "p" ? T("A patient trader", "Uma carteira paciente") : k ? T("A quick trader", "Uma carteira rápida") : T("A trader", "Uma carteira");
  const run = up ? (w.wr >= .6 ? T(" on a good run", " numa boa fase") : T(" in profit", " no lucro")) : T(" at a loss in these 30 days", " no prejuízo nesses 30 dias");
  const rec = sh ? T(", but the record is short.", ", mas o histórico é curto.") : T(`, with ${n} closed trades on record.`, `, com ${n} operações fechadas no histórico.`);
  const h = w.off ? T("Off the map: under observation.", "Fora do mapa: em observação.") : who + run + rec;
  const rows = typeof nxWcRows === "function" && nxV3Pos.data[w.id] ? nxWcRows(w).map(r => r[5]).filter(v => v > 0) : [], lo = Math.min(...rows), hi = Math.max(...rows);
  const d = [T(`${n} closed ${n === 1 ? "trade" : "trades"}`, `${n} ${n === 1 ? "operação fechada" : "operações fechadas"}`) + (wins === null ? "" : wins === n ? T(", all in profit", n === 1 ? ", no lucro" : ", todas no lucro") : T(`, ${wins} in profit`, `, ${wins} no lucro`)) + ".",
    rows.length > 1 ? T(`Buys of ${nxV3Usd(lo)} to ${nxV3Usd(hi)} each.`, `Compras de ${nxV3Usd(lo)} a ${nxV3Usd(hi)} cada.`) : "",
    k && Number.isFinite(w.hd) ? T(`It usually stays ${nxWiTook(w.hd)} in a token.`, `Costuma ficar ${nxWiTook(w.hd)} num token.`) : ""].filter(Boolean).join(" ");
  return {h, d};
}
function nxUiWalActs(w) {
  const T = nxUiT, on = nxUiWatchOn(w);
  return `<button type="button" class="nxui-b" data-ui="copy" data-v="${_(w.full)}">${T("COPY", "COPIAR")}</button><button type="button" class="nxui-g" data-ui="wwatch" aria-pressed="${on}">${on ? T("WATCHING ✓", "VIGIANDO ✓") : T("WATCH THIS WALLET", "VIGIAR ESTA CARTEIRA")}</button>`;
}
function nxUiWalSeg(mode) {
  const T = nxUiT;
  return `<div class="nxui-seg" role="group" aria-label="${T("What to show", "O que mostrar")}"><button type="button" data-ui="wm" data-v="map" aria-pressed="${mode === "map"}">${T("MAP OF LINKS", "MAPA DE LIGAÇÕES")}</button><button type="button" data-ui="wm" data-v="profit" aria-pressed="${mode !== "map"}">${T("PROFIT", "LUCRO")}</button></div>`;
}
// the profit of the 30 days, sale by sale (the curve of the wallet card), or only the switch when the map is on
function nxUiWalProfit(w, mode) {
  const T = nxUiT, has = typeof nxWcRows === "function", got = has && !!nxV3Pos.data[w.id], rows = got ? nxWcRows(w) : [], curve = got ? nxWcCurve(rows) : "", m = typeof nxWcMoney === "function" ? nxWcMoney(w) : null;
  const top = `<div class="hdr"><h4>${mode === "map" ? T("MAP OF LINKS", "MAPA DE LIGAÇÕES") : T("PROFIT, LAST 30 DAYS", "LUCRO, ÚLTIMOS 30 DIAS")}</h4>${nxUiWalSeg(mode)}</div>`;
  if (mode === "map") return `<section class="nxui-bx pf mp">${top}<p class="dim">${T("Its tokens around it and, further out, the other wallets of the map in those tokens. Tap a bubble to open it.", "Os tokens dela em volta e, mais longe, as outras carteiras do mapa nesses tokens. Toque numa bolha para abrir.")}</p></section>`;
  return `<section class="nxui-bx pf">${top}<div class="nums"><strong class="${nxWcTone(w.rpnl)}">${nxWcSigned(w.rpnl)}</strong>${m ? `<span><small>${T("HOLDS NOW", "TEM AGORA")}</small><b>${nxV3Usd(m.cash + (m.tokens || 0))}</b></span>` : ""}</div>
    ${curve || `<p class="dim">${!has ? "" : !got ? nxV3Pos.failed[w.id] ? T("Couldn't load the trades now.", "Não deu para carregar as operações agora.") : T("Loading trades…", "Carregando operações…") : T("Fewer than three sales in these 30 days: no curve to draw yet.", "Menos de três vendas nesses 30 dias: ainda não há curva para desenhar.")}</p>`}
    <p class="src">${T("Realized profit, sale by sale, after fees and gas.", "Lucro realizado, venda por venda, depois de taxas e gás.")}</p></section>`;
}
function nxUiWalTokens(w) {
  return typeof nxWcChart === "function" ? `<section class="nxui-bx tt"><h4>${nxUiT("TOKEN BY TOKEN", "TOKEN POR TOKEN")}</h4><div data-nx-wc-t="${w.id}">${nxWcChart(w)}</div></section>` : "";
}
function nxUiWalSide(w) {
  const T = nxUiT, sh = nxUiShort(w), last = typeof nxLvLast === "function" ? nxLvLast(w) : w.lastAt, note = typeof nxLvNote === "function" ? nxLvNote(w) : "";
  typeof nxWcRead === "function" && nxWcRead(w);
  return `<div class="nxui-sel nxui-wk" data-noi18n>
    <div class="hd">${nxUiFew(w) ? T("UNDER OBSERVATION · NO SCORE", "EM OBSERVAÇÃO · SEM NOTA") : "NEXORA SCORE" + (w.off ? "" : " · #" + w.rank)}</div>
    <div class="top">${nxUiRingH(w)}<div class="id">${nxUiTag(w)}<small>${nxUiFew(w) ? T("It is not on the map: its record does not reach the bar yet.", "Ela não está no mapa: o histórico ainda não alcança a régua.") : sh ? T(`A short record. Read it as early until it has ${NXUI.short} closed trades.`, `Histórico curto. Leia como cedo até ela ter ${NXUI.short} operações fechadas.`) : T("A record long enough to read.", "Histórico longo o bastante para ler.")}</small></div></div>
    <div class="hd">${T("ITS RECORD · 30 DAYS", "O HISTÓRICO DELA · 30 DIAS")}</div>
    ${nxUiBarsH(w)}${note}
    ${nxUiFew(w) ? "" : nxUiFive(1)}
    ${typeof nxWcVault === "function" ? `<div data-nx-wc="${w.id}">${nxWcVault(w)}</div>` : ""}
    <div class="cv"><b>${T("WHAT WE CANNOT VERIFY", "O QUE NÃO DÁ PARA VERIFICAR")}</b><p>${T("Whether this wallet acts alone. Public data does not show who is behind it.", "Se esta carteira age sozinha. Dado público não mostra quem está por trás dela.")}</p></div>
    <div class="dt">${st(T("NETWORKS", "REDES"), `<span class="nx-wc-net">${nxResearchNets(w)}</span>`)}
      ${w.ein && w.ein.length ? `<div class="kv nx-v3-mom"><b>${T(`EARLY IN (${nxNet(w.net).s.toUpperCase()} TOKENS THAT ROSE THE MOST)`, `ENTROU CEDO (TOKENS DA ${nxNet(w.net).s.toUpperCase()} QUE MAIS SUBIRAM)`)}</b><span>${w.ein.map(x => `<span class="nx-v3-ein">${_(x)}</span>`).join(" ")}</span></div>` : ""}
      ${typeof nxWiTag === "function" && nxWiStyle(w) ? st(T("STAYS", "FICA"), nxWiTag(w, 1)) : ""}
      ${st(T("LAST SIGN OF LIFE", "ÚLTIMO SINAL DE VIDA"), nxV3Ago(last))}
      ${w.swapAt ? st(T("ENTERED THE MAP", "ENTROU NO MAPA"), nxV3Mins(w.swapAt)) : w.seenAt ? st(T("READ AGAIN", "LIDA DE NOVO"), nxV3Mins(w.seenAt)) : ""}</div>
    ${(w.e || []).length ? "" : `<p class="nt">${T("None of its tokens passes the NEXORA filter right now, so the map shows no token.", "Nenhum token dela passa no filtro da NEXORA agora, então o mapa não mostra token.")}</p>`}
    <p class="nt">${T("Watchlist, not approved. Profit after fees and gas.", "Em observação, não aprovada. Lucro depois de taxas e gás.")}</p></div>`;
}
function nxUiWal() {
  if (!nxUiWalOn() || !X("#nxuitk")) return;
  const w = ae[ut.id], T = nxUiT, wide = innerWidth > 860, mode = nxUiWalMode(), say = nxUiWalSay(w), acts = nxUiWalActs(w);
  const nets = (typeof nxV3NtOf === "function" ? nxV3NtOf(w) : [w.net]).map(k => nxNet(k).s), list = nets.length > 1 ? nets.slice(0, -1).join(", ") + T(" and ", " e ") + nets[nets.length - 1] : nets[0] || "";
  wide && nxUiPut(X("#ttl"), `<span class="nxui-th wl"><b>${_(w.a)}</b></span>`, 1);
  wide && nxUiPut(X("#tsub"), `<button type="button" class="ca" data-go>${ut.list === "tokens" ? "Top Tokens" : T("Top Wallets", "Carteiras")}</button> › ${w.off ? T("under observation", "em observação") : T("Wallet #", "Carteira nº ") + w.rank} · ${T("active on ", "ativa em ")}${_(list)}`, 2);
  X("#tsub").setAttribute("data-noi18n", "");
  nxUiPut(X("#nxuitk"), `<div class="nxui-say"><span class="f" aria-hidden="true"><img src="${NXUIC.art}" alt="" decoding="async"></span><p><b>${say.h}</b><span>${say.d}</span></p></div>`, 3);
  nxUiPut(X("#nxuitb"), nxUiWalProfit(w, mode), 4);
  nxUiPut(X("#nxuitc"), nxUiWalTokens(w), 7);
  nxUiPut(X("#nxuitr"), acts, 5); nxUiPut(X("#nxuita"), acts, 6);
}

// ---- THE DEV WALLET (screen 06): one sentence first. The verdict is the one the map itself gives (nxDvChips), and the facts are the ones it already counts
// (nxDvFacts): nothing is judged twice. It shows together with the verdict label, when the checking of the sales ends.
function nxUiDevSay(m) {
  if (!NXUI.on) return "";
  const T = nxUiT, f = nxDvFacts(m), now = m.now || {}, v = /data-res="(\w+)"[\s\S]*?<span class="b">([^<]*)<\/span>/.exec(nxDvChips(m)) || [], ok = v[1] === "ok";
  const side = (m.side || []).filter(x => x.via !== "bot" && x.via !== "named").length;
  const head = ok ? T("This dev has never sold.", "Este dev nunca vendeu.") : nxV3Up(String(v[2] || "").replace(/^[^A-Za-zÀ-ú]+/, "").toLowerCase()) + ".";
  const d = [f.burnall ? T("Burned all the tokens it kept.", "Queimou todos os tokens que tinha.") : f.burn ? T("Burned part of the tokens.", "Queimou parte dos tokens.") : "",
    // dust left after burning everything is not said as "holds": the burn line already told it
    now.pct >= .01 || now.pct && !f.burnall ? T(`Holds ${nxDvPct(now.pct)} of the supply now.`, `Segura ${nxDvPct(now.pct)} da oferta agora.`) : f.burnall ? "" : T("Holds no token now.", "Não tem o token agora."),
    side ? f.side ? T(`${side} side ${side === 1 ? "wallet" : "wallets"}, and a sale came from there.`, `${side} ${side === 1 ? "carteira lateral" : "carteiras laterais"}, e uma venda saiu de lá.`) : T(side === 1 ? "One side wallet, which never sold." : `${side} side wallets, none sold.`, side === 1 ? "Uma carteira lateral, que nunca vendeu." : `${side} carteiras laterais, nenhuma vendeu.`) : "",
    f.serial ? T("The money came from a wallet that launched other tokens.", "O dinheiro veio de uma carteira que já lançou outros tokens.") : "",
    f.lock && ok ? T("Sent tokens to a contract, which is not a sale.", "Mandou tokens para um contrato, o que não é venda.") : ""].filter(Boolean).slice(0, 3).join(" ");
  return `<div class="nxui-say nxui-dvs ${ok ? "ok" : "bad"}" data-noi18n><span class="f" aria-hidden="true"><img src="${NXUIC.art}" alt="" decoding="async"></span><p><b class="a">${T("Checking the sales of the dev…", "Checando as vendas do dev…")}</b><b class="b">${_(head)}</b><span>${_(d)}</span></p></div>`;
}
// the long log: the first moments, and the rest one tap away
function nxUiDevMore(n) { return NXUI.on && n > 6 ? `<button type="button" class="nxui-lk nxui-dvm" data-noi18n>${nxUiT(`SHOW ALL ${n} MOVES ›`, `VER AS ${n} MOVIMENTAÇÕES ›`)}</button>` : ""; }

// next to a dev that never sold, what a bad one looks like: the free case of the MANDY FILES, with the numbers of its own file (NXUIC.bad, from the build)
function nxUiDevBad(m) {
  const c = NXUIC.bad, f = NXUI.on && c && nxV3.mf && nxDvFacts(m);
  if (!f || f.bad || nxDv.t && (nxDv.t.k || nxDv.t.scan)) return "";
  return `<div class="nxui-dvb" data-noi18n><small>${nxUiT("WHAT A BAD ONE LOOKS LIKE", "COMO É UM RUIM")}</small><p>${nxUiT(`See a case where the dev sold ${c.pct}% in ${c.s} seconds.`, `Veja um caso em que o dev vendeu ${c.pct}% em ${c.s} segundos.`)}</p>
    <button type="button" class="nxui-lk" data-mf="${c.id}">${nxUiT(`READ CASE ${c.id} · FREE`, `LER O CASO ${c.id} · GRÁTIS`)} ›</button></div>`;
}

// ---- THE BUY MENU (screen 07): before the person leaves, what there is against the token, in one box
function nxUiBefore(t) {
  if (!NXUI.on || !t) return "";
  const T = nxUiT, R = nxUiReds(t), H = nxUiHolders(t), n = t.e.length, q = typeof nxMarket === "object" && nxMarket.quotes[nxMarketKey(t)] || {}, c = Number.isFinite(q.change24h) ? q.change24h : t.chg24, ready = nxUiRedsReady(t);
  if (!ready) { typeof nxThLoad === "function" && nxThLoad(); typeof nxTyLoad === "function" && nxTyLoad(t); }
  const pc = Number.isFinite(c) ? nxV3Num(Math.abs(c), Math.abs(c) >= 100 ? 0 : 1) + "%" : "";
  const L = [R.length ? T(`${R.length} red ${R.length === 1 ? "flag" : "flags"} to read.`, `${R.length} red ${R.length === 1 ? "flag" : "flags"} para ler.`) : ready ? T("No red flag found so far, which is not the same as safe.", "Nenhuma red flag achada até agora, o que não é o mesmo que seguro.") : T("Read the red flags first.", "Leia as red flags antes."),
    pc ? c < 0 ? T(`Value is down ${pc} in 24h.`, `O valor caiu ${pc} em 24h.`) : T(`Value is up ${pc} in 24h.`, `O valor subiu ${pc} em 24h.`) : "",
    H.live && H.out.length ? T(`${H.out.length} of ${n} top wallets already sold.`, `${H.out.length} de ${n} carteiras do mapa já ${H.out.length === 1 ? "vendeu" : "venderam"}.`) : ""].filter(Boolean);
  return `<div class="nxui-bf${R.length ? " rf" : ""}" data-noi18n><p><b>${T("Before you go", "Antes de ir")}</b>${L.join(" ")}</p><button type="button" data-bf="${t.id}">${T("READ", "LER")}</button></div>`;
}
// ---- PREMIUM (screen 07): free and premium side by side, and how it works in one line. No <table> here: the site hides every "tbody tr" until its own tables come in.
function nxUiPrem(why, free) {
  if (!NXUI.on) return "";
  const T = nxUiT, ok = "✓", no = "–", row = (k, a, b, c) => `<div class="r${why === k ? " hl" : ""}" role="row"><span role="cell">${a}</span><span role="cell">${b}</span><span role="cell">${c}</span></div>`;
  return `<div class="nxpr-pk nxui-pm" data-noi18n><div class="g" role="table"><div class="r h" role="row"><span></span><span role="columnheader">${T("FREE", "GRÁTIS")}</span><span role="columnheader">PREMIUM</span></div>
    ${row("", T("Mandy, tap a question", "Mandy, tocar numa pergunta"), ok, ok)}${row("type", T("Mandy, type anything", "Mandy, digitar o que quiser"), no, ok)}
    ${row("dev", T("Dev wallet maps", "Mapas da carteira do dev"), free, T("All", "Todos"))}${row("queue", T("Scan your own token or wallet", "Escanear o seu token ou carteira"), T("1 a day, wallet connected", "1 por dia, carteira conectada"), T("No limit", "Sem limite"))}
    ${typeof nxMfOpen === "function" ? row("files", "Mandy Files", T("free cases, rest preview", "casos grátis, prévia do resto"), T("All", "Todos")) : ""}</div>
    <p class="hw"><small>${T("HOW IT WORKS", "COMO FUNCIONA")}</small><span><b>1</b> ${T("Connect", "Conecte")}</span><span><b>2</b> ${T("We read your balance", "Lemos o seu saldo")}</span><span><b>3</b> ${T("Done. No payment, no signature.", "Pronto. Sem pagamento, sem assinatura.")}</span></p></div>`;
}

// ---- THE GUIDED TOUR in the new design: the same words, pointed at where each thing lives now (old = the place in the design of before).
function nxUiTourSel(k, old) {
  if (!NXUI.on) return old();
  const first = (...S) => { for (const s of S) { const a = nxrtQ(s); if (a.length) return a.slice(0, 1); } return []; };
  const net = () => { const a = nxrtQ('#nxuif [data-k="net"]'); return a.length ? [a[0].parentNode] : first("#nxuif"); };
  const r = k === "talk_btn" ? first("#mtopen", "#plinth") : k === "score_where" ? ut.view === "wallet" ? first("#side .nxui-sel .top") : []
    : k === "wallet_tokens" ? first("#nxuitc") : k === "net_label" ? net() : k === "trade_btn" ? first("#nxuitr .nx-v3-shop", "#nxuita .nx-v3-shop")
    : k === "status" ? first("#nxuil", "#nxuil2") : [];
  return r.length ? r : old();
}
// The tour talks about the maps. Before it lights a part, the page goes to the map where it is on a list, a profit chart or a price chart, as a tap
// would; when the tour closes, the page goes back to what the person had chosen (nxUiTourEnd).
function nxUiTourPre(k) {
  if (!NXUI.on) return;
  const v = ut.view, wake = () => { dispatchEvent(new Event("resize")); typeof nxCvWake === "function" && nxCvWake(600); };
  NXUI.tour = NXUI.tour || {mode: {...NXUI.mode}, wm: NXUI.wm};
  if (dt(v) && /^(map|tokens|tokens_map|sphere|map_controls)$/.test(k) && NXUI.mode[v] !== "map") { NXUI.mode[v] = "map"; NXUI.all = 0; nxUiBar(); nxV3Sections(); wake(); }
  if (v === "wallet" && nxUiWalMode() !== "map") { NXUI.wm = "map"; nxUiPages(); wake(); }
  if (v === "token") { const b = X('#nxpxs [data-px="0"]'); b && b.getAttribute("aria-pressed") !== "true" && b.click(); }
}
function nxUiTourEnd() {
  const T = NXUI.tour;
  if (!T) return;
  NXUI.tour = null; NXUI.mode = T.mode; NXUI.wm = T.wm;
  NXUI.on && (nxUiHead(), dt(ut.view) && nxV3Sections());
}
// for tests: light one target of the guided tour by its name (the tour must be open)
self.nxUiTour = k => { if (typeof nxrtShow !== "function") return null; try { nxrtStop(1); } catch (e) {} return nxrtShow(k, 0); };

// ---- the pages together: what the title, the clicks and the start of the page call
// where the person is, for the menu and for the bar of the phone: a token belongs to TOP TOKENS and a wallet to TOP WALLETS, wherever they came from
function nxUiAt() { return !NXUI.on ? ut.list : NXUI.pg && NXUI.pg.on ? NXUI.pg.on === "signals" ? "fomo" : "" : ut.view === "token" ? "tokens" : ut.view === "wallet" ? "wallets" : ut.list; }
function nxUiPages() {
  if (!NXUI.on || !X("#nxuitk")) return;
  const tok = nxUiTokOn(), wal = nxUiWalOn();
  nxUiHtml.classList.toggle("nxui-tok", tok); nxUiHtml.classList.toggle("nxui-wal", wal); nxUiHtml.classList.toggle("nxui-wmap", wal && nxUiWalMode() === "map");
  for (const id of ["nxuitk", "nxuitb", "nxuita", "nxuitr"]) X("#" + id).hidden = !(tok || wal);
  X("#nxuitc").hidden = !wal;
  tok ? nxUiTok() : wal && nxUiWal();
}
function nxUiPagesBoot() {
  const gw = X(".gwrap"), r = X(".tbar .r");
  if (!gw || X("#nxuitk")) return;
  const mk = id => { const e = document.createElement("div"); e.id = id; e.hidden = true; e.setAttribute("data-noi18n", ""); return e; };
  gw.before(mk("nxuitk")); gw.appendChild(mk("nxuitb")); gw.appendChild(mk("nxuitc")); gw.after(mk("nxuita"));
  r && r.appendChild(mk("nxuitr"));
  // the dev map and the buy menu keep their clicks to themselves: these two are heard on the way down
  document.addEventListener("click", e => {
    const m = e.target.closest && e.target.closest(".nxui-dvm"), b = e.target.closest && e.target.closest("#nxtr [data-bf]");
    if (m) { e.stopPropagation(); const tl = m.previousElementSibling; tl && tl.classList.add("all"); m.remove(); return; }
    if (!b) return;
    e.stopPropagation(); e.preventDefault();
    const id = b.dataset.bf; typeof nxTrX === "function" && nxTrX();
    if (se[id] && !(ut.view === "token" && ut.id === id)) P("t", id);
    setTimeout(() => nxUiTokGo("flags"), 420);
  }, true);
  // SEE ALL of the token by token, inside the new card (the card of before looks for its section)
  document.addEventListener("click", e => {
    const b = e.target.closest && e.target.closest("#nxuitc [data-nx-wc-all]");
    if (!b) return;
    e.stopPropagation();
    const id = b.dataset.nxWcAll, el = b.closest("[data-nx-wc-t]");
    NXWC.all = NXWC.all === id ? 0 : id; el.innerHTML = nxWcChart(ae[id]);
  }, true);
}
function nxUiPageClick(k, v, b, e) {
  const t = ut.view === "token" ? se[ut.id] : null, w = ut.view === "wallet" ? ae[ut.id] : null;
  if (k === "tgo") { nxUiTokGo(v); return true; }
  if (k === "ck") { NXUI.ck = NXUI.ck || {}; NXUI.ck[v] = b.dataset.o === "1" ? 0 : 1; X("#side").innerHTML = q(); return true; }
  if (k === "twatch") { t && (nxUiWatch(t), nxUiTok()); return true; }
  if (k === "wwatch") { w && (nxUiWatch(w), nxUiWal()); return true; }
  if (k === "wm") { if (nxUiWalMode() !== v) { NXUI.wm = v; i("metal"); nxUiPages(); v === "map" && (dispatchEvent(new Event("resize")), typeof nxCvWake === "function" && nxCvWake(600)); } return true; }
  if (k === "ttab") { if (typeof nxThShow === "function") { nxThShow(v); nxPxSync(); X("#g").parentElement.scrollIntoView({block: "start", behavior: "instant"}); } return true; }
  if (k === "copy") { navigator.clipboard && navigator.clipboard.writeText(v).then(() => typeof nxToast === "function" && nxToast(nxUiT("ADDRESS COPIED", "ENDEREÇO COPIADO")), () => {}); return true; }
  return false;
}

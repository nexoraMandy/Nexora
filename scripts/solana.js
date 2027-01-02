/*nx-so*/
// SOLANA ON THE SAME MAP (02/01/2027, the owner: "Coloque a Solana no mapa de bolhas e integre o robô da Solana ao site, não precisa deixar Solana separado já que tem filtros").
// The wallets and the tokens of Solana are in the lists everything reads (ee, te, ne), put there by the build (solana.py, join): one map, one order, and the filter of
// networks shows only Solana to who asks. Before (01/01) they were a world apart, with the tabs EVM | SOLANA. What is left here is what only Solana has: the words of
// its findings, the wallets under observation, how its list is made, and what Mandy says of an address of Solana.
// The wallets under observation (off: "few") stand around the tokens they traded, always; on the map of the wallets only with the filter of networks on Solana.
function nxSoFew() { return typeof NXUI === "object" && !!NXUI.on && !!NXUI.f && NXUI.f.net === "solana"; }
// one of them has a place on that map while the filter of networks is on Solana and it passes the other filters that are on (how long it stays, the short records)
function nxSoFewOn(w) {
  return !!w && w.off === "few" && nxSoFew() && !(typeof NXWI === "object" && NXWI && NXWI.f && typeof nxWiStyle === "function" && nxWiStyle(w) !== NXWI.f) && !(NXUI.f.e20 && typeof nxUiShort === "function" && nxUiShort(w));
}
// the words of the findings only Solana has
const NXSOW = {
  FREEZE_AUTHORITY: ["somebody can freeze your tokens", "alguém pode congelar seus tokens"],
  TAX_MODIFIABLE: ["the fee of every trade can be raised", "a taxa de cada troca pode ser aumentada"],
  TRANSFER_TAX_HIGH: ["every trade pays a high fee", "cada troca paga uma taxa alta"],
  OWNER_CAN_CHANGE_BALANCE: ["somebody can take tokens out of any wallet", "alguém pode tirar tokens de qualquer carteira"],
  TRANSFER_HOOK: ["another program decides if a transfer goes through", "outro programa decide se a transferência passa"],
  WHITELIST: ["new wallets start frozen: somebody decides who can trade", "carteira nova já nasce congelada: alguém decide quem pode negociar"],
  TRANSFER_PAUSABLE: ["somebody can stop every transfer", "alguém pode parar todas as transferências"],
  CONTRACT_UNREAD: ["the contract has a part we could not read", "o contrato tem uma parte que não deu para ler"],
  POOL_UNREAD: ["the pool could not be read", "não deu para ler o pool"],
  DRAWDOWN_UNREAD: ["the price history did not come", "o histórico de preço não veio"],
  SELL_TEST_UNREAD: ["the sale test did not finish", "o teste de venda não terminou"],
  DEEP_CHECK_ERROR: ["the dev moves too much to be read whole", "o dev se mexe demais para ser lido por inteiro"],
  UNREAD: ["the blockchain servers did not answer: read again later", "os servidores da blockchain não responderam: lido de novo depois"],
  DEV_UNKNOWN: ["nobody knows who launched it", "não dá para saber quem lançou"],
};
// the same reasons in the words of the map of the rejected (its table, NXRJW: how grave, two or three words under the bubble, one sentence in the
// card). Only the ones of the contract: a reading that did not come never sends a token there
const NXSOR = {
  OWNER_CAN_CHANGE_BALANCE: [2, "CAN TAKE TOKENS", "PODE TIRAR TOKENS", "Somebody can take the tokens out of any wallet.", "Alguém pode tirar os tokens de qualquer carteira."],
  FREEZE_AUTHORITY: [3, "CAN FREEZE YOU", "PODE CONGELAR", "Somebody can freeze the tokens in your wallet, and then you cannot sell.", "Alguém pode congelar os tokens da sua carteira, e aí você não vende."],
  WHITELIST: [3, "STARTS FROZEN", "NASCE CONGELADA", "A new wallet starts frozen: somebody decides who can trade.", "Carteira nova já nasce congelada: alguém decide quem pode negociar."],
  TRANSFER_HOOK: [3, "A PROGRAM DECIDES", "UM PROGRAMA DECIDE", "Another program decides whether each transfer goes through, and it can say no.", "Outro programa decide se cada transferência passa, e ele pode dizer não."],
  TAX_MODIFIABLE: [3, "FEE CAN RISE", "TAXA PODE SUBIR", "Somebody can raise the fee that every trade pays.", "Alguém pode aumentar a taxa que cada troca paga."],
  TRANSFER_TAX_HIGH: [3, "HIGH FEE", "TAXA ALTA", "Every trade pays a high fee.", "Cada troca paga uma taxa alta."],
};
// joined to the table of that map, when the map is on the page (the key rejeitados_mapa). Both pieces live in the same block of the page and
// the order of the two is not ours to choose: a table that is not ready yet throws, so this is tried when the page loads and again at each
// painting of the sections (writing the join next to the table broke the whole page: NXSOR was not ready there)
function nxSoRj() {
  try { if (typeof NXRJW === "object" && !nxSoRj.ok) { for (const c in NXSOR) NXRJW[c] || (NXRJW[c] = NXSOR[c]); nxSoRj.ok = 1; } } catch (e) {}
}
nxSoRj();
// what the map of the dev says of the EVM networks, in the words of this one
function nxSoSay(s) {
  return s.replace(/ETH, WETH (or|nem) /g, "SOL $1 ").replace(/WETH \/ /g, "").replace(/, WETH (and|e) /g, " $1 ").replace(/(^|[^$\w])W?ETH(?!\w)/g, "$1SOL").replace(/DeBank/g, "Solscan").replace(/ on Pons| na Pons/g, "");
}
// the legend of the map of the wallets gains the dashed bubble while the ones under observation are on it (the filter changes without the legend being written again)
function nxSoLegend() {
  const lg = X("#legend"), el = lg && lg.querySelector(".nxso-leg");
  if (!lg) return;
  if (!(ut.view === "wallets" && ee.some(nxSoFewOn))) { el && el.remove(); return; }
  el || lg.insertAdjacentHTML("beforeend", `<span class="nxso-leg" data-noi18n>${ct.obsw}${nxV3T("SMALL AND DASHED = UNDER OBSERVATION, NOT ON THE MAP YET", "PEQUENA E TRACEJADA = EM OBSERVAÇÃO, AINDA FORA DO MAPA")}</span>`);
}
// ---- an address of Solana in a text (base58, 32 to 44 letters; an EVM address is taken out first: its digits are base58 letters too)
function nxSoAddr(text) {
  return (String(text || "").replace(/0x[0-9a-fA-F]{40,64}/g, " ").match(/(?:^|[^1-9A-HJ-NP-Za-km-z])([1-9A-HJ-NP-Za-km-z]{32,44})(?![1-9A-HJ-NP-Za-km-z])/) || [])[1] || "";
}
// Mandy: what is on the site opens; what is not is told as it is: the scan queue still reads only the EVM networks
function nxSoAsk(question, show) {
  const text = String(question || ""), w = nxSoAddr(text);
  if (!w || typeof nxSecQ === "function" && nxSecQ(text.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "")) === 1) return false;      // how the score is made stays inside
  const t = te.find(x => x.full === w), a = ee.find(x => x.full === w);
  if (!t && !a) {
    show(nxV3T("That is a Solana address, and it is not on NEXORA yet. The scan queue reads the EVM networks for now; on Solana I still read one by one. You can look at it on the explorer.",
      "Esse é um endereço da Solana, e ele ainda não está na NEXORA. A fila do scan lê só as redes EVM por enquanto; na Solana eu ainda leio um por um. Dá para olhar ele no explorador."),
      {k: "links", links: [{href: "https://explorer.solana.com/address/" + w, l: "SOLANA EXPLORER ↗"}, {href: "https://dexscreener.com/solana/" + w, l: "DEX SCREENER ↗"}]});
    return true;
  }
  show(t ? nxV3TokenSummary(t) : nxResearchWalletSummary(a), t ? {k: "token", t} : {k: "wallet", w: a});
  return true;
}
// ---- what the page says of Solana, under the lists: the wallets under observation (with the wallets) and how its list is made (with the tokens)
function nxSoSections() {
  nxSoRj();
  const box = X("#secs"), m = nxV3 && nxV3.sol;
  nxSoLegend();
  if (!box || !m || !dt(ut.view)) return;
  if (ut.view === "wallets") {
    box.insertAdjacentHTML("beforeend", nxSoObs());
    const b = box.querySelector("[data-nxso-more]"); b && b.addEventListener("click", () => { box.querySelectorAll(".nxso-ob[hidden]").forEach(e => { e.hidden = false; }); b.remove(); });
  }
  if (ut.view === "tokens") box.insertAdjacentHTML("beforeend", nxSoHow());
}
function nxSoHow() {
  const m = nxV3.sol, big = Math.max(1, ...m.why.map(w => w[1])), on = te.filter(t => t.chain === "solana" && nxV3Rank(t)).length;
  const why = m.why.map(([c, n]) => `<li><span>${_(nxV3WhyText([c]))}</span><i style="--w:${Math.max(3, Math.round(100 * n / big))}%"></i><b>${nxV3Num(n)}</b></li>`).join("");
  return it(nxV3T("SOLANA · HOW ITS LIST IS MADE", "SOLANA · COMO A LISTA DELA É FEITA"),
    `<div class="nxso-how" data-nxso-how><ol><li><b>${nxV3Num(m.checked)}</b><span>${nxV3T("Solana tokens looked at", "tokens da Solana olhados")}</span></li><li><b>${nxV3Num(m.deep)}</b><span>${nxV3T("read one by one: contract, dev, side wallets, holders, pool, name", "lidos um a um: contrato, dev, carteiras laterais, donos, pool, nome")}</span></li><li class="ok"><b>${nxV3Num(m.passed)}</b><span>${nxV3T("passed everything", "passaram em tudo")}${on !== m.passed ? nxV3T(` · ${on} on the list now`, ` · ${on} na lista agora`) : ""}</span></li></ol>
    ${why ? `<h4>${nxV3T("WHY THE OTHERS STAYED OUT", "POR QUE OS OUTROS FICARAM DE FORA")}</h4><ul>${why}</ul><p class="note">${nxV3T("A token can stay out for more than one reason.", "Um token pode ficar de fora por mais de um motivo.")}</p>` : ""}
    <p class="note">${nxV3T("Solana starts small, on purpose: few wallets and few tokens, each one read to the end, and more little by little. The same filter as the other networks. No token is approved: it is a watchlist, not a recommendation.",
      "A Solana começa pequena, de propósito: poucas carteiras e poucos tokens, cada um lido até o fim, e mais aos poucos. O mesmo filtro das outras redes. Nenhum token está aprovado: é observação, não recomendação.")}</p></div>`);
}
// the wallets under observation: who traded the tokens of the map and is not on it. From the one with most of them down; what it did, and no score
function nxSoObs() {
  const L = ee.filter(w => w.off === "few" && (w.e || []).length), on = e => e.wi ? e.wi.in : e.rc > .5;
  if (!L.length) return "";
  const more = L.length > 12, row = (w, i) => `<div class="nxso-ob"${i >= 12 ? " hidden" : ""}><button type="button" data-open="w:${w.id}" data-nav><b>${_(w.a)}</b></button><span class="${w.rpnl > 0 ? "up" : ""}">${nxV3Pnl(w.rpnl)}</span><small>${nxV3Num(w.closed)} ${nxV3T("closed", "fechadas")}</small><p>${w.e.map(e => { const t = se[e.t]; return t ? `<button type="button" data-open="t:${t.id}" data-nav${on(e) ? ' class="in"' : ""}>${_(t.sym)}</button>` : ""; }).join("")}</p></div>`;
  return it(nxV3T("SOLANA · WALLETS UNDER OBSERVATION", "SOLANA · CARTEIRAS EM OBSERVAÇÃO"), `<p class="note">${nxV3T(`${L.length} Solana wallets traded tokens that passed the filter and are not on the map yet. Each one moves alone (no bot, no group) and is in profit, but its record does not reach the bar. On the map of a token they show up as OBS; on the map of the wallets, with the filter on Solana. It is no signal to buy.`,
    `${L.length} carteiras da Solana negociaram tokens que passaram no filtro e ainda não estão no mapa. Cada uma se mexe sozinha (sem robô, sem grupo) e está no lucro, mas o histórico não alcança a régua. No mapa de um token elas aparecem como OBS; no mapa das carteiras, com o filtro na Solana. Não é sinal de compra.`)}</p><div class="nxso-obs" data-nxso-obs>${L.map(row).join("")}</div>${more ? `<button type="button" class="nxso-more" data-nxso-more>${nxV3T("SHOW ALL", "MOSTRAR TODAS")} · ${L.length}</button>` : ""}`);
}
self.nxSoDbg = () => ({wallets: ee.filter(w => w.net === "solana" && !w.off).map(w => [w.id, w.rank, w.s]), few: ee.filter(w => w.off === "few").length, tokens: te.filter(t => t.chain === "solana").map(t => t.sym),
  list: nxV3RadarList(100).filter(t => t.chain === "solana").map(t => [t.sym, nxV3Rank(t)]), state: te.filter(t => t.chain === "solana").map(t => ({s: t.sym, a: t.full, r: nxV3Rank(t), w: nxV3Unseen(t), x: nxV3Rej(t) ? nxV3Rej(t).k || 1 : 0, bl: t.bl || 0, v3: t.v3 ? 1 : 0})), links: ne.filter(e => (ae[e.w] || {}).net === "solana").length, live: !!nxV3Base("solana"), fewOn: nxSoFew()});

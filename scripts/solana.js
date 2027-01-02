/*nx-so*/
// EVM | SOLANA (01/01/2027, the owner: "adicionar no site uma aba no mapa de tokens e no mapa de wallets chamada Solana e uma chamada EVM"). The same page for two worlds:
// the three lists everything reads (ee wallets, te tokens, ne links) hold one world at a time, and the switch above the map changes what is inside them. Nothing else has to know.
// The live robots of the site read the EVM networks: while Solana is on the map what they say waits, and is applied when the page goes back.
const NXSO = {w: "evm", box: {evm: null, sol: null}, el: null};
const nxSoIs = () => NXSO.w === "sol";
const nxSoE = k => nxSoIs() && NXSO.box.evm ? NXSO.box.evm[k] : k === "w" ? ee : k === "t" ? te : ne;          // the EVM lists, whichever world is on the map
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
// what the map of the dev says of the EVM networks, in the words of this one
function nxSoSay(s) {
  return s.replace(/ETH, WETH (or|nem) /g, "SOL $1 ").replace(/WETH \/ /g, "").replace(/, WETH (and|e) /g, " $1 ").replace(/(^|[^$\w])W?ETH(?!\w)/g, "$1SOL").replace(/DeBank/g, "Solscan").replace(/ on Pons| na Pons/g, "");
}
const nxSoAt = d => ((d.chain || d.net) === "solana") === nxSoIs();                    // does it belong to the world on the map?
const nxSoAll = k => { const b = NXSO.box, o = b.evm && nxSoIs() ? b.evm : b.sol, n = k === "t" ? "t" : "w"; return (k === "t" ? te : ee).concat(o ? o[n] : []); };
// ---- changing the world
function nxSoFill(a, L) { a.length = 0; for (const x of L) a.push(x); }
function nxSoPut(w) {
  if (w === NXSO.w || !NXSO.box[w]) return false;
  const was = NXSO.w, to = NXSO.box[w];
  NXSO.box[was] = {w: ee.slice(), t: te.slice(), n: ne.slice(), sig: nxV3TopSig, acc: nxV3Acc.ids};
  NXSO.w = w;
  nxSoFill(ee, to.w); nxSoFill(te, to.t); nxSoFill(ne, to.n);
  nxV3TopSig = to.sig || ""; nxV3Acc.ids = to.acc;
  // what other parts of the page keep about the lists: read again
  nxV3LiveSig = ""; nxV3WalletOf.by = null; nxV3RadarList.m = null; nxV3Map.at = 0; nxV3Map.sig = ""; NXRJ.at = 0; NXRJ.on = 0; NXWI.f = null;
  if (typeof nxTMdata === "function") nxTMdata.d = null;
  if (typeof NXSL === "object") NXSL.te = -1;
  document.documentElement.classList.toggle("nxso-on", w === "sol");
  return true;
}
// the live list of the world on the map (every 30 s with the activity of the site)
function nxSoLive() {
  nxV3ApplyTop();
  if (nxSoIs()) return;
  nxV3ApplyWallets();
  typeof nxLvSync === "function" && nxLvSync();
  typeof nxWiSync === "function" && nxWiSync();
}
// a token or a wallet of the other world is opened (a link, an answer of Mandy, the way back): its world comes with it
function nxSoFor(k, id) {
  const o = (k === "w" ? ae : se)[id];
  if (!o || !nxV3) return;
  const w = (o.chain || o.net) === "solana" ? "sol" : "evm";
  if (w !== NXSO.w && nxSoPut(w)) { ut.stack = []; nxV3Act.data && nxSoLive(); }
}
function nxSoGo(w) {
  if (!nxSoPut(w)) return;
  try { i("tick"); } catch (e) {}
  ut.stack = [];
  if (!dt(ut.view)) { ut.view = ut.list; ut.id = null; }
  if (nxV3Act.data) { nxSoLive(); nxV3LiveValues(); w === "evm" && nxV3AccSync(); }
  ut.sel = (ee[0] || {}).id || ut.sel;
  typeof nxCvWake === "function" && nxCvWake(900);
  NXvb = nxIV(ut.view); nxSetVB(); NXusr = 0;
  V(!0, !1);
  typeof nxLbGo === "function" && nxLbGo();
  nxV3OnMarket();
  nxMarketPoll();
}
function nxSoBoot() {
  NXSO.box.sol = {w: NXSOD.w, t: NXSOD.t, n: NXSOD.n};
  const h = location.hash.toLowerCase();
  if (h === "#solana" || h === "#solana-wallets" || h === "#solana-tokens") {
    if (nxSoPut("sol") && h === "#solana-tokens") { ut.view = ut.list = "tokens"; }
  }
}
// ---- Mandy: an address or a $symbol of Solana. What is on the map opens with its world; what is not is told as it is: the scan queue still reads only the EVM networks
function nxSoAsk(question, show) {
  const text = String(question || ""), w = (text.match(/(?:^|[^1-9A-HJ-NP-Za-km-z])([1-9A-HJ-NP-Za-km-z]{32,44})(?![1-9A-HJ-NP-Za-km-z])/) || [])[1];
  const s = w ? null : (text.match(/\$([A-Za-z0-9]{2,15})(?![\w])/) || [])[1], T = nxSoIs() ? te : NXSO.box.sol.t, W = nxSoIs() ? ee : NXSO.box.sol.w;
  if (!w && !s || typeof nxSecQ === "function" && nxSecQ(text.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "")) === 1) return false;      // how the score is made stays inside
  const same = t => t.sym.replace("$", "").toLowerCase() === s.toLowerCase();
  const t = w ? T.find(x => x.full === w) : nxSoE("t").some(same) && !nxSoIs() ? null : T.find(same), a = w && W.find(x => x.full === w);
  if (!t && !a) {
    if (!w) return false;
    show(nxV3T("That is a Solana address, and it is not on the Solana map of NEXORA yet. The scan queue reads the EVM networks for now; on Solana I still read one by one. You can look at it on the explorer.",
      "Esse é um endereço da Solana, e ele ainda não está no mapa da Solana da NEXORA. A fila do scan lê só as redes EVM por enquanto; na Solana eu ainda leio um por um. Dá para olhar ele no explorador."),
      {k: "links", links: [{href: "https://explorer.solana.com/address/" + w, l: "SOLANA EXPLORER ↗"}, {href: "https://dexscreener.com/solana/" + w, l: "DEX SCREENER ↗"}]});
    return true;
  }
  nxSoGo("sol");
  show(t ? nxV3TokenSummary(t) : nxResearchWalletSummary(a), t ? {k: "token", t} : {k: "wallet", w: a});
  return true;
}
// ---- the switch: beside the title on a computer, a row of its own under it on a phone
function nxSoTabs() {
  const bar = X(".tbar");
  if (!bar) return;
  if (!NXSO.el) {
    const el = NXSO.el = document.createElement("div");
    el.id = "nxso"; el.setAttribute("role", "tablist");
    el.innerHTML = '<button type="button" role="tab" data-so="evm"><i></i>EVM</button><button type="button" role="tab" data-so="sol"><i></i>SOLANA</button>';
    el.addEventListener("click", e => { const b = e.target.closest("[data-so]"); b && nxSoGo(b.dataset.so); });
    el.addEventListener("keydown", e => {
      if (e.key !== "ArrowLeft" && e.key !== "ArrowRight") return;
      e.preventDefault(); e.stopPropagation(); nxSoGo(e.key === "ArrowRight" ? "sol" : "evm"); el.querySelector('[aria-selected="true"]').focus();
    });
    bar.querySelector("div").insertAdjacentElement("afterend", el);
  }
  const on = dt(ut.view);
  NXSO.el.hidden = !on;
  // no wallet reached the bar yet: the map says so instead of staying empty without a word
  let none = X("#nxso-none"); const fig = X(".fig");
  if (!none && fig) { none = document.createElement("p"); none.id = "nxso-none"; fig.appendChild(none); }
  const empty = nxSoIs() && ut.view === "wallets" && !nxV3In().length;
  if (none) { none.hidden = !empty; empty && (none.textContent = nxSoRead()); }
  document.documentElement.classList.toggle("nxso-zero", empty);
  NXSO.el.setAttribute("aria-label", nxV3T("Network of the map", "Rede do mapa"));
  NXSO.el.querySelectorAll("[data-so]").forEach(b => { const a = b.dataset.so === NXSO.w; b.setAttribute("aria-selected", a); b.tabIndex = a ? 0 : -1; });
}
// ---- what the page says in the Solana world
function nxSoBar() {
  const m = NXSOD.m, l = nxV3Base("solana"), at = l ? l.at : Date.parse(m.at) / 1e3;
  return `<div class="nx-v3-live${l ? "" : " off"}"><div class="nx-v3-lh"><b>${l ? '<i class="dot" aria-hidden="true"></i>' : ""}${nxV3T("SOLANA", "SOLANA")}</b><span>${l ? nxV3T("quotes every 10 s · last full reading", "cotação a cada 10 s · última leitura completa") : nxV3T("the list of the last reading", "a lista da última leitura")} · ${nxV3Mins(at)}</span></div></div>`;
}
function nxSoFeed() {
  return `<p class="note">${nxV3T("The live reading of the wallets is on the EVM networks for now. What this wallet did is in its last full reading, above.", "A leitura ao vivo das carteiras é só nas redes EVM por enquanto. O que esta carteira fez está na última leitura completa, acima.")}</p>`;
}
function nxSoSide(radar) {
  const m = NXSOD.m, day = t => `<i class="nx-dt" style="font-style:normal">${nxResearchTime(Date.parse(t) / 1000)}</i>`;
  return `<h3>${nxV3T("SOLANA RADAR", "RADAR DA SOLANA")}</h3>
    ${st(nxV3T("WALLETS ON THE MAP", "CARTEIRAS NO MAPA"), nxV3In().length, 1)}
    ${m.near ? st(nxV3T("UNDER OBSERVATION", "EM OBSERVAÇÃO"), nxV3Num(m.near)) : ""}
    ${st(nxV3T("WALLETS READ", "CARTEIRAS LIDAS"), nxV3Num(m.read))}
    ${st(nxV3T("TOKENS ON THE MAP", "TOKENS NO MAPA"), radar)}
    ${st(nxV3T("TOKENS LOOKED AT", "TOKENS OLHADOS"), nxV3Num(m.checked))}
    ${st(nxV3T("READ ONE BY ONE", "LIDOS UM A UM"), nxV3Num(m.deep))}
    ${st(nxV3T("LINKS", "LIGAÇÕES"), nxV3Num(ne.length))}
    ${m.scoresAt ? st(nxV3T("SCORES FROM", "NOTAS DE"), day(m.scoresAt)) : ""}
    ${st(nxV3T("FILTER FROM", "FILTRO DE"), day(m.at))}
    <p class="note">${nxV3T("Solana starts small, on purpose: few wallets and few tokens, each one read to the end, and more little by little. No token is approved: it is a watchlist, not a recommendation.",
      "A Solana começa pequena, de propósito: poucas carteiras e poucos tokens, cada um lido até o fim, e mais aos poucos. Nenhum token está aprovado: é observação, não recomendação.")}</p>`;
}
// the boards of the robots that only read the EVM networks leave the page, and the reading of Solana says what it did
function nxSoSections() {
  if (!dt(ut.view)) return;
  const box = X("#secs"), m = NXSOD.m, none = X("#nxso-none");
  if (none && !none.hidden) none.textContent = nxSoRead();      // the language may have changed
  for (const q of ["[data-nx-v3-feed]", "[data-nx-v3-p2]", "[data-nx-v3-rej]", "[data-nx-v3-rot]", "[data-nx-lv]"]) { const e = box.querySelector(q), s = e && e.closest(".sec"); s && s.remove(); }
  const note = box.querySelector(".sec .note"), big = Math.max(1, ...m.why.map(w => w[1]));
  if (ut.view === "wallets" && note && /wallets checked|carteiras analisadas/.test(note.textContent)) note.textContent = nxSoRead();
  const old = [...box.querySelectorAll(".sec .note")].find(n => /wallets checked|carteiras analisadas/.test(n.textContent)); if (old) old.textContent = nxSoRead();
  if (!nxV3In().length && ut.view === "wallets") { const t = [...box.querySelectorAll(".sec")].find(s => s.querySelector("table") && !s.querySelector("[data-nx-v3-radar]")); t && (t.querySelector(".scroll") || {remove() {}}).remove(); }
  const why = m.why.map(([c, n]) => `<li><span>${_(nxV3WhyText([c]))}</span><i style="--w:${Math.max(3, Math.round(100 * n / big))}%"></i><b>${nxV3Num(n)}</b></li>`).join("");
  if (ut.view === "wallets") {
    box.insertAdjacentHTML("beforeend", nxSoObs());
    const b = box.querySelector("[data-nxso-more]"); b && b.addEventListener("click", () => { box.querySelectorAll(".nxso-ob[hidden]").forEach(e => { e.hidden = false; }); b.remove(); });
  }
  box.insertAdjacentHTML("beforeend", it(nxV3T("HOW THE SOLANA LIST IS MADE", "COMO A LISTA DA SOLANA É FEITA"),
    `<div class="nxso-how"><ol><li><b>${nxV3Num(m.checked)}</b><span>${nxV3T("tokens looked at", "tokens olhados")}</span></li><li><b>${nxV3Num(m.deep)}</b><span>${nxV3T("read one by one: contract, dev, side wallets, holders, pool, name", "lidos um a um: contrato, dev, carteiras laterais, donos, pool, nome")}</span></li><li class="ok"><b>${nxV3Num(m.passed)}</b><span>${nxV3T("passed everything", "passaram em tudo")}</span></li></ol>
    ${why ? `<h4>${nxV3T("WHY THE OTHERS STAYED OUT", "POR QUE OS OUTROS FICARAM DE FORA")}</h4><ul>${why}</ul><p class="note">${nxV3T("A token can stay out for more than one reason.", "Um token pode ficar de fora por mais de um motivo.")}</p>` : ""}</div>`));
}
// the wallets under observation: who traded the tokens of the map and is not on it. From the one with most of them down; what it did, and no score
function nxSoObs() {
  const L = ee.filter(w => w.off === "few" && (w.e || []).length), on = e => e.wi ? e.wi.in : e[3] === 1;
  if (!L.length) return "";
  const more = L.length > 12, row = (w, i) => `<div class="nxso-ob"${i >= 12 ? " hidden" : ""}><button type="button" data-open="w:${w.id}" data-nav><b>${w.a}</b></button><span class="${w.rpnl > 0 ? "up" : ""}">${nxV3Pnl(w.rpnl)}</span><small>${nxV3Num(w.closed)} ${nxV3T("closed", "fechadas")}</small><p>${w.e.map(e => { const t = se[e.t]; return t ? `<button type="button" data-open="t:${t.id}" data-nav>${_(t.sym)}</button>` : ""; }).join("")}</p></div>`;
  return it(nxV3T("WALLETS UNDER OBSERVATION", "CARTEIRAS EM OBSERVAÇÃO"), `<p class="note">${nxV3T(`${L.length} wallets traded tokens that passed the filter and are not on the map yet. Each one moves alone (no bot, no group) and is in profit, but its record does not reach the bar. On the map of a token they show up as OBS. It is no signal to buy.`,
    `${L.length} carteiras negociaram tokens que passaram no filtro e ainda não estão no mapa. Cada uma se mexe sozinha (sem robô, sem grupo) e está no lucro, mas o histórico não alcança a régua. No mapa de um token elas aparecem como OBS. Não é sinal de compra.`)}</p><div class="nxso-obs">${L.map(row).join("")}</div>${more ? `<button type="button" class="nxso-more" data-nxso-more>${nxV3T("SHOW ALL", "MOSTRAR TODAS")} · ${L.length}</button>` : ""}`);
}
function nxSoRead() {
  const m = NXSOD.m, on = nxV3In().length;
  return on ? nxV3T(`${on} of ${nxV3Num(m.read)} Solana wallets read over 30 days. Bots, coordinated groups, snipers and losing wallets were taken out.`, `${on} de ${nxV3Num(m.read)} carteiras da Solana lidas em 30 dias. Robôs, grupos coordenados, snipers e carteiras no prejuízo ficaram de fora.`)
    : !m.read ? nxV3T("The Solana wallets are being read now, one by one, over 30 days. Each one enters here when it reaches the bar: the same as on the EVM map.", "As carteiras da Solana estão sendo lidas agora, uma a uma, em 30 dias. Cada uma entra aqui quando alcança a régua: a mesma do mapa EVM.")
    : nxV3T(`${nxV3Num(m.read)} Solana wallets were read and none reached the bar yet. The bar is the same as on the EVM map, and it does not go down to fill the map.`, `${nxV3Num(m.read)} carteiras da Solana foram lidas e nenhuma alcançou a régua ainda. A régua é a mesma do mapa EVM, e não desce para encher o mapa.`);
}
self.nxSoDbg = () => ({w: NXSO.w, now: [ee.length, te.length, ne.length], evm: NXSO.box.evm && [NXSO.box.evm.w.length, NXSO.box.evm.t.length], sol: [NXSOD.w.length, NXSOD.t.length, NXSOD.n.length], list: nxV3RadarList(50).map(t => t.sym), map: nxV3MapList().length});

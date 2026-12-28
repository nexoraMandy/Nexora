// THE REJECTED TOKENS ON THE MAP (28/12/2026, the owner: "eu quero que eles apareçam no mapa, mesmo estando rejeitados. Nem que seja outra aba, porque eu quero que as pessoas
// vejam os tokens rejeitados… Não que eles fiquem muito tempo, pelo menos 24 horas"). A switch on TOP TOKENS: ON THE LIST | REJECTED. On the second one the same map turns red,
// with the reason under each bubble; a tap opens the token at its reasons, one card each, with the dev map beside them.
// Who is there: every token of the site that was refused in the last `day`, and never fewer than `min` (the latest ones). Not there: a token that only grew past the size of
// this list (it is no example of a bad one) and one only under observation (nothing against it, it stays on the map of the list).
const NXRJ = {on: 0, el: null, h: "", last: "", at: 0, list: []}, NXRJK = {day: 86400, min: 8, max: 26, scan: 8, fp: 1.2, fs: 1.1, f2: .92};
// what each reason is called: [how grave (1 = the worst), under the bubble (EN, PT), in the card (EN, PT)]. Never a limit of the filter that is not already on the page.
const NXRJW = {
  DEV_REMOVED_LIQUIDITY: [1, "TOOK THE LIQUIDITY", "TIROU A LIQUIDEZ", "The dev took money out of the pool. Without it, whoever holds the token has nowhere to sell.", "O dev tirou dinheiro do pool. Sem ele, quem tem o token não tem para onde vender."],
  DEV_SOLD: [1, "DEV SOLD", "O DEV VENDEU", "Whoever launched it sold their own tokens. One sale is enough: the token never comes back to the list.", "Quem lançou vendeu os próprios tokens. Uma venda já basta: o token não volta mais para a lista."],
  HONEYPOT: [1, "HONEYPOT", "HONEYPOT", "Whoever buys it cannot sell.", "Quem compra não consegue vender."],
  CANNOT_SELL_ALL: [1, "CANNOT SELL ALL", "NÃO VENDE TUDO", "The contract does not let a holder sell everything.", "O contrato não deixa o dono vender tudo o que tem."],
  WALLETS_BLOCKED: [1, "BUYERS BLOCKED", "BLOQUEIA GENTE", "The contract keeps some of the buyers from selling.", "O contrato impede alguns compradores de vender."],
  SELL_GIVES_LITTLE: [1, "SALE GIVES NOTHING", "VENDA SEM RETORNO", "A sale gives back almost nothing of what went in.", "Uma venda quase não devolve o que entrou."],
  DEV_SIDE_WALLET_SOLD: [2, "SIDE WALLET SOLD", "LATERAL VENDEU", "A wallet that the dev fed, with money or with the token, sold. It counts as a sale by the dev.", "Uma carteira que o dev abasteceu, com dinheiro ou com o token, vendeu. Vale como venda do dev."],
  DEV_SIBLING_SOLD: [2, "TIED WALLET SOLD", "LIGADA VENDEU", "A wallet fed by the same one that paid the dev sold.", "Uma carteira abastecida por quem pagou o dev vendeu."],
  LINKED_TO_RUG: [2, "TIED TO A RUG", "LIGADO A UM RUG", "One of its wallets had already emptied the pool of another token.", "Uma das carteiras dele já tinha esvaziado o pool de outro token."],
  WALLET_FARM: [3, "WALLET FARM", "FAZENDA", "The buyers look like many, but their first money came from the same place.", "Os compradores parecem muitos, mas o primeiro dinheiro deles veio do mesmo lugar."],
  DEV_HOLDS_SUPPLY: [3, "DEV HOLDS TOO MUCH", "DEV SEGURA DEMAIS", "If the dev sells, there is no price that holds.", "Se o dev vender, não há preço que segure."],
  GROUP_HOLDS_SUPPLY: [3, "ONE GROUP HOLDS IT", "PRESO NUM GRUPO", "Wallets that act together hold too much of it. If they sell, the price falls.", "Carteiras que agem juntas seguram demais. Se venderem, o preço cai."],
  ONE_PAYER_HOLDS_SUPPLY: [3, "ONE PAID THEM ALL", "UM SÓ BANCOU", "It looks like many holders, but the decision to sell may be of one.", "Parecem muitos donos, mas a decisão de vender pode ser de um só."],
  SNIPER_HOLDS_SUPPLY: [3, "SNIPER INSIDE", "SNIPER DENTRO", "Whoever bought in the first minute still holds too much of it.", "Quem comprou no primeiro minuto ainda segura demais."],
  DEV_CONTROLS_LIQUIDITY: [3, "DEV HAS THE POOL", "DEV TEM O POOL", "The dev can take the money of the pool out at any moment.", "O dev pode tirar o dinheiro do pool a qualquer momento."],
  ISSUER_POWERS: [3, "ISSUER RULES IT", "EMISSOR MANDA", "Whoever issued it can pause it, block wallets or make more tokens.", "Quem emitiu pode pausar, bloquear carteiras ou criar mais tokens."],
  MINTABLE_BY_OWNER: [3, "OWNER CAN MINT", "DONO CRIA MAIS", "The owner can make new tokens and sell them.", "O dono pode criar tokens novos e vender."],
  TRANSFER_PAUSABLE: [3, "CAN BE PAUSED", "PODE SER PAUSADO", "Somebody can stop every transfer, and then nobody sells.", "Alguém pode parar todas as transferências, e aí ninguém vende."],
  UPGRADEABLE_PROXY: [3, "CONTRACT CHANGES", "CONTRATO MUDA", "Its contract can be swapped for another one after you buy.", "O contrato pode ser trocado por outro depois da compra."],
  X_GONE: [4, "X IS GONE", "O X SUMIU", "The account of the project no longer exists. A team that vanishes is a warning of its own.", "A conta do projeto não existe mais. Equipe que some já é um alerta."],
  SITE_GONE: [4, "SITE IS GONE", "O SITE SUMIU", "The website of the project is offline. A team that vanishes is a warning of its own.", "O site do projeto saiu do ar. Equipe que some já é um alerta."],
  DEV_SHARED_DEPLOYER: [5, "LAUNCH BOT", "ROBÔ LANÇOU", "It was launched by a wallet that launches token after token: nobody can say who the dev is.", "Foi lançado por uma carteira que lança um token atrás do outro: não dá para saber quem é o dev."],
  DEV_CLUSTER_TOO_WIDE: [5, "DEV SPREAD IT", "DEV ESPALHOU", "The dev spread the token over too many wallets to follow.", "O dev espalhou o token por carteiras demais para seguir."],
  WASH_TRADING: [5, "VOLUME BOT", "ROBÔ DE VOLUME", "The trades are tiny and endless: a robot making it look busy.", "As negociações são minúsculas e sem fim: um robô fingindo movimento."],
  PRICE_COLLAPSE: [6, "PRICE COLLAPSED", "DESPENCOU", "The price fell hard in a short time.", "O preço caiu forte em pouco tempo."],
  DRAWDOWN_ABOVE_MAX: [6, "FELL FROM THE TOP", "CAIU DO TOPO", "It lost most of what it was worth at its highest.", "Perdeu a maior parte do que valia no topo."],
  POOL_MONEY_LOW: [7, "POOL ALMOST EMPTY", "POOL QUASE VAZIO", "There is almost no money on the other side of the pool, whatever the screens show.", "Quase não há dinheiro do outro lado do pool, seja o que for que as telas mostrem."],
  LIQUIDITY_BELOW_MIN: [7, "LOW LIQUIDITY", "POUCA LIQUIDEZ", "With so little in the pool, any sale moves the price.", "Com tão pouco no pool, qualquer venda mexe no preço."],
  LIQUIDITY_TO_VALUATION_LOW: [7, "LOW LIQUIDITY", "POUCA LIQUIDEZ", "The pool is too small for what the token says it is worth.", "O pool é pequeno demais para o valor que o token diz ter."],
  VALUATION_BELOW_MIN: [8, "WORTH TOO LITTLE", "VALE MUITO POUCO", "Added up, all of it is worth too little to be on the list.", "Somado, ele inteiro vale pouco demais para estar na lista."],
  NO_BUYS_LAST_60_MIN: [8, "24 H, NO BUYS", "24 H SEM COMPRA", "Nobody bought it for a whole day.", "Ninguém comprou durante um dia inteiro."],
  NO_VOLUME_48H: [8, "48 H, NO BUYS", "48 H SEM COMPRA", "It was watched for two days and nobody bought it.", "Ficou dois dias em observação e ninguém comprou."],
  NO_TRADES_LAST_60_MIN: [8, "24 H, NO TRADES", "24 H PARADO", "Nobody bought or sold it for a whole day.", "Ninguém comprou nem vendeu durante um dia inteiro."],
  VOLUME_24H_LOW: [9, "NO VOLUME", "SEM VOLUME", "Too little money changed hands in a day.", "Pouco dinheiro trocou de mão em um dia."],
  LOW_ACTIVITY_6H: [9, "FEW TRADES", "POUCO NEGOCIADO", "Too few trades in a day.", "Poucas negociações em um dia."],
  FEW_TRADERS: [9, "FEW TRADERS", "POUCA GENTE", "Very few wallets trade it.", "Pouquíssimas carteiras negociam ele."],
  FEW_INDEPENDENT_SELLERS: [9, "FEW REAL SELLERS", "SEM VENDEDORES", "Too few people outside the dev's group managed to sell.", "Pouca gente de fora do grupo do dev conseguiu vender."],
  VALUATION_ABOVE_MAX: [10, "GREW TOO BIG", "CRESCEU DEMAIS", "This is no flaw: it grew past the size of the tokens that this list looks for.", "Isto não é defeito: ele passou do tamanho dos tokens que esta lista procura."]
};
for (const c of ["DEEP_TOO_WIDE", "DEEP_CHECK_TOO_WIDE"]) NXRJW[c] = NXRJW.DEV_CLUSTER_TOO_WIDE;
const NXRJ0 = [9, "DID NOT PASS", "NÃO PASSOU", "It no longer passes the filter of the list.", "Não passa mais no filtro da lista."];
const nxRjOf = t => { const r = t && nxV3Rej(t); return r && r.k !== "obs" ? r : null; };
// its reasons, the worst first. A day without a buy says it all: volume and number of trades do not need words of their own
function nxRjCodes(t) {
  const r = nxRjOf(t), dead = r && (r.why || []).includes("NO_BUYS_LAST_60_MIN");
  return r ? [...new Set(r.why || [])].filter(c => !(dead && /^(VOLUME_24H_LOW|LOW_ACTIVITY_6H|NO_TRADES_LAST_60_MIN|FEW_)/.test(c))).sort((a, b) => (NXRJW[a] || NXRJ0)[0] - (NXRJW[b] || NXRJ0)[0]) : [];
}
// the two or three words under the bubble. Whoever holds it: with the number, when it was read
function nxRjSay(t) {
  const c = nxRjCodes(t)[0], w = NXRJW[c] || NXRJ0, h = /_HOLDS_SUPPLY$/.test(c || "") && t.hd && (t.hd.it || [])[0];
  if (h && h.k === "PAYER" && h.of) return nxV3T(`1 PAID ${h.n} OF ${h.of}`, `1 BANCOU ${h.n} DE ${h.of}`);
  const who = h && h.now >= 1 && {DEV_GROUP: ["DEV HOLDS", "DEV SEGURA"], GROUP: ["GROUP HOLDS", "GRUPO SEGURA"], SNIPER: ["SNIPER HOLDS", "SNIPER SEGURA"]}[h.k];
  return who ? nxV3T(...who) + " " + Math.round(h.now) + "%" : nxV3T(w[1], w[2]);
}
// one card for each reason (token_thesis.js shows them); null = the token is not rejected
function nxRjWhy(t) {
  if (!nxRjOf(t)) return null;
  const C = nxRjCodes(t), H = nxV3Hands(t).map(nxV3Up); let held = 0;
  const L = C.map(c => {
    const w = NXRJW[c] || NXRJ0, own = /_HOLDS_SUPPLY$/.test(c) && H.length, words = nxV3Why[c] ? nxV3T(...nxV3Why[c]) : nxV3T("did not pass the filter", "não passou no filtro");
    if (own && held++) return null;                        // the wallets were already told, with their numbers
    return {src: "site", live: 1, t: own ? H.join(". ") : words, d: nxV3T(w[3], w[4])};
  }).filter(Boolean);
  return L.length ? L : [{src: "site", live: 1, t: nxV3T("did not pass the filter", "não passou no filtro"), d: nxV3T(NXRJ0[3], NXRJ0[4])}];
}
const nxRjCalm = t => { const r = nxRjOf(t); return !!r && nxV3Calm(r); };
const nxRjTab = t => nxRjCalm(t) ? nxV3T("WHY IT LEFT", "POR QUE SAIU") : "RED FLAG";
function nxRjHead(t) {
  const r = nxRjOf(t);
  return r ? `<div class="rjh${nxV3Calm(r) ? " calm" : ""}"><b>${nxV3T("REJECTED", "REJEITADO")}</b><span>${r.at ? nxV3Mins(r.at) + " · " : ""}${r.k === "perm" ? nxV3T("it never comes back", "não volta mais") : nxV3T("it may come back", "pode voltar")}</span>${typeof nxDvRadarBtn === "function" ? nxDvRadarBtn(t) : ""}</div>${nxRjArtOf(t)}` : "";
}
// ---- the ones somebody sent to the scan and that were refused (28/12/2026, the owner: "Aparecesse, porque eu queria que as pessoas soubessem porque foi rejeitado"). They were
// never on the list: on the map they carry the frame of the scan, and a tap opens the whole report of that scan. From GET /api/scan?passed=1 (api/_scan_refused.cjs).
// What the site itself says about a token comes first: one that is, or was, on the list never gets this mark.
const NXRF = {raw: null, by: new Map()};
function nxRjRef(L) {
  if (!Array.isArray(L)) return;
  const num = v => typeof v === "number" && Number.isFinite(v) ? v : null, code = c => /^[A-Z0-9_]{3,40}$/.test(c);
  NXRF.raw = L.filter(x => x && /^0x[0-9a-f]{40}$/.test(x.token) && num(x.at) && Array.isArray(x.why) && x.why.some(code) && NXNETS[x.ch]).slice(0, 12).map(x => ({token: x.token, sym: nxV3P2Sym(x.sym), ch: x.ch, at: x.at, id: /^[0-9a-f]{6,24}$/.test(x.id) ? x.id : null,
    why: x.why.filter(code).slice(0, 8), rj: x.rj ? 1 : 0, fdv: num(x.fdv), liq: num(x.liq), born: num(x.born), hd: x.hd && Array.isArray(x.hd.it) ? {lv: "refuse", it: x.hd.it.filter(h => h && num(h.now) !== null).slice(0, 3)} : null, wn: num(x.wn),
    wl: (Array.isArray(x.wl) ? x.wl : []).filter(w => Array.isArray(w) && /^0x[0-9a-f]{40}$/.test(w[0]) && NXRJR[w[1]]).slice(0, 24).map(w => [w[0], w[1], num(w[2]), w[3] ? 1 : 0, []])}));
  NXRF.by = new Map(NXRF.raw.map(x => [x.token, x])); NXRJ.at = 0; NXRJS.at = null;
}
function nxRjSent() {
  const now = Date.now() / 1000, out = [];
  for (const x of NXRF.raw || []) {
    if (out.length >= NXRJK.scan || now - x.at > NXRJK.day) continue;
    let t = te.find(o => o.full === x.token);
    if (t && !t.sr || nxV3P2.data && nxV3P2.data.some(o => o.token === x.token && o.at > x.at)) continue;
    if (!t) { t = nxV3Inject({token: x.token, sym: x.sym}, x.ch); if (!t) continue; Object.assign(t, {fdv: x.fdv || 0, liq: x.liq || 0, born: x.born || 0}); }
    t.sr = {id: x.id, r: {k: x.rj ? "perm" : "mkt", why: x.why, at: x.at, list: 0, sc: 1}}; t.hd = x.hd;
    out.push(t);
  }
  for (const t of te) if (t.sr && !out.includes(t)) t.sr.old = 1;
  return out;
}
const nxRjScan = t => t && t.sr ? t.sr.r : null;          // what the page says of it (nxV3Rej asks here first); gone as soon as the token gets on the list
// (the queue's own module comes into the page after this one, and its build step refuses a page that already says its name)
const nxRjOpen1 = id => { const t = se[id], q = self["NX" + "SC"]; if (!t || !t.sr || !q || !q.openQ) return false; q.openQ(t.sr.id || null); return true; };
// ---- the map
// a small frame on a computer does not hold all of them with their wallets and words: the ones with the least against them stay in the panel beside it only (a phone makes room)
function nxRjCap(W, H) { return W < 520 ? NXRJK.max : Math.max(8, Math.min(NXRJK.max, Math.floor(W * H / 16500))); }
function nxRjList(all) {
  const now = Date.now(), cap = L => { const n = NXCV.gw ? nxRjCap(NXCV.gw, NXCV.gh || 500) : L.length; return all || n >= L.length ? L : L.slice(0, n); };
  if (NXRJ.at && now - NXRJ.at < 300) return cap(NXRJ.list);
  const s = now / 1000, sent = nxRjSent(), was = nxV3RejList().filter(t => nxRjOf(t) && nxRjCodes(t).some(c => c !== "VALUATION_ABOVE_MAX")), day = was.filter(t => !(s - nxV3Rej(t).at > NXRJK.day));
  const g = t => (nxRjCalm(t) ? 100 : 0) + (NXRJW[nxRjCodes(t)[0]] || NXRJ0)[0];
  NXRJ.at = now;
  return cap(NXRJ.list = (day.length < NXRJK.min ? was.slice(0, NXRJK.min) : day.slice(0, NXRJK.max - sent.length)).concat(sent).sort((a, b) => g(a) - g(b) || (nxV3Rej(b).at || 0) - (nxV3Rej(a).at || 0) || (a.id < b.id ? -1 : 1)));
}
function nxRjOn() { return !!(NXRJ.on && ut.view === "tokens" && nxRjList().length); }
// how much the robot found on it, 0 to 1: who sold, the share that is in few hands and how many wallets are behind it. It is the size of the bubble
function nxRjBad(t) {
  const A = nxRjArc(t), L = nxRjWal(t), g = (NXRJW[nxRjCodes(t)[0]] || NXRJ0)[0];
  return Math.min(1, Math.max(L.some(w => w[3]) || g <= 2 ? .5 : 0, .55 * Math.min(1, (NXRJS.wn.get(t.full) || L.length) / 24) + (A ? Math.min(.6, A.pct / 60) : 0)));
}
function nxRjSize(t, i, n) { return (nxRjCalm(t) ? n <= 9 ? 28 : n <= 16 ? 24 : 20 : n <= 9 ? 36 : n <= 16 ? 30 : 25) * (.8 + .46 * nxRjBad(t)); }
// the ring around a token held by few: the part of the supply that is in those hands; when one wallet paid most of the big holders, one mark for each of them
function nxRjArc(t) {
  const h = /_HOLDS_SUPPLY$/.test(nxRjCodes(t)[0] || "") && t.hd && (t.hd.it || [])[0];
  if (!h || !(h.now >= 1)) return null;
  const col = NXRJR[h.k === "PAYER" ? "p" : h.k === "DEV_GROUP" ? "d" : "g"][0];
  return h.k === "PAYER" && h.of ? {pct: h.now, n: h.n, of: h.of, col} : {pct: Math.min(100, h.now), col};
}
function nxRjLw(t, f) { if (!NXCV.mc) return Math.max(String(t.sym).length * .5, nxRjSay(t).length * .46) * f + 8; return Math.max(nxCvMeas(String(t.sym), 1, 500, .05) * f, nxCvMeas(nxRjSay(t), 1, 500, .08) * NXRJK.f2 * f) + 8; }
// the room of the switch at the top of the frame: [width, height], kept free of bubbles
function nxRjRoom(W) { const e = NXRJ.el; return !e || e.hidden ? null : W < 520 ? [W, 54] : [(e.offsetWidth || 270) + 22, 56]; }
// ---- the wallets behind each one (the owner, the same day: "É pra ser um mapa de bolha… colocar as wallets junto também"): only the ones the robot read. Around the token,
// tied to it by a line: [address, role, % of the supply it holds, sold]. Roles: p = gave the first money to the others, d = launched it, g = of the group that holds it,
// s = fed by the dev, f = paid the dev. An address is not a person: the page says what the wallet did, never who it is.
const NXRJR = {p: ["#ffb347", "WALLET THAT PAID THE OTHERS", "CARTEIRA QUE BANCOU AS OUTRAS"], d: ["#ffd98f", "WALLET OF THE DEV", "CARTEIRA DO DEV"], g: ["#ff7f8c", "WALLET OF THE GROUP", "CARTEIRA DO GRUPO"],
  s: ["#93a6e6", "FED BY THE DEV", "ABASTECIDA PELO DEV"], f: ["#93a6e6", "PAID THE DEV", "MANDOU DINHEIRO AO DEV"]}, NXRJX = "#ff2d43";
const NXRJS = {t0: 0, tk: 0, art: null, sp: new Map(), m: new Map(), of: new Map(), wn: new Map(), at: null, hov: null, sel: null, card: null, dn: null};
const nxRjHash = q => { let h = 2166136261; for (let i = 0; i < q.length; i++) h = Math.imul(h ^ q.charCodeAt(i), 16777619); return (h >>> 0) / 4294967296; };
const nxRjCol = w => w[1] === "m" ? NXRJR.g[0] : w[3] ? NXRJX : NXRJR[w[1]][0];
function nxRjWal(t) {
  const D = nxV3Act.data;
  if (NXRJS.at !== D) {
    NXRJS.at = D; NXRJS.of = new Map(NXRF.by.size ? [...NXRF.by].map(([k, x]) => [k, x.wl]) : []); NXRJS.wn = new Map([...NXRF.by].map(([k, x]) => [k, x.wn || x.wl.length])); NXRJS.m.clear();
    const ord = w => w[1] === "p" ? 0 : w[1] === "d" ? 1 : w[3] ? 2 : w[1] === "g" ? 3 : 4;
    for (const k of ["top", "base", "ink"]) for (const x of (D && D[k] && D[k].rejected) || []) x && Array.isArray(x.wl) && NXRJS.wn.set(x.token, x.wn || x.wl.length) && NXRJS.of.set(x.token, x.wl.filter(w => NXRJR[w[1]]));
    for (const L of NXRJS.of.values()) L.sort((a, b) => ord(a) - ord(b) || (b[2] || 0) - (a[2] || 0));
  }
  return NXRJS.of.get(t.full) || [];
}
// their places around a token of radius r (px at the zoom the map opens with). The foot stays free: that is where the name and the reason go
function nxRjSats(t, r) {
  const W = nxRjWal(t), key = t.id + r.toFixed(1); let o = NXRJS.m.get(key);
  if (o) return o;
  const small = r < 24, u = Math.min(small ? 3.7 : 4.8, r * .2), more = Math.max(W.length, NXRJS.wn.get(t.full) || 0), L = more > 25 ? W.slice(0, 22).concat([["", "m", 0, 0, []]]) : W, pay = L.find(w => w[1] === "p"), R = L.filter(w => w !== pay), n = R.length, two = n > 9, n1 = two ? Math.floor(n * .42) : n, r0 = r + (nxRjArc(t) ? small ? 5 : 7 : 0) + (t.sr ? small ? 7 : 11 : 0), out = []; let ext = r0 + 4;
  const put = (w, a, d, q) => { out.push({w, a, d, r: q, h: nxRjHash(w[0])}); ext = Math.max(ext, d + q); };
  // each one takes an arc as wide as it is: the big ones (the dev, who sold) never sit on the small ones
  const size = w => w[1] === "m" ? small ? 7.5 : 9.5 : u * (w[1] === "d" ? 1.7 : w[3] && R.filter(q => q[3]).length < 8 ? 1.45 : 1) + Math.min(small ? 3 : 5.5, Math.sqrt(w[2] || 0) * (small ? .8 : 1.1)), ring = (Q, d0) => {
    const g = Q.map(w => size(w) + (two ? 1.2 : 5)), sum = g.reduce((x, y) => x + y, 0), full = two ? 238 : Math.min(238, sum * 2 / (r + 14) * 57.3), mid = two ? -90 : -90 + (nxRjHash(t.id + "x") - .5) * Math.max(0, 238 - full); let x = 0;
    Q.forEach((w, i) => { const h = nxRjHash(w[0]), q = size(w); put(w, (mid - full / 2 + (x + g[i] / 2) / sum * full + (h - .5) * (two ? 3 : 12)) * Math.PI / 180, d0 + q + h * (two ? 2.5 : 8), q); x += g[i]; });
  };
  // the dev and who sold on the outer ring of a large group, spread among the others
  const crowd = R.filter(w => w[3]).length > 7, big = two ? R.filter(w => w[1] === "d" || w[3] && !crowd) : [], end = R.filter(w => w[1] === "m"), rest = two ? R.filter(w => !big.includes(w) && !end.includes(w)) : R, inn = two ? rest.slice(0, n1) : rest, far = two ? rest.slice(n1) : [];
  big.forEach((w, i) => far.splice(Math.round((i + .5) / big.length * far.length * .5), 0, w));
  far.push(...(two ? end : []));
  ring(inn, r0 + (small ? 7 : 11)); far.length && ring(far, r0 + (small ? 7 : 11) + 2.7 * u + 4);
  pay && put(pay, (-90 + (nxRjHash(pay[0]) - .5) * 50) * Math.PI / 180, ext + u * 3, u * 2);
  o = {L: out, ext, more: more > 25 ? more - 22 : 0};
  NXRJS.m.set(key, o);
  return o;
}
// where each token goes: loose bubbles, never in rows. The worst (the largest) goes to the middle, and each of the others takes the nearest place to it where its wallets, its name
// and its reason fit without touching anybody. What a token takes up is three boxes: its wallets, itself and its words, so a small one can sit in the hollow beside the words of a large one
function nxRjBox(a, t) {
  const S = nxRjSats(t, a.r), g = (nxRjArc(t) ? 9 : 2) + (t.sr ? 7 : 0), top = S.L.reduce((m, q) => Math.max(m, q.r - Math.sin(q.a) * q.d), a.r + g), low = S.L.reduce((m, q) => Math.max(m, q.r + Math.sin(q.a) * q.d), 0), side = S.L.reduce((m, q) => Math.max(m, q.r + Math.abs(Math.cos(q.a) * q.d)), 0);
  a.up = top + 4; a.dn = a.r + g + a.lh + 4; a.hw = Math.max(a.lw / 2 + 3, side + 4, a.r + g);
  a.box = [[-a.r - g, -a.r - g, a.r + g, a.r + g], [-a.lw / 2 - 3, a.r + g - 1, a.lw / 2 + 3, a.dn]]; side && a.box.push([-side - 4, -a.up, side + 4, Math.max(low, 0) + 3]);
}
const nxRjHit = (a, x, y, b) => a.box.some(p => b.box.some(q => x + p[0] < b.x + q[2] && x + p[2] > b.x + q[0] && y + p[1] < b.y + q[3] && y + p[3] > b.y + q[1]));
const nxRjArea = A => A.reduce((x, a) => x + a.box.reduce((y, q) => y + (q[2] - q[0]) * (q[3] - q[1]), 0), 0);
function nxRjPut(A, W, H, N) {
  const t0 = performance.now(), slim = W < 520, tl = NXLK.tl, top = slim ? 58 : 6, cx = W / 2, cy = (H + top) / 2 - 6, R0 = A.map(a => a.r), ord = A.map((a, i) => i).sort((a, b) => R0[b] - R0[a] || a - b), P = [], st = slim ? 7 : 9;
  // the controls of the map are taken too: the switch, the zoom
  const wall = [{x: 0, y: 0, box: [slim ? [0, 0, W, top] : tl ? [0, 0, tl[0], tl[1]] : [0, 0, 1, 1]]}, {x: 0, y: H, box: [[0, slim ? -46 : -52, slim ? 178 : 196, 0]]}];
  for (let y = 0; y < H; y += st) for (let x = 0; x < W; x += st) { const h = nxRjHash(x + ":" + y); P.push([x + h * 5, y + (h * 97 % 1) * 5, Math.hypot((x - cx) / W, (y - cy) / H * .92) + h * .05]); }
  P.sort((a, b) => a[2] - b[2]);
  const inn = (a, x, y) => x - a.hw >= 2 && x + a.hw <= W - 2 && y - a.up >= 2 && y + a.dn <= H - 3, ok = (a, x, y, B) => inn(a, x, y) && !wall.some(w => nxRjHit(a, x, y, w)) && !B.some(b => nxRjHit(a, x, y, b));
  // what is taken, on a grid of 4 px added up from the corner: "is this box free" is four numbers, so trying thousands of places takes no time on a phone either
  const C = 4, gw = Math.ceil(W / C) + 1, gh = Math.ceil(H / C) + 1, on = new Uint8Array(gw * gh), sum = new Int32Array(gw * gh);
  const mark = (x, y, q) => { for (let v = Math.max(0, Math.floor((y + q[1]) / C)), v1 = Math.min(gh - 2, Math.ceil((y + q[3]) / C) - 1); v <= v1; v++) on.fill(1, v * gw + Math.max(0, Math.floor((x + q[0]) / C)), v * gw + Math.min(gw - 1, Math.max(0, Math.ceil((x + q[2]) / C)))); };
  const add = () => { for (let v = 1; v < gh; v++) { let r = 0; for (let u = 1; u < gw; u++) { r += on[(v - 1) * gw + u - 1]; sum[v * gw + u] = sum[(v - 1) * gw + u] + r; } } };
  const free = (x, y, q) => { const a = Math.max(0, Math.floor((x + q[0]) / C)), b = Math.max(0, Math.floor((y + q[1]) / C)), c = Math.min(gw - 1, Math.ceil((x + q[2]) / C)), d = Math.min(gh - 1, Math.ceil((y + q[3]) / C)); return !(sum[d * gw + c] - sum[b * gw + c] - sum[d * gw + a] + sum[b * gw + a]); };
  let f = 1, B;
  for (; f > .3; f -= .04) {
    A.forEach((a, i) => { a.r = R0[i] * f; nxRjBox(a, N[i].d); }); B = []; if (f > .36 && nxRjArea(A) > .74 * W * (H - top)) continue; on.fill(0); wall.forEach(w => mark(w.x, w.y, w.box[0])); add();
    if (ord.every(i => { const a = A[i], q = P.find(q => inn(a, q[0], q[1]) && a.box.every(z => free(q[0], q[1], z))); if (!q) return false; a.x = q[0]; a.y = q[1]; a.box.forEach(z => mark(a.x, a.y, z)); add(); B.push(a); return true; })) break;
  }
  if (B.length < A.length) A.forEach((a, i) => { if (!B.includes(a)) { a.x = Math.min(W - a.hw, Math.max(a.hw, W * nxRjHash(N[i].id))); a.y = Math.min(H - a.dn, Math.max(top + a.up, H * nxRjHash(N[i].id + "y"))); } });
  // then each one drifts away from its neighbours while there is room, so the whole of it breathes and fills the frame
  else for (let k = 0; k < 26; k++) for (const i of ord) {
    const a = A[i]; let fx = 0, fy = 0;
    for (const b of A) if (b !== a) { const dx = a.x - b.x, dy = a.y + (a.dn - a.up) / 2 - b.y - (b.dn - b.up) / 2, d = Math.hypot(dx, dy) || 1, q = 9e3 / (d * d); fx += dx / d * q; fy += dy / d * q; }
    const wl = a.x - a.hw, wr = W - a.x - a.hw, wt = a.y - a.up - (slim ? top : 0), wb = H - a.y - a.dn; fx += 60 / (wl + 9) - 60 / (wr + 9); fy += 60 / (wt + 9) - 60 / (wb + 9);
    const m = Math.hypot(fx, fy) || 1, u = Math.min(5, m), rest = A.filter(b => b !== a);
    for (const [x, y] of [[a.x + fx / m * u, a.y + fy / m * u], [a.x + fx / m * u, a.y], [a.x, a.y + fy / m * u]]) if (ok(a, x, y, rest)) { a.x = x; a.y = y; break; }
  }
  NXRJ.fit = [+f.toFixed(2), B.length, Math.round(performance.now() - t0)];
}
// on a phone the frame grows: with the switch the map of the list keeps the size it had, and the rejected ones need room for their wallets and reasons
function nxRjTall(f, n, on) {
  const nar = NXCV.nar || (NXCV.nar = matchMedia("(max-width:860px)")), W = f.clientWidth || 360;
  let h = 0;
  if (n && nar.matches) {
    h = 54;
    if (on) {
      const F = 9.5, B = nxRjList().map((t, i) => { const a = {r: nxRjSize(t, i, n) * .72, lh: 2.3 * F + 3, lw: nxRjLw(t, F)}; nxRjBox(a, t); return a; }), base = Math.max(360, Math.min(620, innerHeight - 262));
      h = Math.max(54, Math.round(nxRjArea(B) / W * 1.32 + 106 - base));
    }
  }
  if (NXRJ.tall === h) return;
  NXRJ.tall = h; f.classList.toggle("nxrj-t", !!h); f.style.setProperty("--nxrjh", h + "px"); nxCvSize();
}
// a wallet: a small lit sphere with a light that fades around it, drawn once for each colour
function nxRjSpr(col) {
  let v = NXRJS.sp.get(col); if (v) return v;
  const Z = 208, m = Z / 2, R = m / 2.6, rgb = col.match(/[0-9a-f]{2}/gi).map(h => parseInt(h, 16)), at = (f, a) => `rgba(${rgb.map(n => Math.round(f > 1 ? n + (255 - n) * (f - 1) : n * f)).join()},${a})`;
  v = document.createElement("canvas"); v.width = v.height = Z; const c = v.getContext("2d");
  let g = c.createRadialGradient(m, m, R * .9, m, m, m); g.addColorStop(0, at(1, .42)); g.addColorStop(.35, at(1, .16)); g.addColorStop(1, at(1, 0)); c.fillStyle = g; c.fillRect(0, 0, Z, Z);
  g = c.createRadialGradient(m - R * .34, m - R * .42, R * .05, m, m, R); g.addColorStop(0, at(1.82, 1)); g.addColorStop(.3, at(1.25, 1)); g.addColorStop(.72, at(.72, 1)); g.addColorStop(1, at(.34, 1));
  c.fillStyle = g; c.beginPath(); c.arc(m, m, R, 0, 6.2832); c.fill();
  c.strokeStyle = at(1.3, .85); c.lineWidth = 3.4; c.beginPath(); c.arc(m, m, R - 1.6, 0, 6.2832); c.stroke();
  NXRJS.sp.set(col, v); return v;
}
// a token that left: dark glass with the light on its edge, drawn once for each size. Strong red = a warning, dull red = the market stopped
const NXRJO = [["#2c0410", "#5c0a1c", "#a5142c", "#ee3a50", "#ffa3ab"], ["#1f161d", "#3b2a33", "#6a4f58", "#a67f88", "#e8cbcf"]];
function nxRjOrb(calm, rpx) {
  let b = 16; while (b < rpx && b < 512) b *= 2;
  const key = "o" + calm + b; let v = NXRJS.sp.get(key); if (v) return v;
  const C = NXRJO[calm], pad = Math.ceil(b * .06) + 2, Z = 2 * (b + pad), m = Z / 2, cv = document.createElement("canvas"); cv.width = cv.height = Z; const c = cv.getContext("2d");
  let g = c.createRadialGradient(m, m + b * .1, 0, m, m, b); [0, .5, .8, .95, 1].forEach((o, i) => g.addColorStop(o, C[i])); c.fillStyle = g; c.beginPath(); c.arc(m, m, b, 0, 6.2832); c.fill();
  c.save(); c.clip();
  // the light that comes back from below, and the window of light at the top
  g = c.createRadialGradient(m + b * .2, m + b * 1.12, 0, m + b * .2, m + b * 1.12, b); g.addColorStop(0, calm ? "rgba(232,203,207,.5)" : "rgba(255,120,130,.75)"); g.addColorStop(1, "rgba(255,90,105,0)"); c.fillStyle = g; c.fillRect(0, 0, Z, Z);
  c.translate(m, m - b * .5); c.rotate(-.22); c.scale(1, .52); g = c.createLinearGradient(0, -b * .78, 0, b * .62); g.addColorStop(0, "rgba(255,255,255,.62)"); g.addColorStop(.5, "rgba(255,255,255,.14)"); g.addColorStop(1, "rgba(255,255,255,0)");
  c.fillStyle = g; c.beginPath(); c.arc(0, 0, b * .68, 0, 6.2832); c.fill(); c.restore();
  c.lineWidth = Math.max(1, b * .035); g = c.createLinearGradient(0, m - b, 0, m + b); g.addColorStop(0, "rgba(255,238,240,.95)"); g.addColorStop(.45, calm ? "rgba(214,176,182,.5)" : "rgba(255,92,108,.75)"); g.addColorStop(1, calm ? "rgba(214,176,182,.8)" : "rgba(255,130,140,.95)");
  c.strokeStyle = g; c.beginPath(); c.arc(m, m, b - c.lineWidth / 2, 0, 6.2832); c.stroke();
  v = {cv, f: (b + pad) / b}; NXRJS.sp.set(key, v); return v;
}
// how far it has opened, for the k-th token of the map: the wallets come out of it, one token after the other
function nxRjOpen(T, k) { const p = j ? 1 : Math.max(0, Math.min(1, (T - NXRJS.t0 - 120 - k * 38) / 760)); return p >= 1 ? 1 : p; }
const nxRjBack = p => 1 + 2.1 * Math.pow(p - 1, 3) + 1.1 * Math.pow(p - 1, 2);
// one token with its wallets, around x0, y0. R = its radius on the screen, z = the zoom. Everything that moves is something that was read: a light runs from the wallet that paid
// to each one it paid, and from the dev to each one the dev fed; a wallet that sold sends out a ring
function nxRjPaint(c, t, Q, x0, y0, R, z, al, T, p, hit) {
  const A = nxRjArc(t), P = [], G = new Map(), o = nxRjBack(p), w1 = Math.min(1.7, z); if (al < .02) return P;
  c.lineCap = "round";
  if (A) {
    const ra = R + 5.5 * w1, lw = 2.6 * w1; c.lineWidth = lw;
    if (A.of) { const g = 6.2832 / A.of; for (let i = 0; i < A.of; i++) { const on = i < A.n * p; c.globalAlpha = al * (on ? .95 : .2); c.strokeStyle = on ? A.col : "#ffd9dd"; c.beginPath(); c.arc(x0, y0, ra, i * g - 1.5708 + g * .2, (i + 1) * g - 1.5708 - g * .2); c.stroke(); } }
    else {
      const a1 = -1.5708 + 6.2832 * A.pct / 100 * (1 - Math.pow(1 - p, 3)); c.globalAlpha = al * .17; c.strokeStyle = "#ffd9dd"; c.beginPath(); c.arc(x0, y0, ra, 0, 6.2832); c.stroke();
      c.globalAlpha = al * .22; c.strokeStyle = A.col; c.lineWidth = lw * 2.6; c.beginPath(); c.arc(x0, y0, ra, -1.5708, a1); c.stroke(); c.globalAlpha = al; c.lineWidth = lw; c.beginPath(); c.arc(x0, y0, ra, -1.5708, a1); c.stroke();
      const q = lw * 1.9; c.drawImage(nxRjSpr("#ffffff"), x0 + Math.cos(a1) * ra - q, y0 + Math.sin(a1) * ra - q, 2 * q, 2 * q);
    }
  }
  // sent to the scan: the frame of the scanner around it, closing in as it opens
  if (t.sr) { const s1 = (R + (A ? 10 : 6) * w1) * (1.5 - .5 * Math.max(0, o)), g = s1 * .46; c.globalAlpha = al * p * .95; c.strokeStyle = "#b9c8ff"; c.lineWidth = 1.7 * w1; c.beginPath(); for (const [u, v] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { c.moveTo(x0 + u * s1, y0 + v * (s1 - g)); c.lineTo(x0 + u * s1, y0 + v * s1); c.lineTo(x0 + u * (s1 - g), y0 + v * s1); } c.stroke(); }
  for (const q of Q.L) { const a = q.a + (j ? 0 : Math.sin(T / 2600 + q.h * 6.28) * .045), d = Math.max(R * .6, (q.d + (j ? 0 : Math.sin(T / 1900 + q.h * 12) * 1.2)) * z * (.35 + .65 * o)); P.push([x0 + Math.cos(a) * d, y0 + Math.sin(a) * d, q.r * z * Math.max(0, o), q, a]); }
  const pay = P.find(e => e[3].w[1] === "p"), dev = P.find(e => e[3].w[1] === "d"), far = Q.ext * z, S = [];
  // the threads: bright at the wallet, lost in the dark at the token. Bent a little, each one its own way
  for (const e of P) { const w = e[3].w; if (w[1] === "p") continue; const k = nxRjCol(w); G.has(k) || G.set(k, []); G.get(k).push(e); }
  for (const [k, L] of G) {
    const n = parseInt(k.slice(1), 16), rgb = `${n >> 16},${n >> 8 & 255},${n & 255}`, g = c.createRadialGradient(x0, y0, R, x0, y0, far); g.addColorStop(0, `rgba(${rgb},.1)`); g.addColorStop(1, `rgba(${rgb},.85)`);
    c.globalAlpha = al * p; c.strokeStyle = g; c.lineWidth = (k === NXRJX || k === NXRJR.d[0] ? 1.7 : 1.05) * w1; c.beginPath();
    for (const e of L) { const h = (e[3].h - .5) * 1.1, r1 = R * .96, x = x0 + Math.cos(e[4] + h * .5) * r1, y = y0 + Math.sin(e[4] + h * .5) * r1, m = (r1 + Math.hypot(e[0] - x0, e[1] - y0)) / 2; c.moveTo(x, y); c.quadraticCurveTo(x0 + Math.cos(e[4] + h * .32) * m, y0 + Math.sin(e[4] + h * .32) * m, e[0], e[1]); }
    c.stroke();
  }
  // money that went from one wallet to another: around the token, never across it
  const way = (a, b, col, wide) => { const mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2, dx = mx - x0, dy = my - y0, d = Math.hypot(dx, dy) || 1, out = Math.max(0, .42 * Math.hypot(a[0] - b[0], a[1] - b[1]) + (R * 1.25 - d) * .8), ab = Math.hypot(a[0] - b[0], a[1] - b[1]), q = ab < R * 1.5 ? [mx + dx / d * ab * .3, my + dy / d * ab * .3] : my + dy / d * out > y0 - R * .3 ? [x0 + (mx - x0) * .6, y0 - far * 1.35] : [mx + dx / d * out, my + dy / d * out]; S.push([a, q, b, col, wide]); };
  for (const e of P) { const w = e[3].w; pay && w[1] === "g" && way(pay, e, NXRJR.p[0], .85); dev && w[1] === "s" && way(dev, e, w[3] ? NXRJX : NXRJR.s[0], .8); dev && w[1] === "f" && way(e, dev, NXRJR.f[0], .8); }
  for (const k of new Set(S.map(e => e[3]))) { c.globalAlpha = al * p * .42; c.strokeStyle = k; c.lineWidth = .85 * w1; c.beginPath(); for (const e of S) if (e[3] === k) { c.moveTo(e[0][0], e[0][1]); c.quadraticCurveTo(e[1][0], e[1][1], e[2][0], e[2][1]); } c.stroke(); }
  j || p < 1 || S.forEach((e, i) => { const u = (T / 2600 + e[2][3].h * 3 + i * .13) % 1.5; if (u > 1) return; const v = 1 - u, x = v * v * e[0][0] + 2 * v * u * e[1][0] + u * u * e[2][0], y = v * v * e[0][1] + 2 * v * u * e[1][1] + u * u * e[2][1], q = 4.6 * w1; c.globalAlpha = al * Math.min(1, 6 * u, 6 * v); c.drawImage(nxRjSpr(e[3] === NXRJR.p[0] ? "#ffd79a" : e[3]), x - q, y - q, 2 * q, 2 * q); });
  for (const e of P) {
    const w = e[3].w, r = e[2], on = NXRJS.sel && NXRJS.sel.w === w || NXRJS.hov === w, col = nxRjCol(w); if (r < .4) continue;
    if (w[1] === "m") { c.globalAlpha = al * p; c.fillStyle = "rgba(70,14,30,.9)"; c.strokeStyle = "rgba(255,150,160,.85)"; c.lineWidth = 1.1 * w1; c.beginPath(); c.arc(e[0], e[1], r, 0, 6.2832); c.fill(); c.stroke(); nxCvSay(c, "+" + Q.more, 1, 600, r * 1.06, 0, "#ffdfe2", "", 0, e[0], e[1] + r * .04, .5, al * p, 1); continue; }
    hit && hit.push([e[0], e[1], r, w, t]);
    if (w[3] && !j && p >= 1) for (const f of [0, .5]) { const u = (T / 2800 + e[3].h + f) % 1; c.globalAlpha = al * .75 * (1 - u) * (1 - u); c.strokeStyle = NXRJX; c.lineWidth = 1.5 * w1; c.beginPath(); c.arc(e[0], e[1], r * (1 + 1.7 * u), 0, 6.2832); c.stroke(); }
    const q = r * 2.6; c.globalAlpha = al; c.drawImage(nxRjSpr(col), e[0] - q, e[1] - q, 2 * q, 2 * q);
    if (on || w[1] === "d" || w[1] === "p") { c.strokeStyle = on ? "#fff" : "#fff0d2"; c.lineWidth = (on ? 2 : 1.2) * w1; c.beginPath(); c.arc(e[0], e[1], r + (on ? 1.5 : .3), 0, 6.2832); c.stroke(); }
  }
  c.globalAlpha = 1; c.lineCap = "butt";
  return P;
}
// painted under the tokens of the map. The same wallet in two tokens is tied by a gold line. Says whether something is still opening
// (whatever goes wrong in here costs one frame of the wallets, never the map under them)
function nxRjDraw(c, k, ox, oy, T, dim) {
  c.save();
  try { return nxRjDraw0(c, k, ox, oy, T); } catch (e) { NXRJS.err = String(e && e.stack || e).slice(0, 600); return 0; } finally { c.restore(); }
}
function nxRjDraw0(c, k, ox, oy, T) {
  const was = NXRJ.pv, on = nxRjOn(); NXRJ.pv = on ? 1 : 0;
  if (!on) { NXRJS.sel && NXRJS.sel.v === "map" && nxRjCard(null); NXRJS.hit = null; return 0; }
  if (!was) NXRJS.t0 = T;
  const S = NXCV, k0 = Math.min((S.gw || 631) / 1e3, (S.gh || 500) / 560), z = k / k0, hit = NXRJS.hit = [], by = new Map(); let busy = 0;
  nxRjList().forEach((t, i) => {
    const e = je[t.id]; if (!e || e.dx == null || e.o < .02) return;
    const r = e.r * e.ts * k0 * .8, Q = nxRjSats(t, r), x0 = ox + e.dx * k, y0 = oy + e.dy * k, al = Math.min(1, e.o) * (e.cd == null ? 1 : e.cd), p = nxRjOpen(T, i); p < 1 && (busy = 1); e.rg = ((nxRjArc(t) ? 6.5 : 0) + (t.sr ? 6 : 0)) * Math.min(1.7, z);
    for (const w of nxRjPaint(c, t, Q, x0, y0, r * z, z, al, T, p, hit)) {
      const a = w[3].w[0], o = by.get(a); if (!a) continue; if (!o) { by.set(a, w); continue; }
      c.globalAlpha = al * p * .85; c.strokeStyle = "#ffd98f"; c.lineWidth = 1.3; c.setLineDash([5, 5]); c.lineDashOffset = -T / 60; c.beginPath(); c.moveTo(o[0], o[1]); c.quadraticCurveTo((o[0] + w[0]) / 2 + (w[1] - o[1]) * .14, (o[1] + w[1]) / 2 - (w[0] - o[0]) * .14, w[0], w[1]); c.stroke(); c.setLineDash([]); c.lineDashOffset = 0;
    }
    if (z > 1.75) for (const h of hit) h[4] === t && nxCvSay(c, h[3][0].slice(0, 6) + "…" + h[3][0].slice(-4), 2, 400, 9, .02, "#e9edff", "rgba(3,5,16,.9)", 2.6, h[0], h[1] + h[2] + 8, .5, al * Math.min(1, (z - 1.75) * 3), 1);
  });
  c.globalAlpha = 1;
  // the lights run at ~30 pictures per second while somebody is there; at rest and in the light mode the map keeps its own pace
  if (!j && !NXRJS.tk && !nxCvLite() && !(self.nxPcRest && nxPcRest()) && !(self.nxCov && nxCov())) NXRJS.tk = setTimeout(() => { NXRJS.tk = 0; NXRJ.pv && nxCvKick(1); }, 30);
  return busy;
}
// ---- the open token: the same drawing, large, over its reasons, with the ones that matter called by name
function nxRjArtOf(t) { return nxRjWal(t).length || nxRjArc(t) ? `<canvas class="rja" role="img" aria-label="${_(nxRjSay(t))}" data-t="${t.id}"></canvas>` : ""; }
function nxRjArt() {
  const cv = X("#nxth canvas.rja"), t = cv && se[cv.dataset.t], A = NXRJS.art; if (!cv || !t || A && A.cv === cv) return;
  A && A.io && A.io.disconnect();
  const a = NXRJS.art = {cv, t, c: cv.getContext("2d"), see: 1, t0: 0, hit: []}, near = e => { const b = cv.getBoundingClientRect(), x = e.clientX - b.left, y = e.clientY - b.top; let m = 1e9, k = null; for (const h of a.hit) { const d = Math.hypot(h[0] - x, h[1] - y) - h[2]; d < (e.pointerType === "mouse" ? 4 : 11) && d < m && (m = d, k = h); } return k; };
  self.IntersectionObserver && (a.io = new IntersectionObserver(L => { a.see = L[L.length - 1].isIntersecting; a.see && go(); })) && a.io.observe(cv);
  cv.addEventListener("click", e => { const h = near(e), f = X("#g").parentElement.getBoundingClientRect(), b = cv.getBoundingClientRect(); e.stopPropagation(); h ? nxRjCard([h[0] + b.left - f.left, h[1] + b.top - f.top, h[2], h[3], h[4]], "t" + t.id) : NXRJS.sel && nxRjCard(null); go(); });
  cv.addEventListener("pointermove", e => { if (e.pointerType !== "mouse") return; const h = near(e), w = h ? h[3] : null; if (w !== NXRJS.hov) { NXRJS.hov = w; cv.style.cursor = w ? "pointer" : ""; go(); } });
  cv.addEventListener("pointerleave", () => { NXRJS.hov = null; });
  function go() { a.q || (a.q = 1, nxCvRaf(T => { a.q = 0; try { nxRjArtDraw(a, T); } catch (e) { cv.hidden = true; return; } if (!j && a.see && cv.isConnected && !document.hidden) setTimeout(go, self.nxCov && nxCov() ? 400 : nxCvLite() || self.nxPcRest && nxPcRest() ? 100 : 30); })); }
  go();
}
function nxRjArtDraw(a, T) {
  const {cv, c, t} = a, W = cv.clientWidth, H = cv.clientHeight, d = Math.min(3, devicePixelRatio || 1); if (!W || !cv.isConnected) return;
  if (cv.width !== Math.round(W * d) || cv.height !== Math.round(H * d)) { cv.width = Math.round(W * d); cv.height = Math.round(H * d); }
  a.t0 || (a.t0 = T); const p = j ? 1 : Math.max(0, Math.min(1, (T - a.t0 - 160) / 900)), Q = nxRjSats(t, 34), up = Q.L.reduce((m, q) => Math.max(m, -Math.sin(q.a) * q.d + q.r), 44), wide = Q.L.reduce((m, q) => Math.max(m, Math.abs(Math.cos(q.a) * q.d) + q.r), 44), f1 = Math.max(17, Math.min(23, H * .085)),
    z = Math.max(.7, Math.min(2.5, (H - f1 - 44) / (up + 44), (W - 40) / (2 * wide))), x0 = W / 2, y0 = (H - f1 - 26 - (up + 44) * z) / 2 + up * z + 17, R = 34 * z, sp = nxRjOrb(nxRjCalm(t) ? 1 : 0, R * d), B = [];
  c.setTransform(d, 0, 0, d, 0, 0); c.clearRect(0, 0, W, H); a.hit = [];
  let g = c.createRadialGradient(x0, y0, R * .5, x0, y0, Math.max(R, Math.min(H - y0, y0, W / 2))); g.addColorStop(0, nxRjCalm(t) ? "rgba(150,110,120,.28)" : "rgba(226,40,66,.34)"); g.addColorStop(1, "rgba(120,10,40,0)"); c.fillStyle = g; c.fillRect(0, 0, W, H);
  const P = nxRjPaint(c, t, Q, x0, y0, R, z, 1, T, p, a.hit), q = R * sp.f; c.globalAlpha = 1; c.drawImage(sp.cv, x0 - q, y0 - q, 2 * q, 2 * q);
  const say = (s, w, px, ls, col, x, y, ax, al, bare) => { c.font = nxCvFont(1, w, px); if ("letterSpacing" in c) c.letterSpacing = (ls * px).toFixed(2) + "px"; const m = c.measureText(s).width, l = x - m * ax; if (al == null) return [l, y - px * .55, l + m, y + px * .55]; c.globalAlpha = al; c.textBaseline = "middle"; if (bare !== 1) { c.lineJoin = "round"; c.lineWidth = px * .22; c.strokeStyle = "rgba(4,6,20,.7)"; c.strokeText(s, l, y); } c.fillStyle = col; c.fillText(s, l, y); };
  c.font = nxCvFont(1, 500, 20); say(String(t.sym).replace(/^\$/, "").slice(0, 2).toUpperCase(), 500, R * .72, .03, "#fff", x0, y0 + R * .04, .5, 1, 1);
  say(nxRjSay(t), 500, f1, .07, nxRjCalm(t) ? "#efd3d7" : "#ff99a2", x0, y0 + 44 * z + f1 * .7 + 5, .5, p);
  // who is who: the dev, the ones that sold, the one that paid the others. A word that would sit on another one is left out
  const f2 = Math.max(13, Math.min(16, H * .058)), word = w => w[1] === "p" ? nxV3T("PAID THE OTHERS", "BANCOU AS OUTRAS") : w[1] === "d" ? "DEV" + (w[3] ? nxV3T(" · SOLD", " · VENDEU") : w[2] >= 1 ? " · " + nxV3Num(w[2], 0) + "%" : "") : w[3] ? nxV3T("SOLD", "VENDEU") : w[2] >= 2 ? nxV3Num(w[2], 1) + "%" : "", ord = w => w[1] === "p" ? 0 : w[1] === "d" ? 1 : w[3] ? 2 : 3;
  for (const e of P) B.push([e[0] - e[2], e[1] - e[2], e[0] + e[2], e[1] + e[2], e]);
  let n = 0;
  if (p > .8) for (const e of [...P].sort((x, y) => ord(x[3].w) - ord(y[3].w) || (y[3].w[2] || 0) - (x[3].w[2] || 0))) {
    const w = e[3].w, s = word(w); if (!s || n >= 6) continue;
    const cx = Math.cos(e[3].a), top = w[1] === "p" || Math.abs(cx) < .3, tries = [[e[0] + e[2] + 8, e[1], 0], [e[0] - e[2] - 8, e[1], 1], [e[0], e[1] - e[2] - f2 * .8, .5], [e[0] - e[2] * .6, e[1] - e[2] - f2 * .7, 1], [e[0] + e[2] * .6, e[1] - e[2] - f2 * .7, 0]]; cx < 0 && !top && tries.unshift(tries.splice(1, 1)[0]); w[1] !== "p" && top && tries.unshift(tries.splice(2, 1)[0]);
    for (const [x, y, ax] of tries) { const b = say(s, 500, f2, .06, "", x, y, ax); if (b[0] < 6 || b[2] > W - 6 || b[1] < 2 || B.some(o => o[4] !== e && b[0] < o[2] + 5 && b[2] > o[0] - 5 && b[1] < o[3] + 3 && b[3] > o[1] - 3)) continue; B.push([...b, null]); say(s, 500, f2, .06, w[3] ? "#ff7c89" : nxRjCol(w), x, y, ax, Math.min(1, (p - .8) * 5)); n++; break; }
  }
  c.globalAlpha = 1;
}
// a tap on a wallet: what it did, its address and where to read it
function nxRjNear(e) {
  const S = NXCV, H = NXRJS.hit; if (!H || !S.cv) return null;
  const b = S.cv.getBoundingClientRect(), x = e.clientX - b.left, y = e.clientY - b.top, pad = e.pointerType === "mouse" ? 3 : 9; let best = null, m = 1e9;
  for (const h of H) { const d = Math.hypot(h[0] - x, h[1] - y) - h[2]; d < pad && d < m && (m = d, best = h); }
  return best;
}
function nxRjSays(w, t, also) {
  const T = _(t.sym), it = ((t.hd || {}).it || []).find(x => x.k === "GROUP" || x.k === "PAYER"), P = [];
  w[1] === "p" && P.push(it && it.n ? nxV3T(`gave the first money to ${it.n} wallets that hold ${T}`, `deu o primeiro dinheiro a ${it.n} carteiras que têm ${T}`) : nxV3T(`gave the first money to wallets that hold ${T}`, `deu o primeiro dinheiro a carteiras que têm ${T}`));
  w[3] && P.push(nxV3T(`sold ${T}`, `vendeu ${T}`));
  w[2] >= .01 && P.push(nxV3T(`holds ${nxV3Num(w[2], 1)}% of ${T}`, `segura ${nxV3Num(w[2], 1)}% do ${T}`));
  w[1] === "g" && it && it.now >= 1 && P.push(nxV3T(`one of ${it.n} wallets that together hold ${Math.round(it.now)}% of ${T}`, `uma das ${it.n} carteiras que, juntas, seguram ${Math.round(it.now)}% do ${T}`));
  w[1] === "s" && !w[3] && P.push(nxV3T("got money or tokens from the dev, and did not sell", "recebeu dinheiro ou tokens do dev, e não vendeu"));
  w[1] === "f" && P.push(nxV3T("sent money to the dev around the launch", "mandou dinheiro ao dev perto do lançamento"));
  w[1] === "d" && !w[3] && !(w[2] >= .01) && P.push(nxV3T(`launched ${T}`, `lançou o ${T}`));
  also.length && P.push(nxV3T("also in ", "também está em ") + also.map(_).join(", "));
  const q = P.join(" · "); return q ? q[0].toUpperCase() + q.slice(1) : nxV3T(`Tied to ${T}`, `Ligada ao ${T}`);
}
// the card of the token that follows the mouse makes room for the one of the wallet
function nxRjTip() { document.documentElement.classList.toggle("nxrj-c", !!(NXRJS.hov || NXRJS.sel)); }
function nxRjCard(h, v) {
  const f = X("#g").parentElement; let el = NXRJS.card; NXRJS.sel = h ? {w: h[3], v: v || "map"} : null; nxRjTip();
  if (!h) { el && (el.hidden = true); nxCvKick(); return; }
  if (!el) { el = NXRJS.card = document.createElement("div"); el.id = "nxrjc"; f.append(el); for (const k of ["pointerdown", "dblclick", "wheel"]) el.addEventListener(k, e => e.stopPropagation(), {passive: true}); el.addEventListener("click", e => { if (e.target.closest("[data-x]")) return nxRjCard(null); const b = e.target.closest("[data-cp]"); b && (navigator.clipboard.writeText(b.dataset.cp), b.textContent = nxV3T("COPIED", "COPIADO")); }); }
  const w = h[3], t = h[4], a = w[0], also = [...new Set([...NXRJS.of].filter(([k, L]) => k !== t.full && L.some(q => q[0] === a)).map(([k]) => (te.find(q => q.full === k) || {}).sym).concat(w[4] || []))].filter(q => q && q !== t.sym);
  el.innerHTML = `<button type="button" data-x aria-label="${nxV3T("Close", "Fechar")}">×</button><b style="color:${nxRjCol(w)}">${nxV3T(NXRJR[w[1]][1], NXRJR[w[1]][2])}</b><span class="a">${a.slice(0, 8)}…${a.slice(-6)} <button type="button" data-cp="${a}">${nxV3T("COPY", "COPIAR")}</button></span>
    <p>${nxRjSays(w, t, also)}</p>
    <div>${w[1] === "d" && typeof nxDvRadarBtn === "function" ? nxDvRadarBtn(t) : ""}<a href="${nxNet(t.chain).x}/address/${a}" target="_blank" rel="noopener noreferrer">${nxV3T("SEE IT ON THE BLOCKCHAIN ↗", "VER NA BLOCKCHAIN ↗")}</a></div>`;
  el.hidden = false;
  const W = f.clientWidth, H = f.clientHeight, cw = el.offsetWidth, ch = el.offsetHeight;
  el.style.left = Math.max(8, Math.min(W - cw - 8, h[0] - cw / 2)) + "px"; el.style.top = (h[1] + h[2] + 12 + ch < H - 6 ? h[1] + h[2] + 12 : Math.max(8, h[1] - h[2] - 12 - ch)) + "px";
  nxCvKick();
}
function nxRjWire(f) {
  f.addEventListener("pointerdown", e => { NXRJS.dn = [e.clientX, e.clientY]; }, {capture: true, passive: true});
  f.addEventListener("click", e => {
    if (!nxRjOn() || e.target.closest("#nxrjc,#nxrjs,#nxgal,button,a")) return;
    const d = NXRJS.dn; if (d && Math.hypot(e.clientX - d[0], e.clientY - d[1]) > 7) return;
    const h = nxRjNear(e); if (h) { e.stopPropagation(); e.preventDefault(); nxRjCard(h); } else NXRJS.sel && nxRjCard(null);
  }, true);
  f.addEventListener("pointermove", e => { if (e.pointerType !== "mouse" || !nxRjOn()) return; const h = nxRjNear(e), w = h ? h[3] : null; if (w !== NXRJS.hov) { NXRJS.hov = w; f.classList.toggle("nxrj-w", !!w); nxRjTip(); nxCvKick(); } }, {passive: true});
}
function nxRjSet(v) {
  if (!!NXRJ.on === !!v) return;
  NXRJ.on = v ? 1 : 0; NXRJ.at = 0; nxV3Map.at = 0;
  if (ut.view !== "tokens") return;
  try { i("metal"); } catch (e) {}
  C(null);
  if (typeof NXusr !== "undefined") NXusr = 0;
  nxRjSync(); nxV3MapDraw(); W(); H();
  X("#side").innerHTML = q();
}
function nxRjSync() {
  const L = NXRJ, f = X("#g") && X("#g").parentElement, v = ut.view + (ut.id || "");
  if (!f) return;
  if (ut.view === "wallets") L.on = 0;
  // a rejected token opens at its reasons (token_thesis.js); the other tabs are one tap away
  if (typeof NXTH === "object" && v !== L.last && ut.view === "token" && nxRjOf(se[ut.id])) { NXTH.on = "r"; NXTH.pg = 0; }
  L.last = v;
  if (!L.el) {
    L.el = document.createElement("div"); L.el.id = "nxrjs"; L.el.setAttribute("role", "group"); f.append(L.el); nxRjWire(f);
    L.el.addEventListener("click", e => { const b = e.target.closest("[data-rj]"); b && nxRjSet(b.dataset.rj === "1"); });
    for (const k of ["pointerdown", "dblclick", "wheel", "click", "keydown"]) L.el.addEventListener(k, e => e.stopPropagation(), {passive: true});
  }
  const n = ut.view === "tokens" ? nxRjList(1).length : 0, on = nxRjOn();
  if (!n && L.on && ut.view === "tokens") L.on = 0;
  L.el.hidden = !n; f.classList.toggle("nxrj-on", on); NXRJS.sel && (NXRJS.sel.v === "map" ? !on : NXRJS.sel.v !== "t" + ut.id || !(typeof NXTH === "object" && NXTH.on === "r")) && nxRjCard(null);
  nxRjTall(f, n, on);
  const was = L.was; L.was = on;
  if (!n) return was !== undefined && was !== on;
  const h = `<button type="button" data-rj="0" aria-pressed="${!on}">${nxV3T("ON THE LIST", "NA LISTA")}<i>${nxV3RadarList(100).length}</i></button><button type="button" class="rj" data-rj="1" aria-pressed="${on}">${nxV3T("REJECTED", "REJEITADOS")}<i>${n}</i></button>`;
  if (L.h !== h) { const had = L.el.contains(document.activeElement); L.h = h; L.el.innerHTML = h; L.el.setAttribute("aria-label", nxV3T("Tokens of the map", "Tokens do mapa")); had && L.el.querySelector("[aria-pressed=true]").focus({preventScroll: true}); }
  return was !== undefined && was !== on;                       // the page opened on the rejected ones before they had arrived: the title and the panel follow
}
// the panel beside the map: who left, why and when
function nxRjSide() {
  return `<h3>${nxV3T("WHY WE REFUSED THEM", "POR QUE REJEITAMOS")}</h3><div class="nxrj-l">${nxRjList(1).map(t => `<button type="button" class="${nxRjCalm(t) ? "calm" : ""}" data-open="t:${t.id}" data-hl="${t.id}" data-nav>
    <b>${_(t.sym)}${t.sr ? `<i>${nxV3T("SENT TO THE SCAN", "MANDADO NO SCAN")}</i>` : ""}</b><small>${nxV3Rej(t).at ? nxV3Mins(nxV3Rej(t).at) : ""}</small><span>${nxRjCodes(t).map(c => _(nxV3Why[c] ? nxV3T(...nxV3Why[c]) : "")).filter(Boolean).join(" · ") || nxV3T("did not pass the filter", "não passou no filtro")}</span></button>`).join("")}</div>
    <p class="note">${nxRjSent().length ? nxV3T("Some were on the list and the robot took them off. Others somebody sent to the scan, and they did not get in. Each one stays here for 24 hours.", "Uns estavam na lista e o robô tirou. Outros alguém mandou no scan, e nem entraram. Cada um fica aqui por 24 horas.")
      : nxV3T("They were on the list, and the robot took them off. Each one stays here for at least 24 hours.", "Eles estavam na lista, e o robô tirou. Cada um fica aqui por pelo menos 24 horas.")}</p>`;
}
function nxRjLeg() {
  const dot = c => `<svg viewBox="0 0 22 14"><circle cx="11" cy="7" r="5" fill="${c}"/></svg>`;
  Object.assign(ct, {rjp: dot(NXRJR.p[0]), rjd: dot(NXRJR.d[0]), rjx: dot(NXRJX), rjg: dot(NXRJR.g[0]), rjs: dot(NXRJR.s[0]), rjq: `<svg viewBox="0 0 22 14"><path d="M5 5V1.5H8.5M13.5 1.5H17V5M17 9V12.5H13.5M8.5 12.5H5V9" fill="none" stroke="#b9c8ff" stroke-width="1.5"/></svg>`});
  return [...(nxRjSent().length ? [["rjq", nxV3T("SENT TO THE SCAN", "MANDADO NO SCAN")]] : []), ["rjd", nxV3T("WALLET OF THE DEV", "CARTEIRA DO DEV")], ["rjx", nxV3T("WALLET THAT SOLD", "CARTEIRA QUE VENDEU")], ["rjg", nxV3T("GROUP THAT HOLDS IT", "GRUPO QUE SEGURA")], ["rjp", nxV3T("PAID THE OTHERS", "BANCOU AS OUTRAS")], ["rjs", nxV3T("TIED TO THE DEV", "LIGADA AO DEV")]];
}
if (location.hash === "#rejected-tokens") NXRJ.on = 1;
addEventListener("hashchange", () => { if (location.hash === "#rejected-tokens") ut.view === "tokens" ? nxRjSet(1) : (NXRJ.on = 1); });
// for tests: who is on the map, with what words, and where each wallet is on the screen
self.nxRjDbg = () => { const b = NXCV.cv ? NXCV.cv.getBoundingClientRect() : {left: 0, top: 0}; return {on: nxRjOn(), fit: NXRJ.fit, err: NXRJS.err || "", art: NXRJS.art ? NXRJS.art.hit.map(h => [h[0], h[1], h[2], h[3][1]]) : null, n: nxRjList().map(t => [t.sym, nxRjSay(t), nxRjCodes(t), nxRjWal(t).length, nxRjCalm(t) ? 1 : 0]), codes: Object.keys(nxV3Why).filter(c => !NXRJW[c]), hit: (NXRJS.hit || []).map(h => [b.left + h[0], b.top + h[1], h[2], h[3][1], h[4].sym, h[3][0], h[3][3]])}; };

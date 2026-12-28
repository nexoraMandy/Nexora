// THE REJECTED TOKENS ON THE MAP (28/12/2026, the owner: "eu quero que eles apareçam no mapa, mesmo estando rejeitados. Nem que seja outra aba, porque eu quero que as pessoas
// vejam os tokens rejeitados… Não que eles fiquem muito tempo, pelo menos 24 horas"). A switch on TOP TOKENS: ON THE LIST | REJECTED. On the second one the same map turns red,
// with the reason under each bubble; a tap opens the token at its reasons, one card each, with the dev map beside them.
// Who is there: every token of the site that was refused in the last `day`, and never fewer than `min` (the latest ones). Not there: a token that only grew past the size of
// this list (it is no example of a bad one) and one only under observation (nothing against it, it stays on the map of the list).
const NXRJ = {on: 0, el: null, h: "", last: "", at: 0, list: []}, NXRJK = {day: 86400, min: 8, max: 26};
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
  return r ? `<div class="rjh${nxV3Calm(r) ? " calm" : ""}"><b>${nxV3T("REJECTED", "REJEITADO")}</b><span>${r.at ? nxV3Mins(r.at) + " · " : ""}${r.k === "perm" ? nxV3T("it never comes back", "não volta mais") : nxV3T("it may come back", "pode voltar")}</span>${typeof nxDvRadarBtn === "function" ? nxDvRadarBtn(t) : ""}</div>` : "";
}
// ---- the map
function nxRjList() {
  const now = Date.now();
  if (NXRJ.at && now - NXRJ.at < 300) return NXRJ.list;
  const s = now / 1000, all = nxV3RejList().filter(t => nxRjOf(t) && nxRjCodes(t).some(c => c !== "VALUATION_ABOVE_MAX")), day = all.filter(t => !(s - nxV3Rej(t).at > NXRJK.day));
  const g = t => (nxRjCalm(t) ? 100 : 0) + (NXRJW[nxRjCodes(t)[0]] || NXRJ0)[0];
  NXRJ.at = now;
  return NXRJ.list = (day.length < NXRJK.min ? all.slice(0, NXRJK.min) : day.slice(0, NXRJK.max)).sort((a, b) => g(a) - g(b) || (nxV3Rej(b).at || 0) - (nxV3Rej(a).at || 0) || (a.id < b.id ? -1 : 1));
}
function nxRjOn() { return !!(NXRJ.on && ut.view === "tokens" && nxRjList().length); }
function nxRjSize(t, i, n) { const c = nxRjCalm(t); return n <= 9 ? c ? 27 : 36 : n <= 16 ? c ? 22 : 30 : c ? 18.5 : i ? 25 : 29; }
function nxRjLw(t, f) { if (!NXCV.mc) return Math.max(String(t.sym).length * .5, nxRjSay(t).length * .52) * f + 8; return Math.max(nxCvMeas(String(t.sym), 1, 500, .05) * f, nxCvMeas(nxRjSay(t), 2, 400, .08) * .78 * f) + 8; }
// the room of the switch at the top of the frame: [width, height], kept free of bubbles
function nxRjRoom(W) { const e = NXRJ.el; return !e || e.hidden ? null : W < 520 ? [W, 54] : [(e.offsetWidth || 270) + 22, 56]; }
// ---- the wallets behind each one (the owner, the same day: "É pra ser um mapa de bolha… colocar as wallets junto também"): only the ones the robot read. Around the token,
// tied to it by a line: [address, role, % of the supply it holds, sold]. Roles: p = gave the first money to the others, d = launched it, g = of the group that holds it,
// s = fed by the dev, f = paid the dev. An address is not a person: the page says what the wallet did, never who it is.
const NXRJR = {p: ["#ffb347", "WALLET THAT PAID THE OTHERS", "CARTEIRA QUE BANCOU AS OUTRAS"], d: ["#ffd98f", "WALLET OF THE DEV", "CARTEIRA DO DEV"], g: ["#ff7f8c", "WALLET OF THE GROUP", "CARTEIRA DO GRUPO"],
  s: ["#93a6e6", "FED BY THE DEV", "ABASTECIDA PELO DEV"], f: ["#93a6e6", "PAID THE DEV", "MANDOU DINHEIRO AO DEV"]}, NXRJX = "#ff2d43";
const NXRJS = {sp: new Map(), m: new Map(), of: new Map(), wn: new Map(), at: null, hov: null, sel: null, card: null, dn: null};
const nxRjHash = q => { let h = 2166136261; for (let i = 0; i < q.length; i++) h = Math.imul(h ^ q.charCodeAt(i), 16777619); return (h >>> 0) / 4294967296; };
const nxRjCol = w => w[3] ? NXRJX : NXRJR[w[1]][0];
function nxRjWal(t) {
  const D = nxV3Act.data;
  if (NXRJS.at !== D) {
    NXRJS.at = D; NXRJS.of = new Map(); NXRJS.wn = new Map(); NXRJS.m.clear();
    const ord = w => w[1] === "p" ? 0 : w[1] === "d" ? 1 : w[3] ? 2 : w[1] === "g" ? 3 : 4;
    for (const k of ["top", "base", "ink"]) for (const x of (D && D[k] && D[k].rejected) || []) x && Array.isArray(x.wl) && NXRJS.wn.set(x.token, x.wn || x.wl.length) && NXRJS.of.set(x.token, x.wl.filter(w => NXRJR[w[1]]).sort((a, b) => ord(a) - ord(b) || (b[2] || 0) - (a[2] || 0)));
  }
  return NXRJS.of.get(t.full) || [];
}
// their places around a token of radius r (px at the zoom the map opens with). The foot stays free: that is where the name and the reason go
function nxRjSats(t, r) {
  const W = nxRjWal(t), key = t.id + r.toFixed(1); let o = NXRJS.m.get(key);
  if (o) return o;
  const small = r < 24, u = Math.min(small ? 3.7 : 4.8, r * .2), cap = 22, L = W.slice(0, cap), pay = L.find(w => w[1] === "p"), R = L.filter(w => w !== pay), n = R.length, two = n > 9, n1 = two ? Math.floor(n * .42) : n, out = []; let ext = r + 4;
  const put = (w, a, d, q) => { out.push({w, a, d, r: q, h: nxRjHash(w[0])}); ext = Math.max(ext, d + q); };
  // each one takes an arc as wide as it is: the big ones (the dev, who sold) never sit on the small ones
  const size = w => u * (w[1] === "d" ? 1.7 : w[3] ? 1.45 : 1) + Math.min(small ? 2.5 : 4, Math.sqrt(w[2] || 0) * .8), ring = (Q, d0) => {
    const g = Q.map(w => size(w) + (two ? 1.2 : 5)), sum = g.reduce((x, y) => x + y, 0), full = two ? 238 : Math.min(238, sum * 2 / (r + 14) * 57.3), mid = two ? -90 : -90 + (nxRjHash(t.id + "x") - .5) * Math.max(0, 238 - full); let x = 0;
    Q.forEach((w, i) => { const h = nxRjHash(w[0]), q = size(w); put(w, (mid - full / 2 + (x + g[i] / 2) / sum * full + (h - .5) * (two ? 3 : 12)) * Math.PI / 180, d0 + q + h * (two ? 2.5 : 8), q); x += g[i]; });
  };
  // the dev and who sold on the outer ring of a large group, spread among the others
  const big = two ? R.filter(w => w[1] === "d" || w[3]) : [], rest = two ? R.filter(w => !big.includes(w)) : R, inn = two ? rest.slice(0, n1) : rest, far = two ? rest.slice(n1) : [];
  big.forEach((w, i) => far.splice(Math.round((i + .5) / big.length * far.length * .5), 0, w));
  ring(inn, r + (small ? 6 : 8)); far.length && ring(far, r + (small ? 6 : 8) + 2.6 * u + 3);
  pay && put(pay, (-90 + (nxRjHash(pay[0]) - .5) * 50) * Math.PI / 180, ext + u * 2.6, u * 1.9);
  o = {L: out, ext, more: Math.max(W.length, NXRJS.wn.get(t.full) || 0) - L.length};
  NXRJS.m.set(key, o);
  return o;
}
// where each token goes: loose bubbles, each one with its wallets, its name and its reason around it, pulled to the middle and pushed off one another. Nothing is cut by the edge
function nxRjBox(a, t) {
  const S = nxRjSats(t, a.r);
  a.up = S.L.reduce((m, q) => Math.max(m, -Math.sin(q.a) * q.d + q.r), a.r + 2) + 3; a.dn = a.r + a.lh + 4;
  a.hw = Math.max(a.lw / 2 + 2, S.L.reduce((m, q) => Math.max(m, Math.abs(Math.cos(q.a) * q.d) + q.r), a.r + 2)) + 3;
}
// the sure way, for a narrow frame: side by side while they fit, each one up or down inside the room of its line. Says how tall it all is
function nxRjLines(A, W) {
  const L = [];
  for (const a of A) { const w = 2 * a.hw; let l = L.find(l => l.w + w <= W - 4); l || L.push(l = {w: 0, a: [], h: 0}); l.w += w; l.a.push(a); l.h = Math.max(l.h, a.up + a.dn); }
  return {L, h: L.reduce((x, l) => x + l.h, 0)};
}
function nxRjPut(A, W, H, N) {
  const slim = W < 520, n = A.length, cx = W / 2, top = slim ? 58 : 10, cy = (H + (slim ? top - 30 : 14)) / 2, R0 = A.map(a => a.r), tl = NXLK.tl;
  let ok = 0; const free = a => !(!slim && tl && a.x - a.hw < tl[0] && a.y - a.up < tl[1]) && !(a.x - a.hw < 176 && a.y + a.dn > H - 50);
  for (let z = 0, f = 1; z < 21 && !ok; z++, f = 1 - .055 * Math.floor(z / 3)) {
    A.forEach((a, i) => {
      a.r = R0[i] * f; nxRjBox(a, N[i].d);
      const t = i * 2.39996 + 2.2 + z * 1.1, q = Math.sqrt((i + .4) / n); a.x = cx + Math.cos(t) * q * W * .42; a.y = cy + Math.sin(t) * q * (H - top) * .42;
    });
    let hit = 1;
    for (let it = 0; it < 300 && hit; it++) {
      hit = 0; const g = it < 160 ? .012 * (1 - it / 160) : 0;
      for (const a of A) { a.x += (cx - a.x) * g * (slim ? .35 : .8); a.y += (cy + (a.up - a.dn) / 2 - a.y) * g; }
      for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) {
        const a = A[i], b = A[j], dx = b.x - a.x, ay = a.y + (a.dn - a.up) / 2, by = b.y + (b.dn - b.up) / 2, dy = by - ay, hx = a.hw + b.hw - Math.abs(dx), hy = (a.up + a.dn + b.up + b.dn) / 2 - Math.abs(dy);
        if (hx <= .3 || hy <= .3) continue;
        hit = 1; if (hx < hy) { const s = (dx < 0 ? -1 : 1) * hx * .36; a.x -= s; b.x += s; } else { const s = (dy < 0 ? -1 : 1) * hy * .36; a.y -= s; b.y += s; }
      }
      for (const a of A) {
        const x0 = a.x, y0 = a.y; a.x = Math.min(W - a.hw - 2, Math.max(a.hw + 2, a.x)); a.y = Math.min(H - a.dn - 4, Math.max(top + a.up, a.y));
        if (!slim && tl && a.x - a.hw < tl[0] && a.y - a.up < tl[1]) { const p = tl[0] - a.x + a.hw, q = tl[1] - a.y + a.up; p < q ? a.x += p : a.y += q; }
        if (a.x - a.hw < 176 && a.y + a.dn > H - 50) { const p = 176 - a.x + a.hw, q = a.y + a.dn - H + 50; p < q ? a.x += p : a.y -= q; }
        Math.abs(a.x - x0) + Math.abs(a.y - y0) > .5 && (hit = 1);
      }
    }
    ok = !hit;
  }
  NXRJ.way = ok ? 'loose' : 'lines';
  if (!ok) for (let f = 1; f > .3; f *= .95) {
    A.forEach((a, i) => { a.r = R0[i] * f; nxRjBox(a, N[i].d); });
    const {L, h} = nxRjLines(A, W), low = slim ? 48 : 52, tp = slim ? top : 62, room = H - tp - low; if (h > room && f > .32) continue;
    let y = tp; const gy = Math.max(0, room - h) / L.length;
    L.forEach((l, i) => {
      const gx = Math.max(0, W - 4 - l.w) / l.a.length; let x = 2; i % 2 && l.a.reverse();
      for (const a of l.a) { const q = nxRjHash(N[A.indexOf(a)].id + "y"), v = l.h + gy - a.up - a.dn; a.x = x + a.hw + gx * (.15 + .7 * nxRjHash(N[A.indexOf(a)].id)); a.y = y + a.up + v * q; x += 2 * a.hw + gx; }
      y += l.h + gy;
    });
    return;
  }
  // then the whole of it opens up to fill the frame (spreading never makes two of them touch)
  const x0 = Math.min(...A.map(a => a.x - a.hw)), x1 = Math.max(...A.map(a => a.x + a.hw)), y0 = Math.min(...A.map(a => a.y - a.up)), y1 = Math.max(...A.map(a => a.y + a.dn));
  for (const q of [1, .8, .6, .4, .2, 0]) {
    const kx = 1 + (Math.min(1.5, (W - 12) / (x1 - x0)) - 1) * q, ky = 1 + (Math.min(1.9, (H - top - 10) / (y1 - y0)) - 1) * q; if (kx < 1 || ky < 1) continue;
    const B = A.map(a => ({...a, x: cx + (a.x - (x0 + x1) / 2) * kx, y: (top + H) / 2 + (a.y - (y0 + y1) / 2) * ky}));
    if (B.every(b => free(b) && b.x - b.hw >= 0 && b.x + b.hw <= W && b.y - b.up >= top - 2 && b.y + b.dn <= H)) { A.forEach((a, i) => { a.x = B[i].x; a.y = B[i].y; }); break; }
  }
}
// on a phone the frame grows: with the switch the map of the list keeps the size it had, and the rejected ones need room for their wallets and reasons
function nxRjTall(f, n, on) {
  const nar = NXCV.nar || (NXCV.nar = matchMedia("(max-width:860px)")), W = f.clientWidth || 360;
  let h = 0;
  if (n && nar.matches) {
    h = 54;
    if (on) {
      const F = 9.5, B = nxRjList().map((t, i) => { const a = {r: nxRjSize(t, i, n) * .72, lh: 2.3 * F + 3, lw: nxRjLw(t, F)}; nxRjBox(a, t); return a; }), base = Math.max(360, Math.min(620, innerHeight - 262));
      h = Math.max(54, Math.round(nxRjLines(B, W).h * 1.1 + 106 - base));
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
// painted under the tokens: the lines, then the wallets. The same wallet in two tokens is tied by a gold line
function nxRjDraw(c, k, ox, oy, T, dim) {
  if (!nxRjOn()) { NXRJS.sel && nxRjCard(null); NXRJS.hit = null; return 0; }
  const S = NXCV, k0 = Math.min((S.gw || 631) / 1e3, (S.gh || 500) / 560), z = k / k0, hit = NXRJS.hit = [], by = new Map();
  c.lineCap = "round";
  for (const t of nxRjList()) {
    const e = je[t.id]; if (!e || e.dx == null || e.o < .02) continue;
    const Q = nxRjSats(t, e.r * e.ts * k0 * .8), x0 = ox + e.dx * k, y0 = oy + e.dy * k, al = Math.min(1, e.o) * (e.cd == null ? 1 : e.cd), P = [];
    for (const q of Q.L) { const a = q.a + (j ? 0 : Math.sin(T / 2600 + q.h * 6.28) * .045), d = (q.d + (j ? 0 : Math.sin(T / 1900 + q.h * 12) * 1.2)) * z; P.push([x0 + Math.cos(a) * d, y0 + Math.sin(a) * d, q.r * z, q]); }
    const pay = P.find(p => p[3].w[1] === "p");
    for (const p of P) {
      const w = p[3].w; c.globalAlpha = al * (w[1] === "s" || w[1] === "f" ? .4 : .62); c.strokeStyle = nxRjCol(w); c.lineWidth = Math.max(.8, (w[3] || w[1] === "d" ? 1.5 : 1) * Math.min(1.6, z));
      if (w[1] !== "p") { c.beginPath(); c.moveTo(x0, y0); c.lineTo(p[0], p[1]); c.stroke(); }
      if (pay && w[1] === "g") { c.globalAlpha = al * .5; c.strokeStyle = NXRJR.p[0]; c.lineWidth = Math.max(.7, .8 * Math.min(1.6, z)); c.beginPath(); c.moveTo(pay[0], pay[1]); c.lineTo(p[0], p[1]); c.stroke(); }
      const o = by.get(w[0]); if (o) { c.globalAlpha = al * .85; c.strokeStyle = "#ffd98f"; c.lineWidth = 1.4; c.setLineDash([5, 4]); c.beginPath(); c.moveTo(o[0], o[1]); c.lineTo(p[0], p[1]); c.stroke(); c.setLineDash([]); } else by.set(w[0], p);
    }
    for (const p of P) {
      const w = p[3].w, r = p[2], on = NXRJS.sel && NXRJS.sel.w === w || NXRJS.hov === w, col = nxRjCol(w); hit.push([p[0], p[1], r, w, t]);
      const im = nxRjSpr(col), q = r * 2.6; c.globalAlpha = al; c.drawImage(im, p[0] - q, p[1] - q, 2 * q, 2 * q);
      if (on || w[1] === "d") { c.strokeStyle = on ? "#fff" : NXRJR.d[0]; c.lineWidth = on ? 2 : 1.3; c.beginPath(); c.arc(p[0], p[1], r + (on ? 1.5 : .4), 0, 6.2832); c.stroke(); }
      z > 1.75 && nxCvSay(c, w[0].slice(0, 6) + "…" + w[0].slice(-4), 2, 400, 9, .02, "#e9edff", "rgba(3,5,16,.9)", 2.6, p[0], p[1] + r + 8, .5, al * Math.min(1, (z - 1.75) * 3), 1);
    }
    if (Q.more > 0) nxCvSay(c, "+" + Q.more, 1, 600, 11, .04, "#ff9aa4", "rgba(3,5,16,.9)", 2.8, x0 + (e.r * e.ts * k0 * .8 + 5) * z, y0 + (e.r * e.ts * k0 * .8 + 9) * z, 0, al, 1);
  }
  c.globalAlpha = 1; c.lineCap = "butt";
  return 0;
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
function nxRjCard(h) {
  const f = X("#g").parentElement; let el = NXRJS.card; NXRJS.sel = h ? {w: h[3]} : null; nxRjTip();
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
  const n = ut.view === "tokens" ? nxRjList().length : 0, on = nxRjOn();
  if (!n && L.on && ut.view === "tokens") L.on = 0;
  L.el.hidden = !n; f.classList.toggle("nxrj-on", on); on || NXRJS.sel && nxRjCard(null);
  nxRjTall(f, n, on);
  const was = L.was; L.was = on;
  if (!n) return was !== undefined && was !== on;
  const h = `<button type="button" data-rj="0" aria-pressed="${!on}">${nxV3T("ON THE LIST", "NA LISTA")}<i>${nxV3RadarList(100).length}</i></button><button type="button" class="rj" data-rj="1" aria-pressed="${on}">${nxV3T("REJECTED", "REJEITADOS")}<i>${n}</i></button>`;
  if (L.h !== h) { const had = L.el.contains(document.activeElement); L.h = h; L.el.innerHTML = h; L.el.setAttribute("aria-label", nxV3T("Tokens of the map", "Tokens do mapa")); had && L.el.querySelector("[aria-pressed=true]").focus({preventScroll: true}); }
  return was !== undefined && was !== on;                       // the page opened on the rejected ones before they had arrived: the title and the panel follow
}
// the panel beside the map: who left, why and when
function nxRjSide() {
  return `<h3>${nxV3T("WHY EACH ONE LEFT", "POR QUE CADA UM SAIU")}</h3><div class="nxrj-l">${nxRjList().map(t => `<button type="button" class="${nxRjCalm(t) ? "calm" : ""}" data-open="t:${t.id}" data-hl="${t.id}" data-nav>
    <b>${_(t.sym)}</b><small>${nxV3Rej(t).at ? nxV3Mins(nxV3Rej(t).at) : ""}</small><span>${nxRjCodes(t).map(c => _(nxV3Why[c] ? nxV3T(...nxV3Why[c]) : "")).filter(Boolean).join(" · ") || nxV3T("did not pass the filter", "não passou no filtro")}</span></button>`).join("")}</div>
    <p class="note">${nxV3T("They were on the list, and the robot took them off. Each one stays here for at least 24 hours.", "Eles estavam na lista, e o robô tirou. Cada um fica aqui por pelo menos 24 horas.")}</p>`;
}
function nxRjLeg() {
  const dot = c => `<svg viewBox="0 0 22 14"><circle cx="11" cy="7" r="5" fill="${c}"/></svg>`;
  Object.assign(ct, {rjp: dot(NXRJR.p[0]), rjd: dot(NXRJR.d[0]), rjx: dot(NXRJX), rjg: dot(NXRJR.g[0]), rjs: dot(NXRJR.s[0])});
  return [["rjd", nxV3T("WALLET OF THE DEV", "CARTEIRA DO DEV")], ["rjx", nxV3T("WALLET THAT SOLD", "CARTEIRA QUE VENDEU")], ["rjg", nxV3T("GROUP THAT HOLDS IT", "GRUPO QUE SEGURA")], ["rjp", nxV3T("PAID THE OTHERS", "BANCOU AS OUTRAS")], ["rjs", nxV3T("TIED TO THE DEV", "LIGADA AO DEV")]];
}
if (location.hash === "#rejected-tokens") NXRJ.on = 1;
addEventListener("hashchange", () => { if (location.hash === "#rejected-tokens") ut.view === "tokens" ? nxRjSet(1) : (NXRJ.on = 1); });
// for tests: who is on the map, with what words, and where each wallet is on the screen
self.nxRjDbg = () => { const b = NXCV.cv ? NXCV.cv.getBoundingClientRect() : {left: 0, top: 0}; return {on: nxRjOn(), n: nxRjList().map(t => [t.sym, nxRjSay(t), nxRjCodes(t), nxRjWal(t).length, nxRjCalm(t) ? 1 : 0]), codes: Object.keys(nxV3Why).filter(c => !NXRJW[c]), hit: (NXRJS.hit || []).map(h => [b.left + h[0], b.top + h[1], h[2], h[3][1], h[4].sym, h[3][0], h[3][3]])}; };

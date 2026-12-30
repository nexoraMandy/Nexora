/*nx-ty*/
// THE STORY OF EVERY TOKEN (29/12/2026, the owner: "Todos os tokens do mapa de bolhas devem ter as outras coisas agora: dev, tese, red flag se tiver, quem tá shilando", and "isso deve
// sempre ser atualizado"). THESIS, DEV and CALLS exist in every token of the map; RED FLAG only when there is one. What we wrote (data/nexora_theses.json) comes first; the rest is put
// together here from what the robot reads all day: the project's own site, what the wallet that launched it did, who recommends it with the wallet signed, what was paid to show it
// (scripts/radar/stories.py, GET /api/activity?st=0x…). Words of a project are always between quotes, in its own language. Nothing here says buy.
const NXTY = {by: new Map()};
// what a kind of project is about, by the words of its own site: name, how it works, why the token could be worth more (always an "if"), what is missing
const NXTYK = {
  gpu: [["Computing power", "Poder de computação"], ["Its site is about computing power for AI: renting, selling or checking graphics cards (GPUs).", "O site trata de poder de computação para IA: alugar, vender ou conferir placas de vídeo (GPUs)."],
    ["If more people rent machines there, and the token is used to pay or to get a discount, more people need it.", "Se mais gente alugar máquinas ali, e o token servir para pagar ou ter desconto, mais gente precisa dele."], ["Real customers: machines rented every day by people from outside the team.", "Clientes de verdade: máquinas alugadas todo dia por gente de fora da equipe."]],
  stocks: [["Tokenized stocks", "Ações em forma de token"], ["Its site is about stocks in token form: buying, trading or using them on the blockchain.", "O site trata de ações em forma de token: comprar, negociar ou usar elas na blockchain."],
    ["If more stocks are traded on the blockchain, and this is one of the places where it happens, the token gains a use.", "Se mais ações forem negociadas na blockchain, e aqui for um dos lugares onde isso acontece, o token ganha uso."], ["Volume from people outside, and a clear word on who stands behind the stocks.", "Volume de gente de fora, e uma palavra clara sobre quem está por trás das ações."]],
  privacy: [["Privacy", "Privacidade"], ["Its site is about privacy: using money or an AI without showing everybody who you are or how much you have.", "O site trata de privacidade: usar dinheiro ou uma IA sem mostrar para todo mundo quem você é ou quanto tem."],
    ["If more people want to hide their moves on the blockchain and choose this tool, the token gains a use.", "Se mais gente quiser esconder o que faz na blockchain e escolher esta ferramenta, o token ganha uso."], ["Many people using it at once: privacy only works in a crowd.", "Muita gente usando ao mesmo tempo: privacidade só funciona no meio da multidão."]],
  launchpad: [["Token launchpad", "Lançador de tokens"], ["Its site is a place where anybody creates and trades new tokens.", "O site é um lugar onde qualquer pessoa cria e negocia tokens novos."],
    ["If good tokens are born there, the fees grow, and the token may share in them if the project does what it says.", "Se tokens bons nascerem ali, as taxas crescem, e o token pode ganhar com elas se o projeto fizer o que diz."], ["A token launched there that took off. Without it, the place is empty.", "Um token lançado ali que tenha ido longe. Sem isso, o lugar fica vazio."]],
  game: [["Game", "Jogo"], ["Its site is about a game that uses the token or gives something to who holds it.", "O site trata de um jogo que usa o token ou dá alguma coisa para quem tem ele."],
    ["If the game is good and players come back every day, the token may be needed inside it.", "Se o jogo for bom e os jogadores voltarem todo dia, o token pode ser necessário lá dentro."], ["Players who stay for the game and not only for the prize.", "Jogadores que fiquem pelo jogo, e não só pelo prêmio."]],
  nft: [["Digital art", "Arte digital"], ["Its site is about digital art and collectibles registered on the blockchain.", "O site trata de arte digital e colecionáveis registrados na blockchain."],
    ["If the collection becomes wanted, the token that goes with it may be wanted too.", "Se a coleção ficar desejada, o token que vai junto dela pode ficar também."], ["Collectors from outside, buying and keeping.", "Colecionadores de fora, comprando e guardando."]],
  lend: [["Loans and yield", "Empréstimos e rendimento"], ["Its site is about putting tokens to work: lending, borrowing or receiving a yield.", "O site trata de pôr tokens para trabalhar: emprestar, pegar emprestado ou receber rendimento."],
    ["If more money is deposited there, the fees grow, and the token may share in them if the project does what it says.", "Se mais dinheiro for depositado ali, as taxas crescem, e o token pode ganhar com elas se o projeto fizer o que diz."], ["Money deposited by people from outside, for months, with no accident.", "Dinheiro depositado por gente de fora, por meses, sem nenhum acidente."]],
  trade: [["Trading tool", "Ferramenta de negociação"], ["Its site is a tool to buy and sell: exchange, quotes or leveraged trades.", "O site é uma ferramenta para comprar e vender: troca, cotações ou operações com alavancagem."],
    ["If more people trade there, and the token gives a discount or a part of the fees, it gains a use.", "Se mais gente negociar ali, e o token der desconto ou parte das taxas, ele ganha uso."], ["Volume of real people, bigger every week.", "Volume de gente de verdade, maior a cada semana."]],
  wallet: [["Wallet and card", "Carteira e cartão"], ["Its site is about keeping and spending tokens: a wallet, a card or payments.", "O site trata de guardar e gastar tokens: uma carteira, um cartão ou pagamentos."],
    ["If people use it every day to pay, the token may gain a use inside it.", "Se as pessoas usarem todo dia para pagar, o token pode ganhar uso lá dentro."], ["People who use it every day, and a clear use for the token.", "Gente usando todo dia, e um uso claro para o token."]],
  security: [["Security", "Segurança"], ["Its site is about protection: checking a token, a site or a signature before the person loses money.", "O site trata de proteção: conferir um token, um site ou uma assinatura antes de a pessoa perder dinheiro."],
    ["If more people check things there before they buy, and the token unlocks something, it gains a use.", "Se mais gente conferir as coisas ali antes de comprar, e o token liberar alguma coisa, ele ganha uso."], ["Proof that it finds the scams before the loss.", "A prova de que ele acha os golpes antes do prejuízo."]],
  agents: [["AI agents", "Agentes de IA"], ["Its site is about AI agents: programs that work, pay or trade by themselves.", "O site trata de agentes de IA: programas que trabalham, pagam ou negociam sozinhos."],
    ["If more agents use this tool, and pay with the token or for the token, it gains a use.", "Se mais agentes usarem esta ferramenta, e pagarem com o token ou pelo token, ele ganha uso."], ["Agents of people from outside using it, not only the ones of the team.", "Agentes de gente de fora usando, e não só os da equipe."]],
  ai: [["Artificial intelligence", "Inteligência artificial"], ["Its site is about artificial intelligence: models to use, to train or to keep on the blockchain.", "O site trata de inteligência artificial: modelos para usar, treinar ou guardar na blockchain."],
    ["If the tool is good and people pay to use it, the token may gain a use.", "Se a ferramenta for boa e as pessoas pagarem para usar, o token pode ganhar uso."], ["Something working that a person can try today, and people coming back to it.", "Uma coisa funcionando que a pessoa possa testar hoje, e gente voltando para usar."]],
  data: [["Data and alerts", "Dados e avisos"], ["Its site is about information: data, alerts and panels to see what is happening.", "O site trata de informação: dados, avisos e painéis para ver o que está acontecendo."],
    ["If the information is good and people pay for it, the token may gain a use.", "Se a informação for boa e as pessoas pagarem por ela, o token pode ganhar uso."], ["Customers who pay for the data every month.", "Clientes que paguem pelos dados todo mês."]],
  meme: [["Meme", "Meme"], ["It is a meme: a character and a community, with no product described on the site.", "É um meme: um personagem e uma comunidade, sem produto descrito no site."],
    ["A meme goes up when attention arrives, and down when it leaves. If the community grows, more people may want it.", "Meme sobe quando a atenção chega, e cai quando ela vai embora. Se a comunidade crescer, mais gente pode querer."], ["Attention that lasts more than a few days.", "Atenção que dure mais que alguns dias."]],
};
// what its own site admits, found by the robot: a title for each thing. The proof is the sentence, with the page it came from
const NXTYF = {
  AUDIT: [["No outside audit yet.", "Ainda sem auditoria de fora."], ["An audit by somebody from outside. The project itself says that it is missing.", "Uma auditoria de alguém de fora. O próprio projeto diz que falta."], /audit|checked the code/i],
  TESTNET: [["It still runs on a test network.", "Ainda roda numa rede de testes."], ["To leave the test network. The project itself says that it runs there.", "Sair da rede de testes. O próprio projeto diz que roda nela."], /test ?net|test network/i],
  PAPER: [["Part of it is simulated, with no real money.", "Uma parte é simulada, sem dinheiro de verdade."], ["To work with real money. Today a part of it is only simulated.", "Funcionar com dinheiro de verdade. Hoje uma parte é só simulada."], /simulat|paper|real money/i],
  NOTLIVE: [["Something it announces does not work yet.", "Uma coisa que ele anuncia ainda não funciona."], ["To deliver what it announces. A part of it does not work yet.", "Entregar o que anuncia. Uma parte ainda não funciona."], /not (?:yet )?(?:live|open)|isn't live|not work|closed|switched o|does not run|not being paid|coming soon/i],
  ONEHAND: [["One person or one server holds an important part.", "Uma pessoa só, ou um servidor só, segura uma parte importante."], ["More hands: today an important part depends on only one.", "Mais mãos: hoje uma parte importante depende de uma só."], /single|one (?:person|server|robot)|only \d servers|a robot of the project/i],
  NORIGHT: [["The token gives no right over the project.", "O token não dá direito sobre o projeto."], ["A reason to hold the token. The site itself says that it gives no right over the project.", "Um motivo para ter o token. O próprio site diz que ele não dá direito sobre o projeto."], /no right|no claim|unlocks nothing|gives nothing|not to the token/i],
  TAX: [["Each trade pays a tax.", "Cada negociação paga uma taxa."], ["Volume big enough to be worth the tax of each trade.", "Volume que faça valer a taxa de cada negociação."], /\btax\b|(?:each|every) trade (?:of \S+ )?(?:also )?pays/i],
};
const nxTyWeb = t => t.web || (t.kr || {}).web || (nxTyOf(t).site || {}).u || (nxTyOf(t).lk || {}).w || "", nxTyX = t => t.xu || (t.kr || {}).xu || ((nxTyOf(t).lk || {}).x ? "https://x.com/" + nxTyOf(t).lk.x : "");
function nxTyOf(t) { const m = t && NXTY.by.get(nxThKey(t)); return m && m.d || {}; }
// asked for when the token is opened, and again every five minutes while it stays open
function nxTyLoad(t) {
  const a = nxThKey(t), m = NXTY.by.get(a) || {};
  if (m.wait || Date.now() - (m.at || 0) < (m.d ? 3e5 : 2e4) || document.hidden) return;
  m.wait = 1; NXTY.by.set(a, m); NXTY.by.size > 60 && NXTY.by.delete(NXTY.by.keys().next().value);
  fetch("/api/activity?st=" + a).then(r => r.ok ? r.json() : Promise.reject(Error(r.status))).then(d => { d && d.token === a && (m.d = d); }).catch(() => {}).finally(() => { m.wait = 0; m.at = Date.now(); ut.view === "token" && se[ut.id] === t && nxPxSync(); });
}
const nxTyCap = s => s.charAt(0).toUpperCase() + s.slice(1), nxTyPc = v => v > 0 && v < .01 ? nxV3T("less than 0.01%", "menos de 0,01%") : nxV3Num(v, v < 10 ? 2 : 1) + "%";
const nxTyDate = s => new Date(s * 1000).toLocaleDateString(nxV3T("en-US", "pt-BR"), {...nxV3T({month: "short", day: "numeric"}, {day: "numeric", month: "short"}), ...(new Date(s * 1000).getUTCFullYear() !== new Date().getUTCFullYear() ? {year: "numeric"} : {}), timeZone: "UTC"});
const nxTyQ = s => `<q>${_(s)}</q>`, nxTyBare = t => (nxTyOf(t).lk ? !nxTyWeb(t) && !nxTyX(t) : false);
const nxTyOut = t => { const r = nxV3Rej(t); return !!r && r.k === "perm"; };

// ---- RED FLAG: what the robot found on the project's own site, without repeating what we wrote about the same thing
function nxTyFlags(t, k) {
  const y = nxTyOf(t), w = y.site || {}, con = k && k.con || [], said = f => con.some(c => NXTYF[f].at(-1).test(c.t[0] + " " + c.d[0]));
  const L = (w.f || []).filter(f => NXTYF[f[0]] && !said(f[0])).map(f => ({src: "site", bot: 1, t: NXTYF[f[0]][0], q: f[1], u: f[2]}));
  if (nxTyBare(t)) L.push({src: "site", live: 1, t: nxV3T("No website and no X", "Sem site e sem X"), d: nxV3T("Nobody filled them in on its page of DEX Screener: there is nowhere to read what it is, and nobody to ask.", "Ninguém preencheu na página dele na DEX Screener: não há onde ler o que ele é, nem para quem perguntar.")});
  return L;
}
// one that we wrote and that is not on the site any more, by two readings in a row of the robot, leaves by itself
const nxTyCon = (t, k) => { const gone = (nxTyOf(t).site || {}).away || []; return (k && k.con || []).filter(c => !(c.src === "site" && gone.some(f => NXTYF[f].at(-1).test(c.t[0])))); };

// ---- THESIS of a token nobody wrote about: the same three cards
function nxTyThesis(t) {
  const y = nxTyOf(t), w = y.site || {}, web = nxTyWeb(t), x = nxTyX(t), says = w.d || (t.pj || (t.kr || {}).pj || {}).d || "", g = t.gate || {}, out = nxTyOut(t), nm = (y.lk || {}).nm, net = nxNet(t.chain).s;
  const K = NXTYK[w.k], P = w.pad, bare = !web, lp = typeof NXLP === "object" && t.lp && NXLP[t.lp] ? NXLP[t.lp].n : "", born = (y.dev || {}).ts || t.born;
  const kind = K ? K[0] : bare ? x ? ["Only an X account", "Só uma conta no X"] : ["No project shown", "Sem projeto à mostra"] : P ? ["Token of a launchpad", "Token de um lançador"] : ["What the site says", "O que o site diz"];
  const line = K ? K[1] : says ? null : bare ? x ? ["It has no website: all there is to read is its X account.", "Não tem site: tudo o que há para ler é a conta dele no X."] : ["Nobody says in public what this token is for.", "Ninguém diz em público para que serve este token."]
    : P ? ["Its site is only its page on the launchpad: it says nothing about the token itself.", "O site é só a página dele no lançador: não diz nada sobre o token."] : ["The site shows no description that our robot can read.", "O site não mostra uma descrição que o nosso robô consiga ler."];
  const how = says && !P ? `<p>${nxV3T("In the project's own words:", "Nas palavras do projeto, em inglês:")} ${nxTyQ(says)}</p>`
    : `<p>${_(nxV3T(`${nm ? `On the blockchain its name is “${nm}”. It` : "It"} was launched${lp ? " on " + lp : ""} and is traded on ${net}.`, `${nm ? `Na blockchain o nome dele é “${nm}”. Foi` : "Foi"} lançado${lp ? " na " + lp : ""} e é negociado na ${net}.`))}</p>`;
  const why = K && !(K === NXTYK.meme && !says) ? K[2] : bare || P ? ["With no product to look at, only attention moves the price: up while people arrive, down when they leave.", "Sem um produto para olhar, só a atenção mexe no preço: sobe enquanto chega gente, cai quando ela vai embora."]
    : ["If the project delivers what its site says, and people from outside start to use it, more people may want the token.", "Se o projeto entregar o que o site diz, e gente de fora começar a usar, mais gente pode querer o token."];
  const f0 = (w.f || []).find(f => NXTYF[f[0]]), must = f0 ? NXTYF[f0[0]][1] : K ? K[3] : bare ? x ? ["A website that says what it is and what the token is for.", "Um site que diga o que ele é e para que serve o token."] : ["Somebody to say in public what it is: a website, an X account, a name.", "Alguém que diga em público o que ele é: um site, uma conta no X, um nome."]
    : ["Proof that people from outside use it, and a clear use for the token.", "A prova de que gente de fora usa, e um uso claro para o token."];
  const has = [born && [`On the market since ${nxTyDate(born)}`, `No mercado desde ${nxTyDate(born)}`], g.hc > 0 && [`${nxV3Num(g.hc)} holders`, `${nxV3Num(g.hc)} donos`], t.liq > 0 && !out && [`${nxV3Usd(t.liq)} of liquidity`, `${nxV3Usd(t.liq)} de liquidez`],
    t.nw > 0 && [`${t.nw} ${t.nw === 1 ? "wallet" : "wallets"} of our map traded it`, `${t.nw} ${t.nw === 1 ? "carteira do nosso mapa negociou" : "carteiras do nosso mapa negociaram"} ele`]].filter(Boolean).slice(0, 4);
  const links = [w.gh && nxThA(w.gh, nxV3T("Open code", "Código aberto")), w.docs && nxThA(w.docs, nxV3T("Documents", "Documentos"))].filter(Boolean);
  return {kind, line: line ? _(nxThL(line)) : nxTyQ(says), stage: w.beta ? ["In testing (beta)", "Em teste (beta)"] : born && Date.now() / 1000 - born < 7 * 86400 ? ["Born this week", "Nasceu nesta semana"] : ["In the market", "No mercado"], how: line === null ? "" : how,
    why: out ? ["None for us: this token was rejected. The reason is in RED FLAG.", "Nenhum para nós: este token foi rejeitado. O motivo está em RED FLAG."] : why, must, has, links,
    src: nxV3T("Put together by our robot from ", "Montado pelo nosso robô a partir ") + (web ? nxV3T("", "de ") + nxThA(web, nxThHost(web)) + nxV3T(" and the blockchain", " e da blockchain") : nxV3T("the blockchain", "da blockchain")) + (w.at ? nxV3T(`. Site read ${nxV3Mins(w.at)}`, `. Site lido ${nxV3Mins(w.at)}`) : "") + nxV3T(". Not a recommendation.", ". Não é recomendação.")};
}

// ---- DEV: what the wallet that launched it did, in numbers read on the blockchain
function nxTyDid(t) {
  const y = nxTyOf(t).dev || {}, g = t.gate || {}, T = (en, pt, a, b) => [nxV3T(en, pt), a ? nxV3T(a, b) : ""], n = (v, a, b) => v === 1 ? a : b.replace("#", v), out = [];
  if (y.fac && self.nxBankr) nxBankr(y.fac, nxV3T(0, 1)).forEach(x => out.push([x, ""]));
  if (y.ts || t.born) out.push(T(`Launched it on ${nxTyDate(y.ts || t.born)}`, `Lançou em ${nxTyDate(y.ts || t.born)}`));
  if (y.got > 0) out.push(y.got >= 99.9 ? T("The whole supply was born in this wallet", "O supply inteiro nasceu nesta carteira") : T(`Got ${nxTyPc(y.got)} of the supply at the launch`, `Ficou com ${nxTyPc(y.got)} do supply no lançamento`));
  if (y.buys > 0) out.push(y.got > 0 ? T(n(y.buys, "Bought once more afterwards", "Bought # more times afterwards"), n(y.buys, "Comprou mais uma vez depois", "Comprou mais # vezes depois")) : T(n(y.buys, "Bought once", "Bought # times"), n(y.buys, "Comprou uma vez", "Comprou # vezes")));
  if (y.burn > 0) out.push(T(`Burned ${nxTyPc(y.burn)}`, `Queimou ${nxTyPc(y.burn)}`, "Destroyed for good", "Destruído para sempre"));
  if (y.lock > 0) out.push(T(`Sent ${nxTyPc(y.lock)} to contracts`, `Mandou ${nxTyPc(y.lock)} para contratos`, "A lock, a reward or the pool: it is not a sale", "Uma trava, um prêmio ou o pool: não é venda"));
  if (y.fees > 0) out.push(T(n(y.fees, "Took out trading fees once", "Took out trading fees # times"), n(y.fees, "Sacou taxas das negociações uma vez", "Sacou taxas das negociações # vezes"), "What the launchpad pays the dev for the trades: it is not a sale", "O que o launchpad paga ao dev pelas negociações: não é venda"));
  if (y.auto > 0) out.push(T(n(y.auto, "The launchpad sold for it once", "The launchpad sold for it # times"), n(y.auto, "O launchpad vendeu por ela uma vez", "O launchpad vendeu por ela # vezes"), "By itself, at each rise, and the money went to this wallet: it counts as a sale by the dev", "Sozinho, a cada subida, e o dinheiro foi para esta carteira: vale como venda do dev"));
  if (y.sold > (y.auto || 0)) out.push(T(n(y.sold - (y.auto || 0), "Sold once", "Sold # times"), n(y.sold - (y.auto || 0), "Vendeu uma vez", "Vendeu # vezes")));
  if (y.side > 0) out.push(T("A wallet linked to it sold", "Uma carteira ligada a ela vendeu"));
  if (!(y.sold > 0 || y.side > 0) && nxThClean(t)) out.push(T("Never sold", "Nunca vendeu"));
  if (Number.isFinite(y.now)) { const all = Number.isFinite(g.dh) ? g.dh : y.all, more = all > y.now + .05; out.push(T(y.now > 0 ? `Holds ${nxTyPc(y.now)} now` : "Holds nothing now", y.now > 0 ? `Segura ${nxTyPc(y.now)} agora` : "Não segura nada agora", more ? `With the wallets linked to it: ${nxTyPc(all)}` : "", more ? `Com as carteiras ligadas a ela: ${nxTyPc(all)}` : "")); }
  if (y.made > 0) out.push(T(n(y.made, "Had already launched another token", "Had already launched # other tokens"), n(y.made, "Já tinha lançado outro token", "Já tinha lançado outros # tokens")));
  return out;
}
const nxTyDvA = t => { const a = (nxTyOf(t).dev || {}).a || t.dv || (t.kr || {}).dv; return /^0x[0-9a-f]{40}$/.test(a || "") ? a : ""; };
const nxTyDidH = t => nxTyDid(t).map(d => `<li>${_(d[0])}${d[1] ? `<small>${_(d[1])}</small>` : ""}</li>`).join("");
const nxTyRead = t => { const a = nxTyDvA(t), y = nxTyOf(t).dev || {}; return `<p class="src">${nxV3T("Read on the blockchain", "Lido na blockchain")}${y.at ? " " + nxV3Mins(y.at) : ""}${a ? ": " + nxThA(nxNet(t.chain).x + "/address/" + a, a.slice(0, 6) + "…" + a.slice(-4)) : ""}. ${nxV3T("An address does not say who the person is.", "Endereço não diz quem é a pessoa.")}</p>`; };
function nxTyDev(t) {
  const y = nxTyOf(t), a = nxTyDvA(t), web = nxTyWeb(t), x = nxTyX(t), li = nxTyDidH(t), sold = (y.dev || {}).sold > 0 || (y.dev || {}).side > 0;
  return `<div class="vw"><div class="two"><article class="cd"><div class="who big"><i class="q">?</i><div><strong>${nxV3T("No public name", "Sem nome público")}</strong><small>${a ? nxV3T("Launched by ", "Lançado por ") + a.slice(0, 6) + "…" + a.slice(-4) : nxV3T("The wallet that launched it was not read yet", "A carteira que lançou ainda não foi lida")}</small></div></div>
    <footer class="tp">${sold ? `<em class="r">${nxV3T("Sold", "Vendeu")}</em>` : nxThClean(t) ? `<em class="g">${nxV3T("Never sold", "Nunca vendeu")}</em>` : ""}<em class="o">${nxV3T("Name not published", "Nome não publicado")}</em></footer>
    <p>${nxV3T("In what we have read of the project, nobody says who is behind it. What we can show is what the wallet that launched it did.", "No que já lemos do projeto, ninguém diz quem está por trás. O que dá para mostrar é o que a carteira que lançou fez.")}</p>
    <nav class="ft">${web ? nxThA(web, nxV3T("WEBSITE ↗", "SITE ↗"), "bt") : ""}${x ? nxThA(x, nxV3T("X OF THE PROJECT ↗", "X DO PROJETO ↗"), "bt") : ""}</nav></article>
    <article class="cd"><header><b>${nxV3T("What this wallet did", "O que essa carteira fez")}</b></header>${li ? `<ul>${li}</ul>` : `<p>${nxV3T("Our robot has not finished reading it. It shows up here by itself.", "O nosso robô ainda não terminou de ler. Aparece aqui sozinho.")}</p>`}
    ${t.dv ? `<nav><button type="button" class="bt" data-dv="${_(t.id)}">${nxV3T("DEV WALLET ›", "CARTEIRA DO DEV ›")}</button></nav>` : ""}${nxTyRead(t)}</article></div></div>`;
}

// ---- CALLS: who is talking about it. What the chain says of the wallets that signed (it changes: the robot looks again every half hour)
function nxTyWho(t, k) {
  const c = nxTyOf(t).calls, by = new Map((c && c.l || []).map(x => [x[0], x])), W = (k && k.calls || []).map(o => {
    const r = o.w && by.get(o.w.toLowerCase());
    // the balance of now is worth more than what we wrote that day about the same wallet
    return !r || r[4] === "u" || r[4] === "n" ? o : {...o, sold: r[4] === "s" ? 1 : 0, part: r[4] === "p", holds: r[4] === "h", rd: c.at, more: o.more && /\bs(?:old|ell)/i.test(o.more[0]) ? null : o.more};
  }), said = new Set(W.map(o => (o.w || "").toLowerCase())), dev = nxTyDvA(t);
  const N = (c && c.l || []).filter(x => !said.has(x[0])).sort((a, b) => (b[0] === dev) - (a[0] === dev) || b[1] - a[1]);
  return {W, N: N.slice(0, 6), more: Math.max(0, N.length - 6), at: c && c.at, dev};
}
function nxTySaid(t, x, at, dev) {
  const now = nxV3Value(t), p = x[2] > 0 && now > 0 ? (now / x[2] - 1) * 100 : null, cl = p >= 0 ? "up" : "dn", me = x[0] === dev;
  const st = {s: ["SOLD AFTERWARDS", "VENDEU DEPOIS", ""], p: ["SOLD A PART", "VENDEU UMA PARTE", ""], h: ["STILL HOLDS IT", "AINDA SEGURA", " in"], n: ["HELD NONE WHEN IT SPOKE", "NÃO TINHA NENHUM QUANDO FALOU", ""], u: ["WALLET NOT READ NOW", "CARTEIRA NÃO LIDA AGORA", ""]}[x[4]];
  return `<article class="cd"><div class="who"><i${me ? ' class="d"' : ""}>${me ? "D" : "W"}</i><div><strong>${x[0].slice(0, 6)}…${x[0].slice(-4)}</strong><small>Hookit · ${nxTyDate(x[1])}</small></div></div>
    <p class="say">${me ? nxV3T("It is the very wallet that launched the token, recommending it.", "É a própria carteira que lançou o token, recomendando ele.") : x[3] > 1 ? nxV3T(`Recommended it ${x[3]} times, signing with the wallet.`, `Recomendou ${x[3]} vezes, assinando com a carteira.`) : nxV3T("Recommended it, signing with the wallet.", "Recomendou, assinando com a carteira.")}</p>
    ${p === null ? "" : `<div class="then ${cl}"><div><b>${nxV3Usd(x[2])}</b><small>${nxV3T("worth when they spoke", "valia quando falou")}</small></div><i></i><div><b class="${cl}">${nxPxPct(p)}</b><small>${nxV3T("until now", "até agora")}</small></div></div>`}
    <strong class="stp${st[2]}">${nxV3T(st[0], st[1])}</strong><p class="mo">${nxV3T("Balance read ", "Saldo lido ")}${nxV3Mins(at)}.</p><nav>${nxThA("https://www.hookit.fun/token/" + nxThKey(t), nxV3T("SEE IT THERE ↗", "VER LÁ ↗"), "bt")}</nav></article>`;
}
function nxTyPaid(t) {
  const p = nxTyOf(t).pay;
  if (!p) return "";
  const W = {P: ["Its page there", "A página dele lá"], A: ["An ad", "Um anúncio"], T: ["A place on the trending bar", "Um lugar na barra dos mais vistos"], C: ["A page made by the community, not by the dev", "Uma página feita pela comunidade, não pelo dev"]}, ad = p.b > 0 || p.o.some(x => x[0] === "A" || x[0] === "T");
  if (!p.o.length && !p.b) return `<article class="cd"><header><b>DEX SCREENER</b></header><h3>${nxV3T("Nobody paid to show it.", "Ninguém pagou para mostrar.")}</h3><p>${nxV3T("No page, no ad and no boost paid there.", "Nenhuma página, nenhum anúncio e nenhum impulso pago lá.")}</p><p class="mo">${nxV3T("Read ", "Lido ")}${nxV3Mins(p.at)}.</p></article>`;
  return `<article class="cd"><header><b>DEX SCREENER</b></header><h3>${ad ? nxV3T("Somebody paid to have it seen.", "Alguém pagou para ele ser visto.") : nxV3T("The project paid for its page.", "O projeto pagou pela página.")}</h3><ul>${p.o.map(x => `<li>${nxThL(W[x[0]])}<small>${nxTyDate(x[1])}</small></li>`).join("")}${p.b > 0 ? `<li>${nxV3T(`${p.b} paid boosts now`, `${p.b} impulsos pagos agora`)}</li>` : ""}</ul>
    <p>${ad ? nxV3T("An ad is not a recommendation: anybody can pay for it.", "Anúncio não é recomendação: qualquer pessoa pode pagar.") : nxV3T("It puts the picture and the links there. It says nothing about the token being good.", "Isso põe a foto e os links lá. Não diz que o token é bom.")}</p><p class="mo">${nxV3T("Read ", "Lido ")}${nxV3Mins(p.at)}.</p></article>`;
}
function nxTyNow(t, none) {
  const q = s => "https://x.com/search?f=live&q=" + encodeURIComponent(s), sym = t.sym.split("·")[0];
  return `<article class="cd"><header><b>X</b><span>${nxV3T("LIVE", "AO VIVO")}</span></header><h3>${none ? nxV3T("No recommendation found so far.", "Nenhuma recomendação achada até agora.") : nxV3T("Who is talking about it right now", "Quem está falando dele agora")}</h3>
    <p>${none ? nxV3T("X does not let robots read the posts, so somebody may be talking about it there. Tap to see the posts of this moment.", "O X não deixa robôs lerem os posts, então pode ter gente falando dele lá. Toque para ver os posts deste momento.") : nxV3T("X does not let robots read the posts. Tap to see the ones of this moment.", "O X não deixa robôs lerem os posts. Toque para ver os deste momento.")}</p>
    <nav>${nxThA(q(t.full), nxV3T("BY ADDRESS ↗", "PELO ENDEREÇO ↗"), "bt")}${nxThA(q(sym), nxV3T("BY NAME ↗", "PELO NOME ↗"), "bt")}</nav></article>`;
}

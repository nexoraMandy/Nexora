/*nx-th*/
// THE THESIS OF AN OPEN TOKEN (26/12/2026, the owner: "uma terceira tela, que é a de tese"). Beside MAP and PRICE:
// THESIS (what it is, why it could be worth more, what is missing), DEV (only who shows up in public), CALLS (who spoke of it, and what it was worth then)
// and RED FLAG. The texts are written by us from the site and the posts of each project (data/nexora_theses.json) and say where each thing came from;
// "never sold" and the value now are read from the live data. Since 29/12/2026 every token has THESIS, DEV and CALLS (RED FLAG only when there is one): what nobody
// wrote is put together from the readings of the robot (token_story.js), which also keeps the written ones up to date.
// Style A of the prototypes (the owner, 27/12/2026: "Quero a opção A coloque no pc e telefone"): one idea to a card, one card at a time, passed sideways.
// On a wide frame (three fit side by side) all of them are on the table.
const NXTH = {on: "", el: null, d: null, wait: 0, bad: 0, key: "", html: "", pg: 0, hd: null, gt: 0};
const nxThKey = t => t ? t.full.toLowerCase() : "";
const nxThL = x => Array.isArray(x) ? nxV3T(x[0], x[1]) : x;
// what the site itself measured against it: it left the list, and why (a weak market is not a red flag)
function nxThLive(t) { const r = nxV3Rej(t), h = nxV3Hands(t); return h.length ? h.map(x => ({src: "site", live: 1, t: nxV3Up(x), d: nxV3Held(r) ? nxV3T("Too much in one hand: the token is off the list until this changes.", "Supply demais numa mão só: o token fica fora da lista até isso mudar.") : r && (r.why || []).includes("SUPPLY_WATCH") ? nxV3T("The token is under observation, without a buy button, until this goes down. An address does not say who the person is.", "O token está em observação, sem botão de compra, até isso diminuir. Endereço não diz quem é a pessoa.") : nxV3T("A sale of it brings the price down. An address does not say who the person is: this is only what the wallets did.", "Uma venda disso derruba o preço. Endereço não diz quem é a pessoa: isto é só o que as carteiras fizeram.")})) : r && r.k === "perm" ? [{src: "site", live: 1, t: nxV3WhyText(r.why, t), d: nxV3T("The token left the TOP TOKENS for good.", "O token saiu do TOP TOKENS de vez.")}]
    : r && (r.why || []).some(c => c === "HOUSE_BOTS" || c === "FELL_SINCE_FOUND" || c === "NAME_UNPROVEN") ? [{src: "site", live: 1, t: nxV3Up(nxV3WhyText(r.why, t)), d: nxV3T("The token is off the list. It is read again, and comes back only if this changes.", "O token está fora da lista. Ele é relido, e só volta se isso mudar.")}] : nxThFell(t); }
// half or more of what it was worth when the site found it is gone (29/12/2026, $RUNNER: it fell 71% on our own list and no screen called it a red flag)
function nxThFell(t) {
  const f = nxV3Found(t);
  return f && f.now <= -50 ? [{src: "site", live: 1, t: nxV3T(`It fell ${Math.round(-f.now)}% since NEXORA found it.`, `Caiu ${Math.round(-f.now)}% desde que a NEXORA achou ele.`),
    d: (nxV3FellText(t.fw) ? nxV3FellText(t.fw) + ". " : "") + nxV3T(`It was worth ${nxV3Usd(f.v)} then. A token that falls this much is examined again to decide whether it stays.`, `Valia ${nxV3Usd(f.v)} naquele dia. Token que cai assim passa por uma nova análise, que decide se ele fica.`)}] : [];
}
// ALERT: a serious red flag written by us (`al` in data/nexora_theses.json; owner, 29/12/2026: "red flags grave deixa um alerta apenas"): the token stays on the list and the page says it at once, before
// anybody opens the tab. What the project took off its own site is no longer said (stories.py)
const nxThAl = t => (t && NXTHS.al && NXTHS.al[nxThKey(t)] || []).length ? nxTyCon(t, {con: NXTHS.al[nxThKey(t)]}) : [];
function nxThAlarm(t) {
  const L = nxV3Rej(t) ? [] : nxThAl(t);
  return L.length ? `<div class="nx-v3-rejb nxth-al" role="status"><b>${nxV3T("ALERT", "ALERTA")}</b><span>${_(nxThL(L[0].t))}</span><small>${_(nxThL(L[0].d))}</small><button type="button" data-thr>${nxV3T("SEE THE RED FLAG ›", "VER A RED FLAG ›")}</button></div>` : "";
}
document.addEventListener("click", e => {
  if (!e.target.closest || !e.target.closest("[data-thr]") || ut.view !== "token") return;
  e.preventDefault(); nxThShow("r"); nxPxSync();
  X("#g").parentElement.scrollIntoView({block: "start", behavior: "instant"});
});
// the tabs this token has: t = thesis, d = dev, c = calls, r = red flag
const nxThK = t => NXTH.d && NXTH.d[nxThKey(t)] || null, nxThWr = t => NXTHS.has[nxThKey(t)] || "";
// a red flag of ours that says the same as a reason of the robot, with its numbers (`of` = the code), takes its place
function nxThReds(t, k) { const own = nxTyCon(t, k), r = nxThLive(t).filter(c => !(c.c && own.some(o => o.of === c.c))); return [...r, ...own, ...nxTyFlags(t, k)]; }
function nxThHas(t) { return !t ? "" : "tdc" + (nxThWr(t).includes("r") && !nxThK(t) || nxThReds(t, nxThK(t)).length ? "r" : ""); }
function nxThOn() { return NXTH.on && ut.view === "token" && nxThHas(se[ut.id]).includes(NXTH.on) ? NXTH.on : ""; }
function nxThShow(v) {
  NXTH.on = /^[tdcr]$/.test(v) ? v : ""; NXTH.pg = 0;
  nxPxShow(v === "1");
  if (!NXTH.on) return;
  const f = X("#g").parentElement, r = f.getBoundingClientRect();      // opened from the middle of a long page: the beginning of the card comes into view
  innerWidth <= 860 && r.top < 0 && f.scrollIntoView({block: "start", behavior: "instant"});
}
function nxThSync(f, h) {
  const L = NXTH, on = nxThOn(), has = nxThHas(se[ut.id]);
  if (!L.el) {
    L.el = document.createElement("div"); L.el.id = "nxth"; f.append(L.el);
    for (const k of ["pointerdown", "dblclick", "wheel", "keydown", "touchstart"]) L.el.addEventListener(k, e => e.stopPropagation(), {passive: true});
    L.el.addEventListener("scroll", () => { L.sc = 1; nxThMore(); }, {passive: true}); addEventListener("resize", () => nxThOn() && (nxThMore(), nxThDots()));
    L.el.addEventListener("keydown", e => {
      const s = {ArrowLeft: -1, ArrowRight: 1}[e.key];
      s && e.target.closest(".deck, .dots") && (e.preventDefault(), nxThPage(nxThAt() + s));
    });
    L.el.addEventListener("click", e => {
      const b = e.target.closest("[data-pg]");
      e.target.closest("[data-again]") && (L.bad = 0, nxThLoad(), nxThDraw());
      const D = L.el.querySelector(".deck"), c = e.target.closest(".deck .cd"), at = nxThAt();
      if (b) nxThPage(b.dataset.pg === "-" ? at - 1 : b.dataset.pg === "+" ? at + 1 : +b.dataset.pg);
      else if (c && D.scrollWidth > D.clientWidth + 4 && [...D.children].indexOf(c) !== at) { e.preventDefault(); nxThPage([...D.children].indexOf(c)); }      // the next card, showing at the edge
      e.target.closest("[data-dv]") || e.stopPropagation();
    });
  }
  L.el.hidden = !on; f.classList.toggle("nxth-on", !!on); f.classList.toggle("nxth-has", !!has); f.classList.toggle("nxth-many", has.length > 1);
  if (on) h = h.replace('data-px="0" aria-pressed="true"', 'data-px="0" aria-pressed="false"');
  for (const [k, w] of [["t", nxV3T("THESIS", "TESE")], ["d", "DEV"], ["c", "CALLS"], ["r", "RED FLAG"]]) if (has.includes(k)) h += `<button type="button" data-px="${k}" aria-pressed="${on === k}"${k === "r" ? ` class="rf${nxThAl(se[ut.id]).length ? " al" : ""}"` : ""}>${w}</button>`;
  NXPX.seg.innerHTML !== h && (NXPX.seg.innerHTML = h);
  nxThHead(); nxTyLoad(se[ut.id]);
  if (on) { nxThLoad(); nxThDraw(); }
}
function nxThHide(f) { NXTH.on = ""; nxThHead(); NXTH.el && (NXTH.el.hidden = true); for (const c of ["nxth-on", "nxth-has", "nxth-many"]) f.classList.remove(c); }
// whose card this is, always at hand: the picture and the value now. On the phone, in the bar of the open token; on the computer, beside the tabs of the cards
function nxThHead() {
  const L = NXTH, t = ut.view === "token" ? se[ut.id] : null, bar = X(".tbar"), f = X("#g").parentElement;
  if (!L.hd) { L.hd = ["nxthv", "nxthp"].map((id, i) => { const e = document.createElement("div"); e.id = id; (i ? f : bar).append(e); return e; }); }
  const q = t && typeof nxMarket === "object" && nxMarket.quotes[nxMarketKey(t)] || {}, c = t ? Number.isFinite(q.change24h) ? q.change24h : t.chg24 : null, v = t && nxV3Value(t);
  const h = !t ? "" : (typeof nxLgImg === "function" ? nxLgImg(t) : "") + (v > 0 ? `<span><b>${nxV3Usd(v)}</b>${Number.isFinite(c) ? `<small class="${c >= 0 ? "up" : "dn"}">${nxPxPct(c)}<i> ${nxV3T("in 24h", "em 24h")}</i></small>` : ""}</span>` : "");
  bar.classList.toggle("nxth-h", !!t);
  if (L.hh !== h) { L.hh = h; for (const e of L.hd) e.innerHTML = h; }
}
function nxThLoad() {
  const L = NXTH;
  if (L.d || L.wait || Date.now() - L.bad < 15000) return;
  L.wait = 1;
  fetch(NXTHS.f).then(r => r.ok ? r.json() : Promise.reject(Error(r.status))).then(d => { L.d = d.tokens; }).catch(() => { L.bad = Date.now(); }).finally(() => { L.wait = 0; nxThOn() && nxThDraw(); });
}
const nxThDay = s => new Date(s + "T12:00:00Z").toLocaleDateString(nxV3T("en-US", "pt-BR"), nxV3T(1, 0) ? {month: "short", day: "numeric", timeZone: "UTC"} : {day: "numeric", month: "long", timeZone: "UTC"});
const nxThA = (u, w, c = "") => /^https:\/\//.test(u || "") ? `<a class="${c}" href="${_(u)}" target="_blank" rel="noopener nofollow">${_(w)}</a>` : "";
const nxThHost = u => String(u).replace(/^https:\/\/(www\.)?/, "").split("/")[0];
// "the dev never sold" is never written by hand: it is what the last reading of the chain says
const nxThClean = t => (t.gate || {}).dev === "CLEAN" && !nxV3Rej(t);
// the stage of the first card has the colour of the picture of the token (nxLgCol), as the bubble has; without a picture, the blue of the site
function nxThGlow(t) { const p = typeof nxLgPic === "function" ? nxLgPic(t) : null; return p && p.ok ? ` style="--gl:rgb(${nxLgCol(p).map(v => Math.round(v * .6)).join(",")})"` : ""; }
function nxThThesis(t, k) {
  const y = k ? null : nxTyThesis(t), sr = nxTyOf(t).site;
  const src = y ? `<p class="src">${y.src}</p>` : `<p class="src">${nxV3T("Written by NEXORA from", "Escrito pela NEXORA a partir de")} ${nxThA(k.site, nxThHost(k.site))} · ${nxThDay(k.at)}. ${sr && sr.at ? nxV3T("Our robot read the site again ", "O nosso robô releu o site ") + nxV3Mins(sr.at) + ". " : ""}${nxV3T("Not a recommendation.", "Não é recomendação.")}</p>`;
  if (y) k = {kind: y.kind, stage: y.stage, is: null, why: y.why, must: y.must, pro: y.has};
  const n = i => `<span>${i} ${nxV3T("of", "de")} 3</span>`;
  return `<div class="deck" tabindex="0" aria-label="${nxV3T("Thesis, 3 cards", "Tese, 3 cartas")}">
    <article class="cd one"><header><b>${_(nxThL(k.kind))}</b>${n(1)}</header><div class="art"${nxThGlow(t)}><svg viewBox="0 0 320 150" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><g>${[58, 82, 108, 138, 172].map(r => `<circle cx="160" cy="75" r="${r}"/>`).join("")}</g>${[[40, 36], [282, 30], [62, 118], [262, 122], [300, 78], [20, 82], [112, 18], [214, 134]].map((p, i) => `<circle class="s" cx="${p[0]}" cy="${p[1]}" r="${i % 3 + 1.2}"/>`).join("")}</svg>${typeof nxLgImg === "function" ? nxLgImg(t) : `<i class="nxlg"><b>${_(t.sym.slice(1, 3))}</b></i>`}</div>
      <h3>${y ? y.line : _(nxThL(k.line))}</h3><footer><em class="o">${_(nxThL(k.stage))}</em>${nxThClean(t) ? `<em class="g">${nxV3T("Dev never sold", "Dev nunca vendeu")}</em>` : ""}${nxV3Rej(t) && nxV3Rej(t).k === "perm" ? `<em class="r">${nxV3T("Out of the list", "Fora da lista")}</em>` : ""}</footer></article>
    <article class="cd"><header><b>${nxV3T("The bet", "A aposta")}</b>${n(2)}</header>
      ${y ? y.how && `<section><h4>${nxV3T("What it is", "O que é")}</h4>${y.how}</section>` : `<section><h4>${nxV3T("How it works", "Como funciona")}</h4><p>${_(nxThL(k.is))}</p></section>`}<section><h4>${nxV3T("Why it could be worth more", "Por que pode valer mais")}</h4><p>${_(nxThL(k.why))}</p></section></article>
    <article class="cd"><header><b>${nxV3T("What is missing", "O que falta")}</b>${n(3)}</header>
      <section><p class="m">${_(nxThL(k.must))}</p></section><section><h4>${nxV3T("What it already has", "O que já tem")}</h4><ul>${k.pro.map(p => `<li>${_(nxThL(p))}</li>`).join("")}${y && y.links.length ? `<li>${y.links.join(" · ")}</li>` : ""}</ul></section>${src}</article></div>
    <div class="dots"><button type="button" class="ar" data-pg="-" aria-label="${nxV3T("Previous card", "Carta anterior")}">‹</button>${[0, 1, 2].map(i => `<button type="button" data-pg="${i}" aria-label="${nxV3T("Card", "Carta")} ${i + 1}"${i ? "" : ' class="on"'}></button>`).join("")}<button type="button" class="ar" data-pg="+" aria-label="${nxV3T("Next card", "Próxima carta")}">›</button></div>`;
}
function nxThDev(t, k) {
  if (!k || !k.dev) return nxTyDev(t);
  const v = k.dev, did = nxTyDidH(t);
  return `<div class="vw"><div class="two"><article class="cd"><div class="who big"><i>${_(v.n.replace(/^0x/i, "").slice(0, 1).toUpperCase())}</i><div><strong>${_(v.n)}</strong><small>${_(nxThL(v.role))}</small></div></div>
    <footer class="tp"><em class="${v.real ? "g" : "o"}">${v.real ? nxV3T("Uses their own name", "Usa o próprio nome") : nxV3T("Nickname only", "Só apelido")}</em>${nxThClean(t) ? `<em class="g">${nxV3T("Never sold", "Nunca vendeu")}</em>` : ""}</footer><p>${_(nxThL(v.bio))}</p>
    ${(v.posts || []).map(p => `<blockquote><small>${nxV3T("Posted on", "Postou em")} ${nxThDay(p[0])}</small>${_(nxThL(p[1]))} ${nxThA(p[2], nxV3T("See the post", "Ver o post"))}</blockquote>`).join("")}<nav class="ft">${v.links.map(l => nxThA(l[1], nxThL(l[0]) + " ↗", "bt")).join("")}</nav></article>
    <article class="cd"><header><b>${nxV3T("What they built", "O que já fez")}</b></header><ul>${v.work.map(w => `<li>${_(w[0])}<small>${_(nxThL(w[1]))}</small></li>`).join("")}</ul>
    ${did ? `<h4>${nxV3T("What the wallet that launched it did", "O que fez a carteira que lançou")}</h4><ul class="sm">${did}</ul>` : ""}
    ${t.dv ? `<nav><button type="button" class="bt" data-dv="${_(t.id)}">${nxV3T("DEV WALLET ›", "CARTEIRA DO DEV ›")}</button></nav>` : ""}
    <p class="src">${nxV3T("Only what the person or the project published:", "Só o que a pessoa ou o projeto publicou:")} ${nxThA(v.src, nxThHost(v.src))}</p></article></div></div>`;
}
function nxThCalls(t, k) {
  const now = nxV3Value(t), A = nxTyWho(t, k), paid = nxTyPaid(t), all = A.W.length + A.N.length;
  return `<div class="vw"><div class="list n${Math.min(4, all + 1 + (paid ? 1 : 0))}">${all ? "" : nxTyNow(t, 1)}${A.N.filter(x => x[0] === A.dev).map(x => nxTySaid(t, x, A.at, A.dev)).join("")}${A.W.map(c => {
    const p = c.v > 0 && now > 0 ? (now / c.v - 1) * 100 : null, cl = p >= 0 ? "up" : "dn";
    return `<article class="cd"><div class="who"><i>${_(c.n[0].toUpperCase())}</i><div><strong>${_(c.n)}</strong><small>${c.w ? c.w.slice(0, 6) + "…" + c.w.slice(-4) : "@" + _(c.h)} · ${{x: "X", hookit: "Hookit"}[c.net] || _(c.net)} · ${nxThDay(c.at)}</small></div></div><p class="say">${_(nxThL(c.say))}</p>
      ${p === null ? "" : `<div class="then ${cl}"><div><b>${nxV3Usd(c.v)}</b><small>${nxV3T("worth when they spoke", "valia quando falou")}</small></div><i></i><div><b class="${cl}">${nxPxPct(p)}</b><small>${nxV3T("until now", "até agora")}</small></div></div>`}
      <strong class="stp${c.w && !c.sold && !c.part ? " in" : ""}">${!c.w ? nxV3T("NO WALLET PUBLISHED", "NÃO PUBLICOU CARTEIRA") : c.sold ? nxV3T("SOLD AFTERWARDS", "VENDEU DEPOIS") : c.part ? nxV3T("SOLD A PART", "VENDEU UMA PARTE") : c.holds ? nxV3T("STILL HOLDS IT", "AINDA SEGURA") : nxV3T("HAD NOT SOLD ON ", "NÃO TINHA VENDIDO EM ") + nxThDay(c.on)}</strong>${c.more ? `<p class="mo">${_(nxThL(c.more))}</p>` : ""}${c.rd ? `<p class="mo">${nxV3T("Balance read ", "Saldo lido ")}${nxV3Mins(c.rd)}.</p>` : ""}<nav>${nxThA(c.url, nxV3T("SEE THE POST ↗", "VER O POST ↗"), "bt")}</nav></article>`; }).join("")}${A.N.filter(x => x[0] !== A.dev).map(x => nxTySaid(t, x, A.at, A.dev)).join("")}${paid}${all ? nxTyNow(t) : ""}</div>
    <p class="src">${all ? nxV3T("It is what each person said in public, not a signal of the NEXORA. They may hold the token or have been paid to talk about it.", "É o que cada pessoa disse em público, não é sinal da NEXORA. Quem fala pode ter o token ou ter sido pago para falar.") + " " : ""}${nxV3T("Our robot looks again every half hour.", "O nosso robô olha de novo a cada meia hora.")}${A.more ? nxV3T(` And ${A.more} more there.`, ` E mais ${A.more} lá.`) : ""}</p></div>`;
}
function nxThFlags(t, k) {
  const L = nxThReds(t, k), sr = nxTyOf(t).site, who = c => c.live ? nxV3T("Read by our robot", "Lido pelo nosso robô") : c.src === "us" ? nxV3T("Checked by NEXORA", "Conferido pela NEXORA") : c.src === "dev" ? nxV3T("The dev says so", "O dev mesmo diz") : nxV3T("The project says so", "O projeto mesmo diz");
  return `<div class="vw"><div class="list n${Math.min(4, L.length)}">${L.map((c, i) => `<article class="cd rf${c.al ? " al" : ""}"><header><b>${c.al ? nxV3T("ALERT", "ALERTA") + " · " : ""}${who(c)}</b><span>${i + 1} ${nxV3T("of", "de")} ${L.length}</span></header><h3>${_(c.live ? c.t.charAt(0).toUpperCase() + c.t.slice(1) : nxThL(c.t))}</h3><p>${c.bot ? `${nxV3T("On its site:", "No site dele, em inglês:")} ${nxTyQ(c.q)} ${nxThA(c.u, nxV3T("See the page", "Ver a página"))}` : _(nxThL(c.d))}</p></article>`).join("")}</div>
    ${L.some(c => !c.live) ? `<p class="src">${nxV3T("Source", "Fonte")}: ${nxThA(k ? k.site : sr.u, nxThHost(k ? k.site : sr.u))}${k ? " · " + nxThDay(k.at) : ""}${sr && sr.at ? nxV3T(" · read again by our robot ", " · relido pelo nosso robô ") + nxV3Mins(sr.at) : ""}</p>` : ""}</div>`;
}
function nxThDraw() {
  const L = NXTH, on = nxThOn(), t = se[ut.id];
  if (!on || !L.el) return;
  nxThHead();
  const k = nxThK(t), key = t.id + on;
  const h = !k && nxThWr(t) ? L.bad && !L.wait ? `<p class="w">${nxV3T("It did not load now.", "Não carregou agora.")}<button type="button" data-again>${nxV3T("TRY AGAIN", "TENTAR DE NOVO")}</button></p>` : `<p class="w"><i></i></p>` : {t: nxThThesis, d: nxThDev, c: nxThCalls, r: nxThFlags}[on](t, k);
  if (on === "t" && !h.includes("--gl") && !nxV3Rej(t) && L.gt < 6) { clearTimeout(L.gq); L.gq = setTimeout(() => { L.gt++; nxThOn() === "t" && nxThDraw(); }, 700); }      // the picture is still on its way
  if (L.key !== key) L.gt = 0;
  if (L.key === key && L.html === h) return;
  // the same card with a new number (the quote changed): it stays where the person left it
  const same = L.key === key, dk = L.el.querySelector(".deck"), x = same && dk ? dk.scrollLeft : 0;
  const y = same ? L.el.scrollTop : 0;
  L.key = key; L.html = h; L.el.innerHTML = h; L.el.classList.toggle("new", !same); if (same || L.sc) L.el.scrollTop = y;
  // (what depends on the size of the card waits for the picture: asked in the middle of the tap, the browser would work out the whole page twice)
  same ? nxThMore() : (self.nxRaf0 || requestAnimationFrame)(nxThMore);
  const d2 = L.el.querySelector(".deck");
  if (!d2) return;
  d2.scrollLeft = x; nxThDots();
  d2.addEventListener("scroll", nxThDots, {passive: true});
}
// a small notebook: what does not fit in the frame fades at the foot, so one sees that there is more
function nxThMore() { const e = NXTH.el; e.classList.toggle("mr", e.scrollHeight - e.clientHeight - e.scrollTop > 10); }
function nxThStep(d) { const a = d.children; return a.length > 1 ? a[1].offsetLeft - a[0].offsetLeft : 1; }
function nxThAt() { const d = NXTH.el.querySelector(".deck"); return d ? Math.round(d.scrollLeft / nxThStep(d)) : 0; }
function nxThDots() {
  const L = NXTH, n = nxThAt(), d = L.el.querySelector(".deck");
  L.el.querySelectorAll(".dots button:not(.ar)").forEach((b, i) => b.classList.toggle("on", i === n));
  d && [...d.children].forEach((c, i) => c.classList.toggle("on", i === n));
  for (const b of L.el.querySelectorAll(".dots .ar")) b.disabled = b.dataset.pg === "-" ? n < 1 : n > 1;
}
function nxThPage(i) { const d = NXTH.el.querySelector(".deck"); d && d.scrollTo({left: Math.max(0, Math.min(2, i)) * nxThStep(d), behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "instant" : "smooth"}); }

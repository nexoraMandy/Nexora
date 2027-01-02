/* NEXORA · THE DESIGN OF THE CONCEPT, stage 3 (02/01/2027): the pages of their own.
   SIGNALS = every token that entered the list, with the result: what it was worth then, the highest it went while it was there and what it is worth
   now, the ones that went up and the ones that did not (the owner: "Página de sinais com resultado"; "O signals vai ter os sinais além do link para
   o fomo e o altcoinist certo? Com a Mandy dizendo que lá haverá sinais também"). The rows come from the record (/api/activity?sg=1, api/_record.cjs,
   scripts/radar/record.py), with what the page knows live laid over them.
   RECENTLY ADDED, on the tokens page (the owner: "quero algo como recém adicionado… para mostrar as ordem dos sinais da Mandy: esse token entrou,
   esse token saiu"): the same record as a line of time.
   Rules that hold here: the highest never comes without the value of now; a token with no market left counts as a total loss; nothing is promised;
   no weight, cut or part of any rule is shown (only what happened). */
NXUI.pg = {on: null, key: "", sg: null, at: 0, busy: 0, err: 0, f: "all", net: "", sort: "new", n: 30, rows: null, rowsAt: 0};

// ---- a page of its own takes the place of the console; any other place of the menu closes it
function nxUiPg(name, quiet) {
  if (!NXUI.on) return false;
  const S = NXUI.pg;
  let el = X("#nxuipg");
  if (!name) {
    if (!S.on) return false;
    S.on = null; nxUiHtml.classList.remove("nxui-pg"); delete nxUiHtml.dataset.nxpg;
    el && (el.hidden = true, el.innerHTML = "");
    /^#(signals|sinais|guide|guia)$/.test(location.hash) && history.replaceState(null, "", location.pathname + location.search);
    nxUiPgMenu(); nxUiHead(); dispatchEvent(new Event("resize")); typeof nxCvWake === "function" && nxCvWake(400);
    return true;
  }
  if (!el) { el = document.createElement("section"); el.id = "nxuipg"; el.setAttribute("data-noi18n", ""); X("#console").after(el); }
  nxUiLeave(); nxUiPop(null); nxUiPeek(null); nxUiOpt(false);
  typeof NXAP === "object" && NXAP.open && nxApMenu(false);
  S.on = name; S.key = ut.view + ":" + ut.id;
  nxUiHtml.classList.add("nxui-pg"); nxUiHtml.dataset.nxpg = name; el.hidden = false;
  nxUiPgPaint();
  scrollTo({top: 0});
  try { location.hash !== "#" + name && history.replaceState(null, "", "#" + name); } catch (e) {}
  nxUiPgMenu();
  name === "signals" && nxUiSgLoad();
  quiet || i("swoosh");
  return true;
}
function nxUiPgPaint() {
  const el = X("#nxuipg"), S = NXUI.pg;
  if (!el || !S.on) return;
  const y = scrollY;
  el.innerHTML = S.on === "signals" ? nxUiSgHtml() : nxUiGdHtml();
  S.on === "guide" && nxUiGdAfter();
  scrollY !== y && scrollTo({top: y});
}
function nxUiPgMenu() {
  const S = NXUI.pg, b = X("#nxrtb"), nm = X("#nxat .nm");
  Q(".mi[data-menu]").forEach(e => e.classList.toggle("act", e.dataset.menu === nxUiAt()));      // (03 SIGNALS is the menu place "fomo" of before)
  b && b.classList.toggle("act", S.on === "guide");
  S.on && nm && (nm.textContent = S.on === "signals" ? nxUiT("SIGNALS", "SINAIS") : nxUiT("GUIDE", "GUIA"));
  typeof nxApSync === "function" && nxApSync();                    // the bar of the phone: no place is lit while a page of its own is open
}
// the page gives way when the person goes somewhere else (a token, a wallet, another view)
function nxUiPgSee() { const S = NXUI.pg; S && S.on && S.key !== ut.view + ":" + ut.id && nxUiPg(null); }

// ---- SIGNALS: the rows
function nxUiSgLoad(force) {
  const S = NXUI.pg;
  if (S.busy || !force && S.sg && Date.now() - S.at < 110000) return;
  S.busy = 1;
  fetch("/api/activity?sg=1").then(r => r.ok ? r.json() : Promise.reject(r.status)).then(d => { if (d && Array.isArray(d.tokens)) { S.sg = d; S.at = Date.now(); S.err = 0; } else S.err = 1; }, () => { S.err = 1; })
    .then(() => { S.busy = 0; S.rows = null; S.on === "signals" && nxUiPgPaint(); nxUiNewPaint(); });
}
// the record, with what the page knows live laid over it: the place on the list now, the reason it left, the quote of this minute
function nxUiSgRows() {
  const S = NXUI.pg, now = Date.now() / 1e3;
  if (S.rows && Date.now() - S.rowsAt < 4000) return S.rows;
  const by = new Map(), live = {robinhood: !!nxV3Top(), base: !!nxV3Base("base"), ink: !!nxV3Base("ink")};
  for (const r of S.sg ? S.sg.tokens : []) by.set(r.t, {...r});
  for (const t of te) {
    const k = t.kr || {in: t.kin, ip: t.kip, mp: t.kmp, ma: t.kma}, a = String(t.full).toLowerCase();
    let r = by.get(a);
    if (!r) {
      if (!(k.in && k.ip > 0)) continue;
      r = {t: a, c: t.chain, s: String(t.sym).replace(/^\$/, ""), i: k.in, ip: k.ip, mp: Math.max(k.mp || 0, k.ip), ma: k.ma || k.in, n: 1, on: 0};
      by.set(a, r);
    } else if (k.mp > r.mp && Math.abs((k.in || 0) - r.i) < 7200) { r.mp = k.mp; r.ma = k.ma || r.ma; }
    r.tok = t;
    const q = nxV3Quote(t);
    if (q && q.priceUsd > 0) { r.p = q.priceUsd; r.pa = Math.round(q.queriedAt / 1e3); r.q = 1; delete r.x; r.v = Number.isFinite(q.fdv) ? q.fdv : q.marketCap; }
    const rank = nxV3Rank(t), rj = rank ? null : nxV3Rej(t), un = rank || rj ? false : nxV3Unseen(t);
    if (rank) { r.on = 1; r.rank = rank; delete r.o; delete r.w; delete r.k; }
    else if (rj) { r.o = r.on || !r.o ? rj.at || now : r.o; r.on = 0; rj.why && rj.why.length && (r.w = rj.why); r.k = rj.k; }
    else if (un === true) { r.wait = 1; if (r.on) { r.on = 0; r.o = null; } }      // neither on the list nor refused: waiting for a new reading (no exit time is invented)
  }
  const out = [];
  for (const r of by.values()) {
    // on the record as "on the list", but the live list of its chain does not have it: it left after the record was read
    if (r.on && !r.tok && live[r.c]) { r.on = 0; r.o = null; }
    const sp = r.v > 0 && r.p > 0 ? r.v / r.p : r.sp || 0;
    r.then = sp ? r.ip * sp : null;
    r.val = r.x ? null : r.v > 0 ? r.v : sp && r.p ? r.p * sp : null;
    r.hi = (r.mp / r.ip - 1) * 100;
    r.now = r.x ? -100 : r.p > 0 ? (r.p / r.ip - 1) * 100 : null;
    r.now !== null && out.push(r);
  }
  out.sort((a, b) => b.i - a.i);
  S.rows = out; S.rowsAt = Date.now();
  return out;
}
function nxUiSgStats(L) {
  const n = L.length, res = L.map(r => r.now).sort((a, b) => a - b), med = n ? n % 2 ? res[(n - 1) / 2] : (res[n / 2 - 1] + res[n / 2]) / 2 : null;
  const worst = L.reduce((w, r) => !w || r.now < w.now ? r : w, null);
  return {n, on: L.filter(r => r.on).length, up: L.filter(r => r.now > 0).length, med, worst, dead: L.filter(r => r.x).length, h50: L.filter(r => r.hi >= 50).length, h100: L.filter(r => r.hi >= 100).length};
}
function nxUiPct(v, d) { return !Number.isFinite(v) ? "—" : (v > 0 ? "+" : v < 0 ? "−" : "") + nxV3Num(Math.abs(v), d === undefined ? Math.abs(v) >= 100 ? 0 : 1 : d) + "%"; }
function nxUiSgWhy(r) {
  if (!r.w || !r.w.length) return "";
  const t = nxV3WhyText(r.w, r.tok || null, 1);
  return t ? nxV3Up(t) : "";
}
function nxUiSgDex(r) { return "https://dexscreener.com/" + r.c + "/" + (r.u || r.t); }
function nxUiSgPick(L) {
  const S = NXUI.pg, f = S.f;
  let out = L.filter(r => (!S.net || r.c === S.net) && (f === "up" ? r.now > 0 : f === "down" ? r.now <= 0 : f === "on" ? r.on : f === "left" ? !r.on : true));
  const s = S.sort;
  s === "best" ? out.sort((a, b) => b.now - a.now) : s === "worst" ? out.sort((a, b) => a.now - b.now) : s === "high" ? out.sort((a, b) => b.hi - a.hi) : out.sort((a, b) => b.i - a.i);
  return out;
}
function nxUiSgLogo(r) { return r.tok && typeof nxLgImg === "function" ? nxLgImg(r.tok) : `<i class="nxlg" aria-hidden="true"><b>${_(String(r.s).replace(/[^\p{L}\p{N}]/gu, "").slice(0, 2).toUpperCase() || "?")}</b></i>`; }
function nxUiSgRow(r) {
  const T = nxUiT, why = nxUiSgWhy(r), net = nxNet(r.c), up = r.now > 0;
  const st = r.on ? `<b class="ok">${T("ON THE LIST", "NA LISTA")}${r.rank ? " · #" + r.rank : ""}</b>` : `<b class="${r.k === "perm" ? "no" : "out"}">${r.wait ? T("WAITING FOR A NEW READING", "ESPERANDO NOVA LEITURA") : r.k === "obs" ? T("UNDER OBSERVATION", "EM OBSERVAÇÃO") : r.k === "perm" ? T("REJECTED", "REJEITADO") : T("LEFT", "SAIU")}</b>${why ? `<small>${_(why)}</small>` : ""}${r.o ? `<small>${_(nxV3When(r.o))}</small>` : ""}`;
  const now = r.x ? `<b class="dn">${T("NO MARKET", "SEM MERCADO")}</b><small>${T("counts as −100%", "conta como −100%")}</small>` : `<b class="${up ? "up" : "dn"}">${nxUiPct(r.now)}</b><small>${nxV3Usd(r.val)}${r.q ? "" : " · " + T("last seen ", "visto em ") + _(nxV3When(r.pa).split(" · ")[0])}</small>`;
  const open = r.tok ? `<button type="button" class="nxrd-b" data-ui="sgopen" data-id="${r.tok.id}">${T("OPEN ›", "ABRIR ›")}</button>` : `<a class="nxrd-b" href="${nxUiSgDex(r)}" target="_blank" rel="noopener noreferrer nofollow">DEX ↗</a>`;
  return `<tr class="${r.on ? "" : "off"}"${r.tok ? ` data-ui="sgopen" data-id="${r.tok.id}" tabindex="0" data-nav` : ""}>
    <td class="tk"><span>${nxUiSgLogo(r)}<span><strong>$${_(r.s)}</strong><small><i class="d" style="background:${net.c || "#8b9cff"}"></i>${_(net.n.replace(/ Chain$/, ""))}</small></span></span></td>
    <td class="en" data-l="${T("ENTERED", "ENTROU")}"><b>${_(nxV3When(r.i))}</b><small>${nxV3Ago(r.i)}${r.e ? " · ≈" : ""}</small></td>
    <td class="n th" data-l="${T("VALUE THEN", "VALOR NA ENTRADA")}"><b>${nxV3Usd(r.then)}</b></td>
    <td class="n hi" data-l="${T("HIGHEST ON THE LIST", "TOPO NA LISTA")}">${r.hi >= 1 ? `<b class="up">${nxUiPct(r.hi)}</b>${r.ma ? `<small>${_(nxV3When(r.ma))}</small>` : ""}` : `<b class="z">—</b><small>${T("never above the entry", "nunca acima da entrada")}</small>`}</td>
    <td class="n nw" data-l="${T("NOW", "AGORA")}">${now}</td>
    <td class="st" data-l="${T("STATE", "ESTADO")}">${st}</td>
    <td class="a">${open}</td></tr>`;
}
// Mandy says where else the signals go: FOMO and Altcoinist today, Telegram in phase 2
function nxUiSgMandy() {
  const T = nxUiT, alt = typeof NXTB === "object" ? NXTB.find(b => b.id === "alt" && b.u) : null, fo = typeof NXFO === "object" && NXFO ? NXFO : null, tg = X('#nxtok a[href*="t.me/"]');
  const b = [];
  fo && b.push(`<button type="button" class="nxui-b fo" data-ui="sgfomo">${fo.sym ? `<img src="${_(fo.sym)}" alt="" width="22" height="22">` : ""}<span>FOMO${fo.h ? " · " + _(fo.h) : ""}</span></button>`);
  alt && b.push(`<a class="nxui-b" href="${_(alt.u)}" target="_blank" rel="noopener noreferrer">${alt.lg ? `<img src="${_(alt.lg)}" alt="" width="22" height="22">` : ""}<span>ALTCOINIST ↗</span><i class="nxui-pl">${T("PARTNER LINK", "LINK DE PARCEIRO")}</i></a>`);
  b.push(`<${tg ? `a href="${_(tg.href)}" target="_blank" rel="noopener noreferrer"` : "span"} class="nxui-b tg"><span>TELEGRAM</span><i class="nxui-tg">${T("PHASE 2 · SOON", "FASE 2 · EM BREVE")}</i></${tg ? "a" : "span"}>`);
  return `<div class="nxui-say nxui-sgm"><span class="f" aria-hidden="true"><img src="${NXUIC.art}" alt="" decoding="async"></span>
    <div><p><b>${T("“I post the signals on FOMO and on Altcoinist too. Follow me there.”", "“Eu também mando os sinais no FOMO e no Altcoinist. Me segue lá.”")}</b>
      <span>${T("The alerts on Telegram come in phase 2: the same signals, the moment the site finds them.", "Os alertas no Telegram chegam na fase 2: os mesmos sinais, na hora em que o site acha.")}</span></p>
      <div class="bt">${b.join("")}</div></div></div>`;
}
function nxUiSgHtml() {
  const T = nxUiT, S = NXUI.pg, all = nxUiSgRows(), now = Date.now() / 1e3, L30 = all.filter(r => now - r.i < 30 * 86400), st = nxUiSgStats(L30), L = nxUiSgPick(all);
  const p = (on, attrs, html) => `<button type="button" class="nxui-p" aria-pressed="${!!on}" ${attrs}>${html}</button>`, cnt = f => all.filter(r => f === "up" ? r.now > 0 : f === "down" ? r.now <= 0 : f === "on" ? r.on : f === "left" ? !r.on : true).length;
  const card = (k, v, s, cls) => `<div class="c ${cls || ""}"><span>${k}</span><b>${v}</b><small>${s}</small></div>`;
  const head = `<header class="ph"><div><h2>${T("SIGNALS", "SINAIS")}</h2><p>${T("Every token that entered NEXORA's list, with what happened after: the ones that went up and the ones that did not.", "Todo token que entrou na lista da NEXORA, com o que aconteceu depois: os que subiram e os que não subiram.")}</p></div>
    <span class="ag">${S.sg ? `<i class="d"></i>${T("prices read ", "preços lidos ") + nxV3Ago(S.sg.at)}` : S.err ? T("record not available now", "registro indisponível agora") : T("reading the record…", "lendo o registro…")}</span></header>`;
  if (!all.length) return `<div class="nxui-pgw nxui-sg">${head}<p class="nxui-empty">${S.err ? T("The record did not answer. Try again in a minute.", "O registro não respondeu. Tente de novo em um minuto.") + ` <button type="button" class="nxui-b" data-ui="sgre">${T("TRY AGAIN", "TENTAR DE NOVO")}</button>` : T("Reading every token that entered the list…", "Lendo todo token que já entrou na lista…")}</p>${nxUiSgMandy()}</div>`;
  const w = st.worst;
  return `<div class="nxui-pgw nxui-sg">${head}
    <div class="cs">${card(T("SIGNALS · 30 DAYS", "SINAIS · 30 DIAS"), st.n, T(`${st.on} on the list now · ${st.n - st.on} left`, `${st.on} na lista agora · ${st.n - st.on} saíram`))}
      ${card(T("ABOVE THE ENTRY NOW", "ACIMA DA ENTRADA AGORA"), T(`${st.up} of ${st.n}`, `${st.up} de ${st.n}`), T(`${nxV3Num(st.n ? st.up / st.n * 100 : 0)}% of them`, `${nxV3Num(st.n ? st.up / st.n * 100 : 0)}% deles`), st.up * 2 >= st.n ? "up" : "")}
      ${card(T("TYPICAL RESULT NOW", "RESULTADO TÍPICO AGORA"), nxUiPct(st.med), T("half did better than this, half did worse", "metade foi melhor que isso, metade foi pior"), st.med > 0 ? "up" : "dn")}
      ${card(T("THE WORST ONE", "O PIOR"), w ? nxUiPct(w.now, 0) : "—", st.dead ? T(`${st.dead} have no market left: a total loss`, `${st.dead} ficaram sem mercado: perda total`) : w ? "$" + _(w.s) : "", "dn")}</div>
    <p class="hl">${T(`While they were on the list, <b>${st.h50}</b> went past +50% and <b>${st.h100}</b> doubled. The highest never comes without the value of now beside it.`, `Enquanto estavam na lista, <b>${st.h50}</b> passaram de +50% e <b>${st.h100}</b> dobraram. O topo nunca aparece sem o valor de agora ao lado.`)}</p>
    ${nxUiSgMandy()}
    <div class="fl" role="group" aria-label="${T("Filters", "Filtros")}"><span class="g">${[["all", T("All", "Todos")], ["up", T("Up", "Subiram")], ["down", T("Down", "Caíram")], ["on", T("On the list", "Na lista")], ["left", T("Left", "Saíram")]].map(([k, n]) => p(S.f === k, `data-ui="sgf" data-v="${k}"`, `${n} <b>${cnt(k)}</b>`)).join("")}</span>
      <span class="g">${[["", T("All chains", "Todas as redes")]].concat(Object.keys(NXNETS).filter(c => all.some(r => r.c === c)).map(c => [c, NXNETS[c].n.replace(/ Chain$/, "")])).map(([c, n]) => p(S.net === c, `data-ui="sgn" data-v="${c}"`, (c ? `<i class="d" data-n="${c}"></i>` : "") + n)).join("")}</span>
      <span class="g r">${[["new", T("Newest", "Mais novos")], ["best", T("Best now", "Melhores agora")], ["worst", T("Worst now", "Piores agora")], ["high", T("Highest", "Maior topo")]].map(([k, n]) => p(S.sort === k, `data-ui="sgs" data-v="${k}"`, n)).join("")}</span></div>
    ${L.length ? `<div class="tw"><table class="nxui-sgt"><thead><tr><th>TOKEN</th><th>${T("ENTERED", "ENTROU")}</th><th class="n">${T("VALUE THEN", "VALOR NA ENTRADA")}</th><th class="n">${T("HIGHEST ON THE LIST", "TOPO NA LISTA")}</th><th class="n">${T("NOW", "AGORA")}</th><th>${T("STATE", "ESTADO")}</th><th class="a"><span class="sr">${T("PROOF", "PROVA")}</span></th></tr></thead>
      <tbody>${L.slice(0, S.n).map(nxUiSgRow).join("")}</tbody></table></div>${L.length > S.n ? `<button type="button" class="nxui-b more" data-ui="sgmore">${T(`SHOW ${Math.min(30, L.length - S.n)} MORE · ${L.length - S.n} left`, `MOSTRAR MAIS ${Math.min(30, L.length - S.n)} · faltam ${L.length - S.n}`)}</button>` : ""}`
      : `<p class="nxui-empty">${T("No signal passes these filters.", "Nenhum sinal passa nesses filtros.")}</p>`}
    <div class="ru"><h3>${T("THE RULES OF THIS PAGE", "AS REGRAS DESTA PÁGINA")}</h3><ol>
      <li>${T("Every token that entered the list stays here, the ones that fell too. Nothing is taken off.", "Todo token que entrou na lista fica aqui, os que caíram também. Nada é tirado.")}</li>
      <li>${T("Entering the list means it passed the checks at that moment. It is an observation, not a recommendation to buy.", "Entrar na lista quer dizer que ele passou nas checagens naquela hora. É uma observação, não uma recomendação de compra.")}</li>
      <li>${T("The highest counts only while the token was on the list, and never comes without the value of now.", "O topo conta só enquanto o token estava na lista, e nunca aparece sem o valor de agora.")}</li>
      <li>${T("A token with no market left counts as a total loss.", "Token que ficou sem mercado conta como perda total.")}</li>
      <li>${T("Prices of now come from DEX Screener. ≈ beside the entry = read from the history hour by hour, not at the minute.", "Os preços de agora vêm da DEX Screener. ≈ ao lado da entrada = lida do histórico de hora em hora, não no minuto.")}</li></ol>
      <p>${T("Most small tokens fall. This page shows all of them so you can judge the list by what it did, not by what it promises.", "A maioria dos tokens pequenos cai. Esta página mostra todos para você julgar a lista pelo que ela fez, não pelo que promete.")}</p></div></div>`;
}

// ---- RECENTLY ADDED, on the tokens page: the order of the signals (this one entered, this one left…)
function nxUiNewOn() { return !!(NXUI.on && NXUI.f.fresh && ut.view === "tokens" && !(typeof nxRjOn === "function" && nxRjOn())); }
function nxUiNewEvents() {
  const ev = [];
  for (const r of nxUiSgRows()) {
    ev.push({k: "in", at: r.i, r});
    r.n > 1 && r.ri && r.on && r.ri - r.i > 3600 && ev.push({k: "back", at: r.ri, r});
    !r.on && r.o && ev.push({k: "out", at: r.o, r});
  }
  return ev.sort((a, b) => b.at - a.at);
}
function nxUiNewHtml() {
  const T = nxUiT, S = NXUI.pg, ev = nxUiNewEvents(), n = NXUI.newN || 24;
  !S.sg && !S.busy && nxUiSgLoad();
  if (!ev.length) return `<p class="nxui-empty">${S.err ? T("The record did not answer. Try again in a minute.", "O registro não respondeu. Tente de novo em um minuto.") : T("Reading the order of the signals…", "Lendo a ordem dos sinais…")}</p>`;
  let day = "";
  const rows = ev.slice(0, n).map(e => {
    const r = e.r, d = new Date(e.at * 1e3).toLocaleDateString(T("en-US", "pt-BR"), {weekday: "short", day: "2-digit", month: "2-digit", timeZone: nxV3Zone()[0]}), why = e.k === "out" ? nxUiSgWhy(r) : "";
    const head = d !== day ? `<li class="dy">${_(d)}</li>` : ""; day = d;
    const what = e.k === "in" ? T("ENTERED", "ENTROU") : e.k === "back" ? T("CAME BACK", "VOLTOU") : r.k === "perm" ? T("REJECTED", "REJEITADO") : r.k === "obs" ? T("TO OBSERVATION", "FOI PARA OBSERVAÇÃO") : T("LEFT", "SAIU");
    const note = e.k === "out" ? why || T("it stopped passing the checks", "deixou de passar nas checagens") : e.k === "in" ? T("at ", "com ") + nxV3Usd(r.then) + (r.on ? "" : " · " + T("left later", "saiu depois")) : T("it passes the checks again", "voltou a passar nas checagens");
    return `${head}<li class="e-${e.k}${r.tok ? " cl" : ""}"${r.tok ? ` data-ui="sgopen" data-id="${r.tok.id}" tabindex="0" data-nav` : ""}><time>${_(nxV3When(e.at).split(" · ").pop())}</time><i class="k">${what}</i>${nxUiSgLogo(r)}<strong>$${_(r.s)}</strong><span class="nt">${_(note)}</span><span class="rs ${r.now > 0 ? "up" : "dn"}">${r.x ? T("no market", "sem mercado") : nxUiPct(r.now)}<small>${T("since the entry", "desde a entrada")}</small></span></li>`;
  }).join("");
  return `<div class="nxui-new" data-noi18n><p class="ld">${T("The order of Mandy's signals, the newest first: this one entered, this one left. The result beside each one is of now.", "A ordem dos sinais da Mandy, do mais novo para o mais velho: este entrou, este saiu. O resultado ao lado de cada um é o de agora.")}</p>
    <ol class="tl">${rows}</ol>
    <div class="ft">${ev.length > n ? `<button type="button" class="nxui-b" data-ui="newmore">${T("SHOW MORE", "MOSTRAR MAIS")}</button>` : ""}<button type="button" class="nxui-g" data-ui="pg" data-v="signals">${T("ALL THE SIGNALS, WITH THE RESULTS ›", "TODOS OS SINAIS, COM OS RESULTADOS ›")}</button></div></div>`;
}
function nxUiNewPaint() { if (!nxUiNewOn()) return; const el = X("[data-nx-v3-top]"); el && typeof nxRdPut === "function" && nxRdPut(el, nxV3TopTable()); }
// on the map the newest signal goes to the middle: the order of the bubbles is the order of the entries
function nxUiNewSort(L) {
  if (!nxUiNewOn()) return L;
  const at = t => (t.kr || {}).in || t.kin || 0;
  return L.slice().sort((a, b) => at(b) - at(a));
}

function nxUiMoreClick(k, v, b, e) {
  const S = NXUI.pg;
  if (k === "pg") { nxUiPg(v); return true; }
  if (k === "sgf") { S.f = v; S.n = 30; i("metal"); nxUiPgPaint(); return true; }
  if (k === "sgn") { S.net = v; S.n = 30; i("metal"); nxUiPgPaint(); return true; }
  if (k === "sgs") { S.sort = v; S.n = 30; i("metal"); nxUiPgPaint(); return true; }
  if (k === "sgmore") { S.n += 30; nxUiPgPaint(); return true; }
  if (k === "sgre") { nxUiSgLoad(1); return true; }
  if (k === "sgfomo") { typeof nxFoOpen === "function" && nxFoOpen(); return true; }
  if (k === "sgopen") { if (e.target.closest("a")) return true; const id = b.dataset.id; if (se[id]) { nxUiPg(null); P("t", id); } return true; }
  if (k === "newmore") { NXUI.newN = (NXUI.newN || 24) + 24; nxUiNewPaint(); return true; }
  if (k === "gd") { i("tick"); nxUiGdGo(v); return true; }
  if (k === "gdrd") { S.rd = +v; i("metal"); const el = X("#nxuipg .rd"), kb = document.activeElement === b; el && (el.outerHTML = nxUiGdRoadHtml()); if (kb) { const n = X(`#nxuipg .rd [data-ui="gdrd"][data-v="${+v}"]`); n && n.focus({preventScroll: true}); } return true; }
  if (k === "gdgo") { const el = document.getElementById(v); el && el.scrollIntoView({behavior: j ? "auto" : "smooth", block: "start"}); return true; }
  if (k === "alerts") { nxUiAlertsOpen(); return true; }
  return false;
}
function nxUiMoreBoot() {
  const S = NXUI.pg, menu = X("#menu"), go = () => { const h = location.hash; /^#(signals|sinais)$/.test(h) ? nxUiPg("signals", 1) : /^#(guide|guia)$/.test(h) ? nxUiPg("guide", 1) : S.on && nxUiPg(null); };
  // 03 SIGNALS and 05 GUIDE open their pages (the card of FOMO and the guided tour are inside them); the other places close the page
  menu && menu.addEventListener("click", e => {
    const b = e.target.closest(".mi");
    if (!b) return;
    const pg = b.id === "nxfob" ? "signals" : b.id === "nxrtb" ? "guide" : null;
    if (!pg) return void (b.dataset.menu && nxUiPg(null));
    e.stopImmediatePropagation(); e.preventDefault(); nxUiPg(pg);
  }, true);
  const tab = X("#nxab");
  tab && tab.addEventListener("click", e => { const b = e.target.closest("[data-ap]"); b && b.dataset.ap !== "radio" && nxUiPg(null); }, true);
  addEventListener("hashchange", go);
  addEventListener("keydown", e => { if (e.key === "Enter" && e.target.matches && e.target.matches("#nxuipg tr[data-ui], .nxui-new li[data-ui]")) e.target.click(); });
  /^#(signals|sinais|guide|guia)$/.test(location.hash) && setTimeout(go, 600);
  // the record is read in the background a little after the site opens (the order of the signals uses it), and again while a page that shows it is open
  setTimeout(() => nxUiSgLoad(), 9000);
  setInterval(() => { document.hidden || !(S.on === "signals" || nxUiNewOn()) || nxUiSgLoad(); S.on === "signals" && !document.hidden && Date.now() - S.at > 20000 && (S.rows = null, nxUiSgSoft()); }, 30000);
}
// the numbers of the page follow the quotes without the table being redrawn under the finger: only when the person is not inside it
function nxUiSgSoft() { const el = X("#nxuipg"); el && !el.matches(":hover") && !el.contains(document.activeElement) && nxUiPgPaint(); }

// ---- the alerts from anywhere (the phone has no bar on top: they open from the sheet of MORE and from the GUIDE)
function nxUiAlertsOpen() {
  const a = X("#nxuia"), at = a && a.getClientRects().length ? a : X("#nxat") || X("#tsub") || document.body;
  typeof NXAP === "object" && NXAP.open && nxApMenu(false);
  nxUiOpt(false);
  NXUI.pop = null; nxUiPop("alert", at);
}

// ---- GUIDE (the owner: "Aumente o guia o site cresceu muito"; "Comece a criar um roadmap… ele deve ser interativo e vai falar que estamos na fase 1.
// A fase 2 será a integração com o Telegram e a busca de um corredor"). The tour with Mandy's voice is the first button; under it, every place of the
// site with one sentence and a way in, how it works in plain words, and the roadmap. Nothing here tells a weight, a cut or a rule of the filter, and the
// roadmap only says what the owner said: phase 1 is now, phase 2 is his words, what comes after is not announced.
function nxUiGdTopics() {
  const T = nxUiT;
  return [
    ["wallets", T("TOP WALLETS", "TOP CARTEIRAS"), T("The wallets with the best record, on a bubble map. The number is the place, the size is the score, the colour is the chain. One tap opens a wallet lightly; another opens its whole page.", "As carteiras com o melhor histórico, num mapa de bolhas. O número é o lugar, o tamanho é a nota, a cor é a rede. Um toque abre a carteira de leve; outro abre a ficha inteira."), T("OPEN THE MAP", "ABRIR O MAPA")],
    ["tokens", "TOP TOKENS", T("The tokens that pass every check right now. When one fails it leaves, and the reason is said. Filters by chain, age and volume, and RECENTLY ADDED shows the order of the signals.", "Os tokens que passam em todas as checagens agora. Quando um falha, ele sai e o motivo é dito. Filtros por rede, idade e volume, e RECÉM-ADICIONADOS mostra a ordem dos sinais."), T("OPEN THE LIST", "ABRIR A LISTA")],
    ["token", T("THE PAGE OF A TOKEN", "A PÁGINA DE UM TOKEN"), T("Its map of wallets, the price with the moment NEXORA found it, what it does, the dev, who talks about it and the red flags. Three answers on top, the checks on the side.", "O mapa de carteiras dele, o preço com o momento em que a NEXORA achou, o que ele faz, o dev, quem fala dele e as red flags. Três respostas em cima, as checagens ao lado."), T("OPEN AN EXAMPLE", "ABRIR UM EXEMPLO")],
    ["wallet", T("THE PAGE OF A WALLET", "A FICHA DE UMA CARTEIRA"), T("What it holds now, its profit token by token, how long it stays in a token, and what cannot be verified about it.", "O que ela tem agora, o lucro token por token, quanto tempo ela fica num token, e o que não dá para verificar sobre ela."), T("OPEN AN EXAMPLE", "ABRIR UM EXEMPLO")],
    ["dev", T("THE DEV'S WALLET", "A CARTEIRA DO DEV"), T("A map of what the wallet that launched the token did: who paid it before, what it bought, burned, sent away or sold. The first three of the list are free.", "Um mapa do que a carteira que lançou o token fez: quem pagou antes, o que comprou, queimou, mandou embora ou vendeu. Os três primeiros da lista são grátis."), T("SEE ONE", "VER UM")],
    ["scan", T("SCAN ANY ADDRESS", "ESCANEAR QUALQUER ENDEREÇO"), T("Paste a token or a wallet in the search. What the site has opens at once; a new one goes to the queue and is read on the chain, step by step, up to five at a time.", "Cole um token ou uma carteira na busca. O que o site já tem abre na hora; o que é novo vai para a fila e é lido na blockchain, passo a passo, até cinco ao mesmo tempo."), T("OPEN THE QUEUE", "ABRIR A FILA")],
    ["rejected", T("THE REJECTED ONES", "OS REJEITADOS"), T("Every token that fell from the list, with why: who sold, who holds the supply, and the wallets that two rejected tokens have in common.", "Todo token que caiu da lista, com o motivo: quem vendeu, quem segura o supply, e as carteiras que dois rejeitados têm em comum."), T("SEE THEM", "VER")],
    ["signals", T("SIGNALS", "SINAIS"), T("Every token that entered the list, with the result: the value then, the highest and now. The ones that fell are there too.", "Todo token que entrou na lista, com o resultado: o valor na entrada, o topo e agora. Os que caíram também estão lá."), T("OPEN SIGNALS", "ABRIR SINAIS")],
    ["alerts", T("ALERTS", "ALERTAS"), T("WATCH on a wallet or ALERT ME on a token, and the site notifies you when it moves. Alerts on Telegram come in phase 2.", "VIGIAR numa carteira ou ME AVISE num token, e o site te notifica quando ele se mexe. Os alertas no Telegram chegam na fase 2."), T("OPEN ALERTS", "ABRIR ALERTAS")],
    ["neurons", T("NEURONS AND LIVE SCREENS", "NEURÔNIOS E TELAS AO VIVO"), T("The wallets of the map trading in real time, as neurons that light up. The live screens on the side show the robots at work: they are optional.", "As carteiras do mapa operando em tempo real, como neurônios que acendem. As telas ao vivo na lateral mostram os robôs trabalhando: são opcionais."), T("OPEN THE NEURONS", "ABRIR OS NEURÔNIOS")],
    ["mandy", "MANDY", T("Ask her about a token, a wallet or the site. The ready questions are free; typing is for premium.", "Pergunte a ela sobre um token, uma carteira ou o site. As perguntas prontas são grátis; digitar é premium."), T("TALK TO MANDY", "FALAR COM A MANDY")],
    ["files", "MANDY FILES", T("Real cases read on the chain, told step by step, each with a scene to play. Some are free.", "Casos reais lidos na blockchain, contados passo a passo, cada um com uma cena para jogar. Alguns são grátis."), T("OPEN THE FILES", "ABRIR OS ARQUIVOS")],
    ["premium", "PREMIUM", T("250 thousand $NEXORA in the connected wallet. No payment and no signature: only the balance is read. With any wallet connected you get one free scan a day.", "250 mil $NEXORA na carteira conectada. Sem pagamento e sem assinatura: só o saldo é lido. Com qualquer carteira conectada você ganha uma análise grátis por dia."), T("SEE WHAT IT OPENS", "VER O QUE LIBERA")],
    ["options", T("SOUND AND OPTIONS", "SOM E OPÇÕES"), T("Sound effects come on; the music and Mandy's voice are yours to turn on. Language, graphics and the live screens are there too.", "Os efeitos sonoros vêm ligados; a música e a voz da Mandy são você quem liga. Idioma, gráficos e as telas ao vivo também ficam lá."), T("OPEN THE OPTIONS", "ABRIR AS OPÇÕES")],
  ].filter(x => x[0] !== "dev" || typeof nxDvOpen === "function").filter(x => x[0] !== "scan" || typeof NXSC === "object").filter(x => x[0] !== "neurons" || typeof nxNuOpen === "function")
    .filter(x => x[0] !== "files" || X("#menu [data-mf]")).filter(x => x[0] !== "premium" || typeof nxPrShow === "function").filter(x => x[0] !== "rejected" || typeof nxRjSet === "function");
}
function nxUiGdHow() {
  const T = nxUiT, li = (a, b) => `<li><b>${a}</b><span>${b}</span></li>`, dl = (a, b) => `<div><dt>${a}</dt><dd>${b}</dd></div>`;
  return [
    ["list", T("How a token gets on the list", "Como um token entra na lista"), `<p>${T("A robot reads each token on the chain before it shows up, and reads it again all the time. There are five groups of checks:", "Um robô lê cada token na blockchain antes de ele aparecer, e lê de novo o tempo todo. São cinco grupos de checagens:")}</p><ul class="ck">
      ${li(T("MARKET", "MERCADO"), T("Is there real money in the pool, volume, and people buying today? Did the price collapse?", "Tem dinheiro de verdade no pool, volume e gente comprando hoje? O preço despencou?"))}
      ${li("DEV", T("Did the wallet that launched it ever sell? Did a wallet it paid sell? Did it take the liquidity out?", "A carteira que lançou já vendeu? Uma carteira que ela pagou vendeu? Ela tirou a liquidez?"))}
      ${li(T("CONTRACT", "CONTRATO"), T("Can everybody sell? Can somebody create more tokens, pause it or block a wallet?", "Todo mundo consegue vender? Alguém pode criar mais tokens, pausar ou bloquear uma carteira?"))}
      ${li(T("PROJECT", "PROJETO"), T("Do its X account and its website still exist? Is it the original, or a copy with the same name?", "A conta no X e o site ainda existem? É o original, ou uma cópia com o mesmo nome?"))}
      ${li(T("READING", "LEITURA"), T("When a source does not answer, the token does not pass. What could not be read never counts in its favour.", "Quando uma fonte não responde, o token não passa. O que não deu para ler nunca conta a favor."))}</ul>
      <p>${T("When a check fails, the token leaves the list and the reason is said. Some reasons are for good (the dev sold); others can change (no volume), and the token comes back when it passes again. Passing is not an approval: everything here is observation.", "Quando uma checagem falha, o token sai da lista e o motivo é dito. Alguns motivos são de vez (o dev vendeu); outros podem mudar (sem volume), e o token volta quando passa de novo. Passar não é aprovação: tudo aqui é observação.")}</p>`],
    ["score", T("The score of a wallet: five questions", "A nota de uma carteira: cinco perguntas"), `<p>${T("For each wallet the robot asks five questions about its last 30 days on the chain:", "Para cada carteira o robô faz cinco perguntas sobre os últimos 30 dias dela na blockchain:")}</p><ol class="q5">${NXUIQ.map(q => `<li>${T(q[0], q[1])}</li>`).join("")}</ol>
      <p>${T(`The answers become the score. The rest stays with NEXORA. A wallet with under ${NXUI.short} closed trades is marked EARLY: a short record. Whether it acts alone cannot be verified with public data.`, `As respostas viram a nota. O resto fica com a NEXORA. Carteira com menos de ${NXUI.short} operações fechadas leva a marca CEDO: histórico curto. Se ela age sozinha não dá para verificar com dados públicos.`)}</p>`],
    ["words", T("What the words mean", "O que as palavras querem dizer"), `<dl class="gl">
      ${dl(T("ON THE LIST", "NA LISTA"), T("It passes every check right now.", "Passa em todas as checagens agora."))}
      ${dl(T("UNDER OBSERVATION", "EM OBSERVAÇÃO"), T("It passed the filter, but something asks for care: a day with no buy, few people trading, a lot of supply in one hand, a name nobody proves. No buy button; it comes back by itself.", "Passou no filtro, mas algo pede cuidado: um dia sem compra, pouca gente negociando, muito supply numa mão só, um nome que ninguém prova. Sem botão de compra; volta sozinho."))}
      ${dl(T("REJECTED", "REJEITADO"), T("It failed a check. OUT FOR GOOD when the reason does not change (the dev sold, the contract); CAN COME BACK when it is the market.", "Falhou numa checagem. SAIU DE VEZ quando o motivo não muda (o dev vendeu, o contrato); PODE VOLTAR quando é o mercado."))}
      ${dl("RED FLAG", T("Something serious read about the token. It is written on its page, with where it came from.", "Algo grave lido sobre o token. Fica escrito na página dele, com a origem."))}
      ${dl(T("EARLY", "CEDO"), T(`A wallet with under ${NXUI.short} closed trades: treat its record as short.`, `Carteira com menos de ${NXUI.short} operações fechadas: trate o histórico como curto.`))}
      ${dl(T("FOUND AT · HIGHEST · NOW", "ACHADO COM · TOPO · AGORA"), T("What the token was worth when it entered the list, the highest while it was there, and what it is worth now. The highest never comes alone.", "Quanto o token valia quando entrou na lista, o mais alto enquanto esteve nela, e quanto vale agora. O topo nunca aparece sozinho."))}
      ${dl(T("SIDE WALLET", "CARTEIRA LATERAL"), T("A wallet tied to the dev by money or by token, with the proof on the chain.", "Carteira ligada ao dev por dinheiro ou por token, com a prova na blockchain."))}
      ${dl(T("NO MARKET", "SEM MERCADO"), T("No pair trades the token any more. On the SIGNALS page it counts as a total loss.", "Nenhum par negocia mais o token. Na página SINAIS conta como perda total."))}
      ${dl(T("PARTNER LINK", "LINK DE PARCEIRO"), T("A link that carries our referral code. We may earn a fee; it changes no check and no score.", "Um link que leva o nosso código de indicação. Podemos ganhar uma taxa; não muda nenhuma checagem nem nota."))}</dl>`],
    ["limits", T("What NEXORA does not know", "O que a NEXORA não sabe"), `<ul class="lm">
      <li>${T("An address is not a person. The site says what a wallet did, never who it is.", "Um endereço não é uma pessoa. O site diz o que a carteira fez, nunca quem ela é.")}</li>
      <li>${T("Why somebody sold or bought. Intention is not on the chain.", "Por que alguém vendeu ou comprou. Intenção não aparece na blockchain.")}</li>
      <li>${T("Whether a wallet acts alone. Public data cannot prove it.", "Se uma carteira age sozinha. Dados públicos não provam isso.")}</li>
      <li>${T("Whose money it is when it arrives through a bridge or an exchange.", "De quem é o dinheiro quando ele chega por uma ponte ou uma corretora.")}</li>
      <li>${T("What people say on X. The robots do not read it: “no recommendation found” never means nobody talks about the token.", "O que as pessoas falam no X. Os robôs não leem: “nenhuma recomendação achada” nunca quer dizer que ninguém fala do token.")}</li>
      <li>${T("What happens next. Nothing here is approved, and nothing is a promise.", "O que acontece depois. Nada aqui é aprovado, e nada é promessa.")}</li></ul>`],
    ["terms", T("Terms, in plain words", "Termos, em palavras simples"), `<ul class="lm">
      <li>${T("Observation, not a recommendation. Nothing here is a signal to buy or a promise of profit. Most small tokens fall.", "Observação, não recomendação. Nada aqui é sinal de compra nem promessa de lucro. A maioria dos tokens pequenos cai.")}</li>
      <li>${T("You pay nothing and sign nothing to use the site. With a wallet connected, only its balance is read.", "Você não paga nada e não assina nada para usar o site. Com a carteira conectada, só o saldo dela é lido.")}</li>
      <li>${T("Partner links carry our referral code, and we may earn a fee from them.", "Links de parceiro levam o nosso código de indicação, e podemos ganhar uma taxa com eles.")}</li>
      <li>${T("The data comes from public chains and open sources. A source can fail or be late: the site says how old each reading is.", "Os dados vêm de blockchains públicas e de fontes abertas. Uma fonte pode falhar ou atrasar: o site diz de quando é cada leitura.")}</li>
      <li>${T("What you watch and your options stay in this browser. Nothing about you is sent anywhere.", "O que você vigia e as suas opções ficam neste navegador. Nada sobre você é mandado para lugar nenhum.")}</li></ul>`],
  ];
}
// the roadmap: three stops on a road. Phase 1 is where we are; phase 2 is what the owner said; after that, nothing is announced
function nxUiGdRoad() {
  const T = nxUiT, live = [
    [T("Top Wallets on Robinhood Chain, Base and Ink", "Top Carteiras na Robinhood Chain, na Base e na Ink"), 1], [T("Top Tokens, live, with the filter and the reason of every exit", "Top Tokens ao vivo, com o filtro e o motivo de cada saída"), 1],
    [T("The dev's wallet map", "O mapa da carteira do dev"), typeof nxDvOpen === "function"], [T("Scan of any token or wallet, in a queue", "Scan de qualquer token ou carteira, em fila"), typeof NXSC === "object"],
    [T("Mandy Files: real cases, step by step", "Mandy Files: casos reais, passo a passo"), !!X("#menu [data-mf]")], [T("Neurons and the live screens", "Neurônios e as telas ao vivo"), typeof nxNuOpen === "function"],
    [T("Signals with the results, and alerts on the site", "Sinais com os resultados, e alertas no site"), 1], [T("Premium with 250 thousand $NEXORA", "Premium com 250 mil $NEXORA"), typeof nxPrShow === "function"]].filter(x => x[1]);
  return [
    {k: 1, st: "now", n: T("PHASE 1", "FASE 1"), t: T("THE SITE", "O SITE"), s: T("WE ARE HERE", "ESTAMOS AQUI"), d: T("Read the chain, filter, and explain it in plain words. All of this is live:", "Ler a blockchain, filtrar e explicar em palavras simples. Tudo isto está no ar:"), it: live.map(x => ["ok", x[0]])},
    {k: 2, st: "next", n: T("PHASE 2", "FASE 2"), t: T("TELEGRAM", "TELEGRAM"), s: T("NEXT", "A PRÓXIMA"), d: T("What comes after phase 1:", "O que vem depois da fase 1:"),
      it: [["next", T("The integration with Telegram", "A integração com o Telegram")], ["next", T("Alerts on Telegram from the wallets you follow here", "Alertas no Telegram com base nas carteiras que você segue aqui")], ["next", T("The hunt for a runner", "A busca de um corredor")]]},
    {k: 3, st: "later", n: T("PHASE 3", "FASE 3"), t: T("NOT ANNOUNCED", "AINDA NÃO ANUNCIADA"), s: T("LATER", "DEPOIS"), d: T("It is announced when phase 2 is live. Nothing is promised before that.", "É anunciada quando a fase 2 estiver no ar. Nada é prometido antes disso."), it: []},
  ];
}
// THE MAP OF PHASES (the owner, 02/01/2027, after trying four roadmaps: "Do roadmap eu quero a opção B (Mapa de fases)"): a path as in the level map
// of a game. Phase 1 is lit, with Mandy's pin saying WE ARE HERE; phase 2 is locked and says what comes inside; phase 3 is in the fog.
const NXUIRD = [[17, 74], [48, 48], [82, 23]];      // where each phase sits on the map (% of its box)
function nxUiGdRoadHtml() {
  const T = nxUiT, R = nxUiGdRoad(), open = NXUI.pg.rd || 1, p = R.find(x => x.k === open) || R[0], ic = {ok: "✓", next: "▸"};
  const lock = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7.5 10.5V7.8a4.5 4.5 0 0 1 9 0v2.7"/><rect x="5" y="10.5" width="14" height="9.5" rx="2"/></svg>';
  const at = i => `left:${NXUIRD[i][0]}%;top:${NXUIRD[i][1]}%`;
  return `<div class="rd" data-ph="${p.k}"><div class="mp" role="tablist" aria-label="Roadmap">
      <svg class="way" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><path class="w1" d="M17 74 C 27 92, 32 51, 48 48"/><path class="w2" d="M48 48 C 59 45, 65 27, 82 23"/></svg><span class="fog" aria-hidden="true"></span>
      ${R.map((x, i) => `<button type="button" role="tab" class="nd ${x.st}" style="${at(i)}" aria-selected="${x.k === p.k}" data-ui="gdrd" data-v="${x.k}"><i>${x.st === "next" ? lock : x.st === "later" ? "?" : x.k}</i><b>${x.n}</b><span>${x.t}</span></button>`).join("")}
      <span class="pin" style="${at(0)}" aria-hidden="true"><em>${R[0].s}</em><span class="fc"><img src="${NXUIC.art}" alt="" decoding="async"></span></span></div>
    <div class="pn ${p.st}" role="tabpanel"><h4>${p.n} · ${p.t}<em>${p.s}</em></h4><p>${p.k === 2 ? T("Still locked. What comes inside:", "Ainda trancada. O que vem dentro:") : p.d}</p>${p.it.length ? `<ul>${p.it.map(x => `<li class="${x[0]}"><i>${ic[x[0]] || "·"}</i>${x[1]}</li>`).join("")}</ul>` : ""}
      ${p.k === 1 ? `<div class="bar"><i style="width:100%"></i></div><small>${T(`${p.it.length} of ${p.it.length} live. Phase 1 goes on being improved while phase 2 is built.`, `${p.it.length} de ${p.it.length} no ar. A fase 1 continua sendo melhorada enquanto a fase 2 é construída.`)}</small>` : p.k === 2 ? `<small>${T("No date set.", "Sem data marcada.")}</small>` : ""}</div></div>`;
}
function nxUiGdHtml() {
  const T = nxUiT, tp = nxUiGdTopics(), how = nxUiGdHow(), S = NXUI.pg;
  return `<div class="nxui-pgw nxui-gd"><header class="ph"><div><h2>${T("GUIDE", "GUIA")}</h2><p>${T("Everything the site has, in plain words. Start with the tour, or go straight to what you want.", "Tudo o que o site tem, em palavras simples. Comece pela visita, ou vá direto ao que você quer.")}</p></div><span class="nxui-tg">${T("WE ARE IN PHASE 1", "ESTAMOS NA FASE 1")}</span></header>
    <div class="tour">${typeof nxrtOpen === "function" ? `<div><h3>${T("THE TOUR WITH MANDY", "A VISITA COM A MANDY")}</h3><p>${T("She walks you through the real screens and answers ready questions, with her voice. About five minutes; leave whenever you want.", "Ela te leva pelas telas de verdade e responde perguntas prontas, com a voz dela. Uns cinco minutos; saia quando quiser.")}</p></div><button type="button" class="nxui-g" data-ui="gd" data-v="tour">${T("START THE TOUR ›", "COMEÇAR A VISITA ›")}</button>` : ""}
      <button type="button" class="nxui-b" data-ui="gdgo" data-v="nxuigdr">${T("SEE THE ROADMAP ↓", "VER O ROADMAP ↓")}</button></div>
    <h3 class="sh">${T("WHAT THE SITE HAS", "O QUE O SITE TEM")}<small>${tp.length}</small></h3>
    <div class="tp">${tp.map((x, n) => `<article><i>${String(n + 1).padStart(2, "0")}</i><h4>${x[1]}</h4><p>${x[2]}</p><button type="button" class="nxui-b" data-ui="gd" data-v="${x[0]}">${x[3]} ›</button></article>`).join("")}</div>
    <h3 class="sh">${T("HOW IT WORKS", "COMO FUNCIONA")}</h3>
    <div class="hw">${how.map(x => `<details${S.how === x[0] ? " open" : ""} data-k="${x[0]}"><summary>${x[1]}</summary><div>${x[2]}</div></details>`).join("")}</div>
    <h3 class="sh" id="nxuigdr">ROADMAP<small>${T("tap a phase", "toque numa fase")}</small></h3>
    ${nxUiGdRoadHtml()}
    <p class="ft">${T("Observation, not a recommendation. Nothing here is a buy signal.", "Observação, não recomendação. Nada aqui é sinal de compra.")}</p></div>`;
}
function nxUiGdAfter() {
  const el = X("#nxuipg");
  el && el.querySelectorAll(".hw details").forEach(d => d.addEventListener("toggle", () => { d.open ? NXUI.pg.how = d.dataset.k : NXUI.pg.how === d.dataset.k && (NXUI.pg.how = ""); d.open && el.querySelectorAll(".hw details[open]").forEach(o => o !== d && (o.open = false)); }));
}
// the ways in of the guide
function nxUiGdGo(v) {
  const first = nxV3RadarList(100), leave = () => nxUiPg(null);
  if (v === "tour") { leave(); return void setTimeout(() => nxrtOpen(), 60); }
  if (v === "wallets" || v === "tokens") { leave(); ut.view !== v && B(v); v === "tokens" && typeof nxRjSet === "function" && typeof NXRJ === "object" && NXRJ.on && (nxRjSet(0), nxUiHtml.classList.remove("nxui-rej"), setTimeout(() => { nxUiHead(); nxV3Sections(); }, 0)); return; }
  if (v === "token") { if (first[0]) { leave(); P("t", first[0].id); } return; }
  if (v === "wallet") { const w = nxV3In()[0]; if (w) { leave(); P("w", w.id); } return; }
  if (v === "dev") { const t = first.find(t => typeof nxDvOk === "function" && nxDvOk(t) && nxDvFree(t)) || first.find(t => typeof nxDvOk === "function" && nxDvOk(t)); return void (t && nxDvOpen(t.id)); }
  if (v === "scan") return void NXSC.openQ();
  if (v === "rejected") { leave(); ut.view !== "tokens" && B("tokens"); return void setTimeout(() => { nxRjSet(1); nxUiHtml.classList.add("nxui-rej"); setTimeout(() => { nxUiHead(); nxV3Sections(); }, 0); }, 80); }
  if (v === "signals") return void nxUiPg("signals");
  if (v === "alerts") return void nxUiAlertsOpen();
  if (v === "neurons") return void nxNuOpen();
  if (v === "mandy") return void X("#mtopen").click();
  if (v === "files") return void X("#menu [data-mf]").click();
  if (v === "premium") return void nxPrShow("queue");
  if (v === "options") { if (innerWidth <= 860) { nxApMenu(true); setTimeout(() => { const o = X("#nxuiop2"); o && o.scrollIntoView({block: "center"}); }, 260); } else nxUiOpt(true); }
}

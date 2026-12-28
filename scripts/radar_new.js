/*nx-rd*/
// THE LIST OF TOKENS (26/12/2026, ideas 2 and 8 of the owner's choice). The first three in cards, the others in lines, on the first page and on
// TOP TOKENS: picture, the last 24 hours of the price, value, liquidity, and one main button. What left the cards (every badge) is on the page of the
// token. The table of TOP TOKENS is the same list, and it fits: where there is less room the least important columns go, never the right side.
// The line of the price is drawn with what DEX Screener says of each token: the change in 24 h, 6 h, 1 h and 5 min, up to the price of now.
function nxRdLine(t, W, H, big) {
  const q = typeof nxMarket === "object" && nxMarket.quotes[nxMarketKey(t)] || {}, age = Number.isFinite(t.born) ? (Date.now() / 1e3 - t.born) / 3600 : 24, day = Math.max(1, Math.min(24, age)), P = [[day, 1]];
  // the price then, in units of the price of now
  for (const [h, c] of [[.083, q.change5m], [1, q.change1h ?? t.chg1], [6, q.change6h], [24, q.change24h ?? t.chg24]]) if (Number.isFinite(c) && c > -99.9 && (h <= day || h === 24)) P.push([day - Math.min(h, day), 1 / (1 + c / 100)]);
  if (P.length < 2) return `<svg class="nxrd-l" viewBox="0 0 ${W} ${H}" aria-hidden="true"></svg>`;
  P.sort((a, b) => a[0] - b[0]);
  const v = P.map(p => p[1]), lo = Math.min(...v), sp = Math.max(...v) - lo || 1, x = h => 2 + h / day * (W - 8), y = p => H - 5 - (p - lo) / sp * (H - 11), pt = P.map(p => [+x(p[0]).toFixed(1), +y(p[1]).toFixed(1)]), e = pt[pt.length - 1], k = v[0] <= 1 ? "up" : "dn";
  let d = "M" + pt[0]; for (let i = 1; i < pt.length; i++) { const m = +((pt[i - 1][0] + pt[i][0]) / 2).toFixed(1); d += `C${m},${pt[i - 1][1]} ${m},${pt[i][1]} ${pt[i]}`; }
  return `<svg class="nxrd-l ${k}" viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" aria-hidden="true">${big ? `<path class="f" d="${d}L${e[0]},${H}L${pt[0][0]},${H}Z"/>` : ""}<path class="s" d="${d}" vector-effect="non-scaling-stroke"/><path class="e" d="M${e[0]},${e[1]}h.01" vector-effect="non-scaling-stroke"/></svg>`;
}
function nxRdChg(t) {
  const q = typeof nxMarket === "object" && nxMarket.quotes[nxMarketKey(t)] || {}, c = Number.isFinite(q.change24h) ? q.change24h : t.chg24;
  return Number.isFinite(c) ? `<b class="nxrd-c ${c >= 0 ? "up" : "dn"}">${c >= 0 ? "+" : "−"}${nxV3Num(Math.abs(c), Math.abs(c) >= 100 ? 0 : 1)}%</b>` : `<b class="nxrd-c">—</b>`;
}
// the small line under the name: how old, where, and the one thing worth saying now
function nxRdSub(t, net = 1) {
  const quiet = nxV3Quiet(t), cat = ["GRADUATED", "NEW", "SUPPORT", "VOLUME"].find(c => (t.cats || []).includes(c));
  const say = quiet ? `<i class="q">${quiet === "vol" ? nxV3T("no volume now", "sem volume agora") : quiet === "dead" ? nxV3T("no buys in 24 h", "sem compra em 24 h") : nxV3T("few trades now", "poucas negociações")}</i>`
    : cat ? `<i class="${cat}">${nxV3T(...{GRADUATED: ["graduated", "graduou"], NEW: ["just launched", "recém-lançado"], SUPPORT: ["at support", "no suporte"], VOLUME: ["high volume", "volume alto"]}[cat])}</i>` : "";
  return `<small>${[_(nxV3Age(t.born)), net ? t.chain === "base" ? "Base" : "Robinhood" : "", say].filter(Boolean).join(" · ")}</small>`;
}
// the volume of the day beside the value (the owner, 26/12/2026: "não aparece volume naquela lista… é importante mostrar o volume do token também"):
// a column of its own where there is room, under the value where there is not (on a phone: value, change of the day and volume, one under the other)
function nxRdVol(t) { const none = nxV3VolLevel(t) === 0; return none ? `<i class="q${nxV3.calm ? " calm" : ""}">${nxV3T("no volume", "sem volume")}</i>` : nxV3Usd(t.vol24); }
function nxRdLogo(t, cls) { return typeof nxLgImg === "function" ? nxLgImg(t, cls) : ""; }
function nxRdDev(t) {
  if (typeof nxDvOk !== "function" || !nxDvOk(t)) return "";
  const free = nxDvFree(t);
  return `<button class="nxrd-b" data-dv="${t.id}" type="button" aria-haspopup="dialog" title="${_(nxV3T("The map of the dev's wallet", "O mapa da carteira do dev") + (free ? "" : " · PREMIUM"))}">${free ? "" : '<svg class="lk" viewBox="0 0 12 12" aria-hidden="true"><path d="M3.6 5.4V3.8a2.4 2.4 0 0 1 4.8 0v1.6M2.6 5.4h6.8v5H2.6z"/></svg>'}DEV</button>`;
}
function nxRdBuy(t) {
  const b = nxV3BuyButton(t);
  return /<button/.test(b) ? `<button class="nxrd-b buy nx-v3-shop" type="button" data-shop="${t.id}" data-tr="${t.id}" aria-haspopup="dialog">${nxV3T("BUY ▾", "COMPRAR ▾")}</button>` : "";
}
function nxRdCard(t, i) {
  const st = !!nxV3Quiet(t), wi = typeof nxWiCount === "function" ? nxWiCount(t) : "";
  return `<article class="nxrd-k k${i + 1}" data-hl="${t.id}">
    <button class="nxrd-h" data-open="t:${t.id}" data-nav type="button">${nxRdLogo(t, i ? "" : "g")}<span><strong>${_(t.sym)}</strong>${nxRdSub(t)}</span><em>#${i + 1}</em></button>${nxV3Chosen(t) ? `<i class="nx-v3-pick">${nxV3Chosen(t)}</i>` : ""}
    ${nxRdLine(t, 260, 56, 1)}
    <dl><div><dt>24H</dt><dd>${nxRdChg(t)}</dd></div><div><dt>${nxV3T("VALUE", "VALOR")}</dt><dd>${nxV3Usd(nxV3Value(t))}</dd></div><div><dt>${nxV3T("LIQUIDITY", "LIQUIDEZ")}</dt><dd>${nxV3Usd(t.liq || null)}</dd></div><div><dt>${nxV3T("VOLUME 24H", "VOLUME 24H")}</dt><dd>${nxRdVol(t)}</dd></div></dl>
    <div class="nxrd-a"><button class="nxrd-b p" data-open="t:${t.id}" data-nav type="button">${nxV3T("OPEN MAP", "ABRIR MAPA")}</button>${nxRdDev(t)}${nxRdBuy(t)}</div>
    <footer>${nxV3Links(t)}<span>${t.e.length ? `${t.e.length} ${t.e.length === 1 ? nxV3T("wallet", "carteira") : nxV3T("wallets", "carteiras")}${wi ? " ·" + wi : ""}` : ""}</span></footer></article>`;
}
// lines from..to of the list; cut = the line that says where the TOP 10 ends
function nxRdRows(list, from, cut) {
  const acc = new Set(nxV3P2List().map(x => x.token)), T = nxV3T, cols = 9;
  return `<div class="nxrd-w"><table class="nxrd-t"><thead><tr><th>#</th><th>TOKEN</th><th class="cv">${T("LAST 24 HOURS", "ÚLTIMAS 24 HORAS")}</th><th class="n">24H</th><th class="n">${T("VALUE", "VALOR")}<small class="vo"><i class="ph">24h · </i>volume</small></th><th class="n l">${T("LIQUIDITY", "LIQUIDEZ")}</th><th class="n v">${T("VOLUME 24H", "VOLUME 24H")}</th><th class="n w">${T("WALLETS", "CARTEIRAS")}</th><th class="a"><span class="sr">${T("ACTIONS", "AÇÕES")}</span></th></tr></thead><tbody>${list.slice(from).map((t, k) => {
    const i = from + k;
    return `${cut && i === 10 ? `<tr class="nxrd-x"><td colspan="${cols}">${T("OUTSIDE THE TOP 10 · clean too: they move up when they gain strength or when one of the ten leaves", "FORA DO TOP 10 · limpos também: sobem quando ganham força ou quando um dos dez sai")}</td></tr>` : ""}<tr data-open="t:${t.id}" data-hl="${t.id}" data-nav tabindex="0"><td class="i">${i + 1}</td>
      <td class="s"><span>${nxRdLogo(t, i < 10 ? "g" : "")}<span><strong>${_(t.sym)}${acc.has(t.full) ? ` <span class="nx-v3-p2k">${T("PHASE 2", "FASE 2")}</span>` : ""}</strong>${nxRdSub(t)}</span></span></td>
      <td class="cv">${nxRdLine(t, 90, 30)}</td><td class="n">${nxRdChg(t)}</td><td class="n p">${nxV3Usd(nxV3Value(t))}<span class="ph">${nxRdChg(t)}</span><small class="vo">vol ${nxRdVol(t)}</small></td><td class="n l">${nxV3Usd(t.liq || null)}</td><td class="n v">${nxRdVol(t)}</td>
      <td class="n w">${t.e.length || "—"}${typeof nxWiToken === "function" && nxWiToken(t).i ? `<small class="in">${nxWiWords(nxWiToken(t))}</small>` : ""}</td>
      <td class="a"><span><button class="nxrd-b" data-open="t:${t.id}" data-nav type="button">${T("MAP", "MAPA")}</button>${nxRdDev(t)}${nxRdBuy(t)}</span></td></tr>`;
  }).join("")}</tbody></table></div>`;
}
function nxRdNote() {
  const g = nxV3.gate || {};
  return `<details class="nxrd-n"><summary>${nxV3T("Not approved, not a recommendation. <u>How a token gets on this list</u>", "Não aprovados, não é recomendação. <u>Como um token entra nesta lista</u>")}</summary><p class="note">${nxV3RadarList(3).some(nxV3Chosen) ? nxV3T("The place marked NEXORA'S PICK is chosen by hand; the token passes the same filter as the others. ", "O lugar marcado ESCOLHA DA NEXORA é escolhido à mão; o token passa no mesmo filtro dos outros. ") : ""}${nxV3T(
    `Only tokens that passed the filter: value from ${nxV3Usd(g.minFdv || 5000)} to ${nxV3Usd(g.maxFdv || 1e6)}, liquidity of ${nxV3Usd(g.minLiquidity || 2000)} or more, real volume in 24h, recent buys, no price collapse, contract checked (honeypot, taxes, owner traps), real sellers, no volume bot and a dev who never sold, not even through a wallet he funded (checked on-chain around the launch, and watched every 5 minutes). When one falls out, it leaves the list and the ones below move up. Ordered by relevance to the watched wallets. Quotes: DEX Screener, refreshed every 10 s.`,
    `Só tokens que passaram no filtro: valor de ${nxV3Usd(g.minFdv || 5000)} a ${nxV3Usd(g.maxFdv || 1e6)}, liquidez de ${nxV3Usd(g.minLiquidity || 2000)} ou mais, com volume em 24h, compras recentes, sem queda forte, contrato checado (honeypot, taxas, travas do dono), vendedores reais, sem robô de volume e dev que nunca vendeu, nem por carteira que ele abasteceu (checado na blockchain em volta do lançamento e vigiado a cada 5 minutos). Quando um sai do filtro, ele sai da lista e os de baixo sobem. Pela relevância para as carteiras vigiadas. Cotações: DEX Screener, a cada 10 s.`)}</p></details>`;
}
function nxRdTable(limit, cut) {
  const list = nxV3RadarList(limit);
  if (!list.length) return `<p class="note">${nxV3T("No token on the radar right now.", "Nenhum token no radar agora.")}</p>`;
  return `<div class="nxrd"><div class="nxrd-g">${list.slice(0, 3).map(nxRdCard).join("")}</div>${list.length > 3 ? nxRdRows(list, 3, cut) : ""}${nxRdNote()}</div>`;
}
// A list that is already on the page gets only what changed (a number, a line, a token that enters): the pictures stay, and so do the mouse and
// the keyboard on a button. Before, every new quote wrote the whole list again.
// The same words as last time: nothing is touched. A list far from the screen keeps the newest words and is written when the person
// comes near it (27/12/2026: every quote, each 10 seconds, wrote three lists again, seen or not)
function nxRdPut(el, html) {
  if (!el._io && self.IntersectionObserver) {
    const io = nxRdPut.io || (nxRdPut.io = new IntersectionObserver(L => { for (const e of L) { const x = e.target; x._see = e.isIntersecting; if (x._see && x._p != null) { const h = x._p; x._p = null; nxRdDo(x, h); } } }, {rootMargin: "300px 0px"}));
    el._io = 1; io.observe(el);
  }
  if (el._h === html) { el._p = null; return; }
  if (el._see === false) { el._p = html; return; }
  el._p = null; nxRdDo(el, html);
}
function nxRdDo(el, html) {
  el._h = html;
  if (!el.firstElementChild) { el.innerHTML = html; return; }
  const n = document.createElement("template"); n.innerHTML = html; nxRdSame(el, n.content);
}
function nxRdSame(a, b) {
  const A = [...a.childNodes], B = [...b.childNodes];
  B.forEach((y, i) => {
    const x = A[i];
    if (!x) return void a.appendChild(y);
    if (x.nodeType !== y.nodeType || x.nodeName !== y.nodeName || x.nodeType === 1 && (x.dataset && x.dataset.hl) !== (y.dataset && y.dataset.hl)) return void a.replaceChild(y, x);
    if (x.nodeType !== 1) { x.nodeValue !== y.nodeValue && (x.nodeValue = y.nodeValue); return; }
    if (x.isEqualNode(y)) return;                                            // a row that did not change is not walked
    for (const t of y.attributes) x.getAttribute(t.name) !== t.value && x.setAttribute(t.name, t.value);
    for (const t of [...x.attributes]) y.hasAttribute(t.name) || t.name === "open" || t.name === "data-i18n" || x.removeAttribute(t.name);
    nxRdSame(x, y);
  });
  for (let i = B.length; i < A.length; i++) A[i].remove();
}

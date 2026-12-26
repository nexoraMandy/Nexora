/*nx-fd*/
// THE LIVE ACTIVITY IN ONE LINE PER WALLET AND TOKEN (26/12/2026, idea 7 of the owner's choice): "bought 6 times, $80, sold twice, $95", the newest first.
// Before, every trade had a line of its own and one busy wallet filled the whole list.
const NXFD = {all: new Set()};
function nxFdGroups(events) {
  const by = new Map();
  for (const e of events) {
    const k = e.wallet + e.token; let g = by.get(k);
    if (!g) by.set(k, g = {wallet: e.wallet, token: e.token, at: 0, tx: "", b: 0, bu: 0, s: 0, su: 0, first: 0, buy: null, bad: 0});
    if (e.at >= g.at) { g.at = e.at; g.tx = e.tx; }
    Number.isFinite(e.usd) || (g.bad = 1);
    if (e.side === "buy") { g.b++; g.bu += e.usd || 0; e.firstBuy && (g.first = 1); if (!g.buy || e.at < g.buy.at) g.buy = e; } else { g.s++; g.su += e.usd || 0; }
  }
  return [...by.values()].sort((a, b) => b.at - a.at);
}
function nxFdTimes(n) { return n < 2 ? "" : n === 2 ? nxV3T(" twice", " 2 vezes") : nxV3T(` ${n} times`, ` ${n} vezes`); }
function nxFdList(events, byAddr, byTok, d, key, wallet, token) {
  const G = nxFdGroups(events), all = NXFD.all.has(key), top = all ? G : G.slice(0, 12);
  return `<ol class="nxfd">${top.map(g => {
    const w = byAddr[g.wallet], t = byTok[g.token], state = g.buy && typeof nxWiBuy === "function" ? nxWiBuy(g.buy, d.events) : "", usd = v => v > 0 ? ` <b>${nxV3Usd(v)}</b>` : "";
    const did = [g.b ? `<i class="b">${nxV3T("bought", "comprou")}${nxFdTimes(g.b)}</i>${usd(g.bu)}` : "", g.s ? `<i class="s">${nxV3T("sold", "vendeu")}${nxFdTimes(g.s)}</i>${usd(g.su)}` : ""].filter(Boolean).join(`<span class="c">, </span>`);
    return `<li data-hl="${w.id}-${t.id}">${typeof nxLgImg === "function" ? `<button class="i" data-open="t:${t.id}" data-nav type="button" aria-label="${_(t.sym)}" tabindex="-1">${nxLgImg(t)}</button>` : ""}
      <div><p>${token ? "" : `<button data-open="t:${t.id}" data-nav type="button">${_(t.sym)}</button> `}${did}</p>
      <small>${wallet ? "" : `<button data-open="w:${w.id}" data-nav type="button">#${w.rank} · ${_(w.a)}${typeof nxWiIcon === "function" && nxWiStyle(w) ? " " + nxWiIcon(nxWiStyle(w)) : ""}</button>`}${state}${g.first && !state ? `<span class="n">${nxV3T("first time in it", "primeira vez nele")}</span>` : ""}</small></div>
      <a href="${t.chain === "base" ? "https://basescan.org/tx/" : "https://robinhoodchain.blockscout.com/tx/"}${g.tx}" target="_blank" rel="noopener noreferrer" title="${nxV3T("The last transaction", "A última transação")}">${nxV3Ago(g.at)} ↗</a></li>`;
  }).join("")}</ol>${G.length > 12 ? `<button class="nxfd-m" type="button" data-fd="${_(key)}">${all ? nxV3T("SHOW LESS", "MOSTRAR MENOS") : nxV3T(`SHOW ALL ${G.length}`, `MOSTRAR AS ${G.length}`)}</button>` : ""}`;
}
document.addEventListener("click", e => {
  const b = e.target.closest && e.target.closest("[data-fd]");
  if (b) { const k = b.dataset.fd; NXFD.all.has(k) ? NXFD.all.delete(k) : NXFD.all.add(k); nxV3RenderFeed(); }
});

/*nx-lv*/
// THE LIFE OF THE WALLETS, LIVE (27/12/2026, the owner: "várias wallets do site estão zeradas, inativas… remover wallets inativas, deixe as em observação, caso
// volte a atividade coloque ela de volta"). The robot (scripts/radar/wallet_life.py) reads the cash, the signatures and the tokens of every wallet of the map each
// minute, on both chains. Here: only the active ones are on the map and in the ranking (w.off = why the others are not); the others wait in the board UNDER
// OBSERVATION, with where their money went; when one moves again it goes back to its place. An address is not a person: "may be the same owner", never who.
const NXLV = {sig: "", at: 0};
const NXLVK = {
  side: {n: ["SIDE WALLET", "CARTEIRA LATERAL"], p: ["SIDE WALLETS", "CARTEIRAS LATERAIS"], d: ["it buys in the second a token is born, with money the same wallet sent to it and to the creator: it is part of the launch, and its profit is not skill", "compra no segundo em que o token nasce, com dinheiro que a mesma carteira mandou para ela e para o criador: ela faz parte do lançamento, e o lucro dela não é acerto"]},
  zero: {n: ["EMPTIED", "ZERADA"], p: ["EMPTIED", "ZERADAS"], d: ["no cash and no tokens left: a temporary wallet", "sem caixa e sem tokens: era uma carteira temporária"]},
  idle: {n: ["STOPPED", "PARADA"], p: ["STOPPED", "PARADAS"], d: ["signed nothing for more than 3 days", "não assina nada há mais de 3 dias"]},
  box: {n: ["SOMEBODY ELSE'S MONEY", "DINHEIRO DE OUTRO"], p: ["SOMEBODY ELSE'S MONEY", "DINHEIRO DE OUTRO"], d: ["it never paid for a purchase: a contract that many wallets sign to pays for them", "nunca pagou uma compra: quem paga é um contrato que muitas carteiras assinam"]},
  copy: {n: ["COPY", "CÓPIA"], p: ["COPIES", "CÓPIAS"], d: ["buys with another wallet of the map, seconds apart: the map counts them once", "compra junto com outra carteira do mapa, com segundos de diferença: o mapa conta só uma"]},
};
// what is known now: the robot's last round, or the reading that came with the page while the robot's has not arrived
function nxLvData() {
  const l = nxV3Act.data && nxV3Act.data.life, b = nxV3.life;
  return l && (!b || l.at >= b.at) ? l : b || null;
}
function nxLvOf(w) { const d = nxLvData(); return d && d.w[w.full] || null; }
function nxLvLast(w) {                         // the last thing it signed: the robot's reading or a trade the feed just saw
  const x = nxLvOf(w), e = ((nxV3Act.data || {}).events || []).find(e => e.wallet === w.full);
  return Math.max(x && x.la || 0, e ? e.at : 0, w.lastAt || 0) || null;
}
function nxLvCmp(a, b) { return (a.off ? 1 : 0) - (b.off ? 1 : 0) || b.s - a.s; }
function nxLvSet() {
  const d = nxLvData(), ev = (nxV3Act.data || {}).events || [];
  let n = 0;
  for (const w of ee) {
    if (w.off === "few") continue;                  // of Solana: the reading of its month decides, not this robot
    const x = d && d.w[w.full];
    let off = x && x.k !== "on" && NXLVK[x.k] ? x.k : null;
    if ((off === "idle" || off === "zero") && ev.some(e => e.wallet === w.full && e.at > d.at)) off = null;      // it just traded: the robot's next round will say the same
    if ((w.off || null) === off) continue;
    w.off = off;
    n++;
  }
  if (n) ee.sort(nxLvCmp).forEach((w, i) => { w.rank = i + 1; });
  return n;
}
function nxLvSync() {
  if (nxLvSet()) { NXWI.f && !nxWiList(NXWI.f).length && (NXWI.f = null); nxV3Reorder(); }
  const d = nxLvData(), sig = d ? d.at + ":" + ee.length : "";
  if (sig === NXLV.sig) return;
  NXLV.sig = sig;
  document.querySelectorAll("[data-nx-lv]").forEach(el => { el.innerHTML = nxLvBoard(); });
  typeof nxWcDraw === "function" && nxWcDraw();
}

// ---- words
function nxLvW(k, f, w) { return nxV3T(...NXLVK[k][f || "n"]); }
function nxLvShort(a) { return "0x" + (a.slice(2, 6) + "..." + a.slice(-4)).toUpperCase(); }
function nxLvAgo(at) { const s = Date.now() / 1e3 - at; return s < 172800 ? nxV3Mins(at) : nxV3T(`${Math.round(s / 86400)} days ago`, `há ${Math.round(s / 86400)} dias`); }
function nxLvUrl(a, ch) { return nxNet(ch).x + "/address/" + a; }
function nxLvTx(tx, ch) { return nxNet(ch).x + "/tx/" + tx; }
function nxLvDay(at) { const d = new Date(1e3 * at); return d.toLocaleDateString(nxV3T("en-US", "pt-BR"), {day: "2-digit", month: "2-digit", timeZone: "UTC"}); }
function nxLvSince(x) {
  const s = x.la ? nxLvAgo(x.la) : "";
  const end = x.la ? nxV3T(`last signature ${s}`, `última assinatura ${s}`) : nxV3T("empty", "vazia");
  return {zero: end, side: end, idle: x.la ? nxV3T(`stopped ${s}`, `parada ${s}`) : nxV3T("stopped", "parada"),
    box: nxV3T("the money is not its own", "o dinheiro não é dela"), copy: nxV3T("moves with another one", "anda com outra")}[x.k];
}
// the way the money took: one chip per stop, each with its amount, what was found there and the transaction
function nxLvTrail(x, bare) {
  const go = x.go || [];
  if (!go.length) return "";
  const end = g => g.k === "in" ? nxV3T("money that came in", "dinheiro que entrou") : g.k === "bridge" ? nxV3T("left the network through a bridge", "saiu da rede por uma ponte") : g.k === "contract" || g.x === "contract" ? nxV3T("put into a contract", "entrou num contrato")
    : g.x === "service" ? nxV3T("a service or exchange", "um serviço ou corretora") : g.c >= 20 ? nxV3T(`active: ${nxV3Usd(g.c)} in cash`, `viva: ${nxV3Usd(g.c)} em caixa`) : nxV3T("emptied too", "também zerou");
  const many = g => g.m > 1 ? nxV3T(`paid ${g.m} wallets at once · `, `pagou ${g.m} carteiras de uma vez · `) : "";
  const cls = g => g.k === "in" ? "ok" : g.k !== "wallet" || g.x === "contract" || g.x === "service" ? "out" : g.c >= 20 ? "ok" : "dry";
  const same = go.some(g => g.k === "wallet" && g.x === "wallet");
  return `<ol class="nx-lv-go">${go.map(g => `<li class="${cls(g)}"><a class="u" href="${g.tx ? nxLvTx(g.tx, g.ch) : nxLvUrl(g.a, g.ch)}" target="_blank" rel="noopener noreferrer" title="${nxV3T("the transaction", "a transação")}">${nxV3Usd(g.u)}${g.at ? `<i>${nxLvDay(g.at)}</i>` : ""}</a>
    <a class="a" href="${nxLvUrl(g.a, g.ch)}" target="_blank" rel="noopener noreferrer"><b>${g.k === "bridge" ? nxV3T("BRIDGE", "PONTE") + " · Relay" : nxLvShort(g.a)}</b><small>${many(g)}${g.new ? nxV3T("new wallet · ", "carteira nova · ") : ""}${end(g)}</small></a></li>`).join("")}</ol>` +
    (same && !bare ? `<p class="nx-lv-same">${nxV3T("The next wallet may belong to the same owner. It is in the scan queue.", "A carteira seguinte pode ser do mesmo dono. Ela está na fila de análise.")}</p>` : "");
}

// kept in sight for good, in any state: every wallet its money reached is watched, and what left them since is here
function nxLvEye(w) {
  const d = nxLvData(), e = d && d.eyes && d.eyes[w.full];
  if (!e) return "";
  return `<div class="nx-lv-eye"><p><b><svg viewBox="0 0 24 24" width="15" height="15" aria-hidden="true"><path d="M2 12s3.6-6.5 10-6.5S22 12 22 12s-3.6 6.5-10 6.5S2 12 2 12Z"/><circle cx="12" cy="12" r="2.8"/></svg>${nxV3T("KEPT IN SIGHT", "SEMPRE DE OLHO")}</b> ${e.n > 1 ? nxV3T(`the robot watches ${e.n} wallets of this trail`, `o robô vigia ${e.n} carteiras desta trilha`) : nxV3T("the robot writes down every time it sends money", "o robô anota toda vez que ela manda dinheiro")}${e.log.length ? "" : nxV3T(" · nothing left since", " · nada saiu desde então")}</p>
    ${e.log.slice(0, 4).map(m => `<div class="nx-lv-em"><span>${m.from === w.full ? nxV3T("it", "ela") : nxLvShort(m.from)}<i>${nxLvAgo(m.at)}</i></span>${nxLvTrail({go: [m]}, 1)}</div>`).join("")}</div>`;
}

// ---- the board UNDER OBSERVATION
function nxLvChip(w) { return `<button type="button" data-open="w:${w.id}" data-nav class="nx-lv-w"><b>${w.a}</b><i>${w.s.toFixed(1)}</i></button>`; }
function nxLvBoard() {
  const d = nxLvData();
  if (!d) return "";
  const by = {side: [], zero: [], idle: [], box: [], copy: []};
  for (const w of ee) { const x = d.w[w.full]; w.off && x && by[w.off] && by[w.off].push([w, x]); }
  const n = Object.values(by).reduce((s, l) => s + l.length, 0);
  let out = `<p class="note">${nxV3T(`The robot reads the cash and the last signature of every wallet once a minute, on both networks. ${n} are off the map right now. An emptied or stopped wallet goes back by itself when it moves again.`,
    `O robô lê o caixa e a última assinatura de cada carteira uma vez por minuto, nas duas redes. ${n} estão fora do mapa agora. Carteira zerada ou parada volta sozinha quando se mexe de novo.`)} <span class="nx-lv-at">${nxV3T("read", "lido")} ${nxV3Mins(d.at)}</span></p>`;
  const card = (k, body) => by[k].length ? `<section class="nx-lv-c ${k}"><h4><em>${by[k].length}</em>${nxLvW(k, by[k].length > 1 ? "p" : "n")}<small>${nxV3T(...NXLVK[k].d)}</small></h4>${body}</section>` : "";
  const money = x => Number.isFinite(x.c) ? nxV3Usd((x.c || 0) + (x.h || 0)) : "—";
  out += `<div class="nx-lv">` + card("side", by.side.map(([w, x]) => `<div class="nx-lv-r">${nxLvChip(w)}<span class="nx-lv-s">${nxLvSince(x)}${x.side ? `<br>${nxV3T("paid by", "paga por")} <a href="${nxLvUrl(x.side)}" target="_blank" rel="noopener noreferrer">${nxLvShort(x.side)} ↗</a>` : ""}</span>${nxLvTrail(x)}${nxLvEye(w)}</div>`).join("")) +
    card("zero", by.zero.map(([w, x]) => `<div class="nx-lv-r">${nxLvChip(w)}<span class="nx-lv-s">${nxLvSince(x)}</span>${nxLvTrail(x)}${nxLvEye(w)}</div>`).join("")) +
    card("idle", `<div class="nx-lv-g">` + by.idle.map(([w, x]) => `<div>${nxLvChip(w)}<span class="nx-lv-s">${nxLvSince(x)} · ${nxV3T("holds", "tem")} ${money(x)}</span></div>`).join("") + `</div>`) +
    card("box", [...by.box.reduce((m, [w, x]) => m.set(x.box || "", [...(m.get(x.box || "") || []), w]), new Map())].map(([b, ws]) =>
      `<div class="nx-lv-b"><p>${nxV3T(`${ws.length} of the map sign to the same contract`, `${ws.length} do mapa assinam para o mesmo contrato`)}${b ? ` <a href="${nxLvUrl(b)}" target="_blank" rel="noopener noreferrer">${nxLvShort(b)} ↗</a>` : ""}</p><div class="nx-lv-ws">${ws.map(nxLvChip).join("")}</div></div>`).join("")) +
    card("copy", `<div class="nx-lv-g">` + by.copy.map(([w, x]) => { const o = nxV3WalletOf(x.cp); return `<div>${nxLvChip(w)}<span class="nx-lv-s">${nxV3T("moves with", "anda com")} ${o ? `<button type="button" data-open="w:${o.id}" data-nav>${o.a}</button>` : x.cp ? nxLvShort(x.cp) : "—"}</span></div>`; }).join("") + `</div>`) + `</div>`;
  const mv = (d.moves || []).filter(m => m.k === "wallet" && m.x === "wallet").slice(0, 6);
  if (mv.length) out += `<section class="nx-lv-c move"><h4>${nxV3T("MONEY SENT TO OTHER WALLETS", "DINHEIRO MANDADO PARA OUTRAS CARTEIRAS")}<small>${nxV3T("a new wallet that gets money from one of the map may be of the same owner", "carteira nova que recebe dinheiro de uma do mapa pode ser do mesmo dono")}</small></h4>${mv.map(m => { const w = nxV3WalletOf(m.from);
    return `<div class="nx-lv-r">${w ? nxLvChip(w) : `<b>${nxLvShort(m.from)}</b>`}<span class="nx-lv-s">${nxV3Mins(m.at)}</span>${nxLvTrail({go: [m]})}</div>`; }).join("")}</section>`;
  return out;
}
function nxLvSection() { return nxLvData() ? it(nxV3T("WALLETS UNDER OBSERVATION", "CARTEIRAS EM OBSERVAÇÃO"), `<div data-nx-lv>${nxLvBoard()}</div>`, "lv") : ""; }
// the strip of the wallet's own page when it is off the map
function nxLvNote(w) {
  if (w.off === "few") return `<div class="nx-lv-off few"><b>${nxV3T("NOT ON THE MAP YET", "AINDA FORA DO MAPA")} · OBS</b><p>${nxV3T("It moves alone and is in profit, but its record does not reach the bar of the map. It is here because it traded tokens that passed the filter. It is no signal to buy.",
    "Ela se mexe sozinha e está no lucro, mas o histórico não alcança a régua do mapa. Está aqui porque negociou tokens que passaram no filtro. Não é sinal de compra.")}</p></div>`;
  const x = w.off && nxLvOf(w);
  if (!x) return "";
  const o = x.cp && nxV3WalletOf(x.cp);
  return `<div class="nx-lv-off ${w.off}"><b>${nxV3T("OFF THE MAP", "FORA DO MAPA")} · ${nxLvW(w.off)}</b><p>${nxV3T(...NXLVK[w.off].d)}. ${nxLvSince(x)}${o ? ` (<button type="button" data-open="w:${o.id}" data-nav>${o.a}</button>)` : ""}.</p>${nxLvTrail(x)}${nxLvEye(w)}</div>`;
}
self.nxLvDbg = () => { const d = nxLvData(); return {at: d && d.at, live: !!(nxV3Act.data && nxV3Act.data.life), on: ee.filter(w => !w.off).length, off: ee.filter(w => w.off).map(w => [w.a, w.off, w.rank]), ranks: ee.slice(0, 5).map(w => [w.rank, w.a, w.s])}; };
nxLvSet();

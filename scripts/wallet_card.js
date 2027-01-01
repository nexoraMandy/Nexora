/*nx-wc*/
// THE WALLET'S CARD (27/12/2026, the owner: "na aba das wallets mostre o caixa da wallet, quanto ele tem, os lucros dela, quanto ela lucrou no token… deixe bem
// bonito"). The vault: what it has right now, coin by coin, read on the chain by this page when the card opens (the robot's last reading until it arrives).
// The profit of the 30 days, and the profit token by token: on the map, under each bubble, and in a chart under it. Every number is one that was read.
const NXWC = {live: {}, busy: {}, all: 0, n: {}};
const NXWCQ = {robinhood: {u: ["https://rpc.mainnet.chain.robinhood.com", "https://robinhood-rpc.publicnode.com"], t: [["WETH", "0x0bd7d308f8e1639fab988df18a8011f41eacad73", 18, 1], ["USDG", "0x5fc5360d0400a0fd4f2af552add042d716f1d168", 6, 0]]},
  base: {u: ["https://base-rpc.publicnode.com"], t: [["WETH", "0x4200000000000000000000000000000000000006", 18, 1], ["USDC", "0x833589fcd6edb6e08f4c7c32d4f71b54bda02913", 6, 0]]},
  ink: {u: ["https://ink-rpc.publicnode.com", "https://rpc-qnd.inkonchain.com"], t: [["WETH", "0x4200000000000000000000000000000000000006", 18, 1], ["USDC", "0x2d270e6886d130d724215a266106e6832161eaed", 6, 0], ["USDG", "0xe343167631d89b6ffc58b88d6b7fb0228795491d", 6, 0], ["USD₮0", "0x0200c29006150606b650577bbe7b6248f58470c1", 6, 0]]}};
async function nxWcAsk(net, a) {
  const q = NXWCQ[net], pad = "0x70a08231" + "0".repeat(24) + a.slice(2);
  const body = JSON.stringify([{jsonrpc: "2.0", id: 0, method: "eth_getBalance", params: [a, "latest"]}, ...q.t.map((t, i) => ({jsonrpc: "2.0", id: i + 1, method: "eth_call", params: [{to: t[1], data: pad}, "latest"]}))]);
  for (const u of q.u) {
    try {
      const r = await fetch(u, {method: "POST", headers: {"Content-Type": "application/json"}, body, signal: AbortSignal.timeout(7000)}), d = await r.json(), by = {};
      if (!Array.isArray(d)) continue;
      for (const x of d) if (/^0x[0-9a-f]+$/i.test(x.result || "")) by[x.id] = Number(BigInt(x.result));
      if ([0, ...q.t.map((t, i) => i + 1)].some(i => !(i in by))) continue;
      return {eth: by[0] / 1e18 + by[1] / 1e18, usd: q.t.slice(1).reduce((s, t, i) => s + by[i + 2] / 10 ** t[2], 0)};
    } catch {}
  }
  return null;
}
// a Solana wallet: its SOL, and the dollars (USDC and USDT) in its token accounts
async function nxWcSol(a) {
  const ask = (method, params) => fetch("https://solana-rpc.publicnode.com", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({jsonrpc: "2.0", id: 1, method, params}), signal: AbortSignal.timeout(8000)})
    .then(r => r.json()).then(d => { if (!d || !d.result) throw Error("no answer"); return d.result.value; });
  const usd = m => ask("getTokenAccountsByOwner", [a, {mint: m}, {encoding: "jsonParsed"}]).then(L => L.reduce((s, x) => s + (x.account.data.parsed.info.tokenAmount.uiAmount || 0), 0));
  try { const [sol, c, t] = await Promise.all([ask("getBalance", [a]), usd("EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"), usd("Es9vMFrzaCERmJfrF4H2FYD4KCoNkY11McCe8BenwNYB")]); return {sol: sol / 1e9, usd: c + t}; } catch { return null; }
}
async function nxWcRead(w) {
  const l = NXWC.live[w.full];
  if (NXWC.busy[w.full] || l && Date.now() - l.at < 45e3) return;
  NXWC.busy[w.full] = 1;
  try {
    if (w.net === "solana") { const s = await nxWcSol(w.full); if (s) NXWC.live[w.full] = {at: Date.now(), s}; }
    else {
    const [r, b, k] = await Promise.all([nxWcAsk("robinhood", w.full), nxWcAsk("base", w.full), NXNETS.ink ? nxWcAsk("ink", w.full) : {eth: 0, usd: 0}]);
    if (r && b && k) NXWC.live[w.full] = {at: Date.now(), r, b, k};
    }
  } finally { delete NXWC.busy[w.full]; }
  nxWcDraw();
}
// what it has: {total, tokens, parts: [{n, v, c}], at, now}; null = nobody read it
function nxWcMoney(w) {
  const x = typeof nxLvOf === "function" ? nxLvOf(w) : null, d = typeof nxLvData === "function" ? nxLvData() : null, l = NXWC.live[w.full], px = d && d.eth;
  const tokens = x && Number.isFinite(x.h) ? x.h : null;
  if (l && l.s) {
    const ps = (nxMarket.quotes["solana:so11111111111111111111111111111111111111112"] || {}).priceUsd;
    if (!ps) return null;
    const parts = [["SOL", l.s.sol * ps, "kn", l.s.sol, 3], [nxV3T("Dollars", "Dólar"), l.s.usd, "u", l.s.usd, 0]].filter(p => p[1] >= .5).map(([n, v, c, q, dg]) => ({n, v, c, q, dg}));
    return {cash: parts.reduce((s, p) => s + p.v, 0), tokens, parts, at: l.at / 1e3, now: 1};
  }
  if (l && px) {
    const parts = [["ETH", l.r.eth * px, "e", l.r.eth, 4], ["USDG", l.r.usd, "u", l.r.usd, 0], ["ETH · Base", l.b.eth * px, "b", l.b.eth, 4], ["USDC · Base", l.b.usd, "c", l.b.usd, 0], ["ETH · Ink", l.k.eth * px, "kn", l.k.eth, 4], [nxV3T("Dollars · Ink", "Dólar · Ink"), l.k.usd, "kn", l.k.usd, 0]].filter(p => p[1] >= .5).map(([n, v, c, q, dg]) => ({n, v, c, q, dg}));
    return {cash: parts.reduce((s, p) => s + p.v, 0), tokens, parts, at: l.at / 1e3, now: 1};
  }
  return x && Number.isFinite(x.c) ? {cash: x.c, tokens, parts: [], at: d.at, now: 0} : null;
}
function nxWcSigned(v) { const a = Math.abs(v); return (v > 0 ? "+" : v < 0 ? "−" : "") + nxV3T("$", "US$ ") + nxV3Num(a, a < 10 && a ? 2 : 0); }
function nxWcTone(v) { return v > 0 ? "up" : v < 0 ? "dn" : ""; }

// ---- beside the map
function nxWcVault(w) {
  const m = nxWcMoney(w);
  if (!m) return `<div class="nx-wc-v"><b class="k">${nxV3T("CASH", "CAIXA")}</b><p class="note">${NXWC.busy[w.full] ? nxV3T("Reading the balance on the chain…", "Lendo o saldo na blockchain…") : nxV3T("The balance could not be read right now.", "Não deu para ler o saldo agora.")}</p></div>`;
  const all = m.cash + (m.tokens || 0), parts = [...m.parts, ...(m.tokens >= .5 ? [{n: nxV3T("Tokens", "Tokens"), v: m.tokens, c: "t"}] : [])];
  return `<div class="nx-wc-v"><b class="k">${nxV3T("IT HAS NOW", "ELA TEM AGORA")}<i class="${m.now ? "on" : ""}">${m.now ? nxV3T("read now", "lido agora") : nxV3Mins(m.at)}</i></b>
    <strong>${nxV3Usd(all)}</strong>
    ${parts.length && all >= 1 ? `<span class="bar" aria-hidden="true">${parts.map(p => `<i class="${p.c}" style="flex:${Math.max(.015, p.v / all).toFixed(4)}"></i>`).join("")}</span>
    <ul>${parts.map(p => `<li class="${p.c}"><span>${p.n}</span><em>${p.q != null ? nxV3Num(p.q, p.dg) : ""}</em><b>${nxV3Usd(p.v)}</b></li>`).join("")}</ul>` : `<p class="note">${all < 1 ? nxV3T("Empty on every network.", "Vazia em todas as redes.") : nxV3T("Cash on all the networks", "Caixa em todas as redes") + (m.tokens >= 1 ? ` · ${nxV3Usd(m.tokens)} ${nxV3T("in tokens", "em tokens")}` : "")}</p>`}</div>`;
}
function nxWcProfit(w) {
  const wr = Number.isFinite(w.wr) ? w.wr : null, c = 2 * Math.PI * 21;
  return `<div class="nx-wc-p"><b class="k">${nxV3T("PROFIT · 30 DAYS", "LUCRO · 30 DIAS")}</b><strong class="${nxWcTone(w.rpnl)}">${nxWcSigned(w.rpnl)}</strong>
    <div class="row"><svg viewBox="0 0 52 52" width="52" height="52" aria-hidden="true"><circle cx="26" cy="26" r="21"/><circle class="v" cx="26" cy="26" r="21" stroke-dasharray="${((wr || 0) * c).toFixed(1)} ${c.toFixed(1)}" transform="rotate(-90 26 26)"/></svg>
    <p><b>${wr == null ? "—" : nxV3Pct(wr)}</b> ${nxV3T("of the positions closed in profit", "das posições fecharam no lucro")}<small>${nxV3Num(w.closed)} ${nxV3T("closed", "fechadas")} · ${nxV3Num(w.x2)} ${nxV3T("made 2× or more", "fizeram 2× ou mais")}</small></p></div></div>`;
}
function nxWcSide(w) {
  nxWcRead(w);
  const note = typeof nxLvNote === "function" ? nxLvNote(w) : "", last = typeof nxLvLast === "function" ? nxLvLast(w) : w.lastAt;
  return `<h3>${nxV3T("WALLET UNDER WATCH", "CARTEIRA VIGIADA")}</h3>${note}<div data-nx-wc="${w.id}">${nxWcVault(w)}</div>${nxWcProfit(w)}
    ${st("NEXORA SCORE", w.s.toFixed(1) + (w.off ? "" : " · #" + w.rank))}
    ${st(nxV3T("NETWORKS", "REDES"), `<span class="nx-wc-net">${nxResearchNets(w)}</span>`)}
    ${w.ein && w.ein.length ? `<div class="kv nx-v3-mom"><b>${nxV3T(`EARLY IN (${nxNet(w.net).s.toUpperCase()} TOKENS THAT ROSE THE MOST)`, `ENTROU CEDO (TOKENS DA ${nxNet(w.net).s.toUpperCase()} QUE MAIS SUBIRAM)`)}</b><span>${w.ein.map(x => `<span class="nx-v3-ein">${_(x)}</span>`).join(" ")}</span></div>` : ""}
    ${typeof nxWiTag === "function" && nxWiStyle(w) ? st(nxV3T("STAYS", "FICA"), nxWiTag(w, 1)) : ""}
    ${st(nxV3T("LAST SIGN OF LIFE", "ÚLTIMO SINAL DE VIDA"), nxV3Ago(last))}
    ${w.swapAt ? st(nxV3T("ENTERED THE MAP", "ENTROU NO MAPA"), nxV3Mins(w.swapAt)) : w.seenAt ? st(nxV3T("READ AGAIN", "LIDA DE NOVO"), nxV3Mins(w.seenAt)) : ""}
    ${(w.e || []).length ? "" : `<p class="note nx-v3-warn">${nxV3T("None of its tokens passes the NEXORA filter right now, so the map shows no token.", "Nenhum token dela passa no filtro da NEXORA agora, então o mapa não mostra token.")}</p>`}
    <p class="note">${nxV3T("Under observation, not approved: independence can't be verified from public data. Profit after fees and gas.", "Em observação, não aprovada: a independência não dá para confirmar com dados públicos. Lucro depois de taxas e gás.")}</p>`;
}
function nxWcDraw() {
  const el = document.querySelector("[data-nx-wc]"), w = el && ae[el.dataset.nxWc];
  if (w) { const h = nxWcVault(w); if (el.innerHTML !== h) el.innerHTML = h; }
  nxWiBar();
}
// the first thing one reads over the map: what it has and what it made
function nxWcStrip(w) {
  const m = nxWcMoney(w);
  return `<span class="nx-wc-s">${m ? `<b>${nxV3Usd(m.cash + (m.tokens || 0))}</b><small>${nxV3T("it has now", "ela tem agora")}</small>` : ""}<b class="${nxWcTone(w.rpnl)}">${nxWcSigned(w.rpnl)}</b><small>${nxV3T("profit, 30 days", "lucro em 30 dias")}</small></span>`;
}

// ---- under each token of the map
function nxWcLab(e) {
  if (ut.view !== "wallet") return null;
  const w = ae[e.w], ev = w && w.evidence.find(x => x.tokenId === e.t), r = w && (nxV3Pos.data[w.id] || []).find(r => r[0] === e.t), v = r && r[4] ? r[8] : ev && ev.saleUsd != null && ev.usd ? ev.saleUsd - ev.usd : null;
  return Number.isFinite(v) && Math.abs(v) >= .5 ? (v > 0 ? "+$" : "−$") + (Math.abs(v) >= 1e4 ? (Math.abs(v) / 1e3).toFixed(1) + "K" : Math.round(Math.abs(v)).toLocaleString("en-US")) : null;
}

// ---- the profit token by token
function nxWcRows(w) { return (nxV3Pos.data[w.id] || []).filter(r => r[4] && Number.isFinite(r[8])); }
function nxWcCurve(rows) {
  const L = rows.filter(r => r[11]).sort((a, b) => a[11] - b[11]);
  if (L.length < 3) return "";
  let s = 0;
  const P = [[L[0][10] || L[0][11], 0], ...L.map(r => [r[11], s += r[8]])], t0 = P[0][0], t1 = P[P.length - 1][0], lo = Math.min(0, ...P.map(p => p[1])), hi = Math.max(0, ...P.map(p => p[1])), W = 640, H = 170, T = 8, B = 3, X = t => (t - t0) / Math.max(1, t1 - t0) * W, Y = v => T + (hi - v) / Math.max(1, hi - lo) * (H - T - B);
  // a step at each sale: between two sales the profit did not change
  const d = P.map((p, i) => i ? `H${X(p[0]).toFixed(1)}V${Y(p[1]).toFixed(1)}` : `M0 ${Y(0).toFixed(1)}`).join(""), y0 = Y(0).toFixed(1), day = t => new Date(1e3 * t).toLocaleDateString(nxV3T("en-US", "pt-BR"), {day: "2-digit", month: "2-digit", timeZone: "UTC"});
  return `<figure class="nx-wc-c ${s >= 0 ? "up" : "dn"}"><figcaption><b>${nxV3T("PROFIT ADDING UP", "LUCRO SOMANDO")}</b><strong>${nxWcSigned(s)}</strong></figcaption>
    <svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" role="img" aria-label="${nxV3T("Profit adding up, sale by sale", "Lucro somando, venda por venda")}: ${nxWcSigned(s)}"><defs><linearGradient id="nxwcg" x1="0" x2="0" y1="0" y2="1"><stop offset="0" class="a"/><stop offset="1" class="b"/></linearGradient></defs>
    <path class="f" d="${d}V${y0}H0Z"/><path class="z" d="M0 ${y0}H${W}"/><path class="l" d="${d}"/></svg><p><span>${day(t0)}</span><span>${day(t1)}</span></p></figure>`;
}
function nxWcChart(w) {
  const rows = nxWcRows(w).sort((a, b) => Math.abs(b[8]) - Math.abs(a[8]));
  if (!nxV3Pos.data[w.id]) return `<p class="note">${nxV3Pos.failed[w.id] ? nxV3T("Couldn't load the trades now. Try again later.", "Não deu para carregar as operações agora. Tente de novo mais tarde.") : nxV3T("Loading trades…", "Carregando operações…")}</p>`;
  if (!rows.length) return `<p class="note">${nxV3T("It has not sold any token in these 30 days.", "Ela não vendeu nenhum token nesses 30 dias.")}</p>`;
  const more = w.npos - (nxV3Pos.data[w.id] || []).length, left = w.rpnl - rows.reduce((s, r) => s + r[8], 0);
  const show = (NXWC.all === w.id ? rows : rows.slice(0, 10)).sort((a, b) => b[8] - a[8]), top = Math.max(0, ...show.map(r => r[8])), low = Math.max(0, ...show.map(r => -r[8])), zero = 100 * low / Math.max(1, top + low), won = rows.filter(r => r[8] > 0), lost = rows.filter(r => r[8] < 0), sum = l => l.reduce((s, r) => s + r[8], 0);
  const bar = r => {
    const t = r[0] && se[r[0]], pc = Math.max(.6, 100 * Math.abs(r[8]) / Math.max(1, top + low)), up = r[8] >= 0, pic = t && typeof nxLgImg === "function" ? nxLgImg(t) : `<span class="nx-wc-0" aria-hidden="true">${_(String(r[2]).replace(/^\$/, "").slice(0, 2))}</span>`;
    const name = `${pic}<b>${_(r[2])}</b><small>${nxV3Usd(r[5] || null)} → ${nxV3Usd(r[6])}${Number.isFinite(r[7]) && r[14] ? ` · ${nxV3Multiple(r[7])}` : ""}</small>`;
    return `<li class="${up ? "up" : "dn"}"${t ? ` data-hl="${t.id}"` : ""}>${t ? `<button type="button" class="n" data-open="t:${t.id}" data-nav>${name}</button>` : `<span class="n">${name}</span>`}<span class="g" aria-hidden="true"><i style="width:${pc.toFixed(1)}%"></i></span><strong>${nxWcSigned(r[8])}</strong></li>`;
  };
  return `<div class="nx-wc-t">${nxWcCurve(rows)}<div class="sum"><p class="up"><b>${won.length}</b> ${nxV3T("tokens in profit", "tokens no lucro")}<strong>${nxWcSigned(sum(won))}</strong></p><p class="dn"><b>${lost.length}</b> ${nxV3T("tokens at a loss", "tokens no prejuízo")}<strong>${nxWcSigned(sum(lost))}</strong></p></div></div>
    <ul class="nx-wc-b" style="--z:${zero.toFixed(1)}%">${show.map(bar).join("")}</ul>
    ${rows.length > 10 ? `<button type="button" class="nx-wc-m" data-nx-wc-all="${w.id}">${NXWC.all === w.id ? nxV3T("SHOW LESS", "MOSTRAR MENOS") : nxV3T(`SEE ALL ${rows.length}`, `VER OS ${rows.length}`)}</button>` : ""}
    <p class="note">${more > 0 ? nxV3T(`These are the ${w.npos - more} biggest of the ${w.npos} tokens it traded in 30 days; the other ${more}, with the gas, add ${nxWcSigned(left)}. `, `Estes são os ${w.npos - more} maiores dos ${w.npos} tokens que ela negociou em 30 dias; os outros ${more}, com o gás, somam ${nxWcSigned(left)}. `) : ""}${nxV3T("Bought → sold, after fees. A token without a link is outside the filter today.", "Comprou → vendeu, depois das taxas. Token sem link está fora do filtro hoje.")}</p>`;
}
function nxWcSection(w) { return it(nxV3T("PROFIT TOKEN BY TOKEN", "LUCRO EM CADA TOKEN"), `<div data-nx-wc-t="${w.id}">${nxWcChart(w)}</div>`, "wc"); }
document.addEventListener("click", ev => {
  const b = ev.target.closest && ev.target.closest("[data-nx-wc-all]");
  if (!b) return;
  const id = b.dataset.nxWcAll, el = b.closest("[data-nx-wc-t]");
  NXWC.all = NXWC.all === id ? 0 : id;
  el.innerHTML = nxWcChart(ae[id]);
  if (!NXWC.all) el.closest(".sec").scrollIntoView({block: "nearest"});
});
setInterval(() => { if (!document.hidden && ut.view === "wallet" && ae[ut.id]) nxWcRead(ae[ut.id]); }, 6e4);
self.nxWcDbg = () => { const w = ae[ut.id]; return w && {live: NXWC.live[w.full] || null, m: nxWcMoney(w), rows: nxWcRows(w).length}; };

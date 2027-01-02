/*nx-sh*/
// THE LINK OF A TOKEN OR A WALLET (26/12/2026, idea 9 of the owner's choice). While one is open the address of the page is its own (/t/0x… or /w/0x…): copied and
// sent on X or Telegram, it shows the picture of that token or wallet (api/share.js, api/card.js), and whoever touches it comes in with it open.
const NXSH = {ask: null, t: 0};
const nxShObj = () => ut.view === "token" ? se[ut.id] : ut.view === "wallet" ? ae[ut.id] : null;
const nxShPath = o => "/" + (ut.view === "token" ? "t" : "w") + "/" + o.full;
const nxShAt = () => { const m = location.hash.match(/^#\/([tw])\/(\w{32,44})$/) || location.pathname.match(/^\/([tw])\/(\w{32,44})\/?$/), a = m && nxLow(m[2]); return m && nxAddr(a) ? [m[1], a] : []; };
const NXSHI = '<svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 15V3.6M7.6 7.6 12 3.2l4.4 4.4"/><path d="M5 12v6.5A2.5 2.5 0 0 0 7.5 21h9a2.5 2.5 0 0 0 2.5-2.5V12"/></svg>';
function nxShSync() {
  const o = nxShObj(), bar = X(".tbar .r"); let b = X("#nxshr");
  if (bar && !b) {
    b = document.createElement("button"); b.id = "nxshr"; b.type = "button"; b.innerHTML = NXSHI + "<span></span>"; b.addEventListener("click", nxShSend);
    X("#back").insertAdjacentElement("afterend", b);
  }
  if (b) { b.hidden = !o || !o.full; b.querySelector("span").textContent = nxV3T("SHARE", "COMPARTILHAR"); b.setAttribute("aria-label", ut.view === "token" ? nxV3T("Share this token", "Compartilhar este token") : nxV3T("Share this wallet", "Compartilhar esta carteira")); }
}
// the address of what is on the screen (the site writes it at every change of view, in V)
function nxShTo() {
  const o = nxShObj(), q = /[?&]diag\b/.test(location.search) ? location.search : "", home = /^\/[tw]\/\w{32,44}\/?$/.test(location.pathname) ? "/" : location.pathname, so = typeof nxSoIs === "function" && nxSoIs();
  if (NXSH.ask) return location.pathname + location.search + location.hash;                       // the link that was asked for still waits
  return o && o.full && /^http/.test(location.protocol) ? nxShPath(o) + q : home + q + (so ? ut.view === "tokens" ? "#solana-tokens" : "#solana" : ut.view === "tokens" ? "#top-tokens" : "");
}
function nxShSend() {
  const o = nxShObj(); if (!o) return;
  const u = "https://nexorapons.app" + nxShPath(o), name = ut.view === "token" ? o.sym : nxV3T("Wallet ", "Carteira ") + o.a, say = t => typeof nxToast === "function" && nxToast(t);
  const ask = () => prompt(nxV3T("Copy the link:", "Copie o link:"), u), copy = () => navigator.clipboard ? navigator.clipboard.writeText(u).then(() => say(nxV3T("LINK COPIED · IT CARRIES THE CARD", "LINK COPIADO · ELE LEVA O CARTÃO")), ask) : ask();
  try { i("tick"); } catch (e) {}
  fetch(`/api/card?k=${ut.view === "token" ? "t" : "w"}&a=${o.full}&d=${new Date().toISOString().slice(0, 13).replace(/\D/g, "")}`).catch(() => {});      // drawn now, so it is ready when the other side asks
  if (navigator.share && matchMedia("(pointer: coarse)").matches) navigator.share({title: name + " · NEXORA", url: u}).catch(e => { e.name !== "AbortError" && copy(); }); else copy();
}
function nxShOpen(k, a) { const o = (typeof nxSoAll === "function" ? nxSoAll(k) : k === "t" ? te : ee).find(x => x.full === a); if (o) { if (k === "t" && ut.view === "wallets") ut.list = "tokens"; P(k, o.id); } return !!o; }
function nxShBoot() {
  const [k, a] = nxShAt();
  if (!k) return;
  // a link to a token opens the token: the opening of the site stays for who comes in by the front door
  if (Tt) { n(); K(); X("#intro").style.display = "none"; }
  document.documentElement.classList.remove("nxsh-go");
  NXSH.ask = [k, a];
  const t0 = Date.now(), end = () => { NXSH.ask = null; try { history.replaceState(null, "", nxShTo()); } catch (e) {} }, go = () => {
    if (ut.view !== "wallets" && ut.view !== "tokens") return end();                  // the person already opened something else
    if (nxShOpen(k, a)) return end();
    // an address of Solana: its list only fills in while its world is on the map, and a token that came in after the last build is in no other place
    if (!/^0x/.test(a) && typeof nxSoGo === "function" && !nxSoIs()) { if (k === "t") ut.view = ut.list = "tokens"; nxSoGo("sol"); }
    // not on the list: the newest scan of that address, if there is one (28/12/2026)
    if (!NXSH.sc && Date.now() - t0 > 2500 && self.NXSC && NXSC.openOf) NXSH.sc = NXSC.openOf(a).then(ok => { if (ok) { clearTimeout(NXSH.t); end(); } }).catch(() => 0);
    if (Date.now() - t0 < 12000) return void (NXSH.t = setTimeout(go, 400));          // a token that came in after the last build: it comes with the live list
    end(); typeof nxToast === "function" && nxToast(k === "t" ? nxV3T("THIS TOKEN IS NOT ON NEXORA NOW", "ESTE TOKEN NÃO ESTÁ NA NEXORA AGORA") : nxV3T("THIS WALLET IS NOT ON THE MAP NOW", "ESTA CARTEIRA NÃO ESTÁ NO MAPA AGORA"));
  };
  go();
}
function nxShDbg(k) { const o = nxShObj(); return {v: ut.view, f: o ? o.full : "", at: location.pathname + location.hash, w: ee[k || 0].id}; }

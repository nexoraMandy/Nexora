/*nx-ap*/
// THE PHONE AS AN APP (26/12/2026, idea 6 of the owner's choice), up to 860 px: a lean bar on top (the name, the wallet, the menu), the places of the
// site in a bar at the bottom with Mandy in the middle, and the map in a tall frame on the first screen. Nothing was rewritten: the bar presses the
// buttons the site always had, and the menu is the old header (its list, the contract, the radio, the switches) in a sheet.
const NXAP = {mq: matchMedia("(max-width:860px)"), open: 0, by: ""};
function nxApOn() { return NXAP.mq.matches }
function nxApMenu(v, by) {
  const h = document.documentElement, b = X("#nxat .mn");
  v = !!v; if (v === !!NXAP.open) return;
  NXAP.open = v ? 1 : 0; NXAP.by = v ? by || "" : "";
  h.classList.toggle("nxap-m", v);
  b.setAttribute("aria-expanded", v); b.setAttribute("aria-label", v ? nxV3T("Close the menu", "Fechar o menu") : nxV3T("Open the menu", "Abrir o menu"));
  if (v) { X("#hud").scrollTop = 0; by || X("#menu .mi").focus({preventScroll: true}); } else by || b.focus({preventScroll: true});
}
function nxApTab(k) {
  const m = X("#nxrm"), was = m && !m.hidden;
  if (k !== "radio" && was) nxRMenu(!1);
  nxApMenu(0, "tab");
  if (k === "mandy") return void X("#mtopen").click();
  if (k === "radio") return void (typeof nxRMenu === "function" && (was ? (m.hidden = !0, nxApSync()) : (nxRMenu(), nxApSync())));
  if (k === "files") return void (X("#menu .nxmfm") || X("#nxrtb") || X('#menu [data-menu="wallets"]')).click();
  const at = dt(ut.view) && ut.list === k;
  at || X(`#menu [data-menu="${k}"]`).click();
  scrollTo({top: 0, behavior: at && !j ? "smooth" : "instant"});
}
// which place is lit, and the name of what is open in the head of the map
function nxApSync() {
  const m = X("#nxrm"), r = m && !m.hidden;
  Q("#nxab [data-ap]").forEach(b => { const on = b.dataset.ap === (r ? "radio" : ut.list); b.classList.toggle("a", on); on ? b.setAttribute("aria-current", "page") : b.removeAttribute("aria-current"); });
  const t = X("#ttl"), o = !dt(ut.view) && (ut.view === "wallet" ? ae[ut.id] : se[ut.id]);
  document.documentElement.classList.toggle("nxap-d", !!o);
  t && (o ? t.dataset.s = ut.view === "wallet" ? o.a : o.sym : delete t.dataset.s);
}
// The Roadmap shows parts of the page: what lives in the menu now is shown there (nxrtQ)
function nxApFor(sel) {
  if (!nxApOn()) return null;
  if (sel === "#mtopen") return [X("#nxab .m")];
  const tab = /data-menu="(wallets|tokens)"/.exec(sel);
  if (tab) { NXAP.by === "rt" && nxApMenu(0, "rt"); return [X(`#nxab [data-ap="${tab[1]}"]`)]; }
  const inside = [...document.querySelectorAll(sel)].some(e => e.closest("#hud,#topr"));
  if (inside) nxApMenu(1, "rt"); else if (NXAP.by === "rt") nxApMenu(0, "rt");
  return null;
}
function nxApBoot() {
  const top = X("#nxat"), tab = X("#nxab");
  if (!top || !tab) return;
  X("#nxat .mn").addEventListener("click", () => nxApMenu(!NXAP.open));
  X("#nxat .lg").addEventListener("click", () => nxSet(NXI.lang === "en" ? "pt" : "en"));
  X("#nxat .nm").addEventListener("click", () => nxApTab("wallets"));
  tab.addEventListener("click", e => { const b = e.target.closest("[data-ap]"); b && nxApTab(b.dataset.ap); });
  // a place chosen in the menu closes it; the switches (language, music, sound) do not
  X("#hud").addEventListener("click", e => { NXAP.open && e.target.closest("#menu button, #menu a, #nxtvm") && nxApMenu(0, "tab"); });
  document.addEventListener("keydown", e => { if (e.key === "Escape" && NXAP.open) { e.stopPropagation(); nxApMenu(0); } }, !0);
  // the queue of the scan: a line under the map, not in the menu
  const put = () => { const q = X("#nxtvm"), c = X("#console"); if (q && c && nxApOn() && q.previousElementSibling !== c) c.after(q); nxApOn() || nxApMenu(0, "tab"); };
  put(); setTimeout(put, 1500); setTimeout(put, 5000);
  NXAP.mq.addEventListener ? NXAP.mq.addEventListener("change", put) : NXAP.mq.addListener(put);
  // the menu of the stations closes by itself in more than one way
  document.addEventListener("click", () => setTimeout(nxApSync, 60));
  nxApSync();
}

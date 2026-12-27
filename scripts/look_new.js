/*nx-ln*/
// MANDY IS LIT ON ARRIVAL, IN SILENCE (26/12/2026, idea 4 of the owner's choice). Oe.hush = 1 from the moment the page opens until the person
// reaches for her (the panel, the figure, the terminal, a question): until then she stands there, says nothing, asks the server for nothing, and what
// she would tell about the page is only written. Her voice is the one of always from the first touch on.
function nxHush(e) {
  const t = X("#say");
  clearInterval(Ae);
  Me = e; Se.next = -1;
  t && (t.textContent = nxT(e));
}
function nxWake(voice) {
  if (!Oe.hush) return false;
  Oe.hush = 0;
  self.nxMvHold = 0;
  document.documentElement.classList.remove("nxln-hush");
  T(!0, !0);
  self.nxMV && nxMV.pose(7);
  voice && y(!0);
  return true;
}
function nxLnBoot() {
  Oe.hush = 1; self.nxMvHold = 1;
  document.documentElement.classList.add("nxln-hush");
  T(!0, !0);
  const v = X("#mvoice span"); v && (v.textContent = "VOICE : OFF");
  // she starts to breathe when the page has settled: never on the way of its opening, and not on a weak computer
  let n = 0;
  const go = () => {
    if (!self.nxMvHold) return;
    if (document.documentElement.classList.contains("intro-on") || document.hidden) return void (n++ < 400 && setTimeout(go, 1200));
    if (Oe.hush && ("lite" === Ie.tier || innerWidth <= 860)) return;
    self.nxMvHold = 0; self.nxMV && nxMV.pose(7);
  };
  addEventListener("load", () => setTimeout(go, 2600), {once: true});
}
function nxLnDbg() { return {on: Oe.on, hush: Oe.hush || 0, hold: self.nxMvHold || 0, voice: Oe.voice, say: X("#say").textContent, cls: X("#mandy").className, vb: X("#mvoice").textContent.trim()}; }

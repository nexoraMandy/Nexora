/*nx-ca*/
// THE CARD OF A TOKEN (28/12/2026, the owner: "junto com o link eu quero cards… uma cartinha mesmo, frente e verso"). SHARE, with a token open, brings its card: Mandy with
// the token, the most it made and what it is worth now; it turns over (thesis, price, what was checked). Drawn by the server (api/card.js), the same picture the link
// carries. From here it is posted on X, sent from the phone with both sides, saved, or only the link is copied.
const NXCA = {el: null, t: null, back: 0, img: {}, d: null, from: null};
const nxCaHour = () => new Date().toISOString().slice(0, 13).replace(/\D/g, "");
const nxCaUrl = (t, s) => `/api/card?k=t&a=${t.full}&s=${s}&d=${nxCaHour()}`, nxCaLink = t => "https://nexorapons.app/t/" + t.full;
function nxCaOpen(t, from) {
  nxCaClose(1);
  const L = NXCA; L.t = t; L.back = 0; L.img = {}; L.d = null; L.from = from || document.activeElement;
  const el = L.el = document.createElement("div"), side = s => `<span class="nxca-s nxca-${s}" data-s="${s}"><i class="nxca-w" aria-hidden="true"></i></span>`, b = (a, h, c = "") => `<button type="button" class="${c}" data-ca="${a}">${h}</button>`;
  el.id = "nxca"; el.setAttribute("role", "dialog"); el.setAttribute("aria-modal", "true"); el.setAttribute("aria-label", nxV3T("Card of ", "Carta do ") + t.sym);
  const can = navigator.share && matchMedia("(pointer: coarse)").matches;
  el.innerHTML = `<div class="nxca-in"><button type="button" class="nxca-x" data-ca="x" aria-label="${nxV3T("Close", "Fechar")}">✕</button>
    <button type="button" class="nxca-c" data-ca="flip" aria-label="${nxV3T("Turn the card over", "Virar a carta")}"><span class="nxca-f">${side("front")}${side("back")}</span></button>
    <div class="nxca-do"><h3>${_(t.sym)}</h3><p class="nxca-say" aria-live="polite">${nxV3T("Drawing the card…", "Desenhando a carta…")}</p>
      ${can ? b("send", nxV3T("SHARE THE CARD", "COMPARTILHAR A CARTA"), "nxca-go") : b("x-post", nxV3T("POST ON X", "POSTAR NO X"), "nxca-go")}
      ${can ? b("x-post", nxV3T("POST ON X", "POSTAR NO X")) : ""}${b("link", nxV3T("COPY THE LINK", "COPIAR O LINK"))}${b("save", nxV3T("SAVE THIS SIDE", "SALVAR ESTE LADO"))}${b("flip", nxV3T("TURN IT OVER ↻", "VIRAR ↻"), "nxca-t")}
      <small>${nxV3T("The link already carries the card: X, Telegram and WhatsApp show it by themselves. Not a recommendation.", "O link já leva a carta: X, Telegram e WhatsApp mostram sozinhos. Não é recomendação.")}</small></div></div>`;
  document.body.appendChild(el); document.documentElement.classList.add("nxca-on");
  el.addEventListener("click", nxCaDo); document.addEventListener("keydown", nxCaKey, true);
  if (matchMedia("(hover: hover)").matches && !matchMedia("(prefers-reduced-motion: reduce)").matches) {
    const c = el.querySelector(".nxca-c"), f = c.querySelector(".nxca-f");
    c.addEventListener("pointermove", e => { const r = c.getBoundingClientRect(), x = (e.clientX - r.left) / r.width - .5, y = (e.clientY - r.top) / r.height - .5; f.style.setProperty("--ry", (x * 16).toFixed(1) + "deg"); f.style.setProperty("--rx", (-y * 12).toFixed(1) + "deg"); f.style.setProperty("--gx", (50 + x * 90).toFixed(0) + "%"); });
    c.addEventListener("pointerleave", () => { f.style.setProperty("--ry", "0deg"); f.style.setProperty("--rx", "0deg"); });
  }
  requestAnimationFrame(() => el.classList.add("on"));
  (el.querySelector(".nxca-go") || el.querySelector(".nxca-x")).focus({preventScroll: true});
  nxCaLoad("front").then(ok => { if (NXCA.el !== el) return; if (!ok) el.querySelector(".nxca-say").textContent = nxV3T("The card did not come now. Try again in a moment, or copy the link.", "A carta não veio agora. Tente de novo em instantes, ou copie o link."); else nxCaLoad("back"); });
  fetch(nxCaUrl(t, "info")).then(r => r.ok ? r.json() : null).then(d => { if (!d || NXCA.el !== el) return; L.d = d; el.querySelector(".nxca-say").innerHTML = (d.found ? `${nxV3T("Found at", "Achado com")} <b class="g">${_(d.found)}</b> · ` : "") + `<b>${_(d.v)}${d.x ? " · " + _(d.x) : ""}</b> · ${nxV3T("now", "agora")} <b class="n">${_(d.now)}</b>`; }).catch(() => {});
  fetch(`/api/card?k=t&a=${t.full}&d=${nxCaHour()}`).catch(() => {});              // the picture of the link, ready for when the other side asks
}
// one side, as a file: shown, saved and sent without asking the server again
function nxCaLoad(s) {
  const L = NXCA, el = L.el, t = L.t;
  return L.img[s] || (L.img[s] = fetch(nxCaUrl(t, s)).then(r => { if (!r.ok || !/^image\/png/.test(r.headers.get("content-type") || "")) throw 0; return r.blob(); }).then(b => {
    if (NXCA.el !== el) return null;
    const box = el.querySelector(`[data-s="${s}"]`), im = new Image(); im.alt = t.sym + (s === "front" ? "" : ", back"); im.src = URL.createObjectURL(b); im.decode ? im.decode().then(() => box.replaceChildren(im), () => box.replaceChildren(im)) : box.replaceChildren(im);
    return new File([b], `NEXORA-${t.sym.replace(/[^\w-]/g, "")}-${s === "front" ? "1" : "2"}.png`, {type: "image/png"});
  }).catch(() => { delete L.img[s]; return null; }));
}
// what goes with the card on X: in English, like the card
const nxCaText = () => { const d = NXCA.d, t = NXCA.t; return t.sym + (!d ? "" : d.found ? `\n\nFound by NEXORA at ${d.found}${d.ath ? `\nATH since found: ${d.ath} (${d.v}${d.x ? ", " + d.x : ""})` : ""}\nNow: ${d.now}` : ` · now ${d.now}`) + (d && d.say ? "\n\n" + d.say : "") + "\n\nCA " + t.full; };
async function nxCaDo(e) {
  if (e.target === NXCA.el) return nxCaClose();
  const b = e.target.closest("[data-ca]"), L = NXCA, t = L.t, say = s => typeof nxToast === "function" && nxToast(s); if (!b) return;
  const u = nxCaLink(t), copy = () => navigator.clipboard ? navigator.clipboard.writeText(u).then(() => say(nxV3T("LINK COPIED · IT CARRIES THE CARD", "LINK COPIADO · ELE LEVA A CARTA")), () => prompt(nxV3T("Copy the link:", "Copie o link:"), u)) : prompt(nxV3T("Copy the link:", "Copie o link:"), u);
  try { i("tick"); } catch (x) {}
  switch (b.dataset.ca) {
    case "x": return nxCaClose();
    case "flip": L.back ^= 1; L.el.querySelector(".nxca-f").classList.toggle("nxca-turn", !!L.back); L.el.querySelector(".nxca-c").classList.add("nxca-seen"); return void nxCaLoad(L.back ? "back" : "front");
    case "link": return copy();
    case "x-post": return void window.open("https://twitter.com/intent/tweet?text=" + encodeURIComponent(nxCaText()) + "&url=" + encodeURIComponent(u), "_blank", "noopener,noreferrer");
    case "save": { const f = await nxCaLoad(L.back ? "back" : "front"); if (!f) return say(nxV3T("THE CARD DID NOT COME · TRY AGAIN", "A CARTA NÃO VEIO · TENTE DE NOVO")); const a = document.createElement("a"); a.href = URL.createObjectURL(f); a.download = f.name; document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 4000); return; }
    case "send": { const fs = (await Promise.all([nxCaLoad("front"), nxCaLoad("back")])).filter(Boolean), d = {title: t.sym + " · NEXORA", text: nxCaText() + "\n" + u};
      if (fs.length && navigator.canShare && navigator.canShare({files: fs})) d.files = fs; else d.url = u, d.text = nxCaText();
      return void navigator.share(d).catch(x => { x.name !== "AbortError" && copy(); }); }
  }
}
function nxCaKey(e) {
  const el = NXCA.el; if (!el) return;
  e.stopImmediatePropagation();
  if (e.key === "Escape") { e.preventDefault(); return nxCaClose(); }
  if (e.key === "ArrowLeft" || e.key === "ArrowRight") { e.preventDefault(); return el.querySelector(".nxca-c").click(); }
  if (e.key === "Tab") { const F = [...el.querySelectorAll("button")].filter(b => b.offsetParent), k = F.indexOf(document.activeElement); e.preventDefault(); F[(k + (e.shiftKey ? F.length - 1 : 1)) % F.length].focus(); }
}
function nxCaClose(now) {
  const L = NXCA, el = L.el; if (!el) return;
  L.el = null; document.removeEventListener("keydown", nxCaKey, true); document.documentElement.classList.remove("nxca-on"); el.classList.remove("on");
  const end = () => { el.querySelectorAll("img").forEach(im => URL.revokeObjectURL(im.src)); el.remove(); };
  now ? end() : setTimeout(end, 260);
  if (!now && L.from && L.from.isConnected) L.from.focus({preventScroll: true});
}

/*nx-lg*/
// THE PICTURE OF EACH TOKEN (26/12/2026, idea 1 of the owner's choice). The project chooses it on DEX Screener; our own server serves it
// (api/logo.js) and can refuse one (api/_logo_block.json). A rejected token has no picture: it is a red sphere, as always.
const NXLG = {by: new Map()};
function nxLgSrc(t) {
  if (!t || !t.full) return "";
  const q = typeof nxMarket === "object" && nxMarket.quotes[nxMarketKey(t)];
  if (q && "logo" in q) t.lg = q.logo || "";
  if (!t.lg) return "";
  const r = typeof nxV3Rej === "function" ? nxV3Rej(t) : null;
  return r && r.k !== "obs" ? "" : "/api/logo?t=" + t.full + "&v=" + t.lg;
}
// two letters for a token without a picture
function nxLgIni(t) { return String(t.sym || "?").replace(/^\$/, "").replace(/[^\p{L}\p{N}]/gu, "").slice(0, 2).toUpperCase() || "?" }
// the picture for the canvas: {ok, img, col: the colour of its halo}. Asked for once; a failure is tried again after a minute
function nxLgPic(t) {
  const u = nxLgSrc(t);
  if (!u) return null;
  let p = NXLG.by.get(u);
  if (p && !(p.bad && performance.now() - p.bad > 6e4)) return p.ok ? p : null;
  p = {ok: 0, bad: 0, img: new Image(), col: [120, 140, 255], u};
  NXLG.by.set(u, p);
  p.img.decoding = "async";
  p.img.onload = () => {
    const go = () => { nxLgCol(p); p.ok = 1; if (typeof NXCV !== "undefined" && NXCV.on) { NXCV.dirty = 1; nxCvKick(); } typeof nxTMkick === "function" && nxTMkick(); };
    p.img.decode ? p.img.decode().then(go, go) : go();
  };
  p.img.onerror = () => { p.bad = performance.now(); };
  p.img.src = u;
  return null;
}
// the colour of the halo: the mean of the picture, where strong colours count more than greys
function nxLgCol(p) {
  try {
    const q = document.createElement("canvas"); q.width = q.height = 12;
    const z = q.getContext("2d", {willReadFrequently: true}); z.drawImage(p.img, 0, 0, 12, 12);
    const d = z.getImageData(0, 0, 12, 12).data; let r = 0, g = 0, b = 0, n = 0;
    for (let k = 0; k < d.length; k += 4) { const mx = Math.max(d[k], d[k + 1], d[k + 2]), mn = Math.min(d[k], d[k + 1], d[k + 2]), w = (.05 + (mx - mn) / 255) * d[k + 3] / 255; r += d[k] * w; g += d[k + 1] * w; b += d[k + 2] * w; n += w; }
    // (bright enough to glow on the dark stage, and in steps, so that few different halos are drawn)
    const m = Math.max(r, g, b) / n || 1, f = Math.max(1, 190 / m);
    p.col = [r, g, b].map(v => Math.min(255, Math.round(v / n * f / 16) * 16));
  } catch (e) {}
}
// the picture already round, for the map of the terminal (mandy_map.js); the rim of the sphere, with the colour of the moment, stays around it
function nxLgDisc(t) {
  const p = nxLgPic(t);
  if (!p || p.rd) return p && p.rd;
  const q = p.rd = document.createElement("canvas"), n = q.width = q.height = 160, c = q.getContext("2d"), g = c.createRadialGradient(n * .34, n * .22, 0, n * .34, n * .22, n * .62);
  c.beginPath(); c.arc(n / 2, n / 2, n / 2 - 1, 0, 6.2832); c.clip(); c.fillStyle = "#0a1030"; c.fillRect(0, 0, n, n); c.drawImage(p.img, 0, 0, n, n);
  g.addColorStop(0, "rgba(255,255,255,.3)"); g.addColorStop(1, "rgba(255,255,255,0)"); c.fillStyle = g; c.fillRect(0, 0, n, n);
  return q;
}
// the picture in a list or a card: the letters are under it, and stay if it does not come
function nxLgImg(t, cls = "") {
  const u = nxLgSrc(t);
  return `<i class="nxlg ${cls}" aria-hidden="true"><b>${_(nxLgIni(t))}</b>${u ? `<img src="${u}" alt="" width="96" height="96" decoding="async">` : ""}</i>`;
}
document.addEventListener("error", e => { const el = e.target; el && el.tagName === "IMG" && el.parentElement && el.parentElement.classList.contains("nxlg") && el.remove(); }, true);

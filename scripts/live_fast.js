/*nx-qk*/
// THE FAST READING (27/12/2026). The owner: "o mapa de neurônios deve atualizar mais vezes, como podemos fazer isso". The robot that watches the wallets reads
// every minute but delivers every ~4, so a trade took up to 5 minutes to appear. While somebody is looking, the page asks /api/live, which reads the chain at
// that moment (api/_live.cjs), and puts what is new on top of the robot's list: neurons, live activity, the watch TV and the pulses of the map.
// Every 4 seconds with the neurons open, every 20 with their TV or the live activity in sight, never with the tab hidden or a window over them.
// If it fails, the list of the robot stays, with its own time. Prefix nxQk / NXQK. Key leitura_rapida.
const NXQK = {ev: [], at: 0, block: 0, busy: 0, bad: 0, last: -1e9, n: 0, got: 0, beat: -1e9, use: performance.now()};
function nxQkWant() {
  if (document.hidden || !nxV3Act.data) return 0;
  if (NXNU.on) return performance.now() - NXQK.use > 3e5 ? 12e3 : 4e3;                 // left open and nobody there: slower
  if (self.nxCov && nxCov() || /\b(mt-on|nxmf-on|fm-on)\b/.test(document.documentElement.className)) return 0;
  if (NXWL.w.some(s => s.see && s.a && s.a.k === "rob" && /^(neu|vig)$/.test(s.a.r))) return 2e4;
  return [...document.querySelectorAll("[data-nx-v3-feed]")].some(e => { const r = e.getBoundingClientRect(); return r.height && r.bottom > 0 && r.top < innerHeight; }) ? 2e4 : 0;
}
const nxQkKey = e => e.tx + e.token + e.wallet;
// the trades the robot has not delivered yet go on top of its list
function nxQkMix() {
  const d = nxV3Act.data; if (!d || !NXQK.at) return 0;
  const had = new Set(d.events.map(nxQkKey)), L = NXQK.ev.filter(e => !had.has(nxQkKey(e))), late = NXQK.at > Date.parse(d.updatedAt) / 1e3;
  if (L.length || late) nxV3Act.data = {...d, ...(L.length ? {events: L.concat(d.events).sort((x, y) => y.at - x.at)} : {}), ...(late ? {updatedAt: new Date(NXQK.at * 1e3).toISOString()} : {})};
  return L.length;
}
async function nxQkAsk() {
  NXQK.busy = 1; NXQK.last = performance.now();
  try {
    const r = await fetch("/api/live", {headers: {Accept: "application/json"}, signal: AbortSignal.timeout(9000)}); if (!r.ok) throw Error("live");
    const d = await r.json(); if (d.version !== 1 || !Array.isArray(d.events)) throw Error("live");
    const now = Date.now() / 1e3, k = new Set(d.events.map(nxQkKey));
    if (d.block > NXQK.block) NXQK.beat = performance.now();
    NXQK.ev = d.events.concat(NXQK.ev.filter(e => !k.has(nxQkKey(e)) && now - e.at < 1800)); NXQK.at = Math.max(NXQK.at, d.at); NXQK.block = Math.max(NXQK.block, d.block); NXQK.n++; NXQK.bad = 0;
    const n = nxQkMix(); if (n) { NXQK.got += n; nxV3RenderFeed(); typeof nxLkLive === "function" && nxLkLive(); }
  } catch { NXQK.bad++; } finally { NXQK.busy = 0; }
}
setInterval(() => { const w = nxQkWant(); if (w && !NXQK.busy && performance.now() - NXQK.last >= Math.max(w, NXQK.bad ? Math.min(12e4, 6e3 * NXQK.bad * NXQK.bad) : 0) - 60) nxQkAsk(); }, 500);
for (const k of ["pointerdown", "pointermove", "keydown"]) addEventListener(k, () => { NXQK.use = performance.now(); }, {passive: true, capture: true});
// what the neurons say about it: the block that was read and how long ago; one faint wave for each reading
function nxQkSay() {
  const e = document.querySelector("#nxnu .nxnu-lv"); if (!e) return;
  const s = NXQK.at ? Math.max(0, Math.round(Date.now() / 1e3 - NXQK.at)) : -1, on = s >= 0 && s < 40, h = on ? nxV3T("live · block ", "ao vivo · bloco ") + nxV3NF(nxV3T("en-US", "pt-BR"), {maximumFractionDigits: 0}, "wl0").format(NXQK.block) + " · " + nxWlAgo(NXQK.at) : nxV3T("last reading ", "última leitura ") + nxWlAgo(Date.parse(nxV3Act.data.updatedAt) / 1e3);
  if (e._h !== h) e.querySelector("span").textContent = e._h = h; if (e._o !== on) e.classList.toggle("on", e._o = on);
}
function nxQkWave(c, W, H, now) {
  const u = (now - NXQK.beat) / 2200; if (u < 0 || u > 1 || NXWL.still.matches) return;
  c.beginPath(); c.arc(W / 2, H * .47, Math.max(0, u * Math.hypot(W, H) * .55), 0, 6.2832); c.lineWidth = 26 * (1 - u) + 1; c.strokeStyle = nxWlA("cy", .07 * (1 - u)); c.stroke(); c.lineWidth = 1; c.strokeStyle = nxWlA("cy", .3 * (1 - u)); c.stroke();
}
self.nxQkDbg = () => ({at: NXQK.at, block: NXQK.block, n: NXQK.n, got: NXQK.got, bad: NXQK.bad, want: nxQkWant(), ev: NXQK.ev.length});

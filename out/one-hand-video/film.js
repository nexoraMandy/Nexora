// ONE HAND: how the robot saw that a crowd was one wallet. Everything is a function of the time t (seconds); each dot is a real wallet of data.json.
const W = 1920, H = 1080, X = document.getElementById('c').getContext('2d', {alpha: false}), END = 25;
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, k) => a + (b - a) * k, io = k => k < .5 ? 4 * k ** 3 : 1 - (-2 * k + 2) ** 3 / 2, out = k => 1 - (1 - k) ** 4;
const seg = (t, a, d) => cl((t - a) / d), fade = (t, a, b, i = .7, o = .5) => out(seg(t, a, i)) * (1 - io(seg(t, b - o, o)));
const WHITE = [245, 245, 247], RED = [255, 69, 58], rgb = (c, a) => `rgba(${c[0] | 0},${c[1] | 0},${c[2] | 0},${a})`, tint = (a, b, k) => a.map((v, i) => mix(v, b[i], k));
let D, P = [], FED = 0;
const T = {rise: 0, crowd: 2.9, ask: 7.2, trace: 10.4, one: 15.2, hand: 18.1, out: 20.7, end: 22.6};
const rnd = a => { let h = 2166136261; for (const c of a) h = Math.imul(h ^ c.charCodeAt(0), 16777619); return () => ((h = Math.imul(h ^ h >>> 15, 2246822507) ^ Math.imul(h ^ h >>> 13, 3266489909)) >>> 0) / 4294967296; };
function setup() {
  // the crowd: an even scatter, never in the way of the words; then a disc around the hand
  const cols = 46, rows = 26, cells = []; for (let i = 0; i < cols * rows; i++) cells.push(i);
  const r0 = rnd('nexora'); for (let i = cells.length - 1; i > 0; i--) { const j = Math.floor(r0() * (i + 1)); [cells[i], cells[j]] = [cells[j], cells[i]]; }
  let k = 0, z = 0; const n = D.dots.filter(d => d[2]).length;
  P = D.dots.map(([a, at, fed], i) => { const r = rnd(a), c = cells[i % cells.length], x = (c % cols + .15 + .7 * r()) / cols * W, y = (Math.floor(c / cols) + .15 + .7 * r()) / rows * H; let tx, ty;
    if (fed) { const q = Math.sqrt((++k + 26) / (n + 26)), g = k * 2.399963; tx = W / 2 + Math.cos(g) * q * 760; ty = H / 2 + Math.sin(g) * q * 392; } else { const g = (++z) / (D.dots.length - n) * 6.283 + .2; tx = W / 2 + Math.cos(g) * 900; ty = H / 2 + Math.sin(g) * 505; }
    return {x, y, tx, ty, fed, o: i / D.dots.length, s: 1.9 + 1.5 * r(), p: r() * 6.283, v: .5 + r()}; });
  FED = n;
}
function say(s, y, size, a, {w = 600, c = WHITE, sp = -.028, up = 0, x = W / 2} = {}) { if (a <= .002) return; X.font = `${w} ${size}px Inter`; X.letterSpacing = `${size * sp}px`; X.textAlign = 'center'; X.textBaseline = 'middle'; X.fillStyle = rgb(c, a); X.fillText(s, x + size * sp / 2, y + up); }
const num = n => Math.round(n).toLocaleString('en-US'), rise = (t, a) => 26 * (1 - out(seg(t, a, .9)));
function frame(t) {
  X.fillStyle = '#000'; X.fillRect(0, 0, W, H);
  const come = seg(t, T.crowd, 2.4), go = seg(t, T.trace, 4.1), dim = io(seg(t, T.ask - .1, .8)) * (1 - io(seg(t, T.trace - .2, .7))), grip = io(seg(t, T.hand, 1.1)), away = io(seg(t, T.out - .75, .7));
  // what the words need: a quiet place in the middle
  const quiet = Math.max(fade(t, T.crowd, T.ask, .5, .4), dim, 0), hold = io(seg(t, T.one - .15, .8));
  if (t > T.crowd - .1 && away < 1) {
    X.lineCap = 'round'; let linked = 0;
    const CY = H / 2 - 58 * io(seg(t, T.trace, 2.4)) * (1 - grip), at = P.map(p => { const born = out(cl((come * 1.25 - p.o) / .25)), m = io(cl((go * 1.35 - p.o * .35 - (p.fed ? 0 : .1)) / .9)), l = p.fed ? io(cl((go * 1.5 - p.o * .5 - .45) / .5)) : 0; linked += l > .5;
      const br = 1 - .9 * m, x0 = p.x + Math.sin(t * .5 * p.v + p.p) * 7 * br, y0 = p.y + Math.cos(t * .43 * p.v + p.p) * 7 * br, sq = 1 - (p.fed ? .985 * grip : -.12 * grip);
      return {p, born, l, x: W / 2 + (mix(x0, p.tx, m) - W / 2) * sq, y: CY + (mix(y0, p.ty, m) - H / 2) * sq}; });
    for (const q of at) if (q.l > 0) { const e = q.l, a = (.16 + .1 * hold) * (1 - away) * (1 - .55 * grip); X.strokeStyle = rgb(tint(WHITE, RED, hold), a); X.lineWidth = 1; X.beginPath(); X.moveTo(q.x, q.y); X.lineTo(mix(q.x, W / 2, e), mix(q.y, CY, e)); X.stroke(); }
    for (const q of at) { const far = Math.hypot((q.x - W / 2) / 760, (q.y - H / 2) / 210), calm = mix(1, cl((far - .62) / .5), quiet); let a = q.born * calm * mix(.8, .3, dim) * (1 - away) * (q.p.fed ? 1 : mix(1, .75, hold));
      if (a < .004) continue; X.fillStyle = rgb(q.p.fed ? tint(WHITE, RED, Math.max(0, hold * q.l)) : WHITE, a); X.beginPath(); X.arc(q.x, q.y, q.p.s * (1 + .9 * (1 - q.born)), 0, 6.2832); X.fill(); }
    const hy = CY, hub = io(seg(t, T.trace + .9, .9)) * (1 - away); if (hub > 0) { const r = 9 + 7 * hold + 34 * grip, g = X.createRadialGradient(W / 2, hy, 0, W / 2, hy, r * 9); g.addColorStop(0, rgb(tint(WHITE, RED, hold), .34 * hub)); g.addColorStop(1, rgb(tint(WHITE, RED, hold), 0)); X.fillStyle = g; X.fillRect(W / 2 - r * 9, hy - r * 9, r * 18, r * 18); X.fillStyle = rgb(tint(WHITE, RED, hold), hub); X.beginPath(); X.arc(W / 2, hy, r * hub, 0, 6.2832); X.fill(); }
    // the count while the lines arrive, on a dark strip so it always reads
    const c = fade(t, T.trace + 2.0, T.hand - .1, .6, .5); if (c > 0) { const g = X.createLinearGradient(0, H - 300, 0, H); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(.55, `rgba(0,0,0,${.92 * c})`); g.addColorStop(1, `rgba(0,0,0,${c})`); X.fillStyle = g; X.fillRect(0, H - 300, W, 300); const k = 1 - io(seg(t, T.one - .2, .35)), k2 = out(seg(t, T.one + .25, .6)); say(`${num(linked)} of ${num(P.length)}`, H - 96, 62, c * k, {w: 600}); say('paid by the same wallet', H - 46, 26, c * k * .62, {w: 450, sp: -.01}); say('One wallet paid 1,064 of them.'.replace('1,064', num(FED)), H - 78, 62, c * k2, {w: 600, up: 14 * (1 - k2)}); }
  }
  // the words
  const a0 = fade(t, .25, T.crowd, .8, .5); say(`+${num(D.change_24h * out(seg(t, .3, 1.7)))}%`, 500, 210, a0, {w: 650, sp: -.05, up: rise(t, .25)}); say('A token was flying.', 660, 44, a0 * seg(t, .7, .6), {w: 500, c: [161, 161, 166], sp: -.015});
  const a1 = fade(t, T.crowd + .5, T.crowd + 2.55, .7, .4); say(`${num(P.length)} wallets in 10 hours.`, H / 2, 104, a1, {up: rise(t, T.crowd + .5)});
  const a2 = fade(t, T.crowd + 2.6, T.ask + .05, .6, .4); say('It looked like a crowd.', H / 2, 104, a2, {up: rise(t, T.crowd + 2.6)});
  const a3 = fade(t, T.ask + .15, T.trace + .1, .7, .4); say('So the robot asked one thing.', H / 2 - 104, 46, a3, {w: 500, c: [161, 161, 166], sp: -.015}); say('Who paid each wallet first?', H / 2 + 14, 104, a3 * out(seg(t, T.ask + .75, .7)), {up: rise(t, T.ask + .75)});
  const a5 = fade(t, T.hand + .55, T.out - .1, .6, .45); say('Not a crowd.', H / 2 - 330, 92, a5, {up: rise(t, T.hand + .55)}); say('One hand.', H / 2 + 330, 92, a5 * out(seg(t, T.hand + 1.15, .6)), {c: RED, up: rise(t, T.hand + 1.15)});
  const a6 = fade(t, T.out + .1, T.end + .05, .5, .4); say('Rejected.', H / 2 - 16, 150, a6, {w: 650, sp: -.04, up: rise(t, T.out + .1)}); say(`$${D.symbol} on ${D.network}  ·  ${D.token.slice(0, 6)}…${D.token.slice(-4)}`, H / 2 + 100, 30, a6 * .62, {w: 450, sp: 0});
  const a7 = fade(t, T.end + .1, END + 9, .8); say('NEXORA', H / 2 - 40, 112, a7, {w: 300, sp: .3, x: W / 2 + 16}); say('It reads the money, not the chart.', H / 2 + 62, 38, a7 * seg(t, T.end + .55, .6), {w: 500, c: [161, 161, 166], sp: -.012}); say('@nexora_Pons', H / 2 + 124, 28, a7 * seg(t, T.end + .8, .6) * .8, {w: 500, sp: 0});
  say('Read on the Ink blockchain, 28 Dec 2026, 09:26 UTC. Price: DEX Screener. An address is not a person. Not financial advice.', H - 52, 20, a7 * seg(t, T.end + .9, .6) * .45, {w: 400, sp: 0});
}
window.__frame = frame; window.__end = END;
fetch('data.json').then(r => r.json()).then(async d => { D = d; setup(); await Promise.all([300, 400, 450, 500, 600, 650].map(w => document.fonts.load(`${w} 40px Inter`))); window.__ready = 1; const t0 = performance.now(); if (location.hash === '#play') (function go() { frame((performance.now() - t0) / 1000 % (END + 1)); requestAnimationFrame(go); })(); });

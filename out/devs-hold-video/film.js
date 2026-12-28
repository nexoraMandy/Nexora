// "Who holds it?" (28/12/2026): two tokens whose launch wallets never sold and hold most of it. 120 BPM (a beat = 0.5 s); window.__frame(t) draws any instant from the time alone.
//   0 TWO TOKENS · 1 TWO DEVS · 1.5 ZERO SALES · 2 LOOKS SAFE? · 4 $HOP · 6 the map, 70.1% · 8 not a pool, not burned, not locked · then, in script time (film time less 2 s): 8 the transaction · 10 paper against pool · 12 $FCC REWARD · 13 at launch · 15 eleven hours later · 16 the split · 18 together · 20 NEVER SOLD is not NEVER WILL · 24 NEXORA · 27 end
const J = async f => (await fetch(f)).json(), D = await J('data.json'), VO = await J('voice.json'), W = 1920, H = 1080, c = document.getElementById('c').getContext('2d'), TAU = Math.PI * 2, B = .5;
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (a, b, x) => { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); }, out = x => 1 - Math.pow(1 - cl(x), 4), expo = x => x >= 1 ? 1 : 1 - Math.pow(2, -10 * cl(x)), mix = (a, b, k) => a + (b - a) * k;
const back = x => { x = cl(x) - 1; return 1 + 2.4 * x * x * x + 1.4 * x * x; }, rnd = i => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
await Promise.all(['300 200px BC', '400 60px BC', '600 60px BC', '700 200px BC', '800 200px BC', '400 30px PM'].map(f => document.fonts.load(f)));
const load = async (n, k) => Promise.all(Array.from({length: k}, async (_, i) => { const im = new Image(); im.src = `img/${n}_${String(i + 1).padStart(3, '0')}.webp`; await im.decode(); return im; }));
const N = await J('img/n.json'), [TH, FB, FU] = await Promise.all([load('th', N.th), load('fb', N.fb), load('fu', N.fu)]);
const GOLD = '#ffd6a6', INK = '#eef2ff', SOFT = '#aebcf0', GR = '#3ddc8a', BL = '#6f8cff', OK = '#5dffa8';
const HOP = D.tokens[0], FCC = D.tokens[1], sh = a => a.slice(0, 6) + '…' + a.slice(-4), AT_ = 'DEC 28, ' + D.read.slice(11, 16) + ' UTC';

// kicks: the music has one on every beat except inside the breaks (mix.py closes the filter there)
const quiet = t => t >= 2 && t < 4 || t >= 5.5 && t < 6 || t >= 15 && t < 16 || t >= 17.5 && t < 18 || t >= 25;
const kick = (t, d = 9) => quiet(t) ? 0 : Math.exp(-((t % B) * d));
const hit = (t, t0, d = .26) => t < t0 ? 0 : expo((t - t0) / d);

// ------------------------------------------------ words
function tx(s, x, y, px, o = {}) {
  const a = o.a ?? 1; if (a <= 0) return 0; c.save(); c.globalAlpha *= a; c.translate(x, y); if (o.k) c.scale(o.k, o.k); c.font = `${o.w || 700} ${px}px ${o.f || 'BC'}`; c.letterSpacing = (o.ls || 0) * px + 'px'; c.textAlign = o.al || 'left'; c.textBaseline = 'alphabetic';
  const sh = o.al === 'center' ? (o.ls || 0) * px / 2 : 0; if (o.glow) { c.shadowColor = o.glow; c.shadowBlur = o.gb || px * .35; } c.fillStyle = o.c || INK; c.fillText(s, sh, 0); const w = c.measureText(s).width; c.restore(); return w;
}
// a word that lands on the beat: bigger and white in the first frames
function slam(s, x, y, px, t, t0, o = {}) { if (t < t0) return; const k = hit(t, t0, .3), fl = Math.exp(-(t - t0) * 14); tx(s, x, y, px, {...o, k: 1 + .32 * (1 - k), a: (o.a ?? 1) * cl(.35 + (t - t0) * 12), c: o.c, glow: o.glow || 'rgba(79,109,255,.75)'}); if (fl > .03) tx(s, x, y, px, {...o, k: 1 + .32 * (1 - k), a: fl * .8 * (o.a ?? 1), c: '#fff', glow: '#fff'}); }
function rr(x, y, w, h, r) { c.beginPath(); c.roundRect(x, y, w, h, r); }
function panel(x, y, w, h, a = 1) {      // the site's glass panel: line of light on top, corners
  c.save(); c.globalAlpha *= a; const g = c.createLinearGradient(0, y, 0, y + h); g.addColorStop(0, 'rgba(20,30,96,.72)'); g.addColorStop(1, 'rgba(6,10,38,.82)'); rr(x, y, w, h, 6); c.shadowColor = 'rgba(0,2,20,.7)'; c.shadowBlur = 50; c.shadowOffsetY = 24; c.fillStyle = g; c.fill(); c.shadowColor = 'transparent'; c.strokeStyle = 'rgba(120,146,255,.42)'; c.lineWidth = 1.5; c.stroke();
  const l = c.createLinearGradient(x, 0, x + w, 0); l.addColorStop(0, 'rgba(255,214,166,0)'); l.addColorStop(.3, 'rgba(255,214,166,.9)'); l.addColorStop(1, 'rgba(120,146,255,0)'); c.fillStyle = l; c.fillRect(x + 6, y, w - 12, 2);
  c.strokeStyle = 'rgba(200,214,255,.95)'; c.lineWidth = 3; for (const [px, py, sx, sy] of [[x, y, 1, 1], [x + w, y + h, -1, -1]]) { c.beginPath(); c.moveTo(px, py + 20 * sy); c.lineTo(px, py); c.lineTo(px + 20 * sx, py); c.stroke(); } c.restore();
}
function tag(s, x, y, t, t0, col, o = {}) {      // a label of the site: outlined, with its colour
  if (t < t0) return 0; const k = hit(t, t0), px = o.px || 40; c.save(); c.font = `600 ${px}px BC`; c.letterSpacing = '.09em'.replace('em', '') * px + 'px'; const w = c.measureText(s).width + px * 1.3, h = px * 1.62; c.globalAlpha *= cl((t - t0) * 12); c.translate(o.ce ? x : x + w / 2, y + h / 2); c.scale(1 + .25 * (1 - k), 1 + .25 * (1 - k)); rr(-w / 2, -h / 2, w, h, 8); c.fillStyle = 'rgba(4,8,34,.86)'; c.fill(); c.strokeStyle = col; c.lineWidth = 2.5; c.shadowColor = col; c.shadowBlur = 18 + 30 * Math.exp(-(t - t0) * 6); c.stroke(); c.shadowBlur = 0; c.fillStyle = col; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(s, px * .045, px * .05); c.restore(); return w;
}

// ------------------------------------------------ spheres (the site's: light from the top left)
const LOOK = {gr: ['#e4fff0', '#34c67f', '#073f2b', '61,220,138'], bl: ['#eef2ff', '#4f6dff', '#0f1868', '79,109,255'], go: ['#fff6e6', '#f0b264', '#5a3110', '255,190,110'], tok: ['#fff0de', '#2b3160', '#0a0d22', '255,206,150']}, SP = new Map();
function sprite(kind, r) {
  const q = Math.max(4, Math.ceil(r / 8) * 8), id = kind + q; if (SP.has(id)) return SP.get(id);
  const L = LOOK[kind], pad = Math.ceil(q * .7) + 6, s = (q + pad) * 2, e = new OffscreenCanvas(s, s), g = e.getContext('2d'), m = s / 2;
  let a = g.createRadialGradient(m, m, q * .8, m, m, q + pad); a.addColorStop(0, `rgba(${L[3]},.5)`); a.addColorStop(.35, `rgba(${L[3]},.16)`); a.addColorStop(1, `rgba(${L[3]},0)`); g.fillStyle = a; g.fillRect(0, 0, s, s);
  a = g.createRadialGradient(m - q * .34, m - q * .4, q * .04, m, m, q); a.addColorStop(0, L[0]); a.addColorStop(kind === 'tok' ? .32 : .46, L[1]); a.addColorStop(1, L[2]); g.beginPath(); g.arc(m, m, q, 0, TAU); g.fillStyle = a; g.fill();
  g.save(); g.clip(); a = g.createRadialGradient(m + q * .3, m + q * .55, q * .1, m + q * .3, m + q * .55, q * .9); a.addColorStop(0, `rgba(${L[3]},.42)`); a.addColorStop(1, `rgba(${L[3]},0)`); g.globalCompositeOperation = 'screen'; g.fillStyle = a; g.fillRect(0, 0, s, s);      // light that comes back from below
  g.globalCompositeOperation = 'source-over'; g.translate(m - q * .3, m - q * .55); g.rotate(-.5); a = g.createRadialGradient(0, 0, 0, 0, 0, q * .5); a.addColorStop(0, 'rgba(255,255,255,.75)'); a.addColorStop(1, 'rgba(255,255,255,0)'); g.scale(1, .5); g.fillStyle = a; g.beginPath(); g.arc(0, 0, q * .5, 0, TAU); g.fill(); g.restore();
  g.lineWidth = Math.max(1, q * .012); g.strokeStyle = 'rgba(255,255,255,.4)'; g.beginPath(); g.arc(m, m, q - g.lineWidth / 2, 0, TAU); g.stroke(); const o = {e, q, m}; SP.set(id, o); return o;
}
function ball(kind, x, y, r, a = 1) { if (r < .5 || a <= 0) return; const s = sprite(kind, r), k = r / s.q; c.save(); c.globalAlpha *= a; c.drawImage(s.e, x - s.m * k, y - s.m * k, s.m * 2 * k, s.m * 2 * k); c.restore(); }
function ring(x, y, r, col, w = 3, a = 1, dash) { if (r <= 0 || a <= 0) return; c.save(); c.globalAlpha *= a; c.beginPath(); c.arc(x, y, r, 0, TAU); if (dash) c.setLineDash(dash); c.strokeStyle = col; c.lineWidth = w; c.stroke(); c.restore(); }
function token(sym, two, x, y, r, t, a = 1) {      // a token of the site: dark sphere, gold ring, its symbol
  ball('tok', x, y, r, a); ring(x, y, r + 7, GOLD, 5, a); ring(x, y, r + 20 + 5 * kick(t), 'rgba(255,214,166,.35)', 2, a); c.save(); c.globalAlpha *= a; c.setLineDash([r * .5, r * .9]); c.lineDashOffset = -G * r * .7; c.strokeStyle = 'rgba(143,163,255,.8)'; c.lineWidth = 3; c.beginPath(); c.arc(x, y, r + 34, 0, TAU); c.stroke(); c.restore();
  if (two) { tx(sym, x, y - r * .02, r * .46, {al: 'center', w: 700, ls: .01, a, glow: 'rgba(0,0,20,.9)'}); tx(two, x, y + r * .36, r * .36, {al: 'center', w: 600, ls: .06, c: GOLD, a, glow: 'rgba(0,0,20,.9)'}); } else tx(sym, x, y + r * .19, r * .62, {al: 'center', w: 700, ls: .01, a, glow: 'rgba(0,0,20,.9)'});
}

// ------------------------------------------------ the maps: one bubble per real holder, area = what it holds now; the same scale for the two tokens
const KP = 36, rad = p => Math.max(4.5, KP * Math.sqrt(p));
function layout(hold, fixed, box) {
  const P = hold.map(([a, p], i) => { const an = i * 2.39996 + 1, d = 420 + 90 * rnd(i); return {a, p, r: rad(p), far: fixed[0].r + 34 + rad(p) + 200 * rnd(i + 31) * (p > 2 ? .3 : 1), x: fixed[0].x + Math.cos(an) * d * 1.1, y: fixed[0].y + Math.sin(an) * d * .8}; });
  for (let n = 0; n < 900; n++) {
    for (const q of P) { const dx = q.x - fixed[0].x, dy = q.y - fixed[0].y, l = Math.hypot(dx, dy) || 1, k = (q.far - l) / l * .03; q.x += dx * k; q.y += dy * k; }
    for (let i = 0; i < P.length; i++) { const p = P[i]; for (let j = i + 1; j < P.length; j++) { const q = P[j], dx = q.x - p.x, dy = q.y - p.y, d = Math.hypot(dx, dy) || 1, m = p.r + q.r + 16 - d; if (m > 0) { const k = m / d / 2; p.x -= dx * k; p.y -= dy * k; q.x += dx * k; q.y += dy * k; } }
      for (const f of fixed) { const dx = p.x - f.x, dy = p.y - f.y, d = Math.hypot(dx, dy) || 1, m = p.r + f.r + 26 - d; if (m > 0) { p.x += dx / d * m; p.y += dy / d * m; } } p.x = cl(p.x, box[0] + p.r, box[2] - p.r); p.y = cl(p.y, box[1] + p.r, box[3] - p.r); }
  }
  return P;
}
const pool = z => z.contracts[0][1], BOX = [70, 150, 1130, 1010];
const M1 = {d: {x: 520, y: 560, r: rad(HOP.dev_pct)}, p: {x: 985, y: 800, r: rad(pool(HOP))}}; M1.P = layout(HOP.hold.filter(h => !HOP.dev.includes(h[0])), [M1.d, M1.p], BOX);
const own = i => FCC.hold.find(h => h[0] === FCC.dev[i])[1], AT = FCC.moves[0][4], SENT = FCC.moves.find(m => m[3] === FCC.dev[1])[4];
const M2 = {s: {x: 560, y: 430, r: rad(AT)}, d: {x: 335, y: 365, r: rad(own(0))}, e: {x: 775, y: 335, r: rad(own(1))}, p: {x: 885, y: 802, r: rad(pool(FCC))}}; M2.P = layout(FCC.hold.filter(h => !FCC.dev.includes(h[0])), [{x: 555, y: 420, r: 200}, M2.p, ...[0, .25, .5, .75, 1].map(k => ({x: mix(M2.d.x, M2.e.x, k), y: mix(M2.d.y, M2.e.y, k), r: M2.d.r + 34})), ...[0, .33, .66, 1].map(k => ({x: mix(M2.d.x + 30, M2.e.x - 30, k), y: 190, r: 170}))], BOX);
let G = 0, TAGS = 0;      // G: the film's own clock (what floats and spins never jumps) · TAGS: the two seconds at 8 s
const sway = i => [Math.sin(G * (.7 + rnd(i) * .6) + i * 1.7) * 4, Math.cos(G * (.6 + rnd(i + 50) * .6) + i * 2.3) * 4];
function crowd(P, kind, t, t0, from) {
  P.forEach((p, i) => { const st = t0 + (i % 16) * .028; if (t < st) return; const k = back((t - st) / .5), [sx, sy] = sway(i, t), x = mix(from.x, p.x, Math.min(1, out((t - st) / .5))) + sx, y = mix(from.y, p.y, Math.min(1, out((t - st) / .5))) + sy; ball(kind, x, y, p.r * k * (1 + .07 * kick(t, 11)), cl((t - st) * 8)); });
}
function poolBall(p, t, t0, pct) { if (t < t0) return; const k = back((t - t0) / .5), a = cl((t - t0) * 6); c.save(); c.globalAlpha *= a; c.beginPath(); c.arc(p.x, p.y, p.r * k, 0, TAU); c.fillStyle = 'rgba(30,44,120,.3)'; c.fill(); c.restore(); ring(p.x, p.y, p.r * k, 'rgba(174,188,240,.75)', 2.5, a, [12, 10]); tx('POOL', p.x, p.y - 2, 40, {al: 'center', w: 400, ls: .16, c: SOFT, a}); tx(pct.toFixed(1) + '%', p.x, p.y + 46, 46, {al: 'center', w: 600, c: INK, a}); }
function dev(x, y, r, t, label, sub, a = 1) {
  const b = 1 + .022 * kick(t); ball('go', x, y, r * b, a); ring(x, y, r * b + 8, '#fff1dc', 4, a); ring(x, y, r * b + 24 + 16 * kick(t, 7), 'rgba(255,214,166,.5)', 2, a * (.4 + .6 * kick(t, 5)));
  if (label) { tx(label, x, y + r * .02, Math.min(r * .5, 130), {al: 'center', w: 700, ls: .08, c: '#2a1504', a}); tx(sub, x, y + r * .02 + Math.min(r * .24, 52), Math.min(r * .16, 38), {al: 'center', f: 'PM', w: 400, c: '#3d210a', a}); }
}

// ------------------------------------------------ the stage of the site: navy, a spotlight, rings on the floor
const DUST = Array.from({length: 90}, (_, i) => [rnd(i) * W, rnd(i + 200) * H, .6 + rnd(i + 400) * 1.8, rnd(i + 600)]);
function stage(t, cx, tint, hz = 850) {
  let g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#020416'); g.addColorStop(.55, '#070d38'); g.addColorStop(hz / H - .002, '#0c1450'); g.addColorStop(hz / H, '#050930'); g.addColorStop(1, '#02041a'); c.fillStyle = g; c.fillRect(0, 0, W, H);
  g = c.createRadialGradient(cx, 520, 0, cx, 520, 1000); g.addColorStop(0, `rgba(${tint},${.3 + .1 * kick(t, 6)})`); g.addColorStop(1, `rgba(${tint},0)`); c.fillStyle = g; c.fillRect(0, 0, W, H);
  c.save(); c.globalCompositeOperation = 'screen'; g = c.createLinearGradient(0, 0, 0, hz + 60); g.addColorStop(0, 'rgba(190,205,255,.26)'); g.addColorStop(1, 'rgba(120,150,255,.03)'); c.fillStyle = g; c.filter = 'blur(14px)'; c.beginPath(); c.moveTo(cx - 60, -20); c.lineTo(cx + 60, -20); c.lineTo(cx + 560, hz + 40); c.lineTo(cx - 560, hz + 40); c.fill(); c.filter = 'none'; c.restore();
  c.save(); c.beginPath(); c.rect(0, hz, W, H - hz); c.clip(); c.strokeStyle = 'rgba(90,118,255,.16)'; c.lineWidth = 1.2; for (let i = -14; i <= 14; i++) { c.beginPath(); c.moveTo(cx + i * 60, hz); c.lineTo(cx + i * 420, H); c.stroke(); } for (let i = 0; i < 8; i++) { const y = hz + (H - hz) * Math.pow((i + (t * .5) % 1) / 8, 2); c.beginPath(); c.moveTo(0, y); c.lineTo(W, y); c.stroke(); } c.restore();
  for (let i = 0; i < 3; i++) { c.save(); c.translate(cx, hz + 74); c.scale(1, .16); const r = 330 + i * 150 + ((t % 2) / 2) * 60; ring(0, 0, r, `rgba(${tint},.7)`, 5, .55 - i * .14); c.restore(); }
  { const k = (t % B) / B; if (!quiet(t)) { c.save(); c.translate(cx, hz + 74); c.scale(1, .16); ring(0, 0, 300 + 760 * out(k), GOLD, 7, .5 * (1 - k)); c.restore(); } }
  for (const [x, y, r, f] of DUST) { c.globalAlpha = .25 + .45 * f * (.6 + .4 * Math.sin(G * 2 + f * 20)); c.fillStyle = '#b9c8ff'; c.beginPath(); c.arc((x + G * 9 * f) % W, (y - G * 14 * (f + .2) + H * 9) % H, r, 0, TAU); c.fill(); } c.globalAlpha = 1; vignette();
}
function hud(t, right) { tx('NEXORA', 70, 92, 50, {w: 300, ls: .3}); c.fillStyle = GOLD; c.fillRect(72, 108, 70, 2); if (right) tx(right, W - 70, 88, 30, {f: 'PM', w: 400, al: 'right', c: SOFT, ls: .04}); }
function vignette() { const g = c.createRadialGradient(W / 2, H / 2, 560, W / 2, H / 2, 1180); g.addColorStop(0, 'rgba(1,2,14,0)'); g.addColorStop(1, 'rgba(1,2,14,.62)'); c.fillStyle = g; c.fillRect(0, 0, W, H); }

// ------------------------------------------------ Mandy on the site: a round picture whose ring moves with her voice, and her words
function mandy(F, x, y, r, t, t0, dur, words, env) {
  const on = t - t0; if (on < -.3 || on > dur + .35) return; const a = cl((on + .3) * 6) * cl((dur + .35 - on) * 6), k = back((on + .3) / .4), v = env[Math.floor(on * 60)] || 0, im = F[cl(Math.floor((on + .3) * 30), 0, F.length - 1)];
  c.save(); c.globalAlpha = a; c.translate(x, y); c.scale(k, k); let g = c.createRadialGradient(0, -r * .3, 0, 0, 0, r); g.addColorStop(0, '#2a45c8'); g.addColorStop(1, '#070c36'); c.beginPath(); c.arc(0, 0, r, 0, TAU); c.fillStyle = g; c.shadowColor = 'rgba(79,109,255,.9)'; c.shadowBlur = 50; c.fill(); c.shadowBlur = 0; c.save(); c.clip(); const w = r * 3.5; c.drawImage(im, -w / 2, -r * .98, w, w * im.height / im.width); c.restore();
  ring(0, 0, r + 5, GOLD, 5); for (const [d, q] of [[16, .9], [34, .5], [54, .25]]) ring(0, 0, r + 5 + d * (.35 + v), 'rgba(143,163,255,1)', 3, q * (.25 + v)); c.restore();
  const full = words.join(' '), px = 66; c.save(); c.globalAlpha = a; c.font = `600 ${px}px BC`; c.letterSpacing = px * .015 + 'px'; const tw = c.measureText(full).width, bx = x + r + 58, bh = 128, by = y - bh / 2, wd = (tw + 84) * out((on + .3) / .35); c.restore(); panel(bx, by, wd, bh, a); if (on < -.2) return;
  c.save(); rr(bx, by, wd, bh, 6); c.clip(); c.font = `600 ${px}px BC`; c.letterSpacing = px * .015 + 'px'; let px0 = bx + 42; words.forEach((s, i) => { const l = sm(0, .1, on - dur * .94 * i / words.length); const w = c.measureText(s + ' ').width; tx(s, px0, y + 23, px, {w: 600, ls: .015, c: l > .5 ? '#fff' : 'rgba(174,188,240,.5)', a, glow: l > .5 ? 'rgba(120,146,255,.8)' : 0, gb: 18}); px0 += w; }); c.restore();
}

const money = v => 'US$ ' + (v >= 1000 ? Math.round(v / 1000) + 'K' : Math.round(v)), RX = 1190;
// ------------------------------------------------ scenes
const S = [
  [0, 4, t => {
    stage(t, 960, '79,109,255'); hud(t); const u = sm(1.94, 2.2, t), y = mix(400, 262, u), r = mix(190, 118, u), gap = mix(330, 640, u);
    for (const [s, sym, two, kd] of [[-1, '$HOP', '', 'go'], [1, '$FCC', 'REWARD', 'go']]) {
      const k = 1 + .5 * (1 - hit(t + .1, 0, .34)), X = 960 + s * gap, Y = y + Math.sin(t * 2.2 + s) * 5; token(sym, two, X, Y, r * k * (1 + .02 * kick(t)), t);
      if (t >= 1) { const q = back((t - 1) / .32), an = s < 0 ? 2.45 : .69, x2 = X + Math.cos(an) * (r + 34), y2 = Y + Math.sin(an) * (r + 34), R = r * .42 * q; ball(kd, x2, y2, R); ring(x2, y2, R + 4, '#fff1dc', 3); tx('DEV', x2, y2 + R * .22, R * .62, {al: 'center', w: 700, ls: .06, c: '#2a1504'}); }
      if (t >= 1.5) { const q = back((t - 1.5) / .3), x3 = X + s * -1 * (r + 4), y3 = Y - r * .7; c.save(); c.translate(x3, y3); c.scale(q, q); c.beginPath(); c.arc(0, 0, r * .24, 0, TAU); c.fillStyle = '#0a3a24'; c.fill(); c.strokeStyle = OK; c.lineWidth = 5; c.shadowColor = OK; c.shadowBlur = 24; c.stroke(); c.beginPath(); c.moveTo(-r * .1, 0); c.lineTo(-r * .02, r * .085); c.lineTo(r * .12, -r * .08); c.lineWidth = 9; c.lineCap = 'round'; c.lineJoin = 'round'; c.stroke(); c.restore(); }
    }
    if (t < 1) slam('TWO TOKENS', 960, 905, 230, t + .06, 0, {al: 'center', w: 800, ls: .02}); else if (t < 1.5) slam('TWO DEVS', 960, 905, 230, t, 1, {al: 'center', w: 800, ls: .02, c: GOLD, glow: 'rgba(255,170,80,.7)'}); else if (t < 2) slam('ZERO SALES', 960, 905, 230, t, 1.5, {al: 'center', w: 800, ls: .02, c: OK, glow: 'rgba(60,220,140,.7)'});
    else { slam('LOOKS SAFE?', 960, 628, 250, t, 2, {al: 'center', w: 800, ls: .02}); mandy(TH, 520, 855, 140, t, 2.5, 1.5, ['Let', 'me', 'check', 'this', "dev's", 'wallet.'], VO.check); }
  }],
  [4, 12, t => {
    const mp = t >= 6; stage(t, mp ? mix(960, 620, out((t - 6) / .6)) : 960, '52,198,127'); hud(t, 'ROBINHOOD · ' + sh(HOP.token) + ' · ' + AT_);
    if (!mp) { const k = 1 + .6 * (1 - hit(t, 4, .34)), sh2 = t > 5.75 ? Math.sin(t * 90) * 5 * (t - 5.75) * 4 : 0; token('$HOP', '', 960 + sh2, 400, 205 * k * (1 + .02 * kick(t)) * (1 - .12 * sm(5.75, 6, t)), t);
      slam(money(HOP.fdv), 640, 430, 138, t, 4.5, {al: 'right', w: 700}); if (t >= 4.5) tx('TOKEN VALUE', 640, 490, 42, {al: 'right', w: 400, ls: .16, c: SOFT, a: cl((t - 4.5) * 8)}); slam(String(HOP.holders), 1280, 430, 138, t, 4.75, {w: 700}); if (t >= 4.75) tx('HOLDERS', 1280, 490, 42, {w: 400, ls: .16, c: SOFT, a: cl((t - 4.75) * 8)});
      mandy(FB, 610, 832, 150, t, 5, 1.0, ['The', 'dev', 'never', 'sold.'], VO.sold); return; }
    const d = M1.d, from = d, g = back((t - 6) / .7), cnt = cl((t - 6) / 1), num = HOP.dev_pct * (t >= 7 ? 1 : 1 - Math.pow(1 - cnt, 2.2));
    crowd(M1.P, 'gr', t, 6.02, from); poolBall(M1.p, t, 6.25, pool(HOP)); dev(d.x, d.y, d.r * mix(.35, 1, Math.min(g, 1.06)), t, 'DEV', sh(HOP.dev[0]));
    if (t < 8) { slam('ONE WALLET HOLDS', RX, 372, 78, t, 6, {w: 600, ls: .035}); const z = t >= 7 ? 1 + .14 * (1 - hit(t, 7)) : 1; tx(num.toFixed(1) + '%', RX - 8, 632, 288, {w: 800, c: GOLD, glow: 'rgba(255,160,70,.75)', k: z, a: cl((t - 6) * 8)}); slam('OF ALL $HOP', RX, 732, 78, t, 7, {w: 600, ls: .035}); tag('✓ NEVER SOLD', RX, 786, t, 7.5, OK, {px: 46}); }
    else if (TAGS) { const q = ((t - 8) % .5) / .5, k = Math.min(3, Math.floor((t - 8) / .5)); ring(d.x, d.y, d.r + 14 + 90 * out(q), '#fff1dc', 6, .8 * (1 - q));      // every question goes around the wallet once
      ['NOT A POOL', 'NOT BURNED', 'NOT LOCKED'].forEach((w, i) => { const t0 = 8 + i * .5, y = 330 + i * 138; if (t < t0) return; const z = back((t - t0) / .3); c.save(); c.translate(RX + 42, y - 36); c.scale(z, z); c.lineCap = 'round'; c.lineWidth = 11; c.strokeStyle = '#ff6b7a'; c.shadowColor = 'rgba(255,77,94,.9)'; c.shadowBlur = 24; c.beginPath(); c.moveTo(-24, -24); c.lineTo(24, 24); c.moveTo(24, -24); c.lineTo(-24, 24); c.stroke(); c.restore(); slam(w, RX + 108, y, 116, t, t0, {w: 700, ls: .01, a: k > i ? .72 : 1}); });
      if (t >= 9.5) { slam('A PLAIN WALLET', RX, 780, 107, t, 9.5, {w: 800, ls: 0, c: GOLD, glow: 'rgba(255,160,70,.75)'}); } }
    else if (t < 10) { const u = t - 8; slam('SAME TRANSACTION', RX, 330, 86, t, 8, {w: 700, ls: .012}); tx('that created the token', RX, 392, 50, {w: 400, ls: .02, c: SOFT, a: cl((u - .1) * 8)}); panel(RX, 440, 620, 390, cl(u * 6)); const rows = [['DEC 23', '20:01:51 UTC', INK], ['PAID', '3.96 ETH', INK], ['GOT', '70.1%', GOLD]]; rows.forEach(([a, b, q], i) => { const t0 = 8.5 + i * .5, y = 548 + i * 118; if (t < t0) return; const k = out((t - t0) / .25); tx(a, RX + 42 - 30 * (1 - k), y, 42, {w: 400, ls: .14, c: SOFT, a: k}); slam(b, RX + 580, y + 8, i ? 92 : 72, t, t0, {al: 'right', w: 700, c: q}); if (i < 2) { c.fillStyle = 'rgba(120,146,255,.25)'; c.fillRect(RX + 40, y + 40, 540 * k, 1.5); } }); }
    else { const u = t - 10, wd = 620; slam('ON PAPER', RX, 330, 60, t, 10, {w: 600, ls: .06, c: SOFT}); const a = out(u / .4), v1 = HOP.dev_usd, v2 = HOP.pool_usd; c.save(); let gg = c.createLinearGradient(RX, 0, RX + wd, 0); gg.addColorStop(0, '#a8672a'); gg.addColorStop(1, '#ffd6a6'); c.fillStyle = gg; c.shadowColor = 'rgba(255,170,80,.6)'; c.shadowBlur = 30; rr(RX, 356, wd * a, 104, 6); c.fill(); c.restore(); tx(money(v1), RX + 28, 440, 92, {w: 800, c: '#2a1504', a: cl(u * 8)});
      if (t >= 10.5) { slam('MONEY IN THE POOL', RX, 560, 60, t, 10.5, {w: 600, ls: .06, c: SOFT}); const b = out((t - 10.5) / .4), w2 = wd * v2 / v1; c.save(); gg = c.createLinearGradient(RX, 0, RX + w2, 0); gg.addColorStop(0, '#0b5b3b'); gg.addColorStop(1, '#5dffa8'); c.fillStyle = gg; c.shadowColor = 'rgba(60,220,140,.6)'; c.shadowBlur = 30; rr(RX, 586, w2 * b, 104, 6); c.fill(); c.restore(); tx(money(v2), RX + w2 + 26, 670, 92, {w: 800, c: OK, a: cl((t - 10.5) * 8)}); }
      slam("THE POOL CAN'T", RX, 806, 96, t, 11, {w: 800, ls: .01}); slam('PAY THAT.', RX, 902, 96, t, 11.25, {w: 800, ls: .01}); }
  }],
  [12, 20, t => {
    stage(t, t < 13 ? 960 : mix(960, 620, out((t - 13) / .6)), '79,109,255'); hud(t, 'BASE · ' + sh(FCC.token) + ' · ' + AT_);
    if (t < 13) { const k = 1 + .6 * (1 - hit(t, 12, .34)); token('$FCC', 'REWARD', 960, 470, 235 * k * (1 + .02 * kick(t)), t); slam(money(FCC.fdv), 590, 500, 138, t, 12.25, {al: 'right', w: 700}); if (t >= 12.25) tx('TOKEN VALUE', 590, 560, 42, {al: 'right', w: 400, ls: .16, c: SOFT}); slam(String(FCC.holders), 1330, 500, 138, t, 12.5, {w: 700}); if (t >= 12.5) tx('HOLDERS', 1330, 560, 42, {w: 400, ls: .16, c: SOFT}); tag('✓ THIS DEV NEVER SOLD EITHER', 960, 832, t, 12.5, OK, {px: 52, ce: 1}); return; }
    const sp = t < 16 ? 0 : Math.min(1.03, back((t - 16) / .6)), fly = t < 16 ? 0 : out((t - 16) / .75), s = M2.s, x1 = mix(s.x, M2.d.x, fly), y1 = mix(s.y, M2.d.y, fly), x2 = mix(s.x, M2.e.x, fly), y2 = mix(s.y, M2.e.y, fly);
    if (t >= 18) { crowd(M2.P, 'bl', t, 18.02, {x: 555, y: 350}); poolBall(M2.p, t, 18.2, pool(FCC)); }
    if (t >= 16) { c.save(); c.strokeStyle = GOLD; c.lineWidth = 5; c.shadowColor = 'rgba(255,170,80,.9)'; c.shadowBlur = 22; c.beginPath(); c.moveTo(x1, y1); c.lineTo(x2, y2); c.stroke(); for (let i = 0; i < 5; i++) { const q = (t * 1.0 + i / 5) % 1; c.beginPath(); c.arc(mix(x1, x2, q), mix(y1, y2, q), 7, 0, TAU); c.fillStyle = '#fff6e6'; c.fill(); } c.restore();
      if (t >= 18) { const q = out((t - 18) / .4), cx = (x1 + x2) / 2, cy = (y1 + y2) / 2, rx = (x2 - x1) / 2 + M2.d.r + 44; c.save(); c.translate(cx, cy); c.rotate(Math.atan2(y2 - y1, x2 - x1)); c.beginPath(); c.roundRect(-rx * q, -(M2.d.r + 40) * q, 2 * rx * q, 2 * (M2.d.r + 40) * q, (M2.d.r + 40) * q); c.strokeStyle = GOLD; c.lineWidth = 4; c.setLineDash([22, 14]); c.lineDashOffset = -t * 40; c.shadowColor = 'rgba(255,170,80,.8)'; c.shadowBlur = 26; c.stroke(); c.fillStyle = 'rgba(255,190,110,.07)'; c.fill(); c.restore(); }
      dev(x2, y2, M2.e.r * mix(.55, 1, Math.min(1, sp)), t, '', '', 1); tx('WALLET 2', x2, y2 + 6, 46, {al: 'center', w: 700, ls: .04, c: '#2a1504', a: cl((t - 16.2) * 6)}); tx(sh(FCC.dev[1]), x2, y2 + 42, 24, {al: 'center', f: 'PM', c: '#3d210a', w: 400, a: cl((t - 16.2) * 6)}); }
    const R1 = t < 16 ? M2.s.r * (t < 14 ? mix(.3, 1, Math.min(1.05, back((t - 13) / .6))) : 1) : mix(M2.s.r, M2.d.r, fly); dev(x1, y1, R1, t, 'DEV', sh(FCC.dev[0]));
    if (t < 15) { slam('AT LAUNCH, THE DEV GETS', RX, 372, 64, t, 13, {w: 600, ls: .02}); const k = cl((t - 13) / 1), n = AT * (t >= 14 ? 1 : 1 - Math.pow(1 - k, 2.2)); tx(n.toFixed(1) + '%', RX - 8, 632, 288, {w: 800, c: GOLD, glow: 'rgba(255,160,70,.75)', k: t >= 14 ? 1 + .14 * (1 - hit(t, 14)) : 1, a: cl((t - 13) * 8)}); slam('DEC 24 · 04:46 UTC', RX, 722, 60, t, 14, {w: 400, ls: .05, c: SOFT}); }
    else if (t < 16) { const k = cl((t - 15) / .9), m = Math.round(mix(286, 964, k * k * (3 - 2 * k))), z = String(Math.floor(m / 60)).padStart(2, '0') + ':' + String(m % 60).padStart(2, '0'); slam('11 HOURS LATER', RX, 372, 84, t, 15, {w: 700, ls: .02}); tx(z, RX - 6, 632, 290, {w: 300, ls: .01, c: INK, glow: 'rgba(120,146,255,.8)'}); }
    else if (t < 18) { slam('ALMOST HALF', RX, 372, 124, t, 16, {w: 800, ls: .005}); slam('MOVES', RX, 506, 124, t, 16.5, {w: 800, ls: .005}); slam('TO A SECOND WALLET', RX, 612, 76, t, 17, {w: 600, ls: .01, c: GOLD, glow: 'rgba(255,160,70,.6)'}); }
    else { slam('TOGETHER, THEY HOLD', RX, 372, 72, t, 18, {w: 600, ls: .015}); tx(FCC.dev_pct.toFixed(1) + '%', RX - 8, 632, 288, {w: 800, c: GOLD, glow: 'rgba(255,160,70,.75)', k: 1 + .3 * (1 - hit(t, 18)), a: cl(.3 + (t - 18) * 10)}); slam('OF THE TOKEN', RX, 732, 72, t, 18.5, {w: 600, ls: .035}); tag('✓ NONE SOLD. YET.', RX, 786, t, 19, OK, {px: 46}); }
  }],
  [20, 24, t => {
    stage(t, 960, '79,109,255'); hud(t); c.save(); c.globalAlpha = .5; c.translate(1214, 232); c.scale(.55, .55); M1.P.forEach((p, i) => { const [x, y] = sway(i, t); ball('gr', p.x + x, p.y + y, p.r); }); c.restore();
    slam('NEVER SOLD', 110, 372, 236, t, 20, {w: 800, ls: .005}); slam('IS NOT', 110, 512, 120, t, 20.5, {w: 300, ls: .1, c: SOFT}); slam('NEVER WILL.', 110, 736, 236, t, 21, {w: 800, ls: .005, c: GOLD, glow: 'rgba(255,160,70,.7)'});
    if (t >= 22) { const k = out((t - 22) / .4); c.fillStyle = GOLD; c.fillRect(112, 790, 900 * k, 4); slam('ASK WHO HOLDS IT.', 110, 910, 106, t, 22, {w: 600, ls: .025}); }
    const im = FU[cl(Math.floor((t - 20) * 30), 0, FU.length - 1)], e = out((t - 20) / .5), h = 1000, w = h * im.width / im.height; c.save(); c.translate(1500 + 70 * (1 - e), 66); c.globalAlpha = cl((t - 20) * 7); c.save(); c.translate(0, 926); c.scale(1, .13); const g = c.createRadialGradient(0, 0, 0, 0, 0, 300); g.addColorStop(0, 'rgba(0,1,14,.85)'); g.addColorStop(1, 'rgba(0,1,14,0)'); c.fillStyle = g; c.beginPath(); c.arc(0, 0, 300, 0, TAU); c.fill(); c.restore(); c.shadowColor = 'rgba(90,120,255,.75)'; c.shadowBlur = 34; c.drawImage(im, -w / 2, -10, w, h); c.restore();
  }],
  [24, 27.01, t => {
    stage(t, 960, '79,109,255'); const k = out((t - 24) / .5); c.save(); c.globalAlpha = .5; [[M1.P, 'gr', -430], [M2.P, 'bl', 1190]].forEach(([P, kd, dx], z) => P.forEach((p, i) => { const [x, y] = sway(i, t), X = p.x + dx; if (Math.abs(X - 960) < 660 && p.y > 260 && p.y < 720 || p.y + p.r > 890) return; ball(kd, p.x + dx + x * 2, p.y + y * 2, p.r * .8 * back((t - 24 - (i % 8) * .02) / .5)); })); c.restore();
    slam('NEXORA', 960, 520, 250, t, 24, {al: 'center', w: 300, ls: .26}); c.fillStyle = GOLD; c.fillRect(960 - 330 * k, 566, 660 * k, 3); slam('@nexora_Pons', 960, 672, 76, t, 24.5, {al: 'center', w: 600, ls: .05, c: GOLD}); if (t >= 25) tx('Read on the blockchain · Dec 28, 2026, ' + D.read.slice(11, 16) + ' UTC · Not a recommendation', 960, 960, 34, {al: 'center', f: 'PM', w: 400, c: '#c3cffa', a: cl((t - 25) * 3)});
  }]
];
window.__frame = T => {
  const t = T < 10 ? T : T - 2; G = T; TAGS = T >= 8 && T < 10;
  c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.clearRect(0, 0, W, H); const s = S.find(s => t >= s[0] && t < s[1]) || S.at(-1), a = t - s[0], b = s[1] - t;
  // the cut lands on the beat: the scene that leaves comes at us in its last instant, the new one settles
  const z = 1 + (s[0] ? .1 * (1 - out(a / .35)) : 0) + (s[1] < 27 ? .22 * Math.pow(cl(1 - b / .12), 2) : 0) + .006 * kick(t, 8), dr = [6, 18].reduce((v, q) => v + (t >= q ? Math.exp(-(t - q) * 9) * 16 : 0), 0);
  c.save(); c.translate(W / 2 + Math.sin(t * 95) * dr, H / 2 + Math.cos(t * 83) * dr); c.scale(z, z); c.translate(-W / 2, -H / 2); s[2](t); c.restore();
  let f = 0; for (const [q, v] of [[2, .35], [4, .8], [6, .95], [7, .3], [8, .3], [10, .3], [12, .8], [13, .3], [16, .45], [18, .95], [20, .8], [21, .25], [24, .85]]) if (t >= q) f += v * Math.exp(-(t - q) * 13); if (f > .01) { const g = c.createRadialGradient(960, 540, 0, 960, 540, 1200); g.addColorStop(0, `rgba(225,233,255,${cl(f)})`); g.addColorStop(1, `rgba(79,109,255,${cl(f) * .35})`); c.globalCompositeOperation = 'screen'; c.fillStyle = g; c.fillRect(0, 0, W, H); c.globalCompositeOperation = 'source-over'; }
  if (t > 26.5) { c.fillStyle = `rgba(2,4,22,${sm(26.5, 27, t)})`; c.fillRect(0, 0, W, H); }
};
window.__ready = 1;

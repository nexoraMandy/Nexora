// The kit of the two films (28/12/2026): the identity of the site (navy stage, spotlight, glass spheres, gold line, Barlow Condensed), kinetic type, a camera that flies through things, real motion blur.
// Everything is drawn from the time alone: __frame(t) paints any instant. 120 BPM, a beat = 0.5 s.
export const W = 1920, H = 1080, TAU = Math.PI * 2, B = .5, main = document.getElementById('c').getContext('2d', {alpha: false});
export const c = new OffscreenCanvas(W, H).getContext('2d', {alpha: false});
export const J = async f => (await fetch(f)).json();
export const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (a, b, x) => { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); }, mix = (a, b, k) => a + (b - a) * k;
export const out = x => 1 - Math.pow(1 - cl(x), 4), expo = x => x >= 1 ? 1 : x <= 0 ? 0 : 1 - Math.pow(2, -10 * x), inn = x => Math.pow(cl(x), 3), io = x => { x = cl(x); return x < .5 ? 8 * x * x * x * x : 1 - Math.pow(-2 * x + 2, 4) / 2; };
export const back = x => { x = cl(x) - 1; return 1 + 2.4 * x * x * x + 1.4 * x * x; }, rnd = i => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
export const GOLD = '#ffd6a6', INK = '#eef2ff', SOFT = '#aebcf0', OK = '#5dffa8', GR = '#3ddc8a', BL = '#6f8cff', PU = '#a583ff', RED = '#ff4d5e', CHAIN = {robinhood: GR, base: BL, ink: PU};
export const kick = (t, d = 9) => Math.exp(-((t % B) * d)), hit = (t, t0, d = .26) => t < t0 ? 0 : expo((t - t0) / d), on = (t, a, b = 1e9, i = .18, o = .18) => sm(a, a + i, t) * (1 - sm(b - o, b, t));
const F = '../devs-hold-video/fonts/';
for (const [f, w, n] of [['BC', 300, 'bc300'], ['BC', 400, 'bc400'], ['BC', 600, 'bc600'], ['BC', 700, 'bc700'], ['BC', 800, 'bc800'], ['PM', 400, 'pm400']]) { const x = new FontFace(f, `url(${F}${n}.woff2)`, {weight: w}); document.fonts.add(await x.load()); }
export const img = async u => { const i = new Image(); i.src = u; await i.decode(); return i; };
export const seq = (n, k, dir = 'img/m/') => Promise.all(Array.from({length: k}, (_, i) => img(`${dir}${n}_${String(i + 1).padStart(3, '0')}.webp`)));

// ------------------------------------------------ words
const font = (px, o) => { c.font = `${o.w || 700} ${px}px ${o.f || 'BC'}`; c.letterSpacing = (o.ls || 0) * px + 'px'; };
export const wide = (s, px, o = {}) => { c.save(); font(px, o); const w = c.measureText(s).width; c.restore(); return w; };
export function tx(s, x, y, px, o = {}) {
  const a = o.a ?? 1; if (a <= 0) return 0; c.save(); c.globalAlpha *= a; c.translate(x, y); if (o.k) c.scale(o.k, o.k); font(px, o); c.textAlign = o.al || 'left'; c.textBaseline = 'alphabetic';
  if (o.glow) { c.shadowColor = o.glow; c.shadowBlur = o.gb || px * .35; } c.fillStyle = o.c || INK; c.fillText(s, o.al === 'center' ? (o.ls || 0) * px / 2 : 0, 0); const w = c.measureText(s).width; c.restore(); return w;
}
// a word that lands on the beat
export function slam(s, x, y, px, t, t0, o = {}) { if (t < t0 || t > (o.t1 ?? 1e9)) return; const k = hit(t, t0, .3), fl = Math.exp(-(t - t0) * 14), a = (o.a ?? 1) * cl(.35 + (t - t0) * 12) * (o.t1 ? cl((o.t1 - t) * 9) : 1); tx(s, x, y, px, {...o, k: 1 + .3 * (1 - k), a, glow: o.glow || 'rgba(79,109,255,.7)'}); if (fl > .03) tx(s, x, y, px, {...o, k: 1 + .3 * (1 - k), a: fl * .8 * a, c: '#fff', glow: '#fff'}); }
// letters that come up from behind a line, one after the other, and leave the same way
export function rise(s, x, y, px, t, t0, o = {}) {
  const t1 = o.t1 ?? 1e9; if (t < t0 || t > t1 + .5) return 0; const st = o.st ?? Math.min(.022, .5 / s.length), d = o.d || .5; c.save(); font(px, o); const tw = c.measureText(s).width, x0 = o.al === 'center' ? x - tw / 2 : o.al === 'right' ? x - tw : x; c.globalAlpha *= o.a ?? 1;
  const done = t > t0 + s.length * st + d && t < t1; c.fillStyle = o.c || INK; c.textBaseline = 'alphabetic';
  if (done) { if (o.glow) { c.shadowColor = o.glow; c.shadowBlur = px * .3 * cl((t - t0 - s.length * st - d) * 4); } c.fillText(s, x0, y); }
  else { c.beginPath(); c.rect(x0 - 30, y - px * .98, tw + 60, px * 1.26); c.clip(); for (let i = 0; i < s.length; i++) { if (s[i] === ' ') continue; const k = t < t1 ? expo((t - t0 - i * st) / d) : 1 - inn((t - t1 - i * st * .5) / .26); if (k <= 0) continue; c.fillText(s[i], x0 + c.measureText(s.slice(0, i + 1)).width - c.measureText(s[i]).width, y + (t < t1 ? 1 : -1) * px * 1.1 * (1 - k)); } }
  c.restore(); return tw;
}
// a number whose digits roll into place
export function odo(s, x, y, px, t, t0, o = {}) {
  if (t < t0) return 0; c.save(); font(px, o); const tw = c.measureText(s).width; let X = o.al === 'center' ? x - tw / 2 : o.al === 'right' ? x - tw : x; c.globalAlpha *= (o.a ?? 1) * cl((t - t0) * 8); c.fillStyle = o.c || INK; c.textBaseline = 'alphabetic'; const X0 = X, L = px * 1.02, dur = o.d || .9;
  if (o.glow) { c.shadowColor = o.glow; c.shadowBlur = px * .25; } c.beginPath(); c.rect(X0 - 60, y - px * .9, tw + 120, px * 1.12); c.clip(); let n = 0;
  for (let i = 0; i < s.length; i++) { const ch = s[i], w = c.measureText(ch).width; if (/\d/.test(ch)) { const k = 1 - Math.pow(1 - cl((t - t0 - n * .05) / dur), 4), v = (+ch + 10) * k; n++; const f = Math.floor(v), q = v - f; c.fillText(String(f % 10), X + (w - c.measureText(String(f % 10)).width) / 2, y - q * L); if (q > .001) c.fillText(String((f + 1) % 10), X + (w - c.measureText(String((f + 1) % 10)).width) / 2, y + (1 - q) * L); } else c.fillText(ch, X, y); X += w; }
  c.restore(); return tw;
}
export function rr(x, y, w, h, r) { c.beginPath(); c.roundRect(x, y, w, h, r); }
export function panel(x, y, w, h, a = 1, o = {}) {      // the glass panel of the site: a line of light on top, two corners
  if (a <= 0 || w < 4) return; c.save(); c.globalAlpha *= a; const g = c.createLinearGradient(0, y, 0, y + h); g.addColorStop(0, o.c0 || 'rgba(20,30,96,.8)'); g.addColorStop(1, o.c1 || 'rgba(6,10,38,.9)'); rr(x, y, w, h, 8); c.shadowColor = 'rgba(0,2,20,.7)'; c.shadowBlur = 40; c.shadowOffsetY = 20; c.fillStyle = g; c.fill(); c.shadowColor = 'transparent'; c.strokeStyle = o.line || 'rgba(120,146,255,.42)'; c.lineWidth = 1.5; c.stroke();
  const l = c.createLinearGradient(x, 0, x + w, 0); l.addColorStop(0, 'rgba(255,214,166,0)'); l.addColorStop(.3, o.top || 'rgba(255,214,166,.9)'); l.addColorStop(1, 'rgba(120,146,255,0)'); c.fillStyle = l; c.fillRect(x + 6, y, Math.max(0, w - 12), 2);
  c.strokeStyle = o.cor || 'rgba(200,214,255,.95)'; c.lineWidth = 3; for (const [px, py, sx, sy] of [[x, y, 1, 1], [x + w, y + h, -1, -1]]) { c.beginPath(); c.moveTo(px, py + 20 * sy); c.lineTo(px, py); c.lineTo(px + 20 * sx, py); c.stroke(); } c.restore();
}
export function tag(s, x, y, t, t0, col, o = {}) {      // a label of the site: outlined, in its colour. o.ce = x is the middle
  if (t < t0) return 0; const k = hit(t, t0), px = o.px || 40; c.save(); c.font = `600 ${px}px BC`; c.letterSpacing = px * .08 + 'px'; const w = c.measureText(s).width + px * 1.2, h = px * 1.56; c.globalAlpha *= cl((t - t0) * 12) * (o.a ?? 1); c.translate(o.ce ? x : o.al === 'right' ? x - w / 2 : x + w / 2, y + h / 2); c.scale(1 + .25 * (1 - k), 1 + .25 * (1 - k)); rr(-w / 2, -h / 2, w, h, 8); c.fillStyle = o.full ? col : 'rgba(4,8,34,.88)'; c.fill(); c.strokeStyle = col; c.lineWidth = 2.5; c.shadowColor = col; c.shadowBlur = 14 + 30 * Math.exp(-(t - t0) * 6); c.stroke(); c.shadowBlur = 0; c.fillStyle = o.full ? '#04122a' : col; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(s, px * .04, px * .05); c.restore(); return w;
}

// ------------------------------------------------ spheres: light from the top left, as in the maps of the site
const LOOK = {gr: ['#e4fff0', '#34c67f', '#073f2b', '61,220,138'], bl: ['#eef2ff', '#4f6dff', '#0f1868', '79,109,255'], pu: ['#f3edff', '#8a63f5', '#2a1266', '150,110,255'], go: ['#fff6e6', '#f0b264', '#5a3110', '255,190,110'], tok: ['#fff0de', '#2b3160', '#0a0d22', '255,206,150'], re: ['#ffe3e3', '#c62f40', '#3a0510', '255,77,94'], dr: ['#ffb9bd', '#5e1420', '#180208', '255,77,94'], gy: ['#eef1ff', '#5b668f', '#161b38', '130,145,200']}, SP = new Map();
export const KIND = {robinhood: 'gr', base: 'bl', ink: 'pu'};
function sprite(kind, r) {
  const q = Math.max(4, r < 24 ? Math.ceil(r / 2) * 2 : Math.ceil(r / 8) * 8), id = kind + q; if (SP.has(id)) return SP.get(id);
  const L = LOOK[kind], pad = Math.ceil(q * .7) + 6, s = (q + pad) * 2, e = new OffscreenCanvas(s, s), g = e.getContext('2d'), m = s / 2;
  let a = g.createRadialGradient(m, m, q * .8, m, m, q + pad); a.addColorStop(0, `rgba(${L[3]},.5)`); a.addColorStop(.35, `rgba(${L[3]},.16)`); a.addColorStop(1, `rgba(${L[3]},0)`); g.fillStyle = a; g.fillRect(0, 0, s, s);
  a = g.createRadialGradient(m - q * .34, m - q * .4, q * .04, m, m, q); a.addColorStop(0, L[0]); a.addColorStop(kind === 'tok' || kind === 'dr' ? .32 : .46, L[1]); a.addColorStop(1, L[2]); g.beginPath(); g.arc(m, m, q, 0, TAU); g.fillStyle = a; g.fill();
  g.save(); g.clip(); a = g.createRadialGradient(m + q * .3, m + q * .55, q * .1, m + q * .3, m + q * .55, q * .9); a.addColorStop(0, `rgba(${L[3]},.42)`); a.addColorStop(1, `rgba(${L[3]},0)`); g.globalCompositeOperation = 'screen'; g.fillStyle = a; g.fillRect(0, 0, s, s);
  g.globalCompositeOperation = 'source-over'; g.translate(m - q * .3, m - q * .55); g.rotate(-.5); a = g.createRadialGradient(0, 0, 0, 0, 0, q * .5); a.addColorStop(0, 'rgba(255,255,255,.75)'); a.addColorStop(1, 'rgba(255,255,255,0)'); g.scale(1, .5); g.fillStyle = a; g.beginPath(); g.arc(0, 0, q * .5, 0, TAU); g.fill(); g.restore();
  g.lineWidth = Math.max(1, q * .012); g.strokeStyle = 'rgba(255,255,255,.4)'; g.beginPath(); g.arc(m, m, q - g.lineWidth / 2, 0, TAU); g.stroke(); const o = {e, q, m}; SP.set(id, o); return o;
}
export function ball(kind, x, y, r, a = 1) { if (r < .5 || a <= 0) return; const s = sprite(kind, Math.min(r, 420)), k = r / s.q; c.globalAlpha *= a; c.drawImage(s.e, x - s.m * k, y - s.m * k, s.m * 2 * k, s.m * 2 * k); c.globalAlpha = c.globalAlpha / a; }
export function ring(x, y, r, col, w = 3, a = 1, dash, off = 0) { if (r <= 0 || a <= 0) return; c.save(); c.globalAlpha *= a; c.beginPath(); c.arc(x, y, r, 0, TAU); if (dash) { c.setLineDash(dash); c.lineDashOffset = off; } c.strokeStyle = col; c.lineWidth = w; c.stroke(); c.restore(); }
export function arc(x, y, r, a0, a1, col, w, a = 1, glow = 0) { if (a <= 0 || a1 <= a0) return; c.save(); c.globalAlpha *= a; c.beginPath(); c.arc(x, y, r, a0, a1); c.strokeStyle = col; c.lineWidth = w; if (glow) { c.shadowColor = col; c.shadowBlur = glow; } c.stroke(); c.restore(); }
export function line(x0, y0, x1, y1, col, w = 3, a = 1, k = 1, glow = 0) { if (a <= 0 || k <= 0) return; c.save(); c.globalAlpha *= a; c.beginPath(); c.moveTo(x0, y0); c.lineTo(mix(x0, x1, k), mix(y0, y1, k)); c.strokeStyle = col; c.lineWidth = w; c.lineCap = 'round'; if (glow) { c.shadowColor = col; c.shadowBlur = glow; } c.stroke(); c.restore(); }
export function check(x, y, r, col, k = 1, bg = '#0a3a24') { if (k <= 0) return; c.save(); c.translate(x, y); c.scale(k, k); c.beginPath(); c.arc(0, 0, r, 0, TAU); c.fillStyle = bg; c.fill(); c.strokeStyle = col; c.lineWidth = r * .17; c.shadowColor = col; c.shadowBlur = r * .7; c.stroke(); c.beginPath(); c.moveTo(-r * .42, 0); c.lineTo(-r * .08, r * .34); c.lineTo(r * .48, -r * .32); c.lineWidth = r * .24; c.lineCap = c.lineJoin = 'round'; c.stroke(); c.restore(); }
export function cross(x, y, r, col = RED, k = 1, w = .3) { if (k <= 0) return; c.save(); c.translate(x, y); c.scale(k, k); c.lineCap = 'round'; c.lineWidth = r * w; c.strokeStyle = col; c.shadowColor = col; c.shadowBlur = r * .8; c.beginPath(); c.moveTo(-r, -r); c.lineTo(r, r); c.moveTo(r, -r); c.lineTo(-r, r); c.stroke(); c.restore(); }
// a token: with its photo while it is on the list (ring = its network), red glass without photo once it is out, dark glass before anybody read it
export function coin(x, y, r, o = {}) {
  const a = o.a ?? 1, rej = o.rej || 0; if (r < 1 || a <= 0) return; c.save(); c.globalAlpha *= a; c.translate(x, y); if (o.rot) c.rotate(o.rot);
  if (rej < 1) { ball('tok', 0, 0, r); const im = o.img; if (im) { c.save(); c.beginPath(); c.arc(0, 0, r * .97, 0, TAU); c.clip(); c.drawImage(im, -r, -r, 2 * r, 2 * r); let g = c.createRadialGradient(-r * .3, -r * .35, r * .1, 0, 0, r); g.addColorStop(0, 'rgba(255,255,255,.24)'); g.addColorStop(.45, 'rgba(255,255,255,0)'); g.addColorStop(.8, 'rgba(2,4,26,.16)'); g.addColorStop(1, 'rgba(2,4,26,.72)'); c.fillStyle = g; c.fillRect(-r, -r, 2 * r, 2 * r); c.translate(-r * .32, -r * .58); c.rotate(-.5); c.scale(1, .42); g = c.createRadialGradient(0, 0, 0, 0, 0, r * .46); g.addColorStop(0, 'rgba(255,255,255,.62)'); g.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g; c.beginPath(); c.arc(0, 0, r * .46, 0, TAU); c.fill(); c.restore(); }
    ring(0, 0, r + r * .04, o.col || GOLD, Math.max(1.6, r * .045)); }
  if (rej > 0) { ball('dr', 0, 0, r, rej); ring(0, 0, r + r * .04, RED, Math.max(1.6, r * .045), rej); }
  const s = o.sym; if (s && (!o.img || rej > .5)) { const px = Math.min(r * .72, r * 1.62 / Math.max(1, wide(s, 1, {w: 700}))); tx(s, 0, px * .35, px, {al: 'center', w: 700, c: rej > .5 ? '#ffe2e2' : INK, glow: 'rgba(0,0,20,.9)', a: rej > .5 ? cl(rej * 2 - 1) : 1}); }
  c.restore();
}
export const quad = (x0, y0, x1, y1, bend, q) => { const mx = (x0 + x1) / 2 - (y1 - y0) * bend, my = (y0 + y1) / 2 + (x1 - x0) * bend, u = 1 - q; return [u * u * x0 + 2 * u * q * mx + q * q * x1, u * u * y0 + 2 * u * q * my + q * q * y1]; };
export function wire(x0, y0, x1, y1, col, o = {}) {      // a curve that is drawn, with light running on it
  const k = o.k ?? 1, bd = o.bend || 0, a = o.a ?? 1; if (k <= 0 || a <= 0) return; c.save(); c.globalAlpha *= a; c.beginPath(); const n = bd ? 26 : 1; for (let i = 0; i <= n; i++) { const [x, y] = quad(x0, y0, x1, y1, bd, k * i / n); i ? c.lineTo(x, y) : c.moveTo(x, y); } c.strokeStyle = col; c.lineWidth = o.w || 3; if (o.dash) c.setLineDash(o.dash); if (o.glow) { c.shadowColor = col; c.shadowBlur = o.glow; } c.stroke(); c.shadowBlur = 0; c.setLineDash([]);
  for (let i = 0; i < (o.run || 0); i++) { const q = ((o.t || 0) * (o.v || .8) + i / o.run) % 1; if (q > k) continue; const [x, y] = quad(x0, y0, x1, y1, bd, q); c.globalAlpha = a; c.beginPath(); c.arc(x, y, (o.w || 3) * 1.5, 0, TAU); c.fillStyle = o.rc || '#fff6e6'; c.shadowColor = col; c.shadowBlur = 14; c.fill(); } c.restore();
}

// ------------------------------------------------ the stage of the site: navy, a spotlight, rings on the floor
const DUST = Array.from({length: 90}, (_, i) => [rnd(i) * W, rnd(i + 200) * H, .6 + rnd(i + 400) * 1.8, rnd(i + 600)]); let cone;
export function stage(t, G, cx, tint, o = {}) {
  const hz = o.hz || 860, q = o.beam ?? 1; let g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#020416'); g.addColorStop(.55, '#070d38'); g.addColorStop(hz / H - .002, '#0c1450'); g.addColorStop(hz / H, '#050930'); g.addColorStop(1, '#02041a'); c.fillStyle = g; c.fillRect(0, 0, W, H);
  g = c.createRadialGradient(cx, 500, 0, cx, 500, 1050); g.addColorStop(0, `rgba(${tint},${.27 + .07 * kick(t, 6)})`); g.addColorStop(1, `rgba(${tint},0)`); c.fillStyle = g; c.fillRect(0, 0, W, H);
  if (!cone) { cone = new OffscreenCanvas(1300, hz + 100); const k = cone.getContext('2d'), l = k.createLinearGradient(0, 0, 0, hz + 60); l.addColorStop(0, 'rgba(190,205,255,.26)'); l.addColorStop(1, 'rgba(120,150,255,.03)'); k.filter = 'blur(14px)'; k.fillStyle = l; k.beginPath(); k.moveTo(590, -20); k.lineTo(710, -20); k.lineTo(1210, hz + 40); k.lineTo(90, hz + 40); k.fill(); }
  if (q > 0) { c.globalCompositeOperation = 'screen'; c.globalAlpha = q; c.drawImage(cone, cx - 650, 0); c.globalAlpha = 1; c.globalCompositeOperation = 'source-over'; }
  c.save(); c.beginPath(); c.rect(0, hz, W, H - hz); c.clip(); c.strokeStyle = 'rgba(90,118,255,.15)'; c.lineWidth = 1.2; for (let i = -14; i <= 14; i++) { c.beginPath(); c.moveTo(cx + i * 60, hz); c.lineTo(cx + i * 420, H); c.stroke(); } for (let i = 0; i < 8; i++) { const y = hz + (H - hz) * Math.pow((i + (G * .5) % 1) / 8, 2); c.beginPath(); c.moveTo(0, y); c.lineTo(W, y); c.stroke(); } c.restore();
  c.save(); c.translate(cx, hz + 74); c.scale(1, .16); for (let i = 0; i < 3; i++) ring(0, 0, 330 + i * 150 + ((G % 2) / 2) * 60, `rgba(${tint},.7)`, 5, .5 - i * .13); c.restore();
  for (const [x, y, r, f] of DUST) { c.globalAlpha = .25 + .45 * f * (.6 + .4 * Math.sin(G * 2 + f * 20)); c.fillStyle = '#b9c8ff'; c.beginPath(); c.arc((x + G * 9 * f) % W, (y - G * 14 * (f + .2) + H * 9) % H, r, 0, TAU); c.fill(); } c.globalAlpha = 1; vignette();
}
export function vignette() { const g = c.createRadialGradient(W / 2, H / 2, 600, W / 2, H / 2, 1180); g.addColorStop(0, 'rgba(1,2,14,0)'); g.addColorStop(1, 'rgba(1,2,14,.6)'); c.fillStyle = g; c.fillRect(0, 0, W, H); }
export function flash(f, col = '225,233,255') { if (f < .01) return; const g = c.createRadialGradient(960, 540, 0, 960, 540, 1200); g.addColorStop(0, `rgba(${col},${cl(f)})`); g.addColorStop(1, `rgba(79,109,255,${cl(f) * .35})`); c.globalCompositeOperation = 'screen'; c.fillStyle = g; c.fillRect(0, 0, W, H); c.globalCompositeOperation = 'source-over'; }
export function brand(a = 1) { tx('NEXORA', 70, 88, 46, {w: 300, ls: .3, a}); c.globalAlpha *= a; c.fillStyle = GOLD; c.fillRect(72, 104, 66, 2); c.globalAlpha = 1; }

// ------------------------------------------------ Mandy: the round picture of the site, with a ring that moves with her voice, and her words
export function mandy(F, x, y, r, t, t0, V, words, o = {}) {
  const u = t - t0, dur = V.d; if (u < -.3 || u > dur + .4) return; const a = cl((u + .3) * 6) * cl((dur + .4 - u) * 5), k = back((u + .3) / .4), v = V.e[Math.floor(u * 60)] || 0, im = F[Math.floor(cl((u + .3) * 30, 0, F.length - 1))];
  c.save(); c.globalAlpha *= a; c.translate(x, y); c.scale(k, k); const g = c.createRadialGradient(0, -r * .3, 0, 0, 0, r); g.addColorStop(0, '#2a45c8'); g.addColorStop(1, '#070c36'); c.beginPath(); c.arc(0, 0, r, 0, TAU); c.fillStyle = g; c.shadowColor = 'rgba(79,109,255,.9)'; c.shadowBlur = 40; c.fill(); c.shadowBlur = 0; c.save(); c.clip(); const w = r * (o.z || 3.5); c.drawImage(im, -w / 2 + (o.dx || 0) * r, -r * .98, w, w * im.height / im.width); c.restore();
  ring(0, 0, r + 4, GOLD, 4); for (const [d, q] of [[13, .9], [28, .5], [44, .25]]) ring(0, 0, r + 4 + d * (.35 + v), 'rgba(143,163,255,1)', 2.5, q * (.25 + v)); c.restore();
  const px = o.px || 50; c.save(); font(px, {w: 600, ls: .015}); const rows = o.rows || [words], N = rows.flat().length, tw = Math.max(...rows.map(q => c.measureText(q.join(' ')).width)); c.restore(); const bh = px * (1.15 * rows.length + .85), bx = x + r + 46, by = y - bh / 2, wd = (tw + px * 1.3) * out((u + .3) / .35); panel(bx, by, wd, bh, a); if (u < -.2) return;
  c.save(); rr(bx, by, wd, bh, 6); c.clip(); let n = 0; rows.forEach((q, j) => { let X = bx + px * .65; q.forEach(s => { const l = sm(0, .1, u - dur * .94 * n++ / N); const w = wide(s + ' ', px, {w: 600, ls: .015}); tx(s, X, by + px * (1.24 + j * 1.15), px, {w: 600, ls: .015, c: l > .5 ? '#fff' : 'rgba(174,188,240,.5)', a, glow: l > .5 ? 'rgba(120,146,255,.7)' : 0, gb: 14}); X += w; }); }); c.restore();
}

// ------------------------------------------------ the frame: `n` passes inside the shutter when something flies
export function film(draw, fast) {
  window.__frame = t => { const n = window.__quick ? 1 : fast(t), fr = 1 / 60; if (n < 2) { c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; draw(t); main.globalAlpha = 1; main.drawImage(c.canvas, 0, 0); return; }
    for (let i = 0; i < n; i++) { c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; draw(t + (i / n) * fr * .6); main.globalAlpha = 1 / (i + 1); main.drawImage(c.canvas, 0, 0); } main.globalAlpha = 1; };
  window.__ready = 1;
}

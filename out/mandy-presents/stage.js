// The stage of THE STORY OF EVERY TOKEN: the light studio, the bubbles of the map, the real cards of the site, the light they throw on her, the words. __frame(n) draws picture n (60 a second), from nothing but n.
// ?f=FOLDER: where her pictures are (film.py)
const $ = q => document.querySelector(q), W = 1080, H = 1350, X = $('#k').getContext('2d'), w = $('#w'), B = .55, Q = new URLSearchParams(location.search), F = Q.get('f') || '/f';
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), k01 = (t, a, b) => cl((t - a) / (b - a)), lerp = (a, b, k) => a + (b - a) * k;
const io = k => k < .5 ? 4 * k * k * k : 1 - (-2 * k + 2) ** 3 / 2, out = k => 1 - (1 - k) ** 3, out5 = k => 1 - (1 - k) ** 5, inn = k => k * k * k, back = (k, s = 1.5) => 1 + (s + 1) * (k - 1) ** 3 + s * (k - 1) ** 2, bump = (t, a, m, b) => t < m ? io(k01(t, a, m)) : 1 - io(k01(t, m, b));
const el = (html, css = {}) => { const d = document.createElement('div'); d.innerHTML = html; const e = d.firstElementChild; Object.assign(e.style, css); w.append(e); return e; };
const show = (e, on) => { e.style.display = on ? 'block' : 'none'; return on; };
let T = {}, WORDS = [], INFO, SPH = {};
const img = s => new Promise((r, j) => { const i = new Image(); i.onload = () => r(i); i.onerror = () => j(Error(s)); i.src = s; });

// ---------------------------------------------------------------- the cards
const card = (n, x, y, wd, under) => { const [a, b] = INFO.size[n], h = Math.round(wd * b / a), e = el(`<div class="c${n.startsWith('tab') ? ' t' : ''}">${under ? `<img src="img/${under}.webp">` : ''}<img class="u" src="img/${n}.webp"></div>`, {left: x + 'px', top: y + 'px', width: wd + 'px', height: h + 'px', borderRadius: wd * (n.startsWith('tab') ? 12 : 18) / 339 + 'px'}); e.h = h; e.wd = wd; e.x = x; e.y = y; return e; };
const put = (e, o = {}) => { const {x = 0, y = 0, z = 0, rx = 0, ry = 0, r = 0, s = 1, a = 1, sh = 200} = o; e.style.transform = `translate3d(${x}px,${y}px,${z}px) rotateY(${ry}deg) rotateX(${rx}deg) rotate(${r}deg) scale(${s})`; e.style.opacity = a; e.style.setProperty('--sh', sh + '%'); };
const sheen = (t, a, d = .9) => 160 - 220 * k01(t, a, a + d);
let C = {};
function build() {
  const L = 14, WD = 622; C.th = ['th1', 'th2', 'th3'].map(n => card(n, L, 486, WD)); C.dev = card('dev2', L, 486, WD, 'dev2-0'); C.call = card('call', L, 520, WD, 'call-0'); C.flag = card('flag', 100, 822, 880);
  C.tt = card('tab-thesis', L, 394, WD); C.td = card('tab-dev', L, 394, WD); C.tc = card('tab-calls', L, 428, WD); C.tf = card('tab-flag', 340, 730, 640);
  C.map = el(`<div class="c" id="map"><div><img src="img/map.webp"></div></div>`, {left: '40px', top: '60px', width: '500px', height: '520px'});
  C.stamp = el(`<div style="position:absolute;overflow:hidden;display:none"><img src="img/call.webp" style="position:absolute"></div>`); C.ok = el('<div id="ok"></div>'); C.lab = el('<div id="lab">$ROUTER</div>');
  C.pill = ['Read on the blockchain 26 min ago', 'Balance read 12 min ago', 'Site read again 5 h ago'].map((s, i) => el(`<div class="pill">${s}</div>`, {left: [26, 650, 60][i] + 'px', top: [812, 742, 1010][i] + 'px'}));
  C.end = el('<div class="c" id="end"><b>NEXORA</b><p>The story of every token.</p><s>nexorapons.app</s><small>$ROUTER is an example, not a recommendation. Cards as read on Dec 29, 2026.</small></div>', {left: '90px', top: '888px', width: '900px', height: '328px'});
}

// ---------------------------------------------------------------- a token as a ball of glass, as on the map
function ball(im, r = 160) {
  const c = document.createElement('canvas'); c.width = c.height = 2 * r + 8; const g = c.getContext('2d'), m = r + 4; g.save(); g.beginPath(); g.arc(m, m, r, 0, 7); g.clip(); g.imageSmoothingQuality = 'high'; const q = r * 1.98; g.drawImage(im, m - q / 2, m - q / 2, q, q);
  let a = g.createRadialGradient(m - r * .25, m - r * .3, r * .3, m, m, r); a.addColorStop(0, 'rgba(6,8,34,0)'); a.addColorStop(.72, 'rgba(6,8,34,.10)'); a.addColorStop(1, 'rgba(6,8,34,.55)'); g.fillStyle = a; g.fillRect(0, 0, 2 * m, 2 * m);
  a = g.createRadialGradient(m - r * .42, m - r * .52, 0, m - r * .42, m - r * .52, r * .75); a.addColorStop(0, 'rgba(255,255,255,.62)'); a.addColorStop(.35, 'rgba(255,255,255,.16)'); a.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = a; g.fillRect(0, 0, 2 * m, 2 * m);
  a = g.createRadialGradient(m + r * .3, m + r * .75, 0, m + r * .3, m + r * .75, r * .7); a.addColorStop(0, 'rgba(160,190,255,.30)'); a.addColorStop(1, 'rgba(160,190,255,0)'); g.fillStyle = a; g.fillRect(0, 0, 2 * m, 2 * m); g.restore();
  g.lineWidth = r * .055; g.strokeStyle = '#f3cf98'; g.beginPath(); g.arc(m, m, r * .972, 0, 7); g.stroke(); g.lineWidth = r * .014; g.strokeStyle = 'rgba(255,248,230,.9)'; g.beginPath(); g.arc(m, m, r * .985, 3.6, 5.4); g.stroke(); return c;
}
const soft = (c, px) => { const o = document.createElement('canvas'), p = Math.ceil(px * 3); o.width = o.height = c.width + 2 * p; const g = o.getContext('2d'); g.filter = `blur(${px}px)`; g.drawImage(c, p, p); o.p = p; return o; };
function drawBall(n, x, y, r, blur = 0, a = 1, turn = 0) {
  if (r < 1 || a <= 0) return; const s = SPH[n], c = blur ? (s[blur] ||= soft(s[0], blur)) : s[0], k = r / 160, d = c.width * k; X.save(); X.globalAlpha = a * .30; X.fillStyle = '#0a0e46'; const g = X.createRadialGradient(x + r * .18, y + r * .42, r * .5, x + r * .18, y + r * .42, r * 1.35); g.addColorStop(0, 'rgba(10,14,70,.75)'); g.addColorStop(1, 'rgba(10,14,70,0)'); X.fillStyle = g; X.beginPath(); X.arc(x + r * .18, y + r * .42, r * 1.35, 0, 7); X.fill(); X.globalAlpha = a; X.translate(x, y); turn && X.rotate(turn); X.imageSmoothingQuality = 'high'; X.drawImage(c, -d / 2, -d / 2, d, d); X.restore();
}
// name, x, y, radius, how far (− behind her, + in front), out of focus
const CLOUD = [['SIPHON', 172, 262, 82, -1], ['QYRON', 898, 236, 98, -1], ['INKAT', 330, 128, 52, -2, 2], ['COAL', 738, 112, 50, -2, 2], ['KUTTLE', 92, 498, 56, -1], ['MNTA', 984, 508, 66, -1], ['MORPH', 548, 92, 38, -3, 4], ['VVET', 818, 420, 46, -2, 2], ['HEPH', 262, 436, 44, -2, 2], ['CUBS', 1016, 84, 44, -3, 4], ['KOMP', 58, 96, 48, -3, 4], ['HYDRA', 186, 684, 48, -1], ['MINK', 902, 688, 50, -1],
  ['RUNNER', 126, 948, 104, 1], ['SARD', 958, 914, 112, 1], ['INQ', 1040, 1236, 150, 2, 6], ['CUTTLE', 34, 1262, 158, 2, 6]];
function cloud(t, front, t0, gather, to, t2) {                                   // t0: when they come · gather: when they leave for `to`
  CLOUD.forEach(([n, x, y, r, z, bl], i) => {
    if ((z > 0) !== front) return; const d = (i * 7 % 17) / 17, e = back(k01(t, t0 + d * .25, t0 + .50 + d * .25), 1.2); let q = i * 2.4, dx = 11 * Math.sin(t * .9 + q) * (1 + .3 * z), dy = 13 * Math.sin(t * .75 + q * 1.7), px = lerp(540, x, e) + dx, py = lerp(430, y, e) + dy, R = r * cl(e, 0, 1.2), a = 1;
    px = 540 + (px - 540) * (1 + .035 * (t - t0) * (z > 0 ? 1.7 : .8)); if (gather != null) { const g = inn(k01(t, gather + d * .10, t2)); px = lerp(px, to[0], g); py = lerp(py, to[1], g) - 120 * Math.sin(g * Math.PI) * (1 - d); R *= 1 - .72 * g; }
    drawBall(n, px, py, R, bl || 0, a, .06 * Math.sin(t * .7 + q));
  });
}

// ---------------------------------------------------------------- the studio, and her in it
function studio(t, red) {
  const cx = 540 + (t > 2.2 && t < 9.9 || t > 11.55 && t < 18.7 ? 180 : 0), g = X.createRadialGradient(cx, 470, 40, cx, 520, 1180); g.addColorStop(0, '#f4f6fa'); g.addColorStop(.45, '#dfe3ea'); g.addColorStop(1, '#a9b0bd'); X.fillStyle = g; X.fillRect(0, 0, W, H);
  if (red > 0) { X.globalAlpha = cl(red * 1.25); X.globalCompositeOperation = 'multiply'; const q = X.createRadialGradient(540, 1060, 60, 540, 900, 1150); q.addColorStop(0, '#ff5368'); q.addColorStop(.38, '#d8294a'); q.addColorStop(1, '#5a0c2a'); X.fillStyle = q; X.fillRect(0, 0, W, H); X.globalCompositeOperation = 'source-over'; X.globalAlpha = 1; }
}
const her = document.createElement('canvas'); her.width = W; her.height = H; const hx = her.getContext('2d'), sm = document.createElement('canvas'); sm.width = 90; sm.height = 113; const sx = sm.getContext('2d');
function mandy(im, lights) {
  sx.clearRect(0, 0, 90, 113); sx.filter = 'blur(3.2px)'; sx.drawImage(im, 0, 0, 90, 113); sx.filter = 'none'; sx.globalCompositeOperation = 'source-in'; sx.fillStyle = '#1a2148'; sx.fillRect(0, 0, 90, 113); sx.globalCompositeOperation = 'source-over'; X.globalAlpha = .30; X.imageSmoothingQuality = 'high'; X.drawImage(sm, 34, 30, W, H); X.globalAlpha = 1;             // her shadow on the wall
  hx.globalCompositeOperation = 'source-over'; hx.clearRect(0, 0, W, H); hx.drawImage(im, 0, 0); hx.globalCompositeOperation = 'source-atop';
  for (const [x, y, r, col, a, mode] of lights) { if (a <= 0) continue; hx.save(); hx.globalAlpha = a; const g = hx.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, col); g.addColorStop(.35, col.replace(/[\d.]+\)$/, m => parseFloat(m) * .62 + ')')); g.addColorStop(1, col.replace(/[\d.]+\)$/, '0)')); hx.fillStyle = g; hx.fillRect(0, 0, W, H); hx.restore(); }
  X.drawImage(her, 0, 0);
}
let last = {}; const HAVE = {};
async function person(n) { const s = Q.get('have'); let m = n; if (s) { const L = HAVE.l ||= (await (await fetch('/list')).json()); m = L.reduce((a, b) => (shotOf(b) === shotOf(n)) && Math.abs(b - n) < Math.abs(a - n) || shotOf(a) !== shotOf(n) ? b : a, L[0]); } if (last.n !== m) { const i = await img(`${F}/${String(m).padStart(4, '0')}.png`); await i.decode(); last = {n: m, i}; } return last.i; }
const CUT = [0, 132, 594, 1122, 1287, 1650], shotOf = n => CUT.findIndex((c, i) => n >= c && n < CUT[i + 1]);

// ---------------------------------------------------------------- the words
function words(t) {
  let h = ''; for (let i = 0; i < WORDS.length; i++) { const p = WORDS[i], a = p[0][1] - .06, nx = WORDS[i + 1]?.[0][1] ?? 99, z = Math.min(p.at(-1)[2] + .42, nx - .06, CUT.find(c => c / 60 > p.at(-1)[2]) / 60 + .02); if (t < a || t >= z) continue; const k = out(k01(t, a, a + .13)) * (1 - k01(t, z - .10, z)); h = `<span class="b" style="opacity:${k};transform:translateY(${(1 - k) * 12}px)">` + p.map(x => { const q = k01(t, x[1] - .03, x[1] + .07), hot = /^(red|flag,|sold\.)$/i.test(x[0]) && (/red|flag/i.test(x[0]) || p[0][0] === 'and'); return `<i style="color:rgb(${[0, 1, 2].map(j => Math.round(lerp([127, 137, 189][j], (hot ? [255, 122, 134] : [255, 255, 255])[j], q))).join()})">${x[0].replace('...', '…')}</i>`; }).join(' ') + '</span>'; }
  $('#cap').innerHTML = h;
}

// ---------------------------------------------------------------- picture n
const ROW = [[49, 34.75, 12.10], [83.75, 34.75, 13.20], [118.5, 34.75, 13.475], [153.25, 54.5, 13.75], [207.8, 34.75, 14.85], [242.5, 38, 15.12]], idle = (t, q = 0) => ({ry: 5.5 + 1.6 * Math.sin(t * .8 + q), rx: 1.6 * Math.sin(t * .63 + q + 1), y: 5 * Math.sin(t * 1.1 + q)});
async function __frame(n) {
  const t = n / 60, im = await person(n), S = shotOf(n), tr = T[n] || {}, palm = tr.palm || [0, 0], red = S === 3 ? .74 * out(k01(t, 19.60, 19.86)) * (1 - .10 * k01(t, 20.1, 21.4)) + .28 * Math.exp(-Math.abs(t - 19.8) / .12) * (t > 19.7) : 0; X.setTransform(1, 0, 0, 1, 0, 0); X.globalAlpha = 1; studio(t, red);
  const lights = []; let hit = 0; for (const h of [5.5, 11.6, 15.95, 17.6, 19.8]) if (t >= h && t < h + .35) hit = Math.max(hit, Math.exp(-(t - h) / .09)); const jolt = hit * Math.sin(t * 95);
  if (S === 0) cloud(t, false, -.26, 1.80, [120, 560], 2.24); if (S === 4) cloud(t, false, 21.32);
  // --- the ball of the token over her palm
  let B0 = null; const rt = 2.86;
  if (S === 1 && t >= rt && t < 5.56) { const p = palm, a = back(k01(t, rt, 3.36), 1.1), m = io(k01(t, 5.05, 5.5)), hv = 9 * Math.sin(t * 2.1), fx = p[0] + 92, fy = p[1] - 196 + hv, s0 = MAPAT(rt); let x = lerp(s0[0], fx, a), y = lerp(s0[1], fy, a) - 60 * Math.sin(cl(a) * Math.PI) * .5, r = lerp(s0[2], 106, a); x = lerp(x, 14 + 311, m); y = lerp(y, 486 + 251.4, m) - 90 * Math.sin(m * Math.PI); r = lerp(r, 95.4, m); B0 = {x, y, r, m, a: cl(a)}; }
  if (S === 1) lights.push([palm[0] + 60, palm[1] - 60, 620, 'rgba(120,150,255,1)', .20], [240, 860, 560, 'rgba(8,10,60,1)', .34 * k01(t, 5.45, 5.7)]);
  if (S === 2 && t >= 11.55) lights.push([260, 860, 600, 'rgba(8,10,60,1)', .34]); if (S === 3) lights.push([540, 1230, 900, 'rgba(255,40,70,1)', red * .85]); if (S === 4) lights.push([540, 1250, 620, 'rgba(8,10,60,1)', .40 * k01(t, 24.75, 25.2)]);
  X.save(); X.translate(jolt * 5, hit * 7); mandy(im, lights); X.restore();
  if (S === 0) cloud(t, true, -.26, 1.80, [120, 560], 2.24); if (S === 4) cloud(t, true, 21.32);
  if (S === 2 && t < 11.55) { const u = t - 9.9; drawBall('ROUTER', 150 + 14 * Math.sin(u * 1.4), 1062 - 22 * u, 132, 4, 1, .1 * Math.sin(u)); drawBall('SIPHON', 1010 - 10 * u, 210 + 12 * Math.sin(u * 1.2), 62, 4); }
  // --- the map, in her hand
  if (show(C.map, S === 1 && t < 3.3)) { const a = back(k01(t, 2.2, 2.55), 1.35), v = MAPV(t), g = io(k01(t, 2.92, 3.28)); const px = palm[0] - 40, py = palm[1] - 60; C.map.style.transformOrigin = `${px}px ${py}px`; put(C.map, {...idle(t), y: idle(t).y * a + 160 * g, s: lerp(.12, 1, a) * (1 - .55 * g), a: cl(k01(t, 2.2, 2.27)) * (1 - g), sh: sheen(t, 2.3, .8)}); C.map.firstElementChild.style.cssText = `width:500px;transform:translate(${v.x}px,${v.y}px) scale(${v.s})`; }
  if (B0) { const {x, y, r, m, a} = B0; X.save(); X.lineCap = 'round'; for (let j = 0; j < 2; j++) { X.globalAlpha = a * (1 - m); X.strokeStyle = j ? 'rgba(58,72,190,.55)' : '#d9a75c'; X.lineWidth = j ? 2 : 3.5; const R = r * (1.24 + .17 * j); X.beginPath(); X.ellipse(x, y, R, R, 0, t * (j ? -1.6 : 2.2), t * (j ? -1.6 : 2.2) + (j ? 4.4 : 2.6)); X.stroke(); } X.restore(); drawBall('ROUTER', x, y, r, 0, 1, (1 - cl(a)) * -.6); }
  if (show(C.lab, !!B0 && t > 3.2 && t < 5.3)) { const k = out(k01(t, 3.2, 3.5)) * (1 - k01(t, 5.05, 5.2)); Object.assign(C.lab.style, {left: B0.x - 150 + 'px', width: '300px', top: B0.y - B0.r - 92 - 14 * (1 - k) + 'px', opacity: k}); }
  // --- the tap
  if (S === 1 && t > 2.6 && t < 3.3) { const p = MAPAT(Math.min(t, rt)), k = k01(t, 2.75, 3.2), on = k01(t, 2.6, 2.75); FX(p[0], p[1], p[2], k, on, t < 2.92 ? 1 : 1 - k01(t, 2.92, 3.05)); } else FX();
  // --- thesis: three cards of one deck
  const st = [5.05, 7.15, 8.80, 9.95];
  C.th.forEach((e, i) => {
    if (!show(e, S === 1 && t >= 5.05 && t < st[i + 1] + .45)) return; const I = idle(t, i), o = i ? out5(k01(t, st[i] - .12, st[i] + .28)) : 1, g = i < 2 ? inn(k01(t, st[i + 1] - .12, st[i + 1] + .30)) : 0, m = io(k01(t, 5.05, 5.5)), d = t < st[1] - .12 ? i : i - (t >= st[2] - .12 ? 2 : 1) - (i && t < st[i] + .3 ? 0 : 0), dk = i ? 1 - o : 0, deck = i && t < st[i] - .12 ? (t >= st[1] - .12 ? i - 1 : i) : 0;
    let c = {...I, x: 13 * (deck || dk * 1) - 760 * g, y: I.y + 9 * (deck || dk), z: -40 * (deck || dk), ry: I.ry - 26 * g, r: -9 * g, a: i ? (k01(t, 5.42, 5.62)) : 1, sh: sheen(t, i ? st[i] : 5.5)}; e.style.zIndex = 10 - i; e.style.filter = deck || dk > .02 ? `brightness(${lerp(1, .72, deck ? 1 : dk)})` : ''; put(e, c);
    if (!i) { if (m < 1 && B0) { const s = lerp(B0.r / 95.4, 1, m), R = lerp(91, 940, inn(k01(t, 5.12, 5.5))); put(e, {x: B0.x - 325, y: B0.y - 737.4, s: lerp(s, 1, m), ry: I.ry * m, rx: I.rx * m}); e.style.transformOrigin = '311px 251.4px'; e.style.clipPath = `circle(${R}px at 311px 251.4px)`; e.style.opacity = k01(t, 5.05, 5.12); } else { e.style.transformOrigin = '50% 50%'; e.style.clipPath = ''; } }
  });
  const tabs = (e, a, z, on) => { if (!show(e, on && t >= a && t < z)) return; const k = back(k01(t, a, a + .34), 1.3); put(e, {...idle(t, .4), y: idle(t, .4).y * .8 - 46 * (1 - k), a: cl(k01(t, a, a + .16)) * (1 - k01(t, z - .16, z)), rx: -60 * (1 - k), sh: sheen(t, a + .1)}); }; tabs(C.tt, 5.52, 9.99, S === 1); tabs(C.td, 11.66, 15.52, S === 2); tabs(C.tc, 15.98, 18.8, S === 2); tabs(C.tf, 19.92, 21.6, S === 3);
  // --- the dev: what the wallet did, line by line
  show(C.ok, 0);
  if (show(C.dev, S === 2 && t >= 11.55 && t < 15.85)) {
    const k = out5(k01(t, 11.55, 11.98)), g = inn(k01(t, 15.36, 15.80)), I = idle(t), kk = 622 / 339; put(C.dev, {...I, x: -640 * (1 - k) - 780 * g, ry: I.ry + 58 * (1 - k) - 26 * g, r: -9 * g, sh: sheen(t, 11.8)}); const u = C.dev.querySelector('.u'); let P = []; const f = (x0, y0, x1, y1) => `M${x0} ${y0}H${x1}V${y1}H${x0}Z`; ROW.forEach(([y, h, a]) => { const q = out(k01(t, a, a + .30)); q > 0 && P.push(f(0, y * kk, 622 * q, (y + h) * kk)); }); u.style.clipPath = P.length ? `path('${P.join('')}')` : 'inset(100%)';
    const q = k01(t, 14.85, 15.0) * (1 - g); if (show(C.ok, q > 0)) { if (C.ok.parentNode !== C.dev) C.dev.append(C.ok); const pu = 1 + .10 * Math.exp(-(t - 14.85) / .10); Object.assign(C.ok.style, {left: '24px', top: (207.8 - 7) * kk + 'px', width: '574px', height: 34 * kk + 'px', opacity: q, transform: `scale(${pu})`}); }
  }
  // --- who talks about it, and the stamp
  if (show(C.call, S === 2 && t >= 15.5)) {
    const k = back(k01(t, 15.56, 15.98), .9), I = idle(t, 2), s = k01(t, 17.42, 17.6), kk = 622 / 339, hitS = t >= 17.6 ? Math.exp(-(t - 17.6) / .10) : 0; put(C.call, {...I, y: I.y + 900 * (1 - k) + 9 * hitS, rx: I.rx - 24 * (1 - k), r: 1.2 * hitS * Math.sin(t * 80), s: 1 - .02 * hitS, sh: sheen(t, 16)}); C.call.querySelector('.u').style.clipPath = 'inset(100%)'; const [x, y, a, b] = [18.45, 181.5, 140.75, 38.85].map(q => q * kk); if (C.stamp.parentNode !== C.call) C.call.append(C.stamp);
    if (show(C.stamp, s > 0)) { const z = lerp(3.1, 1, inn(s)); Object.assign(C.stamp.style, {left: x - 6 + 'px', top: y - 8 + 'px', width: a + 12 + 'px', height: b + 16 + 'px', transform: `scale(${z}) rotate(${-10 * (1 - s)}deg)`, opacity: cl(s * 2.2), filter: `brightness(${1 + 1.2 * hitS})`}); Object.assign(C.stamp.firstElementChild.style, {left: -(x - 6) + 'px', top: -(y - 8) + 'px', width: '622px'}); }
  }
  // --- the red flag
  if (show(C.flag, S === 3 && t >= 19.5)) { const k = k01(t, 19.52, 19.8), q = t >= 19.8 ? Math.exp(-(t - 19.8) / .11) : 0, I = idle(t); put(C.flag, {ry: I.ry * .5 - 2, rx: I.rx + 40 * (1 - inn(k)), y: I.y - 70 * (1 - k) + 10 * q, z: 900 * (1 - inn(k)) ** 1.2, a: cl(k * 3), r: .8 * q * Math.sin(t * 80), sh: sheen(t, 19.9)}); C.flag.style.boxShadow = `0 0 ${60 + 60 * q}px rgba(255,46,78,${.45 + .4 * q}),0 40px 90px rgba(60,4,20,.45)`; }
  // --- always up to date
  C.pill.forEach((e, i) => { const a = [22.53, 22.88, 23.08][i]; if (!show(e, S === 4 && t >= a && t < 24.95)) return; const k = back(k01(t, a, a + .34), 1.6), g = inn(k01(t, 24.55, 24.85)); e.style.transform = `translate(${6 * Math.sin(t + i * 2)}px,${8 * Math.sin(t * 1.2 + i) + 30 * g}px) scale(${lerp(.6, 1, k)})`; e.style.opacity = cl(k01(t, a, a + .12)) * (1 - g); });
  if (show(C.end, S === 4 && t >= 24.6)) { const k = back(k01(t, 24.62, 25.12), .9), I = idle(t); put(C.end, {y: 560 * (1 - k) + I.y * .6, rx: -34 * (1 - k) + I.rx * .6, ry: (I.ry - 5.5) * .7, sh: sheen(t, 25.2, 1.2)}); C.end.children[1].style.opacity = k01(t, 25.2, 25.5); C.end.children[2].style.opacity = k01(t, 25.45, 25.75); C.end.children[3].style.opacity = k01(t, 25.7, 26); C.end.firstElementChild.style.letterSpacing = lerp(60, 33, out5(k01(t, 24.75, 25.7))) + 'px'; }
  words(t); $('#fade').style.opacity = k01(t, 27.2, 27.48);
}
// the map inside its card: first the whole width, then close to the token she taps
const MAPV = t => { const z = io(k01(t, 2.38, 2.72)), s = lerp(1, 2.35, z), kk = 500 / 364, [x, y] = INFO.at['$ROUTER'], px = x * kk, py = (y - INFO.size['map-top']) * kk; return {s, x: lerp(0, Math.min(0, 215 - px * s), z), y: lerp(-8, 408 - py * s, z), px, py}; };
const MAPAT = t => { const v = MAPV(t); return [40 + v.x + v.px * v.s, 60 + v.y + v.py * v.s, 15.2 * 500 / 364 * v.s]; };
let fx; function FX(x, y, r, k, on, a) { if (!fx) { fx = document.createElement('canvas'); fx.width = W; fx.height = H; fx.style.zIndex = 50; w.append(fx); } const g = fx.getContext('2d'); g.clearRect(0, 0, W, H); if (x == null) return; g.globalAlpha = a; g.strokeStyle = '#ffdda4'; for (let j = 0; j < 2; j++) { const q = cl(k * 1.5 - j * .3); if (q <= 0 || q >= 1) continue; g.globalAlpha = a * (1 - q); g.lineWidth = 7 * (1 - q) + 1; g.beginPath(); g.arc(x, y, r + 130 * out(q), 0, 7); g.stroke(); } g.globalAlpha = a * on; const p = r * .62 * lerp(1.9, 1, io(on)) * (1 - .22 * bump(k, 0, .12, .4)); g.fillStyle = 'rgba(255,255,255,.34)'; g.strokeStyle = 'rgba(255,255,255,.95)'; g.lineWidth = 3; g.beginPath(); g.arc(x, y, p, 0, 7); g.fill(); g.stroke(); }
async function __init() {
  INFO = await (await fetch('img/info.json')).json(); WORDS = await (await fetch('words.json')).json(); for (const p of ['b12', 'b05', 'b07']) Object.assign(T, await (await fetch('/track.' + p + '.json')).json());
  const N = [...new Set(['ROUTER', ...CLOUD.map(c => c[0])])]; await Promise.all(N.map(async n => { SPH[n] = {0: ball(await img(`img/lg/${n}.webp`))}; })); build(); await document.fonts.load('300 40px BC'); await document.fonts.load('400 40px BC'); await Promise.all([...document.images].map(i => i.decode())); return true;
}

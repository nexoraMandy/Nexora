// "One went up the most" (29/12/2026): the token of the NEXORA list that gained the most since the site found it. 26 s, 120 BPM (a beat = 0.5 s); window.__frame(t) draws any instant from the time alone.
//   0 Mandy, a coin over her palm: 62 TOKENS. ONE WENT UP THE MOST. · 3 the five biggest gains climb, one per beat, the first on the drop (5) · 6 $PRISM · 8 its logo is a prism: the price arrives as white light,
//   9 FOUND BY NEXORA, and from 10 it leaves in colours, climbing · 13 the top · 14.5 now · 16 what it is · 18 what NEXORA checked, the red flag too · 22 Mandy, NEXORA
import * as T from '../nexora-cinco/w10-apple/vendor/three.module.js';
const J = async f => (await fetch(f)).json(), D = await J('data.json'), HN = await J('img/hand.json'), W = 1920, H = 1080, c = document.getElementById('c').getContext('2d'), TAU = Math.PI * 2, B = .5, w = D.win;
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (a, b, x) => { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); }, out = x => 1 - Math.pow(1 - cl(x), 4), expo = x => x >= 1 ? 1 : 1 - Math.pow(2, -10 * cl(x)), io = x => { x = cl(x); return x < .5 ? 8 * x ** 4 : 1 - Math.pow(-2 * x + 2, 4) / 2; }, mix = (a, b, k) => a + (b - a) * k;
const back = x => { x = cl(x) - 1; return 1 + 2.3 * x * x * x + 1.3 * x * x; };
await Promise.all(['300 200px BC', '400 60px BC', '600 60px BC', '700 200px BC', '800 200px BC', '400 30px PM'].map(f => document.fonts.load(f)));
const load = async (n, k) => Promise.all(Array.from({length: k}, async (_, i) => { const im = new Image(); im.src = `img/${n}_${String(i + 1).padStart(3, '0')}.webp`; await im.decode(); return im; }));
const [MO, ME] = await Promise.all([load('o', HN.hand.o.length), load('e', HN.hand.e.length)]);
const GOLD = '#ffd6a6', INK = '#f3fff9', SOFT = '#9fd8bf', GR = '#6fe7ad', RED = '#ff7a86', SPEC = ['#ff6b81', '#ffb35c', '#ffe27a', '#4fdc9a', '#4fb8ff', '#8a7bff'];
const usd = v => '$' + (v / 1e3).toFixed(1).replace(/\.0$/, '') + 'K', pct = v => (v < 0 ? '−' : '+') + Math.abs(v).toFixed(0) + '%';
const et = (s, o) => new Date(s * 1000).toLocaleString('en-US', {timeZone: 'America/New_York', ...o}), day = s => et(s, {month: 'short', day: 'numeric'}).toUpperCase(), hour = s => et(s, {hour: 'numeric', minute: '2-digit'});
const kick = t => t < 3 || t >= 8 && t < 10 || t >= 18 && t < 19 || t >= 24.5 ? 0 : Math.exp(-((t % B) * 9));

// ------------------------------------------------ words
function tx(s, x, y, px, o = {}) {
  const a = o.a ?? 1; if (a <= 0) return 0; c.save(); c.globalAlpha *= a; c.translate(x, y); if (o.k) c.scale(o.k, o.k); c.font = `${o.w || 800} ${px}px ${o.f || 'BC'}`; c.letterSpacing = (o.ls || 0) * px + 'px'; c.textAlign = o.al || 'left'; c.textBaseline = 'alphabetic';
  const d = o.al === 'center' ? (o.ls || 0) * px / 2 : 0; if (o.glow) { c.shadowColor = o.glow; c.shadowBlur = o.gb || px * .3; } c.fillStyle = o.c || INK; c.fillText(s, d, 0); const m = c.measureText(s).width; c.restore(); return m;
}
// a line that rises from behind its own baseline, letter after letter
function rise(s, x, y, px, t, t0, o = {}) {
  if (t < t0) return; c.save(); c.font = `${o.w || 800} ${px}px ${o.f || 'BC'}`; c.letterSpacing = (o.ls || 0) * px + 'px'; const m = c.measureText(s).width, x0 = o.al === 'center' ? x - m / 2 : o.al === 'right' ? x - m : x, st = o.st ?? Math.min(.022, .26 / s.length);
  c.beginPath(); c.rect(x0 - px, y - px * 1.02, m + 2 * px, px * 1.27); c.clip(); c.fillStyle = o.c || INK; c.textBaseline = 'alphabetic'; c.globalAlpha *= o.a ?? 1;
  for (let i = 0; i < s.length; i++) { const k = expo((t - t0 - i * st) / .55); if (k <= 0) continue; const xi = x0 + c.measureText(s.slice(0, i + 1)).width - c.measureText(s[i]).width; c.fillText(s[i], xi, y + px * 1.05 * (1 - k)); } c.restore();
}
const mono = (s, x, y, px, a, o = {}) => tx(s, x, y, px, {w: 400, f: 'PM', ls: .16, c: SOFT, a, ...o});
// a number that lands: a little bigger and white at first
function land(s, x, y, px, t, t0, o = {}) { if (t < t0) return; const k = expo((t - t0) / .32), fl = Math.exp(-(t - t0) * 11); tx(s, x, y, px, {...o, k: 1 + .22 * (1 - k), a: (o.a ?? 1) * cl(.3 + (t - t0) * 14)}); if (fl > .03) tx(s, x, y, px, {...o, c: '#fff', glow: null, k: 1 + .22 * (1 - k), a: (o.a ?? 1) * fl}); }

// ------------------------------------------------ the room: one soft light in the green of the network
const grain = new OffscreenCanvas(480, 480); { const g = grain.getContext('2d'), d = g.createImageData(480, 480); let s = 7; for (let i = 0; i < d.data.length; i += 4) { s = (s * 16807) % 2147483647; const v = s % 256; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 11; } g.putImageData(d, 0, 0); }
function room(x, y, r, k, t) {
  c.fillStyle = '#010805'; c.fillRect(0, 0, W, H); let g = c.createRadialGradient(x, y, 0, x, y, r); const a = v => (v * k).toFixed(3);
  g.addColorStop(0, `rgba(46,196,130,${a(.62)})`); g.addColorStop(.22, `rgba(20,128,86,${a(.55)})`); g.addColorStop(.55, `rgba(8,62,43,${a(.55)})`); g.addColorStop(1, 'rgba(1,8,5,0)'); c.fillStyle = g; c.fillRect(0, 0, W, H);
  g = c.createRadialGradient(W / 2, H / 2, 520, W / 2, H / 2, 1240); g.addColorStop(0, 'rgba(0,4,2,0)'); g.addColorStop(1, 'rgba(0,4,2,.72)'); c.fillStyle = g; c.fillRect(0, 0, W, H);
}
function film(t) { const n = Math.floor(t * 30); c.save(); c.globalCompositeOperation = 'overlay'; for (let x = -((n * 137) % 480); x < W; x += 480) for (let y = -((n * 211) % 480); y < H; y += 480) c.drawImage(grain, x, y); c.restore(); }

// ------------------------------------------------ the 3D things, in the pixels of the picture (100 px = 1)
const R = new T.WebGLRenderer({antialias: true, alpha: true, preserveDrawingBuffer: true}); R.setPixelRatio(1); R.setSize(W, H, false); R.setClearColor(0, 0); R.toneMapping = T.NeutralToneMapping; R.toneMappingExposure = 1.02;
const S = new T.Scene(), cam = new T.PerspectiveCamera(20, W / H, 1, 100); cam.position.z = 5.4 / Math.tan(Math.PI / 18); cam.lookAt(0, 0, 0);
{ const e = new T.Scene(), box = (x, y, z, sx, sy, sz, col, k) => { const m = new T.Mesh(new T.BoxGeometry(sx, sy, sz), new T.MeshBasicMaterial({color: new T.Color(col).multiplyScalar(k)})); m.position.set(x, y, z); e.add(m); };
  e.background = new T.Color('#06251a'); box(-6, 5, 5, 5, 1.2, 5, '#ffffff', 7); box(7, 2, 3, .6, 7, 4, '#ffe2bd', 6); box(-7, -2, 1, .5, 5, 5, '#2ec482', 5); box(0, -7, 0, 12, .5, 12, '#0f7a50', 2); box(0, 7, -5, 10, .5, 3, '#ffffff', 3); box(3, 1, 9, 2, .4, .2, '#fff', 5);
  const p = new T.PMREMGenerator(R); S.environment = p.fromScene(e, .03).texture; }
S.add(new T.AmbientLight('#e6fff4', .6)); const key = new T.DirectionalLight('#ffffff', 2.2); key.position.set(-3, 5, 7); S.add(key);
const prof = [[.90, .1], [.915, .14], [.975, .14], [1, .11], [1, -.11], [.975, -.14], [.915, -.14], [.90, -.1]].map(a => new T.Vector2(...a)), body = new T.LatheGeometry(prof.reverse(), 128), face = new T.CircleGeometry(.905, 96), gold = new T.MeshPhysicalMaterial({color: '#f0b06c', metalness: 1, roughness: .22, clearcoat: .6, side: T.DoubleSide});
const ask = document.createElement('canvas'); ask.width = ask.height = 800; { const g = ask.getContext('2d'), r = g.createRadialGradient(400, 330, 40, 400, 400, 420); r.addColorStop(0, '#1d3a30'); r.addColorStop(1, '#07130f'); g.fillStyle = r; g.fillRect(0, 0, 800, 800); g.font = '700 560px BC'; g.textAlign = 'center'; g.fillStyle = '#ffd6a6'; g.fillText('?', 400, 596); }
const COIN = {}; for (const s of ['?', ...D.top.map(k => k.sym)]) {
  const tex = s === '?' ? new T.CanvasTexture(ask) : await new T.TextureLoader().loadAsync(`img/${s}.jpg`); tex.colorSpace = T.SRGBColorSpace; tex.anisotropy = 8;
  const mk = () => new T.MeshPhysicalMaterial({map: tex, roughness: .4, metalness: 0, clearcoat: 1, clearcoatRoughness: .14, envMapIntensity: .5, transparent: true}), g = new T.Group(), rim = gold.clone(), m = mk(), b = new T.Mesh(body, rim), f = new T.Mesh(face, m), q = new T.Mesh(face, m); rim.transparent = true;
  b.rotation.x = Math.PI / 2; f.position.z = .101; q.position.z = -.101; q.rotation.y = Math.PI; g.add(b, f, q); g.visible = false; S.add(g); COIN[s] = {g, m, rim};
}
// the prism of the logo, as an object: glass between white bars (sides as in the logo: 0.49 × 0.454 of the picture)
const PR = new T.Group(); { const a = 1, h = .927, V = [[0, h * 1.12], [-a, -h * .88], [a, -h * .88]].map(p => new T.Vector3(p[0], p[1], 0)), sh = new T.Shape(V.map(v => new T.Vector2(v.x, v.y)));
  const glass = new T.MeshPhysicalMaterial({color: '#9fe8d0', metalness: 0, roughness: .06, transparent: true, opacity: .2, clearcoat: 1, clearcoatRoughness: .03, side: T.DoubleSide, envMapIntensity: 1.5, depthWrite: false}), geo = new T.ExtrudeGeometry(sh, {depth: .62, bevelEnabled: false}); geo.translate(0, 0, -.31); PR.add(new T.Mesh(geo, glass));
  const bar = new T.MeshPhysicalMaterial({color: '#ffffff', emissive: '#dffff2', emissiveIntensity: .55, roughness: .3, transparent: true}), tube = (p, q, r) => { const d = q.clone().sub(p), m = new T.Mesh(new T.CapsuleGeometry(r, d.length(), 8, 20), bar); m.position.copy(p).addScaledVector(d, .5); m.quaternion.setFromUnitVectors(new T.Vector3(0, 1, 0), d.normalize()); PR.add(m); };
  for (const z of [.31, -.31]) for (let i = 0; i < 3; i++) { const o = new T.Vector3(0, 0, z); tube(V[i].clone().add(o), V[(i + 1) % 3].clone().add(o), z > 0 ? .052 : .026); } for (const v of V) tube(v.clone().setZ(.31), v.clone().setZ(-.31), .026);
  PR.userData = {glass, bar}; PR.visible = false; S.add(PR); }
const at = (o, x, y, r, rx = 0, ry = 0, rz = 0) => { o.visible = true; o.position.set((x - W / 2) / 100, (H / 2 - y) / 100, 0); o.scale.setScalar(r / 100); o.rotation.set(rx, ry, rz); };
function coin(s, x, y, r, ry, rx = 0, a = 1) { const k = COIN[s]; at(k.g, x, y, r, rx, ry); k.m.opacity = k.rim.opacity = a; }
function solid() { R.render(S, cam); c.drawImage(R.domElement, 0, 0); S.children.forEach(o => { if (o.isGroup) o.visible = false; }); }
function halo(x, y, r, col, a) { if (a <= 0) return; const g = c.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, `rgba(${col},${a})`); g.addColorStop(.4, `rgba(${col},${a * .35})`); g.addColorStop(1, `rgba(${col},0)`); c.save(); c.globalCompositeOperation = 'screen'; c.fillStyle = g; c.fillRect(x - r, y - r, 2 * r, 2 * r); c.restore(); }

// ------------------------------------------------ Mandy: the site's own clips; the coin follows her palm
function mandy(set, hands, f, ox, oy, k, a = 1) { const i = cl(Math.round(f), 0, set.length - 1); c.save(); c.globalAlpha *= a; c.drawImage(set[i], ox, oy, HN.w * k, HN.h * k); const g = c.createLinearGradient(0, H - 260, 0, H); g.addColorStop(0, 'rgba(1,8,5,0)'); g.addColorStop(1, 'rgba(1,8,5,.82)'); c.fillStyle = g; c.fillRect(0, H - 260, W, 260); c.restore(); const h = hands[i]; return [ox + h[0] * k, oy + h[1] * k]; }

// ------------------------------------------------ the price, as light
const L = D.line, iF = L.findIndex(p => p[0] === w.at), iP = L.findIndex(p => p[0] === w.peakAt), iN = L.length - 1, X0 = 130, X1 = 1545, sx = (X1 - X0) / (L[iN][0] - L[0][0]), px = s => X0 + (s - L[0][0]) * sx, py = v => 872 - v / 1e3 * 6.35, Q = L.map(p => [px(p[0]), py(p[1])]);
const upto = s => { const P = []; let i = 0; while (i < L.length && L[i][0] <= s) P.push(Q[i++]); if (i < L.length && i) { const k = (s - L[i - 1][0]) / (L[i][0] - L[i - 1][0]); P.push([mix(Q[i - 1][0], Q[i][0], k), mix(Q[i - 1][1], Q[i][1], k)]); } return P; };
const path = P => { c.beginPath(); P.forEach((p, i) => i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1])); };
const clock = t => t < 9 ? mix(L[0][0], w.at, io((t - 8.05) / .95)) : t < 10 ? w.at : t < 13 ? mix(w.at, w.peakAt, cl(Math.pow((t - 10) / 3, 1.12))) : t < 13.5 ? w.peakAt : mix(w.peakAt, L[iN][0], sm(13.5, 14.5, t));
const F = Q[iF], view = t => { const k = io((t - 9.95) / 1.9); return {z: mix(2.05, 1, k), fx: mix(F[0], W / 2, k), fy: mix(F[1], H / 2, k), sx: mix(860, W / 2, k), sy: mix(620, H / 2, k)}; }, scr = (v, p) => [v.sx + (p[0] - v.fx) * v.z, v.sy + (p[1] - v.fy) * v.z];
function chart(t, a) {
  const v = view(t), s = clock(t), all = upto(s), P0 = all.filter(p => p[0] <= F[0] + .01), P1 = all.filter(p => p[0] >= F[0] - .01), tip = all[all.length - 1] || Q[0], z = v.z, late = sm(11.4, 12.6, t);
  c.save(); c.globalAlpha *= a; c.translate(v.sx, v.sy); c.scale(z, z); c.translate(-v.fx, -v.fy); c.lineJoin = c.lineCap = 'round';
  // a quiet scale: values on the left, days below
  c.save(); c.globalAlpha *= late; for (const u of [25, 50, 75]) { c.fillStyle = 'rgba(190,240,218,.13)'; c.fillRect(X0, py(u * 1e3), X1 - X0, 1); tx('$' + u + 'K', X0 - 18, py(u * 1e3) + 7, 20, {f: 'PM', w: 400, c: 'rgba(170,220,198,.75)', al: 'right'}); }
  for (let d = Math.ceil((L[0][0] - 5 * 3600) / 86400) * 86400 + 5 * 3600; d < L[iN][0]; d += 86400) tx(day(d + 60), px(d), 928, 20, {f: 'PM', w: 400, ls: .1, c: 'rgba(170,220,198,.75)', al: 'center'}); c.restore();
  // before NEXORA: white light
  if (P0.length > 1) { path(P0); c.strokeStyle = 'rgba(255,255,255,.16)'; c.lineWidth = 13; c.stroke(); c.strokeStyle = `rgba(255,255,255,${mix(.95, .62, late)})`; c.lineWidth = 3.4; c.stroke(); }
  if (P1.length > 1) {      // after it: the same light, open in its colours. The top edge is the price; the ribbon hangs under it
    const bw = 9, open = x => out((x - F[0]) / 130), x1 = tip[0], g = c.createLinearGradient(0, py(85e3), 0, py(8e3)); g.addColorStop(0, 'rgba(79,220,154,.30)'); g.addColorStop(1, 'rgba(79,184,255,0)');
    path(P1); c.lineTo(x1, py(0)); c.lineTo(F[0], py(0)); c.closePath(); c.fillStyle = g; c.fill(); c.save(); c.globalCompositeOperation = 'lighter';
    SPEC.forEach((col, i) => { c.beginPath(); P1.forEach((p, j) => { const y = p[1] + i * bw * open(p[0]); j ? c.lineTo(p[0], y) : c.moveTo(p[0], y); }); for (let j = P1.length - 1; j >= 0; j--) c.lineTo(P1[j][0], P1[j][1] + (i + 1.15) * bw * open(P1[j][0])); c.closePath(); c.fillStyle = col; c.globalAlpha = a * (.62 - i * .055); c.fill(); });
    path(P1); c.globalAlpha = a; c.strokeStyle = 'rgba(160,255,214,.18)'; c.lineWidth = 16; c.stroke(); c.restore(); path(P1); c.strokeStyle = '#fff'; c.lineWidth = 3.6; c.stroke();
  }
  c.restore();
  const q = scr(v, tip), f = scr(v, F), pk = scr(v, Q[iP]); if (t > 8.1 && t < 9 || t > 10) { halo(q[0], q[1], 120 + 50 * kick(t), '215,255,238', .75 * a); c.save(); c.globalAlpha = a; c.fillStyle = '#fff'; c.beginPath(); c.arc(q[0], q[1], 7.5, 0, TAU); c.fill(); c.restore(); }
  // the prism stands where NEXORA found it
  const pop = Math.exp(-Math.max(0, t - 9) * 5) * (t >= 9), r = 62 * z * (1 + .07 * pop); halo(f[0], f[1], 330 * z * .6, '255,214,166', (.16 + .5 * pop) * a);
  at(PR, f[0], f[1] - r * .06, r, -.10, .42 * Math.sin((t - 8) * .9) * sm(8.2, 9, t), 0); PR.userData.glass.opacity = .2 * a; PR.userData.bar.opacity = a;
  return {v, q, f, pk, s};
}

// ------------------------------------------------ the film
const RX = [340, 650, 960, 1270, 1580], ORD = [...D.top].reverse(), BASE = 850, hgt = g => g / D.top[0].gain * 500, WS = D.top[0].sym;
const mark = (a, x = 96, y = 92) => { tx('NEXORA', x, y, 44, {w: 300, ls: .3, a}); c.save(); c.globalAlpha *= a; c.fillStyle = GOLD; c.fillRect(x, y + 14, 60, 2); c.restore(); };
function tick(x, y, r, t, t0, bad) { if (t < t0) return; const k = back((t - t0) / .35), d = cl((t - t0 - .1) / .25); c.save(); c.translate(x, y); c.scale(k, k); c.strokeStyle = bad ? RED : GR; c.fillStyle = bad ? 'rgba(255,90,105,.16)' : 'rgba(61,220,138,.16)'; c.lineWidth = 5; c.beginPath(); c.arc(0, 0, r, 0, TAU); c.fill(); c.stroke(); c.lineWidth = 8; c.lineCap = c.lineJoin = 'round'; c.beginPath();
  if (bad) { c.moveTo(-r * .34, -r * .34); c.lineTo(mix(-r * .34, r * .34, d), mix(-r * .34, r * .34, d)); c.moveTo(r * .34, -r * .34); c.lineTo(mix(r * .34, -r * .34, d), mix(-r * .34, r * .34, d)); } else { c.setLineDash([r * 1.6 * d, 999]); c.moveTo(-r * .42, r * .03); c.lineTo(-r * .1, r * .34); c.lineTo(r * .46, -r * .32); } c.stroke(); c.restore(); }

window.__frame = t => {
  c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.globalCompositeOperation = 'source-over'; c.filter = 'none'; const kk = kick(t);
  if (t < 3.25) {                                                             // 1 · Mandy and the coin nobody named yet
    const go = io((t - 2.72) / .55), dx = -1500 * go; room(1010 + dx * .2, 300, 1250, 1.05, t);
    const p = mandy(MO, HN.hand.o, t * 30, -590 + dx + 10 * t, 74, 1.0), up = Math.sin(Math.PI * cl((t - .55) / .5)), x = p[0] + 6, y0 = p[1] - 158 - 20 * up + 7 * Math.sin(t * 2.6), y = (y0 < 210 ? 210 - 62 * (1 - Math.exp(-(210 - y0) / 62)) : y0) - 900 * Math.pow(cl((t - 2.55) / .5), 2);
    halo(x, y, 380, '255,206,150', .42 * (1 - go)); halo(p[0], p[1] + 4, 150, '255,222,180', .3 * (1 - go)); coin('?', x, y, 128, -.32 + .5 * Math.sin(t * 1.7) + TAU * io((t - .5) / .75), .08); solid();
    c.save(); c.translate(dx * .72, 0); rise(D.listed + ' TOKENS.', 900, 672, 172, t + .8, 0); rise('ONE WENT UP', 900, 838, 172, t, 1); rise('THE MOST.', 900, 1004, 172, t, 1.5, {c: GR}); c.restore(); mark(1 - sm(2.55, 2.75, t), 1606);
  }
  if (t >= 2.72 && t < 6) {                                                 // 2 · the five biggest gains
    const inn = io((t - 2.72) / .55), a = 1; if (t >= 3.25) room(1580, 330, 1500, mix(.55, 1.05, sm(4.95, 5.15, t)) + .1 * kk, t);
    c.save(); c.translate(1500 * (1 - inn), 0); c.globalAlpha = a; mono(`BIGGEST GAINS SINCE NEXORA FOUND THEM`, 96, 92, 27, 1); mono(`TOP 5 OF ${D.listed} ON THE LIST`, 1824, 92, 27, 1, {al: 'right', c: GOLD}); c.fillStyle = 'rgba(190,240,218,.28)'; c.fillRect(96, BASE, 1728, 2);
    ORD.forEach((k, i) => { const t0 = i === 4 ? 5 : 3 + i * B, x = RX[i], up = back((t - t0) / (i === 4 ? .5 : .42)), h = hgt(k.gain) * up, first = i === 4, sp = first && t < 5 ? 0 : 1; if (t < t0) return;
      const g = c.createLinearGradient(0, BASE - h, 0, BASE); if (first) { SPEC.forEach((q, j) => g.addColorStop(j / 5, q)); } else { g.addColorStop(0, 'rgba(111,231,173,.85)'); g.addColorStop(1, 'rgba(111,231,173,.10)'); }
      c.save(); c.globalAlpha *= first ? .92 : .8; c.fillStyle = g; c.beginPath(); c.roundRect(x - 62, BASE - h, 124, h, [62, 62, 0, 0]); c.fill(); c.restore();
      const fl = Math.exp(-(t - t0) * 7); halo(x, BASE - h, first ? 420 : 240, first ? '255,226,190' : '150,255,205', (first ? .35 : .12) + .5 * fl);
      rise('$' + k.sym, x, BASE + 74, first ? 66 : 54, t, t0 + .05, {al: 'center', w: 700}); land(pct(k.gain * cl((t - t0) / .42) ** .5), x, BASE + 154, first ? 88 : 64, t, t0 + .02, {al: 'center', c: first ? GR : INK, w: 800});
      coin(k.sym, x + 1500 * (1 - inn), BASE - h - (first ? 34 : 20), first ? 122 : 92, (1 - expo((t - t0) / .7)) * Math.PI * 2 + .22 * Math.sin(t * 2.2 + i), .06, a); }); c.restore(); solid();
  }
  if (t >= 6 && t < 8.6) {                                                    // 3 · the name; then its coin goes to the place of the chart and leaves only the prism
    const k = expo((t - 6) / .5), mv = io((t - 7.45) / .6), v = view(8), f = scr(v, F), x = mix(mix(1580, 520, k), f[0], mv), y = mix(mix(316, 545, k), f[1] - 4, mv), r = mix(mix(122, 330, k), 62 * v.z / (.49 * .905) * 1.0, mv), a = 1 - sm(7.45, 7.8, t), away = sm(8, 8.45, t);
    room(mix(520, 860, mv), 540, 1300, mix(1.1, .5, mv) + .12 * kk, t); halo(x, y, 640, '255,226,190', .34 * (1 - mv));
    if (t >= 8) { const ch = chart(t, 1); void ch; } coin(WS, x, y, r, (1 - k) * Math.PI * 2 + .3 * Math.sin((t - 6) * 1.6) * (1 - mv), .05 * (1 - mv), 1 - away); if (t >= 8) COIN[WS].g.position.z = -.9; solid();
    c.save(); c.globalAlpha = a; c.translate(-60 * mv, 0); rise('$' + WS, 960, 520, 270, t, 6.14); land(pct(w.gain * expo((t - 6.5) / .7)), 960, 762, 250, t, 6.5, {c: GR, glow: 'rgba(61,220,138,.35)'}); mono(`SINCE NEXORA FOUND IT, ${day(w.at)}`, 966, 838, 29, sm(7, 7.2, t)); mark(1); c.restore();
  }
  if (t >= 8 && t < 16) {                                                   // 4 · the chart
    const a = 1 - sm(15.74, 15.98, t), big = t >= 8.6; if (big) room(mix(860, 1300, sm(10, 13, t)), mix(560, 420, sm(10, 13, t)), 1350, .5 + .22 * sm(10, 10.2, t) + .08 * kk, t);
    const ch = big ? chart(t, a) : (() => { const v = view(t); return {v, f: scr(v, F), q: null}; })(); if (big) solid();
    c.save(); c.globalAlpha = a; mark(sm(8.4, 8.8, t)); mono(`$${WS} · ROBINHOOD CHAIN`, 1824, 92, 27, sm(8.4, 8.8, t), {al: 'right'});
    const [fx, fy] = ch.f, z = ch.v.z, big1 = 1 - sm(9.8, 10, t), lx = fx + 210, ly = fy - 40;
    if (t >= 9 && big1 > 0) { c.save(); c.globalAlpha *= big1; rise('FOUND BY NEXORA', lx, ly - 108, 66, t, 9, {w: 600, c: GOLD}); land(usd(w.v0), lx, ly + 90, 200, t, 9.02, {}); mono(`${day(w.at)} · ${hour(w.at)} ET`, lx + 4, ly + 152, 29, sm(9.3, 9.5, t)); c.restore(); }
    if (big && t > 10.6) { const o = sm(10.7, 11.2, t), y = fy + 62 * z * .84 + 40; tx('FOUND BY NEXORA', fx, y, 28, {w: 600, c: GOLD, al: 'center', ls: .04, a: o}); tx(usd(w.v0), fx, y + 52, 56, {al: 'center', a: o}); }
    if (big && t >= 10 && t < 13) { const P = upto(ch.s), y = P[P.length - 1][1], val = (872 - y) / 6.35 * 1e3, o = sm(10.05, 10.25, t) * (1 - sm(12.88, 13, t)); tx(pct((val / w.v0 - 1) * 100), 96, 292, 190, {c: GR, a: o}); mono('SINCE NEXORA FOUND IT', 100, 346, 27, o); }
    if (t >= 13) { const [x, y] = ch.pk, d = 1 - .45 * sm(14.4, 14.7, t); c.save(); c.globalAlpha *= d; c.strokeStyle = GR; c.lineWidth = 3; c.beginPath(); c.arc(x, y, 13 * back((t - 13) / .3), 0, TAU); c.stroke(); c.restore();
      land(pct(w.max), x - 34, y + 4, 150, t, 13, {al: 'right', c: GR, a: d, glow: 'rgba(0,20,12,.95)', gb: 26}); const s = `TOP ${usd(w.peak)} · ${(w.peak / w.v0).toFixed(1)}x`; mono(s, x - 34, y - 140, 27, d * sm(13.1, 13.25, t), {al: 'right', c: INK}); }
    if (t >= 14.5) { const [x, y] = ch.q; mono('NOW', x + 36, y - 96, 27, sm(14.5, 14.6, t), {c: INK}); land(usd(w.now), x + 34, y - 8, 92, t, 14.5, {}); land(pct(w.gain), x + 34, y + 104, 114, t, 14.75, {c: GR}); mono(`${day(D.read)} · ${hour(D.read)} ET`, x + 36, y + 152, 21, sm(15, 15.2, t), {ls: .04}); }
    c.restore();
  }
  if (t >= 16 && t < 22) {                                                  // 5 · what it is, and what was checked
    const a1 = 1 - sm(17.75, 18, t), a2 = 1 - sm(21.72, 22, t), k = expo((t - 16) / .6), bad = sm(20, 20.2, t); room(mix(1300, mix(520, 330, sm(17.7, 18.1, t)), k), mix(420, 540, k), mix(1350, 1250, k), mix(.72, .85, k) + .08 * kk, t);
    const mv = io((t - 17.6) / .6), x = mix(420, 300, mv), r = mix(250, 180, mv) * mix(.8, 1, k); c.save(); c.globalAlpha = sm(16, 16.2, t); halo(x, 540, 560, '255,226,190', .3 * a2 * sm(16, 16.2, t)); coin(WS, x, 540, r, (1 - k) * Math.PI + .34 * Math.sin((t - 16) * 1.3) + TAU * io((t - 17.6) / .8), .05, a2); solid(); c.restore();
    c.save(); c.globalAlpha = a1; mono('WHAT IT IS, SAYS THE PROJECT', 805, 332, 27, sm(16.05, 16.25, t)); rise('ITS OWN BLOCKCHAIN.', 800, 474, 126, t, 16.05); rise('BUILT TO RESIST', 800, 614, 126, t, 17 - .25); rise('QUANTUM COMPUTERS.', 800, 754, 126, t, 17 - .1, {c: GR}); c.restore();
    c.save(); c.globalAlpha = a2; mono('WHAT NEXORA CHECKED', 594, 262, 27, sm(17.95, 18.15, t)); const row = (i, s, sub, t0, q) => { const y = 402 + i * 212; tick(638, y - 38, 44, t, t0, q); rise(s, 726, y, 100, t, t0, {c: q ? RED : INK}); mono(sub, 730, y + 52, 27, sm(t0 + .25, t0 + .45, t), {ls: .06, c: q ? '#ffc2c8' : SOFT}); };
    row(0, 'THE DEV NEVER SOLD', 'Read on the blockchain, wallet by wallet', 18); row(1, `${w.sellers} REAL SELLERS IN 24 HOURS`, 'It can be sold: the way out is open', 19); row(2, 'RED FLAG: ONLY 4 SERVERS', 'The whole network runs on them, says its site', 20, 1); mark(sm(18, 18.3, t)); c.restore();
  }
  if (t >= 22) {                                                              // 6 · Mandy, NEXORA
    const a = sm(22, 22.22, t), z = expo((t - 22) / .9); room(mix(330, 1010, z), mix(540, 300, z), mix(1250, 1300, z), mix(.85, 1.05, z), t); c.save(); c.globalAlpha = a; const p = mandy(ME, HN.hand.e, (t - 22) * 26, -625 - 90 * (1 - z), 74, 1), x = p[0] + 4, y = p[1] - 158 + 6 * Math.sin(t * 2.4);
    halo(x, y, 420, '255,214,166', .42 * a); coin(WS, x, y, 132 * mix(.7, 1, back((t - 22) / .5)), (1 - expo((t - 22) / 1)) * Math.PI * 2 + .3 * Math.sin(t * 1.5), .06, a); solid();
    rise(`WE FOUND IT AT ${usd(w.v0)}.`, 900, 640, 104, t, 22.05, {w: 600}); tx('NEXORA', 892, 838, 200, {w: 300, ls: .2 + .1 * (1 - expo((t - 22.5) / 1.1)), a: sm(22.5, 22.8, t)}); c.fillStyle = GOLD; c.globalAlpha = a; c.fillRect(900, 878, 300 * expo((t - 23) / .6), 3);
    mono('nexorapons.app', 900, 938, 36, sm(23, 23.25, t), {c: INK, ls: .06}); mono('@nexora_Pons', 1300, 938, 36, sm(23.25, 23.5, t), {c: GOLD, ls: .06}); mono(`Observation, not a recommendation · Values of ${et(D.read, {month: 'short', day: 'numeric'})}, ${hour(D.read)} ET · DEX Screener`, 900, 1010, 18, .85 * sm(23.5, 23.8, t), {ls: .02}); c.restore();
  }
  const fl = (t0, k, d) => t >= t0 ? k * Math.exp(-(t - t0) * d) : 0, f = fl(5, .26, 11) + fl(6, .16, 12) + fl(10, .28, 9) + fl(13, .14, 10); if (f > .01) { c.save(); c.globalCompositeOperation = 'screen'; c.fillStyle = `rgba(200,255,228,${f})`; c.fillRect(0, 0, W, H); c.restore(); }
  film(t); const e = sm(25.45, 25.95, t); if (e) { c.fillStyle = `rgba(0,3,2,${e})`; c.fillRect(0, 0, W, H); }
};
window.__ready = 1;

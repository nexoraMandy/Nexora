// "Scan it. Share it." (28/12/2026): 24 seconds, 120 BPM (a beat = 0.5 s). window.__frame(t) draws any instant from the time alone, so the pieces can be recorded apart.
//   0.0 FOUND A TOKEN ON INK? · 1.0 a phone with the real site: the CA is pasted · 3.9 the real scan of $DAWN (43 s, sped up) · 10.0 PASSED · 11.5 the page of the token, SHARE
//   13.5 the card leaves the phone, turns over (thesis) and back · 18.5 the post with the card · 21.5 SCAN IT. SHARE IT.
import * as T from '../nexora-cinco/w10-apple/vendor/three.module.js';
import {FX} from './ink.glsl.js';
const D = await (await fetch('data.json')).json(), $ = id => document.getElementById(id), W = 1920, H = 1080;
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (a, b, x) => { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); }, expo = x => x >= 1 ? 1 : 1 - Math.pow(2, -10 * cl(x)), back = x => { x = cl(x) - 1; return 1 + 2.2 * x * x * x + 1.2 * x * x; }, mix = (a, b, k) => a + (b - a) * k;
await Promise.all(['800 200px BC', '300 120px BC', '600 50px BC', '700 50px BC', '400 30px PM'].map(f => document.fonts.load(f)));
// ---- the ink
const ink = new T.WebGLRenderer({canvas: $('bg'), antialias: false, preserveDrawingBuffer: true}); ink.setPixelRatio(.5); ink.setSize(W, H, false);
const none = new T.DataTexture(new Uint8Array(4), 1, 1); none.needsUpdate = true;
const U = {t: {value: 0}, hit: {value: 0}, w: {value: none}, wp: {value: 0}, wz: {value: 1}, dim: {value: 0}, warm: {value: 0}}, qs = new T.Scene(), qc = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1);
qs.add(new T.Mesh(new T.PlaneGeometry(2, 2), new T.ShaderMaterial({vertexShader: 'varying vec2 v; void main(){ v = uv; gl_Position = vec4(position.xy, 0., 1.); }', fragmentShader: FX, uniforms: U})));
// ---- the phone and the cards
const R = new T.WebGLRenderer({canvas: $('c1'), antialias: true, alpha: true, preserveDrawingBuffer: true}); R.setPixelRatio(1); R.setSize(W, H, false); R.setClearColor(0, 0); R.toneMapping = T.NeutralToneMapping;
const S = new T.Scene(), cam = new T.PerspectiveCamera(30, W / H, .1, 100); cam.position.set(0, 0, 20); cam.lookAt(0, 0, 0);
{ const e = new T.Scene(), box = (x, y, z, sx, sy, sz, c, k) => { const m = new T.Mesh(new T.BoxGeometry(sx, sy, sz), new T.MeshBasicMaterial({color: new T.Color(c).multiplyScalar(k)})); m.position.set(x, y, z); e.add(m); };
  e.background = new T.Color('#160738'); box(-6, 5, 5, 5, 1.2, 5, '#ffffff', 7); box(7, 2, 3, .6, 7, 4, '#b795ff', 6); box(-7, -2, 1, .5, 5, 5, '#7132f5', 6); box(0, -7, 0, 12, .5, 12, '#5a1fe0', 2.2); box(0, 7, -5, 10, .5, 3, '#ffffff', 3);
  S.environment = new T.PMREMGenerator(R).fromScene(e, .03).texture; }
S.add(new T.AmbientLight('#cbb8ff', .5)); const key = new T.DirectionalLight('#ffffff', 2); key.position.set(-3, 5, 7); S.add(key);
const rr = (w, h, r) => { const s = new T.Shape(), x = -w / 2, y = -h / 2; s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.absarc(x + w - r, y + r, r, -Math.PI / 2, 0); s.lineTo(x + w, y + h - r); s.absarc(x + w - r, y + h - r, r, 0, Math.PI / 2); s.lineTo(x + r, y + h); s.absarc(x + r, y + h - r, r, Math.PI / 2, Math.PI); s.lineTo(x, y + r); s.absarc(x + r, y + r, r, Math.PI, 1.5 * Math.PI); return s; };
const flat = (w, h, r) => { const g = new T.ShapeGeometry(rr(w, h, r), 24), p = g.attributes.position, u = g.attributes.uv; for (let i = 0; i < p.count; i++) u.setXY(i, p.getX(i) / w + .5, p.getY(i) / h + .5); return g; };
const slab = (w, h, r, d, b) => { const g = new T.ExtrudeGeometry(rr(w - 2 * b, h - 2 * b, r - b), {depth: d, bevelEnabled: true, bevelThickness: b, bevelSize: b, bevelSegments: 5, curveSegments: 24}); g.translate(0, 0, -d / 2); return g; };
const PW = 4.2, PH = PW * 844 / 390, phone = new T.Group(), sc = document.createElement('canvas'); sc.width = 975; sc.height = 2110; const sg = sc.getContext('2d'), st = new T.CanvasTexture(sc); st.colorSpace = T.SRGBColorSpace; st.anisotropy = 8;
const steel = new T.MeshPhysicalMaterial({color: '#4a3a86', metalness: 1, roughness: .26, clearcoat: .5}), face = new T.Mesh(flat(PW, PH, .5), new T.MeshBasicMaterial({map: st, toneMapped: false}));
phone.add(new T.Mesh(slab(PW + .34, PH + .34, .67, .3, .09), steel)); const rim = new T.Mesh(flat(PW + .2, PH + .2, .6), new T.MeshBasicMaterial({color: '#05030f'})); rim.position.z = .243; face.position.z = .247; phone.add(rim, face); S.add(phone);
const ld = new T.TextureLoader(), tex = async f => { const x = await ld.loadAsync(f); x.colorSpace = T.SRGBColorSpace; x.anisotropy = 8; return x; }, edge = new T.MeshPhysicalMaterial({color: '#c9b0ff', metalness: 1, roughness: .18, clearcoat: .7});
const CW = 5.9, CH = CW * 1.25, card = async (f, b, s = 1) => { const g = new T.Group(), A = new T.Mesh(flat(CW, CH, .3), new T.MeshBasicMaterial({map: await tex(f), toneMapped: false})), Z = new T.Mesh(flat(CW, CH, .3), new T.MeshBasicMaterial({map: b ? await tex(b) : A.material.map, toneMapped: false})); A.position.z = .057; Z.position.z = -.057; Z.rotation.y = Math.PI; g.add(new T.Mesh(slab(CW + .05, CH + .05, .325, .05, .025), edge), A, Z); g.scale.setScalar(s); S.add(g); return g; };
// a stripe of light that runs over a card when it moves
const gm = () => new T.ShaderMaterial({transparent: true, depthWrite: false, blending: T.AdditiveBlending, uniforms: {k: {value: -1}, a: {value: .5}}, vertexShader: 'varying vec2 v; void main(){ v = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: 'varying vec2 v; uniform float k, a; void main(){ float d = v.x * .8 + v.y * .35 - k; gl_FragColor = vec4(vec3(.95, .85, 1.) * (exp(-d * d * 90.) * .55 + exp(-d * d * 900.) * .35) * a, 1.); }'});
const main = await card('img/front.jpg', 'img/back.jpg'), g1 = new T.Mesh(flat(CW, CH, .3), gm()), g2 = new T.Mesh(flat(CW, CH, .3), gm()); g1.position.z = .06; g2.position.z = -.06; g2.rotation.y = Math.PI; main.add(g1, g2);
const ring = await Promise.all(D.ring.map(k => card(`img/ring_${k}.jpg`, null, .42)));
// ---- the screen of the phone: the recorded site, and a ring where the finger taps
const cache = new Map(), pic = async (s, i) => { const k = s + i; if (!cache.has(k)) { if (cache.size > 6) cache.delete(cache.keys().next().value); cache.set(k, createImageBitmap(await (await fetch(`site/${s}/${String(i).padStart(5, '0')}.jpg`)).blob())); } return cache.get(k); };
let last = '';
async function screen(s, t) {
  const m = D.site[s], i = Math.round(cl(t * m.fps, 0, m.n - 1)), tp = m.taps.filter(a => Array.isArray(a[1]) && t > a[0] - .25 && t < a[0] + .45)[0], k = s + i + (tp ? t.toFixed(3) : '');
  if (k === last) return; last = k; sg.drawImage(await pic(s, i), 0, 0, 975, 2110);
  if (tp) { const x = tp[1][0] * 2.5, y = tp[1][1] * 2.5, q = (t - tp[0]) / .45, a = sm(-.5, -.05, q); sg.save(); sg.globalAlpha = a * (1 - sm(.25, 1, q)); sg.fillStyle = 'rgba(255,214,166,.55)'; sg.beginPath(); sg.arc(x, y, 58 - 16 * sm(-.3, 0, q), 0, 7); sg.fill(); if (q > 0) { sg.lineWidth = 9 * (1 - q); sg.strokeStyle = '#ffd6a6'; sg.beginPath(); sg.arc(x, y, 46 + 120 * expo(q), 0, 7); sg.stroke(); } sg.restore(); }
  st.needsUpdate = true;
}
const put = (id, o, y = 0, s = 1, bl = 0, x = 0) => { const e = typeof id === 'string' ? $(id) : id; e.style.opacity = o; if (o <= 0) return; e.style.transform = `translate(${x}px,${y}px) scale(${s})`; e.style.filter = bl > .2 ? `blur(${bl.toFixed(1)}px)` : 'none'; };
const word = (id, t, a, z, dx = 0) => { const e = expo((t - a) / .5), o = cl((t - a) * 9) * (1 - sm(z - .22, z, t)); put(id, o, 0, 1 + .05 * (1 - e), 12 * (1 - cl((t - a) * 6)), dx + 70 * (1 - e) - 60 * sm(z - .3, z, t)); };
$('rows').innerHTML = D.rows.map((r, i) => `<div class="t row" id="r${i}" style="left:1010px;top:${352 + i * 128}px"><span class="ck"></span><span class="k">${r[1]}</span><span class="s">${r[2]}</span></div>`).join('');
$('ptx').textContent = D.post; $('a3').textContent = D.ca; $('p2').innerHTML = 'THE NEXORA FILTER<br>STILL UNDER OBSERVATION, NEVER "APPROVED"'; $('ft').textContent = D.foot;
const L1 = 13.5, FLIP = 15.5, FLIP2 = 17.5, POST = 18.5, END = 21.5;
window.__frame = async t => {
  U.t.value = t * .9 + .5 * expo((t - 10) / 1) * (t >= 10) + .8 * expo((t - L1) / 1) * (t >= L1) + .5 * expo((t - FLIP) / .8) * (t >= FLIP) + .5 * expo((t - FLIP2) / .8) * (t >= FLIP2) + .9 * expo((t - END) / 1) * (t >= END); U.hit.value = 1.0001 + .35 + t * .6; U.dim.value = sm(.8, 1.4, t) * .9;
  ink.render(qs, qc);
  // the phone: where it is in each part
  const seg = [[1, 0, -8.6, -4.2, .5, 1.5], [1.55, -4.6, 0, 0, .34, .02], [3.7, -4.6, 0, 0, .27, .01], [4.2, -4.6, .02, .3, .2, 0], [9.8, -4.6, 0, .5, .1, 0], [10.3, -4.6, 0, .1, .26, 0], [11.4, -4.6, 0, 0, .3, 0], [11.9, -4.6, 0, .7, .16, 0], [13.2, -4.6, 0, 1.1, .1, 0], [14.05, -13.6, -.8, -3, .95, .16], [30, -13.6, -.8, -3, .95, .16]];
  let a = seg[0], b = seg[0]; for (let i = 0; i < seg.length; i++) if (seg[i][0] <= t) { a = seg[i]; b = seg[i + 1] || a; } const q = b === a ? 0 : cl((t - a[0]) / (b[0] - a[0])), e = b[0] - a[0] < 1 ? expo(q * 1.05) : q, v = a.map((x, i) => mix(x, b[i], e));
  phone.visible = t > 1 && t < 14.1; phone.position.set(v[1], v[2] + .12 + .05 * Math.sin(t * 1.7), v[3]); phone.rotation.set(.03 * Math.sin(t * 1.3), v[4] + .03 * Math.sin(t * 1.1), v[5]);
  if (phone.visible) await (t < 11.5 ? screen('scan', t < 3.9 ? t - 1 : 2.9 + (t - 3.9)) : screen('token', t < 13.5 ? (t - 11.5) + .35 : 2.35));
  // the card leaves the screen, is held, turns over and comes back
  main.visible = t >= 13.2 && t < 19.1;
  if (main.visible) { const o = expo((t - 13.2) / .85), f1 = sm(FLIP, FLIP + .62, t), f2 = sm(FLIP2, FLIP2 + .62, t), go = sm(POST, POST + .45, t), hop = Math.sin(Math.PI * f1) * (f1 < 1) + Math.sin(Math.PI * f2) * (f2 < 1);
    main.position.set(mix(-4.6, 3.9, o), mix(1.3, .06, o) + .05 * Math.sin(t * 1.9) - go * 2, mix(1.36, 0, o) + 1.6 * hop + 2.2 * Math.sin(Math.PI * cl((t - 13.2) / .7))); main.rotation.set(.05 * Math.sin(t * 1.4), mix(.1, -.16, o) + .06 * Math.sin(t * 1.2) + Math.PI * (f1 + f2) + (1 - o) * .0, .03 * Math.sin(t) * o); main.scale.setScalar(mix(.54, 1.16, o) * (1 - .75 * go));
    const s = x => -0.2 + 1.6 * cl(x); g1.material.uniforms.k.value = t < FLIP2 ? s((t - 13.6) / 1.1) : s((t - FLIP2 - .45) / 1); g2.material.uniforms.k.value = s((t - FLIP - .45) / 1); main.traverse(m => { if (m.material) { m.material.transparent = true; m.material.opacity = 1 - go; } }); }
  // the end: the cards of the other tokens go around
  ring.forEach((g, i) => { g.visible = t >= END - .1; if (!g.visible) return; const k = t - END, o = back((k - .05 * (i % 4)) / .75), side = i < 4 ? -1 : 1, row = i % 4; g.position.set(side * (row % 2 ? 9.1 : 6.75) * o, ((row - 1.5) * 2.6 + .5 + side * (.4 - k * .26)) * mix(.2, 1, o) + .08 * Math.sin(t * 2 + i), -2.4 + (row % 2) * .9); g.rotation.set(.1 * Math.sin(t + i), .34 * Math.sin(t * 1.1 + i * 1.7) + (1 - expo(k / .9)) * 6, .12 * Math.sin(t * .9 + i)); });
  R.render(S, cam);
  // words
  put('q1', cl(t * 10 + .75) * (1 - sm(.85, 1.05, t)), -50 * sm(.8, 1.05, t), 1.12 - .12 * expo(t / .45), 6 * (1 - cl(t * 9 + .4))); put('q2', cl(t * 10 + .75) * (1 - sm(.88, 1.08, t)), -50 * sm(.83, 1.08, t), 1.18 - .18 * expo(t / .5), 6 * (1 - cl(t * 9 + .4)));
  word('a0', t, 1.25, 3.85); word('a1', t, 1.35, 3.88); word('a2', t, 1.5, 3.9); word('a3', t, 2.2, 3.92); if (t < 4) $('a3').textContent = D.ca.slice(0, Math.round(42 * cl((t - 2.2) / .35)));
  word('b0', t, 4, 9.95); word('b1', t, 4.05, 9.95); D.rows.forEach((r, i) => word('r' + i, t, r[0], 9.95 + i * .02));
  const k = t - 10; put('p1', cl(k * 14) * (1 - sm(11.25, 11.45, t)), 0, 1 + .55 * (1 - expo(k / .4)), 14 * (1 - cl(k * 8))); word('p2', t, 10.35, 11.45);
  word('d0', t, 11.6, 13.35); word('d1', t, 11.7, 13.4);
  const fb = t >= FLIP + .3 && t < FLIP2 + .3; $('f1').textContent = fb ? 'THE BACK' : 'YOUR CARD'; $('f2').textContent = fb ? D.back : D.front; { const z0 = t < FLIP + .3 ? [14.0, FLIP + .3] : t < FLIP2 + .3 ? [FLIP + .3, FLIP2 + .3] : [FLIP2 + .3, POST + .1]; word('f1', t, z0[0], z0[1]); word('f2', t, z0[0] + .12, z0[1]); }
  const po = t - POST - .1; put('post', cl(po * 7) * (1 - sm(END - .25, END, t)), 40 * (1 - expo(po / .5)) - 60 * sm(END - .3, END, t), .82 + .18 * back(po / .5) + .008 * po, 8 * (1 - cl(po * 6)));
  put('e1', cl((t - END) * 12), 0, 1 + .4 * (1 - expo((t - END) / .5)), 12 * (1 - cl((t - END) * 7))); put('e2', cl((t - END - .5) * 12), 0, 1 + .4 * (1 - expo((t - END - .5) / .5)), 12 * (1 - cl((t - END - .5) * 7))); put('e3', cl((t - END - 1) * 6), 0, 1); put('e4', cl((t - END - 1.2) * 6), 0, 1);
  put('ft', .9 * sm(1.4, 1.8, t) * (1 - sm(23.5, 23.8, t))); const hit = (a, p) => t >= a ? p * Math.exp(-(t - a) * 7) : 0; $('fl').style.opacity = Math.min(1, .8 * Math.exp(-t * 6) + hit(10, .55) + hit(13.2, .5) + hit(END, .55)); $('bk').style.opacity = sm(23.6, 23.97, t);
};
await window.__frame(0); window.__ready = 1;

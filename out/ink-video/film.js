// "Ink is now on NEXORA" (28/12/2026): ten seconds, 120 BPM (a beat = 0.5 s). window.__frame(t) draws any instant from the time alone, so the pieces can be recorded apart.
//   0.0 a drop of ink falls · 1.0 it lands, the ink floods the screen and bleeds into the word INK · 2.5 the eight biggest tokens of the network, one per beat
//   6.5 every coin goes around: INK IS NOW ON NEXORA · 9.6 black
import * as T from '../nexora-cinco/w10-apple/vendor/three.module.js';
const D = await (await fetch('data.json')).json(), $ = id => document.getElementById(id), W = 1920, H = 1080, LW = 960, LH = 540;
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (a, b, x) => { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); }, out = x => 1 - Math.pow(1 - cl(x), 4), expo = x => x >= 1 ? 1 : 1 - Math.pow(2, -10 * cl(x)), back = x => { x = cl(x) - 1; return 1 + 2.2 * x * x * x + 1.2 * x * x; };
await document.fonts.load('800 300px BC'); await Promise.all(['300 200px BC', '600 50px BC', '700 50px BC', '400 30px PM'].map(f => document.fonts.load(f)));

// ---------------------------------------------------------------- the ink: a glossy liquid, lit; the word is ink that did not get there
const ink = new T.WebGLRenderer({canvas: $('bg'), antialias: false, preserveDrawingBuffer: true}); ink.setPixelRatio(1); ink.setSize(W, H, false);
const word = document.createElement('canvas'); word.width = 1024; word.height = 576;
{ const g = word.getContext('2d'); g.fillStyle = '#000'; g.fillRect(0, 0, 1024, 576); g.filter = 'blur(5px)'; g.fillStyle = '#fff'; g.font = '800 430px BC'; g.textAlign = 'center'; g.textBaseline = 'alphabetic'; g.fillText('INK', 512, 436); }
const wt = new T.CanvasTexture(word), U = {t: {value: 0}, hit: {value: 0}, w: {value: wt}, wp: {value: 0}, wz: {value: 1}, dim: {value: 0}, warm: {value: 0}};
const FX = `precision highp float; varying vec2 v; uniform float t, hit, wp, wz, dim; uniform sampler2D w;
float h1(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float n(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * f * (f * (f * 6. - 15.) + 10.); return mix(mix(h1(i), h1(i + vec2(1, 0)), f.x), mix(h1(i + vec2(0, 1)), h1(i + 1.), f.x), f.y); }
float fb(vec2 p){ float a = .5, s = 0.; for(int i = 0; i < 3; i++){ s += a * n(p); p = mat2(1.6, 1.2, -1.2, 1.6) * p; a *= .44; } return s * 1.06; }
float drop(vec2 p){ float y = mix(.86, 0., pow(clamp(hit, 0., 1.), 2.)), s = .085; vec2 q = p - vec2(0., y); q.y *= q.y > 0. ? mix(.42, .9, step(1., hit)) : 1.; return s - length(q); }
float hgt(vec2 p, float r){ float k = max(hit - 1., 0.); vec2 q = p * 1.5; q += .55 * vec2(fb(q + vec2(0., t * .22)), fb(q + vec2(5.2, 1.3 - t * .18))); float f = fb(q * 1.25 + vec2(t * .12, -t * .1)); float wv = sin(r * 30. - k * 15.) * exp(-r * 1.7) * exp(-k * 1.25) * step(r, k * 4. + .02); return f + .11 * wv; }
void main(){
  vec2 p = (v - .5) * vec2(16. / 9., 1.) * 2.; float r = length(p), k = max(hit - 1., 0.), e = .012;
  float ed = fb(p * 2.6 + 3.) * .55 + fb(p * 7.) * .16, flood = smoothstep(-.015, .03, k * 4.6 - r - ed * smoothstep(0., .25, k) + .1 * step(.0001, k));
  float d = drop(p), body = max(flood, smoothstep(-.004, .004, d) * step(k, 0.));
  float a = hgt(p, r), bx = hgt(p + vec2(e, 0.), r), by = hgt(p + vec2(0., e), r); vec3 N = normalize(vec3((a - bx) * 8., (a - by) * 8., 1. * .42));
  if(k <= 0.){ vec2 c = p - vec2(0., mix(.86, 0., pow(clamp(hit, 0., 1.), 2.))); c /= .085; N = normalize(vec3(c.x, c.y * (c.y > 0. ? .42 : 1.), sqrt(max(0., 1. - dot(c, c) * .8)) + .1)); a = .55; }
  vec3 L1 = normalize(vec3(-.5, .75, .6)), L2 = normalize(vec3(.8, -.2, .5)), V = vec3(0., 0., 1.);
  float df = max(0., dot(N, L1)), s1 = pow(max(0., dot(reflect(-L1, N), V)), 34.), s2 = pow(max(0., dot(reflect(-L2, N), V)), 14.), fr = pow(1. - max(0., N.z), 2.2);
  vec3 c = mix(vec3(.075, .016, .25), vec3(.37, .14, 1.02), smoothstep(.20, .66, a)); c = mix(c, vec3(.49, .25, 1.), df * .42); c += vec3(.62, .45, 1.) * s2 * .30 + vec3(1., .95, 1.) * s1 * .62 + vec3(.55, .3, 1.) * fr * .35;
  vec3 bk = vec3(.02, .004, .06) + vec3(.16, .05, .42) * exp(-r * 1.6) * (.25 + .5 * smoothstep(.2, 1., hit)) * (1. - smoothstep(0., .3, k)); vec3 col = mix(bk, c, body);
  // the word: paper that the ink closes around, its edge bleeding until it settles
  vec2 u = (v - .5) / wz + .5; float b = 1. - clamp(wp, 0., 1.); u += (vec2(fb(p * 5. + 9.), fb(p * 5. + 17.)) - .45) * (.09 * b * b + .0035) + N.xy * .0022; float m = texture2D(w, u).r + (fb(p * 9. + 2.) - .5) * 1.5 * b;
  float wd = smoothstep(.46, .54, m) * step(.0001, wp) * smoothstep(0., .06, k), rim = smoothstep(.16, .5, m) * (1. - wd) * step(.0001, wp);
  col = mix(col, col * .34, rim * .75); col = mix(col, vec3(.985, .965, 1.) - .10 * (1. - df), wd * flood);
  float vg = smoothstep(1.95, .5, r); col *= mix(.42, 1., vg); col = mix(col, col * vec3(.40, .36, .52), dim * smoothstep(.1, 1.3, r + .35)); col += (h1(v * 911. + fract(t)) - .5) / 170.;
  gl_FragColor = vec4(pow(max(col, 0.), vec3(.88)), 1.);
}`;
const lo = new T.WebGLRenderTarget(LW, LH, {type: T.HalfFloatType}), qs = new T.Scene(), qc = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1), VX = 'varying vec2 v; void main(){ v = uv; gl_Position = vec4(position.xy, 0., 1.); }';
const mk = new T.ShaderMaterial({vertexShader: VX, fragmentShader: FX, uniforms: U}); qs.add(new T.Mesh(new T.PlaneGeometry(2, 2), mk));

// ---------------------------------------------------------------- the coins
const R = new T.WebGLRenderer({antialias: true, alpha: true, preserveDrawingBuffer: true}); R.setPixelRatio(1); R.setSize(W, H, false); R.setClearColor(0, 0); R.toneMapping = T.NeutralToneMapping; R.toneMappingExposure = 1.0;
const S = new T.Scene(), cam = new T.PerspectiveCamera(30, W / H, .1, 100);
{ // a room of soft purple lights, only to be reflected
  const e = new T.Scene(), box = (x, y, z, sx, sy, sz, c, k) => { const m = new T.Mesh(new T.BoxGeometry(sx, sy, sz), new T.MeshBasicMaterial({color: new T.Color(c).multiplyScalar(k)})); m.position.set(x, y, z); e.add(m); };
  e.background = new T.Color('#160738'); box(-6, 5, 5, 5, 1.2, 5, '#ffffff', 7); box(7, 2, 3, .6, 7, 4, '#b795ff', 6); box(-7, -2, 1, .5, 5, 5, '#7132f5', 6); box(0, -7, 0, 12, .5, 12, '#5a1fe0', 2.2); box(0, 7, -5, 10, .5, 3, '#ffffff', 3); box(3, 1, 9, 2, .4, .2, '#fff', 5);
  const p = new T.PMREMGenerator(R); S.environment = p.fromScene(e, .03).texture;
}
S.add(new T.AmbientLight('#cbb8ff', .55)); const key = new T.DirectionalLight('#ffffff', 2.1); key.position.set(-3, 5, 7); S.add(key); const rimL = new T.PointLight('#8a55ff', 60, 30); rimL.position.set(4, -2, -3); S.add(rimL);
const prof = [[0, .1], [.90, .1], [.915, .135], [.975, .135], [1, .108], [1, -.108], [.975, -.135], [.915, -.135], [.90, -.1], [0, -.1]].map(a => new T.Vector2(...a)), body = new T.LatheGeometry(prof.slice(1, 9).reverse(), 120), face = new T.CircleGeometry(.905, 96);
const metal = new T.MeshPhysicalMaterial({color: '#b79bff', metalness: 1, roughness: .2, clearcoat: .6, side: T.DoubleSide}), ld = new T.TextureLoader();
const coins = await Promise.all(D.tokens.map(async (k, i) => {
  const tx = await ld.loadAsync(`img/${k.sym}.jpg`); tx.colorSpace = T.SRGBColorSpace; tx.anisotropy = 8;
  const m = new T.MeshPhysicalMaterial({map: tx, roughness: .42, metalness: 0, clearcoat: 1, clearcoatRoughness: .16, envMapIntensity: .55}), g = new T.Group(), b = new T.Mesh(body, metal); b.rotation.x = Math.PI / 2;
  const f = new T.Mesh(face, m), q = new T.Mesh(face, m); f.position.z = .101; q.position.z = -.101; q.rotation.y = Math.PI; g.add(b, f, q); S.add(g); return {g, m, k, i};
}));
const c0 = $('c0').getContext('2d'), c1 = $('c1').getContext('2d'), usd = v => v >= 1e6 ? '$' + (v / 1e6).toFixed(1) + 'M' : '$' + Math.round(v / 1e3) + 'K';
const put = (id, o, y = 0, s = 1, bl = 0, x = 0) => { const e = $(id); e.style.opacity = o; e.style.transform = `translate(${x}px,${y}px) scale(${s})`; e.style.filter = bl > .2 ? `blur(${bl.toFixed(1)}px)` : 'none'; };
const A = 2.5, Z = 6.5, B = .5, N = 8, RAD = 4.9;
function show(split) { c0.clearRect(0, 0, W, H); c1.clearRect(0, 0, W, H); const all = coins.filter(c => c.g.visible);
  if (split) { all.forEach(c => c.g.visible = c.g.position.z < 0); R.render(S, cam); c0.drawImage(R.domElement, 0, 0); all.forEach(c => c.g.visible = c.g.position.z >= 0); R.render(S, cam); c1.drawImage(R.domElement, 0, 0); }
  else if (all.length) { R.render(S, cam); c1.drawImage(R.domElement, 0, 0); } }
window.__frame = t => {
  const k = (t - A) / B, i = Math.floor(k), f = k - i, fin = t - Z;
  U.t.value = t * 1.1 + .7 * out((t - 1) / 1.2) + 1.1 * expo(fin / 1.1) + (t >= A && t < Z ? .16 * (i + expo(f * 1.2)) : t >= Z ? 1.28 : 0); U.hit.value = t < 1 ? cl((t - .02) / .98) * .9999 : 1 + (t - 1);
  U.wp.value = t < 1.05 ? 0 : sm(1.12, 1.8, t) * (1 - sm(2.05, 2.4, t)); U.wz.value = 1 + .045 * (t - 1) + .35 * sm(2.0, 2.4, t); U.dim.value = sm(2.2, 2.7, t);
  if (t >= 2.4) U.wp.value = 0;
  ink.setRenderTarget(null); ink.render(qs, qc);
  coins.forEach(c => c.g.visible = false);
  if (t >= A - .25 && t < Z) {
    // a wheel of coins, one step per beat; the one in front turns once and is named
    const stp = k < 0 ? -1 + expo((t - A + .25) / .5) * .35 : i + -.65 + (i < 0 ? 0 : .65 * expo(f * 1.35)) + (f > .82 && i < N - 1 ? .35 * Math.pow((f - .82) / .18, 2) : 0), rot = stp / N * 2 * Math.PI, inn = out((t - A + .25) / .5);
    cam.position.set(0, .5, 14.2 - .12 * (t - A)); cam.lookAt(0, .02, 3);
    coins.forEach((c, j) => { if (j >= N) return; c.g.visible = true; let a = j / N * 2 * Math.PI - rot; const off = Math.abs(Math.atan2(Math.sin(a), Math.cos(a))); c.g.position.set(Math.sin(a) * RAD * 1.12, .62 - .5 * sm(0, 1.2, off) * 0 - (1 - inn) * 5 + .05 * Math.sin(t * 3 + j * 2), Math.cos(a) * RAD);
      const near = 1 - sm(0, .62, off), sp = j === i ? expo(f * 1.15) : j < i ? 1 : 0; c.g.rotation.set(.03 * Math.sin(t * 2.1 + j), a * .55 + (1 - sp) * Math.PI * 2 * (j >= i ? 1 : 0) + .22 * Math.sin(t * 2.4 + j), 0); c.g.scale.setScalar(.78 + .60 * near + (j === i ? .1 * Math.exp(-f * 7) : 0)); });
    show(0);
  } else if (t >= Z) {
    const o = expo(fin / .9), sp = fin * .42 + 1.9 * o; cam.position.set(0, .2, 17.6 - .2 * fin); cam.lookAt(0, 0, 0);
    coins.forEach((c, j) => { c.g.visible = true; const a = j / coins.length * 2 * Math.PI + sp, rr = 1.2 + 5.5 * back(fin / .75) * (j % 2 ? 1.04 : .96); c.g.position.set(Math.sin(a) * rr * 1.1, -Math.cos(a) * rr * .54 + .02 * o + .08 * Math.sin(t * 2 + j * 1.7), Math.cos(a) * rr * .22); c.g.rotation.set(.06 * Math.sin(t + j), .42 * Math.sin(t * 1.4 + j * 1.3) + (1 - o) * 7, .05 * Math.sin(t * 1.3 + j)); c.g.scale.setScalar((c.i < N ? .84 : .74) * out(fin / .3 + .2)); });
    show(1);
  } else show(0);
  // words
  const on = t >= A && t < Z; if (on) { const s = coins[i].k, e = expo(f * 1.5); $('sym').textContent = '$' + s.sym; $('val').textContent = usd(s.fdv); const go = f > .86 && i < N - 1 ? (f - .86) / .14 : 0; put('sym', cl(f * 9) * (1 - go), 34 * (1 - e) - 20 * go, 1 + .14 * (1 - e), 9 * (1 - cl(f * 6))); put('val', cl((f - .1) * 8) * (1 - go), 24 * (1 - expo((f - .1) * 1.5))); } else { put('sym', 0); put('val', 0); }
  put('top', sm(A, A + .3, t) * (1 - sm(Z - .15, Z, t)), 0); put('src', .9 * sm(A, A + .3, t) * (1 - sm(Z - .15, Z, t)));
  const en = t >= Z ? 1 : 0; put('e1', en * cl(fin * 12), 0, 1 + .5 * (1 - expo(fin / .5)) + .008 * fin, 14 * (1 - cl(fin * 7))); put('e2', cl((fin - .45) * 6), 14 * (1 - out((fin - .45) / .4))); const g3 = fin - .5 - .25; put('e3', cl(g3 * 6), 0, 1 + .06 * (1 - expo(g3 / .7)), 16 * (1 - cl(g3 * 4)));
  $('e3').style.letterSpacing = (.3 + .16 * (1 - expo(g3 / .9))) + 'em'; $('e3').style.textIndent = $('e3').style.letterSpacing;
  $('fl').style.opacity = .9 * Math.exp(-Math.max(0, t - 1) * 7) * (t >= 1) + .6 * Math.exp(-Math.max(0, fin) * 7) * en + .35 * Math.exp(-Math.max(0, g3) * 7) * (g3 >= 0); $('bk').style.opacity = Math.max(1 - sm(0, .12, t), sm(9.6, 9.97, t));
};
window.__ready = 1;

// "Got a CA?" (28/12/2026): a token and a wallet of Ink pasted and read, in the look of ../ink-video. 120 BPM (a beat = 0.5 s); window.__frame(t) draws any instant from the time alone.
//   0.0 the drop · 0.5 GOT A CA? · 1.5 the bar, 2.0 the token is pasted, 2.5 enter · 3.0 six checks, 4.5 PASSED · 6.0 the bar, 6.5 the wallet, 7.0 enter · 7.5 four numbers, 8.5 the score · 10.0 PASTE IT · 12.5 end
import * as T from '../nexora-cinco/w10-apple/vendor/three.module.js';
const D = await (await fetch('data.json')).json(), $ = id => document.getElementById(id), W = 1920, H = 1080, LW = 960, LH = 540;
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (a, b, x) => { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); }, out = x => 1 - Math.pow(1 - cl(x), 4), expo = x => x >= 1 ? 1 : 1 - Math.pow(2, -10 * cl(x)), back = x => { x = cl(x) - 1; return 1 + 2.2 * x * x * x + 1.2 * x * x; };
await document.fonts.load('800 300px BC'); await Promise.all(['300 200px BC', '600 50px BC', '700 50px BC', '400 30px PM'].map(f => document.fonts.load(f)));

// ---------------------------------------------------------------- the ink: a glossy liquid, lit; the word is ink that did not get there
const ink = new T.WebGLRenderer({canvas: $('bg'), antialias: false, preserveDrawingBuffer: true}); ink.setPixelRatio(1); ink.setSize(W, H, false);
const word = document.createElement('canvas'); word.width = 1024; word.height = 576;
{ const g = word.getContext('2d'); g.fillStyle = '#000'; g.fillRect(0, 0, 1024, 576); g.filter = 'blur(5px)'; g.fillStyle = '#fff'; g.font = '800 268px BC'; g.textAlign = 'center'; g.textBaseline = 'alphabetic'; g.fillText('GOT A', 512, 270); g.fillText('CA?', 512, 500); }
const wt = new T.CanvasTexture(word), U = {t: {value: 0}, hit: {value: 0}, w: {value: wt}, wp: {value: 0}, wz: {value: 1}, dim: {value: 0}, rp: {value: 9}};
const FX = `precision highp float; varying vec2 v; uniform float t, hit, wp, wz, dim, rp; uniform sampler2D w;
float h1(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float n(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * f * (f * (f * 6. - 15.) + 10.); return mix(mix(h1(i), h1(i + vec2(1, 0)), f.x), mix(h1(i + vec2(0, 1)), h1(i + 1.), f.x), f.y); }
float fb(vec2 p){ float a = .5, s = 0.; for(int i = 0; i < 3; i++){ s += a * n(p); p = mat2(1.6, 1.2, -1.2, 1.6) * p; a *= .44; } return s * 1.06; }
float drop(vec2 p){ float y = mix(.86, 0., pow(clamp(hit, 0., 1.), 2.)), s = .085; vec2 q = p - vec2(0., y); q.y *= q.y > 0. ? mix(.42, .9, step(1., hit)) : 1.; return s - length(q); }
float hgt(vec2 p, float r){ float k = max(hit - 1., 0.); vec2 q = p * 1.5; q += .55 * vec2(fb(q + vec2(0., t * .22)), fb(q + vec2(5.2, 1.3 - t * .18))); float f = fb(q * 1.25 + vec2(t * .12, -t * .1)); float wv = sin(r * 30. - rp * 15.) * exp(-r * 1.7) * exp(-rp * 1.5) * step(r, rp * 4. + .02); return f + .11 * wv; }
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
// no photo on DEX Screener: the two letters, as on the site
function letters(x) { const c = document.createElement('canvas'); c.width = c.height = 400; const g = c.getContext('2d'), r = g.createRadialGradient(150, 110, 20, 200, 200, 230); r.addColorStop(0, '#7a45ff'); r.addColorStop(1, '#1c0a56'); g.fillStyle = r; g.fillRect(0, 0, 400, 400); g.fillStyle = '#fff'; g.font = '700 190px BC'; g.textAlign = 'center'; g.fillText(x, 200, 266); return new T.CanvasTexture(c); }
const metal = new T.MeshPhysicalMaterial({color: '#b79bff', metalness: 1, roughness: .2, clearcoat: .6, side: T.DoubleSide}), ld = new T.TextureLoader();
const names = [...new Set([...D.orbit.map(o => o[0]), ...D.end])], coins = await Promise.all(names.map(async (sym, i) => {
  const k = {sym}, tx = sym === 'SIPHON' ? letters('SI') : await ld.loadAsync(`img/${sym}.jpg`); tx.colorSpace = T.SRGBColorSpace; tx.anisotropy = 8;
  const m = new T.MeshPhysicalMaterial({map: tx, roughness: .42, metalness: 0, clearcoat: 1, clearcoatRoughness: .16, envMapIntensity: .55}), g = new T.Group(), b = new T.Mesh(body, metal); b.rotation.x = Math.PI / 2;
  const f = new T.Mesh(face, m), q = new T.Mesh(face, m); f.position.z = .101; q.position.z = -.101; q.rotation.y = Math.PI; g.add(b, f, q); S.add(g); return {g, m, k, i};
}));
// the wallet: a drop of ink that never stops moving
const bg = new T.IcosahedronGeometry(1, 40), base = bg.attributes.position.array.slice(), blob = new T.Mesh(bg, new T.MeshPhysicalMaterial({color: '#5a22ea', roughness: .16, metalness: .1, clearcoat: 1, clearcoatRoughness: .08, envMapIntensity: 1.15, emissive: '#2a0a86', emissiveIntensity: .55})); S.add(blob);
function wobble(t, k) { const a = bg.attributes.position.array; for (let i = 0; i < a.length; i += 3) { const x = base[i], y = base[i + 1], z = base[i + 2], r = 1 + k * (.5 * Math.sin(x * 2.3 + t * 2.1) * Math.cos(y * 2.7 - t * 1.6) + .35 * Math.sin(z * 3.1 + y * 1.9 + t * 2.6) + .2 * Math.sin(x * 5 - t * 3.1)); a[i] = x * r; a[i + 1] = y * r; a[i + 2] = z * r; } bg.attributes.position.needsUpdate = true; bg.computeVertexNormals(); }

const c0 = $('c0').getContext('2d'), c1 = $('c1').getContext('2d'), hud = $('hud').getContext('2d'), ov = $('over').getContext('2d'), CX = 960, CY = 424, TAU = Math.PI * 2;
const put = (id, o, y = 0, s = 1, bl = 0, x = 0) => { const e = typeof id === 'string' ? $(id) : id; e.style.opacity = o; e.style.transform = `translate(${x}px,${y}px) scale(${s})`; e.style.filter = bl > .2 ? `blur(${bl.toFixed(1)}px)` : 'none'; };
const OK = '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="11" fill="#5dffa8"/><path d="M6.8 12.4 10.500 16 17.300 8.600" fill="none" stroke="#0b2b1c" stroke-width="2.9" stroke-linecap="round" stroke-linejoin="round"/></svg>';
// the tags beside the coin: left, right, left, right…
const row = (list, ys, ok) => list.map(([v, l], i) => { const e = document.createElement('div'), left = i % 2 === 0; e.className = 'tag ' + (left ? 'lf' : 'rt'); e.innerHTML = `<b>${v}</b><span>${ok ? OK : ''}${l}</span>`; e.style.top = CY + ys[i >> 1] - 78 + 'px'; if (left) e.style.right = W - 598 + 'px'; else e.style.left = '1322px'; $('ui').appendChild(e); return {e, left, y: ys[i >> 1]}; });
const YS = [-218, 0, 218], tags = row(D.checks, YS, 1), nums = row(D.stats, [-120, 120], 0);
const gains = D.orbit.map(([, g]) => { const e = document.createElement('div'); e.className = 'gain'; e.textContent = g; $('ui').appendChild(e); return e; });
const byName = Object.fromEntries(coins.map(c => [c.k.sym, c])), PX = 2 * Math.tan(15 * Math.PI / 180) / H, hx = '0123456789abcdef', rnd = n => { const x = Math.sin(n * 127.1) * 43758.5453; return x - Math.floor(x); };
const at = (x, y, z = 0, d = 16) => [(x - W / 2) * PX * d, (H / 2 - y) * PX * d, z];            // a point of the screen, for a camera 16 away
function draw(ctx, list) { coins.forEach(c => c.g.visible = false); blob.visible = false; if (!list.length) return; list.forEach(o => o.visible = true); R.render(S, cam); ctx.drawImage(R.domElement, 0, 0); }
function glow(g, w, col, b) { g.lineWidth = w; g.strokeStyle = col; g.shadowColor = 'rgba(160,110,255,.95)'; g.shadowBlur = b; g.stroke(); g.shadowBlur = 0; }

// ---- the bar: it opens, the address lands, enter closes it into the coin
function bar(t, a, ca, kind) {
  const b = t - a, on = b >= 0 && b < 1.24, inn = expo(b / .42), pas = b - .5, ent = b - 1, w = ent < 0 ? 1440 * (.25 + .75 * inn) : 1440 + (168 - 1440) * sm(0, .15, ent), h = 168, e = $('bar');
  if (!on) return 0;
  const jolt = pas >= 0 ? Math.exp(-pas * 13) : 0; e.style.width = w + 'px'; e.style.opacity = cl(b * 9) * (1 - sm(.13, .22, ent)); e.style.transform = `translate(-50%,${-84 + 7 * jolt - (540 - CY) * sm(.02, .2, ent)}px) scale(${(1 + .05 * jolt) * (1 + .9 * sm(.1, .22, ent))})`;
  let x; if (pas < 0) x = `<span class="d">Paste a CA</span>${(b * 2.4) % 1 < .6 ? '<i></i>' : ''}`;
  else { const n = Math.floor(cl(pas / .2) * 42); x = [...ca].map((c, i) => i > n ? '' : i > n - 9 && pas < .3 ? `<span class="g">${hx[Math.floor(rnd(i * 7 + Math.floor(pas * 60)) * 16)]}</span>` : c).join(''); }
  $('ca').innerHTML = x; $('ca').style.opacity = 1 - sm(0, .07, ent); $('go').style.transform = `scale(${1 - .18 * Math.exp(-Math.abs(ent + .02) * 16)})`; $('go').style.opacity = 1 - sm(.08, .16, ent);
  $('lab').textContent = kind; put('lab', cl((b - .06) * 7) * (1 - sm(0, .12, ent)), 60 + 16 * (1 - inn));
  for (const [i, k] of [[0, 'k1'], [1, 'k2']]) { const d = Math.max(0, 1 - Math.abs(pas - .02 + (i ? 0 : .06)) / .11), y = 12 * d + 30 * (1 - expo((b - .1 - i * .05) / .3)); $(k).style.boxShadow = `0 ${14 - 11 * d}px 0 rgba(24,6,80,.95),0 ${30 - 16 * d}px 50px rgba(60,20,180,.8),inset 0 2px 0 rgba(255,255,255,.35)`; put(k, cl((b - .1 - i * .05) * 8) * (1 - sm(-.12, .02, ent)), y); $(k).style.filter = d > .05 ? `brightness(${1 + .55 * d})` : 'none'; }
  return 1;
}
const P1 = 1.5, P2 = 6, C0 = 3, V = 4.5, N0 = 7.5, SC = 8.5, Z = 10, END = 12.5, HITS = [.5, 2, 2.5, V, 6.5, 7, SC, Z];
window.__frame = t => {
  const fin = t - Z, last = HITS.filter(h => t >= h).pop(); ov.clearRect(0, 0, W, H); hud.clearRect(0, 0, W, H); c0.clearRect(0, 0, W, H); c1.clearRect(0, 0, W, H);
  U.t.value = t * 1.1 + HITS.reduce((s, h) => s + (t >= h ? (h === .5 || h === Z ? .9 : .32) * expo((t - h) / .9) : 0), 0); U.rp.value = last === undefined ? 9 : t - last;
  U.hit.value = t < .5 ? cl((t + .06) / .56) * .9999 : 1 + (t - .5) * 1.25; U.wp.value = t < .54 || t > 1.62 ? 0 : sm(.56, .98, t) * (1 - sm(1.36, 1.6, t)); U.wz.value = 1 + .05 * (t - .5) + .35 * sm(1.34, 1.6, t); U.dim.value = sm(1.4, 1.9, t);
  ink.setRenderTarget(null); ink.render(qs, qc);
  for (const e of $('ui').children) e.style.opacity = 0; ['top', 'e1', 'e2', 'e3'].forEach(i => put(i, 0)); draw(c1, []);
  cam.position.set(0, 0, 16); cam.lookAt(0, 0, 0);
  bar(t, P1, D.token.ca, 'A TOKEN') || bar(t, P2, D.wallet.ca, 'A WALLET');

  // ---- the token
  const a = t - (P1 + 1.1), bye = sm(P2 - .16, P2 + .1, t);
  if (a >= 0 && bye < 1) {
    const c = byName[D.token.sym], pop = back(a / .42), v = t - V, r0 = 258, hit = v >= 0 ? Math.exp(-v * 7) : 0, sc = (1.62 + .16 * hit) * pop * (1 - .4 * bye), n = D.checks.length;
    c.g.position.set(...at(CX, CY)); c.g.scale.setScalar(sc * 1.05); c.g.rotation.set(.05 * Math.sin(t * 2.1), (1 - expo(a / .75)) * TAU * 1.5 + .3 * Math.sin(t * 1.9) + (v >= 0 ? (1 - expo(v / .7)) * TAU : 0), 0); draw(c1, [c.g]); c1.canvas.style.opacity = 1 - bye;
    hud.save(); hud.globalAlpha = 1 - bye; hud.translate(CX, CY); const g0 = 7 * Math.PI / 180, ring = r0 * (.8 + .2 * expo(a / .5));
    // six pieces of a ring, one per check; the reader turns until the last one is in
    D.checks.forEach((_, i) => { const left = i % 2 === 0, k = i >> 1, mid = (left ? Math.PI + (1 - k) * Math.PI / 3 : (k - 1) * Math.PI / 3), u = t - C0 - i * .25, f = expo(u / .3); hud.lineCap = 'round';
      hud.beginPath(); hud.arc(0, 0, ring, mid - Math.PI / 6 + g0 / 2, mid + Math.PI / 6 - g0 / 2); hud.globalAlpha = (1 - bye) * cl(a * 4); glow(hud, 5, 'rgba(206,184,255,.28)', 0);
      if (u >= 0) { const half = (Math.PI / 6 - g0 / 2) * f; hud.beginPath(); hud.arc(0, 0, ring, mid - half, mid + half); glow(hud, 11 + 8 * Math.exp(-u * 9), '#ffffff', 26); 
        const y = Math.sin(mid) * ring, x = Math.cos(mid) * ring, to = left ? -350 : 350, yy = tags[i].y; hud.beginPath(); hud.moveTo(x + Math.sign(x) * 12, y); hud.lineTo(x + (to - x) * f, y + (yy - y) * f); glow(hud, 2.5, 'rgba(226,210,255,.75)', 10); }
    });
    if (v < .3) { hud.globalAlpha = (1 - bye) * cl(a * 3) * (1 - sm(0, .3, v)); const an = a * 7.4; for (let i = 0; i < 26; i++) { hud.beginPath(); hud.arc(0, 0, ring + 24, an - i * .045, an - i * .045 + .05); hud.lineWidth = 6; hud.strokeStyle = `rgba(190,150,255,${.95 * Math.pow(1 - i / 26, 1.6)})`; hud.stroke(); } }
    if (v >= 0) { const o = Math.exp(-v * 4.5); hud.globalAlpha = o; hud.beginPath(); hud.arc(0, 0, ring + 900 * expo(v / 1.1), 0, TAU); glow(hud, 26 * o + 2, '#cdb0ff', 40); }
    hud.restore();
    // the light that goes over the coin while it is read
    if (v < 0 && a > .2) { const u = ((t - C0 + 1) / .5) % 1, y = CY - 205 + 410 * u; ov.save(); ov.beginPath(); ov.arc(CX, CY, 203, 0, TAU); ov.clip(); const g = ov.createLinearGradient(0, y - 90, 0, y + 8); g.addColorStop(0, 'rgba(160,110,255,0)'); g.addColorStop(.92, 'rgba(190,150,255,.62)'); g.addColorStop(1, 'rgba(255,255,255,.95)'); ov.fillStyle = g; ov.globalCompositeOperation = 'lighter'; ov.fillRect(CX - 210, y - 90, 420, 98); ov.restore(); }
    tags.forEach((q, i) => { const u = t - C0 - i * .25 - .05, e = expo(u / .32); put(q.e, cl(u * 14) * (1 - bye), 0, 1 + .22 * (1 - e), 8 * (1 - cl(u * 9)), (q.left ? 46 : -46) * (1 - e)); q.e.style.transformOrigin = q.left ? '100% 50%' : '0 50%'; });
    $('top').textContent = 'A TOKEN ON INK'; put('top', sm(.2, .5, a) * (1 - bye));
    if (v < 0) { $('big').textContent = '$' + D.token.sym; put('big', cl((a - .1) * 8) * (1 - sm(-.08, 0, v)), 34 * (1 - expo((a - .1) / .4)) - 8, .78); $('sub').textContent = 'READING THE BLOCKCHAIN'; put('sub', sm(.3, .6, a) * (1 - sm(-.08, 0, v)), -6); }
    else { $('big').textContent = 'PASSED'; put('big', cl(v * 16) * (1 - bye), 0, 1 + .75 * (1 - expo(v / .34)) + .014 * v, 16 * (1 - cl(v * 9))); $('sub').textContent = 'THE NEXORA FILTER · STILL UNDER OBSERVATION'; put('sub', cl((v - .2) * 6) * (1 - bye), 4 + 14 * (1 - expo((v - .2) / .4))); }
  } else c1.canvas.style.opacity = 1;

  // ---- the wallet
  const w = t - (P2 + 1.1), out2 = sm(Z - .14, Z, t);
  if (w >= 0 && t < Z) {
    const pop = back(w / .45), sh = t - SC, bump = sh >= 0 ? Math.exp(-sh * 6) : 0, pts = []; wobble(t, .13 + .22 * Math.exp(-w * 4) + .1 * bump); blob.position.set(...at(CX, CY)); blob.scale.setScalar(1.02 * pop * (1 + .1 * bump)); blob.rotation.set(0, t * .5, 0);
    D.orbit.forEach(([sym], i) => { const c = byName[sym], u = w - .12 - i * .09, e = back(u / .5), an = -Math.PI / 2 + i / 5 * TAU + (t - P2) * .16 - .3, x = CX + Math.cos(an) * 262 * e, y = CY + Math.sin(an) * 236 * e; c.g.position.set(...at(x, y)); c.g.scale.setScalar(u > 0 ? .56 * out(u / .3) : .001); c.g.rotation.set(0, (1 - expo(u / .8)) * TAU + .4 * Math.sin(t * 1.7 + i), 0); pts.push([x, y, cl(u * 6), c]);
      const q = t - N0 - i * .1; const up = Math.sin(an) < -.8; gains[i].style.textAlign = up ? 'left' : 'center'; gains[i].style.left = (up ? x + 78 : x - 100) + 'px'; gains[i].style.top = (up ? y - 20 : y + 72) + 'px'; put(gains[i], cl(q * 9) * (1 - out2), 12 * (1 - expo(q / .3))); });
    hud.save(); pts.forEach(([x, y, o], i) => { hud.globalAlpha = o * (1 - out2); hud.beginPath(); hud.moveTo(CX, CY); hud.lineTo(x, y); glow(hud, 3, 'rgba(226,210,255,.65)', 12); const f = (t * 1.1 + i * .2) % 1; hud.beginPath(); hud.arc(CX + (x - CX) * f, CY + (y - CY) * f, 6, 0, TAU); hud.fillStyle = '#fff'; hud.shadowColor = '#b48cff'; hud.shadowBlur = 18; hud.fill(); hud.shadowBlur = 0; });
    if (sh >= 0) { const o = Math.exp(-sh * 4.5); hud.globalAlpha = o; hud.beginPath(); hud.arc(CX, CY, 150 + 900 * expo(sh / 1.1), 0, TAU); glow(hud, 24 * o + 2, '#cdb0ff', 40); } hud.restore();
    draw(c1, [blob, ...pts.map(p => p[3].g)]); c1.canvas.style.opacity = 1 - out2;
    nums.forEach((q, i) => { const u = t - N0 - i * .25, e = expo(u / .32); put(q.e, cl(u * 14) * (1 - out2), 0, 1 + .22 * (1 - e), 8 * (1 - cl(u * 9)), (q.left ? 46 : -46) * (1 - e)); q.e.style.transformOrigin = q.left ? '100% 50%' : '0 50%'; });
    $('top').textContent = 'A WALLET ON INK'; put('top', sm(.2, .5, w) * (1 - out2));
    if (sh < 0) { $('big').textContent = D.wallet.ca.slice(0, 6).replace(/[a-f]/g, x => x.toUpperCase()) + '…' + D.wallet.ca.slice(-4).toUpperCase(); put('big', cl((w - .1) * 8) * (1 - sm(-.08, 0, sh)), 34 * (1 - expo((w - .1) / .4)) - 2, .7); $('sub').textContent = '30 DAYS OF TRADES'; put('sub', sm(.3, .6, w) * (1 - sm(-.08, 0, sh)), -8); }
    else { $('big').textContent = (D.wallet.score * expo(sh / .55)).toFixed(1); put('big', cl(sh * 16) * (1 - out2), 0, 1 + .6 * (1 - expo(sh / .34)) + .012 * sh, 16 * (1 - cl(sh * 9))); $('sub').textContent = 'NEXORA SCORE'; put('sub', cl((sh - .15) * 6) * (1 - out2), 14 * (1 - expo((sh - .15) / .4))); }
  }

  // ---- PASTE IT
  if (t >= Z) {
    c1.canvas.style.opacity = 1; const list = D.end.map(n => byName[n]), o = expo(fin / .9), sp = fin * .42 + 1.9 * o; cam.position.set(0, .2, 17.6 - .2 * fin); cam.lookAt(0, 0, 0);
    list.forEach((c, j) => { const A = j / list.length * TAU + sp, rr = 1.2 + 5.5 * back(fin / .75) * (j % 2 ? 1.04 : .96); c.g.position.set(Math.sin(A) * rr * 1.1, -Math.cos(A) * rr * .56 + .02 * o + .08 * Math.sin(t * 2 + j * 1.7), Math.cos(A) * rr * .22); c.g.rotation.set(.06 * Math.sin(t + j), .42 * Math.sin(t * 1.4 + j * 1.3) + (1 - o) * 7, .05 * Math.sin(t * 1.3 + j)); c.g.scale.setScalar(.78 * out(fin / .3 + .2)); });
    draw(c0, list.filter(c => c.g.position.z < 0).map(c => c.g)); draw(c1, list.filter(c => c.g.position.z >= 0).map(c => c.g));
    put('e1', cl(fin * 12), 0, 1 + .5 * (1 - expo(fin / .5)) + .008 * fin, 14 * (1 - cl(fin * 7))); put('e2', cl((fin - .45) * 6), 14 * (1 - out((fin - .45) / .4))); const g3 = fin - .75; put('e3', cl(g3 * 6), 0, 1 + .06 * (1 - expo(g3 / .7)), 16 * (1 - cl(g3 * 4)));
    $('e3').style.letterSpacing = (.3 + .16 * (1 - expo(g3 / .9))) + 'em'; $('e3').style.textIndent = $('e3').style.letterSpacing;
  }
  $('src').textContent = t < Z ? 'A REAL READING, SPED UP · 28 DEC 2026 · NOT A RECOMMENDATION' : '250,000 $NEXORA OPENS THE SCAN'; put('src', t < Z ? .9 * sm(P1 + 1.2, P1 + 1.6, t) * (1 - out2) : .95 * sm(1.1, 1.5, fin), t < Z ? 0 : -218, t < Z ? 1 : 1.3);
  const fl = (h, k, s = 7) => t >= h ? k * Math.exp(-(t - h) * s) : 0; $('fl').style.opacity = fl(.5, .9) + fl(2, .22, 9) + fl(2.58, .55, 8) + fl(V, .5) + fl(6.5, .22, 9) + fl(7.08, .55, 8) + fl(SC, .45) + fl(Z, .6) + fl(Z + .75, .3); $('bk').style.opacity = Math.max(1 - sm(0, .1, t), sm(END - .4, END - .03, t));
};
window.__ready = 1;

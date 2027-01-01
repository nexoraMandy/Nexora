// HOW I SCORE A WALLET, the storyboard (01/01/2027): eight scenes of one place, drawn from data.json. __scene(n) draws one. Every ball is a wallet (or a trade, in 3 and 4) that was read.
import * as T from '../nexora-cinco/w10-apple/vendor/three.module.js';
const D = await (await fetch('data.json')).json(), $ = document.getElementById('h'), W = 1080, H = 1920;
await Promise.all(['300', '400', '600', '700', '800'].map(w => document.fonts.load(w + ' 60px BC')).concat(document.fonts.load('400 30px PM')));
const rnd = s => () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const NET = {ink: [.50, .30, 1], base: [.20, .46, 1], robinhood: [.08, .78, .44]}, GOLD = [1, .76, .36], RED = [1, .22, .30], V = (x, y, z) => new T.Vector3(x, y, z), cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), TAU = Math.PI * 2;

const R = new T.WebGLRenderer({canvas: document.getElementById('c'), antialias: false, preserveDrawingBuffer: true}); R.setSize(2160, 3840, false); R.autoClear = false;
const cam = new T.PerspectiveCamera(38, W / H, .1, 400), sc = new T.Scene();

// ---------------------------------------------------------------- the space behind: blue light from above, dark at the foot, where the words are
const back = new T.Mesh(new T.PlaneGeometry(2, 2), new T.ShaderMaterial({depthTest: false, depthWrite: false, uniforms: {c: {value: V(.07, .12, .42)}, y: {value: .68}}, vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: `varying vec2 u;uniform vec3 c;uniform float y;
  float h(vec2 p){return fract(sin(dot(p,vec2(12.9,78.2)))*43758.5);}
  void main(){vec2 q=(u-vec2(.5,y))*vec2(.9,1.25);float g=exp(-dot(q,q)*3.2);vec3 k=mix(vec3(.008,.012,.035),c,g*.85);k*=mix(.25,1.,smoothstep(.0,.42,u.y));k+=(h(gl_FragCoord.xy)-.5)/160.;gl_FragColor=vec4(k,1.);}`}));
back.frustumCulled = false; back.renderOrder = -10;

// ---------------------------------------------------------------- the ball of glass: one square each, drawn as a sphere; far or near of the focus it opens into a soft disc
const ballVS = `attribute vec3 c;attribute float r;attribute vec3 k;attribute vec4 s;uniform float fz,ap;varying vec2 q;varying vec3 K;varying vec4 S;varying float E,G;
  void main(){vec4 m=modelViewMatrix*vec4(c,1.);float z=-m.z;float co=ap*abs(z-fz)/z;float R=r*1.06+co;q=position.xy*R/r;E=co/r;G=r/z;K=k;S=s;m.xy+=position.xy*R;gl_Position=projectionMatrix*m;}`;
const ballFS = `varying vec2 q;varying vec3 K;varying vec4 S;varying float E,G;
  float win(vec2 p){vec2 a=abs(p);float e=.02+E*.5;return (1.-smoothstep(.15-e,.15+e,a.x))*(1.-smoothstep(.13-e,.13+e,a.y))*mix(1.,smoothstep(.008,.022+E,a.x)*smoothstep(.008,.022+E,a.y),step(E,.12));}
  void main(){float d=length(q),w=max(fwidth(d)*.9,E);float a=1.-smoothstep(1.-w*.9,1.+w*.9,d);if(a<.003)discard;
    float e=min(d,.999),z=sqrt(1.-e*e),f=pow(1.-z,1.7);vec3 n=vec3(q/max(d,1e-4)*e,z);float l=S.x;
    vec3 deep=K*mix(.035,.30,l),col=mix(deep,K*mix(.16,1.02,l),f*.95+.05);
    col+=K*mix(.05,.55,l)*pow(max(0.,dot(n,normalize(vec3(.25,-.85,.35)))),2.4);                       // light that went through and comes out below
    col+=mix(vec3(.10),vec3(.72,.82,1.),l)*.30*smoothstep(.25,1.,dot(n,normalize(vec3(-.35,.9,.25))))*(1.-f*.6);    // sky above
    col+=vec3(1.)*mix(.16,.95,l)*win((q-vec2(-.33,.46))*mat2(.97,-.24,.24,.97));
    col+=K*l*.5*smoothstep(.80,.99,e);                                                                     // edge
    float g=S.y;col=mix(col,vec3(1.,.80,.44)*1.05,g*smoothstep(.885-w,.905,e)*(1.-smoothstep(.985,1.,e)));
    col*=1./(1.+E*.35);a*=S.z/(1.+E*E*.7);gl_FragColor=vec4(pow(col,vec3(.92))*a,a);}`;
const glowFS = `varying vec2 q;varying vec3 K;varying vec4 S;varying float E,G;void main(){float d=length(q)/4.2;float g=pow(max(0.,1.-d),2.6)*S.w;gl_FragColor=vec4(K*g,0.);}`;
const quad = new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, -1, 0, 1, 1, 0, -1, 1, 0]), PM = {transparent: true, depthTest: false, depthWrite: false, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor};
const U = {fz: {value: 10}, ap: {value: 0}};
function balls(L, order, glow) {
  const P = L.map(o => ({o, z: V(...o.p).applyMatrix4(cam.matrixWorldInverse).z})).sort((a, b) => a.z - b.z).map(x => x.o), n = P.length, g = new T.InstancedBufferGeometry(), c = new Float32Array(n * 3), r = new Float32Array(n), k = new Float32Array(n * 3), s = new Float32Array(n * 4);
  P.forEach((o, i) => { c.set(o.p, i * 3); r[i] = o.r; k.set(o.k, i * 3); s.set([o.l ?? 1, o.g || 0, o.a ?? 1, o.w ?? 0], i * 4); });
  g.setAttribute('position', new T.BufferAttribute(glow ? quad.map(x => x * 4.2) : quad, 3)); for (const [q, a, m] of [['c', c, 3], ['r', r, 1], ['k', k, 3], ['s', s, 4]]) g.setAttribute(q, new T.InstancedBufferAttribute(a, m)); g.instanceCount = n;
  const m = new T.Mesh(g, new T.ShaderMaterial({...PM, uniforms: U, vertexShader: glow ? ballVS.replace('r*1.06+co', 'r') .replace('q=position.xy*R/r', 'q=position.xy') : ballVS, fragmentShader: glow ? glowFS : ballFS})); m.frustumCulled = false; m.renderOrder = order; sc.add(m);
}
// ---------------------------------------------------------------- a thread of light between two places (a ribbon that always faces us), with a soft edge
function thread(pts, col, px, order, f = [1, 1]) {
  const n = pts.length, v = [], q = [], id = [], dir = V(0, 0, 0); pts.forEach((p, i) => { const a = pts[Math.max(0, i - 1)], b = pts[Math.min(n - 1, i + 1)], t = b.clone().sub(a), side = t.cross(cam.position.clone().sub(p)).normalize(), d = p.distanceTo(cam.position) * px / 1900; for (const s of [-1, 1]) { const x = p.clone().addScaledVector(side, s * d); v.push(x.x, x.y, x.z); q.push(s, i / (n - 1)); } if (i) { const k = i * 2; id.push(k - 2, k - 1, k, k - 1, k + 1, k); } });
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(v, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(q, 2)); g.setIndex(id);
  const m = new T.Mesh(g, new T.ShaderMaterial({...PM, side: T.DoubleSide, uniforms: {k: {value: V(...col)}, f: {value: new T.Vector2(...f)}}, vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec2 u;uniform vec3 k;uniform vec2 f;void main(){float x=abs(u.x),e=exp(-x*x*5.)*(1.-x);float c=smoothstep(.34,.12,x);gl_FragColor=vec4((k*e*.55+mix(k,vec3(1.),.45)*c*.9)*mix(f.x,f.y,u.y),0.);}'})); m.frustumCulled = false; m.renderOrder = order; sc.add(m);
}
const ring = (c, r, tilt, spin, a0 = 0, a1 = TAU, n = 160) => Array.from({length: n + 1}, (_, i) => { const a = a0 + (a1 - a0) * i / n; return V(Math.cos(a) * r, 0, Math.sin(a) * r).applyEuler(new T.Euler(tilt, 0, spin)).add(c); });
const arc = (a, b, lift, n = 40) => Array.from({length: n + 1}, (_, i) => { const u = i / n; return a.clone().lerp(b, u).add(V(0, Math.sin(u * Math.PI) * lift, 0)); });
const xy = p => { const v = (p.isVector3 ? p.clone() : V(...p)).project(cam); return [(v.x + 1) / 2 * W, (1 - v.y) / 2 * H]; };
const look = (p, at, fov, fz, ap) => { cam.fov = fov; cam.position.set(...p); cam.up.set(0, 1, 0); cam.lookAt(...at); cam.updateProjectionMatrix(); cam.updateMatrixWorld(); U.fz.value = fz; U.ap.value = ap; };
const hud = s => $.innerHTML = `<div class="lg">NEXORA</div>${s}<div class="ft"><span>READ ON THE CHAIN, DEC 30, 2026</span><span>NOT A BUY SIGNAL</span></div>`, usd = n => '$' + Math.round(n).toLocaleString('en-US'), sh = a => '0x' + a.slice(2, 6).toUpperCase() + '…' + a.slice(-4).toUpperCase();
const stars = (n, seed, far) => { const r = rnd(seed); return Array.from({length: n}, () => ({p: [(r() - .5) * 90, (r() - .5) * 120, -far - r() * 40], r: .03 + r() * .06, k: [.55, .68, 1], l: 1, a: .25 + r() * .5})); };

// ---------------------------------------------------------------- the 6,996 wallets as a galaxy: each one in the colour of its network
const GAL = (() => { const r = rnd(7), L = []; for (const [c, n] of Object.entries(D.nets)) for (let i = 0; i < n; i++) { const u = Math.pow(r(), .62), a = Math.floor(r() * 3) / 3 * TAU + u * 5.2 + (r() + r() + r() - 1.5) * 1.05, q = 1.2 + u * 15; L.push({p: [Math.cos(a) * q, (r() + r() + r() - 1.5) * (1.5 - u) * 1.3, Math.sin(a) * q], r: .045 + Math.pow(r(), 3) * .12, k: NET[c], l: .55 + r() * .45, w: .16}); } return L; })();

const ten = D.ten.slice().sort((a, b) => b.pnl - a.pnl), TENP = [[0, 2.9, 1.4], [-2.45, 1.95, .2], [2.45, 2.05, .1], [-.98, .30, 1.0], [1.25, .15, .8], [-3.0, -.75, -.6], [2.95, -.75, -.4], [-1.75, -2.25, .6], [.30, -1.55, -.6], [2.15, -2.45, .5]].map(p => [p[0] * .97, p[1] * 1.06 + 3.0, p[2]]);
const SC = {
  // 1 · the question: ten wallets that made a fortune, and are not on the map
  1() {
    look([0, .6, 22.5], [0, .05, 0], 38, 21.4, .05); const L = ten.map((w, i) => ({p: TENP[i], r: .62 + (w.pnl - 80000) / 30000 * .26, k: NET.robinhood, l: 1, w: .34}));
    balls(stars(260, 3, 12), 0); balls(L, 3, 1); balls(L, 4);
    hud(ten.map((w, i) => { const [x, y] = xy([TENP[i][0], TENP[i][1] - L[i].r - .12, TENP[i][2]]); return `<div class="lb n" style="left:${x}px;top:${y}px">+${usd(w.pnl)}</div>`; }).join('') + `<div class="t k" style="top:1228px">TEN WALLETS · 30 DAYS · REALIZED</div><div class="t b n" style="top:1272px;font-size:236px">+$951K</div><div class="t m" style="top:1540px">None of them<br>is on my map.</div>`);
  },
  // 2 · Mandy in front of everything that was read
  2() {
    look([0, 15, 25], [0, 1.6, 0], 40, 28, .03); balls(stars(260, 5, 20), 0); balls(GAL, 2, 1); balls(GAL, 3);
    hud(`<div style="position:absolute;left:0;right:0;top:0;height:640px;background:linear-gradient(#04060ff2 30%,#04060f00)"></div><div class="lg">NEXORA</div><div class="t k" style="top:168px">30 DAYS OF TRADES</div><div class="t b" style="top:212px;font-size:210px">${D.read.toLocaleString('en-US')}</div><div class="t k" style="top:424px">WALLETS READ</div><img class="her" src="her.webp" style="left:0;top:838px;width:1080px"><div style="position:absolute;left:0;right:0;bottom:0;height:420px;background:linear-gradient(#04060f00,#04060f 62%)"></div><div style="position:absolute;left:20px;top:1745px;width:300px;height:0"></div><div class="say"><span>“You keep asking how I score a wallet.”</span></div>`);
  },
  // 3 · inside one wallet: every ball is a trade it closed. Lit = it won, dark = it lost
  3() {
    look([0, 1.6, 21], [0, -1.55, 0], 38, 19.6, .12); const o = D.one, c = V(0, 2.0, 0), T3 = o.t, L = [], r = rnd(11);
    T3.forEach(([w, u], i) => { const b = i % 3, a = Math.floor(i / 3) / Math.ceil((T3.length - b) / 3) * TAU + b * .9, q = [2.3, 2.85, 3.4][b], e = new T.Euler([.42, -.30, .12][b], 0, [.30, -.42, .05][b]), p = V(Math.cos(a) * q, 0, Math.sin(a) * q).applyEuler(e).add(c); L.push({p: p.toArray(), r: .15 + Math.min(.20, Math.sqrt(Math.abs(u)) * .0042), k: w ? [.16, .92, .56] : RED, l: w ? 1 : .34, w: w ? .55 : .10}); });
    balls(stars(260, 9, 12), 0); [0, 1, 2].forEach(b => thread(ring(c, [2.3, 2.85, 3.4][b], [.42, -.30, .12][b], [.30, -.42, .05][b]), [.30, .42, 1], 2.2, 1, [.55, .55]));
    const big = {p: c.toArray(), r: 1.55, k: NET.ink, l: 1, w: .30}; balls([big], 2, 1); const bk = L.filter(x => x.p[2] < 0), fr = L.filter(x => x.p[2] >= 0); balls(bk, 3, 1); balls(bk, 4); balls([big], 5); balls(fr, 6, 1); balls(fr, 7);
    hud(`<div class="t k" style="top:1178px">ONE WALLET, OPENED · ${sh(o.a)}</div><div class="t b" style="top:1226px;font-size:190px"><span class="n">${o.w}</span> <span style="font:400 84px BC;color:#8d9ac4">won</span>&nbsp; <span class="r">${o.n - o.w}</span> <span style="font:400 84px BC;color:#8d9ac4">lost</span></div><div class="t s" style="top:1448px;color:#fff;font-weight:600;font-size:60px">The losses stay on the record.</div><div class="say"><span>“I open it, and I look at every trade.”</span></div>`);
  },
  // 4 · the five questions, in words; no weight, no number of any rule
  4() {
    look([0, .6, 17], [0, -.15, 0], 38, 16, .04); const c = V(-2.35, .55, 0), Q = [['DID IT CLOSE?', 'Paper profit does not count'], ['DID IT PAY?', 'What came back for what went in'], ['DOES IT REPEAT?', 'One lucky hit is not a record'], ['WAS IT EARLY?', 'How soon it got there'], ['HOW DOES IT LOSE?', 'Small, or everything at once']];
    balls(stars(260, 13, 12), 0); const big = {p: c.toArray(), r: 1.55, k: NET.ink, l: 1, w: .36}, dots = Q.map((_, i) => V(-.25, 4.35 - i * 1.95, .4)); dots.forEach((d, i) => { const a = c.clone().add(d.clone().sub(c).normalize().multiplyScalar(1.5)); thread(arc(a, d, (2 - i) * -.12), i < 4 ? GOLD : [.3, .42, 1], 3.4, 2, [.25, i < 4 ? 1 : .5]); });
    balls([big], 1, 1); balls([big], 4); const B = dots.map((d, i) => ({p: d.toArray(), r: .20, k: i < 4 ? GOLD : [.3, .42, 1], l: i < 4 ? 1 : .4, w: i < 4 ? .7 : .2})); balls(B, 5, 1); balls(B, 6);
    hud(Q.map(([a, b], i) => { const [x, y] = xy(dots[i]); return `<div style="position:absolute;left:${x + 46}px;top:${y - 52}px;text-align:left;opacity:${i < 4 ? 1 : .5}"><div style="font:700 60px/1 BC">${a}</div><div style="font:400 35px/1.3 BC;color:#b9c6ee;white-space:nowrap">${b}</div></div>`; }).join('') + `<div class="say"><span>“Five questions. Same five for everybody.”</span></div>`);
  },
  // 5 · the answers go into a closed box: what each one weighs stays inside
  5() {
    look([0, 1.0, 20], [0, -.55, 0], 38, 19.2, .05); balls(stars(260, 17, 12), 0);
    const g = new T.Group(), s = 1.55, c = V(0, 1.15, 0), E = new T.Euler(.34, .66, 0), face = (n, k) => { const m = new T.Mesh(new T.PlaneGeometry(2 * s, 2 * s), new T.ShaderMaterial({uniforms: {k: {value: V(...k)}}, vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec2 u;uniform vec3 k;void main(){vec2 a=abs(u-.5)*2.;float e=max(a.x,a.y);vec3 c=mix(vec3(.010,.014,.034),k,.16+.5*pow(u.y,2.2));c+=vec3(.55,.68,1.)*.20*smoothstep(.35,.0,abs(u.x+u.y*.55-.95))*u.y;c+=mix(k,vec3(1.,.8,.45),.55)*smoothstep(.962,.995,e)*1.1;gl_FragColor=vec4(c,1.);}', transparent: true, depthTest: false})); m.position.copy(n).multiplyScalar(s); m.lookAt(n.clone().multiplyScalar(9)); m.renderOrder = 6; g.add(m); };
    face(V(0, 0, 1), [.07, .12, .46]); face(V(-1, 0, 0), [.05, .08, .32]); face(V(0, 1, 0), [.13, .21, .70]); g.position.copy(c); g.setRotationFromEuler(E); sc.add(g); g.updateMatrixWorld(true);
    const In = Array.from({length: 5}, (_, i) => V(-2.7 + i * 1.35, 5.3 - Math.abs(i - 2) * .30, .3)), slot = V(0, 2.75, .2); In.forEach((p, i) => thread(arc(p, slot, .15), GOLD, 3.2, 7, [.9, .12])); const B = In.map(p => ({p: p.toArray(), r: .23, k: GOLD, l: 1, w: .8})); balls(B, 8, 1); balls(B, 9);
    balls([{p: [0, 1.15, 0], r: 2.6, k: [.16, .28, 1], w: .30}], 1, 1);
    hud(`<div class="t k" style="top:1186px">NEXORA SCORE</div><div class="t b g" style="top:1226px;font-size:250px">${D.one.s}</div><div class="t m" style="top:1496px;font-size:68px">What each answer weighs<br>stays in the box.</div><div class="say" style="bottom:128px"><span>“That part is mine.”</span></div>`);
  },
  // 6 · the answer to the first scene: the ten buy in the same second
  6() {
    look([0, .9, 21], [0, -1.0, 0], 38, 20.2, .05); balls(stars(260, 19, 12), 0); const P = ten.map((_, i) => V((i - 4.5) * .78, 1.25 + Math.sin(i * 2.1) * .10, Math.cos(i * 1.7) * .25)), knot = V(0, 4.85, 0);
    P.forEach(p => thread(Array.from({length: 41}, (_, k) => { const u = k / 40, q = knot.clone().lerp(p, u); q.x = knot.x + (p.x - knot.x) * Math.pow(u, .62); return q; }), RED, 3.6, 2, [1, .75]));
    const L = P.map((p, i) => ({p: p.toArray(), r: .345, k: RED, l: .85, w: .36})); balls(L, 3, 1); balls(L, 4); balls([{p: knot.toArray(), r: .17, k: RED, l: 1, w: 1}], 5, 1); balls([{p: knot.toArray(), r: .17, k: RED, l: 1}], 6); back.material.uniforms.c.value.set(.26, .05, .16);
    const ys = xy([0, .55, 0])[1]; hud(`<div class="t" style="top:${ys}px;display:flex;justify-content:space-between;left:58px;right:58px">${ten.map(() => '<span style="font:400 23px PM;color:#ffb4bc">:32</span>').join('')}</div><div class="t k" style="top:${ys + 62}px;color:#ffb4bc">THE SAME TOKEN, THE SAME SECOND</div><div class="lb" style="left:${xy(knot)[0]}px;top:${xy(knot)[1] - 84}px;color:#ffd5d9;font-size:40px">DEC 25 · 08:16:32 UTC</div><div class="t b" style="top:1188px;font-size:176px">Ten wallets.</div><div class="t b r" style="top:1362px;font-size:176px">One move.</div><div class="t s" style="top:1572px;font-size:52px">Great scores. Out anyway.</div><div class="say" style="bottom:128px"><span>“That is not ten signals. It is one.”</span></div>`);
  },
  // 7 · the group: who is left takes a place on the map, and the map is the one of the site
  7() {
    look([0, 0, 24], [0, 0, 0], 38, 20, .30); balls(stars(300, 23, 12), 0); const r = rnd(41), w = D.wallets, L = Array.from({length: 46}, (_, i) => { const a = r() * TAU, q = 4.1 + r() * 2.6, x = w[i]; return {p: [Math.cos(a) * q * .95, 2.0 + Math.sin(a) * q * 1.25, -3 + r() * 9], r: .16 + r() * .22, k: NET[x.c], l: 1, w: .3}; }).filter(o => o.p[1] > -2.6);
    L.forEach(o => { const p = V(...o.p), to = V(0, 2.0, 0), d = to.clone().sub(p).normalize(); thread([0, 1, 2, 3, 4, 5, 6].map(k => p.clone().addScaledVector(d, -k * .22)), o.k, 3.2, 1, [.7, 0]); }); balls(L, 3, 1); balls(L, 4);
    hud(`<div style="position:absolute;left:214px;top:150px;width:652px;height:1110px;border-radius:78px;background:#02030a;padding:13px;box-sizing:border-box;box-shadow:0 0 0 3px #7b90dd,0 0 130px #2c50ff88,0 40px 90px #000"><img src="site.webp" style="width:100%;height:100%;object-fit:cover;object-position:top;border-radius:66px;display:block"></div><div class="t m" style="top:1318px;display:flex;justify-content:center;gap:34px;align-items:baseline;font-size:96px"><span style="color:#8d9ac4">${D.read.toLocaleString('en-US')}</span><span style="color:#56669c">›</span><span style="color:#c4cff0">${D.bar}</span><span style="color:#56669c">›</span><span class="g" style="font-size:172px;font-weight:800">${D.map}</span></div><div class="t s" style="top:1516px;font-size:50px;color:#fff">Read. Good enough. Checked one by one.</div><div class="say" style="bottom:190px"><span>“This is who is left. This is the map.”</span></div>`);
  },
  // 8 · nobody has a fixed chair: one goes dark and leaves, another comes in
  8() {
    look([0, 2.4, 21], [0, -1.35, 0], 38, 16.4, .16); balls(stars(260, 31, 12), 0); const w = D.wallets, r = rnd(37), L = [], off = w.filter(x => x.k !== 'on').length; let k = 0;
    for (const [n, q, y] of [[7, 1.3, 0], [14, 2.35, 0], [21, 3.4, 0], [27, 4.4, 0]]) for (let i = 0; i < n && k < w.length; i++, k++) { const a = i / n * TAU + q * .7, x = w[k], on = x.k === 'on'; L.push({p: [Math.cos(a) * q, 3.0 + Math.sin(a) * q * .52 + (r() - .5) * .5, Math.sin(a) * q * .8 - 2.5], r: .24 + cl((x.s - 65) / 21) * .26, k: NET[x.c], l: on ? 1 : .05, w: on ? .26 : 0}); }
    balls(L, 2, 1); balls(L, 3); const a = V(-1.55, -.55, 4.2), b = V(1.45, .55, 4.0); thread(Array.from({length: 41}, (_, i) => { const u = i / 40; return V(a.x - 2.6 * u, a.y - 1.0 * u * u, a.z + .6 * u); }), [.5, .55, .75], 4, 4, [.75, .0]); thread(Array.from({length: 41}, (_, i) => { const u = i / 40; return V(b.x + 2.5 * (1 - u), b.y + 2.1 * (1 - u) * (1 - u), b.z); }), [.16, .92, .56], 5, 4, [0, 1]);
    const X = [{p: a.toArray(), r: .52, k: NET.robinhood, l: .04, w: 0}, {p: b.toArray(), r: .56, k: NET.robinhood, l: 1, g: 0, w: .5}]; balls(X, 6, 1); balls(X, 7); const A = xy([a.x, a.y - .68, a.z]), Bb = xy([b.x, b.y - .74, b.z]);
    hud(`<div class="lb" style="left:${A[0]}px;top:${A[1]}px;font-size:44px;color:#aab4d6">WENT QUIET · OUT</div><div class="lb n" style="left:${Bb[0]}px;top:${Bb[1]}px;font-size:44px">PROVED IT · IN</div><div class="t m" style="top:1272px;font-size:150px;font-weight:800;display:flex;justify-content:center;gap:70px"><span><span class="n">${w.length - off}</span><i style="display:block;font:400 30px PM;letter-spacing:.14em;color:#a9b8ea">ACTIVE NOW</i></span><span style="color:#8d9ac4">${off}<i style="display:block;font:400 30px PM;letter-spacing:.14em;color:#a9b8ea">OFF, FOR NOW</i></span></div><div class="t s" style="top:1528px;font-size:54px;color:#fff;font-weight:600">A score is a record. Not a promise.</div><div class="say" style="bottom:128px"><span>“Nobody has a fixed chair.”</span></div>`);
  },
};
window.__scene = async n => { while (sc.children.length) { const c = sc.children.pop(); c.geometry?.dispose(); c.material?.dispose(); } back.material = back.material.clone(); back.material.uniforms.c.value = V(.07, .12, .42); sc.add(back); SC[n](); R.clear(); R.render(sc, cam); await Promise.all([...$.querySelectorAll('img')].map(i => i.decode())); };
window.__ready = true;

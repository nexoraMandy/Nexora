// ---- Mandy's mouth (25/12/2026, the owner: "voce tambem fara um trabalho de sincronizar as falas com a boca da mandy para nao ficar estranho").
// No clip of hers has a mouth that talks. When she says something, the shape her mouth has at that instant of the sound is laid on her face, wherever her head is and whatever her hands are doing.
// The shapes, and which one goes with every thirtieth of a second of each recording, in English and in Portuguese: out/mandy-site/lips.py (V.l = data/mandy_lips.json, put in the pack of the page by
// mandy_files.py). Words that are only written move it too, for as long as they appear, with the lips of other lines of hers.
const nxMl = {im: null, on: 0, k: 0, t: 0, w: "", from: 0, cv: null, raf: 0};
const nxMlD = () => { const V = nxMnV(); return V && V.l; };
function nxMlLoad() {
  const L = nxMlD();
  if (!L || nxMl.im) return;
  const im = nxMl.im = new Image();
  im.decoding = "async";
  im.src = L.u;
  (im.decode ? im.decode() : new Promise((r, x) => { im.onload = r; im.onerror = x; })).then(() => { nxMl.ok = 1; }, () => { nxMl.im = null; });
}
const nxMlShape = c => { const n = c.charCodeAt(0); return n - (n > 92 ? 36 : 35); };
// where the mouth is in clip n at second t: [a b x  c d y  red green blue  more light to the right, below] (steps of V.l.k pictures, in small whole numbers: lips.py write)
function nxMlAt(n, t) {
  const L = nxMlD(), c = nxMnV().c[n], T = c && c.m;
  if (!T) return null;
  const f = Math.max(0, Math.min(T.length / 11 - 1.001, t * 30 / L.k)), i = Math.floor(f), k = f - i, o = [];
  for (let j = 0; j < 11; j++) o.push((T[i * 11 + j] * (1 - k) + T[i * 11 + 11 + j] * k) * L.q[j]);
  o[0] += 1; o[4] += 1;
  return o;
}
// something is before her mouth (the cup, a finger), or it is open on its own account (a laugh): 0
function nxMlFree(n, t) {
  let v = 1;
  for (const [a, b] of (nxMnV().c[n] || {}).b || []) v = Math.min(v, Math.max(0, Math.min(1, Math.max(a - t, t - b) / .10)));
  return v;
}
// a voice, or words, begin and end. w: what the recording says, one letter for each picture; "" = the lips of other lines
function nxMlSay(w) {
  const L = nxMlD();
  if (!L) return;
  nxMl.w = w || ""; nxMl.from = w ? 0 : Math.random() * (L.any.length / 30 - 6); nxMl.on = 1; nxMl.end = 0; nxMl.t0 = performance.now();
}
function nxMlEnd() { if (nxMl.on) { nxMl.on = 0; nxMl.end = performance.now(); } }
// now: {i, j, f} the two shapes and how far between them; k = how much of it is there
function nxMlNow(now) {
  const L = nxMlD(), m = nxMl, sp = NXDVM.sp;
  if (!L || !m.ok || !m.on && (!m.end || now - m.end > 140)) return null;
  if (m.on && sp && !sp.done) m.t = (now - sp.t0) / 1000 - (m.w && sp.talking ? Math.min(.3, we.ctx.outputLatency || 0) : 0);
  const w = m.w || L.any, x = Math.max(0, m.w ? m.t * 30 : (m.from + Math.max(0, m.t)) * 30 % (w.length - 1)), i = Math.min(w.length - 1, Math.floor(x)), j = Math.min(w.length - 1, i + 1);
  const I = nxMlShape(w[i]), J = nxMlShape(w[j]), f = x - Math.floor(x), D = L.d || [];
  // d: how far her chin goes down with that mouth (parts of the height of the piece of the sheet)
  return {i: I, j: J, f, d: ((D[I] || 0) * (1 - f) + (D[J] || 0) * f) / 1000, k: m.on ? Math.min(1, (now - m.t0) / 90) : 1 - (now - m.end) / 140};
}
function nxMlDbg() { return {t: +(nxMl.t || 0).toFixed(2), on: nxMl.on, ok: !!nxMl.ok, letters: nxMl.w.length, now: nxMlNow(performance.now()), voice: !!(NXDVM.sp && NXDVM.sp.talking)}; }      // tests
// for the canvas: the way from a point of the picture to the piece of the sheet, and the light there
function nxMlUni(n, t, k) {
  const L = nxMlD(), V = nxMnV(), A = nxMlAt(n, t);
  if (!A) return null;
  const [bx, by, bw, bh] = L.b, cx = bx + bw / 2, cy = by + bh / 2, [a, b, x, c, d, y] = A, D = a * d - b * c, ia = d / D, ib = -b / D, ic = -c / D, id = a / D, ox = cx + x, oy = cy + y;
  return {r0: [ia * V.w / bw, ib * V.h / bw, .5 - (ia * ox + ib * oy) / bw], r1: [ic * V.w / bh, id * V.h / bh, .5 - (ic * ox + id * oy) / bh], g: [A[6], A[7], A[8], k * nxMlFree(n, t)], h: [A[9], A[10]]};
}
const nxMlGl = `uniform sampler2D l;uniform vec3 ra0,ra1,rb0,rb1;uniform vec4 ga,gb,lc;uniform vec2 ls,ha,hb,jd;uniform float lf;
float lm(vec2 q){vec2 d=(q-vec2(LMX,LMY))/vec2(LRX,LRY);float r=pow(pow(abs(d.x),2.4)+pow(abs(d.y),2.4),1./2.4);return 1.-smoothstep(.78,1.,r);}
vec4 lip(vec4 f,vec2 p,vec3 r0,vec3 r1,vec4 g,vec2 h){if(g.a<=0.)return f;vec2 q=vec2(dot(r0,vec3(p,1.)),dot(r1,vec3(p,1.)));if(q.x<=0.||q.x>=1.||q.y<=0.||q.y>=1.)return f;
vec3 c=mix(texture2D(l,(lc.xy+q)*ls).rgb,texture2D(l,(lc.zw+q)*ls).rgb,lf)*g.rgb*(1.+dot(h,q*2.-1.));return vec4(mix(f.rgb,min(c,vec3(f.a)),lm(q)*g.a),f.a);}
// her jaw (28/12/2026, the owner: "O queixo está todo bugado"): the clip under the mouth keeps its lips shut, so the whole lower edge of her face goes down with the shape, as it does on the model; the neck gives way under it, the collar stays
vec2 jw(vec2 p,vec3 r0,vec3 r1,float d){if(d<=0.)return p;vec2 q=vec2(dot(r0,vec3(p,1.)),dot(r1,vec3(p,1.)));float x=abs(q.x-.54),y=q.y;if(y<.15||y>1.25||x>.72)return p;x=d*(1.-.6*smoothstep(.25,.60,x))*(1.-smoothstep(.50,.72,x));
for(int i=0;i<3;i++)y=q.y-x*smoothstep(.15,.82,y)*(1.-smoothstep(.86,1.16,y));return p+(y-q.y)/(r0.x*r1.y-r0.y*r1.x)*vec2(-r0.y,r0.x);}
vec4 her(vec2 p){vec4 A=vec4(0.),B=vec4(0.);if(k<1.)A=lip(one(a,jw(p,ra0,ra1,jd.x)),p,ra0,ra1,ga,ha);if(k>0.)B=lip(one(b,jw(p,rb0,rb1,jd.y)),p,rb0,rb1,gb,hb);return k<=0.?A:k>=1.?B:mix(A,B,k);}`;
// the same for the canvas over the plain video: how far down the edge of her face goes at height y of the piece
const nxMlS = (y, a, b) => (k => k * k * (3 - 2 * k))(Math.max(0, Math.min(1, (y - a) / (b - a))));
const nxMlJaw = y => nxMlS(y, .15, .82) * (1 - nxMlS(y, .86, 1.16));
// ---- without a graphics card the clips are plain video: a small canvas over her face
function nxMlSheet() {                      // the shapes with soft edges, once
  const L = nxMlD(), im = nxMl.im, [, , w, h] = L.b, c = document.createElement("canvas"), x = c.getContext("2d"), m = document.createElement("canvas"), y = m.getContext("2d"), n = Math.ceil(L.n / L.c);
  c.width = w * L.c; c.height = h * n; m.width = w; m.height = h;
  const D = y.createImageData(w, h);
  for (let j = 0, o = 3; j < h; j++) for (let i = 0; i < w; i++, o += 4) { const d = Math.pow(Math.pow(Math.abs(((i + .5) / w - L.m[0]) / L.m[2]), 2.4) + Math.pow(Math.abs(((j + .5) / h - L.m[1]) / L.m[3]), 2.4), 1 / 2.4), k = Math.max(0, Math.min(1, (d - .78) / .22)); D.data[o] = 255 * (1 - k * k * (3 - 2 * k)); }
  y.putImageData(D, 0, 0);
  for (let i = 0; i < L.n; i++) x.drawImage(m, i % L.c * w, Math.floor(i / L.c) * h);
  x.globalCompositeOperation = "source-in";
  x.drawImage(im, 0, 0);
  return c;
}
function nxMlPlain() {
  const L = nxMlD(), m = nxMn, V = nxMnV(), now = performance.now(), s = nxMlNow(now), l = m.L[m.f];
  cancelAnimationFrame(nxMl.raf);
  if (!s && !nxMl.on) { nxMl.cv && nxMl.cv.classList.remove("on"); return; }
  nxMl.raf = requestAnimationFrame(nxMlPlain);
  if (!s || now - (nxMl.pt || 0) < 30) return;
  nxMl.pt = now;
  const [bx, by, bw, bh] = L.b, pad = 44, X = bx - pad, Y = by - pad, W = bw + pad * 2, H = bh + pad * 2;
  if (!nxMl.cv) {
    const c = nxMl.cv = document.createElement("canvas");
    c.className = "nxmn-lip"; c.width = W; c.height = H;
    c.style.cssText = `left:${X / V.w * 100}%;top:${Y / V.h * 100}%;width:${W / V.w * 100}%;height:${H / V.h * 100}%`;
    m.box.appendChild(c);
    nxMl.sh = nxMlSheet();
  }
  const x = nxMl.cv.getContext("2d"), A = nxMlAt(l.name, l.v.currentTime), k = A ? s.k * nxMlFree(l.name, l.v.currentTime) : 0;
  x.setTransform(1, 0, 0, 1, 0, 0);
  x.clearRect(0, 0, W, H);
  nxMl.cv.classList.add("on");
  if (k <= 0) return;
  if (nxMl.lv !== l.v) { nxMl.lv = l.v; nxMl.lt = now; }
  const dn = (s.d || 0) * k * bh, up = Math.min(1, (now - nxMl.lt) / 220);          // up: one clip is giving way to another (the fade of the stylesheet), and the piece of the new one comes with it
  if (dn > .4) {                            // the clip itself, drawn again row by row a little lower, with soft sides
    const c = nxMl.c2 ||= [0, 1].map(() => Object.assign(document.createElement("canvas"), {width: W, height: H})), [p, q] = c.map(e => e.getContext("2d")), cx = bx + bw / 2 + A[2] - X + .04 * bw, cy = by + bh / 2 + A[5] - Y;
    p.clearRect(0, 0, W, H); q.globalCompositeOperation = "source-over"; q.clearRect(0, 0, W, H);
    p.drawImage(l.v, X * l.v.videoWidth / V.w, Y * l.v.videoHeight / V.h, W * l.v.videoWidth / V.w, H * l.v.videoHeight / V.h, 0, 0, W, H);
    for (let y = Math.max(0, Math.floor(cy - .35 * bh)); y < Math.min(H, cy + .70 * bh); y += 2) { const v = (y + 1 - cy) / bh + .5; let z = v; for (let i = 0; i < 3; i++) z = v - dn / bh * nxMlJaw(z); q.drawImage(c[0], 0, Math.max(0, y + (z - v) * bh), W, 2, 0, y, W, 2); }
    const g = q.createLinearGradient(cx - bw * .66, 0, cx + bw * .66, 0);
    for (const [o, a] of [[0, 0], [.20, 1], [.80, 1], [1, 0]]) g.addColorStop(o, `rgba(0,0,0,${a})`);
    q.globalCompositeOperation = "destination-in"; q.fillStyle = g; q.fillRect(0, 0, W, H);
    const e = q.createLinearGradient(0, cy - .34 * bh, 0, cy + .69 * bh);        // and soft above and below, where it did not move
    for (const [o, v] of [[0, 0], [.17, 1], [.88, 1], [1, 0]]) e.addColorStop(o, `rgba(0,0,0,${v})`);
    q.fillStyle = e; q.fillRect(0, 0, W, H);
    x.globalAlpha = up; x.drawImage(c[1], 0, 0);
  }
  x.setTransform(A[0], A[3], A[1], A[4], bx + bw / 2 + A[2] - X, by + bh / 2 + A[5] - Y);
  for (const [i, a] of [[s.i, 1], [s.j, s.f]]) { x.globalAlpha = k * a; x.drawImage(nxMl.sh, i % L.c * bw, Math.floor(i / L.c) * bh, bw, bh, -bw / 2, -bh / 2, bw, bh); }
}

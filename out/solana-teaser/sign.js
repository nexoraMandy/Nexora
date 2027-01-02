// The three bars of Solana: drawn once (the curves of the official sign, 398 by 312), used by the coin, by her eye and by the glass when it goes out. Everything else in this film is amber, black and red; this is the only cold light in it
import {T, PI, M3, mat, col, cvs, ctex} from '/gfx.js';
import {lathe} from '/kit.js';
const BAR = ['M64.6 237.9c2.4-2.4 5.7-3.8 9.2-3.8h317.4c5.8 0 8.7 7 4.6 11.1l-62.7 62.7c-2.4 2.4-5.7 3.8-9.2 3.8H6.5c-5.8 0-8.7-7-4.6-11.1l62.7-62.7z', 'M64.6 3.8C67.1 1.4 70.4 0 73.8 0h317.4c5.8 0 8.7 7 4.6 11.1l-62.7 62.7c-2.4 2.4-5.7 3.8-9.2 3.8H6.5c-5.8 0-8.7-7-4.6-11.1L64.6 3.8z', 'M333.1 120.1c-2.4-2.4-5.7-3.8-9.2-3.8H6.5c-5.8 0-8.7 7-4.6 11.1l62.7 62.7c2.4 2.4 5.7 3.8 9.2 3.8h317.4c5.8 0 8.7-7 4.6-11.1l-62.7-62.7z'];
// draws the sign in the middle of a canvas, w wide; flat: one colour (a mask)
export function sign(c, x, y, w, flat) { const k = w / 397.7; c.save(); c.translate(x - w / 2, y - 311.7 * k / 2); c.scale(k, k); const g = c.createLinearGradient(360.9, -37.5, 141.2, 383.3); g.addColorStop(0, '#00FFA3'); g.addColorStop(1, '#DC1FFF'); c.fillStyle = flat || g; for (const b of BAR) c.fill(new Path2D(b)); c.restore(); }
const lin = t => { t.colorSpace = T.NoColorSpace; return t; };
// light, for a mirror: colour already linear, alpha = how much of the sign is here
export const glow = (() => { const a = cvs(512, 512, c => sign(c, 256, 256, 400)), d = a.getContext('2d').getImageData(0, 0, 512, 512), p = d.data; for (let i = 0; i < p.length; i += 4) for (let j = 0; j < 3; j++) p[i + j] = 255 * (p[i + j] / 255) ** 2.2; a.getContext('2d').putImageData(d, 0, 0); return lin(ctex(a, 8)); })();
// the coin: black enamel in a rim of dark steel, the three bars let into it. Its axis is z; it stands on y = 0
export function coin(R = 1.5) {
  const g = new T.Group(), b = new T.Group(); g.add(b); const steel = mat({c: col(.52, .55, .66), ro: .30, me: .9, sp: 1, many: 2, fs: 'if(abs(oP.y)<.13&&length(oP.xz)>1.45){float a1=atan(oP.z,oP.x),s=sin(a1*110.)*smoothstep(2.6,.8,fwidth(a1*110.));N=normalize(N+vec3(-oP.z,0.,oP.x)*s*.30);A*=.72+.28*s;}'}), h = .13 * R / 1.5;
  const rim = lathe([[1.28, h * .72], [1.30, h], [1.46, h], [1.5, h * .72], [1.5, -h * .72], [1.46, -h], [1.30, -h], [1.28, -h * .72]].map(([r, y]) => [r * R / 1.5, y]), steel, b, 120); rim.rotation.x = PI / 2;
  const tx = ctex(cvs(1024, 1024, c => { c.fillStyle = '#060507'; c.fillRect(0, 0, 1024, 1024); sign(c, 512, 512, 590); }), 16), mk = ctex(cvs(1024, 1024, c => { c.fillStyle = '#000'; c.fillRect(0, 0, 1024, 1024); sign(c, 512, 512, 590, '#fff'); }), 16), u = {sg: {value: tx}, mk: {value: mk}, lit: {value: .10}};
  const face = () => mat({c: col(.012, .011, .016), ro: .20, sp: .30, many: 2, u, fu: 'uniform sampler2D sg,mk;uniform float lit;', fs: 'vec3 s1=pow(texture2D(sg,vU).rgb,vec3(2.2));float k1=texture2D(mk,vU).r;A=mix(A,s1*.95,k1);Ro=mix(Ro,.30,k1);S_=mix(S_,.35,k1);vec2 e1=vec2(dFdx(k1),dFdy(k1));N=normalize(N+vec3(e1.x,e1.y,0.)*1.2);Em=s1*k1*lit;'});
  for (const s of [1, -1]) { const d = M3(new T.CircleGeometry(1.30 * R / 1.5, 96), face(), b); d.position.z = s * h * .74; if (s < 0) d.rotation.y = PI; }
  // spin: how far it has turned; lean: how far it has fallen (0 upright … 1 flat on the table)
  const set = (x, z, spin, lean = 0, way = 0) => { const a = lean * PI / 2; g.position.set(x, 0, z); g.rotation.set(0, way, 0); b.rotation.order = 'YXZ'; b.position.set(0, R * Math.cos(a) + h * Math.sin(a), R * Math.sin(a) * 0); b.rotation.set(-a, spin, 0); };
  return {g, b, u, set, R};
}
// what stays on the glass when the tube is off
export function ghost(w, h) { const u = {m: {value: glow}, k: {value: 0}, rl: {value: 0}}, o = M3(new T.PlaneGeometry(w, h), new T.ShaderMaterial({uniforms: u, transparent: true, depthWrite: false, blending: T.AdditiveBlending, vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'uniform sampler2D m;uniform float k,rl;varying vec2 v;void main(){vec4 s=textureLod(m,v,0.),b=textureLod(m,v,4.5);float l=.72+.28*sin(v.y*420.);gl_FragColor=vec4((s.rgb*s.a*l+b.rgb*b.a*.30)*k,1.);}'})); o.layers.disable(1); o.renderOrder = 6; o.userData = {u}; return o; }

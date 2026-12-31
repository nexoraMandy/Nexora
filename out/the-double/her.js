// Mandy as she is in THE LAST SHOW (../last-show/film.js): overcoat, her light with a size, the camera near her; and what hangs behind her
import {T, H, PI, cl, sg, mix, sm, hash, v3, col, scene, L, F, red, M3} from '/gfx.js';
import {mandy} from '/mandy.js';
import {lights} from '/gfx.js';
const HA = await import('/hands.js'); HA.LEATHER.tan.c = col(.098, .076, .044);
export const M = mandy(); (await import('/wardrobe.js')).wear(M, 'overcoat'); (await import('/drape.js')).drape(M); (await import('/room.js')).room(); const {area} = await import('/area.js');
const P0 = {ex: 1.06, bl: .5, vg: 1, gr: .85, fl: 0, rd: 0, bk: 0, ab: .0022, sp: .92, rn: 0, fg: 0};
export const post = o => { for (const k in P0) F[k].value = o[k] ?? P0[k]; F.ir.value.set(...(o.ir || [.5, .5, 3])); F.ry.value.set(...(o.ry || [.5, .5, 0, 0])); F.sh.value.set((hash(Math.floor(o.t * 24)) - .5) * .0008 + (o.sx || 0), (hash(Math.floor(o.t * 24) + 50) - .5) * .0009 + (o.sy || 0)); };
export const BG = M3(new T.PlaneGeometry(64, 36), new T.ShaderMaterial({uniforms: {m: {value: null}, k: {value: 1}}, depthWrite: false, vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'uniform sampler2D m;uniform float k;varying vec2 v;void main(){gl_FragColor=vec4(texture2D(m,v).rgb*k,1.);}'})); BG.renderOrder = -5; BG.layers.disable(1); BG.frustumCulled = false;
export const N1 = +(new URLSearchParams(location.search).get('nm') || 8), AR = area(N1, {key: .5, low: .25, air: .25});
// k: how strong the lamp is; r: the red edge; g: the warm edge; o.c: the lamp in another colour (fireworks); o.fl: small lights of the set
export const herL = (k = 1, o = {}) => { BG.material.uniforms.k.value = o.bg ?? 1; const who = AR.next(), w = AR.k(who), jr = Math.sqrt((AR.i + .5) / N1) * .07, jx = Math.cos(AR.i * 2.39996) * jr, jy = Math.sin(AR.i * 2.39996) * jr, k1 = Math.min(1, k), a = .85 * k1 * (o.a ?? 1), p = .8 * k1, r_ = red(1.2 * (o.r ?? 1) * (o.rk ?? 1)), g_ = .75 * (o.g ?? 1), q = {...r_, rd: [r_.rd[0], r_.rd[1] + jy, r_.rd[2] + jx], sd: [-.92, .28 + jy, -.4 + jx], sc: [g_, g_ * .8, g_ * .52], at: [.010 * a, .008 * a, .006 * a], ab: [.004 * a, .0035 * a, .003 * a], ek: .3 * Math.max(.1, k1), hk: .3 * Math.max(.3, k1), rm: Math.max(.06, k1), fl: o.fl || []}, lp = o.lp || [-8, 6.5, 13.5], c = o.c || [1.785, 1.407, .924];
  if (who === 'key') { AR.key({p: lp, to: [0, -.6, 0], r: 1.05, c: c.map(x => x * k), cone: 26, soft: 10, ...(o.key || {})}); lights(q); } else if (who === 'low') { const Q = AR.low({p: [3, -6, 9], to: [0, -1.5, 0], r: 2.6}); lights({...q, pp: Q, pc: [.31 * p * w, .245 * p * w, .16 * p * w], ps: 1}); } else { AR.air({c: [.046 * a, .037 * a, .028 * a]}); lights(q); } };
export const near = (h, x, y, dx = 0, dy = 0, o = {}) => { BG.visible = o.back !== 0; const d = h * 2.352, p = [x + dx * d, y + dy * d, d * Math.sqrt(1 - dx * dx - dy * dy)], to = [x, y, 0], f = v3(...to).sub(v3(...p)).normalize(), D = o.D || 46, hh = D * Math.tan(12 * PI / 180); BG.position.set(...v3(...p).addScaledVector(f, D).toArray()); BG.lookAt(...p); BG.scale.setScalar(hh * 2 * (o.bz ?? 1.02) / 36); return {p, to, fov: 24, foc: d - .4, ap: .03, shAll: 1, vol: .03, v0: d * .4, v1: d + 12, ...o, ...(window.__v || {})}; };
export const STAND = new URLSearchParams(location.search).get('stand') || '';
const still = t => (2 * Math.floor((t % 1) * 30) + 1) / 60;
export const face = (t, k) => { M.set(STAND || k, STAND ? still(t) : t); M.U.wK.value.multiplyScalar(.35); L.tm.value = t; };
export const load = (k, t) => M.load(STAND || k, STAND ? still(t) : t);
export const dress = () => { M.U.nk.value = .02; M.U.lg.value = .6; M.U.pu.value = .42; M.U.eg.value = 0; if (M.head) M.head.visible = true; M.hat.visible = true; };

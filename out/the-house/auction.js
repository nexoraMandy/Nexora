// The room of the auction. What it holds:
//   bidders(n)   white gloves that hold a paddle; each sleeve is black and ends in the dark. put(i, [x, y, z], {k: how high it is raised 0…1, flip: 0 the number … 1 the other side, tilt, s, side}). On the other side every one says HOUSE
//   walls()      the wood of the room and its small lamps: set(k) how strong
import {T, PI, cl, sg, mix, sm, hash, v3, col, cvs, ctex, M3, mat, surf, NOISE} from '/gfx.js';
import {lathe, brass} from '/kit.js';
const HA = await import('/hands.js'), G = () => new T.Group(), MN = 3, NUM = [17, 42, 8, 63, 25, 91, 34, 56, 70, 12, 88, 29, 47, 5];
const face = (f, bg, ink, ring) => ctex(cvs(768, 768, (c, w) => { c.fillStyle = bg; c.fillRect(0, 0, w, w); c.strokeStyle = ring; c.lineWidth = 16; c.beginPath(); c.arc(w / 2, w / 2, w * .425, 0, 7); c.stroke(); c.lineWidth = 5; c.beginPath(); c.arc(w / 2, w / 2, w * .388, 0, 7); c.stroke(); c.fillStyle = ink; c.textAlign = 'center'; c.textBaseline = 'middle'; f(c, w); }));
export const RP = 3.3;
const CLOTH = mat({c: col(.013, .010, .0095), ro: .9, sp: .03, fz: .10, k: 'twill', many: MN, fs: '{float fd=smoothstep(-30.,-7.,oP.y);A*=fd;S_*=fd;}'});        // black, and gone before the elbow: whoever is in it is not in the file
export function bidders(n) {
  const g = G(), wood = mat({c: col(.060, .016, .010), ro: .55, sp: .22, k: 'wood', many: MN}), back = face((c, w) => { c.font = '800 236px Barlow'; c.fillText('HOUSE', w / 2, w / 2 + 14); }, '#8e0d10', '#fdeccb', '#fdeccb'), bk = mat({c: col(1), map: back, ro: .34, sp: .55, many: MN}), disc = new T.CircleGeometry(RP * .965, 72), rim = surf((u, w) => { const a = u * 2 * PI, q = w * 2 * PI; return [Math.cos(a) * (RP + .13 * Math.cos(q)), Math.sin(a) * (RP + .13 * Math.cos(q)), .20 * Math.sin(q)]; }, 90, 10, 1), br = brass({ro: .5, many: MN});
  const A = [...Array(n)].map((_, i) => {
    const o = G(), pd = G(), num = face((c, w) => { c.font = '800 500px Barlow'; c.fillText(String(NUM[i % NUM.length]), w / 2, w / 2 + 34); }, '#d8c9a4', '#1a0c08', '#7c1512'), fr = mat({c: col(1), map: num, ro: .70, sp: .08, many: MN});
    const a = M3(disc, fr, pd), b = M3(disc, bk, pd); a.position.z = .13; b.position.z = -.13; b.rotation.y = PI; M3(rim, wood, pd); const h = M3(new T.CylinderGeometry(.30, .40, 5.6, 24), wood, pd); h.position.y = -RP - 2.55; const f = M3(new T.CylinderGeometry(.46, .40, .50, 24), br, pd); f.position.y = -RP - .05; pd.position.y = RP + 2.9; o.add(pd);
    const hd = G(), hn = HA.hand('white', 'fine', {seed: 20 + i, many: MN}), sl = HA.sleeve({len: 70, r1: 4.2, c: col(.020, .016, .015), many: MN}); hd.add(hn); hd.add(sl); sl.children.forEach(m => { const b = new T.Box3().setFromObject(m); if (b.max.y - b.min.y > 30 || (b.max.y < -1.9 && b.max.x - b.min.x > 2)) m.material = CLOTH; else if (b.max.y - b.min.y < .6 && b.max.x - b.min.x < .6) m.visible = false;      // no buttons, no cuff link: out of focus they are white dots
  }); const s = i % 2 ? -1 : 1; hd.scale.set(HA.SIZE.s * s, HA.SIZE.s, HA.SIZE.s); hn.userData.set(HA.blend('grip', 'fist', .82));
    { const y = v3(-s * .52, .85, -.02).normalize(), z = v3(0, .02, 1), x = v3().crossVectors(y, z).normalize(); z.crossVectors(x, y); hd.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(x, y, z)); const q = v3(0, 6.5, 1.95).multiplyScalar(.345 * HA.SIZE.s); q.x *= s; q.applyQuaternion(hd.quaternion); hd.position.set(-q.x, -q.y, -q.z); } o.add(hd); g.add(o); o.visible = false; return {o, pd, hd};
  });
  return {g, n, hide() { A.forEach(q => { q.o.visible = false; }); }, put(i, p, q = {}) { const {o, pd} = A[i], k = q.k ?? 1; o.visible = k > .001; o.position.set(p[0], p[1] - (1 - k) * (q.d ?? 24), p[2]); o.rotation.set((1 - k) * -.5, q.ry || 0, q.tilt || 0); o.scale.setScalar(q.s || 1); pd.rotation.y = PI * (q.flip || 0); }};
}
export function walls(w = 170, h = 74) {
  const g = G(), wd = mat({c: col(.050, .017, .011), ro: .82, sp: .10, k: 'wood', many: MN, fs: '{float x=abs(fract(oP.x/9.+.5)-.5)*9.,y=abs(fract(oP.y/15.+.5)-.5)*15.;float e=min(x,y);A*=1.-.72*smoothstep(.34,.10,e);A*=1.+.9*smoothstep(.50,.42,e)*smoothstep(.34,.42,e);float dn=mix(.02,1.,smoothstep(-19.,8.,oP.y));A*=dn*.80;S_*=dn;}'}), M = []; M3(new T.PlaneGeometry(w, h), wd, g).position.set(0, 20, 0);
  const bulb = () => new T.MeshBasicMaterial({color: new T.Color(3.2, 1.75, .62)}), sh = new T.SphereGeometry(.95, 24, 16);
  for (let i = 0; i < 9; i++) for (const s of [-.95, .95]) { const m = bulb(), o = new T.Mesh(sh, m); o.position.set((i - 4) * 13.5 + s * 1.5, 21 + .3 * hash(i), 2.6); g.add(o); M.push(m); }
  return {g, set(k) { M.forEach((m, i) => { const q = (typeof k === 'function' ? k(i >> 1) : k); m.color.setRGB(3.4 * q, 1.85 * q, .64 * q); }); }};
}

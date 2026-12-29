// The room behind her: ten hands that go up on the beat (music.py has the same list), on the wood of the room and its small lamps.
import {T, PI, cl, sg, mix, sm, hash, scene, lamp, lights} from '/gfx.js';
// when each goes up (s), where it is in the picture (0…1 from the left, 0…1 from the top), how far, how big
export const HANDS = [[.5, .185, .30, 1.0], [1, .845, .27, 1.05], [1.5, .055, .20, .82], [2, .955, .47, 1.1], [2.25, .275, .13, .66], [2.5, .735, .115, .64], [3, .065, .58, 1.2], [3.25, .925, .10, .72], [3.5, .165, .70, .95], [4, .835, .68, .95]];
export const VIEW = {p: [0, 20, 62], to: [0, 20, 0], fov: 40}; const HH = 62 * Math.tan(20 * PI / 180), at = (x, y, z) => { const d = (62 - z) / 62; return [(x - .5) * 2 * HH * 16 / 9 * d, 20 + (.5 - y) * 2 * HH * d, z]; }, kick = (t, t0) => { const u = t - t0; return u < 0 || u > .5 ? 0 : Math.exp(-u * 9) * Math.sin(u * 40); };
export default async () => {
  const AU = await import('/auction.js'), Bd = AU.bidders(HANDS.length), Wa = AU.walls(); scene.add(Bd.g); scene.add(Wa.g); Wa.g.position.set(0, -1, -16);
  const put = (t, o = {}) => HANDS.forEach(([t0, x, y, s], i) => { const u = t - t0, k = u <= -.10 ? 0 : 1 - (1 - sg(u, -.10, .16)) ** 3 + .10 * Math.sin(cl(sg(u, .02, .42)) * PI) * Math.exp(-u * 3), z = (s - .9) * 26, p = at(x, y, z); p[1] -= AU.RP + 2.9; Bd.put(i, p, {k: o.all ? 1 : k, tilt: (i % 2 ? .10 : -.10) + .035 * Math.sin(t * 1.3 + i * 2.1) + (o.all ? 0 : .10 * kick(t, t0 + .1)), flip: o.flip ? o.flip(i) : 0, ry: (.5 - x) * .5}); });
  const light = k => { Wa.set(i => k * (.75 + .25 * hash(i + 3))); lamp([-46, 66, 46], [4, 14, -4], {c: [2.0 * k, 1.56 * k, 1.0 * k], cone: 26, soft: 16, sh: 0}); lights({rd: [.75, .35, -.55], rc: [1.0, .055, .035], sd: [-.92, .28, .4], sc: [.14 * k, .11 * k, .07 * k], at: [.030 * k + .004, .022 * k + .003, .016 * k + .002], ek: .35, fl: [[-26, 24, -6, 3.2 * k, 1.8 * k, .7 * k], [26, 24, -6, 3.2 * k, 1.8 * k, .7 * k]]}); };
  return {Bd, Wa, put, light, VIEW};
};

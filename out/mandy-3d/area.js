// Lights that have a size, for films drawn picture by picture (28/12/2026, the owner, about the opening: "aprimore ao máximo as sombras e etc"). A point throws a shadow with one edge; a lamp and a flame are as
// large as they are, so their shadow is sharp where it touches and dissolves with the distance. The samples a picture is made of are dealt out among the lights of the scene: the main one, from a new point of its
// own surface each time; the low one (the light that comes back from the desk, or what the flame throws on the coat and on the hand), which until now went through everything; and the air of the room, from all round,
// which is what leaves the inside of a collar and the underside of a brim dark. Together, each has its own soft shadow. Samples are only added, so the light is as strong as before.
//   const A = area(N); in the moment of render(): A.next(t) → which light this sample is ('key' | 'low' | 'air'), then A.key({p, to, r, c, …}) · A.low({p, to, r, c}) · A.air({c}) · every view needs shAll: 1
import {lamp, v3, PI} from '/gfx.js';
const hal = (i, b) => { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; };
export function area(N, part = {key: .5, low: .25, air: .25}) {
  const n = {low: Math.round(N * part.low), air: Math.round(N * part.air)}; n.key = N - n.low - n.air; const seq = [], got = {key: 0, low: 0, air: 0};
  for (let i = 0; i < N; i++) { let b = 'key', m = -9; for (const k of ['key', 'low', 'air']) { const d = n[k] * (i + 1) / N - got[k]; if (d > m + 1e-9 && got[k] < n[k]) { m = d; b = k; } } seq.push([b, got[b]++]); }
  let i = -1, T = NaN, who = 'key', q = 0, turn = 0;
  const disc = (p, to, r, sq = 1) => { const d = v3(to[0] - p[0], to[1] - p[1], to[2] - p[2]).normalize(), x = v3(0, 1, 0).cross(d).normalize(), y = v3(0, 0, 0).crossVectors(d, x), a = 2 * PI * (hal(q + 1, 2) + turn), s = Math.sqrt((q + .5) / n[who]) * r; return v3(...p).addScaledVector(x, Math.cos(a) * s).addScaledVector(y, Math.sin(a) * s * sq).toArray(); };
  return {n, seq, get i() { return i; }, start(t) { i = -1; T = t; turn = (Math.sin(t * 917.3) * 43758.5453) % 1; }, next() { i = (i + 1) % N; [who, q] = seq[i]; return who; },
    k: w => who === w ? N / n[w] : 0,                                              // how strong this light is in this sample
    key(o) { const k = N / n.key; lamp(disc(o.p, o.to, o.r, o.sq), o.to, {...o, sr: o.sr ?? .0016, c: o.c.map(v => v * k)}); },
    low(o) { const p = disc(o.p, o.to, o.r, o.sq); lamp(p, o.to, {...o, cone: o.cone || 46, soft: o.soft ?? 4, sr: o.sr ?? .004, c: o.c || [0, 0, 0]}); return p; },
    air(o) { const u = (q + .5) / n.air, z = 1 - 1.55 * u, a = 2 * PI * (hal(q + 1, 2) + turn), s = Math.sqrt(1 - z * z), D = 46, d = [Math.cos(a) * s, z, Math.sin(a) * s * .8 + .25], l = Math.hypot(...d), k = N / n.air * 2.2 * (.55 + .45 * z); lamp(d.map((v, j) => v / l * D + (o.at || [0, -2, 0])[j]), o.at || [0, -2, 0], {cone: 16, soft: 3, sr: .004, c: o.c.map(v => v * k)}); }};
}

// Her clothes go with her (stage 9). Until now the coat was one stiff thing that breathed as a block. Here every point of it knows what pulls at it: the turtleneck and the skin of her neck turn with her head, the raised collar is
// brushed by her hair and jaw and swings a little after them, the chest opens when she breathes, the shoulders of the coat rise with the arm that rises, the hem comes after the shoulders, and the cloth is drawn into creases where it is pulled.
// drape(M) after wear(M, 'overcoat'). It moves the points themselves, so the shadows and everything else see the same cloth. Lengths in units of the film (2.9 cm)
import {PRE, PI, sm} from './gfx.js';
import {BODY} from './wardrobe.js';
import {SHOULDER} from './arm.js';
const G = (x, s) => Math.exp(-x * x / (s * s)), AX = [-.05, -3.3, -2.62];                    // AX: where her neck turns
// n: how much of the turn of her head it takes, by height; c: how much of the swing of the collar; s: does it go with the shoulders
const PART = {roll: {n: y => .92 * sm(y, -6.3, -3.2)}, jersey: {n: y => .50 * sm(y, -6.6, -4.4)}, overcoat_collar: {s: 1, c: 1, n: y => .10 * sm(y, -7.2, -3.0)}, overcoat_lapels: {s: 1, c: 1}, overcoat: {s: 1}, overcoat_lap: {s: 1}, neck: {bare: 1, n: y => .95 * sm(y, -6.0, -1.6)}};
export function drape(M) {
  const k_ = BODY.k, at = BODY.at.map(x => x * (1 - k_)), body = M.coat.children[0], P = [], knobs = [];
  const take = (o, name) => { const g = o.geometry, p0 = g.attributes.position, n0 = g.attributes.normal, N = p0.count, q = PART[name], S = q.bare ? o.scale.toArray() : [k_, k_, k_], O_ = q.bare ? [0, 0, o.position.z] : at, R = new Float32Array(3 * N), Rn = new Float32Array(n0.array), W = new Float32Array(N * 9), uv = g.attributes.uv;
    g.setAttribute('rp', p0); g.setAttribute('position', p0.clone()); g.setAttribute('normal', n0.clone());
    for (let i = 0; i < N; i++) { for (let j = 0; j < 3; j++) R[3 * i + j] = p0.array[3 * i + j] * S[j] + O_[j]; const x = R[3 * i], y = R[3 * i + 1], z = R[3 * i + 2], a = Math.abs(x), w = i * 9;
      W[w] = q.bare ? 0 : .115 * G(a - 2.0, 2.6) * G(y + 9.6, 3.6) * sm(z, -3.6, -.6) + .035 * sm(z, -3.2, -4.4) * G(y + 9, 4);                                      // breath: the chest in front, and a little of the back
      W[w + 1] = q.n ? q.n(y) : 0;                                                                                                                             // the turn of her head
      W[w + 2] = q.c ? q.c * sm(y, -7.9, -4.0) * (1 - sm(uv.getX(i), .1, 1.9)) : 0;                                                                             // the collar: stiff where it is sewn, free at its edge (uv: how far a point is from the edge)
      if (!q.s) continue; W[w + 3] = sm(y, -8.5, -17);                                                                                                          // the hem
      W[w + 4] = x > 0 ? G(x - 5.6, 2.9) * G(y + 6.9, 3.2) * sm(x, 0, 2) : 0; W[w + 5] = x < 0 ? G(x + 5.6, 2.9) * G(y + 6.9, 3.2) * sm(-x, 0, 2) : 0;           // the two shoulders
      W[w + 6] = sm(y, -8.0, -10.5) * sm(a, 6.6, 4.4) * sm(z, -3.0, -1.6); W[w + 7] = 1;
      { const px = Math.abs(p0.array[3 * i]), py = p0.array[3 * i + 1], pz = p0.array[3 * i + 2], out = px - 5.15 - .10 * (py + 6.4) - .055 * (pz + 2.6) ** 2; W[w + 8] = name === 'overcoat' ? sm(out, -.12, .75) * sm(py, -5.3, -6.5) : 0; } }        // the head of the sleeve, that stays on the coat while arm.js draws the rest: its cut edge goes in under the other one, as a sleeve is set in                                                                      // where a turn of the body draws creases
    P.push({g, N, R, Rn, W, S, O: O_, name}); };
  body.children.forEach(o => { if (PART[o.name] && o.geometry) take(o, o.name); }); take(M.neck, 'neck');
  // the buttons sit on the cloth: each one goes with the point it was sewn to
  body.children.forEach(o => { if (o.name || !o.isGroup) return; let best = 9, b = null; const x = o.position.x * k_ + at[0], y = o.position.y * k_ + at[1], z = o.position.z * k_ + at[2]; for (const p of P) if (p.name === 'overcoat' || p.name === 'overcoat_lap') for (let i = 0; i < p.N; i++) { const d = (p.R[3 * i] - x) ** 2 + (p.R[3 * i + 1] - y) ** 2 + (p.R[3 * i + 2] - z) ** 2; if (d < best) { best = d; b = [p, i]; } } if (b) knobs.push({o, p: b[0], i: b[1], r: o.position.clone()}); });
  // what swings: worked out once for every take, 240 steps a second: the collar (sideways, forwards) and the turn of the hem
  const SW = {}, follow = (s, j, x, f, z, dt) => { const w = 2 * PI * f; s[j + 1] += (w * w * (x - s[j]) - 2 * z * w * s[j + 1]) * dt; s[j] += s[j + 1] * dt; }, push = f => [.62 * f.y - .42 * f.r, -.55 * f.p, f.by];
  const swing = shot => { if (SW[shot]) return SW[shot]; const n = M.len(shot), F = [...Array(n)].map((_, i) => push(M.pose(shot, i))), out = [], s = [F[0][0], 0, F[0][1], 0, F[0][2], 0]; for (let i = 0; i < n; i++) { out.push([s[0], s[2], s[4]]); const a = F[i], b = F[Math.min(n - 1, i + 1)]; for (let h = 0; h < 4; h++) { const q = h / 4, x = a.map((v, j) => v + (b[j] - v) * q); follow(s, 0, x[0], 1.75, .27, 1 / 240); follow(s, 2, x[1], 1.9, .30, 1 / 240); follow(s, 4, x[2], 1.0, .42, 1 / 240); } } return SW[shot] = out; };
  const O = {on: 1, k: 1, ms: 0};
  const go = () => { if (!M.now) return; const t0 = performance.now(), K = O.on ? O.k : 0, [shot, k] = M.now, f = M.pose(shot, k), S = swing(shot), i0 = Math.min(S.length - 1, Math.floor(k)), i1 = Math.min(S.length - 1, i0 + 1), q = Math.min(1, k - i0), sw = S[i0].map((a, j) => a + (S[i1][j] - a) * q), br = (f.br - .5) * 2 * K, tw = (sw[2] - f.by) * K, c0 = M.coat.position;
    const arm = [1, -1].map(s => { const a = M.limbs && K && M.limbs.find(a => a.on() && a.side === s); return a ? [a.S.x - s * SHOULDER[0] - c0.x, a.S.y - SHOULDER[1] - c0.y, a.S.z - SHOULDER[2] - c0.z] : [0, 0, 0]; }), li = arm.map(a => Math.hypot(...a)), cx = sw[0] * .95 * K, cz = sw[1] * .8 * K, cr = Math.max(-1, Math.min(1, f.by / .045)) * .050 * K, sg = cr < 0 ? -1 : 1, yaw = f.y * K, pit = f.p * K * .55, rol = f.r * K * .8;
    for (const {g, N, R, Rn, W, S, O: O_} of P) { const p = g.attributes.position.array, n = g.attributes.normal.array;
      for (let i = 0; i < N; i++) { const a = 3 * i, w = 9 * i; let x = R[a], y = R[a + 1], z = R[a + 2], nx = Rn[a], ny = Rn[a + 1], nz = Rn[a + 2];
        // out of her body: the way the cloth goes when it is pushed from inside. Not the way it faces: the two faces of a lapel would part
        let ex = x * .55, ez = z + 4.4; { const l = 1 / Math.hypot(ex, .15, ez); ex *= l; ez *= l; } const ey = .10, fc = nx * ex + ny * ey + nz * ez < 0 ? -1 : 1, b = W[w] * br; if (b) { x += ex * b; y += ey * b + .3 * b; z += ez * b; }
        if (W[w + 7]) { const h = W[w + 3] * tw; if (h) { const zz = z + 2.76, xx = x, m = nx; x = xx + zz * h; z = zz - xx * h - 2.76; nx += nz * h; nz -= m * h; }
          // gx, gy: how the folds climb, to turn the light with them
          let gx = 0, gy = 0; const d = Math.abs(cr) * W[w + 6]; if (d > .001) { const ph = 1.35 * (y * .95 + sg * x * .70) + .5 * Math.sin(y * .8 + x * .5), s = Math.sin(ph) * d, c = Math.cos(ph) * d * 1.35; x += ex * s; y += ey * s; z += ez * s; gx += c * .70 * sg * fc; gy += c * .95 * fc; }
          for (let e = 0; e < 2; e++) { const l = li[e]; if (l < .02) continue; const v = W[w + 4 + e], A = arm[e], m = e ? -1 : 1; x += A[0] * v * .85; y += A[1] * v * .85; z += A[2] * v * .85; { const cap = W[w + 8]; if (cap > 0 && R[a] * m > 0) { const u = cap * Math.min(1, l / .45); x -= m * .50 * u; z += (-2.78 - z) * .10 * u; } } const dx = R[a] * m - SHOULDER[0], dy = R[a + 1] + 8.6; if (dx > 2.5 || dx < -7) continue; const r = Math.hypot(dx, dy) + 1e-3, u = Math.exp(-r / 2.6) * sm(r, .7, 1.8) * .075 * Math.min(1, l) * K;      // folds that leave the armpit like the ribs of a fan
            if (u > .002) { const ph = Math.atan2(dy, dx) * 7 + 1.1 * Math.sin(r * .9), s = Math.sin(ph) * u, c = Math.cos(ph) * u * 7 / r; x += ex * s; y += ey * s; z += ez * s; gx += c * -dy / r * m * fc; gy += c * dx / r * fc; } }
          if (gx || gy) { const t = gx * nx + gy * ny; nx -= gx - t * nx; ny -= gy - t * ny; nz += t * nz; const l = 1 / Math.hypot(nx, ny, nz); nx *= l; ny *= l; nz *= l; } }
        const c = W[w + 2]; if (c > 0) { x += cx * c; z += cz * c; y -= .10 * Math.abs(cx) * c; }
        const v = W[w + 1]; if (v > 0) { let X = x - AX[0], Y = y - AX[1], Z = z - AX[2], C = Math.cos(rol * v), s = Math.sin(rol * v), t = X * C - Y * s; Y = Y * C + X * s; X = t; t = nx * C - ny * s; ny = ny * C + nx * s; nx = t; C = Math.cos(pit * v); s = Math.sin(pit * v); t = Y * C - Z * s; Z = Z * C + Y * s; Y = t; t = ny * C - nz * s; nz = nz * C + ny * s; ny = t;
          C = Math.cos(yaw * v); s = Math.sin(yaw * v); t = X * C + Z * s; Z = Z * C - X * s; X = t; t = nx * C + nz * s; nz = nz * C - nx * s; nx = t; x = X + AX[0]; y = Y + AX[1]; z = Z + AX[2]; }
        p[a] = (x - O_[0]) / S[0]; p[a + 1] = (y - O_[1]) / S[1]; p[a + 2] = (z - O_[2]) / S[2]; n[a] = nx; n[a + 1] = ny; n[a + 2] = nz; }
      g.attributes.position.needsUpdate = g.attributes.normal.needsUpdate = true; }
    for (const {o, p, i, r} of knobs) { const q = p.g.attributes.position.array, z = p.g.attributes.rp.array, a = 3 * i; o.position.set(r.x + q[a] - z[a], r.y + q[a + 1] - z[a + 1], r.z + q[a + 2] - z[a + 2]); } O.ms = performance.now() - t0; };
  PRE.push(go); return M.drape = Object.assign(O, {go, P, SW, swing});
}

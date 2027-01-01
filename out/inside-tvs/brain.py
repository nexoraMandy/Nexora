"""The brain of the first film, made from nothing: two hemispheres, the folds (a pattern of Turing grown on the surface itself, as the real ones are spaced), the cerebellum and the stem.
python3 brain.py → brain.bin (positions and normals of 16 bits, the depth of each fold, triangles) + brain.json"""
import json, numpy as np, scipy.sparse as sp
from skimage.measure import marching_cubes
rng = np.random.default_rng(7)
smin = lambda a, b, k: -np.log(np.exp(-k * a) + np.exp(-k * b)) / k
def grid(lo, hi, n):
    s = max(h - l for l, h in zip(lo, hi)) / n; ax = [np.arange(l, h, s) for l, h in zip(lo, hi)]; return np.meshgrid(*ax, indexing='ij'), s
def ell(P, c, r): q = [(p - a) / b for p, a, b in zip(P, c, r)]; d = np.sqrt(q[0] ** 2 + q[1] ** 2 + q[2] ** 2); return (d - 1) * min(r)
# x = left and right, y = up, z = front; one half, mirrored with a little difference
def half(P):
    x, y, z = P; d = ell(P, (.50, .10, -.02), (.66, .82, 1.06)); d = smin(d, ell(P, (.46, .22, .46), (.55, .62, .62)), 9); d = smin(d, ell(P, (.44, .18, -.55), (.52, .64, .56)), 9)
    t = ell(P, (.66, -.34, .22), (.36, .33, .68)); d = smin(d, t, 16)                                          # the temporal lobe, with the groove above it
    groove = np.exp(-((y + .10 - .16 * (-z + .3)) / .05) ** 2) * np.clip((x - .62) / .3, 0, 1) * np.clip((z + .45) / .3, 0, 1) * np.clip((.95 - z) / .3, 0, 1); d = d + .07 * groove
    under = -(y + .50 + .10 * np.cos(z * 2.2)); d = -smin(-d, -under, 14); return -smin(-d, (x - .028), 40)                # flat below and on the side that touches the other half
def surf(f, lo, hi, n):
    P, s = grid(lo, hi, n); v, t, _, _ = marching_cubes(f(P), 0, spacing=(s, s, s)); return v + np.array(lo), t.copy()
def lap(v, t):
    n = len(v); e = np.vstack([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); e = np.vstack([e, e[:, ::-1]]); A = sp.csr_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)); A.data[:] = 1; return sp.diags(1 / np.maximum(1, np.asarray(A.sum(1)).ravel())) @ A
def smooth(M, x, n, k=.6):
    for _ in range(n): x = x + k * (M @ x - x)
    return x
def normals(v, t):
    a = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); n = np.zeros_like(v)
    for i in range(3): np.add.at(n, t[:, i], a)
    return n / np.maximum(1e-9, np.linalg.norm(n, axis=1, keepdims=True))
def folds(v, t, M, near, far, depth, seed, push=None):
    u = np.random.default_rng(seed).normal(size=len(v)); u = smooth(M, u, 4)
    for i in range(70): u = np.tanh(9 * (smooth(M, u, near) - smooth(M, u, far)) + (0 if push is None else push)); 
    u = smooth(M, u, 3); g = np.clip((u + .80) / 1.05, 0, 1); g = np.sqrt(1 - (1 - g) ** 2); return v - normals(v, t) * (depth * (1 - g))[:, None], g          # round hills and narrow valleys
parts = []
for side in (1, -1):
    v, t = surf(half, (-.05, -1.0, -1.35), (1.35, 1.15, 1.35), 150); M = lap(v, t); v = smooth(M, v, 6); v, g = folds(v, t, M, 5, 17, .105, 11 + side); v = smooth(M, v, 2, .5)
    if side < 0: v = v * np.array([-1, 1, 1]); t = t[:, ::-1].copy()
    parts.append((v, t, g, 0)); print('half', len(v), len(t))
cb = lambda P: smin(ell(P, (.33, -.66, -.80), (.42, .30, .36)), ell(P, (-.33, -.66, -.80), (.42, .30, .36)), 14)
v, t = surf(cb, (-.95, -1.1, -1.35), (.95, -.25, -.3), 120); M = lap(v, t); v = smooth(M, v, 4); ph = (v[:, 1] + .18 * np.cos(v[:, 0] * 2.5) + .25 * (v[:, 2] + .8)) * 62; g = np.clip(.5 + .8 * np.sin(ph), 0, 1); v = v - normals(v, t) * (.022 * (1 - g))[:, None]; v = smooth(M, v, 1, .5); parts.append((v, t, g, 1)); print('cerebellum', len(v))
def stem(P):
    x, y, z = P; u = np.clip((-.45 - y) / 1.1, 0, 1); cx, cz, r = 0, -.28 - .30 * u, .20 - .075 * u + .05 * np.exp(-((u - .22) / .13) ** 2); d = np.hypot(x - cx, z - cz) - r; return np.maximum(d, np.maximum(y + .42, -1.5 - y))
v, t = surf(stem, (-.4, -1.55, -.95), (.4, -.35, .2), 90); M = lap(v, t); v = smooth(M, v, 8); parts.append((v, t, np.ones(len(v)), 2)); print('stem', len(v))
out = []; meta = []; off = 0
for v, t, g, k in parts:
    n = normals(v, t); q = np.round(np.hstack([v / 1.6, n]) * 32767).astype('<i2'); d = np.round(g * 255).astype('<u1'); i = t.astype('<u4'); b = [q.tobytes(), d.tobytes() + b'\0' * (-len(d) % 4), i.tobytes()]; meta.append({'n': len(v), 't': len(t), 'at': off, 'k': k, 'box': [v.min(0).round(3).tolist(), v.max(0).round(3).tolist()]}); out += b; off += sum(map(len, b))
open('brain.bin', 'wb').write(b''.join(out)); json.dump(meta, open('brain.json', 'w')); print(off // 1024, 'KB', meta)

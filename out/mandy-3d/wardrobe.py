"""Mandy's wardrobe (25/12/2026): a body of her own under the clothes (a slender neck, sloping shoulders) and real cloth over it. Every garment is cut here, laid on the body and left to fall in Blender's cloth
solver, so the folds are the folds of that cloth; collars and lapels are sheets rolled over what has fallen. Units of mandy.js (chin at y = -3, lens in front, +z).
uv venv -p 3.13 v; uv pip install -p v bpy numpy scipy scikit-image; v/bin/python wardrobe.py [part …] → wardrobe/PART.npz; wardrobe.py pack → wardrobe.json + wardrobe.bin (read by wardrobe.js)"""
import json, os, sys, time
import numpy as np
from scipy.interpolate import RegularGridInterpolator, PchipInterpolator
from scipy.ndimage import gaussian_filter
from shapes import cap, smin, ell
from bust import mesh, smax
D = os.path.dirname(os.path.abspath(__file__)); W = os.environ.get('WARD') or D + '/wardrobe'; os.makedirs(W, exist_ok=True)
A = np.array; ss = lambda x, a, b: (lambda k: k * k * (3 - 2 * k))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)); lerp = lambda a, b, k: a + (b - a) * k; CM = .029      # one unit is 2.9 cm: the solver works in metres


# ---- the body
def dummy(P, arm=1, web=.45):
    q = P.copy(); q[:, 0] = np.abs(q[:, 0])
    d = cap(P, A([0, -6.2, -2.95]), A([0, -1.6, -2.40]), 1.38, 1.30)                                                                     # the neck, leaning forward
    d = smin(d, cap(q, A([.55, -4.75, -3.15]), A([4.1, -6.42, -2.85]), .72, .74), 1.5)                                                   # from the neck down to the shoulder, one long slope
    d = smin(d, ell(q, A([4.35, -6.92, -2.75]), A([1.05, 1.02, 1.05])), .8); d = smin(d, ell(P, A([0, -9.9, -2.65]), A([3.75, 5.0, 2.05])), 1.5)
    d = smin(d, ell(q, A([1.62, -10.35, -1.15]), A([1.55, 1.55, 1.35])), .8); d = smin(d, ell(P, A([0, -15.6, -2.7]), A([2.75, 4.4, 1.8])), 1.4); d = smin(d, ell(P, A([0, -21.2, -2.8]), A([3.9, 4.6, 2.4])), 1.8)
    if arm: d = smin(d, armf(q), web)
    return d
def armf(q): return smin(cap(q, A([4.55, -6.85, -2.75]), A([5.45, -13.2, -2.85]), .98, .80), cap(q, A([5.45, -13.2, -2.85]), A([5.75, -21, -1.2]), .80, .60), .4)


# ---- Blender
def B():
    import bpy; return bpy
def ob(name, V, F):
    b = B(); m = b.data.meshes.new(name); m.from_pydata((np.asarray(V, float) * CM).tolist(), [], np.asarray(F).tolist()); m.update(); o = b.data.objects.new(name, m); b.context.scene.collection.objects.link(o); return o
def read(o, ev=True):
    b = B(); m = (o.evaluated_get(b.context.evaluated_depsgraph_get()) if ev else o).data; V = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get('co', V); return V.reshape(-1, 3) / CM, [tuple(p.vertices) for p in m.polygons]
def clean():
    b = B(); b.ops.wm.read_factory_settings(use_empty=True); s = b.context.scene; s.gravity = (0, -9.81, 0); s.frame_start = 1; s.frame_end = 400; return s
def quads(V, F, n):                                                              # an even net of quads over any surface
    b = B(); clean(); o = ob('q', V, F); b.context.view_layer.objects.active = o; o.select_set(True); o.data.remesh_voxel_size = .2 * CM; b.ops.object.voxel_remesh(); b.ops.object.quadriflow_remesh(target_faces=n, seed=3); return read(o, 0)
KINDS = {'coat': (.55, 40, 40, 30, 45), 'wool': (.45, 30, 30, 20, 6), 'leather': (.55, 70, 70, 60, 40), 'silk': (.15, 6, 6, 5, .06), 'knit': (.3, 6, 6, 4, 1.2), 'cotton': (.28, 15, 15, 12, .5), 'cape': (.40, 22, 22, 16, 3)}
def fall(V, F, over, pin=None, kind='wool', frames=70, grow=0., gap=.003, self_=1, q=7, sew=None, air=1.5, g=1., log=1):
    """cloth V, F falls over `over` = [(V, F, friction)…]; pin: 0 free … 1 held; grow: how much more cloth than body"""
    b = B(); s = clean(); s.gravity = (0, -9.81 * g, 0); t0 = time.time()
    for i, (v, f, fr) in enumerate(over): c = ob(f'c{i}', v, f); c.modifiers.new('x', 'COLLISION'); c.collision.thickness_outer = gap; c.collision.thickness_inner = .02; c.collision.cloth_friction = fr
    o = ob('cloth', V, F)
    if sew is not None: o.data.edges.add(len(sew)); [setattr(o.data.edges[len(o.data.edges) - len(sew) + i], 'vertices', e) for i, e in enumerate(sew)]
    m = o.modifiers.new('cl', 'CLOTH'); k = m.settings; k.quality = q; k.mass, k.tension_stiffness, k.compression_stiffness, k.shear_stiffness, k.bending_stiffness = KINDS[kind]; k.air_damping = air; k.tension_damping = k.compression_damping = k.shear_damping = 5; k.bending_damping = .5
    if pin is not None:
        vg = o.vertex_groups.new(name='pin'); p = np.round(np.clip(pin, 0, 1), 2)
        for w in np.unique(p[p > 0]): vg.add(np.flatnonzero(p == w).tolist(), float(w), 'REPLACE')
        k.vertex_group_mass = 'pin'; k.pin_stiffness = 1
    k.shrink_min = -grow; c = m.collision_settings; c.use_collision = True; c.distance_min = gap; c.collision_quality = 3; c.use_self_collision = bool(self_); c.self_distance_min = gap * .8; k.use_sewing_springs = sew is not None; m.point_cache.frame_end = 400
    for f in range(1, frames + 1):
        s.frame_set(f)
        if log and f % 20 == 0: v, _ = read(o); print('  frame', f, 'moved %.2f' % np.abs(v - V).max(), '%.0fs' % (time.time() - t0), flush=True)
    return read(o)[0]
def soft(V, F, n=2, cuts=1, th=0.):                                              # finer and smooth, with its underside if th
    b = B(); clean(); o = ob('s', V, F)
    if th: m = o.modifiers.new('t', 'SOLIDIFY'); m.thickness = th * CM; m.offset = -1; m.use_even_offset = True
    if n: m = o.modifiers.new('m', 'SMOOTH'); m.factor = .5; m.iterations = n
    if cuts: m = o.modifiers.new('u', 'SUBSURF'); m.levels = cuts
    return read(o)
def tri(F): return np.array([t for f in F for t in ([f] if len(f) == 3 else [(f[0], f[1], f[2]), (f[0], f[2], f[3])])], np.uint32)
def normals(V, T): n = np.zeros_like(V, dtype=float); c = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); [np.add.at(n, T[:, i], c) for i in range(3)]; return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)
def keep(V, F, m): i = np.full(len(V), -1); i[m] = np.arange(m.sum()); return V[m], [tuple(int(i[a]) for a in f) for f in F if all(m[a] for a in f)]
def save(n, V, F, uv=None, N=None, w=None): T = tri(F) if not isinstance(F, np.ndarray) else F; V = np.asarray(V, np.float32); np.savez_compressed(f'{W}/{n}.npz', v=V, n=np.asarray(normals(V.astype(float), T) if N is None else N, np.float32), u=np.asarray(np.c_[V[:, 0], V[:, 1]] if uv is None else uv, np.float32), t=T, **({} if w is None else {'w': np.asarray(w, np.float32)})); print(n, len(V), 'points', len(T), 'triangles', flush=True)
def body(off=0., arm=1, h=.24, lo=-17.5, web=.45): f = lambda P: smax(dummy(P, arm, web) - off, -P[:, 1] + lo, .2); v, n, t = mesh(f, (-8, lo - .4, -6.4), (8, -.6 if off == 0 else -1.5, 1.8), h); return v, t[:, ::-1]


PARTS = {}
def part(f): PARTS[f.__name__] = f; return f


# ---- what every coat has: the cloth of the body and the sleeves, open in front down to the first button
def cut(off, n, btn, ne, lo=-16.6, pad=.0, rise=.0, web=.45):                                       # off: how far from the body; rise: how much higher than the seam of the collar the cloth goes on, inside it; btn: where the two sides meet; ne: where the opening passes the neck
    f0 = lambda P: smin(dummy(P, 1, web) - off, ell(np.c_[np.abs(P[:, 0]), P[:, 1:]], A([4.55, -6.62, -2.75]), A([1.25, 1.02, 1.15])) - off, .5) if pad else dummy(P) - off
    V, _, T = mesh(lambda P: smax(smax(f0(P), -P[:, 1] + lo, .05), P[:, 1] + 2.4, .05), (-8.6, lo - .6, -6.8), (8.6, -1, 2.4), .2); v, F = quads(V, T[:, ::-1], n)
    h = lambda y: lerp(btn[0], ne[0], np.clip((y - btn[1]) / (ne[1] - btn[1]), 0, 1.6)); x, y, z = v.T; ax = np.abs(x); top = -4.62 + rise - .30 * (z + 2.8) * (z > -2.8) - .10 * (z + 2.8) * (z < -2.8)
    m = (y < top) & (y > lo + .25) & ~((z > -2.3) & (ax < h(y) + .85 * ss(y, btn[1] - .1, btn[1] + 1.2) * (1 - ss(y, -7.0, -5.9) * (rise > 0)) - .55 * ss(y, -6.9, -5.7) * (rise > 0)) & (y > btn[1]) & (btn[1] > -20)); v, F = keep(v, F, m); used = np.zeros(len(v), bool); used[[a for f in F for a in f]] = 1; v, F = keep(v, F, used); return v, F, h


# ---- sheets laid over what has fallen: lapels, collars
class Over:                                                                      # Z(x, y): how far forward the cloth is; drape: moved until it is `off` above it
    def __init__(s, *g, blur=1.6):
        B(); from mathutils.bvhtree import BVHTree; V = np.concatenate([v for v, _ in g]); o = np.cumsum([0] + [len(v) for v, _ in g]); s.F = np.concatenate([tri(f) + k if not isinstance(f, np.ndarray) else f + k for (_, f), k in zip(g, o)]); s.V = V; s.t = BVHTree.FromPolygons(V.tolist(), s.F.tolist())
        X, Y = np.linspace(-6.5, 6.5, 131), np.linspace(-14, -3.2, 109); z = A([[(lambda h: h[0][2] if h[0] else np.nan)(s.t.ray_cast((x, y, 9), (0, 0, -1))) for y in Y] for x in X]); m = np.isfinite(z); w = m.astype(float); z = np.where(m, z, 0); k = gaussian_filter(w, blur) + 1e-6; s.raw = np.where(m, z, -9); s.g = RegularGridInterpolator((X, Y), gaussian_filter(z, blur) / k, bounds_error=False, fill_value=None); s.r = RegularGridInterpolator((X, Y), s.raw, bounds_error=False, fill_value=None); s.s = RegularGridInterpolator((X, Y), gaussian_filter(np.maximum(s.raw, gaussian_filter(z, blur) / k), 1.3), bounds_error=False, fill_value=None)
    def Z(s, x, y): q = np.stack(np.broadcast_arrays(x, y), -1).astype(float); return np.maximum(s.g(q), s.r(q))
    def z(s, x, y, o=0.): return float(s.Z([x], [y])[0]) + o
    def near(s, P): R = [s.t.find_nearest(p) for p in P.tolist()]; c, n = A([r[0] for r in R]), A([r[1] for r in R]); e = P - c; sg = np.where((e * n).sum(1) < 0, -1, 1); d = np.linalg.norm(e, axis=1); return sg * d, np.where(d[:, None] > .02, e / (d[:, None] + 1e-9) * sg[:, None], n)
    def drape(s, P, off, w, it=5):
        h = P.shape; P = P.reshape(-1, 3).copy(); off, w = np.broadcast_to(off, h[:-1]).reshape(-1), np.broadcast_to(w, h[:-1]).reshape(-1)
        for _ in range(it): d, n = s.near(P); P += n * ((off - d) * np.where(d < off, 1, w) * .9)[:, None]
        return P.reshape(h)
def smooth(P, k, ax):
    for _ in range(k): P = np.moveaxis(P, ax, 0); Q = P.copy(); Q[1:-1] = .25 * P[:-2] + .5 * P[1:-1] + .25 * P[2:]; P = np.moveaxis(Q, 0, ax)
    return P
def spline(K, n): K = A(K, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(K, axis=0), axis=1))]; t /= t[-1]; return PchipInterpolator(t, K)(np.linspace(0, 1, n))
def net(nu, nv, o=0): i = np.arange(nu * nv).reshape(nu, nv) + o; a, b, c, d = i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, 1:].ravel(); return np.r_[np.c_[a, b, c], np.c_[b, d, c]].astype(np.uint32)
def finish(P, uv, th=.10, roll=0., rows=8, under=1.1):                                      # P[u, v], v = 1 the free edge: turned under with its thickness; roll: v = 0 is a fold
    du = np.gradient(P, axis=0); dv = np.gradient(P, axis=1); n = np.cross(du, dv); n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-9
    if n[..., 2].mean() < 0: n = -n
    e = P[:, -1] - P[:, -3]; e /= np.linalg.norm(e, axis=1, keepdims=True) + 1e-9; m = n[:, -2]; r = th / 2; an = np.linspace(0, np.pi, rows + 1)[1:]; E = np.stack([P[:, -1] + e * r * np.sin(a) - m * r * (1 - np.cos(a)) for a in an], 1); back = (P - n * th)[:, ::-1][:, 1:]
    C = [P, E, back]; U = [uv, np.repeat(uv[:, -1:], rows, 1), uv[:, ::-1][:, 1:]]
    if roll: i = P[:, 0] - P[:, 2]; i /= np.linalg.norm(i, axis=1, keepdims=True) + 1e-9; m = n[:, 1]; q = np.linspace(np.pi, 0, 12)[:-1]; k = np.linspace(under, 0, 9)[:-1]; C = [np.stack([P[:, 0] - m * (roll * 2 + a * .25) - i * a for a in k], 1), np.stack([P[:, 0] + i * roll * np.sin(a) - m * roll * (1 - np.cos(a)) for a in q], 1), P, E]; U = [np.repeat(uv[:, :1], 19, 1), uv, U[1]]
    return np.concatenate(C, 1), np.concatenate(U, 1)
def solid(P, uv): du = np.gradient(P, axis=0); dv = np.gradient(P, axis=1); n = np.cross(du, dv); n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-9; return P.reshape(-1, 3), n.reshape(-1, 3), uv.reshape(-1, 2), net(*P.shape[:2])
def mirror(s, k=1.): v, n, u, t = s[:4]; m = A([-1, 1, 1]); return (v * m, n * m, u, t[:, ::-1], *s[4:])
def join(L): o = np.cumsum([0] + [len(x[0]) for x in L]); return [np.concatenate([x[i] for x in L]) for i in range(3)] + [np.concatenate([x[3] + k for x, k in zip(L, o)])]
def put(n, L): v, nn, u, t = join(L); save(n, v, t, u, nn, np.concatenate([q[4] for q in L]) if len(L[0]) > 4 else None)


def lapel(O, btn, ne, pk, nc, belly=((2.4, -9.6), (3.4, -7.9)), up=.88, lift=.34, th=.11):   # right half: from the button along the fold to the neck, out to the peak, back to the notch
    n, k = 120, 14; t = np.r_[np.linspace(0, up, n), np.linspace(up, 1, k + 1)[1:]]; ro = np.c_[lerp(btn[0], ne[0], t) - .12 * np.sin(np.pi * t), lerp(btn[1], ne[1], t)]; s = np.linspace(0, 1, n)[:, None]
    ed = np.r_[(1 - s) ** 3 * A([btn]) + 3 * s * (1 - s) ** 2 * A([belly[0]]) + 3 * s * s * (1 - s) * A([belly[1]]) + s ** 3 * A([pk]), A([pk]) + np.linspace(0, 1, k + 1)[1:, None] * (A([nc]) - A([pk]))]
    v = np.linspace(0, 1, 44); X = ro[:, None] + v[None, :, None] * (ed - ro)[:, None]; ds = np.linalg.norm(ed - ro, axis=1)[:, None]; dist = ds * v; edge = ds * (1 - v); tall = ss(ro[:, 1], btn[1], btn[1] + 1.6)[:, None]
    off = th + .02 + tall * (lift * np.exp(-(dist / .62) ** 2) + .07 * ss(dist, .5, 2.3)) + .02 * np.sin(X[..., 1] * 1.7 + X[..., 0]) * tall; w = ss(dist, .7, 1.5); q = X.reshape(-1, 2); g0, r0 = O.g(q).reshape(dist.shape), O.r(q).reshape(dist.shape); P = np.concatenate([X, (lerp(g0, np.maximum(g0, r0), w) + off)[..., None]], 2)
    P = O.drape(P, lerp(-.3, th + .01, w), 0., 3); P = smooth(P, 3, 0); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(ed, axis=0), axis=1))]; return finish(P, np.stack([edge, np.repeat(L[:, None], 44, 1)], -1), th, .12), P
def stand(base, top, th=.11, bow=.22, wav=.05, n=120, m=36, seed=0.):            # a collar turned up: base and top are lines from the front corner to the middle of the back
    a, b = spline(base, n), spline(top, n); v = np.linspace(0, 1, m); P = a[:, None] + v[None, :, None] * (b - a)[:, None]; c = P - A([0, 0, -2.75]); c[..., 1] = 0; c /= np.linalg.norm(c, axis=2, keepdims=True) + 1e-9; u = np.linspace(0, 1, n)[:, None]
    P = P + c * (bow * np.sin(np.pi * v ** .8)[None, :, None] * -1 + (wav * np.sin(u * 9 + 2.6 * v + seed) * v ** 1.5 + wav * .5 * np.sin(u * 21 + seed * 3) * v ** 2)[..., None]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(b, axis=0), axis=1))]; ds = np.linalg.norm(b - a, axis=1)[:, None]
    uv = np.stack([ds * (1 - v), np.repeat(L[:, None], m, 1)], -1); F, U = finish(P, uv, th); f0, u0 = F[0], U[0]                                          # the front corner is an edge too: a bead along it
    q = np.linspace(0, 2 * np.pi, 13); mid = (P[0] + F[0][len(v) + 8 - 1 + np.arange(m - 1, -1, -1)] if 0 else P[0]); d = P[0] - P[3]; d /= np.linalg.norm(d, axis=1, keepdims=True); nn = np.cross(np.gradient(P[0], axis=0), d); nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-9
    if (nn * c[0]).sum(1).mean() < 0: nn = -nn
    if nn[:, 2].mean() * 0 + 1: T = np.stack([mid + nn * th / 2 * (np.cos(k) - 1) * np.sign((nn * (P[0] - F[0][-m:][::-1])).sum(1).mean()) + d * th / 2 * np.sin(k) * 1.0 for k in q], 1)
    return [solid(F, U), solid(T, np.zeros((*T.shape[:2], 2)))], P


@part
def overcoat():                                                                  # heavy black melton, double breasted: stiff, a light pad in the shoulder, folds only where an arm makes them
    v, F, h = cut(.42, 15600, (.15, -8.5), (1.80, -5.4), pad=1, rise=.75, web=.10); x, y, z = v.T; ax = np.abs(x)
    pin = np.maximum(ss(y, -5.9, -5.2), ss(ax - h(y), 2.6, 1.2) * (z > -1.9) * ss(y, -9.0, -8.5)); o = fall(v, F, [(*body(web=.10), 12)], pin, 'coat', 50, .010); V, f = soft(o, F, 6, 1); save('overcoat_sim', V, f)
@part
def leather():
    v, F, h = cut(.42, 15000, (.15, -9.5), (1.95, -5.4), pad=1); x, y, z = v.T; ax = np.abs(x)
    pin = np.maximum(ss(y, -5.9, -5.2), ss(ax - h(y), 2.4, 1.0) * (z > -1.9) * ss(y, -10., -9.5)); o = fall(v, F, [(*body(), 12)], pin, 'leather', 60, .045); V, f = soft(o, F, 2, 1); save('leather_sim', V, f)
@part
def trench():
    v, F, h = cut(.44, 15000, (.15, -9.3), (1.95, -5.4)); x, y, z = v.T; ax = np.abs(x)
    pin = np.maximum(ss(y, -5.9, -5.2), ss(ax - h(y), 2.4, 1.0) * (z > -1.9) * ss(y, -9.8, -9.3)); o = fall(v, F, [(*body(), 12)], pin, 'cotton', 60, .06); V, f = soft(o, F, 2, 1); save('trench_sim', V, f)
@part
def shirt():                                                                     # fine cotton, room in the sleeves
    v, F, h = cut(.20, 16000, (0, -30), (0, -29)); x, y, z = v.T; ax = np.abs(x); o = fall(v, F, [(*body(), 10)], ss(y, -5.4, -4.9), 'cotton', 50, .055); V, f = soft(o, F, 4, 1); save('shirt_sim', V, f)
@part
def scarf():                                                                     # wound twice round her neck, the end tucked in: long folds that climb from one side to the other
    n, k = 361, 150; a = np.linspace(0, 2 * np.pi, n)[:, None]; v = np.linspace(0, 1, k)[None]; r = np.interp(v, [0, .06, .30, .62, .86, .95, 1], [1.36, 1.46, 1.62, 1.86, 2.02, 1.96, 1.72]); y = np.interp(v, [0, .06, .95, 1], [-3.62, -3.48, -5.62, -5.72])
    wob = .10 * np.sin(2 * a + .8) + .06 * np.sin(3 * a + 2.1 + 3 * v) + .05 * np.sin(5 * a + 9 * v); ph = 2.55 * v + a / (2 * np.pi) + wob; f = ph - np.floor(ph); g = np.minimum(f / .62, (1 - f) / .38); fold = 1 - (1 - np.clip(g, 0, 1)) ** 2.2; ph2 = 7.3 * v + 2 * a / (2 * np.pi) + 1.4 * wob + .3 * np.sin(a * 4 + 6 * v); fine = np.sin(2 * np.pi * ph2)
    en = np.sin(np.pi * np.clip(v, 0, 1)) ** .5; R = r + en * (.27 * (fold - .5) + .035 * fine * (.5 + .5 * np.sin(a * 2 + 5 * v)) + .05 * np.sin(2 * a + 1 + 2 * v)); c, sn = np.cos(a), np.sin(a); yy = y - (.34 * c + .10 * c * c) + en * (.10 * np.sin(2 * a + 1.3) + .07 * fold)
    P = np.stack([sn * R, yy, -2.70 + .16 * (yy + 4.6) + c * R * .97], -1); P = smooth(smooth(P, 3, 0), 2, 1); P[0] = P[-1] = (P[0] + P[-1]) / 2; put('scarf', [solid(P, np.stack(np.broadcast_arrays(a / (2 * np.pi), v), -1))])
def got(n): z = np.load(f'{W}/{n}.npz'); return z['v'], z['t']
def relax(V, T, k, m=1., mu=.50):                                                        # irons it: k strokes; m: where
    from scipy.sparse import coo_matrix; n = len(V); i = np.r_[T[:, 0], T[:, 1], T[:, 2], T[:, 1], T[:, 2], T[:, 0]]; j = np.r_[T[:, 1], T[:, 2], T[:, 0], T[:, 0], T[:, 1], T[:, 2]]; M = coo_matrix((np.ones(len(i)), (i, j)), (n, n)).tocsr(); M.data[:] = 1; d = np.asarray(M.sum(1)); m = np.broadcast_to(m, n)[:, None]
    for q in range(2 * k): V = V + (.52 if q % 2 == 0 else -mu) * m * (M @ V / d - V)
    return V
def sewn(n, btn, ne, k=0, gap=.62, iron=0, off=.40, press=0, neck=2.42):                                              # what has fallen, ironed, its front edge taken back under the fold of the lapel
    V, T = got(n + '_sim'); V = relax(relax(V.astype(float), T, iron, 1., 0.), T, k); V = relax(V, T, press, np.clip(ss(V[:, 1], -9.6, -7.4) + .55 * ss(np.abs(V[:, 0]), 4.2, 3.2) + .12, 0, 1)) if press else V; V = relax(V, T, 170, ss(np.abs(V[:, 0]), 2.5, 3.5) * ss(V[:, 1], -10.5, -8.6), 0.) if press else V; U = V, T; x, y, z = V.T; ax = np.abs(x); h = lerp(btn[0], ne[0], np.clip((y - btn[1]) / (ne[1] - btn[1]), 0, 1.6)); m = ~((z > -2.3) & (ax < h + gap * ss(y, btn[1] + .05, btn[1] + .9)) & (y > btn[1])); m &= y < -4.95 - .30 * (z + 2.8) * (z > -2.8); m &= (np.hypot(x, z + 2.75) > neck) | (y < -6.4)
    i = np.full(len(V), -1); i[m] = np.arange(m.sum()); T = i[T]; T = T[(T >= 0).all(1)]; save(n, V[m], T); return Over((U[0], U[1].astype(np.int64)), (lambda b: (b[0], b[1].astype(np.int64)))(body(off)))
def hug(P, f, off, w, it=8):                                                     # as drape, over a shape that is known: moved until it is `off` above it
    h = P.shape; P = P.reshape(-1, 3).copy(); off, w = np.broadcast_to(off, h[:-1]).reshape(-1), np.broadcast_to(w, h[:-1]).reshape(-1)
    for _ in range(it): d = f(P); g = np.stack([f(P + np.eye(3)[i] * .04) - f(P - np.eye(3)[i] * .04) for i in range(3)], 1); g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-9; P -= g * ((d - off) * np.where(d < off, 1, w) * .9)[:, None]
    return P.reshape(h)
def seg(P, L):                                                                   # from every point to a line of points: how far, and how far along it
    P = P.reshape(-1, 3); a, b = L[:-1], L[1:]; d = b - a; q = (d * d).sum(1) + 1e-12; s = np.r_[0, np.cumsum(np.sqrt(q))]; D, S = np.full(len(P), 1e9), np.zeros(len(P))
    for i in range(len(a)): k = np.clip(((P - a[i]) @ d[i]) / q[i], 0, 1); e = np.linalg.norm(P - a[i] - k[:, None] * d[i], axis=1); m = e < D; D[m] = e[m]; S[m] = s[i] + k[m] * (s[i + 1] - s[i])
    return D, S
def slab(P, edge, sewn_=None, th=.13, fold=0., under=1.2, up=None, st=None):               # two layers of cloth turned over at their edges. P[u, v]: the face; edge: the free edges, one line; sewn_: edges that are rounded but not stitched; fold: at v = 0 the cloth turns under itself
    h = P.shape[:2]; du, dv = np.gradient(P, axis=0), np.gradient(P, axis=1); n = np.cross(du, dv); n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-9; up = A([0, 0, 1.]) if up is None else up
    if (n * up).sum(2).mean() < 0: n = -n
    for _ in range(3): n = smooth(smooth(n, 1, 0), 1, 1)
    n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-9; d, l = seg(P, edge); e = np.linalg.norm(np.diff(edge, axis=0), axis=1).sum(); l = (l / e * (max(1, round(e * 4.6)) - 1) + .5) / 4.6; q = d if sewn_ is None else np.minimum(d, seg(P, sewn_)[0]); r = th * .62; k = np.sqrt(np.clip(1 - (1 - np.clip(q / r, 0, 1)) ** 2, 0, 1)).reshape(h)[..., None]; mid = P - n * th / 2
    top, bot = mid + n * th / 2 * k, mid - n * th / 2 * k; uv = np.stack([d, l], -1).reshape(*h, 2)
    st = uv if st is None else st; far = lambda q, k=0: (*q, (np.concatenate([np.repeat(st[:, :1], k, 1), st], 1) if k else st).reshape(-1, 2))
    if not fold: return [far(solid_(top, n, uv)), far(solid_(bot, -n, uv, 1))]
    i = P[:, 0] - P[:, 2]; i /= np.linalg.norm(i, axis=1, keepdims=True) + 1e-9; m = n[:, 1]; an = np.linspace(np.pi, 0, 13)[:-1]; ks = np.linspace(under, 0, 9)[:-1]
    C = [np.stack([P[:, 0] - m * (fold * 2 + a * .25) - i * a for a in ks], 1), np.stack([P[:, 0] + i * fold * np.sin(a) - m * fold * (1 - np.cos(a)) for a in an], 1), top]; Q = np.concatenate(C, 1); w = np.repeat(uv[:, :1], len(ks) + len(an), 1)
    return [far(solid(Q, np.concatenate([w, uv], 1)), len(ks) + len(an)), far(solid_(bot, -n, uv, 1))]
def solid_(P, n, uv, flip=0):                                                    # like solid, but its light follows the round of the edge
    du, dv = np.gradient(P, axis=0), np.gradient(P, axis=1); m = np.cross(du, dv); e = np.linalg.norm(m, axis=2, keepdims=True); m /= e + 1e-12; m = np.where((m * n).sum(2, keepdims=True) < 0, -m, m); m = np.where(e < 1e-7, n, m); t = net(*P.shape[:2]); return P.reshape(-1, 3), m.reshape(-1, 3), uv.reshape(-1, 2), t[:, ::-1] if flip else t
def ease(n, k=2.2): t = np.linspace(0, 1, n); return 1 - (1 - t) ** k                # rows that crowd towards the free edge
def revere(O, btn, ne, pk, nc, belly, lift=.30, th=.13, base=.02):         # a lapel (right half): it rolls over from the button to the neck, runs out to its peak and back to the notch, and from there it is sewn to the collar
    n, k, w = 120, 60, 56; q = np.linspace(0, 1, 2001); rl = np.c_[lerp(btn[0], ne[0], q) - .10 * np.sin(np.pi * q), lerp(btn[1], ne[1], q)]; u2 = q[np.argmax(rl[:, 1] > pk[1] + (nc[1] - pk[1]) / (nc[0] - pk[0]) * (rl[:, 0] - pk[0]))] - .05; up = u2 - .20          # three parts of the fold: what looks at the long edge, what looks at the top of the peak (only from below its line), and the rest, which only sees the notch. Any other way the cloth would lie twice
    t = np.r_[np.linspace(0, up, n), np.linspace(up, u2, k + 1)[1:], np.linspace(u2, 1, 61)[1:]]; ro = np.c_[lerp(btn[0], ne[0], t) - .10 * np.sin(np.pi * t), lerp(btn[1], ne[1], t)]; s = np.linspace(0, 1, n)[:, None]
    be = (1 - s) ** 3 * A([btn]) + 3 * s * (1 - s) ** 2 * A([belly[0]]) + 3 * s * s * (1 - s) * A([belly[1]]) + s ** 3 * A([pk]); ed = np.r_[be, A([pk]) + np.linspace(0, 1, k + 1)[1:, None] * (A([nc]) - A([pk])), np.repeat(A([nc], float), 60, 0)]
    v = ease(w); X = ro[:, None] + v[None, :, None] * (ed - ro)[:, None]; dist = seg(np.concatenate([X, 0 * X[..., :1]], 2), np.c_[rl[::40], 0 * rl[::40, 0]])[0].reshape(X.shape[:2]); tall = ss(X[..., 1], btn[1] - .2, btn[1] + 1.6); q = X.reshape(-1, 2); g, r = O.g(q).reshape(dist.shape), O.s(q).reshape(dist.shape)          # every height is told by the place alone, not by the row: no crease can come from the net
    off = th + base + tall * (lift * np.exp(-(dist / .60) ** 2) + .06 * ss(dist, .5, 2.3)) + .015 * np.sin(X[..., 1] * 1.7 + X[..., 0]) * tall; P = np.concatenate([X, (lerp(g, r, ss(dist, .5, 1.5)) + off)[..., None]], 2)
    return P, P[:, -1]
def turned(base, top, t, n=170, m=60, th=.15, bow=.16, wav=.03, seed=0., sit=None):          # a collar turned up. base: where it is sewn, from the notch round to the middle of the back; top: its free edge; t: which point answers to which
    u = np.linspace(0, 1, n) ** 1.25; a, b = (PchipInterpolator(t, A(q, float))(u) for q in (base, top)); a, b = (smooth(q[:, None], 6, 0)[:, 0] for q in (a, b)); a = a if sit is None else smooth((a + ss(u, .20, .27)[:, None] * (sit(a) - a))[:, None], 2, 0)[:, 0]; v = ease(m, 1.9); P = a[:, None] + v[None, :, None] * (b - a)[:, None]
    c = P - A([0, 0, -2.75]); c[..., 1] = 0; c /= np.linalg.norm(c, axis=2, keepdims=True) + 1e-9; far = ss(u, .02, .30)[:, None]                                # it leaves the seam upright and leans out as it climbs
    return P - c * (bow * np.sin(np.pi * v ** .75)[None] * far)[..., None] + c * ((wav * np.sin(u * 8 + 1.2 + seed)[:, None] + wav * .4 * np.sin(u * 19 + seed * 3)[:, None]) * v[None] ** 2)[..., None]
def flat(V, T):                                                                  # a piece of cloth laid flat with the least stretch (least squares conformal map): where each point of it lies on the bolt, one unit for one unit, its threads upright
    from scipy.sparse import coo_matrix, bmat, identity; from scipy.sparse.linalg import spsolve
    p = V[T]; a, b = p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]; x1 = np.linalg.norm(a, axis=1) + 1e-12; ex = a / x1[:, None]; x2 = (b * ex).sum(1); y2 = np.linalg.norm(b - x2[:, None] * ex, axis=1) + 1e-9; ar = np.sqrt(x1 * y2); n, m = len(V), len(T); r = np.arange(m)
    W = [((x2 - x1) / ar, y2 / ar), (-x2 / ar, -y2 / ar), (x1 / ar, 0 * ar)]; R = sum(coo_matrix((w[0], (r, T[:, k])), (m, n)).tocsr() for k, w in enumerate(W)); I = sum(coo_matrix((w[1], (r, T[:, k])), (m, n)).tocsr() for k, w in enumerate(W)); M = bmat([[R, -I], [I, R]]).tocsc()
    lo, hi = np.argmin(V[:, 1]), np.argmax(V[:, 1]); pin = A([lo, hi, n + lo, n + hi]); val = A([0, 0, 0, np.linalg.norm(V[hi] - V[lo])]); free = np.setdiff1d(np.arange(2 * n), pin); q = np.zeros(2 * n); q[pin] = val; F = M[:, free]; q[free] = spsolve((F.T @ F + 1e-7 * identity(F.shape[1])).tocsc(), -F.T @ (M[:, pin] @ val)); u = np.stack([q[:n], q[n:]], 1)
    e = np.r_[T[:, [0, 1]], T[:, [1, 2]]]; u *= np.median(np.linalg.norm(V[e[:, 0]] - V[e[:, 1]], axis=1) / (np.linalg.norm(u[e[:, 0]] - u[e[:, 1]], axis=1) + 1e-9)); g = np.linalg.lstsq(np.c_[u, np.ones(n)], V[:, 1], rcond=None)[0][:2]; t = np.arctan2(g[0], g[1]); c, d = np.cos(t), np.sin(t); return np.stack([u[:, 0] * c - u[:, 1] * d, u[:, 0] * d + u[:, 1] * c], 1)
def rigid(V, T, u, k=12):                                                        # and then with its sizes kept: every triangle only turned, the points put where they agree (as rigid as possible)
    from scipy.sparse import coo_matrix, identity; from scipy.sparse.linalg import splu
    p = V[T]; a, b = p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]; x1 = np.linalg.norm(a, axis=1) + 1e-12; ex = a / x1[:, None]; x2 = (b * ex).sum(1); y2 = np.linalg.norm(b - x2[:, None] * ex, axis=1) + 1e-9; X = np.stack([np.zeros((len(T), 2)), np.stack([x1, 0 * x1], 1), np.stack([x2, y2], 1)], 1)
    cot = []
    for i in range(3): d, e = X[:, (i + 1) % 3] - X[:, i], X[:, (i + 2) % 3] - X[:, i]; cot.append(np.clip((d * e).sum(1) / (np.abs(d[:, 0] * e[:, 1] - d[:, 1] * e[:, 0]) + 1e-9), .02, 20))
    n = len(V); E = [((i + 1) % 3, (i + 2) % 3, cot[i]) for i in range(3)]; I = np.concatenate([T[:, a] for a, b, w in E]); J = np.concatenate([T[:, b] for a, b, w in E]); w = np.concatenate([w for a, b, w in E]); W = coo_matrix((np.r_[w, w], (np.r_[I, J], np.r_[J, I])), (n, n)).tocsr(); Lp = coo_matrix((np.asarray(W.sum(1)).ravel(), (range(n), range(n))), (n, n)) - W; S = splu((Lp + 1e-6 * identity(n)).tocsc()); dX = np.concatenate([X[:, a] - X[:, b] for a, b, w in E])
    for _ in range(k):
        du = np.concatenate([u[T[:, a]] - u[T[:, b]] for a, b, w in E]); M = np.einsum('ni,nj,n->nij', du, dX, w).reshape(3, -1, 2, 2).sum(0); c, d = M[:, 0, 0] + M[:, 1, 1], M[:, 1, 0] - M[:, 0, 1]; r = np.hypot(c, d) + 1e-12; c, d = np.tile(c / r, 3), np.tile(d / r, 3); g = np.stack([c * dX[:, 0] - d * dX[:, 1], d * dX[:, 0] + c * dX[:, 1]], 1) * w[:, None]; B_ = np.zeros((n, 2)); np.add.at(B_, I, g); np.add.at(B_, J, -g); m = u.mean(0); u = S.solve(B_ + 1e-6 * u); u += m - u.mean(0)
    q = np.concatenate([np.linalg.norm(u[T[:, a]] - u[T[:, b]], axis=1) for a, b, w in E]) / (np.linalg.norm(dX, axis=1) + 1e-9); print('   a piece laid flat: sizes kept within %.0f%% (nine points in ten)' % (100 * np.percentile(np.abs(q - 1), 90)), flush=True); return u
def pieces(V, T):                                                                # the pattern of the coat: two fronts, two backs, two sleeves; every piece with its own points, so the threads stop at the seams
    c = V[T].mean(1); ax = np.abs(c[:, 0]); arm = ax - 5.15 - .10 * (c[:, 1] + 6.4) - .055 * (c[:, 2] + 2.6) ** 2 > 0; k = np.where(arm, 4 + (c[:, 2] < -2.8), np.where(c[:, 2] > -2.75, 0, 2)) * 10 + (c[:, 0] > 0); O = []
    for g in np.unique(k):
        t = T[k == g]; i = np.unique(t); m = np.full(len(V), -1); m[i] = np.arange(len(i)); v, t = V[i], m[t]
        if g >= 40: y = v[:, 1]; w = (y + 6.85) / -6.35; r = np.arctan2(v[:, 2] + 2.8, np.abs(v[:, 0]) - lerp(4.55, 5.45, w)); r = np.where(r < -2.6, r + 2 * np.pi, r) if g < 50 else r; u = np.stack([r * 1.12 + 40, y], 1)                    # the sleeve is a tube: unrolled round the arm
        else:
            from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; e = np.r_[t[:, :2], t[:, 1:]]; l = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(v), len(v))))[1]; b = l == np.bincount(l).argmax(); u = np.stack([v[:, 0], v[:, 1]], 1); tb = t[b[t].all(1)]; z = np.full(len(v), -1); z[b] = np.arange(b.sum()); u[b] = rigid(v[b], z[tb], flat(v[b], z[tb])); x0 = np.abs(v[:, 0]) < .35; u[:, 0] -= np.median(u[x0 & b, 0]) if (x0 & b).any() else 0
            if np.corrcoef(u[b, 0], np.abs(v[b, 0]))[0, 1] < 0: u[:, 0] *= -1
        O.append((v, u, t, i))
    return O
# where a heavy coat breaks: [the line of the fold, x > 0 being her left; how wide, how high, on which face (1 front, -1 back)]
FOLDS = [([(4.35, -7.05), (3.95, -7.75), (3.35, -8.75), (3.0, -9.9)], .30, .115, 1), ([(4.62, -7.75), (4.25, -8.55), (3.75, -9.6), (3.45, -10.7)], .24, .085, 1), ([(4.15, -9.2), (3.7, -10.2), (3.2, -11.2)], .22, .06, 1),                      # from the armhole down across the chest
         ([(1.5, -10.4), (2.4, -10.75), (3.3, -11.5)], .22, .05, 1), ([(1.5, -12.6), (2.2, -12.45), (3.0, -12.9)], .20, .05, 1),                                                                                                                 # what the buttons pull
         ([(5.35, -7.6), (5.75, -8.6), (5.95, -9.9), (5.85, -11.0)], .26, .09, 1), ([(5.05, -9.6), (5.5, -10.5), (6.0, -11.1)], .22, .08, 1), ([(5.0, -11.4), (5.6, -11.9), (6.2, -12.2)], .22, .09, 1), ([(5.1, -12.7), (5.7, -12.9), (6.25, -12.8)], .20, .08, 1),    # the sleeve: one long twist, and the crescents above the elbow
         ([(3.9, -7.0), (3.4, -8.4), (3.05, -10.2), (2.9, -12.2)], .36, .10, -1), ([(1.6, -7.6), (1.35, -9.4), (1.45, -11.4), (1.6, -13.4)], .40, .08, -1), ([(5.3, -9.3), (5.6, -10.4), (6.0, -11.2)], .24, .08, -1)]
def crease(V, T, seed=4):                                                        # a fold is a soft ridge with a hollow on the side it falls from; no two sides of her are the same
    from scipy.interpolate import PchipInterpolator as C; N = normals(V, T); O = Over((V, T)); r = np.random.default_rng(seed); D = np.zeros(len(V)); near = lambda x, y, k: O.t.ray_cast((float(x), float(y), 9. * k), (0, 0, -float(k)))[0]
    for s in (1, -1):
        for L, w, h, k in FOLDS:
            L = A(L) + r.normal(0, .07, (len(L), 2)); q = C(np.linspace(0, 1, len(L)), L)(np.linspace(0, 1, 40)); p = [near(s * x, y, k) for x, y in q]; p = A([c for c in p if c is not None], float)
            if len(p) < 8: continue
            p = smooth(p[:, None], 3, 0)[:, 0]; d, l = seg(V, p); e = np.linalg.norm(np.diff(p, axis=0), axis=1).sum(); t = np.clip(l / e, 0, 1); i = np.clip((t * (len(p) - 1)).astype(int), 0, len(p) - 2); g = p[i + 1] - p[i]; g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-9; sd = np.sign((np.cross(g, V - p[i]) * N).sum(1)) * s * k; wd = w * r.uniform(.85, 1.15) * (.75 + .5 * t); u = d * sd / wd
            D += h * r.uniform(.8, 1.2) * np.sin(np.pi * np.clip(t, 0, 1)) ** .8 * (np.exp(-np.where(u > 0, u * 1.25, u * .8) ** 2) - .55 * np.exp(-((u - 1.45) / .75) ** 2)) * (np.abs(u) < 5)
    return V + N * D[:, None]
def scissors(V, T, f):                                                           # the cloth cut along the line where f = 0 (kept where f > 0), clean through the triangles it crosses
    P, O, new = [tuple(p) for p in V], [], {}
    def at(a, b):
        k = (min(a, b), max(a, b))
        if k not in new: q = f[k[0]] / (f[k[0]] - f[k[1]]); new[k] = len(P); P.append(tuple(V[k[0]] + q * (V[k[1]] - V[k[0]])))
        return new[k]
    g = f > 0; n = g[T].sum(1); O += T[n == 3].tolist()
    for t in T[(n == 1) | (n == 2)].tolist():
        while not (g[t[0]] and not g[t[2]]) : t = t[1:] + t[:1]
        a, b, c = t
        if g[b]: x, y = at(a, c), at(b, c); O += [[a, b, y], [a, y, x]]
        else: O += [[a, at(a, b), at(a, c)]]
    P, O = A(P, float), A(O, np.int64); i = np.unique(O); m = np.full(len(P), -1); m[i] = np.arange(len(i)); return P[i], m[O]
def lay(n, V, T):                                                                # saved with the light of the whole cloth: a seam has no step of its own
    N = normals(V, T); L = pieces(V, T); put(n, [(v, N[i], u, t.astype(np.uint32)) for v, u, t, i in L])
@part
def overcoat_front():                                                            # double breasted: her right side laps over the left, down to the hem; the collar is sewn to the lapels and to the shoulders
    V, T = got('overcoat_sim'); hold = lambda V: 1 - ss(V[:, 1], -5.7, -5.1); V = relax(V.astype(float), T, 4, hold(V)); V = relax(V, T, 160, hold(V) * np.clip(ss(V[:, 1], -9.6, -7.4) + .55 * ss(np.abs(V[:, 0]), 4.2, 3.2) + .12, 0, 1)); V = relax(V, T, 170, hold(V) * ss(np.abs(V[:, 0]), 2.5, 3.5) * ss(V[:, 1], -10.5, -8.6), 0.); V = crease(V, T.astype(np.int64)); T = T.astype(np.int64); under = (lambda b: (b[0], b[1].astype(np.int64)))(body(.40))
    x, y, z = V.T; ax = np.abs(x); h = lerp(.12, 1.80, np.clip((y + 8.55) / 3.2, 0, 1.6)); op = np.minimum(h, 1.80) + .50 * ss(y, -8.5, -7.65) * ss(y, -5.9, -6.6) - .30 * ss(y, -6.0, -5.3); CUT = np.where((z > -2.3) & (y > -8.55), ax - op, 1.); G = [(V, T), under]
    PK, NC, NE = (4.12, -6.16), (3.02, -6.66), (1.80, -5.35); L = []
    P, e = revere(Over(*G), (-.30, -9.05), NE, PK, NC, ((1.7, -9.55), (3.15, -8.45))); gr = lambda P: P[..., :2] @ A([[.80, .60], [-.60, .80]]); a = slab(P, e, np.r_[e, P[-1][::-1]], fold=.13, st=gr(P)); L += a                                       # her left lapel, below
    k = A([-1, 1, 1]); O = Over((V * k, T[:, ::-1]), (under[0] * k, under[1][:, ::-1]), *[(q[0] * k, q[3][:, ::-1].astype(np.int64)) for q in a[:1]]); Q, f = revere(O, (-1.78, -9.90), NE, PK, NC, ((.9, -10.25), (3.05, -8.60))); b = slab(Q, f, np.r_[f, Q[-1][::-1]], fold=.13, st=gr(Q)); L += [mirror(q) for q in b]          # her right one, over it
    u = np.linspace(-9.35, -16.3, 120)[:, None]; w = ease(40, 1.8)[None]; X = lerp(-.9, np.where(u > -9.9, 1.76 - .78 * (u + 9.9), 1.76 + .14 * ss(u, -9.9, -10.7)), w); Y = np.broadcast_to(u, X.shape); O = Over((V, T)); F = np.stack([X, Y, O.Z(X, Y) + .02 + .15 * ss(X, -.8, .6)], -1); F[..., 2] = smooth(smooth(F[..., 2], 3, 0), 3, 1); put('overcoat_lapels', L); put('overcoat_lap', slab(F, F[:, -1], F[0], th=.13, st=F[..., :2])); L = []; B0 = []      # the front that laps over
    N = Over((V, T))
    for s, R in ((1, P), (-1, Q)):                                                       # the collar: along the gorge of each lapel, then on to the shoulder and round the neck
        g = R[-1][::-1]; gd = np.r_[0, np.cumsum(np.linalg.norm(np.diff(g, axis=0), axis=1))]; at = lambda d: A([np.interp(d, gd, g[:, i]) for i in range(3)]) - A([0, 0, .06])
        on = lambda q: N.drape(A([[(s * a, b, c) for a, b, c in q]], float), .06, 1., 6)[0] * A([s, 1, 1]); base = [at(.0), at(.55), at(1.10), *on([(2.34, -5.20, -1.60), (2.36, -4.85, -2.40), (2.06, -4.80, -3.40), (1.15, -4.85, -4.40), (0, -4.90, -4.80)])];  top = [(3.52, -5.02, .02), (3.50, -4.62, -.50), (3.42, -4.22, -1.00), (3.26, -3.72, -1.90), (3.04, -3.30, -2.80), (2.48, -2.86, -4.02), (1.26, -2.58, -4.94), (0, -2.52, -5.20)]
        C = turned(base, top, [0, .10, .20, .34, .46, .62, .82, 1], sit=on); B0 += [C[45:, 0] * A([s, 1, 1]) * A([s, 1, 1])]; e = np.r_[C[0], C[1:, -1]]; me = C[:, 22]; al = np.r_[0, np.cumsum(np.linalg.norm(np.diff(me, axis=0), axis=1))]; hi = np.concatenate([np.zeros((len(C), 1)), np.cumsum(np.linalg.norm(np.diff(C, axis=1), axis=2), axis=1)], 1); q = slab(C, e, th=.15, st=np.stack([np.broadcast_to((al - al[-1])[:, None], hi.shape), hi], -1), up=(lambda c: c / np.linalg.norm(c, axis=2, keepdims=True))((C - A([0, 0, -2.75])) * A([1, 0, 1]))); L += q if s > 0 else [mirror(j) for j in q]
    put('overcoat_collar', L)
    ang = lambda q: np.arctan2(np.abs(q[..., 0]), -(q[..., 2] + 2.75)); rad = lambda q: np.hypot(q[..., 0], q[..., 2] + 2.75); b = np.mean(B0, 0)[::-1]; q = ang(V); r0, y0 = np.interp(q, ang(b), rad(b)), np.interp(q, ang(b), b[:, 1]); CUT = np.minimum(CUT, np.where((rad(V) < r0 + .6) & (q < ang(b)[-1] + .3), y0 + lerp(.20, .40, ss(rad(V), r0, r0 + .12)) - V[:, 1], 1.))      # inside the collar it ends just above the seam
    lay('overcoat', *scissors(V, T, CUT)); O = Over((V, T), (F.reshape(-1, 3), net(*F.shape[:2]).astype(np.int64)[:, [0, 1, 2]])); json.dump({'btn': [[a * 1.42, b, round(O.z(a * 1.42, b), 3)] for b in (-10.35, -12.6) for a in (-1, 1)]}, open(W + '/overcoat.json', 'w'))
@part
def roll():                                                                      # the roll of a turtleneck, in soft knit, and the jersey below it
    a = np.linspace(0, 2 * np.pi, 241); K = A([(1.62, -5.9), (1.50, -5.2), (1.40, -4.5), (1.33, -3.75), (1.32, -3.42), (1.36, -3.22), (1.45, -3.14), (1.57, -3.19), (1.65, -3.40), (1.69, -3.78), (1.73, -4.20), (1.79, -4.62), (1.80, -4.80), (1.74, -4.88), (1.66, -4.82)]); k = spline(K, 90); r, y = k.T; c, sn = np.cos(a)[:, None], np.sin(a)[:, None]
    f = ss(np.arange(90), 30, 60)[None]; w = .012 * np.sin(y[None] * 5.5 + 1.1 * np.sin(a * 2 + .7)[:, None] + .5 * np.sin(a * 5)[:, None]) + .028 * np.sin(a * 3 + 1)[:, None] + .015 * np.sin(a * 7 + 2)[:, None]; R = r[None] + f * w; tilt = .30 * c + .10 * c * c
    P = np.stack([sn * R, y[None] - tilt * ss(y, -6.3, -4.8)[None] + f * .05 * np.sin(a * 2 + 2)[:, None], -2.70 + .16 * (y[None] + 4.6) + c * R * .97], -1); uv = np.stack(np.broadcast_arrays(a[:, None] / (2 * np.pi), np.linspace(0, 1, 90)[None]), -1); put('roll', [solid(P, uv)])
    v, t = body(.13, 0, .12, -14); m = (v[:, 1] < -4.25) & (np.abs(v[:, 0]) < 3.15); v, f = keep(v, t.tolist(), m); save('jersey', v, f)
def bead(L, r, k=10):                                                            # a rolled edge along a line
    L = A(L, float); d = np.gradient(L, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; u = np.cross(d, [0, 0, 1.]); u /= np.linalg.norm(u, axis=1, keepdims=True) + 1e-9; w = np.cross(d, u); q = np.linspace(0, 2 * np.pi, k + 1); P = L[:, None] + r * (u[:, None] * np.cos(q)[None, :, None] + w[:, None] * np.sin(q)[None, :, None]); return solid(P, np.zeros((*P.shape[:2], 2)))
def lie(O, ne, nc, ct, out, th=.11, lift=.18, ro_=None, base=.50):                          # a collar turned down: from the notch over the shoulder to the middle of the back
    n, k = 100, 9; E, C, T_ = (*ne, O.z(*ne, .36)), (*nc, O.z(*nc, .16)), (*ct, O.z(*ct, .20)); ro = spline([E, *(ro_ or [(1.98, -4.80, -1.55), (2.02, -4.36, -2.45), (1.80, -4.05, -3.5), (1.15, -3.90, -4.2), (0, -3.86, -4.45)])], n + k); ou = spline([T_, *out], n)
    ed = np.r_[A([C]) + np.linspace(0, 1, k + 1)[:-1, None] * (A([T_]) - A([C])), ou]; v = np.linspace(0, 1, 34); P = ro[:, None] + v[None, :, None] * (ed - ro)[:, None]; ds = np.linalg.norm(ed - ro, axis=1)[:, None]; dist = ds * v; P[..., 1] += .26 * np.sin(np.pi * v ** .65) * ss(np.arange(n + k), 6, 30)[:, None]
    P = hug(P, dummy, base + th + .05 * ss(dist, .4, 1.6) + lift * np.exp(-(dist / .55) ** 2), ss(v, .3, .95)[None] * .85); P[..., 2] = np.where(P[..., 2] > -1.6, np.maximum(P[..., 2], O.Z(P[..., 0], P[..., 1]) + th), P[..., 2]); P = smooth(smooth(P, 3, 0), 1, 1); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(ed, axis=0), axis=1))]; return finish(P, np.stack([ds * (1 - v), np.repeat(L[:, None], 34, 1)], -1), th, .12)
def strap(O, a=2.55, b=5.05, w=.44, z=-2.80, th=.10):                             # on the shoulder, buttoned near the neck
    u = np.linspace(0, 1, 60); k = np.linspace(-1, 1, 25); x = lerp(b, a, u); wd = w * np.sqrt(np.clip(1 - np.clip((u - .82) / .18, 0, 1) ** 2.2, .0, 1)); X = np.broadcast_to(x[:, None], (60, 25)); Zz = z + wd[:, None] * k[None]; Y = A([[(lambda h: h[0][1] if h[0] else -6.4)(O.t.ray_cast((p, 2, q), (0, -1, 0))) for p, q in zip(i, j)] for i, j in zip(X, Zz)]); Y = gaussian_filter(Y, (2, 2)) + th * (1 - np.abs(k)[None] ** 10) - .02
    return solid(np.stack([X, Y, Zz], -1), np.stack([np.broadcast_to(u[:, None] * 2.5, X.shape), np.broadcast_to(k[None] * .5, X.shape)], -1)), (float(x[-9]), float(Y[-9, 12]), z)
def shirt_front(O, r=1.44, tip=(1.25, -6.05), y0=-3.72, cz=-2.62):               # the collar of a shirt: stands round the neck and falls over itself in two points
    n = 120; a = np.linspace(.03, np.pi, n); ring = lambda a, r: np.stack([np.sin(a) * r, y0 - .42 * np.cos(a) - .12 * np.cos(a) ** 2, cz + np.cos(a) * r * .96], -1); T_ = ring(a, r + .05); t = A([*tip, O.z(*tip, .16)]); m = (tip[0] + .42, tip[1] + .62)
    lo = spline([t, (*m, O.z(*m, .22)), (1.92, -4.95, -1.75), (1.92, -4.58, -2.6), (1.55, -4.38, -3.8), (0, -4.26, -4.42)], n); v = np.linspace(0, 1, 36); P = T_[:, None] + v[None, :, None] * (lo - T_)[:, None]; nr = P - A([0, 0, cz]); nr[..., 1] = 0; nr /= np.linalg.norm(nr, axis=2, keepdims=True)
    P = P + nr * (.10 * np.sin(np.pi * v ** .6) + .05 * (1 - np.exp(-v * 14)))[None, :, None]; P = O.drape(P, .07, 0., 3); s_ = solid(*finish(P, np.stack([np.repeat(np.linspace(0, 1, n)[:, None], 36, 1), np.repeat(v[None], n, 0)], -1), .055, .04, under=.5)); w = np.linspace(0, 1, 10); bn = ring(a, r + .02)[:, None] - w[None, :, None] * A([0, 1.1, 0]); e = P[0]
    return [s_, solid(bn, np.zeros((n, 10, 2))), bead(e, .028)]
def necktie(O, y0=-5.0, w0=1.0):                                                  # silk, with its dimple, and a four in hand knot a little askew
    y = np.linspace(y0 - .35, -13.4, 150); w = w0 * np.interp(-y, [5.3, 5.9, 7.2, 9.5, 13.4], [.23, .31, .45, .60, .74]); c = .045 * np.sin((y + 5.3) * .7); k = np.linspace(-1, 1, 41); X = c[:, None] + w[:, None] * k; z0 = O.Z(0 * y, y) + .10; pl = ss(-y, 5.3, 6.6)[:, None]; dim = np.exp(-(k / .26) ** 2)[None] * np.exp(-((-y + y0 - .55) / .85) ** 2)[:, None]
    P = np.stack([X, np.repeat(y[:, None], 41, 1), z0[:, None] + .13 * (1 - np.abs(k) ** 2.2)[None] * (.55 + .45 * pl) - .11 * dim + .02 * np.sin(y * 1.3)[:, None]], -1); kz = O.z(0, y0 - .1) + .22
    def knot(P): x, y, z = P.T; u = (y - y0) / .42; xx = x - .03 - .05 * u; w = .33 + .105 * u; dz = .27 + .03 * u; r = (np.abs(xx / w) ** 2.6 + np.abs((z - kz + .10 * u) / dz) ** 2.4) ** (1 / 2.5); d = smax((r - 1) * .24, np.abs(y - y0 - .03 * (x / .4) ** 2) - .43, .20); return d + .026 * np.exp(-((y - y0 + .20 - .50 * x) / .055) ** 2) + .018 * np.exp(-((y - y0 - .20 - .42 * x) / .05) ** 2) - .012
    v, n, t = mesh(knot, (-.7, y0 - .7, kz - .6), (.7, y0 + .7, kz + .6), .024); return [solid(P, np.stack([X, P[..., 1]], -1)), (v, n, np.c_[v[:, 0], v[:, 1]], t[:, ::-1])], kz
def under(n, O, **k): put(n + '_collar', (lambda L: [q for a in L for q in (a, mirror(a))])(shirt_front(O, **k)))


@part
def blouse():                                                                    # the shirt that shows under a coat: chest only
    v, t = body(.12, 0, .11, -14); v, f = keep(v, t.tolist(), v[:, 1] < -4.95 - .55 * ss(np.abs(v[:, 0]), 1.0, 1.7)); save('blouse', v, f); O = Over((v, tri(f)), blur=1.); under('blouse', O); L, kz = necktie(O); put('blouse_tie', L)
@part
def leather_front():                                                             # a trench of black leather: wide lapels, a collar that lies down, straps
    O = sewn('leather', (.12, -9.55), (1.72, -5.30), 10, iron=22, off=.36); P, U = lapel(O, (.12, -9.55), (1.72, -5.30), (3.95, -6.35), (2.95, -6.62), ((2.3, -9.3), (3.45, -8.2)), th=.09)[0]; C, V = lie(O, (1.72, -5.30), (2.95, -6.60), (3.62, -5.98), [(3.75, -5.55, -1.30), (3.62, -5.05, -2.5), (3.05, -4.85, -3.75), (1.9, -5.0, -4.75), (0, -5.2, -5.1)], th=.09); S, b = strap(O, 3.35, 5.15)
    L = [solid(P, U), solid(C, V), S]; put('leather_front', L + [mirror(q) for q in L]); json.dump({'strap': b}, open(W + '/leather.json', 'w'))
@part
def trench_front():                                                              # the classic one, in dark gabardine, collar half up
    O = sewn('trench', (.12, -9.35), (1.85, -5.35), 10, iron=4, off=.38); P, U = lapel(O, (.12, -9.35), (1.85, -5.35), (4.10, -6.15), (3.00, -6.62), ((2.2, -9.2), (3.4, -8.1)))[0]; z = O.z
    S, _ = stand([(2.55, -6.15, z(2.55, -6.15, .10)), (2.42, -5.45, -1.05), (2.32, -4.95, -2.3), (1.85, -4.55, -3.7), (.9, -4.40, -4.45), (0, -4.36, -4.62)], [(3.85, -4.95, -.35), (3.72, -4.15, -1.25), (3.50, -3.55, -2.6), (2.75, -2.95, -4.2), (1.3, -2.6, -5.2), (0, -2.55, -5.45)], wav=.07, seed=2.); T_, b = strap(O, 3.45, 5.15); L = [solid(P, U), *S, T_]; L = L + [mirror(q) for q in L]
    put('trench_front', L); json.dump({'strap': b}, open(W + '/trench.json', 'w'))
@part
def cape_front():                                                                # wool hung from the neck: it spans every hollow, and below the shoulders it can only fall in folds
    from scipy.spatial import ConvexHull; n, m, C = 720, 150, -2.75; th = np.linspace(0, 2 * np.pi, n, endpoint=False); y = -4.62 - 10.38 * np.linspace(0, 1, m) ** 1.7; q = np.linspace(.3, 9, 260); env = lambda P: smin(dummy(P, 0), armf(np.c_[np.abs(P[:, 0]), P[:, 1:]]), 1.6) - .30; E_ = []
    for h in y:
        X, Z = np.sin(th)[:, None] * q, C + np.cos(th)[:, None] * q; f = env(np.c_[X.ravel(), np.full(X.size, h), Z.ravel()]).reshape(X.shape) < 0; i = np.where(f.any(1), f.shape[1] - 1 - np.argmax(f[:, ::-1], 1), 0); p = np.c_[np.sin(th) * q[i], np.cos(th) * q[i]]; H = p[ConvexHull(p).vertices]; H = np.r_[H, H[:1]]; d = np.c_[np.sin(th), np.cos(th)]; best = np.zeros(n)
        for u, w in zip(H[:-1], H[1:]): e = w - u; det = d[:, 0] * e[1] - d[:, 1] * e[0]; det = np.where(np.abs(det) < 1e-9, 1e-9, det); t = (u[0] * e[1] - u[1] * e[0]) / det; k = (u[0] * d[:, 1] - u[1] * d[:, 0]) / det; best = np.where((k >= -1e-6) & (k <= 1 + 1e-6) & (t > 0), np.maximum(best, t), best)
        E_.append(best)
    R = gaussian_filter(np.maximum.accumulate(A(E_), 0), (6, 7), mode=('nearest', 'wrap')).T; g = np.random.default_rng(11); wd = np.interp(y, [-15, -9, -6.9, -5.6], [1, .85, .38, 0]); arc = np.gradient(np.arctan2(np.sin(th) * R[:, 60], np.cos(th) * R[:, 60] * 1.)); F = np.zeros((n, m)); c = 0.; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.c_[np.sin(th) * R[:, 90], np.cos(th) * R[:, 90]], axis=0), axis=1))]; L_ = L[-1] + .02; c = .25
    while c < L_: w = g.uniform(.24, .46); d = (L - c + L_ / 2) % L_ - L_ / 2; dr = g.normal(0, .10); top = g.uniform(.0, .9); F += (g.uniform(.55, 1.15) * np.exp(-((d[:, None] - dr * (y + 7)[None] * .4) / (w * np.interp(y, [-15, -6], [1.15, .75]))) ** 2)) * ss(y, -5.7 - top, -8.6 - top)[None]; c += w * g.uniform(2.1, 3.0)
    R = R + .06 + F * wd[None] * .52 + .02 * np.sin(3 * th)[:, None]; P = np.stack([np.sin(th)[:, None] * R, np.broadcast_to(y, (n, m)) + .16 * np.cos(th)[:, None] * ss(y, -6, -4.6)[None] * -1, C + np.cos(th)[:, None] * R], -1)
    k = 520; op = np.interp(-y, [4.6, 5.6, 7, 9, 15], [.62, .56, .42, .34, .36]); xe = op * np.interp(-y, [4.6, 15], [1.3, 2.6]); Q = np.zeros((k, m, 3)); u = np.linspace(0, 1, k)
    for j in range(m): a = np.arctan2(op[j], 1.6); w = a + u * (2 * np.pi - 2 * a); Q[:, j] = np.stack([np.interp(w, np.r_[th, 2 * np.pi], np.r_[P[:, j, i], P[0, j, i]]) for i in range(3)], -1)
    Q = smooth(Q, 2, 1); v_, n_, u_, t_ = solid(Q, np.zeros((k, m, 2))); L = [(v_, -n_, u_, t_[:, ::-1]) if (n_[:, 2] * np.sign(v_[:, 2] - C)).mean() < 0 else (v_, n_, u_, t_)]; T_ = []
    for s_ in (0, 1):                                                            # along the slit the lining is turned out
        j0 = int(np.argmax(y < -5.92)); W_ = Q[:60, j0:] if s_ == 0 else Q[::-1][:60, j0:]; e = W_[0]; wide = np.interp(e[:, 1], [-15, -9, -6.3, -5.9], [1.5, 1.25, .85, .62]); v = np.linspace(0, 1, 34); ds = np.r_[np.zeros((1, W_.shape[1])), np.cumsum(np.linalg.norm(np.diff(W_, axis=0), axis=2), 0)]; G = np.stack([[[np.interp(wide[j] * x, ds[:, j], W_[:, j, i]) for i in range(3)] for x in v] for j in range(W_.shape[1])]); nn = np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1)); nn /= np.linalg.norm(nn, axis=2, keepdims=True) + 1e-9
        if nn[..., 2].mean() < 0: nn = -nn
        G = G + nn * (.07 + .16 * np.exp(-(wide[:, None] * v[None] / .22) ** 2) + .05 * np.sin(v * np.pi)[None])[..., None]; T_.append(solid(*finish(G, np.stack([wide[:, None] * (1 - v)[None], np.repeat(e[:, 1:2], 34, 1)], -1), .06, .09, under=.1)))
    put('cape', L); put('cape_lining', T_); S, _ = stand([(1.02, -5.62, -.70), (1.75, -5.08, -1.30), (2.05, -4.62, -2.45), (1.7, -4.42, -3.8), (.85, -4.35, -4.5), (0, -4.33, -4.68)], [(2.15, -4.10, -.05), (2.95, -3.50, -1.05), (3.05, -2.95, -2.6), (2.45, -2.40, -4.1), (1.2, -2.05, -5.0), (0, -2.0, -5.2)], wav=.04, seed=4.); put('cape_front', S + [mirror(q) for q in S])
    j = int(np.argmin(np.abs(y + 6.05))); json.dump({'at': [[float(x) for x in Q[0, j]], [float(x) for x in Q[-1, j]]]}, open(W + '/cape.json', 'w'))
@part
def vest():                                                                      # the waistcoat of the office, over a shirt with room in its sleeves
    V, T = got('shirt_sim'); V = relax(V.astype(float), T, 3); m = V[:, 1] < -4.9 - .3 * (V[:, 2] + 2.8) * (V[:, 2] > -2.8); V, f = keep(V, T.tolist(), m); save('shirt', V, f); bd = body(.14, 0, .14, -14); O = Over((V, f), (bd[0], bd[1].astype(np.int64)), blur=2.4); m = 90; y = np.linspace(-5.25, -14, m); inn = np.interp(-y, [5.25, 6.2, 7.6, 9.4, 14], [1.95, 1.72, 1.15, .06, -.10]); out = np.interp(-y, [5.25, 6.0, 7.0, 8.0, 9.2, 10.2, 14], [3.35, 3.25, 3.15, 3.25, 3.70, 4.15, 4.2]); v = np.linspace(0, 1, 50); X = inn[:, None] + v[None] * (out - inn)[:, None]; Y = np.repeat(y[:, None], 50, 1); P = np.stack([X, Y, O.Z(X, Y) + .16], -1); P[:14, :, 1] += (ss(np.arange(14), 14, 0)[:, None] * .5); P = O.drape(P, .15, .9, 5); P = smooth(smooth(P, 3, 0), 3, 1)
    F, U = finish(P, np.stack([X, Y], -1), .09); L = [solid(F, U), bead(P[:, 0] - [0, 0, .02], .055), bead(P[:, -1] - [0, 0, .02], .05)]; put('vest', L + [mirror(q) for q in L]); under('vest', O); bd = body(.36, 0, .14, -14); L, kz = necktie(Over((bd[0], bd[1].astype(np.int64)), blur=2.4)); put('vest_tie', L); a_ = np.linspace(0, 2 * np.pi, 121); G = []
    for h in np.linspace(-8.30, -8.72, 9):                                       # a garter round the sleeve, drawn in: it follows the arm it holds
        q = V[(V[:, 0] > 3.9) & (np.abs(V[:, 1] - h) < .10)]; c_ = (q.min(0) + q.max(0)) / 2; w = np.arctan2(q[:, 2] - c_[2], q[:, 0] - c_[0]); r = np.hypot(q[:, 0] - c_[0], q[:, 2] - c_[2]); R = A([np.percentile(r[np.abs((w - t + np.pi) % (2 * np.pi) - np.pi) < .22], 90) if (np.abs((w - t + np.pi) % (2 * np.pi) - np.pi) < .22).any() else np.nan for t in a_[:-1]]); R = gaussian_filter(np.where(np.isfinite(R), R, np.nanmean(R)), 4, mode='wrap'); R = np.r_[R, R[:1]]; G.append(np.c_[c_[0] + np.cos(a_) * R, np.full(121, h), c_[2] + np.sin(a_) * R])
    G = smooth(A(G), 6, 0); C_ = G.mean((0, 1)); k = np.linspace(-1, 1, 9)[:, None]; d = G - C_; d[..., 1] = 0; d /= np.linalg.norm(d, axis=2, keepdims=True); G = G + d * (.02 + .075 * (1 - k ** 4))[..., None]; G[..., 1] -= .16 * (G[..., 0] - C_[0]); g = solid(G, np.zeros((9, 121, 2))); put('vest_band', [g, mirror(g)]); at = G[4, 34]; json.dump({'arm': [float(q) for q in at], 'ch': [[float(a) for a in P[i, 6] + [0, 0, .1]] for i in (50, 58, 66)]}, open(W + '/vest.json', 'w'))


if __name__ == '__main__':
    a = sys.argv[1:]
    for n in (a if a and a[0] != 'pack' else [] if a else list(PARTS)): t = time.time(); PARTS[n](); print(n, 'done %.0fs' % (time.time() - t), flush=True)
    if not a or a[0] == 'pack':
        J, blob = {}, b''
        for f in sorted(os.listdir(W)):
            if f.endswith('.npz') and '_sim' not in f: z = np.load(f'{W}/{f}'); J[f[:-4]] = dict(at=len(blob), n=len(z['v']), m=len(z['t'])); blob += z['v'].tobytes() + z['n'].tobytes() + z['u'].tobytes() + z['t'].astype(np.uint32).tobytes(); 'w' in z and (J[f[:-4]].update(w=len(blob)), globals().update(blob_=z['w'].tobytes())); blob += blob_ if 'w' in z else b''
            if f.endswith('.json'): J[f[:-5] + '_'] = json.load(open(f'{W}/{f}'))
        open(f'{D}/wardrobe.bin', 'wb').write(blob); json.dump(J, open(f'{D}/wardrobe.json', 'w')); print(len(blob) // 1024, 'KB', list(J))

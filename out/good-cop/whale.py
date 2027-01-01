"""The suspect: an inflatable whale of a swimming pool, made here (Blender, bpy). One shape for the two worlds: the room is drawn by Blender (room.py), the office of the detective by three.js, from the same points (python whale.py points OUT.bin).
x = where it looks, z = up, y = its left. k = how much air: 1 as sold, 1.5 about to burst, .3 a rag."""
import json, math, os, sys, numpy as np
NU, NA = 200, 144; TAU = 2 * math.pi
ss = lambda x, a, b: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))
BELLY = math.radians(-16)                                                       # the two seams of the white belly


def noise(x, seed, n=6, lo=1., hi=7.):
    r = np.random.default_rng(seed); return sum(np.sin(x * r.uniform(lo, hi) + r.uniform(0, TAU)) for _ in range(n)) / math.sqrt(n)


def body(k=1., curl=1., seed=3):
    """→ points (NU, NA, 3), from the nose to the root of the tail"""
    u = np.linspace(0, 1, NU) ** 1.0; u = 1 - (1 - u) ** 1.0; u = np.where(u < .12, u ** 1.5 / .12 ** .5, u); th = curl * math.radians(86) * ss(u, .48, 1.02) ** 1.15; ds = np.gradient(u) * 3.05
    x = 1.28 - np.cumsum(np.cos(th) * ds); z = np.cumsum(np.sin(th) * ds); n0, n1 = np.sin(th), np.cos(th)                     # the axis, and what is up for each ring
    f = .36; a = np.clip((f - u) / f, 0, 1); R = np.where(u < f, (1 - a ** 2.5) ** (1 / 2.15), .135 + .865 * np.cos(np.clip((u - f) / (1 - f), 0, 1) * math.pi / 2) ** 1.42); fat = 1 + .34 * (k - 1) * (1 - .55 * ss(u, .55, 1)) if k > 1 else .42 + .58 * k; R = R * .93 * fat
    A = np.linspace(0, TAU, NA, endpoint=False); c, s = np.cos(A), np.sin(A); flat = 1 - .13 * np.clip(-s, 0, 1) ** 1.5 * (1.6 - .6 * min(k, 1.6)); y_ = c[None] * R[:, None] * 1.03; z_ = s[None] * flat[None] * R[:, None]
    loose = np.clip(1.15 - k, .05, 1.) ; L = u * 3.05; d = np.zeros((NU, NA)); wrap = lambda a: (a + math.pi) % TAU - math.pi
    for i, a0 in enumerate((math.pi / 2, BELLY, math.pi - BELLY)):                # along a weld the plastic is drawn in, and folds
        face = (1 - .85 * (1 - ss(u, .22, .36)))[:, None] if i else 1.; q = np.abs(wrap(A - a0))[None] * np.maximum(R[:, None], .05); w = noise(L * 11, seed + i, 7, .8, 2.6)[:, None]; w2 = noise(L * 26, seed + 9 + i, 5, .7, 1.7)[:, None]; d += face * (-.030 * np.exp(-(q / .055) ** 1.4) + .016 * np.exp(-(q / .012) ** 2) + (.012 + .030 * loose) * w * np.exp(-q / .13) * (1 - np.exp(-q / .02)) * 1. + (.006 + .012 * loose) * w2 * np.exp(-q / .06) * (1 - np.exp(-q / .015)))
    fold = noise(L * 4.5 + 0, seed + 20, 5, .8, 2.2)[:, None] * np.cos(A * 3 + 1.)[None]; d += fold * .05 * np.clip(.9 - k, 0, 1); d *= np.clip(R / .35, 0, 1)[:, None]; g = 1 + d / np.maximum(R[:, None], .05); y_, z_ = y_ * g, z_ * g
    return np.stack([x[:, None] - n0[:, None] * z_, y_, z[:, None] + n1[:, None] * z_], -1), (x, z, th, R, u)


def pillow(out, T, folds, k, seed, nr=26, edge=.055):
    """two flat sheets welded along an outline (n, 2) seen from its middle, and blown up. → points, quads, uv (0..1 of its own)"""
    n = len(out); c = out.mean(0); r = np.linspace(0, 1, nr); th = np.arange(n) / n * TAU; w = noise(th * folds, seed, 6, .7, 1.5); h = np.sqrt(np.clip(1 - r ** 2.4, 0, 1)); dist = np.linalg.norm(out - c, axis=1); V, Q, U = [], [], []
    def sheet(sg):
        b = len(V); V.append([*c, sg * T * k]); U.append([.5, .5])
        for i in range(1, nr):
            pull = 1 - .035 * k * np.maximum(w, 0) * r[i] ** 8; p = c + (out - c) * (r[i] * pull)[:, None]; z = sg * (T * k * h[i] * (np.minimum(dist / dist.mean(), 1.25)) ** .6 * (1 + .16 * w * r[i] ** 3 * (1 - r[i]) * 4) + .004)
            for j in range(n): V.append([p[j, 0], p[j, 1], z[j]]); U.append([.5 + .5 * r[i] * math.cos(th[j]), .5 + .5 * r[i] * math.sin(th[j])])
        for j in range(n): t = (b, b + 1 + j, b + 1 + (j + 1) % n); Q.append(t if sg > 0 else t[::-1])
        for i in range(nr - 2):
            for j in range(n): q = (b + 1 + i * n + j, b + 1 + (i + 1) * n + j, b + 1 + (i + 1) * n + (j + 1) % n, b + 1 + i * n + (j + 1) % n); Q.append(q if sg > 0 else q[::-1])
        return b + 1 + (nr - 2) * n
    a, b = sheet(1), sheet(-1); nrm = (out - c) / np.maximum(dist, 1e-6)[:, None]; e = [len(V), len(V) + n]
    for sg in (1, -1):                                                            # the flat border of the weld
        for j in range(n): V.append([*(out[j] + nrm[j] * edge * (1 + .18 * w[j])), sg * .004 + .012 * w[j]]); U.append([.5 + .5 * math.cos(th[j]), .5 + .5 * math.sin(th[j])])
    for j in range(n): j1 = (j + 1) % n; Q += [(a + j, e[0] + j, e[0] + j1, a + j1), (b + j1, e[1] + j1, e[1] + j, b + j), (e[0] + j, e[1] + j, e[1] + j1, e[0] + j1)]
    return np.array(V), Q, np.array(U)


def spline(P, n=96):
    P = np.array(P, float); m = len(P); t = np.linspace(0, m, n, endpoint=False); i = t.astype(int); f = (t - i)[:, None]; g = lambda o: P[(i + o) % m]; return .5 * (2 * g(0) + (g(1) - g(-1)) * f + (2 * g(-1) - 5 * g(0) + 4 * g(1) - g(2)) * f ** 2 + (3 * g(0) - g(-1) - 3 * g(1) + g(2)) * f ** 3)


TAIL = spline([(0., -.30), (.26, -.24), (.66, -.02), (1.02, .34), (1.10, .62), (.80, .60), (.42, .46), (.14, .34), (0., .22), (-.14, .34), (-.42, .46), (-.80, .60), (-1.10, .62), (-1.02, .34), (-.66, -.02), (-.26, -.24)], 128)     # x = across, y = backwards
FIN = spline([(0., -.24), (.30, -.27), (.66, -.16), (.92, .08), (.96, .30), (.70, .30), (.36, .25), (.05, .24), (-.06, .0)], 96)                                                                                                        # x = away from the body, y = backwards


def place(V, o, X, Y): X, Y = np.array(X, float), np.array(Y, float); X /= np.linalg.norm(X); Y -= X * X.dot(Y); Y /= np.linalg.norm(Y); return np.array(o) + V[:, :1] * X + V[:, 1:2] * Y + V[:, 2:3] * np.cross(X, Y)


def whale(k=1., curl=1., flap=0., wag=0.):
    """→ points, faces, uv, material of each face (0 body, 1 blue, 2 clear plastic, 3 white)"""
    P, (x, z, th, R, u) = body(k, curl); V = [P.reshape(-1, 3)]; Q, U, M = [], [], []; A = np.linspace(0, 1, NA, endpoint=False); U.append(np.stack(np.meshgrid(u, A, indexing='ij'), -1).reshape(-1, 2))
    for i in range(NU - 1):
        for j in range(NA): j1 = (j + 1) % NA; Q.append((i * NA + j, i * NA + j1, (i + 1) * NA + j1, (i + 1) * NA + j)); M.append(0)
    def add(v, q, uv, m): b = sum(map(len, V)); V.append(v); Q.extend(tuple(i + b for i in f) for f in q); U.append(uv); M.extend([m] * len(q))
    kk = min(k, 1.35) ** .8; t = th[-1]; v, q, uv = pillow(TAIL, .15, 15, kk, 41); d = np.array([-math.cos(t), 0, math.sin(t)]); a = math.radians(38 * curl + wag); back = np.array([d[0] * math.cos(a) - d[2] * math.sin(a), 0, d[0] * math.sin(a) + d[2] * math.cos(a)]) if False else None
    bd = np.array([-math.cos(t * .62 + math.radians(wag)), 0, math.sin(t * .62 + math.radians(wag))]); add(place(v, [x[-1] - .03 * d[0], 0, z[-1] - .03 * d[2]], [0, 1, 0], bd), q, uv, 1)
    i = int(np.argmin(np.abs(u - .43)))
    for s in (1, -1): v, q, uv = pillow(FIN, .105, 11, kk, 52 + s); an = math.radians(-26 + flap); w = np.array([-.42, s * math.cos(an), math.sin(an)]); add(place(v, [x[i] + .1, s * R[i] * .93, -R[i] * .36], w, [-1, 0, -.30]), q if s > 0 else [f[::-1] for f in q], uv, 1)
    i = int(np.argmin(np.abs(u - .295))); top = np.array([x[i], 0, z[i] + R[i] - .015])                                      # the blowhole is the valve
    for r0, r1, h0, h1, m in ((.135, .125, -.01, .02, 2), (.082, .078, .0, .10, 2)):
        n = 40; c = np.array([(math.cos(j / n * TAU), math.sin(j / n * TAU)) for j in range(n)]); ring = lambda r, h: np.c_[top[0] + c[:, 0] * r, top[1] + c[:, 1] * r, np.full(n, top[2] + h)]; vv = np.vstack([ring(r0, h0), ring(r1, h1), ring(r1 * .72, h1), ring(r1 * .70, h0)]); qq = [(a * n + j, a * n + (j + 1) % n, (a + 1) * n + (j + 1) % n, (a + 1) * n + j) for a in range(3) for j in range(n)]; add(vv, qq, np.zeros((len(vv), 2)), m)
    return np.vstack(V), Q, np.vstack(U), np.array(M), top


def plug(top, up=0.):
    """the cap of the valve"""
    n = 40; c = np.array([(math.cos(j / n * TAU), math.sin(j / n * TAU)) for j in range(n)]); H = [(.0, .165), (.075, .165), (.098, .150), (.102, .118), (.094, .104), (.056, .100), (.050, .02), (0., .02)]; V = np.vstack([np.c_[c * r, np.full(n, h)] for r, h in H]); Q = [(a * n + j, a * n + (j + 1) % n, (a + 1) * n + (j + 1) % n, (a + 1) * n + j)[::-1] for a in range(len(H) - 1) for j in range(n)]; return V + top + [0, 0, up], Q


def paint(w=3072, h=1536, noir=0):
    """what is printed on it, drawn on the surface itself (a circle stays a circle): → (h, w, 3) 0..255 sRGB; across = from the nose to the tail, up the picture = round the body"""
    P, (x, z, th, R, u) = body(1., 1.); n1_ = 1 / np.maximum(np.cos(th), .3); import cv2
    a = (np.arange(h) + .5) / h * NA; us = np.linspace(0, 1, w); ui = np.interp(us, u, np.arange(NU)); PP = np.pad(P, ((0, 0), (0, 2), (0, 0)), 'wrap').astype(np.float32); X = cv2.remap(PP, np.tile(a[:, None], (1, w)).astype(np.float32), np.tile(ui[None], (h, 1)).astype(np.float32), cv2.INTER_LINEAR); ang = np.degrees((a / NA * TAU + math.pi) % TAU - math.pi)[:, None]; side = np.where(np.abs(ang) > 90, np.sign(ang + 1e-9) * 180 - ang, ang)                                 # −90 under it, 90 on top, the same on both sides
    blue, white, navy, ink, up_, pink, rib = (np.array(c, np.float32) for c in (((30, 27, 24), (250, 240, 216), (10, 8, 7), (226, 205, 166), (44, 39, 34), (170, 20, 14), (150, 126, 92)) if noir else ((24, 62, 250), (246, 248, 255), (8, 14, 70), (8, 14, 70), (60, 112, 255), (255, 120, 160), (150, 176, 255)))); aa = lambda d, s=.006: np.clip(.5 - d / s, 0, 1)[..., None]; U_ = us[None]
    line = math.degrees(BELLY); im = blue + (up_ - blue) * (ss(side, 20, 90) * .35)[..., None]; im = np.broadcast_to(im, (h, w, 3)).copy(); zc = X[..., 2] - np.interp(us, u, z)[None]; Rr = np.interp(us, u, R)[None]; edge = math.sin(BELLY) * np.where(us < .36, .93, Rr); im = im + (white - im) * aa(zc * np.interp(us, u, n1_)[None] - edge, .008)
    for g in (-34, -47, -60, -73): q = aa(np.abs(side - g) * np.interp(us, u, R)[None] * .0175 - .010); q = q * (ss(U_, .10, .16) * (1 - ss(U_, .60, .70)))[..., None]; im = im + (rib - im) * q * .9
    def on(y, z_): d = (P[..., 1] - y) ** 2 + (P[..., 2] - z_) ** 2 + 9. * (P[..., 0] < .25); return P[np.unravel_index(np.argmin(d), d.shape)]                                                                     # the point of the face seen at (y, z) from the front
    def line_(pts, r, im, c): q = np.array([pts[i] * (1 - t) + pts[i + 1] * t for i in range(len(pts) - 1) for t in np.linspace(0, 1, 5)[:-1]]); d = np.full(X.shape[:2], 9., np.float32); [np.minimum(d, np.linalg.norm(X - p, axis=-1), out=d) for p in q]; return im + (c - im) * aa(d - r)
    sm_ = lambda p: np.stack([np.convolve(np.pad(p[:, i], 4, 'edge'), np.hanning(9) / np.hanning(9).sum(), 'valid') for i in range(3)], 1)
    for s_ in (1, -1):
        f = lambda c, r, col: im + (np.array(col, np.float32) - im) * aa(np.linalg.norm(X - on(s_ * c[0], c[1]), axis=-1) - r)
        im = f((.47, .235), .222, navy); im = f((.47, .235), .200, (255, 255, 255)); im = f((.43, .215), .138, navy); im = f((.475, .285), .050, (255, 255, 255)); im = f((.385, .155), .026, (150, 130, 100) if noir else (120, 150, 255))
        C = on(s_ * .73, -.03); im = im + (pink - im) * np.clip(1.25 - np.linalg.norm(X - C, axis=-1) / .12, 0, 1)[..., None] * .75
        im = line_(sm_(np.array([on(s_ * (.30 + .34 * t), .575 - .13 * t ** 1.5) for t in np.linspace(0, 1, 14)])), .026, im, ink)
        im = line_(sm_(np.array([on(s_ * .60 * t, -.245 + .235 * t ** 2.3) for t in np.linspace(0, 1, 26)])), .019, im, ink)
    return im.clip(0, 255)


if __name__ == '__main__':
    if sys.argv[1] == 'paint':
        import cv2; cv2.imwrite(sys.argv[2], paint(noir=len(sys.argv) > 3)[..., ::-1].astype(np.uint8)[::-1])                                     # v = 0 at the bottom of the picture


# ---- for three.js: the same whale with five amounts of air, and the lawyer's papers
AIR = (.35, .65, 1., 1.28, 1.6)


def normals(V, T_):
    a, b, c = V[T_[:, 0]], V[T_[:, 1]], V[T_[:, 2]]; n = np.cross(b - a, c - a); o = np.zeros_like(V); [np.add.at(o, T_[:, i], n) for i in range(3)]; return o / np.maximum(np.linalg.norm(o, axis=1, keepdims=True), 1e-9)


def points(out):
    """OUT.bin: Float32 positions and normals of each air, uv, Uint32 triangles; OUT.json: how to read it. Where the picture of the body closes on itself the points are doubled"""
    S = [whale(k) for k in AIR]; Q, U, M = S[0][1], S[0][2], S[0][3]; tri, mt = [], []
    for q, m in zip(Q, M): tri += [q[:3]] if len(q) == 3 else [(q[0], q[1], q[2]), (q[0], q[2], q[3])]; mt += [m] * (1 if len(q) == 3 else 2)
    T_ = np.array(tri, int); mt = np.array(mt); N = [normals(s[0], T_) for s in S]; U = U.copy(); nb = NU * NA; isb = (mt == 0); v = U[:, 1]; cross = isb & (v[T_].max(1) - v[T_].min(1) > .5); dup = {}; add = []
    for t in np.where(cross)[0]:
        for j in range(3):
            i = T_[t, j]
            if U[i, 1] < .5:
                if i not in dup: dup[i] = len(U) + len(add); add.append(i)
                T_[t, j] = dup[i]
    add = np.array(add, int); U = np.vstack([U, U[add] + [0, 1]]); P = [np.vstack([s[0], s[0][add]]) for s in S]; N = [np.vstack([n, n[add]]) for n in N]; o = np.argsort(mt, kind='stable'); T_, mt = T_[o], mt[o]
    b = [np.float32(x).tobytes() for k in range(len(AIR)) for x in (P[k], N[k])] + [np.float32(U).tobytes(), np.uint32(T_).tobytes()]; open(out + '.bin', 'wb').write(b''.join(b)); pv, pq = plug(np.zeros(3)); pt = np.array([t for q in pq for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3]))])
    json.dump(dict(n=len(U), t=len(T_), air=AIR, groups=[[int(np.sum(mt < m)) * 3, int(np.sum(mt == m)) * 3, m] for m in sorted(set(mt.tolist()))], top=[s[4].round(5).tolist() for s in S], low=[float(p[:, 2].min().round(4)) for p in P], plug=dict(p=pv.round(5).ravel().tolist(), t=pt.ravel().tolist())), open(out + '.json', 'w')); print(out, len(U), 'points', len(T_), 'triangles', os.path.getsize(out + '.bin') // 1024, 'KB', 'low', [round(float(p[:, 2].min()), 3) for p in P])
if __name__ == '__main__' and sys.argv[1] == 'points': points(sys.argv[2])

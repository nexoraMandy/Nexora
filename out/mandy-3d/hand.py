"""A hand that moves (stage 7): the glove is made once, nearly straight, and tied to seventeen bones (forearm, palm, three for each finger), so that hands.js can bend
every finger by itself. python3 hand.py → hand.json + hand.bin (positions, normals, which bones and how much, triangles), in two sizes: 'fine' for the hands seen near, 'far' for
the ones round the table. The bones are those of the first glove (shapes.py), so whatever a gesture touched it still touches; the flesh on them is new: a palm in one piece, a pad
under each bone of a finger, a knuckle over each joint, the skin between the fingers, the ball of the thumb and the web that ties it to the hand.
Centimetres. x > 0: the side of the thumb; y: up the fingers; z > 0: the palm."""
import json, os
import numpy as np
from scipy.interpolate import PchipInterpolator
from skimage.measure import marching_cubes
from shapes import F, THUMB, finger, thumb, cap, smin, ell
D = os.path.dirname(os.path.abspath(__file__)); N = ['index', 'middle', 'ring', 'pinky', 'thumb']
BIND = {'index': (5, 7, 5, 7), 'middle': (4, 7, 5, 1), 'ring': (5, 8, 5, -5), 'pinky': (6, 9, 6, -13), 'thumb': (50, 2, 6, 5, 0)}
RAD = {'index': (1.00, .93, .86, .76), 'middle': (1.02, .95, .88, .77), 'ring': (.98, .91, .84, .74), 'pinky': (.88, .80, .74, .66), 'thumb': (1.42, 1.14, 1.03, .88)}      # the leather lies on the finger: a little fuller than the skin
END = -8.4                                                                       # where the glove ends, inside the sleeve
smax = lambda a, b, k: -smin(-a, -b, k)
unit = lambda v: v / np.linalg.norm(v)


def bone(P, a, b, ra, rb, n, flat=.90):
    """one bone of a finger: as a tapered rod, but less thick than wide. n: which way its back looks"""
    d = b - a; L = np.linalg.norm(d); d = d / L; n = unit(n - d * (n @ d)); l = np.cross(d, n); q = P - a; s = q @ d; h = np.clip(s / L, 0, 1); r = ra + (rb - ra) * h
    return np.sqrt((s - h * L) ** 2 + (q @ l) ** 2 + (q @ n / flat) ** 2) - r


def pad(P, c, u, v, w, r):
    """an egg turned as the finger is: r = how far it goes along the three directions"""
    q = P - c; q = np.stack([q @ u, q @ v, q @ w], 1) / r; k0 = np.linalg.norm(q, axis=1); k1 = np.linalg.norm(q / r, axis=1); return k0 * (k0 - 1) / np.maximum(k1, 1e-6)


B = {**{n: finger(n, BIND[n]) for n in F}, 'thumb': thumb(BIND['thumb'])}
KN = np.array([F[n][0] for n in ('pinky', 'ring', 'middle', 'index')]);            # the four knuckles, from the small finger to the first


def field(P):
    x, y, z = P.T; at = lambda *k: PchipInterpolator([a for a, _ in k], [b for _, b in k])(np.clip(y, k[0][0], k[-1][0]))
    # the palm: a slab that opens from the wrist to the knuckles and thins out towards the fingers; it ends in an arch, past the knuckles, where the fingers part
    w = at((-3.4, 2.46), (-1.6, 2.44), (0, 2.66), (1.5, 3.05), (3.2, 3.52), (5.5, 3.88), (8, 3.86), (10, 3.62)); t = at((-3.4, 1.86), (-1.6, 1.82), (0, 1.86), (2, 1.78), (4.5, 1.56), (7, 1.36), (8.6, 1.14), (10.4, .84)); cx = at((-2, 0), (2, .02), (6, -.08), (9, -.10))
    top = PchipInterpolator(KN[:, 0], KN[:, 1] + [1.05, 1.42, 1.55, 1.30])(np.clip(x, KN[0, 0], KN[3, 0])) - .35 * np.clip(np.abs(x + .1) - 3.2, 0, 2); u, v = np.abs(x - cx) / w, np.abs(z - .06 - .15 * (1 - ((x - cx) / 3.9) ** 2) * at((2, 0), (7, -1))) / t; a, b = u ** 2.6, v ** 2.3; d = ((a + b) ** .408 - 1) * (t + (np.minimum(w, 2.6) - t) * a / (a + b + 1e-9)); d = smax(d, (y - top) * .9, .9)
    d = smax(d, -ell(P, np.array([-.15, 5.0, 2.55]), np.array([2.0, 3.0, 1.15])), .9)                                                                                                   # the hollow of the palm
    d = smin(d, ell(P, np.array([-2.35, 3.2, .82]), np.array([1.28, 3.3, 1.22])), 1.0); d = smin(d, ell(P, np.array([-.1, 8.35, .72]), np.array([3.5, 1.5, .62])), 1.2)                 # the edge of the hand, and the cushion under the fingers
    # the thumb: its ball, and the web that ties it to the hand
    T = B['thumb']; m = T[0] + (T[1] - T[0]) * .55; d = smin(d, pad(P, np.array([2.35, 3.0, .95]), unit(T[1] - T[0] + [-.6, 1.2, 0]), np.array([0, 0, 1.]), unit(np.cross(T[1] - T[0] + [-.6, 1.2, 0], [0, 0, 1.])), np.array([2.9, 1.42, 1.62])), 1.1)
    web = np.minimum(cap(P * [1, 1, 1.25], np.array([2.9, 5.7, .0]), m * [1, 1, 1.25], .78, .95), cap(P * [1, 1, 1.35], np.array([3.05, 6.6, .0]), (T[0] + (T[1] - T[0]) * .86) * [1, 1, 1.35], .42, .60)); d = smin(d, web, 1.5)
    # the wrist, and the glove that goes on under the sleeve
    k = np.clip((-y - 1.6) / 6.8, 0, 1); rr = 2.44 + .62 * k ** .9; fold = .075 * np.sin(y * 3.3 + 1.1 * np.sin(np.arctan2(z, x) * 2)) * np.exp(-((y + 3.0) / 1.5) ** 2); arm = smax(np.hypot(x, z * 1.30) - rr - fold, y + 1.1, .8); d = smin(d, arm, 1.3)
    for n, bp in B.items():
        r = RAD[n]; f = np.full(len(P), 9e9); th = n == 'thumb'; ax = [unit(bp[i + 1] - bp[i]) for i in range(3)]; back = np.array([.45, .0, -.9]) if th else np.array([0, 0, -1.])
        for i in range(3):
            e = back - ax[i] * (back @ ax[i]); e = unit(e); l = np.cross(ax[i], e); L = np.linalg.norm(bp[i + 1] - bp[i]); f = smin(f, bone(P, bp[i], bp[i + 1], r[i], r[i + 1], e, .92 if th else .90), .30)
            if i or not th: c = bp[i] + ax[i] * L * (.54 if i < 2 else .66) - e * r[i + 1] * (.31 if i < 2 else .24); f = smin(f, pad(P, c, ax[i], l, e, np.array([L * (.50 if i < 2 else .52), r[i + 1] * .90, r[i + 1] * .78])), .55)          # the flesh under the bone
            if i: f = smin(f, pad(P, bp[i] + e * r[i] * (.15 if i == 1 else .10), ax[i], l, e, np.array([r[i] * 1.25, r[i] * (1.015 if i == 1 else .985), r[i] * .93])), .55)                                 # the knuckle over the joint
        e = unit(back - ax[2] * (back @ ax[2])); f = smin(f, pad(P, bp[3] - ax[2] * .10 - e * .05, ax[2], np.cross(ax[2], e), e, np.array([r[3] * 1.10, r[3] * .97, r[3] * .90])), .22)       # a round tip
        if not th: b0 = bp[0]; d = smin(d, pad(P, b0 + [0, -.15, -.42], np.array([0, 1., 0]), np.array([1., 0, 0]), np.array([0, 0, 1.]), np.array([1.35, 1.02, .98])), .8)                  # the big knuckle
        d = smin(d, f, .95 if th else .62)
    rim = np.hypot(np.hypot(x, z * 1.30) - 3.04, y - END - .10) - .15; return np.minimum(smax(d, END - y, .08), rim)                                                                       # the leather turned over at the end


def make(h):
    al = np.vstack(list(B.values()) + [[[-4.4, END, -3]], [[4.4, 0, 3]]]); lo, hi = al.min(0) - 1.3, al.max(0) + 1.3; lo[1] = END - .5; g = [np.arange(a, b, h) for a, b in zip(lo, hi)]; X, Y, Z = np.meshgrid(*g, indexing='ij'); P = np.stack([X, Y, Z], -1).reshape(-1, 3)
    V = np.concatenate([field(p) for p in np.array_split(P, 32)]).reshape(X.shape); v, f, _, _ = marching_cubes(V, 0, spacing=(h,) * 3); v = v + lo; e = .05; n = np.stack([field(v + np.eye(3)[i] * e) - field(v - np.eye(3)[i] * e) for i in range(3)], 1); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    v -= n * np.clip(field(v), -.05, .05)[:, None]; return v.astype(np.float32), n.astype(np.float32), f[:, ::-1].astype(np.uint32)


def weights(v):
    """which bones hold each point, and how much"""
    d = np.full((len(v), 17), 9e9); sm = lambda x, a, b: (lambda k: k * k * (3 - 2 * k))(np.clip((x - a) / (b - a), 0, 1))
    own = np.stack([np.min([cap(v, B[n][i], B[n][i + 1], *RAD[n][i:i + 2]) for i in range(3)], 0) for n in N], 1).argmin(1); w = np.zeros((len(v), 17))
    for j, n in enumerate(N):
        m = own == j; q = v[m]; r = RAD[n]; p = B[n]; L = [np.linalg.norm(p[i + 1] - p[i]) for i in range(3)]; u = [((q - p[i]) @ (p[i + 1] - p[i])) / L[i] for i in range(3)]      # how far along each bone
        k1 = sm(u[1], -.62 * r[1], .62 * r[1]); k2 = sm(u[2], -.62 * r[2], .62 * r[2]); s = 2 + 3 * j; W = np.zeros((len(q), 17)); W[:, s] = 1 - k1; W[:, s + 1] = k1 * (1 - k2); W[:, s + 2] = k1 * k2
        kp = sm(u[0], (-1.1 if n == 'thumb' else -.75) * r[0], (1.7 if n == 'thumb' else 1.15) * r[0]); W *= kp[:, None]; W[:, 1] += 1 - kp; w[m] = W
    f = 1 - sm(v[:, 1], -4.4, -1.2); w *= (1 - f)[:, None]; w[:, 0] += f; return w


def smooth(v, f, W, n):
    """neighbours agree on their bones: no creases where two fingers meet"""
    import scipy.sparse as sp
    e = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); A = sp.coo_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(len(v),) * 2).tocsr(); A.data[:] = 1; A = sp.diags(1 / np.asarray(A.sum(1)).ravel()) @ A
    far = np.min([np.min([cap(v, B[m][i], B[m][i + 1], *RAD[m][i:i + 2]) for i in range(3)], 0) for m in N], 0); k = np.clip((far - .10) / .5, 0, 1)[:, None]      # away from the fingers (the web, the back of the hand) the pull of two bones is shared over a wider stretch
    for i in range(n * 6): X = A @ W; W = W + .5 * (X - W) * (1 if i < n else k)
    i = np.argsort(-W, 1)[:, :4]; q = np.take_along_axis(W, i, 1); q[q < .01] = 0; q /= q.sum(1, keepdims=True); return i.astype(np.uint8), q.astype(np.float32)


if __name__ == '__main__':
    J, blob = {'bind': BIND, 'base': {**{n: F[n][0] for n in F}, 'thumb': THUMB[0]}, 'len': {**{n: F[n][1] for n in F}, 'thumb': THUMB[1]}, 'rad': RAD, 'end': END}, b''
    for name, h, it in (('fine', .145, 12), ('far', .26, 5)):
        v, nn, f = make(h); ix, w = smooth(v.astype(float), f.astype(int), weights(v.astype(float)), it)
        while len(blob) % 4: blob += b'\0'
        J[name] = dict(at=len(blob), n=len(v), m=len(f)); blob += v.tobytes() + nn.tobytes() + w.tobytes() + ix.tobytes(); blob += b'\0' * (-len(blob) % 4); J[name]['tri'] = len(blob); blob += f.tobytes(); print(name, len(v), 'points', len(f), 'triangles')
    open(f'{D}/hand.bin', 'wb').write(blob); json.dump(J, open(f'{D}/hand.json', 'w'), separators=(',', ':')); print(len(blob) // 1024, 'KB')

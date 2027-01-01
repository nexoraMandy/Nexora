"""What is left of him, on her hat. The cloth of a solver crumpled his face away, and the face is the joke: so the skin is cut open like a pattern (the face in the middle, true to size), and that pattern is laid over the real crown of the hat, with a little air still in it.
    python3 drape.py HAT.json NOIR.png OUT → OUT.bin/.json for cop.js, in the space of the hat (x right, y up, z to you). HAT.json: rec.js eval (README); NOIR.png: whale.py paint"""
import json, math, sys, cv2, numpy as np, whale as Wh
from scipy.spatial import cKDTree
HAT, PNG, OUT = sys.argv[1:4]; S, O, E0, X0 = 2.05, np.array([0., .6, 0.]), math.radians(15), -.10       # how big; the middle of the crown; where on it his face is; a little to her right
rad = math.radians; ss = Wh.ss
# ---- the crown, as a distance from its middle in every direction
H = json.load(open(HAT))['o']; P = []
for i in (0, 5): v = np.array(H[i]['v']).reshape(-1, 3); t = np.array(H[i]['t']).reshape(-1, 3); [P.append((v[t] * np.array(w)[None, :, None]).sum(1)) for w in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (.33, .33, .34), (.5, .5, 0), (0, .5, .5))]
P = np.vstack(P) - O; rho = np.linalg.norm(P, axis=1); d = P / rho[:, None]; k = d[:, 1] > -.25; tree, rho = cKDTree(d[k]), rho[k]
def crown(u): q, i = tree.query(u, k=600, workers=4); w = np.exp(-(q / .16) ** 2) + 1e-9; return (rho[i] * w).sum(1) / w.sum(1)
p0 = np.array([0, math.sin(E0), math.cos(E0)]); upT = np.array([0, math.cos(E0), -math.sin(E0)]); rt = np.array([1., 0, 0])
def way(x, y): r = np.hypot(x, y); a = r / 3.55; t = (x / np.maximum(r, 1e-9))[:, None] * rt + (y / np.maximum(r, 1e-9))[:, None] * upT; return p0 * np.cos(a)[:, None] + t * np.sin(a)[:, None]
G = 8.; ng = 161; gx, gy = np.meshgrid(np.linspace(-G, G, ng), np.linspace(-G, G, ng)); FELT = cv2.GaussianBlur(crown(way(gx.ravel(), gy.ravel())).reshape(ng, ng), (0, 0), 1.6); from scipy.ndimage import map_coordinates
def lay(x, y, off):
    """a point of the pattern (x to the right of the picture, y up; units of the hat), off above the felt"""
    x = x + X0; return O + way(x, y) * (map_coordinates(FELT, [(y + G) / (2 * G) * (ng - 1), (x + G) / (2 * G) * (ng - 1)], order=3, mode='nearest') + off)[:, None]
n2 = lambda x, y, s: sum(np.sin(x * a + y * b + c) for a, b, c in np.random.default_rng(s).uniform(-1, 1, (7, 3)) * [1, 1, 3.1]) / 2.6


# ---- the body: its own skin, finer, cut open round the face
def finer(a, m, per):
    a = np.concatenate([a, a[:, :1]], 1) if per else a; h, w = a.shape[:2]; return cv2.remap(a.astype(np.float32), *np.meshgrid(np.linspace(0, w - 1, 144 * m + 1).astype(np.float32), np.linspace(0, h - 1, 200 * m).astype(np.float32)), cv2.INTER_CUBIC)
B, (x, z, th, R, u) = Wh.body(1., 1.); M = 3; F = finer(B, M, True); nu, na = F.shape[:2]; U = np.stack(np.meshgrid(np.interp(np.linspace(0, 199, nu), np.arange(200), u), np.linspace(0, 1, na), indexing='ij'), -1)
q = F - [.30, 0, 0]; q = q / np.linalg.norm(q, axis=-1, keepdims=True); el = rad(14); a0, aR, aU = np.array([math.cos(el), 0, math.sin(el)]), np.array([0, 1., 0]), np.array([-math.sin(el), 0, math.cos(el)]); ph = np.arccos(np.clip(q @ a0, -1, 1)); an = np.arctan2(q @ aU, q @ aR)
phm = rad(92) - rad(34) * np.clip(-np.sin(an), 0, 1) ** 1.3 + rad(3) * np.sin(an * 3 + 1) + rad(2) * np.sin(an * 7); over = ph <= phm; r_ = .93 * S * np.where(over, ph, np.maximum(2 * phm - ph, 0.)); px, py = r_ * np.cos(an), r_ * np.sin(an); rm = .93 * S * phm; e = np.clip(r_ / rm, 0, 1)
puff = (.74 - .26 * np.sin(an) * e) * np.clip(1 - e ** 3.2, 0, 1) ** .62
puff -= .34 * np.exp(-((px - 1.25) ** 2 / .9 + (py - 1.35) ** 2 / .35)) + .20 * np.exp(-((px + 1.5) ** 2 / .5 + (py - 1.0) ** 2 / .8))                                    # the forehead has fallen in
fold = np.sin(an * 13 + 2.2 * n2(an * 2.3, e * 2, 3)) * e ** 3 * (1 - e ** 8) * .12; ridge = lambda s, f, g: 1 - np.abs(np.clip(n2(px * f, py * g, s), -1, 1)); calm = 1 - .75 * np.clip(sum(np.exp(-((px - s * 1.0) ** 2 + (py - .05) ** 2) / .40) for s in (1, -1)), 0, 1)
puff += fold + calm * (.17 * ridge(4, 1.0, 2.4) ** 3 + .10 * ridge(9, 2.2, 1.2) ** 3 - .08)
off = np.where(over, .13 + puff, .05); sl = lambda x_, y_: (x_ * (1 + .05 * np.sin(y_ * 1.3)), y_ - .20 * np.sin(x_ * .95 + .5) - .06 * x_ ** 2 * (y_ < 0))          # and it slides: one eye lower than the other
X_, Y_ = sl(px, py); V = [lay(X_.ravel(), Y_.ravel(), off.ravel())]; i = np.arange(nu * na).reshape(nu, na); T = [np.concatenate([np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:]], -1).reshape(-1, 3), np.stack([i[:-1, :-1], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 3)])]
im = cv2.cvtColor(cv2.imread(PNG), cv2.COLOR_BGR2RGB).astype(np.float32) / 255; h, w = im.shape[:2]; C = [cv2.remap(im, (U[..., 0] * (w - 1)).astype(np.float32), ((1 - U[..., 1]) * (h - 1)).astype(np.float32), cv2.INTER_LINEAR).reshape(-1, 3)]


# ---- the fins, the tail, the open valve
def add(v, Q, col): b = sum(map(len, V)); t = np.array([t for q in Q for t in ([q] if len(q) == 3 else [(q[0], q[1], q[2]), (q[0], q[2], q[3])])], int); V.append(v); T.append(t + b); C.append(np.tile(np.float32(col), (len(v), 1)))
BLUE, CLEAR = (.118, .106, .094), (.62, .55, .42)
def flat(v, at, dx, dy, lift): v = v * S; x, y = at[0] + v[:, 0] * dx[0] + v[:, 1] * dy[0], at[1] + v[:, 0] * dx[1] + v[:, 1] * dy[1]; x, y = sl(x, y); return lay(x, y, .10 + v[:, 2] + lift(v) + .07 * n2(x * 2, y * 2, 5))
for s in (1, -1):
    v, Q, _ = Wh.pillow(Wh.FIN, .07, 11, .7, 52 + s); a = rad(-34 if s > 0 else -12); add(flat(v, (s * 2.55, -.55), (s * math.cos(a), math.sin(a)), (-s * math.sin(a) * .9, math.cos(a)), lambda v: .30 * np.clip(v[:, 0] / 1.9, 0, 1) ** 1.5), Q if s > 0 else [f[::-1] for f in Q], BLUE)
v, Q, _ = Wh.pillow(Wh.TAIL, .10, 15, .7, 41); add(flat(v, (.75, 2.75), (.80, -.60), (.60, .80), lambda v: .25 + .55 * np.clip(-v[:, 0] / 2.2, 0, 1) ** 1.4 + .30 * np.clip(v[:, 0] / 2.2, 0, 1)), Q, BLUE)
n = 40; c = np.array([(math.cos(j / n * 6.28318), math.sin(j / n * 6.28318)) for j in range(n)]); g = (-.25, 1.95)
for r0, r1, h0, h1 in ((.135, .125, -.02, .03), (.082, .078, .0, .12)): L = [(r0, h0), (r1, h1), (r1 * .72, h1), (r1 * .70, h0)]; xy = np.vstack([c * r * S + g for r, _ in L]); hh = np.repeat([a * S for _, a in L], n); add(lay(*sl(xy[:, 0], xy[:, 1]), .80 + hh), [(a * n + j, a * n + (j + 1) % n, (a + 1) * n + (j + 1) % n, (a + 1) * n + j) for a in range(3) for j in range(n)], CLEAR)
N = Wh.normals(V[0], T[0]); T[0] = T[0] if (N[over.ravel()] * (V[0] - O)[over.ravel()]).sum(1).mean() > 0 else T[0][:, ::-1]; V, T, C = np.vstack(V), np.vstack(T), np.vstack(C); N = Wh.normals(V, T)          # every triangle looks outwards: the light asks
open(OUT + '.bin', 'wb').write(np.float32(V).tobytes() + np.float32(N).tobytes() + np.float32(C).tobytes() + np.uint32(T).tobytes()); json.dump(dict(n=len(V), t=len(T)), open(OUT + '.json', 'w')); print(OUT, len(V), 'points', len(T), 'triangles, high', V[:, 1].max().round(2), 'wide', V[:, 0].min().round(2), V[:, 0].max().round(2))

"""Her skin (27/12/2026): the relief no camera of the site ever saw, and what keeps it on her.
    python3 skin.py map            → $NXV_WORK/skin.png   the relief of her resting face, once: pores, the fine net between them, the slow unevenness under both. Red, green: the slope; blue: what lies deep and what is paler
    python3 skin.py grid [take …]  → skin.bin, skin.json (in BENCH, or here)   for every frame of a take, where each point of the picture lies on the resting face: the pores go with the skin when she turns, speaks and frowns
    python3 skin.py slip TAKE …    how far the skin slides under its own pores, in thousandths of the width of her face (measured with the pictures themselves, not with the points the grid was made from)
Only light and dark: nothing here has a colour. Sizes are the ones of a real face: 13.5 cm from cheek to cheek is .70 of the picture."""
import glob, json, os, sys; [os.environ.setdefault(k, "1") for k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS")]          # four hands with one thread each: with four each they stand in each other's way
import cv2, numpy as np
from concurrent.futures import ProcessPoolExecutor
D = os.path.dirname(os.path.abspath(__file__)); W = os.environ['NXV_WORK']; B = os.environ.get('BENCH', D); REST = 'rest'
BOX = (.07, .20, .84); N = 3072; MM = .70 / 135 / BOX[2] * N          # the part of the picture the map covers (left, top, side) and one millimetre of her face in its pixels
G = 28                                                                  # nodes of the grid, each way
PTS = np.r_[0, 12:25, 36:84, 145:197, 199:203]                          # not the outline of the jaw (it slides over the cheek when she turns), not the upper lids nor the pupils (a blink and a look would drag the cheek along), not the inside of the lips
points = lambda take, f=0: np.load(f'{W}/raw/{take}/{f:04d}.npy').astype(np.float64)


def relief():
    """the map: heights in millimetres, put together from things that have a size"""
    from scipy.spatial import cKDTree
    from scipy.ndimage import gaussian_filter as blur
    r = np.random.default_rng(11); P = (points(REST) / 1024 - BOX[:2]) / BOX[2] * N; yy, xx = np.mgrid[0:N, 0:N].astype(np.float32); s8 = 8; small = lambda f: cv2.resize(f(xx[::s8, ::s8], yy[::s8, ::s8]).astype(np.float32), (N, N), interpolation=cv2.INTER_CUBIC)
    blob = lambda c, a, b=None: (lambda x, y: np.exp(-((x - c[0]) / (a * MM)) ** 2 - ((y - c[1]) / ((b or a) * MM)) ** 2)); eL, eR, tip, ch, br = P[0:24].mean(0), P[24:48].mean(0), P[201], P[72:80].mean(0) + [0, 11 * MM], P[199]
    # how coarse the skin is, place by place: most on the nose and beside it, fine under the eyes, hardly any on the lids
    many = small(lambda x, y: .44 + .42 * blob(tip, 13, 12)(x, y) + .20 * blob(P[200], 9, 16)(x, y) + .34 * blob(P[187] + [-9 * MM, 4 * MM], 17, 15)(x, y) + .34 * blob(P[194] + [9 * MM, 4 * MM], 17, 15)(x, y) + .25 * blob(ch, 13, 8)(x, y) + .22 * blob(br - [0, 16 * MM], 22, 13)(x, y))
    calm = small(lambda x, y: 1 - .90 * np.clip(1.25 * (blob(eL, 21, 11)(x, y) + blob(eR, 21, 11)(x, y)), 0, 1)); many = np.clip(many * calm, .04, 1.25)
    out = np.zeros((N, N), np.uint8); [cv2.fillPoly(out, [P[a:b].round().astype(np.int32)], 255) for a, b in ((0, 24), (24, 48), (48, 84))]; out = 1 - np.clip(blur(cv2.dilate(out, np.ones((int(1.2 * MM) | 1,) * 2, np.uint8)).astype(np.float32) / 255, .5 * MM) * 1.2, 0, 1)
    # which way the skin is drawn: down and out over the cheeks, across on the forehead
    way = small(lambda x, y: np.where(y < br[1], 0, 1) * np.pi / 2 - np.tanh((x - tip[0]) / (22 * MM)) * .75 * np.clip((y - br[1]) / (20 * MM), 0, 1)); way = blur(way, 3 * MM)
    # the pores: a round of throws in which no two fall closer than they do on skin
    p = r.random((90000, 2)) * N; keep = []; cell = {}
    for q in p:
        i, j = int(q[1]), int(q[0]); m = many[i, j]; gap = (.96 - .34 * min(m, 1)) * MM * (.80 + .4 * r.random()); c = (int(q[0] / (1.1 * MM)), int(q[1] / (1.1 * MM)))
        if all((q[0] - o[0]) ** 2 + (q[1] - o[1]) ** 2 > gap * gap for a in (-1, 0, 1) for b in (-1, 0, 1) for o in cell.get((c[0] + a, c[1] + b), ())): cell.setdefault(c, []).append(q); keep.append(q)
    p = np.array(keep); h = np.zeros((N, N), np.float32); deep = np.zeros((N, N), np.float32); k = int(.95 * MM) + 2; oy, ox = np.mgrid[-k:k + 1, -k:k + 1].astype(np.float32); ii, jj = p[:, 1].astype(int), p[:, 0].astype(int); ok = (ii > k) & (jj > k) & (ii < N - k - 1) & (jj < N - k - 1); p, ii, jj = p[ok], ii[ok], jj[ok]
    size = np.exp(r.normal(0, .26, len(p)).clip(-.7, .38)); m = many[ii, jj]; a = way[ii, jj] + r.normal(0, .25, len(p)); R = (.082 + .052 * m) * MM * size; Z = -.040 * (.30 + .85 * m) * size ** .7 * np.exp(r.normal(0, .30, len(p)).clip(-1, .5)); L = 1.18 + .55 * r.random(len(p))
    for n in range(len(p)):
        x, y = ox + jj[n] - p[n, 0], oy + ii[n] - p[n, 1]; u, v = (x * np.cos(a[n]) + y * np.sin(a[n])) / (R[n] * L[n]), (y * np.cos(a[n]) - x * np.sin(a[n])) / R[n]; d = np.sqrt(u * u + v * v); f = np.exp(-(d / .95) ** 2.2); S = np.s_[ii[n] - k:ii[n] + k + 1, jj[n] - k:jj[n] + k + 1]; h[S] += Z[n] * (f - .20 * np.exp(-((d - 1.75) / .55) ** 2)); deep[S] += min(1.4, -Z[n] / .045) * f
    # the net between them: small plates of skin with a groove round each, a little longer the way the skin is drawn
    q = np.vstack([p, r.random((70000, 2)) * N]); T = cKDTree(q); pts = np.c_[xx.ravel()[:: 1], yy.ravel()].astype(np.float32); wob = np.stack([cv2.resize(r.normal(0, 1, (N // 14, N // 14)).astype(np.float32), (N, N), interpolation=cv2.INTER_CUBIC) for _ in (0, 1)], -1) * .055 * MM; d = T.query(pts + wob.reshape(-1, 2), k=2, workers=4)[0].astype(np.float32); e = ((d[:, 1] - d[:, 0]) / MM).reshape(N, N); net = .017 * (1 - np.exp(-(e / .15) ** 1.2)); h += net * (.55 + .45 * np.clip(many, 0, 1))
    noise = lambda mm, s: blur(np.random.default_rng(s).normal(0, 1, (N // 4, N // 4)).astype(np.float32), mm * MM / 4); unit = lambda a: cv2.resize(a / a.std(), (N, N), interpolation=cv2.INTER_CUBIC)
    h += .010 * unit(noise(.75, 1)) + .013 * unit(noise(2.0, 2)); h *= out; h = blur(h, .035 * MM)                          # and the slow unevenness that breaks a highlight
    gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * .5 * MM, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * .5 * MM           # millimetres over millimetres: a slope
    tone = np.clip(.5 + out * (.034 * unit(noise(1.3, 3)) + .020 * unit(noise(3.4, 4)) - .26 * blur(deep, .06 * MM) * (.45 + .55 * np.clip(many, 0, 1))), 0, 1)
    print('pores', len(p), '  slope of the relief: typical %.3f, steepest %.2f' % (np.sqrt((gx ** 2 + gy ** 2)[out > .9].mean()), np.percentile(np.hypot(gx, gy), 99.9)))
    c = lambda g: np.clip(g / 1.2 + .5, 0, 1); cv2.imwrite(f'{W}/skin.png', (np.dstack([tone, c(-gy), c(gx)]) * 255 + .5).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 4])          # up is up, as in the picture on the plane


def spline(src, dst, lam=2.5e-4):
    """the smooth bend that takes the points src to dst (thin plate, not forced through every point): → a function"""
    c, s = src.mean(0), src.std(); a, b = (src - c) / s, (dst - c) / s; U = lambda x: (lambda q: q * np.log(q + 1e-12))(((x[:, None] - a[None]) ** 2).sum(-1)); n = len(a); K = U(a) + lam * n * np.eye(n); Q = np.c_[np.ones(n), a]; M = np.block([[K, Q], [Q.T, np.zeros((3, 3))]]); w = np.linalg.solve(M, np.r_[b, np.zeros((3, 2))])
    return lambda x: (lambda z: (U(z) @ w[:n] + np.c_[np.ones(len(z)), z] @ w[n:]) * s + c)((np.asarray(x, float) - c) / s)


def track(take):
    """the points of every frame of a take: what was not made lies between its neighbours, and the trembling of the points is taken out"""
    from scipy.ndimage import gaussian_filter1d
    n = len(glob.glob(f'{W}/tex/{take}/*.jpg')); have = [i for i in range(n) if os.path.exists(f'{W}/raw/{take}/{i:04d}.npy')]; A = np.stack([points(take, i) for i in have]); A = np.stack([np.interp(np.arange(n), have, v) for v in A.reshape(len(have), -1).T], 1).reshape(n, -1, 2)[:, PTS]
    if n <= 8: return A
    Z = np.c_[points(REST)[PTS], np.ones(len(PTS))]; T = np.stack([np.linalg.lstsq(Z, p, rcond=None)[0] for p in A]); L = Z @ T; f = lambda a, k: gaussian_filter1d(a, k, axis=0, mode='nearest'); return Z @ f(T, 2.2) + f(A - L, 6)                          # the move of the whole head keeps its pace, what each point does on its own is taken calmly


def grid(take):
    Z = points(REST); g = np.linspace(0, 1, G); X = np.stack(np.meshgrid(g, 1 - g), -1).reshape(-1, 2) * 1024; A = track(take); one = np.abs(A - A[:1]).max() < 1e-6; f = lambda p: spline(p, Z[PTS])(X) / 1024; o = np.repeat(f(A[0])[None], len(A), 0) if one else np.stack([f(p) for p in A]); o[..., 1] = 1 - o[..., 1]; return take, o.astype(np.float32)


def folds(take):
    """how much an expression folds her skin, for every frame: between the brows (they come together and down), from the nose to the left and to the right corner of the mouth (it goes up): 0…1"""
    n = len(glob.glob(f'{W}/tex/{take}/*.jpg')); have = [i for i in range(n) if os.path.exists(f'{W}/raw/{take}/{i:04d}.npy')]; A = np.stack([points(take, i) for i in have]); A = np.stack([np.interp(np.arange(n), have, v) for v in A.reshape(len(have), -1).T], 1).reshape(n, -1, 2); o = []
    for p in A:
        e = np.linalg.norm(p[12] - p[24]); c = (p[12] + p[24]) / 2; u = (p[24] - p[12]) / e; v = np.array([-u[1], u[0]]); y = lambda i: (p[i] - c) @ v / e; ramp = lambda x, a, b: float(np.clip((x - a) / (b - a), 0, 1)); k = ramp((y(156) + y(184)) / 2, -.30, -.19) * .6 + ramp(-np.linalg.norm(p[156] - p[184]) / e, -.87, -.78) * .4
        o.append([k * k * (3 - 2 * k), *[(lambda q: q * q * (3 - 2 * q))(ramp(y(90) - y(i), .095, .25)) for i in (48, 66)]])
    o = np.array(o); g = np.exp(-.5 * (np.arange(-4, 5) / 1.8) ** 2); g /= g.sum(); o = np.stack([np.convolve(np.pad(x, 4, 'edge'), g, 'valid') for x in o.T], 1) if len(o) > 9 else o; return take, o.round(3).tolist()


def grids(takes):
    J = f'{B}/skin.json'; old = json.load(open(J)) if os.path.exists(J) else {}; raw = np.fromfile(f'{B}/skin.bin', np.uint16).reshape(-1, G * G * 2) if old else None; new = {}
    with ProcessPoolExecutor(4) as ex: new = dict(ex.map(grid, takes)); wr = {**old.get('w', {}), **dict(ex.map(folds, takes))}
    out, idx, at = [], {}, 0
    for k in sorted({*old.get('q', {}), *new}):
        a = np.clip((new[k].reshape(len(new[k]), -1) + .5) / 2 * 65535 + .5, 0, 65535).astype(np.uint16) if k in new else raw[old['q'][k][0]:sum(old['q'][k])]; out.append(a); idx[k] = [at, len(a)]; at += len(a)
    np.vstack(out).tofile(f'{B}/skin.bin'); json.dump(dict(n=G, box=BOX, q=idx, w={k: v for k, v in wr.items() if k in idx}), open(J, 'w')); print('takes', len(idx), 'frames', at, '%.1f MB' % (at * G * G * 4 / 1e6))


def slip(take):
    """the picture of a frame laid back on the resting face, against the resting face itself: what still moves is the slip"""
    cv2.setNumThreads(1); J = json.load(open(f'{B}/skin.json')); a = np.fromfile(f'{B}/skin.bin', np.uint16).reshape(-1, G, G, 2); s, n = J['q'][take]; Z = points(REST); base = cv2.imread(f'{W}/raw/{REST}/0000.png', 0); res = []
    low = lambda i: cv2.createCLAHE(3, (8, 8)).apply(i); dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); m = np.zeros((1024, 1024), np.uint8); cv2.fillPoly(m, [Z[np.r_[111:142]].round().astype(np.int32)], 1); [cv2.fillPoly(m, [cv2.convexHull(Z[i:j].round().astype(np.int32))], 0) for i, j in ((0, 24), (24, 48), (48, 84), (145, 165), (165, 185))]; m = cv2.erode(m, np.ones((41, 41), np.uint8)); m[:int(Z[145:185, 1].min())] = 0
    have = [f for f in range(n) if os.path.exists(f'{W}/raw/{take}/{f:04d}.png')]
    for f in have[:: max(1, len(have) // 6)]:
        d = a[s + f].astype(np.float32) / 65535 * 2 - .5; C = cv2.resize(d[::-1], (1024, 1024), interpolation=cv2.INTER_CUBIC); step = 1024 / 1023 * (G - 1) / G                                            # frame → rest, one value a pixel
        yy, xx = np.mgrid[0:1024, 0:1024].astype(np.float32); u = xx / 1023 * (G - 1); v = yy / 1023 * (G - 1); C = np.dstack([cv2.remap(d[::-1, :, t], u, v, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE) for t in (0, 1)]); cx, cy = C[..., 0] * 1024, (1 - C[..., 1]) * 1024
        inv = cv2.remap(base, cx, cy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); im = cv2.imread(f'{W}/raw/{take}/{f:04d}.png', 0); mm = cv2.remap(m, cx, cy, cv2.INTER_NEAREST) > 0; F = dis.calc(low(inv), low(im), None); w = np.hypot(F[..., 0], F[..., 1])[mm]; still = np.hypot(cx - xx, cy - yy)[mm]; res.append((f, np.median(w), np.percentile(w, 90), np.median(still)))
    r = np.array(res); k = 1000 / (.70 * 1024); print(f'{take:9s} the skin moved {r[:, 3].max() * k:5.1f}   slip: typical {np.median(r[:, 1]) * k:4.1f}, worst frame {r[:, 1].max() * k:4.1f}, worst places {r[:, 2].max() * k:5.1f}')


if __name__ == '__main__':
    c, a = sys.argv[1], sys.argv[2:]
    if c == 'map': relief()
    if c == 'grid': grids(a or [k for k in json.load(open(f'{B}/poses.json'))['q'] if os.path.isdir(f'{W}/raw/{k}')])
    if c == 'slip': [slip(k) for k in a]

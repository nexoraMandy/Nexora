"""Where each iris really is, in every frame (iris.json: x, y, radius, how open the eye is, and how far aside and up it looks, as the sine of the angle). The points of the face put the pupil a seventh of an iris aside, and let it go down with the lid when she narrows her eyes: a real one stays
where it looks. Here a circle of the size of her iris is laid where its edge (dark inside, light outside) is strongest, only where the lids leave it in sight; when they hide it, what the lids say about it stands in.
NXV_WORK=… [BENCH=folder] python3 globe.py [SHOT …]   (called by face.py and bench.py; about 0,1 s a frame and hand)"""
import cv2, json, os, sys, numpy as np
from concurrent.futures import ProcessPoolExecutor as Pool
W = os.environ['NXV_WORK']; R0 = 37.6; r_ = lambda a, b: list(range(a, b)) if a < b else list(range(a, b, -1)); T = np.linspace(0, 2 * np.pi, 180, endpoint=False).astype(np.float32); CS = np.stack([np.cos(T), np.sin(T)], 1)
guess = lambda e, op: np.array([(-2.2, -7.4)[e], -4.2 - 95 * max(0., .355 - op)])          # from the point of the pupil to its middle, over the bench poses (1/1024 of the picture, down is +)


cv2.setNumThreads(1)


def ring(a):
    """one eye of one frame → the middle of the iris, how sure (0…1), how open the eye is"""
    k, f, e, R = a; p = f'{W}/raw/{k}/{f:04d}'; A = np.load(p + '.npy'); n = 24 * e; U, L, P = A[r_(12 + n, n - 1)], A[[*range(12 + n, 24 + n), n]], A[197 + e]; op = np.linalg.norm(A[n + 6] - A[n + 18]) / np.linalg.norm(A[n] - A[n + 12]); g0 = P + guess(e, op)
    if op < .15: return [*g0, 0., op]
    x0, y0 = int(P[0]) - 80, int(P[1]) - 90; g = cv2.GaussianBlur(cv2.imread(p + '.png')[y0:y0 + 170, x0:x0 + 160].max(-1).astype(np.float32), (0, 0), 1.2); u, l = [q[np.argsort(q[:, 0])] for q in (U, L)]; z = np.float32([x0, y0]); best = (-1e9, g0, 0)
    for step, span in ((2.5, 7.5), (.8, 1.6), (.3, .6)):
        o = best[1]; d = np.arange(-span, span + .01, step); C = np.stack(np.meshgrid(d, d), -1).reshape(-1, 2) + o; q = C[:, None] + R * CS[None]; w = ((q[..., 1] > np.interp(q[..., 0], *u.T) + 8) & (q[..., 1] < np.interp(q[..., 0], *l.T) - 8) & (q[..., 0] > u[0, 0] + 8) & (q[..., 0] < u[-1, 0] - 8)).astype(np.float32)
        G = lambda m: (lambda s: cv2.remap(g, s[..., 0].astype(np.float32), s[..., 1].astype(np.float32), cv2.INTER_LINEAR))(C[:, None] + (R + m) * CS[None] - z); v = (np.clip(G(3.) - G(-3.), -20, 70) * w).sum(1) / np.maximum(45, w.sum(1)) - .06 * ((C - g0) ** 2).sum(1) ** .5; i = int(v.argmax())
        if v[i] > best[0]: best = (float(v[i]), C[i], w[i].sum())
    return [*best[1], float(np.clip((best[0] - 24) / 26, 0, 1) * np.clip(best[2] / 60, 0, 1)), op]


LOOK = np.array([[-.0086, .1088, -.9919, .1274], [-.0286, .1179, .9863, .1648]]); BALL, FLAT = 2.05, .155          # FLAT: when she narrows her eyes the picture flattens them, and the iris it shows goes up; measured on 430 looks, both eyes alike. A real one stays and the lids cover it. LOOK: on her resting face (`cold`), which looks at the camera: where each iris stands between its corners (in widths of the eye, up is +), and how the line of the corners lies


def settle(k, n, scale=1.):
    """a whole take. Two eyes look with one gaze: what each picture says is weighed by how much of the iris it shows, both eyes together, and carried over a blink; each eye keeps only a slow difference of its own (the turn of the head)"""
    have = [f for f in range(n) if os.path.exists(f'{W}/raw/{k}/{f:04d}.npy') and not os.path.islink(f'{W}/raw/{k}/{f:04d}.npy')]; out = {}
    if not have: return out
    with Pool(int(os.environ.get('HANDS', 4))) as P: M = np.array(list(P.map(ring, [(k, f, e, R0 * scale) for e in (0, 1) for f in have], chunksize=8))).reshape(2, len(have), 4)
    h, A, up = np.array(have, float), np.stack([np.load(f'{W}/raw/{k}/{f:04d}.npy') for f in have]), np.array([1, -1.]); g = lambda s: np.exp(-.5 * ((np.arange(n)[:, None] - h) / s) ** 2); near = g(1.1) + 1e-9; near /= near.sum(1, keepdims=True); G, C, T_ = [], [], []
    for e in (0, 1):
        a, b = A[:, (12, 24)[e]] * up, A[:, (0, 36)[e]] * up; w = np.linalg.norm(b - a, axis=1); d = (b - a) / w[:, None]; c, s = d @ LOOK[e, 2:], d[:, 0] * LOOK[e, 3] - d[:, 1] * LOOK[e, 2]; q = M[e, :, :2] * up - (a + b) / 2; G.append(np.stack([q[:, 0] * c - q[:, 1] * s, q[:, 0] * s + q[:, 1] * c + FLAT * (M[e, :, 3] - .355) * w], 1) / w[:, None] - LOOK[e, :2]); C.append(M[e, :, 2] ** 2 * np.clip((M[e, :, 3] - .15) / .12, 0, 1) + 1e-5); T_.append(((a + b) / 2, w, c, s))
    G, C = np.stack(G), np.stack(C); one = (G * C[..., None]).sum(0) / C.sum(0)[:, None]; K = (g(1.4) + .004 * g(5.) + 1e-6 * g(30.)) * C.sum(0); gaze = K @ one / K.sum(1, keepdims=True)
    for e, s_ in enumerate(('', 'b')):
        K = (g(12.) + 1e-6) * C[e]; own = np.clip(K @ (G[e] - one) / K.sum(1, keepdims=True), [-.012, -.006], [.012, .006]); m, w, c, s = [near @ v for v in T_[e]]; r = gaze + own; q = (r + LOOK[e, :2]) * w[:, None]; x = np.stack([q[:, 0] * c + q[:, 1] * s, -q[:, 0] * s + q[:, 1] * c], 1) + m; t = np.stack([r[:, 0] * c + r[:, 1] * s, -r[:, 0] * s + r[:, 1] * c], 1) * w[:, None] / (BALL * R0 * scale)
        v = np.clip((near @ M[e, :, 3] - .13) / .12, 0, 1); out[k + s_] = [[round(float(p), 5) for p in (a[0] / 1024, 1 + a[1] / 1024, R0 * scale / 1024, o, *l)] for a, o, l in zip(x, v, t)]; out[k + s_ + '?'] = float(M[e, :, 2].mean())
    return out


def main(names):
    from face import RIG; D = os.environ.get('BENCH') or os.path.dirname(os.path.abspath(__file__)); J = json.load(open(f'{D}/poses.json'))['q']; K = f'{D}/iris.json'; ir = json.load(open(K)) if os.path.exists(K) else {}
    for k in names or J:
        o = settle(k, len(J[k]['f']), 560 / RIG[J[k]['rig']][2]); sure = [o.pop(q) for q in [k + '?', k + 'b?'] if q in o]; ir.update(o); print(k, len(J[k]['f']), 'frames, sure', ' '.join('%.2f' % s for s in sure))
    json.dump({k: v for k, v in ir.items() if k.removesuffix('b') in J or k in J}, open(K, 'w'), separators=(',', ':'))


if __name__ == '__main__': main(sys.argv[1:])

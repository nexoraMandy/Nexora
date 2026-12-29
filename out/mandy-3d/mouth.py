"""Her mouth in every frame, for mouth.js (29/12/2026, the owner, of THE FASTEST HAND: "o modelo ficou muito bom mas a boca dela ficou levemente bugado").
What was wrong: every frame came with other teeth (the picture model invents them again each time: wide, short, apart, both rows on edge), and the line of the lips shook by one or two millimetres, because each frame was read on its own.
Here the mouth is read from all the frames together:
  - the four lines of her lips (outside and inside, above and below), in the few ways lips can move (what the frames of all the takes have in common), quieted in time without losing a mouth that shuts;
  - her skull: the corners of the eyes and the foot of the nose, turned as the head was told to turn, say where the upper teeth are. They never move against the nose;
  - her jaw: the lower teeth go down with it, and come up to meet the others on S, Z, T, D, N, whatever the lips do;
  - the tip of the tongue, on L, T, D, N.
    NXV_WORK=… BENCH=<folder with poses.json> python3 mouth.py [take …]  → mouth3d.json {n, q: {take: [first frame, frames]}} + mouth3d.bin (float32, K a frame)
A frame: centre u v, angle, half its width · 4 lines of n heights (in half widths, at x = sin) · where the lips meet at rest u v, one millimetre in u, jaw (mm), tongue 0…1, open (mm)"""
import json, os, sys
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); W = os.environ['NXV_WORK']; B = os.environ.get('BENCH', D); N = 25; K = 4 + 4 * N + 6; ST = np.sin(np.linspace(-np.pi / 2, np.pi / 2, N)); PD = 62.                      # PD: from eye to eye, in mm: the ruler
RIGID = [0, 12, 24, 36, *range(188, 197)]; COMP = 9


def turn(r, f):
    """the turn of her head from the front, as mandy.js works it out: x to the right, y up, z to us"""
    c, s = np.cos, np.sin
    def E(p, y, q): p, y, q = np.radians([p, y, q]); X = np.array([[1, 0, 0], [0, c(p), -s(p)], [0, s(p), c(p)]]); Y = np.array([[c(y), 0, s(y)], [0, 1, 0], [-s(y), 0, c(y)]]); Z = np.array([[c(q), -s(q), 0], [s(q), c(q), 0], [0, 0, 1]]); return Z @ Y @ X
    C = np.diag([1., -1, -1]); return C @ E(r['p'] + f[0], r['y'] + f[1], r['r'] + f[2]) @ E(r['p'], r['y'], r['r']).T @ C


def smooth(x, k):
    """a local parabola over 2k + 1 pictures: noise goes, the height of a peak stays"""
    n = len(x)
    if n < 2 * k + 1: return x
    u = np.arange(-k, k + 1); w = (1 - (np.abs(u) / (k + 1.)) ** 3) ** 3; A = np.stack([np.ones(2 * k + 1), u, u ** 2], 1); g = (np.linalg.inv(A.T @ (A * w[:, None])) @ (A * w[:, None]).T)[0]; p = np.concatenate([2 * x[:1] - x[k:0:-1], x, 2 * x[-1:] - x[-2:-k - 2:-1]]); return np.stack([np.convolve(c, g[::-1], 'valid') for c in p.reshape(len(p), -1).T], 1).reshape(x.shape)


def quiet(x, k, s):
    """what is no larger than the shake of the reading (s) is taken out; what is larger was a movement, and stays as it was read: a mouth that shuts for two pictures shuts"""
    y = smooth(x, k); r = np.abs(y - x).reshape(len(x), -1).max(1); r = np.maximum(r, np.maximum(np.r_[0, r[:-1]], np.r_[r[1:], 0]) * .5); w = 1 / (1 + (r / s) ** 3); return x + (y - x) * w.reshape(-1, *[1] * (x.ndim - 1))


def pchip(x, y, q):
    """through every point, never beyond them"""
    h = np.diff(x); d = np.diff(y) / h; m = np.zeros_like(y); ok = d[:-1] * d[1:] > 0; w1, w2 = 2 * h[1:] + h[:-1], h[1:] + 2 * h[:-1]; m[1:-1][ok] = ((w1 + w2)[ok]) / (w1[ok] / d[:-1][ok] + w2[ok] / d[1:][ok]); m[0], m[-1] = d[0], d[-1]; i = np.clip(np.searchsorted(x, q) - 1, 0, len(h) - 1); t = np.clip((q - x[i]) / h[i], 0, 1); return (2 * t ** 3 - 3 * t ** 2 + 1) * y[i] + (t ** 3 - 2 * t ** 2 + t) * h[i] * m[i] + (3 * t ** 2 - 2 * t ** 3) * y[i + 1] + (t ** 3 - t ** 2) * h[i] * m[i + 1]


def lines(P):
    """203 points → centre, angle, half width, and the four lines (y up)"""
    q = P[48:108] * [1, -1]; a, b = q[0], q[18]; c = (a + b) / 2; v = b - a; hw = np.hypot(*v) / 2; an = np.arctan2(v[1], v[0]); R = np.array([[np.cos(an), np.sin(an)], [-np.sin(an), np.cos(an)]]); z = (q - c) @ R.T / hw; o = []
    for idx, inner in ((range(0, 19), 0), (range(36, 49), 1), ([48, *range(49, 60), 36], 1), ([18, *range(19, 36), 0], 0)):
        p = z[list(idx)]; p = p[np.argsort(p[:, 0], kind='stable')]
        if inner: p = np.vstack([[-1, 0], p[(p[:, 0] > -.985) & (p[:, 0] < .985)], [1, 0]])
        p[0, 0], p[-1, 0] = min(p[0, 0], -1), max(p[-1, 0], 1); keep = np.r_[True, np.diff(p[:, 0]) > 1e-4]; p = p[keep]; o.append(pchip(p[:, 0], p[:, 1], ST))
    o = np.array(o); o[:, [0, -1]] = 0; return c, an, hw, o


def read(k, n):
    F = f'{W}/raw/{k}/'; fr = [f for f in range(n) if os.path.exists(F + f'{f:04d}.npy') and os.path.getsize(F + f'{f:04d}.npy')]; return fr, np.stack([np.load(F + f'{f:04d}.npy') for f in fr]).astype(float)


def basis(Q):
    """what the lips of all the takes have in common: COMP ways to move, once for every picture model; kept beside the frames"""
    p = f'{W}/lips.basis.npz'
    if os.path.exists(p): z = np.load(p); return z['m'], z['V']
    A = []
    for k in sorted(os.listdir(f'{W}/raw')):
        f = sorted(x for x in os.listdir(f'{W}/raw/{k}') if x.endswith('.npy'))[::3]; A += [lines(np.load(f'{W}/raw/{k}/{x}').astype(float))[3].ravel() for x in f if os.path.getsize(f'{W}/raw/{k}/{x}')]
    A = np.array(A); m = A.mean(0); u, s, V = np.linalg.svd(A - m, full_matrices=False); print('lips learnt from', len(A), 'frames;', COMP, 'ways to move hold', f'{(s[:COMP] ** 2).sum() / (s ** 2).sum():.4f}'); np.savez(p, m=m, V=V[:COMP]); return m, V[:COMP]


def skull(P, R):
    """P: frames × rigid points (y up), R: the turn of the head in each → her bones (points in 3D), and where they are in each frame"""
    n, m = P.shape[:2]; X = np.zeros((m, 3)); X[:, :2] = P[0] - P[0].mean(0)
    for _ in range(40):
        T = (P - np.einsum('fij,pj->fpi', R[:, :2], X)).mean(1); y = (P - T[:, None]).transpose(1, 0, 2).reshape(m, -1); A = R[:, :2].reshape(-1, 3); X = np.linalg.solve(A.T @ A + np.diag([1e-6, 1e-6, .02 * n]), A.T @ y.T).T
    return X, (P - np.einsum('fij,pj->fpi', R[:, :2], X)).mean(1)


def speech(k, t):
    """from the letters of the line: how near the teeth are (0…1), and the tip of the tongue at the upper teeth"""
    near, tip = np.zeros(len(t)), np.zeros(len(t))
    try: from acting import SHOTS, VO; from perform import spoken
    except Exception: return near, tip
    for v, *_ in SHOTS.get(k, {}).get('say', []) if not SHOTS.get(k, {}).get('mime') else []:
        h, text, sh, (a, b) = VO[v]; L_ = [l for l in spoken(h, text) if a - .05 < l[0] < b + .05]
        for i, (p, q, c) in enumerate(L_):
            m = (p + q) / 2 + sh; th = c == 'T' and i + 1 < len(L_) and L_[i + 1][2] == 'H'; g = lambda w, d=0.: np.exp(-((t - m - d) / w) ** 2)
            if c in 'SZXJC': near = np.maximum(near, .92 * g(.060))
            if c in 'TDN' and not th: near = np.maximum(near, .60 * g(.050)); tip = np.maximum(tip, .85 * g(.050))
            if c == 'L' or th: tip = np.maximum(tip, g(.060)); near = np.maximum(near, .30 * g(.055))
            if c in 'FV': near = np.maximum(near, .55 * g(.050))
    return near, tip


def main(ks):
    J = json.load(open(f'{B}/poses.json')); P_ = f'{B}/mouth3d.json'; old = json.load(open(P_)) if os.path.exists(P_) else {'q': {}}; ks = ks or [k for k in J['q'] if os.path.isdir(f'{W}/raw/{k}')]; m, V = basis(None); new = {}
    rest = {}
    for k in ks:
        S = J['q'][k]; r = J['rig'][S['rig']]; n = len(S['f']); fr, P = read(k, n); st = int(np.median(np.diff(fr))) if len(fr) > 1 else 1; L = [lines(p) for p in P]; c = np.array([l[0] for l in L]); an = np.array([l[1] for l in L]); hw = np.array([l[2] for l in L]); Y = np.array([l[3].ravel() for l in L]); raw = Y.copy()
        kk = 2 if st > 1 else 4
        # ---- the bones
        Rt = np.stack([turn(r, S['f'][f]) for f in fr]); G = P[:, RIGID] * [1, -1]; mm = np.linalg.norm(P[:, 0:24].mean(1) - P[:, 24:48].mean(1), axis=1); mm = np.median(mm / np.sqrt(np.maximum(.5, Rt[:, 0, 0] ** 2 + Rt[:, 1, 0] ** 2))) / PD; X, T = skull(G, Rt); T = smooth(T, 3 * kk // 2)
        e_ = .50 * mm; c = quiet(c, kk + 1, e_); an = quiet(an, kk + 1, .50 / 22); hw = quiet(hw, kk + 1, e_); Y = quiet(((Y - m) @ V.T @ V + m) * hw[:, None], kk + 1, e_) / hw[:, None]; Y = Y.reshape(len(L), 4, N); mid = lambda i, a: c[i] + hw[i] * (np.array([-np.sin(an[i]), np.cos(an[i])]) * np.interp(0, ST, a))
        gap = np.array([(np.interp(0, ST, Y[i, 1]) - np.interp(0, ST, Y[i, 2])) * hw[i] / mm for i in range(len(fr))])
        rest[k] = (S['rig'], mm, X, T, Rt, gap, np.array([(mid(i, Y[i, 1]) + mid(i, Y[i, 2])) / 2 for i in range(len(fr))]), np.array([mid(i, Y[i, 2]) for i in range(len(fr))])); new[k] = [fr, c, an, hw, Y, raw, S, n]
    # ---- where the lips meet when she has nothing to say, against the foot of her nose: once for a model of her face, from every shut mouth
    base = {}
    pf = f'{W}/lips.rest.json'; base = json.load(open(pf)) if os.path.exists(pf) else {}
    for rig in {v[0] for v in rest.values()}:
        if rig in base: continue
        A, b = [], []
        for k, (rg, mm, X, T, Rt, gap, se, lo) in rest.items():
            if rg != rig: continue
            foot = X[4:].mean(0)
            for i in np.where(gap < .5)[0]: A.append(Rt[i, :2] * mm); b.append(se[i] - T[i] - Rt[i, :2] @ foot)
        A, b = np.concatenate(A), np.concatenate(b); x = np.linalg.solve(A.T @ A + np.diag([0, 0, 1e-3 * len(A)]), A.T @ b); base[rig] = x.tolist(); print(rig, 'lips under the foot of the nose (mm):', x.round(1), 'from', len(b) // 2, 'shut mouths')
    json.dump(base, open(pf, 'w')); out, idx, at = [], {}, 0; bin_ = np.fromfile(f'{B}/mouth3d.bin', np.float32).reshape(-1, K) if old['q'] and old.get('k') == K else None; old = old if bin_ is not None else {'q': {}}
    for k in ks:
        fr, c, an, hw, Y, raw, S, n = new[k]; rig, mm, X, T, Rt, gap, se, lo = rest[k]; foot = X[4:].mean(0); an3 = foot + np.array(base[rig]) * mm; A = T + np.einsum('fij,j->fi', Rt[:, :2], an3); t = S['t0'] + np.arange(n) / 60
        dn = -Rt[:, :2, 1]; dn /= np.linalg.norm(dn, axis=1, keepdims=True); low = ((lo - A) * dn).sum(1) / mm                                                                                                     # how far the lower lip is under where it rests
        F = np.concatenate([c, an[:, None], hw[:, None], Y.reshape(len(fr), -1), A, np.full((len(fr), 1), mm), low[:, None], np.zeros((len(fr), 1)), gap[:, None]], 1); F = np.stack([np.interp(np.arange(n), fr, F[:, j]) for j in range(F.shape[1])], 1); near, tip = speech(k, t)
        j = np.clip(.92 * F[:, -3] - .5, 0, 17); F[:, -3] = j * (1 - near) + np.minimum(j, 1.2) * near; F[:, -2] = tip; o = F.copy(); o[:, [0, 4 + 4 * N]] /= 1024; o[:, [1, 5 + 4 * N]] = 1 + o[:, [1, 5 + 4 * N]] / 1024; o[:, 3] /= 1024; o[:, 6 + 4 * N] /= 1024; new[k] = o.astype(np.float32)
        e = (raw - Y.reshape(len(raw), -1)) * hw[:, None] / mm; print(f'{k}: {len(fr)} faces, 1 mm = {mm:.2f} px, open {gap.max():.1f} mm, jaw {F[:, -3].max():.1f}; the lines moved {np.sqrt((e ** 2).mean()):.2f} mm (rms)')
    for k in sorted({*old['q'], *new}): a = new[k] if k in new else bin_[old['q'][k][0]:sum(old['q'][k])]; out.append(a); idx[k] = [at, len(a)]; at += len(a)
    np.vstack(out).astype(np.float32).tofile(f'{B}/mouth3d.bin'); json.dump(dict(n=N, k=K, q=idx), open(P_, 'w'))


if __name__ == '__main__': main(sys.argv[1:])

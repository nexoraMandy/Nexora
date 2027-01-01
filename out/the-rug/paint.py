"""What is woven into the rug, and into his lawyer: python3 paint.py FOLDER → roll-<look>.png (once round the roll), flat-<look>.png (the whole rug), back.png, mat-<look>.png, sock.png, and the same with -noir"""
import math, os, sys, cv2, numpy as np
f32 = np.float32; ss = lambda x, a, b: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))
PAL = (dict(base=(22, 56, 232), deep=(10, 22, 120), line=(238, 242, 255), soft=(120, 164, 255), gold=(255, 196, 74), ink=(8, 14, 70), skin=(232, 240, 255), pink=(255, 120, 160), lid=(120, 164, 255)),
       dict(base=(92, 12, 10), deep=(26, 8, 7), line=(224, 200, 156), soft=(140, 30, 22), gold=(176, 132, 66), ink=(12, 8, 6), skin=(226, 204, 164), pink=(170, 20, 14), lid=(150, 118, 78)))
RW, RH, L = 5.50, 3.50, 7.60                                                        # round the roll, its height; and the length of the rug when it lies


class Loom:
    """a picture in the units of things.py, x to the right and y up, painted by distance; what is woven has small steps"""
    def __init__(s, x0, y0, x1, y1, q, back, knot=.021): s.q = q; w, h = int((x1 - x0) * q), int((y1 - y0) * q); Y, X = np.mgrid[0:h, 0:w].astype(f32); s.X, s.Y = x0 + (X + .5) / q, y1 - (Y + .5) / q; k = knot; s.x, s.y = (np.round(s.X / k) * k, np.round(s.Y / k) * k) if k else (s.X, s.Y); s.k = k; s.im = np.zeros((h, w, 3), f32) + f32(back)
    def fill(s, d, c, a=1., soft=None): m = np.clip(.5 - d / (soft or (.016 if s.k else 1.5 / s.q)), 0, 1)[..., None] * a; s.im += (f32(c) - s.im) * m
    def dot(s, x, y, r, c, sy=1., **k): s.fill(np.hypot(s.x - x, (s.y - y) / sy) - r, c, **k)
    def box(s, x0, y0, x1, y1, c, t=None): d = np.maximum(np.maximum(x0 - s.x, s.x - x1), np.maximum(y0 - s.y, s.y - y1)); s.fill(d if t is None else np.abs(d + t / 2) - t / 2, c)
    def line(s, P, r, c):
        P = np.array(P, float); t = np.linspace(0, len(P) - 1, 60); i = np.minimum(t.astype(int), len(P) - 2); g = (t - i)[:, None]; a = lambda j: P[np.clip(i + j, 0, len(P) - 1)]; C = .5 * (2 * a(0) + (a(1) - a(-1)) * g + (2 * a(-1) - 5 * a(0) + 4 * a(1) - a(2)) * g ** 2 + (3 * a(0) - a(-1) - 3 * a(1) + a(2)) * g ** 3); lo, hi = C.min(0) - r - .08, C.max(0) + r + .08; J, I = np.flatnonzero((s.Y[:, 0] > lo[1]) & (s.Y[:, 0] < hi[1])), np.flatnonzero((s.X[0] > lo[0]) & (s.X[0] < hi[0]))
        if not len(I) or not len(J): return
        w = np.s_[J[0]:J[-1] + 1, I[0]:I[-1] + 1]; sx, sy = s.x[w], s.y[w]; d = np.full(sx.shape, 99., f32)
        for (x0, y0), (x1, y1) in zip(C, C[1:]): dx, dy = x1 - x0, y1 - y0; u = np.clip(((sx - x0) * dx + (sy - y0) * dy) / (dx * dx + dy * dy + 1e-9), 0, 1); d = np.minimum(d, np.hypot(sx - x0 - u * dx, sy - y0 - u * dy))
        m = np.clip(.5 - (d - r) / (.016 if s.k else 1.5 / s.q), 0, 1)[..., None]; s.im[w] += (f32(c) - s.im[w]) * m
    def diamond(s, x, y, a, b, c, t=None): d = (np.abs(s.x - x) / a + np.abs(s.y - y) / b - 1) * min(a, b) * .7; s.fill(d if t is None else np.abs(d + t / 2) - t / 2, c)


def face(M, look, p, x0=0., y0=0., k=1., white=(255, 255, 255)):
    """sleepy, always"""
    X = lambda x: x0 + x * k; Y = lambda y: y0 + y * k; ex, r = .47, .255; I = p['skin'] if p is PAL[1] else p['line']; lid = dict(sleep=.02, half=.10, fear=9, open=9, up=9, dizzy=9, down=.12).get(look, 9)
    for s in (1, -1):
        if look == 'shut': M.line([(X(s * ex - .24), Y(.0)), (X(s * ex), Y(-.10)), (X(s * ex + .24), Y(.0))], .034 * k, I)
        elif look == 'dizzy':
            M.dot(X(s * ex), Y(0), (r + .03) * k, p['ink']); M.dot(X(s * ex), Y(0), r * k, white); M.line([(X(s * ex + s * (.015 + .20 * a / 13) * math.cos(a)), Y((.015 + .20 * a / 13) * math.sin(a))) for a in np.linspace(0, 13, 46)], .018 * k, p['ink'])
        else:
            dx, dy, pr = dict(fear=(-.02, .03, .085), up=(0, .09, .15), down=(0, -.11, .15), open=(0, 0, .16)).get(look, (0, -.06, .155)); M.dot(X(s * ex), Y(0), (r + .03) * k, p['ink']); M.dot(X(s * ex), Y(0), r * k, white); M.dot(X(s * (ex - .03) + dx), Y(dy), pr * k, p['ink']); M.dot(X(s * (ex - .03) + dx + .32 * pr), Y(dy + .40 * pr), .34 * pr * k, white)
            if lid < 1: d = np.maximum(np.hypot(M.x - X(s * ex), M.y - Y(0)) - (r + .035) * k, Y(lid) - M.y); M.fill(d, p['lid']); M.line([(X(s * ex - r - .01), Y(lid)), (X(s * ex + r + .01), Y(lid))], .024 * k, p['ink'])
        b = .43 if look in ('fear', 'open', 'up', 'dizzy') else .36; M.line([(X(s * (ex + .25)), Y(b - (.09 if look == 'fear' else .05))), (X(s * ex), Y(b + .03)), (X(s * (ex - .22)), Y(b + (.10 if look == 'fear' else -.01)))], .030 * k, I); M.dot(X(s * .86), Y(-.34), .17 * k, p['pink'], a=.8, soft=.16 * k)
    m = dict(fear=[(-.34, -.48), (-.24, -.41), (-.12, -.51), (0, -.42), (.12, -.51), (.24, -.42), (.34, -.49)], dizzy=[(-.30, -.50), (-.15, -.42), (0, -.50), (.15, -.42), (.30, -.50)]).get(look, [(-.30, -.40), (-.12, -.50), (.12, -.50), (.30, -.40)]); M.line([(X(a), Y(b)) for a, b in m], .030 * k, I)


def wool(im, seed, q, k=.9):
    r = np.random.default_rng(seed); n = lambda s: (lambda z: z / z.std())(cv2.GaussianBlur(r.normal(0, 1, im.shape[:2]).astype(f32), (0, 0), s)); h = im.shape[0]; row = .5 + .5 * np.cos(np.arange(h) / q / .042 * 2 * np.pi)[:, None]; return (im * (1 + k * (.035 * n(1.2) + .045 * n(8) + .03 * n(34) - .07 * (1 - row)))[..., None]).clip(0, 255)


def border(M, p, x0, y0, x1, y1, ends=(1, 1, 1, 1)):
    """the frame of a Persian rug: ends = which sides it has (left, bottom, right, top)"""
    B = 99.; a = [x0 if ends[0] else -B, y0 if ends[1] else -B, x1 if ends[2] else B, y1 if ends[3] else B]; i = lambda d: (a[0] + d, a[1] + d, a[2] - d, a[3] - d); M.box(*a, p['deep'], .62); M.box(*i(.07), p['gold'], .045); M.box(*i(.50), p['gold'], .045); M.box(*i(.58), p['line'], .03)
    for s, (c, lo, hi, v) in enumerate(((a[0] + .31, y0, y1, 1), (a[1] + .31, x0, x1, 0), (a[2] - .31, y0, y1, 1), (a[3] - .31, x0, x1, 0))):
        if ends[s]: n = max(1, int(round((hi - lo) / .44))); [(M.diamond(*((c, z) if v else (z, c)), .15, .15, p['line']), M.diamond(*((c, z) if v else (z, c)), .075, .075, p['soft'])) for z in (lo + (j + .5) * (hi - lo) / n for j in range(n))]


def rug(M, p, x0, y0, x1, y1, ends, motifs):
    r = np.random.default_rng(4); M.box(x0, y0, x1, y1, p['base'])
    for x, y, s in motifs: M.diamond(x, y, .26 * s, .34 * s, p['deep']); M.diamond(x, y, .26 * s, .34 * s, p['gold'], .035); M.diamond(x, y, .12 * s, .16 * s, p['line'])
    border(M, p, x0, y0, x1, y1, ends)


if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); sv = lambda n, a: cv2.imwrite(f'{o}/{n}.png', a[..., ::-1].astype(np.uint8)); Q = 230
    for noir, e in ((0, ''), (1, '-noir')):
        p = PAL[noir]; w = (236, 222, 190) if noir else (255, 255, 255)
        for l in ('sleep', 'shut', 'open', 'fear', 'dizzy', 'up', 'down'):                         # round the roll: the face is in the middle, the free end at the right
            M = Loom(-RW / 2, 0, RW / 2, RH, Q, p['base']); rug(M, p, -RW / 2, 0, RW / 2, RH, (0, 1, 0, 1), [(x, y, s) for x in (-2.3, -1.45, 1.45, 2.3) for y, s in ((1.05, .7), (1.75, 1.), (2.45, .7))]); M.diamond(0, 1.78, 1.50, 1.28, p['deep']); M.diamond(0, 1.78, 1.50, 1.28, p['gold'], .05); M.diamond(0, 1.78, 1.36, 1.15, p['base']); face(M, l, p, 0, 1.90, 1.06, w); sv(f'roll-{l}{e}', wool(M.im, 3, Q))
        for l in ('sleep', 'fear', 'up'):                                                       # lying: seen from her side, the face is the right way up
            M = Loom(-RH / 2, 0, RH / 2, L, 170, p['base']); m = [(x, y, 1.) for y in (1.3, 2.05, 5.55, 6.3) for x in (-.62, 0, .62)]; rug(M, p, -RH / 2, 0, RH / 2, L, (1, 1, 1, 1), m); M.diamond(0, L / 2, 1.06, 1.42, p['deep']); M.diamond(0, L / 2, 1.06, 1.42, p['gold'], .05); M.diamond(0, L / 2, .97, 1.30, p['base']); face(M, l, p, 0, L / 2 + .08, .92, w); sv(f'flat-{l}{e}', wool(M.im, 5, 170))
        im = np.zeros((int(RH * 120), int(3 * 120), 3), f32) + f32(p['soft'] if not noir else p['deep']); sv('back' + e, wool(im, 9, 120, 1.6))
        for l in ('open', 'shut', 'left', 'fear'):                                                      # his lawyer, out of a bathroom
            c = (150, 126, 92) if noir else (255, 168, 200); P = dict(PAL[noir]); P['line'] = P['skin'] = P['ink']; M = Loom(-1.3, -.1, 1.3, 2.7, 300, c, 0); face(M, l if l != 'left' else 'open', P, 0, 1.72, 1.0, w)
            if l == 'left': [(M.dot(s * .47, 1.72, .255, w), M.dot(s * .44 + .09, 1.72, .15, P['ink']), M.dot(s * .44 + .135, 1.78, .05, w)) for s in (1, -1)]
            r = np.random.default_rng(6); n = lambda s: (lambda z: z / z.std())(cv2.GaussianBlur(r.normal(0, 1, M.im.shape[:2]).astype(f32), (0, 0), s)); dx, dy = n(3.) * 2.6, n(3.) * 2.6; h, W_ = M.im.shape[:2]; gy, gx = np.mgrid[0:h, 0:W_].astype(f32); im = cv2.remap(M.im, gx + dx, gy + dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); sv(f'mat-{l}{e}', (im * (1 + .05 * n(1.5) + .07 * n(5))[..., None]).clip(0, 255))
        h = 700; y = np.linspace(0, 1, h)[:, None]; st = (np.sin(y * 2 * np.pi * 7) > 0).astype(f32); a, b = (f32((214, 190, 148)), f32((96, 14, 11))) if noir else (f32((250, 250, 255)), f32((30, 70, 250))); im = (b + (a - b) * cv2.GaussianBlur(np.repeat(st, 300, 1), (0, 0), 2)[..., None]); sv('sock' + e, wool(im, 8, 120, 1.3))

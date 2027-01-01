"""What is printed on the toaster and burnt into the toast, for the day and for the night: python3 paint.py FOLDER → face-<look>.png, toast-<word>.png, and the same with -noir     FONT: Barlow Condensed Bold"""
import math, os, sys, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
F = lambda s: ImageFont.truetype(os.environ['FONT'], s); f32 = np.float32
WORDS = {'no': ['NO'], 'yes': ['YES'], 'home': ['HOME'], 'know': ['I', 'KNOW'], 'lucky': ['LUCKY'], 'me': ['OK', 'IT WAS', 'ME'], 'bye': ['BYE']}
FW, FH = 3.50, 2.16                                                               # the enamel plate, in the units of things.py


def face(look, noir):
    """the face of the whale, on a plate: it never stops smiling"""
    q = 300; k = 2; w, h = int(FW * q), int(FH * q); blue, white, navy, ink, pink = ((30, 27, 24), (250, 240, 216), (10, 8, 7), (226, 205, 166), (170, 20, 14)) if noir else ((24, 62, 250), (246, 248, 255), (8, 14, 70), (8, 14, 70), (255, 120, 160)); im = Image.new('RGB', (w * k, h * k), blue); d = ImageDraw.Draw(im); X = lambda x: (x + FW / 2) * q * k; Y = lambda y: (FH - y) * q * k; R = lambda r: r * q * k
    def dot(x, y, r, c, sy=1.): d.ellipse([X(x) - R(r), Y(y) - R(r * sy), X(x) + R(r), Y(y) + R(r * sy)], fill=c)
    def line(P, r, c):
        P = np.array(P, float); t = np.linspace(0, len(P) - 1, 140); i = np.minimum(t.astype(int), len(P) - 2); g = (t - i)[:, None]; a = lambda j: P[np.clip(i + j, 0, len(P) - 1)]; C = .5 * (2 * a(0) + (a(1) - a(-1)) * g + (2 * a(-1) - 5 * a(0) + 4 * a(1) - a(2)) * g ** 2 + (3 * a(0) - a(-1) - 3 * a(1) + a(2)) * g ** 3); [dot(x, y, r, c) for x, y in C]
    ex, ey, r = .60, 1.28, .30; dx, dy, pr = dict(up=(-.05, .05, .20), left=(-.075, .05, .19), wink=(0, .02, .20), smug=(-.05, -.085, .17), fear=(-.03, .04, .10), down=(-.04, -.11, .19)).get(look, (0, 0, .2))
    for s in (1, -1):
        sh = look == 'shut' or look == 'smug' and 0
        if sh: line([(s * ex - .28, ey - .02), (s * ex, ey - .12), (s * ex + .28, ey - .02)], .040, ink)
        else: dot(s * ex, ey, r + .030, navy); dot(s * ex, ey, r, (255, 255, 255)); dot(s * (ex - .045) + dx, ey - .01 + dy, pr, navy); dot(s * (ex - .045) + dx + .07 * pr / .2, ey + .085 * pr / .2 + dy, .072 * pr / .2, (255, 255, 255))
        if look == 'smug': d.rectangle([X(s * ex) - R(r + .05), Y(ey + r + .06), X(s * ex) + R(r + .05), Y(ey + .06)], fill=blue); line([(s * ex - r - .02, ey + .06), (s * ex + r + .02, ey + .06)], .034, navy if not noir else ink)
        by = ey + .46; B = dict(fear=[(s * .84, by - .06), (s * .62, by + .07), (s * .42, by + .13)], smug=[(s * .88, by - .10), (s * .62, by - .04), (s * .38, by - .12)], down=[(s * .86, by - .12), (s * .62, by), (s * .42, by + .06)]).get(look, [(s * .88, by - .10), (s * .64, by + .03), (s * .42, by + .03)]); line(B, .036, ink)
    M = dict(fear=[(-.50, .62), (-.36, .70), (-.22, .58), (-.08, .68), (.06, .57), (.20, .68), (.34, .58), (.50, .66)], smug=[(-.34, .66), (-.10, .60), (.18, .62), (.52, .84)], down=[(-.40, .66), (-.15, .58), (.15, .58), (.40, .66)]).get(look, [(-.58, .78), (-.34, .58), (0, .50), (.34, .58), (.58, .78)]); line(M, .030, ink); im = im.resize((w, h), Image.LANCZOS)
    b = np.asarray(im).astype(f32); y, x = np.mgrid[0:h, 0:w].astype(f32); u = x / q - FW / 2; v = FH - y / q
    for s in (1, -1): g = np.clip(1.25 - np.hypot(u - s * 1.10, v - .90) / .20, 0, 1)[..., None] * .75; b = b + (f32(pink) - b) * g
    if look == 'fear':                                                            # two drops of sweat
        for cx, cy, r_ in ((1.38, 1.66, .085), (-1.42, 1.36, .065)): D_ = np.hypot(u - cx, np.where(v > cy, (v - cy) * .52, v - cy)) + np.where(v > cy, (v - cy) * .32, 0); g = np.clip((r_ - D_) * q / 2 + .5, 0, 1)[..., None]; b = b + (f32((230, 215, 185) if noir else (190, 225, 255)) - b) * g
    return b.clip(0, 255)


def slice_(n=220):
    """the outline of a slice of bread, x and z, from the middle of its foot"""
    P = [(1.10, 0), (1.14, .5), (1.13, 1.05), (1.10, 1.40), (1.24, 1.66), (1.22, 2.00), (.98, 2.24), (.55, 2.36), (0, 2.40)]; P = P + [(-x, y) for x, y in P[-2::-1]]; P = np.array(P); t = np.linspace(0, len(P) - 1, n); i = np.minimum(t.astype(int), len(P) - 2); g = (t - i)[:, None]; a = lambda j: P[np.clip(i + j, 0, len(P) - 1)]; return .5 * (2 * a(0) + (a(1) - a(-1)) * g + (2 * a(-1) - 5 * a(0) + 4 * a(1) - a(2)) * g ** 2 + (3 * a(0) - a(-1) - 3 * a(1) + a(2)) * g ** 3)
TX, TZ = (-1.30, 1.30), (-.10, 2.50)


def bread(lines, noir, q=330):
    w, h = int((TX[1] - TX[0]) * q), int((TZ[1] - TZ[0]) * q); m = np.zeros((h, w), np.uint8); P = slice_(); cv2.fillPoly(m, [np.int32(np.c_[(P[:, 0] - TX[0]) * q, (TZ[1] - P[:, 1]) * q])], 255); d = cv2.distanceTransform(m, cv2.DIST_L2, 5) / q; r = np.random.default_rng(7); n = lambda s: (lambda z: z / z.std())(cv2.GaussianBlur(r.normal(0, 1, (h, w)).astype(f32), (0, 0), s)); big, mid, fine = n(40), n(9), n(1.6)
    k = np.clip(1 - d / .62 + .13 * big + .05 * mid, 0, 1) ** 1.6; A, B_, C = [f32(c) for c in (((236, 222, 190), (176, 142, 98), (70, 46, 28)) if noir else ((246, 205, 138), (214, 140, 62), (120, 62, 22)))]; c = A + (B_ - A) * np.clip(k * 1.5, 0, 1)[..., None]; c = c + (C - c) * np.clip(k * 2 - 1.05, 0, 1)[..., None]
    p = np.clip(-(n(3.2) + .5 * n(1.4)) - 1.55, 0, 1.2)[..., None]; c = c * (1 - .26 * p) * (1 + .030 * fine + .045 * mid)[..., None]                                  # the holes of the crumb
    sz = {1: 1000, 2: 780, 3: 620}[len(lines)]; W_ = 1.92 * q; z = [min(sz, int(sz * W_ / F(sz).getlength(l))) for l in lines]; lim = {1: 1.32, 2: .84, 3: .62}[len(lines)] * q / .70; z = [min(a, int(lim)) for a in z]; H_ = [.70 * a for a in z]; gap = .13 * q; tot = sum(H_) + gap * (len(z) - 1); y = (TZ[1] - 1.17) * q - tot / 2; T = Image.new('L', (w, h)); D = ImageDraw.Draw(T)
    for l, a, hh in zip(lines, z, H_): D.text((w / 2, y + hh), l, font=F(a), fill=255, anchor='ms'); y += hh + gap
    t = np.asarray(T).astype(f32) / 255; o = lambda s: cv2.GaussianBlur(t, (0, 0), s); ed = np.clip((o(3.) - .5 + .10 * mid + .05 * fine) * 5 + .5, 0, 1); halo = np.clip(o(15) * 1.1, 0, 1) * (1 - ed); ink = f32((26, 15, 9) if noir else (58, 24, 8)); c = c + (c * f32((.52, .40, .30)) - c) * (halo * .85)[..., None]; c = c + (ink * (1 + .25 * big + .18 * mid)[..., None] - c) * (ed * .95)[..., None]; return c.clip(0, 255)


if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); sv = lambda n, a: cv2.imwrite(f'{o}/{n}.png', a[..., ::-1].astype(np.uint8))
    for noir, e in ((0, ''), (1, '-noir')):
        for l in ('up', 'left', 'shut', 'smug', 'fear', 'down'): sv(f'face-{l}{e}', face(l, noir))
        for k, L in WORDS.items(): sv(f'toast-{k}{e}', bread(L, noir))

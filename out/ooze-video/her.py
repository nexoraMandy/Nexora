"""The end of the film, from the second 27: the studio of Mandy in purple, INK on the wall, and Happy New Year. Her pictures come from the engine of the series (branch claude/brave-wozniak-lb3za0: out/mandy-series, mandy-room, mandy-presents), with act.py of this folder.
    SERIES=…/out/mandy-series python her.py WORK still OUT.jpg 27.6 31 …        python her.py WORK part i n FOLDER
WORK: full/st-key.exr, st-ring.exr (../mandy-room/room.py), fonts/*.ttf, out/f/*.png and out/track.b07.json (../mandy-presents/film.py)"""
import json, os, sys, cv2, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); AV = sys.argv[1:]; WORK = os.path.abspath(AV[0]); sys.argv = ['common.py', D, WORK]; sys.path.insert(0, os.environ['SERIES']); import common as C
from PIL import Image, ImageDraw
W, H, FPS, f32, B, BB, hx, ss, out, lerp = C.W, C.H, 30, np.float32, C.B, C.BB, C.hx, C.ss, C.out, C.lerp; C.WK = WORK + '/out'; C.R.WK = WORK
INK = dict(key=('ffeee2', .93, (-.55, -.5, .7)), l=('a678ff', 1.5), r=('e0b4ff', 1.6), amb=('7a45ff', .32), ev=1.)


class Set(C.R.Set):
    def __init__(s):
        up = lambda p: cv2.resize(C.K.plate(f'{WORK}/full/{p}.exr'), (1188, 2112), interpolation=cv2.INTER_CUBIC).clip(0, 60); s.key, s.ring = up('st-key'), up('st-ring'); s.y, s.x = np.mgrid[0:H, 0:W].astype(f32); s.y1 = s.y / H; s.tr = json.load(open(WORK + '/out/track.b07.json')); s.st, s.spr, s.txt, s.words = {}, {}, {}, []


# the sky of the last night of the year: (second, x, y, colour, how big, how many)
SKY = [(30.0, 250, 420, 'ffd58a', 1.10, 90), (30.0, 850, 360, 'c79bff', 1.10, 90), (30.5, 540, 250, 'ffffff', 1.25, 110), (31.0, 130, 760, 'ff9be0', .95, 70), (31.25, 965, 720, '9db4ff', .95, 70), (32.0, 300, 300, 'c79bff', 1.05, 80), (32.5, 830, 480, 'ffd58a', 1.05, 80), (33.0, 540, 330, 'ff9be0', 1.0, 80), (33.5, 170, 520, '9db4ff', 1.0, 80), (34.0, 900, 300, 'ffffff', 1.2, 100), (34.5, 260, 260, 'ffd58a', 1.25, 110), (35.0, 760, 560, 'c79bff', 1.1, 90), (35.25, 420, 420, 'ffffff', 1.0, 80)]


def sky(t):
    """fireworks as light (linear): every spark is a short stroke along its own way, that falls and goes out"""
    L = np.zeros((H, W, 3), np.uint8); G = np.zeros((H, W, 3), f32); any_ = 0
    for j, (a, x, y, col, k, n) in enumerate(SKY):
        u = t - a
        if not 0 <= u < 1.9: continue
        any_ = 1; r = np.random.default_rng(100 + j); an = r.uniform(0, 2 * np.pi, n); sp = 860 * k * np.sqrt(r.uniform(.25, 1., n)); dr = 2.6; c = np.array([int(col[i:i + 2], 16) for i in (0, 2, 4)], float); q = (1 - u / 1.9) ** 1.6 * min(1., .25 + u * 4)
        at = lambda v: (x + np.cos(an) * sp * (1 - np.exp(-dr * v)) / dr, y + np.sin(an) * sp * (1 - np.exp(-dr * v)) / dr + 95 * v * v)
        (x1, y1), (x0, y0) = at(u), at(max(0, u - .085)); tw = .55 + .45 * np.sin(t * 38 + np.arange(n) * 2.1) if u > .7 else np.ones(n); im = np.zeros((H, W, 3), np.uint8)
        for i in range(n): v = tuple(float(z) for z in c * q * tw[i]); cv2.line(im, (int(x0[i] * 16), int(y0[i] * 16)), (int(x1[i] * 16), int(y1[i] * 16)), v, 3, cv2.LINE_AA, 4)
        L = cv2.add(L, im)
        if u < .3: G += (np.exp(-((C_X - x) ** 2 + (C_Y - y) ** 2) / (2 * (120 + 500 * u) ** 2)) * (1 - u / .3) ** 2 * .30)[..., None] * hx(col)
    if not any_: return None
    s = C.K.lin(L.astype(f32) / 255); return s * 1.5 + BB(s, 5) * 1.6 + BB(s, 30) * 2.6 + G


C_Y, C_X = np.mgrid[0:H, 0:W].astype(f32)


def rise(v, s, x, y, fn, size, t, a, z, col='ffffff', tr=0., mid=True, glow=0., al=1.):
    """letters that come up one after another from behind their line, on the finished picture (the same as hud.js)"""
    if not a <= t < z: return v
    F = C.font(fn, size); sp = tr * size; ws = [F.getlength(c) + sp for c in s]; w = sum(ws) - sp; X = x - w / 2 if mid else x; m = Image.new('L', (W, int(size * 1.5))); d = ImageDraw.Draw(m); dl = min(.022, .26 / len(s)); b = int(size * 1.1)
    for i, c in enumerate(s):
        u = out(t, a + i * dl, a + i * dl + .38)
        if u > 0: d.text((X, b + (1 - u) * size), c, font=F, fill=int(255 * min(1, u * 1.8)), anchor='ls')
        X += ws[i]
    m = np.asarray(m).astype(f32) / 255; m[int(b + size * .24):] = 0; m *= al * (1 - ss(t, z - .14, z)); q = int(size * .7); m = np.pad(m, ((q, q), (0, 0))); y0 = int(y - b) - q; c = np.array([int(col[i:i + 2], 16) / 255 for i in (0, 2, 4)], f32); v = v.copy(); r = v[y0:y0 + m.shape[0]]; m = m[:r.shape[0]]
    sh = BB(m, size * .13)[..., None]; r *= 1 - .55 * np.clip(sh * 1.5, 0, 1)
    if glow: r += BB(m, size * .22)[..., None] * c * glow
    v[y0:y0 + m.shape[0]] = r * (1 - m[..., None]) + c * m[..., None]; return np.clip(v, 0, 1)


def paper(s, t, a, n, seed=3):
    """confetti in the studio, behind her: nothing crosses her face"""
    if not 0 <= t - a < 3.2: return s
    z = np.zeros((H, W, 3), f32); m = np.clip(C.confetti(z, t, a, n, seed, ('ffffff',)) / .72, 0, 1); return s * (1 - m) + C.K.lin(C.confetti(z, t, a, n, seed, ('7a3cff', 'ffffff', 'c79bff', 'ffd23f', 'ff9be0'))) * 1.25


def veil(v, y0, y1, k):
    g = np.clip((C_Y[:, :1] - y0) / (y1 - y0), 0, 1); g = (g * g * (3 - 2 * g) * k)[..., None]; return v * (1 - g) + np.array([.055, .015, .16], f32) * g


GOLD, WHITE, LILA = 'ffdf9e', 'ffffff', 'd9c6ff'
def picture(st, t):
    a = t < 30.; z = lerp(1.06, 1., ss(t, 27, 30)) if a else 1.02 + .02 * np.sin((t - 30) * .5)
    beat = np.exp(-((t * 2) % 1) * 5); s = C.studio(st, t, 'ink', z, ring=.34 if a else .30); s = s * (.40 * (1 + .06 * beat)) * f32([1.30, .88, .90])                                    # the purple of Ink, deep: the ring and the words are the light
    if not a:
        s = s * lerp(1., .34, ss(t, 30., 30.5)); k = sky(t)                             # the lamps go down for the fireworks
        if k is not None: s = s + k
        s = paper(paper(s, t, 30., 110), t, 34., 90, 8)
    st.nm = (380, 240) if a else (372, 236); s = C.R.name(st, s, 'INK' if a else '2027', t, 27.06 if a else 30., 30. if a else 99., hx('ffffff') * 1.5)
    hit = np.exp(-(t - 30) * 7) if not a else 0.; S = dict(INK, key=(INK['key'][0], INK['key'][1] * (1 + .25 * hit), INK['key'][2])); v = C.film(st, C.her(st, t, s, S), t)
    if a:
        v = veil(v, 1180, 1620, .80); v = rise(v, 'INK IS ON NEXORA', 540, 1540, 'bc700', 150, t, 27.5, 30, WHITE, .005, glow=.22); v = rise(v, 'TOKENS AND WALLETS, READ ON THE CHAIN', 540, 1622, 'pm400', 34, t, 28.0, 30, LILA, .06)
        x = [('TOKEN SCAN', 28.5), ('WALLET SCORES', 28.75), ('DEV CHECK', 29.0)]; X = 116
        for n, q in x: v = tag(v, n, X, 1720, t, q, 30); X += tagw(n) + 24
        f = 1 - ss(t, 27., 27.32); v = v * (1 - f) + np.array([.42, .17, 1.], f32) * f
    else:
        v = veil(v, 1080, 1560, .80)
        v = rise(v, 'HAPPY', 540, 1420, 'bc700', 250, t, 30.04, 99, GOLD, .03, glow=.38); v = rise(v, 'NEW YEAR', 540, 1650, 'bc700', 250, t, 30.36, 99, WHITE, .03, glow=.30)
        v = rise(v, 'NEW CALENDAR, SAME WALLETS', 540, 1736, 'bc400', 58, t, 31.78, 33.9, LILA, .05); v = rise(v, 'NEXORA', 540, 1766, 'bc300', 92, t, 34.0, 99, WHITE, .42); v = rise(v, '@nexora_Pons', 540, 1826, 'pm400', 32, t, 34.35, 99, LILA, .08); f = .55 * np.exp(-(t - 30) * 11); v = v * (1 - f) + f
    v = v * (1 - ss(t, 35.72, 35.98)); return v


tagw = lambda s: C.font('pm400', 29).getlength(s) + 3 * (len(s) - 1) + 44
def tag(v, s, x, y, t, a, z):
    u = out(t, a, a + .3)
    if u <= 0: return v
    k = 2; F = C.font('pm400', 29 * k); w = int(tagw(s)); im = Image.new('L', ((w + 8) * k, 70 * k)); d = ImageDraw.Draw(im); d.rounded_rectangle([4 * k, 4 * k, (w + 4) * k, 66 * k], 8 * k, outline=255, width=2 * k); X = 26 * k
    for c in s: d.text((X, 36 * k), c, font=F, fill=255, anchor='lm'); X += F.getlength(c) + 3 * k
    m = cv2.resize(np.asarray(im).astype(f32) / 255, (w + 8, 70), interpolation=cv2.INTER_AREA) * u * (1 - ss(t, z - .12, z)); y0, x0 = int(y - 35 + 18 * (1 - u)), int(x - 4); v = v.copy(); r = v[y0:y0 + 70, x0:x0 + w + 8]; m = m[:, :r.shape[1]]; v[y0:y0 + 70, x0:x0 + w + 8] = r * (1 - m[..., None]) + m[..., None] * np.array([.85, .78, 1.], f32); return v


if __name__ == '__main__':
    st = Set(); go = lambda t: (np.clip(picture(st, t), 0, 1)[..., ::-1] * 255 + .5).astype(np.uint8)
    if AV[1] == 'still':
        L = [cv2.resize(go(float(t)), (540, 960), interpolation=cv2.INTER_AREA) for t in AV[3:]]; cv2.imwrite(AV[2], np.vstack([np.hstack((L[i:i + 4] + [np.zeros_like(L[0])] * 3)[:4]) for i in range(0, len(L), 4)]) if len(L) > 1 else go(float(AV[3])), [cv2.IMWRITE_JPEG_QUALITY, 92])
    else:
        i, n, o = int(AV[2]), int(AV[3]), AV[4]; os.makedirs(o, exist_ok=True)
        for f in range(810 + i, 1080, n):
            p = f'{o}/{f:04d}.jpg'
            if not os.path.exists(p): cv2.imwrite(p + '.tmp.jpg', go(f / FPS), [cv2.IMWRITE_JPEG_QUALITY, 97]); os.rename(p + '.tmp.jpg', p)

"""DON'T MISS IT: what is seen at the second t. The roof at night (../places.py), the town whose windows go out one by one, two rockets: the first is lost, the second writes the mark of fomo in the sky. Run through ../../mandy-series/common.py (../README.md)."""
import math, os, sys, cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..'); import act, vlog as G; from vlog import C, W, H, DEG, FP, ss, lerp, hx, pop, f32, B, BB, show, label, clock, plate, warp, wave
from PIL import Image
T, DUR, HER = act.T, act.DUR, act.SHOTS; CUT = {k: s['a'] for k, s in HER.items()} | dict(s1=T(4), s2=T(38)); CUTS = sorted([*CUT.values(), DUR]); shot = lambda t: max((k for k in CUT if CUT[k] <= t + 1e-6), key=lambda k: CUT[k])
WHIP = [(T(4), 9., 27.), (T(7), -6., -27.), (T(24), 40., 0.), (T(38), 9., 27.), (T(44), -6., -27.)]; AMP = (1.15, .75, .95, 0.); SEED = {k: i * 7 for i, k in enumerate(CUT)}; NEAR = ('b2', 'c2')
LOGO = os.environ['LOGOS2'] + '/fomo_symbol.png'; AT = '@nexora_pons'; GOLD_, LILA, AZUL = hx('ffc46a'), hx('dfe2ff'), hx('6f8cff')
BURST1, BURST2 = 1.80, T(39)                                                              # when each one opens

# ---- fire
def glow(a): return a + .55 * BB(a, 9) + .40 * BB(a, 34) + .25 * BB(a, 110)


def dot(c, x, y, r, col, al=1.):
    if -60 < x < c.shape[1] + 60 and -60 < y < c.shape[0] + 60 and al > .004: cv2.circle(c, (int(x * 16), int(y * 16)), max(8, int(r * 16)), tuple(float(q) for q in np.asarray(col) * al), -1, cv2.LINE_AA, 4)


def seg(c, p, q, w, col, al=1.):
    if al > .004: cv2.line(c, (int(p[0] * 16), int(p[1] * 16)), (int(q[0] * 16), int(q[1] * 16)), tuple(float(x) for x in np.asarray(col) * al), max(1, int(round(w))), cv2.LINE_AA, 4)


def tail(c, P, u, t, seed):
    """a rocket on its way: P(u) where it is, u 0…1; the sparks it leaves fall and go out"""
    r = np.random.default_rng(seed)
    for i in range(46):
        a = u - .55 * (i / 46) ** 1.3
        if a < 0: break
        p, q = P(a), P(max(0, a - .016)); k = (1 - i / 46) ** 2; seg(c, p, q, 7 * k + 1.2, lerp(GOLD_, hx('fff6e0'), k), 5.5 * k)
    for i in range(70):
        a = r.random() * u; d = (u - a) * .62
        if d < .5: p = P(a); dot(c, p[0] + r.normal(0, 60) * d, p[1] + 190 * d * d + r.normal(0, 26) * d, 2.2, GOLD_, 2.6 * (1 - d / .5) ** 2 * (.5 + .5 * math.sin(t * 40 + i)))
    p = P(u); dot(c, *p, 8, hx('fff4d8'), 9.)


def ball(c, t, a, x, y, R_, n, seed, col, life=1.5, fall=150.):
    """a round one: sparks that fly, slow down, hang and fall"""
    u = t - a
    if not 0 <= u < life: return
    r = np.random.default_rng(seed); th = r.uniform(0, 2 * np.pi, n); z = np.sqrt(r.uniform(.05, 1, n)); pos = lambda v: (1 - math.exp(-4.6 * v)); k = (1 - u / life) ** 1.4
    for i in range(n):
        q = lambda v: (x + math.cos(th[i]) * z[i] * R_ * pos(v), y + math.sin(th[i]) * z[i] * R_ * pos(v) + fall * v * v); tw = .6 + .4 * math.sin(t * 34 + i * 2.1) if u > .5 else 1.; seg(c, q(u), q(max(0, u - .07 * (1 - u / life))), 3.4, lerp(hx('fff6ea'), col, min(1, u * 3)), 4.6 * k * tw)


def smoke(s, t, a, x, y, k=1.):
    u = t - a; yy, xx = np.mgrid[0:H, 0:W].astype(f32); m = 0.
    for i, (dx, dy, r) in enumerate(((0, 0, 150), (-120, 40, 110), (120, 30, 120), (30, -90, 100), (-50, 120, 90))): w = r * (1 + .5 * u); m = m + np.exp(-(((xx - x - dx * (1 + .4 * u) - 26 * u) / w) ** 2 + ((yy - y - dy * (1 + .4 * u)) / w) ** 2))
    n = cv2.resize(B(np.random.default_rng(3).normal(0, 1, (48, 27)).astype(f32), 1.2) * 1.6, (W, H), interpolation=cv2.INTER_CUBIC); m = np.clip(m * (.75 + .5 * n), 0, 1)[..., None] * .30 * k; return s * (1 - m) + hx('8b8fd6') * .34 * m


# ---- the sky, when the phone looks up
def sky(st, t, h):
    if 'sky' not in st.st:
        y = np.linspace(0, 1, H)[:, None, None]; s = np.repeat(hx('03061c') * (1 - y) + hx('1b2170') * y ** 1.6 + hx('4a2f86') * .55 * np.clip((y - .62) / .38, 0, 1) ** 2, W, 1).astype(f32); r = np.random.default_rng(12); stars = np.zeros((H + 200, W + 200, 3), f32)
        for _ in range(230): dot(stars, r.uniform(0, W + 200), r.uniform(0, H + 200), r.uniform(.8, 2.1), lerp(hx('bcd0ff'), hx('ffe9cf'), r.random()), r.uniform(.25, 1.6))
        st.st['sky'] = s, stars + .5 * BB(stars, 8)
    s, stars = st.st['sky']; x, y = int(100 - h[0] * DEG * .5), int(100 + h[1] * DEG * .5); x, y = int(np.clip(x, 0, 199)), int(np.clip(y, 0, 199)); return s + stars[y:y + H, x:x + W]


_mk = {}
def mark(cx, cy, w, n=620):
    """points of the mark of fomo: most of them on its line"""
    if not _mk:
        a = np.asarray(Image.open(LOGO).convert('L').resize((1024, 1024), 3)).astype(f32) / 255; m = (a > .5).astype(np.uint8); K, _ = cv2.findContours(m, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE); P = np.concatenate([k[:, 0] for k in K if len(k) > 60]).astype(f32); P = P[np.linspace(0, len(P) - 1, int(n * .72)).astype(int)]; ys, xs = np.where(cv2.erode(m, np.ones((23, 23), np.uint8)) > 0); r = np.random.default_rng(4); Q = []
        while len(Q) < n - len(P):
            i = r.integers(len(xs)); p = (xs[i], ys[i])
            if all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 > 21 ** 2 for q in Q[-400:]) or r.random() < .02: Q.append(p)
        ys, xs = np.where(m > 0); _mk['P'] = np.concatenate([P, f32(Q)]); _mk['c'] = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2; _mk['w'] = xs.max() - xs.min(); _mk['m'] = m.astype(f32)
    k = w / _mk['w']; return (_mk['P'] - f32(_mk['c'])) * k + f32([cx, cy]), k


def written(s, t, a, cx, cy, w):
    """the second one: every spark knows where to go"""
    u = t - a
    if u < 0: return s
    P, k = mark(cx, cy, w); r = np.random.default_rng(9); c = np.zeros((H, W, 3), f32); go = 1 - (1 - min(1, u / .62)) ** 4; down = max(0., u - 2.1); big = np.hypot(*(P - f32([cx, cy])).T).max()
    for i, p in enumerate(P):
        lag = r.uniform(0, .10); e = 1 - (1 - np.clip((u - lag) / .58, 0, 1)) ** 4; e0 = 1 - (1 - np.clip((u - lag - .035) / .58, 0, 1)) ** 4; over = 1 + .10 * math.sin(math.pi * min(1, max(0, (u - lag) / .85))); sw = (1 - e) * 60 * math.sin(i * 1.7); q = lambda v: (cx + (p[0] - cx) * v * over + sw * (v < 1), cy + (p[1] - cy) * v * over + 46 * down * down * (1 + .8 * math.sin(i))); col = lerp(lerp(hx('fff3dc'), LILA, min(1, u * 2.2)), AZUL if i % 9 == 0 else GOLD_ if i % 13 == 0 else LILA, .7); tw = 1 + .38 * math.sin(t * (17 + i % 11) + i * 1.3) * min(1, u); al = 3.0 * tw * (1 - .25 * min(1, down)); x, y = q(e); dot(c, x, y, 3.5, col, al); seg(c, (x, y), q(e0), 3.0, col, 2.4 * (1 - e) + .2) if e < .995 else None
    ball(c, t, a, cx, cy, 760, 150, 21, AZUL, 1.7, 120.); ball(c, t, a + .06, cx, cy, 560, 110, 22, hx('ffb45a'), 1.5, 150.); dot(c, cx, cy, 90 * math.exp(-u * 9) + .1, hx('fff6ea'), 14 * math.exp(-u * 11))
    f = cv2.warpAffine(_mk['m'], f32([[k, 0, cx - _mk['c'][0] * k], [0, k, cy - _mk['c'][1] * k + 46 * down * down]]), (W, H), flags=cv2.INTER_AREA); f = (B(f, 5) * .30 + BB(f, 46) * .22)[..., None] * ss(u, .35, 1.0) * hx('aab4ff'); return s + glow(c) + f


# ---- how much the fire lights her and the roof: (colour, power)
def fire(t):
    a = .9 * np.exp(-((t - BURST1) / .05) ** 2 * (t < BURST1)) * math.exp(-max(0, t - BURST1) * 1.6) + .22 * ss(t, 1.1, 1.8) * (t < BURST1); b = (.35 * ss(t, 18.3, 19.) if t < BURST2 else 1.0 * math.exp(-(t - BURST2) * .32) * (.90 + .10 * math.sin(t * 23) * math.sin(t * 15))); return (hx('ffb45a'), float(a)) if t < 10 else (lerp(hx('ffc98a'), hx('b9c2ff'), ss(t, BURST2, BURST2 + .2)), float(b))


_w = {}
def town(t):
    """the windows: nearly all of them go out, one after the other; a few do not, and at the end those are brighter"""
    a = plate('top-wina'); b = plate('top-winb')
    if 'r' not in _w: h, w = a.shape[:2]; r = np.random.default_rng(6).random((h // 9 + 1, w // 11 + 1)).astype(f32); r[np.random.default_rng(8).random(r.shape) < .07] = 2.; _w['r'] = cv2.resize(r, (w, h), interpolation=cv2.INTER_NEAREST)[..., None]
    u = ss(t, 12.35, 13.75) if t < 17 else 1.; on = (_w['r'] > u * 1.02).astype(f32); few = 1. + 1.5 * ss(t, 15.0, 15.25); return a * on * (1 + (few - 1) * (_w['r'] > 1.5)) + b * few


def roof(t, y, p, r, z):
    k = ('roof', round(t * 30)); col, f = fire(t); s = plate('top-base') * 1.9 + plate('top-bulb') * .85 * (1. if t < 12 else .55) + town(t) * 1.15 + plate('top-flash') * col * 1.25 * f; rr = 10.5; q = s.shape[0] / (H * G.MY); return warp(G.lens(s.astype(f32), rr * q), y, p, r, z)


def behind(t, s, h, w):
    """the rocket, seen past her, out of focus"""
    c = np.zeros((H // 2, W // 2, 3), f32); o = (-h[0] * DEG - w[0] * DEG, h[1] * DEG + w[1] * DEG)
    def P(x0, x1, y0, y1): return lambda u: ((x0 + (x1 - x0) * u + o[0]) / 2, (y0 + (y1 - y0) * (1 - (1 - u) ** 1.7) + o[1]) / 2)
    if 1.02 < t < BURST1: tail(c, P(906, 1000, 1010, 120), (t - 1.02) / (BURST1 - 1.02), t, 2)
    if BURST1 <= t < 2.2: ball(c, t, BURST1, (1000 + o[0]) / 2, (120 + o[1]) / 2, 250, 110, 11, hx('ffb45a'), .92, 60.)
    if 18.30 < t < 19.1: tail(c, P(930, 1010, 1010, 60), (t - 18.30) / 1.0, t, 5)
    if t >= 22.: ball(c, t, 21.6, (190 + o[0]) / 2, (250 + o[1]) / 2, 210, 70, 31, AZUL, 2.3, 40.); ball(c, t, 22.45, (930 + o[0]) / 2, (330 + o[1]) / 2, 230, 80, 32, hx('b083ff'), 1.9, 40.); ball(c, t, 23.1, (160 + o[0]) / 2, (420 + o[1]) / 2, 200, 70, 33, hx('ffb45a'), 1.9, 40.)
    if not c.any(): return s
    c = cv2.resize(G.lens(c, 5.5), (W, H), interpolation=cv2.INTER_LINEAR); return s + c * 2.1 + .5 * BB(c, 60)


def light(t):
    col, f = fire(t); d = ss(t, 12., 12.3) * (1 - ss(t, 16.95, 17.1)); k = lambda a, b: lerp(a, b, min(1, f * .62))
    return dict(key=(k(lerp(hx('ffe3c6'), hx('b9c9ff'), d), col), lerp(.78, .60, d) + .42 * f, (lerp(-.50, .62, min(1, f * 1.4)), -.46, .74)), l=(k(hx('7f7bff'), col), 1.15 + .6 * f), r=(k(hx('ffb066'), col), lerp(1.35, .9, d) + 1.5 * f), amb=(k(hx('4650b8'), col), .34 + .12 * f), ev=1.)


def papers(st, v, t, k, h):
    C.Y0 = G.WORDS; s = lambda *a, **q: C.sticker(st, *a, **q); me = lambda foot='': label(st, 'FOLLOW MANDY', LOGO, AT, 'on fomo', col=G.NAVY, foot=foot, size=120)
    if t < T(4): return clock(v, t, .10, '11:58 PM', z=1.45)
    if t < T(10): return show(st, v, t, s('TOO LATE', 'you just missed it', 840, G.ROSE, size=108), 2.36, -2.8, h, y0=1296)
    if t < T(15): return show(st, v, t, s('ASK MANDY', 'missed WHAT?', 820, G.BLUE, right='11:59 PM', size=112), T(10), 2.4, h, y0=1300)
    if t < T(19): return v
    if t < T(24):
        if t < 10.66: a, b = s('SHOWN', 'WINS', 400, G.LIME, size=128), s('SHOWN TOO', 'LOSSES', 440, G.ROSE, size=128); v = show(st, v, t, a, 9.70, -5., h, slide=-262, y0=1290); y = C.Y0; v = show(st, v, t, b, 10.04, 4., h, slide=250, y0=1310); C.Y0 = max(y, C.Y0); return v
        return show(st, v, t, me(), 10.70, -2.2, h, y0=1296)
    if t < T(27): return clock(v, t, T(24) + .02, '3:12 AM', z=1.44)
    if t < 16.12: return v
    if t < T(34): return show(st, v, t, s('3:14 AM', 'one new call', 820, G.LIME, right='an example', size=112), 16.14, -2.2, h, y0=1356)
    if t < 17.5: return v
    if t < T(38): return show(st, v, t, me(), 17.52, 2.2, h, y0=1310)
    return show(st, v, t, me('signals are not financial advice'), 20.30, -2.0, h, y0=1318)


def picture(st, t):
    k = shot(t); h = G.hand(t, AMP, SEED[k]); w = G.whip(t, WHIP)
    if k in ('s1', 's2'):
        s = sky(st, t, h); o = (-h[0] * DEG * .5 - w[0] * DEG, h[1] * DEG * .5 + w[1] * DEG); L = np.zeros((H, W, 3), f32)
        if k == 's1': ball(L, t, BURST1, 560 + o[0], 690 + o[1], 430, 110, 11, hx('ffb45a'), .92, 260.); s = smoke(s, t, BURST1, 560 + o[0], 690 + o[1], ss(t, 2.0, 2.5)); s = s + glow(L)
        else:
            if t < BURST2: P = lambda u: (560 + 40 * (1 - u) ** 2 - 20 + o[0], lerp(1990, 690, 1 - (1 - u) ** 1.6) + o[1]); tail(L, P, (t - 18.72) / (BURST2 - 18.72), t, 7); s = s + glow(L)
            else: s = written(smoke(s, t, BURST2, 540 + o[0], 690 + o[1], .5 * ss(t, 19.6, 20.4)), t, BURST2, 540 + o[0], 690 + o[1], 800)
        v = C.film(st, s.astype(f32), t, day=False)
    else:
        z = 1.05 + .012 * math.sin(t * .5) + (.09 if k in NEAR else 0.); s = behind(t, roof(t, h[0] + w[0], h[1] + w[1], h[2], z), h, w); v = C.film(st, G.put_her(st, t, s.astype(f32), light(t), h, w, WHIP), t, day=False)
    v = G.speed(v, t, WHIP); v = papers(st, v, t, k, h); return C.words(st, v, t, CUTS)

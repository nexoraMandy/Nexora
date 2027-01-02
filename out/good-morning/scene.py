"""GOOD MORNING: what is seen at the second t. Two places of ../coffee-first/places.py (her room in the morning, the roof), seen by a phone that is never still (../mandy-vlogs/vlog.py). Run through ../mandy-series/common.py (README.md)."""
import math, os, sys, cv2, numpy as np
sys.path.insert(0, os.environ.get('VLOGS', os.path.dirname(os.path.abspath(__file__)) + '/../mandy-vlogs')); import act, vlog as G; from vlog import C, W, H, DEG, ss, lerp, hx, pop, f32, B, BB, show, clock, plate, warp, wave
T, DUR, HER = act.T, act.DUR, act.SHOTS; CUT = {k: s['a'] for k, s in HER.items()}; CUTS = sorted([*CUT.values(), DUR]); shot = lambda t: max((k for k in CUT if CUT[k] <= t + 1e-6), key=lambda k: CUT[k])
PLACE = dict(a='room', b='roof'); UP = T(8); WHIP = [(UP, 0., 27.)]; AMP = dict(room=(1.15, .80, .85, 0.), roof=(1.25, .75, 1.0, 0.)); SEED = {k: i * 7 for i, k in enumerate(HER)}; NEAR = ('a2', 'b2')
# the light of each place on her: the lamp and the window of the room; on the roof the sun is low, behind her shoulder
S_ = dict(room=dict(key=('ffe9c8', 1.10, (-.62, -.52, .62)), l=('ffd9a0', 1.25), r=('9fbcff', 1.05), amb=('b4c6ff', .44), ev=1.),
          roof=dict(key=('ffe2c8', 1.00, (-.55, -.36, .76)), l=('b9a4ff', 1.15), r=('ffb25e', 2.5), amb=('c0a0e6', .44), ev=1.))


_roof = {}
def roof(r):
    """the top rows of the plate of the roof are the edge of its sky: the row under them goes up"""
    if r not in _roof: a = plate('roof').copy(); q = int(a.shape[0] * .035); a[:q] = a[q]; _roof[r] = G.lens(a, r * a.shape[0] / (H * G.MY))
    return _roof[r]


def place(pl, y, p, r, z):
    v = lambda a: warp(a, y, p, r, z)
    if pl == 'room': s = v(plate('room-day', 8.5)) * 1.16 * hx('fffaf4') + v(plate('room-sun', 6.8)) * 1.15 + v(plate('room-sign', 8.5)) * .9; m = np.clip(v(plate('room-neon', 4.7))[..., 1:2] * 1.5, 0, 1); return s * (1 - m) + m * hx('1230ff') * 1.35
    return v(roof(10.5)) * hx('fff1e4') * 1.42 + hx('ffd2a8') * .05


def steam(v, x, y, t):
    """from the coffee"""
    yy, xx = np.mgrid[0:300, 0:240].astype(f32); u = 1 - yy / 300; g = 0.
    for i in range(3): c = 120 + (26 * np.sin(u * 5.2 - t * 2.3 + i * 2.1) + 10 * np.sin(u * 11 - t * 3.1 + i)) * u ** .8 + (i - 1) * 26; g = g + np.exp(-((xx - c) / (9 + 26 * u)) ** 2) * (.5 + .5 * np.sin(u * 7 - t * 2.9 + i * 1.7)) ** 1.2
    g = B((g * np.clip(u * 7, 0, 1) * (1 - u) ** 1.1).astype(f32), 6) * .17; x0, y0 = int(x - 120), int(y - 300); a0, b0, a1, b1 = max(0, x0), max(0, y0), min(W, x0 + 240), min(H, y0 + 300); q = g[b0 - y0:b1 - y0, a0 - x0:a1 - x0, None]; v[b0:b1, a0:a1] = v[b0:b1, a0:a1] * (1 - q) + q; return v


CHEER = 2.42
def mug(st, v, t, h):
    """she raises it to you: it comes into the picture from below, by the corner (no hand is seen), so near that it is out of focus; it goes down before the phone goes up"""
    a, z = T(3) - .10, UP - .52
    if not a <= t < UP - .24: return v
    if 'mug' not in st.st: m = cv2.cvtColor(cv2.imread(f'{G.DIR}/mug.png', cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA).astype(f32); m /= 65535. if m.max() > 300 else 255.; al = m[..., 3]; X, Y = np.where((al > .02).any(0))[0], np.where((al > .02).any(1))[0]; m = m[Y[0] - 4:Y[-1] + 5, X[0] - 4:X[-1] + 5]; m = cv2.copyMakeBorder(m, 30, 30, 30, 30, cv2.BORDER_CONSTANT); st.st['mug'] = np.dstack([m[..., :3], m[..., 3]])
    m = st.st['mug']; u = pop(t, a, 1.5, .62) * (1 - ss(t, z, z + .26)); cheer = np.exp(-((t - CHEER) / .16) ** 2); x, y = 918 - h[0] * DEG * .55 + 10 * wave(t, 91), lerp(2400, 1850, u) - 34 * cheer + h[1] * DEG * .55; r = -7 - 7 * cheer + 1.5 * wave(t, 92); w = 560; s = m.shape[0] / m.shape[1]
    q = cv2.GaussianBlur(np.dstack([m[..., :3] * m[..., 3:], m[..., 3]]), (0, 0), 3.2); q = np.dstack([q[..., :3] / np.maximum(q[..., 3:], 1e-3), q[..., 3]]); v = C.paste(v, q, x, y, w, roll=-r, shadow=.34, soft=30, drop=10); return steam(v, x - 46, y - w * s * .5 + 70, t) if u > .3 else v


def papers(st, v, t, k, h):
    C.Y0 = G.WORDS
    if t < T(3): return clock(v, t, .08, '6:58 AM', z=1.70)
    if t >= UP + .30: return show(st, v, t, C.sticker(st, 'RULE OF THE DAY', 'check the dev first', 840, G.GOLD, right='7:12 AM', size=96, foot='before anything else. not financial advice'), 5.56, -2.4, h, y0=1306 + 40 * (k in NEAR))
    return v


def picture(st, t):
    k = shot(t); pl = PLACE[k[0]]; h = G.hand(t, AMP[pl], SEED[k]); w = G.whip(t, WHIP); z = 1.05 + .012 * math.sin(t * .5) + (.10 if k in NEAR else 0.)
    s = place(pl, h[0] + w[0], h[1] + w[1], h[2], z); ev = 1 + (.7 * math.exp(-(t - UP) / .18) if t >= UP else 0.)                       # outside everything is too bright for a moment
    S = S_[pl]; s = s * ev; S = dict(S, key=(S['key'][0], S['key'][1] * ev ** .8, S['key'][2])); v = C.film(st, G.put_her(st, t, s, S, h, w, WHIP), t, day=True); v = G.speed(v, t, WHIP)
    if k == 'a2': v = mug(st, v, t, h)
    v = papers(st, v, t, k, h); return C.words(st, v, t, CUTS)

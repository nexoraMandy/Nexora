"""COFFEE FIRST: what is seen at the second t. The place is a picture wider than the film (places.py) seen by a phone that is never still; she is nearer to the phone than the place, so she moves less than it; the lens is opened here (a disc, in linear light), so the focus can go from her to the street.
Run through ../mandy-series/common.py (README.md)."""
import json, math, os, sys, cv2, numpy as np
C = sys.modules['common']; import act, places_at as PA; from common import W, H, ss, out, lerp, k01, hx, pop, f32, B, BB
from PIL import Image, ImageDraw
T = act.T; DUR = act.DUR; HER = act.SHOTS; CUT = {k: s['a'] for k, s in HER.items()} | dict(h0=0., h1=T(1), h2=T(2), h3=T(3), end=T(75)); CUTS = sorted([*CUT.values(), DUR]); shot = lambda t: max((k for k in CUT if CUT[k] <= t + 1e-6), key=lambda k: CUT[k])
FP = H / 2 / math.tan(math.radians(25)); DEG = FP * math.pi / 180                         # the phone: 50 degrees from top to bottom; pixels in a degree
HOOK = dict(h0=('a4', T(15)), h1=('b4', T(30.5)), h2=('c1', T(36)), h3=('d3', T(56)))       # the film opens with the first beat of four of its answers: the question, and her face
src = lambda t: (lambda k: (HOOK[k][0], HOOK[k][1] + t - CUT[k]) if k in HOOK else (k, t))(shot(t))
PLACE = dict(a='room', b='street', c='roof', d='night', e='files'); AM = dict(room='7:04 AM', street='1:20 PM', roof='6:52 PM', night='11:58 PM')

# common.py opens the plates of MY ROOM: of those only the studio is needed here (the MANDY FILES, at the end)
def _set(s):
    up = lambda p: cv2.resize(C.K.plate(f'{C.WK}/full/{p}.exr'), (1188, 2112), interpolation=cv2.INTER_CUBIC).clip(0, 60); s.key, s.ring = up('st-key'), up('st-ring'); s.y, s.x = np.mgrid[0:H, 0:W].astype(f32); s.tr = {}; s.spr, s.txt = {}, {}; s.words = []; [s.tr.update(json.load(open(f'{C.WK}/{f}'))) for f in os.listdir(C.WK) if f.startswith('track.')]
C.R.Set.__init__ = _set

# ---- the light of each place on her
S_ = dict(room=dict(key=('ffe9c8', 1.10, (-.62, -.52, .62)), l=('ffd9a0', 1.25), r=('9fbcff', 1.05), amb=('b4c6ff', .44), ev=1.),
          street=dict(key=('fff4e2', 1.22, (-.40, -.78, .55)), l=('ffffff', 1.05), r=('a9c8ff', 1.25), amb=('a5c0ff', .48), ev=1.),
          roof=dict(key=('ffdcc4', .96, (-.55, -.36, .76)), l=('b18cff', 1.2), r=('ffb25e', 2.6), amb=('b58ae6', .42), ev=1.),
          night=dict(key=('b4c6ff', .66, (.55, -.28, .78)), l=('4a6cff', 1.5), r=('7f9dff', 1.9), amb=('2a3fd0', .26), ev=1.),
          fire=dict(key=('ffb070', .95, (.05, .55, .80)), l=('ff7a2a', 1.9), r=('ff9a3c', 2.1), amb=('7a2a10', .30), ev=1.))
mix = C.mix


# ---- the hand
def wave(t, seed, lo=.18, hi=2.3, n=8):
    r = np.random.default_rng(seed); f = np.geomspace(lo, hi, n) * r.uniform(.9, 1.1, n); a = f ** -.9; return float((a * np.sin(2 * np.pi * f * t + r.uniform(0, 6.28, n))).sum() / np.sqrt((a * a).sum() / 2))
AMP = dict(room=(1.15, .80, .85, 0.), street=(1.9, .85, 1.25, 1.), roof=(1.25, .75, 1.0, 0.), night=(.60, .42, .55, 0.), files=(0., 0., 0., 0.))      # degrees: to the sides, up, turned; and her steps
WHIP = [(T(19), 40., 0.), (T(36), 0., 27.), (T(50), -40., 0.)]                              # from place to place the phone is thrown to the side, or up to the sky


def whip(t):
    y = p = 0.
    for c, a, b in WHIP:
        if c - .20 < t < c: u = ((t - c + .20) / .20) ** 3
        elif c <= t < c + .30: u = -(1 - (t - c) / .30) ** 3
        else: continue
        y += a * u; p += b * u
    return y, p


def hand(t, pl, seed):
    """→ yaw, pitch, roll of the phone in degrees; the whip apart"""
    a, b, c, st = AMP[pl]; y, p, r = a * wave(t, 11 + seed), b * wave(t, 23 + seed), c * wave(t, 37 + seed, .15, 1.6)
    if st: w = 2 * math.pi * .96 * t; p += .80 * abs(math.sin(w)) ** .8 - .45 + .16 * math.sin(2 * w + .8); y += .85 * math.sin(w + .5); r += .75 * math.sin(w + 1.1)
    return y, p, r
SEED = {k: i for i, k in enumerate(HER)}


def warp(img, yaw, pitch, roll, zoom=1., q=None):
    """a plate of places.py as the phone sees it"""
    h, w = img.shape[:2]; s = h / (H * PA.MY); Kp = np.array([[FP * s, 0, w / 2], [0, FP * s, h / 2], [0, 0, 1]]); Ki = np.linalg.inv(np.array([[FP * zoom, 0, W / 2], [0, FP * zoom, H / 2], [0, 0, 1]])); a, b, c = (math.radians(v) for v in (yaw, -pitch, roll))
    Ry = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]); Rx = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]]); Rz = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]]); M = Kp @ Ry @ Rx @ Rz @ Ki
    return (M if q == 'M' else cv2.warpPerspective(img, M.astype(f32), (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE))


def lens(a, r):
    """out of focus: a disc of r pixels, with the soft edge of a small lens"""
    if r < .6: return a
    n = int(math.ceil(r + 1)); y, x = np.mgrid[-n:n + 1, -n:n + 1]; k = np.clip(r + .5 - np.hypot(x, y), 0, 1); k = k * (1 + .35 * np.clip(np.hypot(x, y) / r, 0, 1) ** 4); return cv2.filter2D(a, -1, (k / k.sum()).astype(f32), borderType=cv2.BORDER_REPLICATE)


def exr(p): a = np.clip(C.K.plate(p), 0, 40); q = int(a.shape[0] * .035); a[:q] = a[q] if 'roof' in p else a[:q]; return a


class Places:
    BL = dict(room=8.5, night=9.5, roof=10.5, street=9.5)                                 # how far the place is out of focus, in pixels of the film
    def __init__(s): s.m = {}; s.raw = {}
    def plate(s, n, r):
        k = (n, round(r, 1))
        if k not in s.m: a = s.raw.setdefault(n, exr(f'{PA.DIR}/{n}.exr')); s.m[k] = lens(a, r * a.shape[0] / (H * PA.MY))
        return s.m[k]
    def street(s, t, r):
        """one picture in two is made where it is out of focus (places.py street … 2)"""
        f = int(round(t * 30)); k = ('st', f, round(r, 1))
        if k not in s.m:
            g = lambda i: exr(f'{PA.DIR}/street/{i:04d}.exr'); on = lambda i: os.path.exists(f'{PA.DIR}/street/{i:04d}.exr')
            if on(f): a = g(f)
            elif on(f - 1) and on(f + 1): p, q = g(f - 1), g(f + 1); q = q if q.shape == p.shape else cv2.resize(q, (p.shape[1], p.shape[0]), interpolation=cv2.INTER_AREA); a = (p + q) / 2
            else: n = min((int(x[:4]) for x in os.listdir(PA.DIR + '/street') if x[:4].isdigit() and x.endswith('.exr') and 'tmp' not in x), key=lambda i: abs(i - f)); a = g(n)
            [s.m.pop(x) for x in [x for x in s.m if x[0] == 'st']]; s.m[k] = lens(a, r * a.shape[0] / (H * PA.MY))
        return s.m[k]
PL = Places()


def place(st, pl, t, yaw, pitch, roll, r=None, zoom=1.):
    """→ the place in linear light"""
    r = r or PL.BL[pl]; v = lambda a: warp(a, yaw, pitch, roll, zoom)
    if pl in ('room', 'night'):
        d = pl == 'room'; s = v(PL.plate('room-day' if d else 'room-night', r)); g = v(PL.plate('room-sign', r)); m = np.clip(v(PL.plate('room-neon', max(3., r * .55)))[..., 1:2] * 1.5, 0, 1)
        if d: s = s * 1.16 * hx('fffaf4') + v(PL.plate('room-sun', r * .8)) * 1.15 + g * .9; return s * (1 - m) + m * hx('1230ff') * 1.35
        s = s * 1.25 + g * 2.5 + hx('0a1444') * .05; return s * (1 - m) + m * hx('dbe4ff') * 5.0
    if pl == 'street': return v(PL.street(t, r)) * 1.12
    s = v(PL.plate('roof', r)); return s * hx('fff4ee') * 1.02


# ---- where the focus is: 0 her, 1 the street behind her
def focus(t): return ss(t, 21.98, 22.22) * (1 - ss(t, 23.20, 23.48))
def pan(t): return 2.6 * ss(t, 21.92, 22.34) * (1 - ss(t, 23.14, 23.54))                    # and the phone turns a little to them, in degrees; she steps aside (CAM of b4, act.py)
def blind(t):
    """a phone that has just been thrown somewhere else looks for her for a moment"""
    return sum(7. * max(0., 1 - (t - c - .10) / .32) * (t >= c) * abs(math.cos((t - c) * 11)) for c, *_ in WHIP if c <= t < c + .45)


_her = C.K.her
def her_at(path, dx, dy, roll, zoom, blur, cx, cy):
    """her picture, larger than the film, where the hand puts it; a phone is near, so what is in the middle of her face is a little larger than the rest (BUL)"""
    a = _her(path); P = act.PAD; c, s = math.cos(math.radians(roll)), math.sin(math.radians(roll)); yy, xx = np.mgrid[0:H, 0:W].astype(f32); x, y = xx - cx - dx, yy - cy - dy; X = (x * c + y * s) / zoom; Y = (-x * s + y * c) / zoom; q = 1 - .060 * np.exp(-(X * X + Y * Y) / (2 * 300. ** 2)); X = X * q + cx + P; Y = Y * q + cy + P
    al = a[..., 3]; pm = np.dstack([a[..., :3] * al[..., None], al]); Y = np.minimum(Y, a.shape[0] - 2); X = np.clip(X, 1, a.shape[1] - 2); o = cv2.remap(pm, X, Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); o = lens(o, blur) if blur > .6 else o; return np.dstack([o[..., :3] / np.maximum(o[..., 3:], 1e-3), o[..., 3]]).clip(0, 1)


def steam(v, x, y, t):
    """from the coffee"""
    yy, xx = np.mgrid[0:300, 0:240].astype(f32); u = 1 - yy / 300; g = 0.
    for i in range(3): c = 120 + (26 * np.sin(u * 5.2 - t * 2.3 + i * 2.1) + 10 * np.sin(u * 11 - t * 3.1 + i)) * u ** .8 + (i - 1) * 26; g = g + np.exp(-((xx - c) / (9 + 26 * u)) ** 2) * (.5 + .5 * np.sin(u * 7 - t * 2.9 + i * 1.7)) ** 1.2
    g = B((g * np.clip(u * 7, 0, 1) * (1 - u) ** 1.1).astype(f32), 6) * .17; x0, y0 = int(x - 120), int(y - 300); a0, b0, a1, b1 = max(0, x0), max(0, y0), min(W, x0 + 240), min(H, y0 + 300); q = g[b0 - y0:b1 - y0, a0 - x0:a1 - x0, None]; v[b0:b1, a0:a1] = v[b0:b1, a0:a1] * (1 - q) + q; return v


def mug(st, v, t, h):
    """she raises it to you: it comes into the picture from below, so near that it is out of focus"""
    a, z = T(7) - .10, T(10) - .24
    if not a <= t < T(10): return v
    if 'mug' not in st.st: m = cv2.cvtColor(cv2.imread(f'{PA.DIR}/mug.png', cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA).astype(f32); m /= 65535. if m.max() > 300 else 255.; al = m[..., 3]; X, Y = np.where((al > .02).any(0))[0], np.where((al > .02).any(1))[0]; m = m[Y[0] - 4:Y[-1] + 5, X[0] - 4:X[-1] + 5]; m = cv2.copyMakeBorder(m, 30, 30, 30, 30, cv2.BORDER_CONSTANT); st.st['mug'] = np.dstack([m[..., :3], m[..., 3]])
    m = st.st['mug']; u = pop(t, a, 1.5, .62) * (1 - ss(t, z, z + .24)); cheer = np.exp(-((t - 4.98) / .16) ** 2); x, y = 918 - h[0] * DEG * .55 + 10 * wave(t, 91), lerp(2400, 1778, u) - 34 * cheer + h[1] * DEG * .55; r = -7 - 7 * cheer + 1.5 * wave(t, 92); w = 560; s = m.shape[0] / m.shape[1]; q = cv2.GaussianBlur(np.dstack([m[..., :3] * m[..., 3:], m[..., 3]]), (0, 0), 3.2); q = np.dstack([q[..., :3] / np.maximum(q[..., 3:], 1e-3), q[..., 3]]); v = C.paste(v, q, x, y, w, roll=-r, shadow=.34, soft=30, drop=10); return steam(v, x - 46, y - w * s * .5 + 70, t) if u > .3 else v


# ---- the questions: (from, to, head, what they ask, colours, turned)
BLUE, ROSE, LIME, NAVY, GOLD = ('1230ff', '4f86ff'), ('ff2f7d', 'ff8a5c'), ('0b8f5a', '39d98a'), ('0e1a5e', '1230ff'), ('ff8a1f', 'ffc24a')
ASK = [('a3', 'a3', 'who are you, btw?', BLUE, -3.), ('a4', 'a4', 'is it free?', LIME, 2.6), ('b1', 'b3', 'can I trust the numbers?', BLUE, -2.4), ('b4', 'b4', 'but look at that VOLUME', ROSE, 2.6), ('c1', 'c2', 'just tell me what to buy', GOLD, -2.6), ('c3', 'c4', 'has a wallet ever fooled you?', ROSE, 2.4), ('d3', 'd4', 'and\u00a0YOUR\u00a0dev? sold yet?', NAVY, -2.6)]
NEAR = ('a2', 'b2', 'c2', 'c4', 'd2', 'd4'); FIRE = (42.62, 43.56); WORDS = C.Y0


def burn(s, t, a, z):
    """paper that burns from its lower corner: an edge of embers, and nothing behind it"""
    u = (t - a) / (z - a)
    if u <= 0: return s
    h, w = s.shape[:2]; r = np.random.default_rng(8); n = sum(k * cv2.resize(B(r.normal(0, 1, (h // q + 3, w // q + 3)).astype(f32), 1.1), (w, h), interpolation=cv2.INTER_CUBIC) for q, k in ((34, .20), (12, .10), (5, .045))); y, x = np.mgrid[0:h, 0:w].astype(f32); d = np.hypot((x - w * .62) / w, (y - h * 1.02) / h * .62) + n * .55 - u * 1.25; o = s.copy(); keep = np.clip(d / .012 + 1, 0, 1); char = np.clip(1 - d / .11, 0, 1)[..., None] ** 1.5; o[..., :3] = o[..., :3] * (1 - char * .92) + f32([.16, .07, .03]) * char * .92; e = np.clip(1 - np.abs(d - .010) / .022, 0, 1)[..., None]; o[..., :3] = o[..., :3] * (1 - e) + f32([1., .62, .20]) * e; o[..., 3] *= keep; return np.clip(o, 0, 1)


def paper(st, v, t, ts, k, h, hook):
    C.Y0 = WORDS
    for a, b, say, col, r in ASK:
        if not (HER[a]['a'] <= ts < HER[b]['b'] - 1e-6) or (hook and a != k): continue
        pl = PLACE[k[0]]; u0 = HER[a]['a']; s = C.sticker(st, 'ASK MANDY', say, 800 if len(say) < 18 else 860, col, right=AM[pl], size=92, foot=dict(a4='premium opens with 250,000 $NEXORA in your wallet', c4='case 013, in the MANDY FILES').get(k, '') if not hook else ''); hold = ts - u0; u = pop(t, CUT[shot(t)] - .05 if hook else u0 - .05, 2.6, .52); near = k in NEAR
        y = 1266 + (s.shape[0] - 330) * .42 + 58 * near; C.Y0 = max(WORDS, int(y + s.shape[0] / 2 + 42)) if not hook and k != 'b4' else WORDS           # the words of her mouth are always under the paper, never on it
        x = W / 2 + 4 * math.sin(hold * 1.1) - h[0] * DEG * .10; y = y - 42 * (1 - min(u, 1.)) + 3 * math.sin(hold * 1.7) + h[1] * DEG * .10
        if k == 'b4': y += 900 * ss(ts, 21.84, 22.02)
        if k == 'd4': s = burn(s, ts, *FIRE)
        if k == 'd4' and ts >= FIRE[1]: continue
        v = C.paste(v, s, x, y, s.shape[1] * (.82 + .18 * u), roll=r * u + .5 * math.sin(hold * .9), shadow=.36)
    if k == 'd5' and not hook:                                                                 # what the chain says
        s = C.sticker(st, 'THE DEV OF $NEXORA', '1 transfer out. Ever.', 880, NAVY, right='ON-CHAIN', size=92, foot='41,546,707 burned on Dec 22 (tx 0xa30c…6ccb). The wallet holds 252,350 today. Read on Jan 1, 2027.'); u = pop(t, T(65.5) - .05, 2.6, .52); hold = t - T(65.5); v = C.paste(v, s, W / 2 - h[0] * DEG * .1, 1282 - 42 * (1 - min(u, 1.)) + 3 * math.sin(hold * 1.7), s.shape[1] * (.82 + .18 * u), roll=2.2 * u + .4 * math.sin(hold), shadow=.36)
    return v


def tags(st, v, t, M, edge):
    """volume is not people: the same coat, the same hat, the same wallet"""
    if not 22.06 < t < 23.44: return v
    near = [i for i in sorted(range(len(PA.MEN)), key=lambda i: PA.MEN[i][1]) if PA.MEN[i][1] < 9 and PA.MEN[i][0] > 0]                     # the near ones on her free side, one after the other; the nearest is painted last
    for j, i in reversed(list(enumerate(near))):
        x, d = PA.MEN[i]; a = 22.26 + .11 * j; u = pop(t, a, 3.4, .55) * (1 - ss(t, 23.26, 23.40))
        if u <= .02: continue
        z = d + .85; p = np.linalg.inv(M) @ np.array([PA.px(x / z, st.sh), PA.py(-(1.95 - 1.56) / z, st.sh), 1.]); X, Y = p[0] / p[2], p[1] / p[2]; k = ('tag',)
        if k not in st.st: im = Image.new('RGBA', (400, 92)); dr = ImageDraw.Draw(im); dr.rounded_rectangle([0, 0, 399, 74], 37, fill=(255, 255, 255, 250)); dr.polygon([(184, 73), (216, 73), (200, 91)], fill=(255, 255, 255, 250)); dr.text((200, 38), 'same wallet', font=C.font('bc600', 58), fill=(229, 16, 42, 255), anchor='mm'); st.st[k] = np.asarray(im).astype(f32) / 255
        w = float(np.clip(1620 / z, 150, 320)) * u
        if edge < X < W + 60: v = C.paste(v, st.st[k], X, Y - 46 * u, w, al=min(1., u * 1.5), shadow=.28, soft=9, drop=6)
    return v


def clock(st, v, t):
    """what time it is, when there is no question on the screen to say it"""
    for a, pl, y in ((T(4), 'room', 1318), (T(50), 'night', 1318)):
        u = t - a
        if not 0 <= u < 1.66: continue
        al = ss(t, a + .06, a + .30) * (1 - ss(t, a + 1.44, a + 1.66)); F = C.font('bc600', 168); im = Image.new('L', (W, 250)); ImageDraw.Draw(im).text((W / 2, 125), AM[pl], font=F, fill=255, anchor='mm'); m = np.asarray(im).astype(f32) / 255 * al; y0 = int(y - 125 + 18 * (1 - out(t, a, a + .4))); sh = BB(m, 16)[..., None]; r = v[y0:y0 + 250]; r = r * (1 - .42 * np.clip(sh * 1.5, 0, 1)); v = v.copy(); v[y0:y0 + 250] = r * (1 - m[..., None]) + m[..., None]
    return v


def picture(st, t):
    k, ts = src(t); hook = shot(t) in HOOK
    if shot(t) == 'end': return C.card([(T(75), 'then the files.', 940, (242, 244, 250), 96)], t)
    pl = PLACE[k[0]]; n = int(round(ts * C.FPS)); q = st.tr[str(n)]; cx, cy = q['face']; h = hand(ts, pl, 0 if hook else SEED[k] * 7); wy, wp = (0., 0.) if hook else whip(t); fo, pn = (focus(ts), pan(ts)) if k == 'b4' and not hook else (0., 0.); path = f'{C.WK}/f/{n:04d}.png'
    gone = 0.
    if pl == 'files':
        on = ss(t, T(69) + .10, T(69) + .20) * (1 - .55 * (t < T(69) + .29) * (t > T(69) + .23)); o = (T(75) - .17 <= t); gone = 1. if o else 0.; s = C.files(st, t, 1.24 + .05 * (t - 46) / 4) * max(on, .012); S = dict(C.FILES, key=(C.FILES['key'][0], C.FILES['key'][1] * max(on, .02), C.FILES['key'][2]), l=(C.FILES['l'][0], 1.5 * max(on, .25)), r=(C.FILES['r'][0], .8 * max(on, .1))); C.K.her = lambda p: her_at(p, 0, 0, 0, 1., 0, cx, cy)
    else:
        z = 1.05 + .012 * math.sin(t * .5) + (.10 if k in NEAR else 0.); s = place(st, pl, ts, h[0] + wy + pn, h[1] + wp, h[2], lerp(PL.BL[pl], .5, fo), z); S = S_[pl]; ev = 1.
        if pl == 'street':                                                                     # the sun comes and goes through the trees; and outside everything is too bright for a moment
            g = .5 + .5 * math.tanh(2.2 * wave(ts, 71, .25, 1.4, 5)); S = dict(S, key=(S['key'][0], S['key'][1] * lerp(.84, 1.06, g), S['key'][2])); ev = 1 + (1.1 * math.exp(-(t - T(19)) / .16) if not hook and t >= T(19) else 0)
        if pl == 'roof' and not hook: ev = 1 + .7 * math.exp(-(t - T(36)) / .18)
        if pl == 'night' and not hook: ev = 1 - .55 * math.exp(-(t - T(50)) / .20)
        if k == 'd4' and not hook: fl = ss(ts, FIRE[0] - .02, FIRE[0] + .16) * (1 - ss(ts, FIRE[1] - .25, FIRE[1] + .05)) * (.82 + .18 * math.sin(ts * 31) * math.sin(ts * 19.3)); S = mix(S, S_['fire'], .85 * fl); s = s * (1 + .10 * fl) + hx('ff7a2a') * .05 * fl
        s = s * ev; S = dict(S, key=(S['key'][0], S['key'][1] * ev ** .8, S['key'][2])); b = blind(t) if not hook else 0.
        hx_, hy_ = -h[0] * DEG * .30 - wy * DEG * .9, h[1] * DEG * .30 + wp * DEG * .9; C.K.her = lambda p: her_at(p, hx_, hy_, h[2] * .45, 1 + .006 * wave(ts, 51), b + 15 * fo, cx, cy)
    v = C.her(st, ts, s, S, gold=pl == 'files'); v = C.film(st, v, t, day=pl in ('room', 'street'))
    if pl == 'files': v = C.weave(v, t) * (1 - gone)
    if pl == 'street' and fo > .02: st.sh = exr_shape(ts); v = tags(st, v, ts, warp(np.zeros((*st.sh, 1), f32), h[0] + pn, h[1], h[2], z, 'M'), cx + hx_ + 345)
    if (wy or wp) and not hook:                                                                # the speed of it
        (y1, p1), (y0, p0) = whip(t + .008), whip(t - .008); L = int(min(560, math.hypot(y1 - y0, p1 - p0) * DEG * .9)); near_cut = any(abs(t - c) < .02 for c, *_ in WHIP)
        if L > 3 or near_cut: L = max(L, 380 if near_cut else 3) | 1; v = cv2.blur(v, (L, 1) if abs(y1 - y0) >= abs(p1 - p0) else (1, L), borderType=cv2.BORDER_REPLICATE)
    if k == 'a2': v = mug(st, v, t, h)
    v = paper(st, v, t, ts, k, h, hook); v = clock(st, v, t)
    return v if hook else C.words(st, v, t, CUTS, gold=[(T(69), T(75))])


def exr_shape(t):
    f = int(round(t * 30)); n = f if os.path.exists(f'{PA.DIR}/street/{f:04d}.exr') else min((int(x[:4]) for x in os.listdir(PA.DIR + '/street') if x[:4].isdigit() and 'tmp' not in x), key=lambda i: abs(i - f)); return PL.street(t, .5).shape[:2]

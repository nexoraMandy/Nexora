"""MY ROOM, picture by picture: the lamps of the set turned up and down, the wave of colour, the names behind her, the bubbles, her (film.py), the light of the moment on her, the film look, the words.
   python stage.py WORK still OUT.jpg t t …          python stage.py WORK part i n
WORK: full/*.exr (room.py), f/0000.png (../mandy-presents/film.py), track.*.json, img: sprites (bubbles.py), fonts bc400/bc600/bc700/lime.ttf.   Everything is worked out from the second t, so the parts can be drawn at the same time."""
import json, os, sys, cv2, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/../mandy-set'); import look as K
from PIL import Image, ImageDraw, ImageFont, ImageFilter
cv2.setNumThreads(1); W, H = 1080, 1920; K.H = H; FPS, N = 60, 1200; f32 = np.float32; B, BB, lum = K.B, K.BB, K.lum
_hx = K.hx; hx = K.hx = lambda h: h if isinstance(h, np.ndarray) else _hx(h)
WK = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else '.'
k01 = lambda t, a, b: float(np.clip((t - a) / (b - a), 0, 1)); ss = lambda t, a, b: (lambda u: u * u * (3 - 2 * u))(k01(t, a, b)); out = lambda t, a, b: 1 - (1 - k01(t, a, b)) ** 4; lerp = lambda a, b, u: a + (b - a) * u
def pop(t, a, f=2.3, z=.42): u = t - a; w = 2 * np.pi * f; return 0. if u <= 0 else float(1 - np.exp(-z * w * u) * (np.cos(w * np.sqrt(1 - z * z) * u) + z / np.sqrt(1 - z * z) * np.sin(w * np.sqrt(1 - z * z) * u)))
font = lambda n, s: ImageFont.truetype(f'{WK}/fonts/{n}.ttf', s)
CUT = dict(ra=0., rb=2., rc=6.5, rd=12.5, re=14.5, rf=17.); OFF, RING = 8.0, 9.0                       # the lamps of the room go off; the ring is drawn
shot = lambda t: max((k for k in CUT if CUT[k] <= t + 1e-6), key=lambda k: CUT[k])

# ---- the light that falls on her.  key (colour, power, from where), edges, air
S_ = dict(day=dict(key=('fffdf8', 1.10, (-.55, -.55, .72)), l=('dfe8ff', .95), r=('8fb0ff', 1.15), amb=('b9c8ff', .42), ev=1.12),
          night=dict(key=('5a78ff', .10, (.0, -.75, .55)), l=('3f63ff', 1.10), r=('3f63ff', 1.10), amb=('1c2fb0', .10), ev=1.),
          sign=dict(key=('a9bcff', .46, (.0, -.72, .62)), l=('4a6cff', 1.5), r=('4a6cff', 1.5), amb=('2338c8', .22), ev=1.),            # only the sign is on, and it is enough to see her wink
          ink=dict(key=('fff4ff', 1.02, (-.55, -.5, .7)), l=('b98cff', 1.4), r=('e3b8ff', 1.6), amb=('8a5bff', .34), ev=1.), base=dict(key=('f6faff', 1.04, (-.55, -.5, .7)), l=('8fc4ff', 1.4), r=('bfe4ff', 1.6), amb=('3f86ff', .32), ev=1.),
          robinhood=dict(key=('fbfff8', 1.02, (-.55, -.5, .7)), l=('5fe8ac', 1.3), r=('c6ffe0', 1.4), amb=('1fb87a', .26), ev=1.),
          red=dict(key=('ffd9d2', .86, (-.6, -.5, .6)), l=('ff3a2e', 1.8), r=('ff6a55', 1.7), amb=('d01020', .34), ev=1.), files=dict(key=('ffc88c', .86, (-.70, -.50, .50)), l=('ffb45a', 1.5), r=('ff9a3c', .8), amb=('2a1a10', .20), ev=1.))
def mix(a, b, u):
    A, C = S_[a] if isinstance(a, str) else a, S_[b] if isinstance(b, str) else b; q = lambda p, r: lerp(hx(p), hx(r), u)
    return dict(ev=lerp(A['ev'], C['ev'], u), key=(q(A['key'][0], C['key'][0]), lerp(A['key'][1], C['key'][1], u), tuple(lerp(np.array(A['key'][2]), np.array(C['key'][2]), u))), **{e: (q(A[e][0], C[e][0]), lerp(A[e][1], C[e][1], u)) for e in ('l', 'r', 'amb')})

# ---- the studio: (second the colour starts to spread, wall, ring, light on her, the name on the wall, its tokens)
WAVE = [(9.0, ('0c1c86', .55), ('9db4ff', 1.15), 'night', None), (9.5, ('6a2bff', .95), ('d9b8ff', 1.), 'ink', 'INK'), (10.5, ('0b52ff', 1.05), ('a8dcff', 1.), 'base', 'BASE'), (11.5, ('008a55', 1.05), ('b9ffd9', 1.), 'robinhood', 'ROBINHOOD'), (12.5, ('c4001b', .95), ('ffa196', .42), 'red', 'RED FLAG'), (14.5, ('1c1007', .42), ('ffc184', .34), 'files', 'MANDY FILES')]
END = [w[0] for w in WAVE[1:]] + [17.]; RC = (540., 800.); RR = 397.                                      # the ring on the picture
TOK = {'INK': ['ARC', 'MNTA', 'EQUI'], 'BASE': ['KELD', 'HYDRA', 'glassb'], 'ROBINHOOD': ['PRISM', 'STAX', 'OMEGA']}
PLACE = [(142, 690, 226, 0), (948, 590, 186, .05), (938, 1064, 256, .10)]


class Set:
    def __init__(s):
        up = lambda p: cv2.resize(K.plate(f'{WK}/full/{p}.exr'), (1188, 2112), interpolation=cv2.INTER_CUBIC).clip(0, 60)
        s.day, s.dayb, s.sign, s.key, s.ring = [up(p) for p in ('room-day', 'room-dayb', 'room-sign', 'st-key', 'st-ring')]; s.neon, s.neonb = [np.clip(up(p)[..., 1], 0, 1) for p in ('room-neon', 'room-neonb')]
        s.y, s.x = np.mgrid[0:H, 0:W].astype(f32); s.tr = {}
        for f in os.listdir(WK):
            if f.startswith('track.'): s.tr.update(json.load(open(f'{WK}/{f}')))
        s.words = json.load(open(D + '/words.json')); s.spr = {}; s.txt = {}
    def view(s, a, dx, dy, z):
        """a plate, as the camera of this moment sees it"""
        M = f32([[1 / z, 0, (1188 - W / z) / 2 + dx], [0, 1 / z, (2112 - H / z) / 2 + dy]]); return cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    def sprite(s, n):
        if n not in s.spr: a = cv2.cvtColor(cv2.imread(f'{WK}/img/{n}.png', cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA); a = a.astype(f32) / np.iinfo(a.dtype).max; s.spr[n] = np.dstack([K.lin(a[..., :3]) * a[..., 3:], a[..., 3]])
        return s.spr[n]


def lay(c, sp, x, y, w, h=None, yaw=0., roll=0., soft=0., gain=1., al=1.):
    """a picture (premultiplied, linear) put on c with its middle at x, y: turned on its own axis like a card, out of focus if it is far"""
    if w < 3 or al <= 0: return c
    sh, sw = sp.shape[:2]; h = h or w * sh / sw; ca, sa = np.cos(np.radians(yaw)), np.sin(np.radians(yaw)); cr, sr = np.cos(np.radians(roll)), np.sin(np.radians(roll)); P = []
    for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)): X, Y, Z = u * w / 2 * ca, v * h / 2, u * w / 2 * sa; p = 1 / (1 + Z / 1500); X, Y = X * p, Y * p; P.append((x + X * cr - Y * sr, y + X * sr + Y * cr))
    if abs(ca) < .03: return c
    q = max(1, int(sw / max(w, 1) / 1.6)); sp = cv2.resize(sp, (sw // q, sh // q), interpolation=cv2.INTER_AREA) if q > 1 else sp; sh, sw = sp.shape[:2]; S = f32([(0, 0), (sw, 0), (sw, sh), (0, sh)]); P = f32(P); x0, y0 = np.floor(P.min(0) - soft * 3 - 2).astype(int); x1, y1 = np.ceil(P.max(0) + soft * 3 + 2).astype(int); a0, b0, a1, b1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if a1 <= a0 or b1 <= b0: return c
    t = cv2.warpPerspective(sp, cv2.getPerspectiveTransform(S, f32(P - [x0, y0])), (int(x1 - x0), int(y1 - y0)), flags=cv2.INTER_LINEAR); t = B(t, soft) if soft > .3 else t; t = t[b0 - y0:b1 - y0, a0 - x0:a1 - x0] * al; c[b0:b1, a0:a1] = c[b0:b1, a0:a1] * (1 - t[..., 3:]) + t[..., :3] * gain; return c


def name(st, s, word, t, a, z, gain):
    """the name on the wall: the letters come up one after another, each from behind its own line, and it leaves at once"""
    fn, size, gap, y = ('lime', 150, 5, 222) if word == 'MANDY FILES' else ('bc700', 286, 8 if len(word) > 4 else 24, 190)
    size, y = getattr(st, 'nm', None) or (size, y)                                      # a film may ask for another size and height
    if word not in st.txt:
        F = font(fn, size); size = int(size * min(1, 900 / (sum(F.getlength(c) + gap for c in word) - gap))); F = font(fn, size); w = sum(F.getlength(c) + gap for c in word) - gap; x = (W - w) / 2; L = []
        for c in word: q = int(F.getlength(c)) + 60; im = Image.new('L', (q, size + 120)); ImageDraw.Draw(im).text((30, 60), c, font=F, fill=255); L.append((x - 30, np.asarray(im).astype(f32) / 255)); x += F.getlength(c) + gap
        st.txt[word] = (L, size)
    L, size = st.txt[word]; dl = min(.035, .17 / len(L)); o = np.zeros((H, W), f32); gone = 1 - k01(t, z - .10, z)
    for i, (x, g) in enumerate(L):
        u = out(t, a + dl * i, a + dl * i + .40)
        if u <= 0: continue
        d = (1 - u) * size * .95; y0 = y - size / 2 - 60; M = f32([[1, 0, -x], [0, 1, -(y0 + d)]]); g = cv2.warpAffine(g, f32([[1, 0, x], [0, 1, y0 + d]]), (W, H), flags=cv2.INTER_LINEAR); g[int(y0 + 60 + size * 1.08):] = 0; o = np.maximum(o, g * min(1, u * 1.6))
    o = B(o, 1.3) * gone; g = (.55 * BB(o, 24) + .35 * BB(o, 70)); return s * (1 - o[..., None]) + o[..., None] * gain + g[..., None] * gain * .16


def scene(st, t, k):
    """what is behind her → linear picture, the light on her"""
    q = st.tr.get(str(int(round(t * FPS)))) or {'face': [540, 740], 's': .5}; sc = 1 / q['s']; dx = -106 + 4 * np.sin(t * .7) if k == 'rb' else (q['face'][0] - 540) * -.05 + 5 * np.sin(t * .7)
    if k in ('ra', 'rb', 'rf') or t < OFF + .16:
        z = dict(ra=lerp(1.0, 1.035, ss(t, 0, 2)), rb=lerp(1.0, 1.03, k01(t, 2, 6.5)), rc=1.035 + .10 * ss(t, 6.5, 8.2), rf=lerp(1.035, 1.0, k01(t, 17, 20)))[k]
        day, sg = 1., 1.
        if k == 'ra': day = .035 + .965 * ss(t, .16, .62); sg = lerp(1.9, 1., day)
        if k == 'rc': day = 1 - ss(t, OFF - .02, OFF + .07); sg = 1 - ss(t, OFF + .02, OFF + .12)
        if k == 'rf': off = ss(t, 18.98, 19.10); day = 1 - .972 * off; sg = 1 + .9 * off * (1 - .35 * np.exp(-max(0, t - 19.) * 9) * (np.sin(t * 95) > .2))
        near = 1.13 + .02 * (k == 'rb'); z *= near; up_ = -(960 - 250) * (1 - 1 / z)                                     # nearer to her, so the room is nearer too, and softer; the sign stays over her head
        b = k == 'rb'; s = st.view(st.dayb if b else st.day, dx, up_, z); s = s * hx('ffffff') * day if day > .5 else s * lerp(hx('6f8bff'), hx('ffffff'), day) * day; g = st.view(st.sign, dx, up_, z) if not b else 0; s = s + g * sg * 1.5 if not b else s
        s = np.where((st.y / H > .22)[..., None], B(s, 5.), B(s, 1.)); m = st.view(st.neonb if b else st.neon, dx, up_, z)[..., None]; m = np.clip(m * 1.5, 0, 1); dk = 1 - np.clip((day - .1) / .7, 0, 1); s = s * (1 - m) + m * (hx('1230ff') * 1.25 * (1 - dk) + hx('dbe4ff') * 5.2 * dk) * min(sg, 1.6)
        low = 'sign' if k == 'rf' else 'night' if k == 'rc' else mix('night', 'sign', .45); return s, mix(low, 'day', float(np.clip((day - .03) * 1.04, 0, 1)))
    if t < RING: return st.view(st.key, dx, 0, 1.12) * hx('0a1444') * .22, mix('night', 'night', 0)
    z = {'rc': 1.0 + .16 * (1 - ss(t, 8.96, 9.75)) + .012 * (t - 10), 'rd': .985 + .015 * (t - 12.5), 're': .99 + .014 * (t - 14.5)}[k]; key, rg = st.view(st.key, dx, 0, z), st.view(st.ring, dx, 0, z)
    cx, cy = 540 - dx * z, H / 2 + (RC[1] - H / 2) * z; dd = np.hypot(st.x - cx, (st.y - cy)); i = max(j for j, w in enumerate(WAVE) if w[0] <= t + 1e-6); wv = WAVE[i]; cut = wv[4] in ('RED FLAG', 'MANDY FILES') or i == 0; u = 1. if cut else ss(t, wv[0] - .02, wv[0] + .52)
    front = np.clip((u * 1750 - dd) / 260 + .5, 0, 1) if not cut else np.ones_like(dd); front = (front * front * (3 - 2 * front))[..., None]; P = WAVE[max(i - 1, 0)]; wc = lambda w: hx(w[1][0]) * w[1][1]; rc = lambda w: hx(w[2][0]) * w[2][1]; ru = 1. if cut else ss(t, wv[0] - .06, wv[0] + .10)
    wall = wc(P) * (1 - front) + wc(wv) * front if not cut else wc(wv); ringc = lerp(rc(P), rc(wv), ru) if not cut else rc(wv); draw = 1.
    if t < 9.62:                                                                     # the ring is drawn from the top, on both sides
        d = out(t, RING - .02, RING + .42); th = np.abs(np.arctan2(st.x - cx, -(st.y - cy))) / np.pi; on = np.clip((d * 1.06 - th) / .035, 0, 1); near = np.clip(1 - np.abs(dd - RR * z) / 46, 0, 1); near = np.clip(near * 1.6, 0, 1); draw = (on * near + d * (1 - near))[..., None]
    s = key * wall + rg * ringc * draw; L = wv[3]
    if wv[4] == 'MANDY FILES':                                                       # a lamp in the street, through the blinds
        a = np.radians(-9); v = (st.y * np.cos(a) + st.x * np.sin(a)); st_ = np.clip(np.sin(v / 34 + 1.1 + .10 * np.sin(t * .8)) * 2.4 + .3, 0, 1); el = np.clip(1.25 - np.hypot((st.x - 560) / 640, (st.y - 660) / 720), 0, 1); s = s + key * (hx('ffa84e') * .30) * (B(st_, 5) * el * el * out(t, 14.5, 15.1))[..., None]
    if wv[4]: s = name(st, s, wv[4], t, wv[0] + (.02 if cut else .06), END[i], {'RED FLAG': hx('ffe9e4') * 2.0, 'MANDY FILES': hx('ffc878') * 1.5}.get(wv[4], hx('ffffff') * 1.9))
    if wv[4] in TOK:
        a, e = wv[0], END[i]
        for j, (n, (x, y, w, dl)) in enumerate(zip(TOK[wv[4]], PLACE)):
            x, y = (x, y) if i % 2 else (W - x, y); g = pop(t, a + .06 + dl) * (1 - ss(t, e - .16, e - .02)); o = 1 - (1 - min(1, g)) * .8; fl = t * 1.3 + j * 2
            s = lay(s, st.sprite(n), lerp(540, x, o) + 8 * np.sin(fl), lerp(760, y, o) + 11 * np.cos(fl * .8), w * g, yaw=16 * np.sin(fl * .7) + 60 * (1 - min(1, g)), roll=4 * np.sin(fl * .5), soft=[1.6, 3.4, .8][j], gain=1.05)
    if i == 0: return s, mix('night', 'night', 0) if t < 9.05 else mix('night', dict(S_['base'], key=('dfe8ff', .55, (-.5, -.5, .7))), ss(t, 9.0, 9.4))
    pl = P[3] if i > 1 else dict(S_['base'], key=('dfe8ff', .55, (-.5, -.5, .7))); return s, mix(pl, L, 1. if cut else ss(t, wv[0] - .02, wv[0] + .30))


def front(st, c, t, k):
    """what floats over her hand: a project, a wallet, both"""
    if k != 'rb': return c
    px, py = 196, 990; bob = 7 * np.sin(t * 2.2); both = ss(t, 4.16, 4.60); g1, g2 = pop(t, 2.46), pop(t, 3.46); flip = ss(t, 3.34, 3.62)
    bx, by, bw = lerp(px + 62, px - 6, both), lerp(py - 205, py - 128, both), lerp(300, 214, both); wx, wy, ww = lerp(px + 70, px + 116, both), lerp(py - 190, py - 292, both), lerp(372, 330, both)
    a = lambda y: 90 * y
    if t > 3.48: c = lay(c, st.sprite('card'), wx, wy + bob * .8, ww * min(1, max(g2, 0) * .3 + .7), yaw=a(1 - out(t, 3.48, 3.92)) * -1 + 7 * np.sin(t * 1.4) * (t > 3.9), roll=-4 + 2 * np.sin(t * 1.1), soft=1.1 * both, gain=1.)
    if t < 3.48: c = lay(c, st.sprite('ROUTER'), bx, by + bob, bw * g1, yaw=a(ss(t, 3.30, 3.48)), roll=0, gain=1.05)
    elif t > 4.16: c = lay(c, st.sprite('ROUTER'), bx, by + bob, bw * pop(t, 4.18), yaw=8 * np.sin(t * 1.7), gain=1.05)
    return c


def caption(st, v, t):
    A = [max([p[0][1] - .12] + [c for c in CUT.values() if c <= p[0][1]]) for p in st.words] + [99.]; i = next((i for i, p in enumerate(st.words) if A[i] <= t < min(p[-1][2] + .34, A[i + 1])), None)     # a line leaves when the next one comes, and none crosses a cut
    if i is None: return v
    P = st.words[i]; a, z = A[i], min(P[-1][2] + .34, A[i + 1]); al = min(ss(t, a, a + .10), 1 - ss(t, z - .12, z)); F = font('bc600', 66); sp = F.getlength(' '); w = sum(F.getlength(x[0]) for x in P) + sp * (len(P) - 1); hi = shot(t) in ('rd', 're') or OFF + .1 < t < 9.4
    im = Image.new('RGBA', (int(w) + 96, 112)); d = ImageDraw.Draw(im); d.rounded_rectangle([0, 0, im.width - 1, 111], 56, fill=(255, 255, 255, 242)); x = 48
    for wd, p, q in P: u = ss(t, p - .03, p + .10); c = tuple(int(lerp(m, n, u)) for m, n in zip((172, 182, 214), (22, 38, 190))); d.text((x, 57), wd, font=F, fill=c + (255,), anchor='lm'); x += F.getlength(wd) + sp
    im = np.asarray(im).astype(f32) / 255; h_, w_ = im.shape[:2]; y0 = 1590 + int(16 * (1 - out(t, a, a + .25))); x0 = (W - w_) // 2; sh = np.zeros((h_ + 90, w_ + 90), f32); sh[45:45 + h_, 45:45 + w_] = im[..., 3]; sh = BB(sh, 17) * .30 * al; X0, Y0 = x0 - 45, y0 - 32
    v = v.copy(); a0, a1 = max(0, X0), min(W, X0 + w_ + 90); v[Y0:Y0 + h_ + 90, a0:a1] *= 1 - sh[:, a0 - X0:a1 - X0, None]; m = im[..., 3:] * al; v[y0:y0 + h_, x0:x0 + w_] = v[y0:y0 + h_, x0:x0 + w_] * (1 - m) + im[..., :3] * m; return v


def picture(st, t):
    k = shot(t); n = int(round(t * FPS)); her = K.her(f'{WK}/f/{n:04d}.png'); s, S = scene(st, t, k); a, c = her[..., 3], her[..., :3]; sk = K.skin(c) * a; r = np.random.default_rng(5); pore = B(r.normal(0, 1, (H, W)).astype(f32), 1.1) * 2.6
    p = K.light(c, a, S, 1., None); p *= (1 + .035 * pore * sk)[..., None]; p *= (1 + np.stack([sk * .05, sk * -.012, sk * .02], -1))
    if k == 're': an = np.radians(-9); y = K.H; v = st.y * np.cos(an) + st.x * np.sin(an); bl = B(np.clip(np.sin(v / 34 + 2.3 + .10 * np.sin(t * .8)) * 2.4 + .3, 0, 1).astype(f32), 6); p *= (.62 + .58 * bl)[..., None]
    q = st.tr[str(n)]; y0, y1 = q['face'][1] + 440 * q['s'], q['face'][1] + 1350 * q['s']; g = np.clip((st.y - y0) / (y1 - y0), 0, 1); g = g * g * (3 - 2 * g); p *= (1 - (.60 if k in ('ra', 'rb', 'rf') or t < OFF else .74) * g)[..., None]                # the light is for the face
    s = s * S['ev']; al = np.clip((B(a, .8) - .12) / .80, 0, 1)[..., None]; wrap = BB(np.minimum(s, 3) * (1 - a[..., None]), 26); o = p * al + s * (1 - al); o += wrap * al * np.clip(1 - B(a, 9), 0, 1)[..., None] * (1.5 if k in ('rc', 'rd', 're') and t > OFF else .85); o *= (1 - .20 * BB(a, 60) * (1 - al[..., 0]))[..., None]; o = front(st, o, t, k)
    hi = np.maximum(o - .75, 0); hi = hi / (1 + hi * .12); L = lum(o); o = o + .20 * B(hi, 7) + .16 * BB(hi, 26) + .10 * BB(hi, 80); hl = np.maximum(L - .62, 0) * (1 if k in ('rc', 'rd', 're') and t > OFF else .25); o += (B(hl, 10) + .5 * BB(hl, 26))[..., None] * hx('ff4a20') * .42 * (0 if k in ('ra', 'rb', 'rf') else .6); v = K.srgb(K.curve(o * 1.12, 1.16))
    d = np.hypot((st.x - W / 2) / (W * .80), (st.y - H * .44) / (H * .66)); room = k in ('ra', 'rb', 'rf') or t < OFF; v *= (1 - (.12 if room else .34) * np.clip(d - .55, 0, 1) ** 1.5)[..., None]; L = lum(v)[..., None]; v = v + (1 - L) ** 3 * f32([.002, .005, .030]) * (0 if k == 're' else 1) + L ** 2 * f32([.012, .004, -.012]) * (0 if room else 1)
    v += K.grain((H, W), n) * (.015 if room else .017) * (.45 + 1.1 * np.sqrt(np.clip(L * (1 - L), 0, 1))); v = v + .35 * (v - B(v, 1.3)); return caption(st, np.clip(v, 0, 1), t)


if __name__ == '__main__':
    st = Set(); cmd = sys.argv[2]
    if cmd == 'still':
        T = [float(x) for x in sys.argv[4:]]; I = []
        for t in T:
            n = int(round(t * FPS))
            if not os.path.exists(f'{WK}/f/{n:04d}.png'): n = min((int(f[:4]) for f in os.listdir(WK + '/f') if f.endswith('.png') and 'tmp' not in f and shot(int(f[:4]) / FPS) == shot(t)), key=lambda m: abs(m - n)); print(t, 'the nearest ready is', round(n / FPS, 2))
            I.append((picture(st, n / FPS) * 255 + .5).astype(np.uint8))
        w = int(os.environ.get('TW', 360)); c = min(len(I), int(os.environ.get('COLS', 6))); h = int(w * H / W); o = Image.new('RGB', (w * c, h * -(-len(I) // c))); [o.paste(Image.fromarray(i).resize((w, h), 3), (j % c * w, j // c * h)) for j, i in enumerate(I)]; o.save(sys.argv[3], quality=93)
    if cmd == 'part':
        os.makedirs(WK + '/v', exist_ok=True)
        for n in range(int(sys.argv[3]), N, int(sys.argv[4])):
            p = f'{WK}/v/{n:04d}.jpg'
            if os.path.exists(p): continue
            Image.fromarray((picture(st, n / FPS) * 255 + .5).astype(np.uint8)).save(p + '.tmp', 'JPEG', quality=96, subsampling=0); os.rename(p + '.tmp', p)

"""What every episode of the series shares: her in the light of the place, her room, the studio that changes colour, the MANDY FILES, the black card, the words, the paper stickers, the film look.
An episode is a folder: act.py (what she does: ../mandy-presents), scene.py (what is seen: picture(st, t)), words.json (../mandy-room/words.py).
    python common.py EPISODE WORK still OUT.jpg t t …          python common.py EPISODE WORK part i n
WORK: full/ and fonts/ and img/ (../mandy-room/README.md), f/0000.png and track.*.json (../mandy-presents/film.py)"""
import importlib.util, json, os, sys, cv2, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); EP, WK = (os.path.abspath(p) for p in sys.argv[1:3]) if len(sys.argv) > 2 else ('.', '.'); sys.argv = [sys.argv[0], WK, *sys.argv[3:]]
_s = importlib.util.spec_from_file_location('room_stage', D + '/../mandy-room/stage.py'); R = importlib.util.module_from_spec(_s); _s.loader.exec_module(R); from PIL import Image, ImageDraw, ImageFilter
K, W, H, FPS, f32, B, BB, lum, hx, ss, out, lerp, k01, pop, font, lay = (getattr(R, n) for n in 'K W H FPS f32 B BB lum hx ss out lerp k01 pop font lay'.split())

# the same sums, faster: the two curves of the picture by table, the grain and the pores cut out of noise that was made once
_q = np.arange(65536, dtype=np.float64) / 65535; _lin = np.where(_q <= .04045, _q / 12.92, ((_q + .055) / 1.055) ** 2.4).astype(f32); _srgb = np.where(_q <= .0031308, _q * 12.92, 1.055 * np.maximum(_q, 1e-9) ** (1 / 2.4) - .055).astype(f32)
_at = lambda t: lambda c: t.take((np.clip(c, 0, 1) * 65535 + .5).astype(np.uint16)); K.lin, K.srgb = _at(_lin), _at(_srgb); _noise = {}


def grain(shape_, seed):
    if 'g' not in _noise: _noise['g'] = K_grain((H + 420, W + 420), 77)
    r = np.random.default_rng(seed); y, x = r.integers(0, 420, 2); g = _noise['g'][y:y + shape_[0], x:x + shape_[1]]; return g[::-1] if seed & 1 else g[:, ::-1]


def pores():
    if 'p' not in _noise: _noise['p'] = B(np.random.default_rng(5).normal(0, 1, (H, W)).astype(f32), 1.1) * 2.6
    return _noise['p']
K_grain, K.grain = K.grain, grain; DAY = dict(R.S_['day'], key=('fffaf2', 1.06, (-.62, -.50, .66))); FILES = R.S_['files']; S_ = R.S_; mix = R.mix
S_['green'] = dict(key=('f6fff6', 1.00, (-.55, -.5, .7)), l=('46e08e', 1.4), r=('b4ffd2', 1.4), amb=('14a862', .26), ev=1.); S_['blue'] = dict(key=('f6faff', 1.02, (-.55, -.5, .7)), l=('7fa2ff', 1.4), r=('b4c8ff', 1.5), amb=('2a55ff', .30), ev=1.)
sys.path.insert(0, D); import fast; SLOW = bool(os.environ.get('SLOW'))                          # SLOW=1: the sums written plainly, to compare
WALLS = dict(blue=(('0b3cff', 1.0), ('a8c0ff', 1.0)), red=(('c4001b', .95), ('ffa196', .42)), green=(('00a050', 1.0), ('b9ffd2', 1.0)), night=(('0c1c86', .55), ('9db4ff', 1.15)), ink=(('6a2bff', .95), ('d9b8ff', 1.)))


class Set(R.Set):
    def __init__(s): super().__init__(); s.words = json.load(open(EP + '/words.json')) if os.path.exists(EP + '/words.json') else []; s.y1 = s.y / H; s.st = {}; s.words = [q for p in together(s.words) for q in halves(p)]


def together(P):
    """two pieces of one short sentence are one line again"""
    o = []
    for p in P:
        if o and o[-1][-1][0][-1] not in '.!?:' and len(' '.join(x[0] for x in o[-1] + p)) <= 26 and p[0][1] - o[-1][-1][2] < .25: q = o[-1]; q[-1] = [q[-1][0] + ',', *q[-1][1:]]; q += [[p[0][0] if p[0][0].split("'")[0] == 'I' else p[0][0][0].lower() + p[0][0][1:], *p[0][1:]], *p[1:]]
        else: o.append(p)
    return o


def halves(p):
    """a line too long for big letters is said in two"""
    F = font('bc600', 74); w = lambda q: F.getlength(' '.join(x[0] for x in q))
    if w(p) + 104 <= W - 100 or len(p) < 4: return [p]
    i = min(range(2, len(p) - 1), key=lambda i: abs(w(p[:i]) - w(p[i:]))); return [p[:i], p[i:]]


# ---- the places (linear light)
def room(st, t, z=1.12, dx=0., lamp=1., flood=0.):
    """white and blue, near and out of focus, the sign over her head.  lamp: 1 day … 0 only the sign;  flood: the blue comes out of the neon and takes the room"""
    dx = dx + 5 * np.sin(t * .7); dy = (960 - 252) * (1 - 1 / z) * -1; d = .03 + .97 * lamp; far = (st.y1[..., None] > .22); s = st.view(st.day, dx, dy, z) * lerp(hx('6f8bff'), hx('ffffff'), min(1., d * 1.3)) * d + st.view(st.sign, dx, dy, z) * (1.5 + 1.3 * (1 - lamp)); s = np.where(far, B(s, 6.), B(s, 1.3))
    if flood > 0: g = lum(s)[..., None]; s = s * (1 - flood) + g * hx('2c50ff') * 2.6 * flood
    m = np.clip(st.view(st.neon, dx, dy, z)[..., None] * 1.5, 0, 1); dk = 1 - np.clip((d - .1) / .7, 0, 1); dk = max(dk, flood * .8); return s * (1 - m) + m * (hx('1230ff') * 1.25 * (1 - dk) + hx('dbe4ff') * 5.2 * dk)


def studio(st, t, col, z=1., dx=0., was=None, at=0., word=None, a=0., e=99., size=None, gain=1.9, ring=1.):
    """the paper wall and the ring: col out of WALLS; from `was` the colour spreads at the second `at`; word: the name on the wall, from a to e"""
    if not ring and not hasattr(st, 'plain'): d = lambda q, w: cv2.resize(B(cv2.resize(q, None, fx=.125, fy=.125, interpolation=cv2.INTER_AREA), w / 8), (q.shape[1], q.shape[0]), interpolation=cv2.INTER_CUBIC); st.plain = d(st.key, 70), np.clip(d(st.ring, 190), 0, None) * .30      # no ring on the wall: only its light, where words stand
    key, rg = [st.view(q, dx, 0, z) for q in ((st.key, st.ring) if ring else st.plain)]; ring = ring or 1.; (w1, p1), (r1, q1) = WALLS[col]; wall, rc = hx(w1) * p1, hx(r1) * q1
    if was:
        cx, cy = 540 - dx * z, H / 2 + (R.RC[1] - H / 2) * z; u = ss(t, at - .02, at + .36); f = np.clip((u * 1750 - np.hypot(st.x - cx, st.y - cy)) / 260 + .5, 0, 1); f = (f * f * (3 - 2 * f))[..., None]; (w0, p0), (r0, q0) = WALLS[was]; wall = hx(w0) * p0 * (1 - f) + wall * f; rc = lerp(hx(r0) * q0, rc, ss(t, at - .06, at + .08))
    s = key * wall + rg * rc * ring; return R.name(st, s, word, t, a, e, hx('ffffff') * gain) if word else s


def files(st, t, z=1., oy=0., word=None):
    dy = -oy + (800 - 960) * (1 - 1 / z); key, rg = st.view(st.key, 0, dy, z), st.view(st.ring, 0, dy, z); s = key * hx('1c1007') * .42 + rg * hx('ffc184') * .34; a = np.radians(-9); v = (st.y * np.cos(a) + st.x * np.sin(a)) / z
    b = np.clip(np.sin(v / 34 + 1.1 + .10 * np.sin(t * .8)) * 2.4 + .3, 0, 1); el = np.clip(1.25 - np.hypot((st.x - 560) / 640, (st.y - 660) / 720), 0, 1); return s + key * (hx('ffa84e') * .30) * (B(b, 5 * z) * el * el)[..., None]


# ---- her, in it
def her(st, t, s, S, gold=False, low=1.):
    """s: what is behind her; S: the light on her.  low: how much of the light lets go of her on the way down"""
    n = int(round(t * FPS)); q = st.tr[str(n)]; h = K.her(f'{WK}/f/{n:04d}.png'); top = np.flatnonzero(h[..., 3].max(1) > .01); y0 = max(0, int(top[0]) - 150) if len(top) else H - 200; hh = h[y0:]; a, c = hh[..., 3], hh[..., :3]; Y, X = st.y[y0:], st.x[y0:]     # above her there is nothing to work out
    if SLOW: return her_slow(st, t, s, S, gold, low)
    p, sk = fast.light(K, np.ascontiguousarray(c), np.ascontiguousarray(a), S); K.H = H; r, g, b = cv2.split(np.ascontiguousarray(c)); po = pores()[y0:]; p = [fast.ev('p*(1+.035*po*s)*(1+s*k)', p=p[i], po=po, s=sk, k=(.05, -.012, .02)[i]) for i in range(3)]
    cl = B(np.clip((b - np.maximum(r, g) - .08) / .14, 0, 1), 1.) * a; g = cv2.max(cv2.max(p[0], p[1]), p[2]); p = [fast.ev('p*(1-c)+c*(p*.80/(1+.75*g)+g*k)', p=p[i], c=cl, g=g, k=(.030, .058, .035)[i]) for i in range(3)]                          # wool, not paint: the blue stops before it burns
    u0, u1 = q['face'][1] + 330 * q['s'] / .75, q['face'][1] + 1010 * q['s'] / .75; g = np.clip((Y[:, :1] - u0) / (u1 - u0), 0, 1); m = 1 - (.86 if gold else .58 * low) * g * g * (3 - 2 * g)
    if gold: an = np.radians(-9); v = Y * np.cos(an) + X * np.sin(an); m = m * (.62 + .58 * B(np.clip(np.sin(v / 40 + 2.3 + .10 * np.sin(t * .8)) * 2.4 + .3, 0, 1).astype(f32), 7))
    m = m.astype(f32); s = (s * f32(S['ev'])).astype(f32); r = cv2.split(np.ascontiguousarray(s[y0:])); al = fast.ev(fast.clip('(b-.12)/.80'), b=B(a, .8)); w = cv2.split(BB(cv2.merge([fast.ev('where(r<3,r,3)*(1-a)', r=q_, a=a) for q_ in r]), 26)); e = fast.ev('al*' + fast.clip('1-b') + '*k', al=al, b=B(a, 9), k=1.3 if gold else .62); far = BB(a, 60)
    s[y0:] = cv2.merge([fast.ev('(p*m*al+r*(1-al)+w*e)*(1-.20*f*(1-al))', p=p[i], m=m, al=al, r=r[i], w=w[i], e=e, f=far) for i in range(3)]); return s


def her_slow(st, t, s, S, gold=False, low=1.):
    """s: what is behind her; S: the light on her.  low: how much of the light lets go of her on the way down"""
    n = int(round(t * FPS)); q = st.tr[str(n)]; h = K.her(f'{WK}/f/{n:04d}.png'); top = np.flatnonzero(h[..., 3].max(1) > .01); y0 = max(0, int(top[0]) - 150) if len(top) else H - 200; hh = h[y0:]; a, c = hh[..., 3], hh[..., :3]; Y, X = st.y[y0:], st.x[y0:]     # above her there is nothing to work out
    sk = K.skin(c) * a; K.H = len(a); p = K.light(c, a, S, 1., None); K.H = H; p *= (1 + .035 * pores()[y0:] * sk)[..., None]; p *= (1 + np.stack([sk * .05, sk * -.012, sk * .02], -1))
    cl = (B(np.clip((c[..., 2] - np.maximum(c[..., 0], c[..., 1]) - .08) / .14, 0, 1), 1.) * a)[..., None]; g = p.max(-1, keepdims=True); p = p * (1 - cl) + cl * (p * .80 / (1 + .75 * g) + g * f32([.030, .058, .035]))                                            # wool, not paint: the blue stops before it burns
    if gold: an = np.radians(-9); v = Y * np.cos(an) + X * np.sin(an); bl = B(np.clip(np.sin(v / 40 + 2.3 + .10 * np.sin(t * .8)) * 2.4 + .3, 0, 1).astype(f32), 7); p *= (.62 + .58 * bl)[..., None]
    u0, u1 = q['face'][1] + 330 * q['s'] / .75, q['face'][1] + 1010 * q['s'] / .75; g = np.clip((Y[:, :1] - u0) / (u1 - u0), 0, 1); g = g * g * (3 - 2 * g); p *= (1 - (.86 if gold else .58 * low) * g)[..., None]
    s = s * S['ev']; r = s[y0:]; al = np.clip((B(a, .8) - .12) / .80, 0, 1)[..., None]; w = BB(np.minimum(r, 3) * (1 - a[..., None]), 26); o = p * al + r * (1 - al); o += w * al * np.clip(1 - B(a, 9), 0, 1)[..., None] * (1.3 if gold else .62); s[y0:] = o * (1 - .20 * BB(a, 60) * (1 - al[..., 0]))[..., None]; return s


def film(st, o, t, day=True):
    """from light to picture"""
    if SLOW: return film_slow(st, o, t, day)
    k = 'vd' if day else 'vn'
    if k not in st.st: d = np.hypot((st.x - W / 2) / (W * .80), (st.y - H * .44) / (H * .66)); st.st[k] = (1 - (.13 if day else .40) * np.clip(d - (.55 if day else .45), 0, 1) ** 1.5).astype(f32)
    return fast.finish(K, np.ascontiguousarray(o.astype(f32)), st.st[k], int(round(t * FPS)), day, H, W, K.grain((H, W), int(round(t * FPS))))


def film_slow(st, o, t, day=True):
    """from light to picture"""
    n = int(round(t * FPS)); hi = np.maximum(o - .75, 0); hi = hi / (1 + hi * .12); L = lum(o); o = o + .20 * B(hi, 7) + .16 * BB(hi, 26) + .10 * BB(hi, 80)
    if not day: hl = np.maximum(L - .62, 0); o += (B(hl, 10) + .5 * BB(hl, 26))[..., None] * hx('ff4a20') * .25
    v = K.srgb(K.curve(o * 1.12, 1.14)); d = np.hypot((st.x - W / 2) / (W * .80), (st.y - H * .44) / (H * .66)); v *= (1 - (.13 if day else .40) * np.clip(d - (.55 if day else .45), 0, 1) ** 1.5)[..., None]; L = lum(v)[..., None]; v = v + (1 - L) ** 3 * f32([.002, .005, .030]) * day + L ** 2 * f32([.012, .004, -.012]) * (not day)
    v += K.grain((H, W), n) * (.014 if day else .022) * (.45 + 1.1 * np.sqrt(np.clip(L * (1 - L), 0, 1))); return np.clip(v + .32 * (v - B(v, 1.3)), 0, 1)


def weave(v, t):
    """the gate of an old projector"""
    i = int(t * 30); r = np.random.default_rng(i * 7 + 1); x, y = r.normal(0, 1.1), r.normal(0, 1.5); g = 1 + r.normal(0, .012); return np.clip(cv2.warpAffine(v, f32([[1.006, 0, x - 3.2], [0, 1.006, y - 5.8]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) * g, 0, 1)


# ---- words
Y0 = 1486
def words(st, v, t, cuts, gold=()):
    """what she says, at the time she says it. cuts: the seconds where the picture changes place (no line crosses one). gold: (a, z) where the words have no box"""
    P_ = st.words; A = [max([p[0][1] - .10] + [c for c in cuts if c <= p[0][1] + .02]) for p in P_] + [99.]; E = [min(p[-1][2] + .36, A[i + 1], *[c for c in cuts if c > p[-1][2] - .04], 99.) for i, p in enumerate(P_)]; i = next((i for i in range(len(P_)) if A[i] <= t < E[i]), None)
    if i is None: return v
    P = P_[i]; a, z = A[i], E[i]
    if any(g <= t < h for g, h in gold):
        F = font('bc600', 80); say = ' '.join(w[0] for w in P if t >= w[1] - .04); full = ' '.join(w[0] for w in P); m = Image.new('L', (W, 170)); ImageDraw.Draw(m).text(((W - F.getlength(full)) / 2, 85), say, font=F, fill=255, anchor='lm'); m = np.asarray(m).astype(f32) / 255; v = v.copy(); y = Y0 - 24; r = v[y:y + 170]; sh = BB(m, 14)[..., None]; r *= 1 - .75 * np.clip(sh * 1.6, 0, 1); v[y:y + 170] = r * (1 - m[..., None]) + m[..., None] * f32([1., .84, .56]) + .10 * sh * f32([1., .6, .2]); return np.clip(v, 0, 1)
    al = min(ss(t, a, a + .09), 1 - ss(t, z - .10, z)) if z not in cuts else ss(t, a, a + .09); al = 1. if a in cuts and t < a + .09 else al; F = font('bc600', 74); sp = F.getlength(' '); w = sum(F.getlength(x[0]) for x in P) + sp * (len(P) - 1); k = min(1., (W - 110) / (w + 104)); F = font('bc600', int(74 * k)); sp = F.getlength(' '); w = sum(F.getlength(x[0]) for x in P) + sp * (len(P) - 1)
    im = Image.new('RGBA', (int(w) + 104, 122)); d = ImageDraw.Draw(im); d.rounded_rectangle([0, 0, im.width - 1, 121], 61, fill=(255, 255, 255, 244)); x = 52
    for wd, p, q in P: u = ss(t, p - .03, p + .08); c = tuple(int(lerp(m, n, u)) for m, n in zip((172, 182, 214), (18, 32, 190))); d.text((x, 62), wd, font=F, fill=c + (255,), anchor='lm'); x += F.getlength(wd) + sp
    return paste(v, np.asarray(im).astype(f32) / 255, W / 2, Y0 + 61 + 14 * (1 - out(t, a, a + .22)) * (a not in cuts), al=al)


def paste(v, sp, x, y, w=None, yaw=0., roll=0., al=1., shadow=.30, soft=17, drop=13):
    """a piece of paper (straight sRGB + alpha) on the finished picture, with its shadow"""
    if al <= 0 or (w is not None and w < 6): return v
    w = w or sp.shape[1]; pm = np.dstack([sp[..., :3] * sp[..., 3:], sp[..., 3]]); v = v.copy(); sh = np.dstack([np.zeros_like(sp[..., :3]), sp[..., 3]]); k = w / sp.shape[1]
    v = lay(v, sh, x, y + drop * k, w, yaw=yaw, roll=roll, soft=soft, al=shadow * al); return lay(v, pm, x, y, w, yaw=yaw, roll=roll, al=al)


def wrap(F, s, w, even=True):
    """lines no wider than w; and then as even as they can be"""
    if even: L = wrap(F, s, w, False); n = len(L); q = w; return next((R_ for q in range(int(w * .45), int(w) + 1, 20) for R_ in [wrap(F, s, q, False)] if len(R_) == n and max(map(F.getlength, R_)) <= w), L)
    L = ['']
    for x in s.split(' '): q = (L[-1] + ' ' + x).strip(); L = L + [x] if F.getlength(q) > w and L[-1] else L[:-1] + [q]
    return L


def sticker(st, head, body, w=820, col=('1230ff', '4f86ff'), right='', size=96, foot='', ink='0e1a5e', left=False, tail=0):
    """paper: a coloured strip with a name in it, and what it says. tail: so many last letters in the colour of the strip"""
    key = (head, body, w, col, right, size, foot, left, tail)
    if key in st.st: return st.st[key]
    rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)); q = 2; F, G, S = font('bc700', size * q), font('bc600', 50 * q), font('bc600', 40 * q); L = wrap(F, body, (w - 80) * q); lh = int(size * .98) * q; top = 92 * q; fl = wrap(S, foot, (w - 90) * q) if foot else []; h = top + 34 * q + lh * len(L) + 34 * q + (len(fl) * 46 + 10) * q * bool(fl); im = Image.new('RGBA', (w * q, h), (255, 255, 255, 255)); d = ImageDraw.Draw(im); c0, c1 = np.array(rgb(col[0])), np.array(rgb(col[1])); x = np.linspace(0, 1, w * q)[None, :, None]; im.paste(Image.fromarray(np.repeat((c0 * (1 - x) + c1 * x).astype(np.uint8), top, 0)), (0, 0))
    d = ImageDraw.Draw(im); d.text((44 * q, top / 2 + 2 * q), head, font=G, fill='white', anchor='lm') if right or left else d.text((w * q / 2, top / 2 + 2 * q), head, font=G, fill='white', anchor='mm'); right and d.text((w * q - 44 * q, top / 2 + 2 * q), right, font=G, fill='white', anchor='rm'); y = top + 34 * q + lh / 2
    for i, l in enumerate(L):
        if tail and i == len(L) - 1: a, b = l[:-tail], l[-tail:]; X = (w * q - F.getlength(l)) / 2; d.text((X, y), a, font=F, fill=rgb(ink), anchor='lm'); d.text((X + F.getlength(a), y), b, font=F, fill=rgb(col[0]), anchor='lm')
        else: d.text((w * q / 2, y), l, font=F, fill=rgb(ink), anchor='mm')
        y += lh
    y += -lh / 2 + 22 * q + 14 * q
    for l in fl: d.text((w * q / 2, y), l, font=S, fill=(112, 122, 158), anchor='mm'); y += 46 * q
    m = Image.new('L', im.size); ImageDraw.Draw(m).rounded_rectangle([0, 0, im.width - 1, im.height - 1], 50 * q, fill=255); im.putalpha(m); o = np.asarray(im).astype(f32) / 255; o = np.dstack([o[..., :3] * o[..., 3:], o[..., 3]]); o = cv2.resize(o, (w, h // q), interpolation=cv2.INTER_AREA); o[..., :3] /= np.maximum(o[..., 3:], 1e-4); st.st[key] = o; return o


def bubble(st, word='NEXORA', kind='glassb'):
    """a ball of blue glass with a name on it (straight sRGB + alpha)"""
    if (word, kind) not in st.st:
        a = cv2.cvtColor(cv2.imread(f'{WK}/img/{kind}.png', cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA); a = a.astype(f32) / np.iinfo(a.dtype).max; w = a.shape[1]; al = a[..., 3]; xs = np.where((al > .5).any(0))[0]; ys = np.where((al > .5).any(1))[0]; a = a[max(0, ys[0] - 6):ys[-1] + 7, max(0, xs[0] - 6):xs[-1] + 7].copy()
        if word: h, w = a.shape[:2]; F = font('bc700', int(.215 * w * min(1, 6 / len(word)))); m = Image.new('L', (w, h)); ImageDraw.Draw(m).text((w / 2, h / 2), word, font=F, fill=255, anchor='mm'); m = np.asarray(m).astype(f32)[..., None] / 255; yy, xx = np.mgrid[0:h, 0:w].astype(f32); q = np.clip(1.5 - np.maximum(np.abs(xx - w / 2) / (.40 * w), np.abs(yy - h / 2) / (.17 * h)), 0, 1); q = B(q, 9.)[..., None]; calm = a[int(h * .68), int(w * .5), :3]; a[..., :3] = a[..., :3] * (1 - q) + (a[..., :3] * .25 + calm * .75) * q; a[..., :3] = a[..., :3] * (1 - m) + m
        st.st[word, kind] = a
    return st.st[word, kind]


def burst(v, x, y, r, t, a, col='7fa2ff', n=11, seed=1):
    """what is left of a bubble: a ring that opens and drops that fly"""
    u = (t - a) / .34
    if not 0 <= u < 1: return v
    e = 1 - (1 - u) ** 3; m = np.zeros((H, W), f32); q = 4; P = lambda x_, y_: (int(x_ * 16), int(y_ * 16)); cv2.circle(m, P(x, y), int(r * (.55 + .75 * e) * 16), float(1 - u), max(1, int(r * .10 * (1 - u) ** 1.5)), cv2.LINE_AA, 4); g = np.random.default_rng(seed)
    for i in range(n): an = 2 * np.pi * (i + g.uniform(-.3, .3)) / n; d = r * (.6 + g.uniform(.7, 1.5) * e); cv2.circle(m, P(x + d * np.cos(an), y + d * np.sin(an) + 60 * u * u), int(r * g.uniform(.035, .09) * (1 - u * .8) * 16), float(1 - u ** 3), -1, cv2.LINE_AA, 4)
    m = np.clip(m, 0, 1)[..., None]; return v * (1 - m) + m * K.srgb(hx(col) * .5 + .5)


def stamp(st, v, word, x, y, t, a, col='e5102a', size=150, roll=-11., z=99.):
    """a stamped label comes down at the second a"""
    if t < a - .07 or t >= z: return v
    k = ('stamp', word, col, size)
    if k not in st.st:
        F = font('bc700', size * 2); w = int(F.getlength(word)) + 150; h = int(size * 2 * 1.06) + 50; im = Image.new('L', (w, h)); d = ImageDraw.Draw(im); d.rounded_rectangle([26, 26, w - 27, h - 27], 40, outline=255, width=17); d.text((w / 2, h / 2 + 4), word, font=F, fill=255, anchor='mm'); m = np.asarray(im).astype(f32) / 255; r = np.random.default_rng(4); n = B(r.normal(0, 1, (h, w)).astype(f32), 5) * 9 + B(r.normal(0, 1, (h, w)).astype(f32), 1.2) * 1.2; m *= np.clip(1.25 - .30 * np.clip(n - .75, 0, 2), .55, 1); im = Image.new('L', (w, h)); ImageDraw.Draw(im).rounded_rectangle([4, 4, w - 5, h - 5], 58, fill=255); base = np.asarray(im).astype(f32) / 255
        c = tuple(int(col[i:i + 2], 16) / 255 for i in (0, 2, 4)); st.st[k] = np.dstack([1 - m[..., None] * (1 - f32(c)), base])
    s = st.st[k]; u = k01(t, a - .07, a); q = 1 + .9 * (1 - u) ** 2 - .05 * np.sin(np.pi * k01(t, a, a + .14)); return paste(v, s, x, y, s.shape[1] / 2 * q, roll=roll, al=.25 + .75 * u if u < 1 else 1., shadow=.34 * u, soft=12, drop=9)


def confetti(v, t, a, n=90, seed=3, cols=('1230ff', 'ffffff', '7fa2ff', 'ffd23f', 'ff5fb0')):
    u = t - a
    if not 0 <= u < 3.2: return v
    r = np.random.default_rng(seed); L = v.copy(); k = 2
    for i in range(n):
        s = -1 if i % 2 else 1; x0, y0 = W / 2 - s * 620, 1500 + r.uniform(-60, 60); an = np.radians(r.uniform(52, 82)); sp = r.uniform(1500, 2900); dr = 2.3; e = (1 - np.exp(-dr * u)) / dr; x = x0 + s * np.cos(an) * sp * e + 30 * np.sin(u * r.uniform(2, 5) + i); y = y0 - np.sin(an) * sp * e + 330 * max(0., u - .25) ** 1.35 * r.uniform(.7, 1.25); w, h = r.uniform(12, 24), r.uniform(18, 34); f, g = u * r.uniform(4, 9) + i, u * r.uniform(-4, 4) + i
        if not (-40 < x < W + 40 and -40 < y < H + 40): continue
        w2 = w * abs(np.cos(f)) + 1.5; c, d = np.cos(g), np.sin(g); P = f32([(x + p * w2 / 2 * c - q * h / 2 * d, y + p * w2 / 2 * d + q * h / 2 * c) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); co = cols[i % len(cols)]; co = np.array([int(co[j:j + 2], 16) / 255 for j in (0, 2, 4)]) * (.72 + .28 * abs(np.cos(f + .6))); cv2.fillConvexPoly(L, (P * 16).astype(np.int32), tuple(float(q) for q in co), cv2.LINE_AA, 4)
    return L


def page(L, t, dot=True):
    """a white page with blue letters: what is worth writing down. L: (second, words, y, colour, size, font)"""
    y = np.linspace(0, 1, H)[:, None, None]; v = np.repeat(f32([.965, .975, 1.]) * (1 - y) + f32([.86, .90, 1.]) * y, W, 1).astype(f32); im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im); rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    for a, s, y_, c, z, f in L:
        u = out(t, a, a + .30)
        if u > 0: d.text((W / 2, y_ + 26 * (1 - u)), s, font=font(f, z), fill=rgb(c) + (int(255 * min(1, u * 1.4)),), anchor='mm')
    if dot: d.ellipse([842, 1621, 856, 1635], fill=(18, 48, 255, 255)); d.text((874, 1627), 'nexora', font=font('bc600', 46), fill=(14, 26, 94, 255), anchor='lm')
    a = np.asarray(im).astype(f32) / 255; v = v * (1 - a[..., 3:]) + a[..., :3] * a[..., 3:]; return np.clip(v + K.grain((H, W), int(round(t * FPS))) * .008, 0, 1)


def card(L, t, sign=True, back=(4, 4, 6)):
    """black, small white letters, nothing else. L: (second, words, y, colour, size)"""
    im = Image.new('RGB', (W, H), back); d = ImageDraw.Draw(im)
    for a, s, y, c, z in L:
        if t >= a - 1e-6: d.text((W / 2, y), s, font=font('bc600', z), fill=c, anchor='mm')
    if sign: d.ellipse([842, 1621, 856, 1635], fill=(70, 104, 255)); d.text((874, 1627), 'nexora', font=font('bc600', 46), fill=(225, 229, 240), anchor='lm')
    v = np.asarray(im).astype(f32) / 255; return np.clip(v + K.grain((H, W), int(round(t * FPS))) * .008, 0, 1)


if __name__ == '__main__':
    sys.modules['common'] = sys.modules['__main__']; sys.path[:0] = [EP, D + '/../mandy-presents']; import scene; st = Set(); cmd = sys.argv[2]; N = int(round(scene.DUR * FPS))
    if cmd == 'still':
        T = [float(x) for x in sys.argv[4:]]; I = []
        for t in T:
            n = int(round(t * FPS)); k = scene.shot(t)
            if k in scene.HER and not os.path.exists(f'{WK}/f/{n:04d}.png'):
                c = [int(f[:4]) for f in os.listdir(WK + '/f') if f.endswith('.png') and 'tmp' not in f and scene.shot(int(f[:4]) / FPS) == k]
                if not c: print(t, 'nothing of', k, 'yet'); continue
                n = min(c, key=lambda m: abs(m - n)); print(t, 'the nearest ready is', round(n / FPS, 2))
            I.append((scene.picture(st, n / FPS) * 255 + .5).astype(np.uint8))
        w = int(os.environ.get('TW', 360)); c = min(len(I), int(os.environ.get('COLS', 6))); h = int(w * H / W); o = Image.new('RGB', (w * c, h * -(-len(I) // c))); [o.paste(Image.fromarray(i).resize((w, h), 3), (j % c * w, j // c * h)) for j, i in enumerate(I)]; o.save(sys.argv[3], quality=93)
    if cmd == 'part':
        os.makedirs(WK + '/v', exist_ok=True)
        for n in range(0, N, 2 if os.environ.get('EVEN') else 1)[int(sys.argv[3])::int(sys.argv[4])]:                                                                                                                            # EVEN=1: thirty pictures a second, what X takes
            p = f'{WK}/v/{n:04d}.jpg'
            if os.path.exists(p) or (scene.shot(n / FPS) in scene.HER and not os.path.exists(f'{WK}/f/{n:04d}.png')): continue                     # not cut out yet: another round takes it
            Image.fromarray((scene.picture(st, n / FPS) * 255 + .5).astype(np.uint8)).save(p + '.tmp', 'JPEG', quality=96, subsampling=0); os.rename(p + '.tmp', p)

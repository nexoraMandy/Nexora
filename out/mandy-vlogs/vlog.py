"""What the vlogs of Mandy share (out of ../coffee-first/scene.py): the hand that holds the phone, the lens, the plates of places.py, her in front of them, the papers and the labels, the clock.
The plates are wider and taller than the film (MX, MY), and she is nearer to the phone than the place: so she moves less than it. Everything is worked out from the second t."""
import json, math, os, sys, cv2, numpy as np
C = sys.modules['common']; from common import W, H, ss, out, lerp, k01, hx, pop, f32, B, BB
from PIL import Image, ImageDraw
D = os.path.dirname(os.path.abspath(__file__)); DIR = os.environ['PLACES']; FOV, MX, MY = 50., 1.75, 1.25; FP = H / 2 / math.tan(math.radians(25)); DEG = FP * math.pi / 180; PADX = 80


def _set(s): s.y, s.x = np.mgrid[0:H, 0:W].astype(f32); s.tr = {}; s.spr, s.txt = {}, {}; s.words = []; s.day = s.sign = None; [s.tr.update(json.load(open(f'{C.WK}/{f}'))) for f in os.listdir(C.WK) if f.startswith('track.')]
C.R.Set.__init__ = _set


# ---- the hand
def wave(t, seed, lo=.18, hi=2.3, n=8):
    r = np.random.default_rng(seed); f = np.geomspace(lo, hi, n) * r.uniform(.9, 1.1, n); a = f ** -.9; return float((a * np.sin(2 * np.pi * f * t + r.uniform(0, 6.28, n))).sum() / np.sqrt((a * a).sum() / 2))


def hand(t, amp, seed):
    """→ yaw, pitch, roll of the phone in degrees. amp: to the sides, up, turned, and how much the road shakes it"""
    a, b, c, road = amp; y, p, r = a * wave(t, 11 + seed), b * wave(t, 23 + seed), c * wave(t, 37 + seed, .15, 1.6)
    if road: p += road * (.16 * wave(t, 61, 3.2, 9., 6) + .55 * sum(math.exp(-(t - q) * 7) * math.sin((t - q) * 30) for q in (3.02, 4.62, 5.34) if t > q)); r += road * .22 * wave(t, 67, 1.2, 4., 5)
    return y, p, r


def whip(t, L):
    """the phone is thrown from one place to the other: (second, degrees to the side, degrees up)"""
    y = p = 0.
    for c, a, b in L:
        if c - .20 < t < c: u = ((t - c + .20) / .20) ** 3
        elif c <= t < c + .30: u = -(1 - (t - c) / .30) ** 3
        else: continue
        y += a * u; p += b * u
    return y, p


def speed(v, t, L):
    (y1, p1), (y0, p0) = whip(t + .008, L), whip(t - .008, L); n = int(min(560, math.hypot(y1 - y0, p1 - p0) * DEG * .9)); near = any(abs(t - c) < .02 for c, *_ in L)
    if n > 3 or near: n = max(n, 380 if near else 3) | 1; v = cv2.blur(v, (n, 1) if abs(y1 - y0) >= abs(p1 - p0) else (1, n), borderType=cv2.BORDER_REPLICATE)
    return v


def blind(t, L): return sum(7. * max(0., 1 - (t - c - .10) / .32) * abs(math.cos((t - c) * 11)) for c, *_ in L if c <= t < c + .45)          # a phone that was just thrown looks for her for a moment


def warp(img, yaw, pitch, roll, zoom=1.):
    h, w = img.shape[:2]; s = h / (H * MY); Kp = np.array([[FP * s, 0, w / 2], [0, FP * s, h / 2], [0, 0, 1]]); Ki = np.linalg.inv(np.array([[FP * zoom, 0, W / 2], [0, FP * zoom, H / 2], [0, 0, 1]])); a, b, c = (math.radians(v) for v in (yaw, -pitch, roll))
    Ry = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]); Rx = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]]); Rz = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return cv2.warpPerspective(img, (Kp @ Ry @ Rx @ Rz @ Ki).astype(f32), (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)


def lens(a, r):
    """out of focus: a disc of r pixels, with the soft edge of a small lens"""
    if r < .6: return a
    n = int(math.ceil(r + 1)); y, x = np.mgrid[-n:n + 1, -n:n + 1]; k = np.clip(r + .5 - np.hypot(x, y), 0, 1); k = k * (1 + .35 * np.clip(np.hypot(x, y) / r, 0, 1) ** 4); return cv2.filter2D(a, -1, (k / k.sum()).astype(f32), borderType=cv2.BORDER_REPLICATE)


_pl = {}
def plate(n, r=0.):
    k = (n, round(r, 1))
    if k not in _pl:
        if (n, 0.) not in _pl: a = np.clip(C.K.plate(f'{DIR}/{n}.exr'), 0, 40); _pl[n, 0.] = a
        a = _pl[n, 0.]; _pl[k] = lens(a, r * a.shape[0] / (H * MY)) if r else a
    return _pl[k]


_her = C.K.her
def her_at(path, dx, dy, roll, zoom, blur, cx, cy):
    """her picture, larger than the film, where the hand puts it; a phone is near, so the middle of her face is a little larger than the rest"""
    a = _her(path); c, s = math.cos(math.radians(roll)), math.sin(math.radians(roll)); yy, xx = np.mgrid[0:H, 0:W].astype(f32); x, y = xx - cx - dx, yy - cy - dy; X = (x * c + y * s) / zoom; Y = (-x * s + y * c) / zoom; q = 1 - .060 * np.exp(-(X * X + Y * Y) / (2 * 300. ** 2)); X = X * q + cx + PADX; Y = Y * q + cy + PADX
    al = a[..., 3]; pm = np.dstack([a[..., :3] * al[..., None], al]); Y = np.minimum(Y, a.shape[0] - 2); X = np.clip(X, 1, a.shape[1] - 2); o = cv2.remap(pm, X, Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); o = lens(o, blur) if blur > .6 else o; return np.dstack([o[..., :3] / np.maximum(o[..., 3:], 1e-3), o[..., 3]]).clip(0, 1)


def put_her(st, t, s, S, h, w, L):
    """she, in the light S, in front of s. h: the hand; w: the whip"""
    n = int(round(t * C.FPS)); cx, cy = st.tr[str(n)]['face']; dx, dy = -h[0] * DEG * .30 - w[0] * DEG * .9, h[1] * DEG * .30 + w[1] * DEG * .9; C.K.her = lambda p: her_at(p, dx, dy, h[2] * .45, 1 + .006 * wave(t, 51), blind(t, L), cx, cy); return C.her(st, t, s, S)


# ---- the papers
WORDS = C.Y0; rgb = lambda c: tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
BLUE, ROSE, LIME, NAVY, GOLD, GREY = ('1230ff', '4f86ff'), ('ff2f7d', 'ff8a5c'), ('0b8f5a', '39d98a'), ('0e1a5e', '1230ff'), ('ff8a1f', 'ffc24a'), ('7c849c', 'a7aebf')


def finish(im, q, r=50):
    """a drawing made q times larger → paper (straight sRGB + alpha)"""
    m = Image.new('L', im.size); ImageDraw.Draw(m).rounded_rectangle([0, 0, im.width - 1, im.height - 1], r * q, fill=255); im.putalpha(m); o = np.asarray(im).astype(f32) / 255; o = np.dstack([o[..., :3] * o[..., 3:], o[..., 3]]); o = cv2.resize(o, (im.width // q, im.height // q), interpolation=cv2.INTER_AREA); o[..., :3] /= np.maximum(o[..., 3:], 1e-4); return o


def strip(w, top, col, head, right, q):
    c0, c1 = np.array(rgb(col[0])), np.array(rgb(col[1])); x = np.linspace(0, 1, w * q)[None, :, None]; im = Image.fromarray(np.repeat((c0 * (1 - x) + c1 * x).astype(np.uint8), top, 0)).convert('RGBA'); d = ImageDraw.Draw(im); G = C.font('bc600', 50 * q)
    d.text((44 * q, top / 2 + 2 * q), head, font=G, fill='white', anchor='lm'); right and d.text((w * q - 44 * q, top / 2 + 2 * q), right, font=G, fill='white', anchor='rm'); return im


def label(st, head, logo, big, small, w=880, col=LIME, right='', foot='', size=112):
    """an address label: the mark of the place on the left, its name and what it is on the right"""
    k = ('label', head, logo, big, small, right, foot, size, w)
    if k not in st.st:
        q = 2; top = 92 * q; L = 176 * q; S = C.font('bc600', 40 * q); fl = C.wrap(S, foot, (w - 90) * q) if foot else []; h = top + L + 56 * q + (len(fl) * 46 + 14) * q * bool(fl); im = Image.new('RGBA', (w * q, h), (255, 255, 255, 255)); im.paste(strip(w, top, col, head, right, q), (0, 0)); g = Image.open(logo).convert('RGBA').resize((L, L), 3)
        m = Image.new('L', (L, L)); ImageDraw.Draw(m).rounded_rectangle([0, 0, L - 1, L - 1], 40 * q, fill=255); tile = Image.new('RGBA', (L, L), (8, 9, 18, 255)); tile.alpha_composite(g); im.paste(tile, (40 * q, top + 28 * q), m); d = ImageDraw.Draw(im); x = (40 + 176 + 34) * q; z = size
        while C.font('bc700', z * q).getlength(big) > (w - 290) * q: z -= 2
        d.text((x, top + 28 * q + L * .32), big, font=C.font('bc700', z * q), fill=rgb('0e1a5e'), anchor='lm'); d.text((x, top + 28 * q + L * .82), small, font=C.font('bc600', 60 * q), fill=(90, 102, 142), anchor='lm'); y = top + L + 56 * q + 20 * q
        for l in fl: d.text((w * q / 2, y), l, font=S, fill=(112, 122, 158), anchor='mm'); y += 46 * q
        st.st[k] = finish(im, q)
    return st.st[k]


def show(st, v, t, s, a, roll, h, z=99., y0=1266, slide=0., al=1.):
    """a paper under her chin from the second a (to z); the words of her mouth are always under it"""
    if not a - .05 <= t < z: return v
    hold = t - a; u = pop(t, a - .05, 2.6, .52); y = y0 + (s.shape[0] - 330) * .42; C.Y0 = max(WORDS, int(y + s.shape[0] / 2 + 42)); x = W / 2 + 4 * math.sin(hold * 1.1) - h[0] * DEG * .10 + slide; y = y - 42 * (1 - min(u, 1.)) + 3 * math.sin(hold * 1.7) + h[1] * DEG * .10
    return C.paste(v, s, x, y, s.shape[1] * (.82 + .18 * u), roll=roll * u + .5 * math.sin(hold * .9), shadow=.36, al=al)


def clock(v, t, a, text, y=1318, z=1.66):
    """what time it is"""
    u = t - a
    if not 0 <= u < z: return v
    al = ss(t, a + .06, a + .30) * (1 - ss(t, a + z - .22, a + z)); im = Image.new('L', (W, 250)); ImageDraw.Draw(im).text((W / 2, 125), text, font=C.font('bc600', 168), fill=255, anchor='mm'); m = np.asarray(im).astype(f32) / 255 * al; y0 = int(y - 125 + 18 * (1 - out(t, a, a + .4))); sh = BB(m, 16)[..., None]; r = v[y0:y0 + 250]; r = r * (1 - .42 * np.clip(sh * 1.5, 0, 1)); v = v.copy(); v[y0:y0 + 250] = r * (1 - m[..., None]) + m[..., None]; return v


# ---- the street that goes away behind the van: a wall of houses and a row of trees on each side, a road, the sky. Worked out for each pixel from where its ray lands
def _houses():
    r = np.random.default_rng(21); q = 16; n = 160 * q; h = 15 * q; im = np.zeros((h, n, 4), f32); x = 0
    col = [hx(c) for c in ('f4f6fc', 'dfe7fb', 'fbf0e0', 'c9d7fb', 'ffffff', 'f3d9c4')]; aw = [hx(c) for c in ('2b4bff', 'ff8a5c', '7fa2ff', '0f2a9c', 'ffc24a')]; gl = hx('2a3c78')
    while x < n:
        w = int(r.uniform(5, 8.5) * q); k = int(r.uniform(7, 14) * q); e = min(n, x + w - 3); c = col[r.integers(6)]; im[:k, x:e] = [*c, 1]; im[int(.3 * q):int(2.4 * q), x + q // 2:e - q // 2, :3] = gl * .9 + .12 * r.random(); im[int(2.5 * q):int(3.0 * q), x + 4:e - 4, :3] = aw[r.integers(5)]
        for z in np.arange(3.9 * q, k - 1.6 * q, 1.7 * q): [im.__setitem__((slice(int(z), int(z + 1.05 * q)), slice(x + int(f * w), min(e, x + int(f * w) + int(.15 * w))), slice(0, 3)), gl) for f in (.12, .42, .72)]
        x += w
    tr = np.zeros((h, n, 4), f32); yy, xx = np.mgrid[0:h, 0:n].astype(f32); gr = [hx(c) for c in ('4f9f6e', '6fb87f', '3f8a63')]
    for i, a in enumerate(np.arange(3 * q, n, 8 * q)):
        tr[:int(2.6 * q), int(a) - 1:int(a) + 2] = [*hx('7a6a62'), 1]
        for _ in range(9): cx, cy, rr = a + r.normal(0, .7) * q, (3.4 + r.uniform(-.7, .9)) * q, r.uniform(.5, .9) * q; x0, x1 = int(max(0, cx - rr - 1)), int(min(n, cx + rr + 2)); m = np.hypot(xx[:, x0:x1] - cx, yy[:, x0:x1] - cy) < rr; tr[:, x0:x1][m] = [*(gr[r.integers(3)] * r.uniform(.8, 1.15)), 1]
    pm = lambda a: np.dstack([a[..., :3] * a[..., 3:], a[..., 3]]); return pm(cv2.GaussianBlur(im, (0, 0), 1.2)), pm(cv2.GaussianBlur(tr, (0, 0), 1.0)), q


_st = {}
def outside(t, yaw, pitch, v=9.):
    """→ the street, linear, in a small picture (270 × 480) of what the phone sees"""
    if 'h' not in _st: _st['h'] = _houses()
    A, T, q = _st['h']; w, h = 270, 480; px, py = np.meshgrid((np.arange(w) + .5) / w * W - W / 2, (np.arange(h) + .5) / h * H - H / 2); u = np.tan(np.arctan(px / FP) + math.radians(yaw)).astype(f32); z = np.tan(np.arctan(py / FP) - math.radians(pitch)).astype(f32); e = f32(1e-3)
    sky = lerp(hx('a9c8ff'), hx('4f86ff'), np.clip(-z / .5, 0, 1)[..., None]) * 1.5; yg = np.where(z > e, 1.56 / np.maximum(z, e), 1e4); o = sky.astype(f32); far = lambda y: np.exp(-y / 70)[..., None]
    road = hx('c9cfdd') * (1 - .25 * (np.abs(u * yg) < .10) * (((yg - v * t) % 4) < 2))[..., None]; g = yg < 400; o = np.where(g[..., None], road * far(yg) + sky * (1 - far(yg)), o)
    for tex, X, lit in ((A, 4.6, 1.30), (T, 3.1, 1.15)):
        y = X / np.maximum(np.abs(u), e); hit = (1.56 - z * y); s = (y - v * t + (37. if X > 4 else 0) + np.where(u > 0, 71., 0.)) % 158.; c = cv2.remap(tex, (s * q).astype(f32), (hit * q).astype(f32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); al = (c[..., 3:] * ((y < yg) & (hit > 0))[..., None]); col = c[..., :3] * lit * np.where(u > 0, 1.15, .80)[..., None]; f = far(y); al = al * np.clip(f * 3, 0, 1); o = o * (1 - al) + (col * f + sky * (1 - f) * c[..., 3:]) * np.clip(f * 3, 0, 1) * (al > 0)
    return o.astype(f32)

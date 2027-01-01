"""The room of the good cop, for every episode: run through ../../mandy-series/common.py. The room is the one of ../../coffee-first (places.py), the same morning; what stands on the table was drawn by Blender (bl.py) as light and how much of each point is taken.
An episode's scene.py calls setup(act, plan, CARDS) and gives picture(st, t)."""
import json, math, os, sys, cv2, numpy as np
C = sys.modules['common']; from common import W, H, ss, out, lerp, k01, hx, pop, f32, B, BB
from PIL import Image, ImageDraw
sys.path.append(os.path.dirname(os.path.abspath(__file__)) + '/../../coffee-first'); import places_at as PA, OpenEXR
TAB = os.environ['TABLE']; J = json.load(open(os.environ['STATES'])); AT = J['at']; FP = H / 2 / math.tan(math.radians(25)); C.Y0 = 1732
def _set(s): s.y, s.x = np.mgrid[0:H, 0:W].astype(f32); s.tr, s.spr, s.txt, s.words = {}, {}, {}, []; [s.tr.update(json.load(open(f'{C.WK}/{f}'))) for f in os.listdir(C.WK) if f.startswith('track.')]
C.R.Set.__init__ = _set
ROOM = dict(key=('fff3e0', 1.12, (-.60, -.52, .64)), l=('ffe6c0', 1.15), r=('8fb0ff', 1.15), amb=('b4c6ff', .46), ev=1.); WHITE = (244, 245, 250)


def setup(act, cards):
    """→ DUR, HER, SPAN, CUTS, shot(t): what the common part asks of a scene.py.  cards: name → (from, to)"""
    HER = act.SHOTS; SPAN = {k: (s['a'], s['b']) for k, s in HER.items()} | cards; CUTS = sorted({*[a for a, _ in SPAN.values()], *[b for _, b in SPAN.values()], act.DUR}); return act.DUR, HER, SPAN, CUTS, lambda t: next((k for k, (a, b) in SPAN.items() if a - 1e-6 <= t < b - 1e-6), 'noir')


_m, _t, INK = {}, {}, float(os.environ.get('INK', 1.18))
def lens(a, r): n = int(math.ceil(r + 1)); y, x = np.mgrid[-n:n + 1, -n:n + 1]; k = np.clip(r + .5 - np.hypot(x, y), 0, 1); k = k * (1 + .35 * np.clip(np.hypot(x, y) / r, 0, 1) ** 4); return cv2.filter2D(a, -1, (k / k.sum()).astype(f32), borderType=cv2.BORDER_REPLICATE)
def plate(n, r):
    if (n, r) not in _m: a = np.clip(C.K.plate(f'{PA.DIR}/{n}.exr'), 0, 40); _m[n, r] = lens(a, r * a.shape[0] / (H * PA.MY))
    return _m[n, r]
def warp(img, yaw, pitch, zoom): h, w = img.shape[:2]; s = h / (H * PA.MY); M = f32([[s / zoom, 0, w / 2 - W / 2 * s / zoom + FP * s * math.tan(math.radians(yaw))], [0, s / zoom, h / 2 - H / 2 * s / zoom - FP * s * math.tan(math.radians(pitch))]]); return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
def room(yaw=0., pitch=-3.9, zoom=1.12, r=10.): v = lambda n, q=r: warp(plate(n, q), yaw, pitch, zoom); g = v('room-sign'); m = np.clip(v('room-neon', 6.)[..., 1:2] * 1.5, 0, 1); s = v('room-day') * 1.16 * hx('fffaf4') + v('room-sun', 8.) * 1.10 + g * .9; return s * (1 - m) + m * hx('1230ff') * 1.35


def drawn(key):
    """a picture of the table (1080 × 1920, linear, premultiplied), or None"""
    n = AT.get(str(key))
    if n is None: return None
    if n not in _t:
        len(_t) > 12 and _t.pop(next(iter(_t))); c = OpenEXR.File(f'{TAB}/{n}.exr').channels(); a = (c['RGBA'].pixels if 'RGBA' in c else np.dstack([c[k].pixels for k in 'RGBA'])).astype(f32); a = np.clip(a, 0, 30)
        if a.shape[1] != W: a = cv2.resize(a, (W, round(a.shape[0] * W / a.shape[1])), interpolation=cv2.INTER_CUBIC).clip(0, 30)
        if a.shape[0] < H: a = np.vstack([np.zeros((H - a.shape[0], W, 4), f32), a])
        o = a[..., 3:] = a[..., 3:].clip(0, 1); c = a[..., :3] / np.maximum(o, 1e-3); m = c.max(-1, keepdims=True); u = np.clip((m - .12) / .40, 0, 1); a[..., :3] = np.where(c < 1, c ** INK, c) * (.16 + .84 * u * u * (3 - 2 * u)) * o; _t[n] = a[-H:]                      # the film lifts the darks: the ink goes in deeper
    return _t[n]
def zoomed(a, z, cx=540., cy=1180.): return a if abs(z - 1) < 1e-4 else cv2.warpAffine(a, f32([[z, 0, cx * (1 - z)], [0, z, cy * (1 - z)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def over(s, a, g=1.): return a[..., :3] * g + s * (1 - a[..., 3:])
def stand(v, a, z=1., g=.92):
    """the things in front of her, with their shade on her"""
    if a is None: return v
    a = zoomed(a, z); e = a[..., 3]; sh = BB(e, 30)[..., None] * (1 - e[..., None]); return over(v * (1 - .22 * sh), a, g)
def onblack(v, a, n):
    """a thing on a black card: the black stays the same black"""
    if a is None: return v
    o = a[..., 3:]; return np.clip(v * (1 - o) + C.K.srgb(np.clip(C.K.curve(a[..., :3] / np.maximum(o, 1e-3) * 1.12, 1.14), 0, 1)) * o, 0, 1)
def name(st, v, t, a, z, x=235, y=1262, w=384):
    """HELLO, I AM THE good cop: it is stuck on, and goes"""
    if not a <= t < z: return v
    p = pop(t, a, 3.0, .5); q = ss(t, z - .16, z); return C.paste(v, C.sticker(st, 'HELLO, I AM THE', 'good cop', 430, ('1230ff', '4f86ff'), size=118), x - 560 * q * q, y, w * (.8 + .2 * p), roll=-5 * p - 14 * q, shadow=.34)

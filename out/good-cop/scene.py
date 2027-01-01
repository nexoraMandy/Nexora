"""GOOD COP, BAD COP: the pictures of the good cop, the black cards, and the lower half of the two of them. Run through ../mandy-series/common.py (README.md). The pictures of the bad cop come finished from cop.js; join.py puts them all in a row.
What stands on the table was drawn by table.py (light, and how much of each point is taken); here it goes between the room, her, and the film. The room is the one of ../coffee-first (places.py), the same morning."""
import json, math, os, sys, cv2, numpy as np
C = sys.modules['common']; import act, plan; from common import W, H, ss, out, lerp, k01, hx, pop, f32, B, BB
from PIL import Image, ImageDraw
sys.path.append(os.path.dirname(os.path.abspath(__file__)) + '/../coffee-first'); import places_at as PA, OpenEXR
DUR = act.DUR; HER = act.SHOTS; CARDS = dict(c1=(7.5, 9.), c2=(13.5, 15.5), x3=(22., 23.), end=(34., 35.5)); CUT = {k: s['a'] for k, s in HER.items()} | {k: a for k, (a, _) in CARDS.items()}; CUTS = sorted({*CUT.values(), *[s['b'] for s in HER.values()], DUR}); SPAN = {k: (s['a'], s['b']) for k, s in HER.items()} | CARDS
shot = lambda t: next((k for k, (a, b) in SPAN.items() if a - 1e-6 <= t < b - 1e-6), 'noir')
TAB = os.environ['TABLE']; AT = json.load(open(os.environ['STATES']))['at']; FP = H / 2 / math.tan(math.radians(25)); C.Y0 = 1732
def _set(s): s.y, s.x = np.mgrid[0:H, 0:W].astype(f32); s.tr, s.spr, s.txt, s.words = {}, {}, {}, []; [s.tr.update(json.load(open(f'{C.WK}/{f}'))) for f in os.listdir(C.WK) if f.startswith('track.')]
C.R.Set.__init__ = _set
ROOM = dict(key=('fff3e0', 1.12, (-.60, -.52, .64)), l=('ffe6c0', 1.15), r=('8fb0ff', 1.15), amb=('b4c6ff', .46), ev=1.)


# ---- the room, out of focus
_m = {}
def lens(a, r): n = int(math.ceil(r + 1)); y, x = np.mgrid[-n:n + 1, -n:n + 1]; k = np.clip(r + .5 - np.hypot(x, y), 0, 1); k = k * (1 + .35 * np.clip(np.hypot(x, y) / r, 0, 1) ** 4); return cv2.filter2D(a, -1, (k / k.sum()).astype(f32), borderType=cv2.BORDER_REPLICATE)
def plate(n, r):
    if (n, r) not in _m: a = np.clip(C.K.plate(f'{PA.DIR}/{n}.exr'), 0, 40); _m[n, r] = lens(a, r * a.shape[0] / (H * PA.MY))
    return _m[n, r]
def warp(img, yaw, pitch, zoom): h, w = img.shape[:2]; s = h / (H * PA.MY); M = f32([[s / zoom, 0, w / 2 - W / 2 * s / zoom + FP * s * math.tan(math.radians(yaw))], [0, s / zoom, h / 2 - H / 2 * s / zoom - FP * s * math.tan(math.radians(pitch))]]); return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
def room(yaw=0., pitch=0., zoom=1.12, r=10.): v = lambda n, q=r: warp(plate(n, q), yaw, pitch, zoom); g = v('room-sign'); m = np.clip(v('room-neon', 6.)[..., 1:2] * 1.5, 0, 1); s = v('room-day') * 1.16 * hx('fffaf4') + v('room-sun', 8.) * 1.10 + g * .9; return s * (1 - m) + m * hx('1230ff') * 1.35


# ---- what table.py drew
_t, INK = {}, float(os.environ.get('INK', 1.18))
def drawn(key):
    n = AT.get(key)
    if n is None: return None
    if n not in _t:
        len(_t) > 12 and _t.pop(next(iter(_t))); c = OpenEXR.File(f'{TAB}/{n}.exr').channels(); a = (c['RGBA'].pixels if 'RGBA' in c else np.dstack([c[k].pixels for k in 'RGBA'])).astype(f32); a = np.clip(a, 0, 30)
        if a.shape[1] != W: a = cv2.resize(a, (W, round(a.shape[0] * W / a.shape[1])), interpolation=cv2.INTER_CUBIC).clip(0, 30)
        if a.shape[0] < H: a = np.vstack([np.zeros((H - a.shape[0], W, 4), f32), a])
        o = a[..., 3:] = a[..., 3:].clip(0, 1); c = a[..., :3] / np.maximum(o, 1e-3); m = c.max(-1, keepdims=True); u = np.clip((m - .12) / .40, 0, 1); a[..., :3] = np.where(c < 1, c ** INK, c) * (.16 + .84 * u * u * (3 - 2 * u)) * o; _t[n] = a[-H:]                      # the film lifts the darks: the ink of the whale goes in deeper
    return _t[n]
def zoomed(a, z, cx=540., cy=1180.): return a if abs(z - 1) < 1e-4 else cv2.warpAffine(a, f32([[z, 0, cx * (1 - z)], [0, z, cy * (1 - z)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def over(s, a, g=1.): return a[..., :3] * g + s * (1 - a[..., 3:])
def smear(a, dx, dy):
    """moving fast: along (dx, dy), in pixels"""
    L = int(min(260, math.hypot(dx, dy)))
    if L < 4: return a
    k = np.zeros((L | 1, L | 1), f32); c = L // 2; u = np.array([dx, dy]) / math.hypot(dx, dy) * (c - .5); cv2.line(k, (int(round(c - u[0])), int(round(c - u[1]))), (int(round(c + u[0])), int(round(c + u[1]))), 1., 1, cv2.LINE_AA); return cv2.filter2D(a, -1, k / k.sum())
def flying(t):
    f = plan.flight(t)
    if not f: return None, 0
    n = int(round(t * 30)); a = drawn(f'f{n}'); g = plan.flight(t + .008) or f; d = 15 * 2.352; px = lambda p: np.array([p[0], p[1]]) / (d - p[2]) * H / 2 / math.tan(math.radians(12)); v = (px(g[0]) - px(f[0])) * (1 if g is not f else 0); return (None if a is None else smear(a, v[0] * 1.1, -v[1] * 1.1)), f[1]


# ---- money: it falls from the other half
GOLD = f32([.98, .70, .40])
R_ = np.random.default_rng(21); COIN = [(27.0 + .5 * 0 + abs(R_.normal(0, .9)) + (i > 40) * R_.uniform(.2, 3.2), R_.uniform(40, 1040), R_.uniform(.55, 1.45), R_.integers(0, 20), R_.uniform(14, 34) * R_.choice([-1, 1]), R_.normal(0, 60)) for i in range(64)]
def money(v_, t, front):
    """in linear light; each one a turn of the same coin"""
    for a, x, z, p, w, vx in COIN:
        u = t - a
        if u < 0 or (z > 1.0) != front: continue
        y = 960 - 90 * z + 260 * u * z + 1500 * z * u * u
        if y > 2050: continue
        i = int(p + w * u) % 20; k = f'coin{i:02d}'
        if k not in _m: c = OpenEXR.File(f'{TAB}/{k}.exr').channels(); _m[k] = (c['RGBA'].pixels if 'RGBA' in c else np.dstack([c[q].pixels for q in 'RGBA'])).astype(f32).clip(0, 20)
        s = int(150 * z); c = cv2.resize(_m[k], (s, s), interpolation=cv2.INTER_AREA if s < 240 else cv2.INTER_LINEAR); L = int((260 * z + 3000 * z * u) / 60 * .9) | 1; c = cv2.copyMakeBorder(c, L, L, 12, 12, cv2.BORDER_CONSTANT); c = cv2.blur(c, (1, L)) if L > 3 else c; c = cv2.GaussianBlur(c, (0, 0), 2.6 if z > 1.0 and z > 1.3 else 1.6 if not front else .6); h, w_ = c.shape[:2]; x0, y0 = int(x + vx * u - w_ / 2), int(y - h / 2); xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w_), min(H, y0 + h)
        if xa < xb and ya < yb: q = c[ya - y0:yb - y0, xa - x0:xb - x0]; v_[ya:yb, xa:xb] = q[..., :3] * GOLD + v_[ya:yb, xa:xb] * (1 - q[..., 3:])
    return v_


# ---- a card that the whale goes through: it takes the words with it
def standby(t):
    F = C.font('bc600', 86); say = 'please stand by.'; w = [F.getlength(c) for c in say]; x = (W - sum(w)) / 2; im = Image.new('RGBA', (W, H), (4, 4, 6, 255)); f = lambda q: (-7.5 + 15 * (q - 22.22) / .72) / (15 * 2.352 - 4) * H / 2 / math.tan(math.radians(12)) + W / 2
    for i, c in enumerate(say):
        cx = x + w[i] / 2; x += w[i]; hit = 22.22 + .72 * ((cx - W / 2) * (15 * 2.352 - 4) * 2 * math.tan(math.radians(12)) / H + 7.5) / 15 - .10; u = max(0., t - hit); r = np.random.default_rng(i * 5 + 2); L = Image.new('RGBA', (150, 150), (255, 255, 255, 0)); ImageDraw.Draw(L).text((75, 75), c, font=F, fill=(255, 255, 255, 255), anchor='mm'); a = r.uniform(-900, 900) * u; L = L.rotate(a, resample=Image.BICUBIC); px, py = cx + (520 + r.uniform(-120, 420)) * u, 940 + r.uniform(-1500, -350) * u + 2600 * u * u; im.alpha_composite(L, (int(np.clip(px - 75, 0, W - 150)), int(np.clip(py - 75, 0, H - 150)))) if -100 < px < W + 60 and -60 < py < H + 60 and u < .9 else None
    return np.asarray(im)[..., :3].astype(f32) / 255


def picture(st, t):
    k = shot(t); n = int(round(t * 30)); w_ = (244, 245, 250)
    if k == 'noir': return np.zeros((H, W, 3), f32)                                # the other one's: join.py has it
    if k == 'c1': return C.card([(7.5, 'he says he was swimming.', 940, w_, 86)], t)
    if k == 'c2': return C.card([(13.5, 'hour three.', 880, w_, 86), (14.5, 'he wants his lawyer.', 990, w_, 86)], t)
    if k == 'end': return C.card([(34., "she's the good one.", 940, w_, 86)], t)
    if k == 'x3':
        v = standby(t); a, _ = flying(t)
        if a is not None: o = a[..., 3:]; v = v * (1 - o) + C.K.srgb(np.clip(C.K.curve(a[..., :3] / np.maximum(o, 1e-3) * 1.12, 1.14), 0, 1)) * o                # the black stays the same black
        return np.clip(v + C.K.grain((H, W), n) * .008, 0, 1)
    a0, b0 = SPAN[k]; u = (t - a0) / (b0 - a0); z = 1 + .035 * u; cz = dict(r1=(0., -3.9), r2=(1.2, -3.9), r3=(-.8, -3.9), r4=(.6, -3.9), x2=(0., -3.6), s2=(0., 12.), r5=(-2.4, -3.2))[k]; s = room(cz[0], cz[1], 1.14 * z); q = st.tr[str(int(round(t * C.FPS)))]
    fl, front = flying(t)
    if fl is not None and not front: s = over(s, fl)
    if k == 's2': s = money(s, t, False)
    v = C.her(st, t, s, ROOM); a = drawn(f't{n}')
    if a is not None: a = zoomed(a, z); edge = a[..., 3]; sh = BB(edge, 30)[..., None] * (1 - edge[..., None]); v = v * (1 - .22 * sh); v = over(v, a, .92)
    if fl is not None and front: v = over(v, fl)
    if k == 's2': v = money(v, t, True)
    if k == 'r4' and plan.POP <= t < plan.POP + .10: v = v * 1.06
    v = C.film(st, v, t, day=True)
    if k == 'r1' and t > .92: p = pop(t, .95, 3.0, .5); v = C.paste(v, C.sticker(st, 'HELLO, I AM THE', 'good cop', 430, ('1230ff', '4f86ff'), size=118), 262, 1262, 430 * (.8 + .2 * p), roll=-5 * p, shadow=.34)
    return C.words(st, v, t, CUTS)

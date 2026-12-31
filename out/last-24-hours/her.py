"""Mandy in the light of the fireworks: the pictures of mandy/act.py (cut out, even light) → lit by the shells of data/sky.json, from the side each one bursts on, and with their spark in her eyes.
    SERIES=…/mandy-series python3 her.py part i n         $NXV_OUT/f/0000.png → $NXV_WORK/her/0000.webp      python3 her.py still OUT.jpg 1.0 4.1 …"""
import json, math, os, pathlib, sys
import cv2, numpy as np
D = pathlib.Path(__file__).resolve().parent; S_ = os.environ['SERIES']; sys.path[:0] = [S_, S_ + '/../mandy-set']; import look as K, fast
f32 = np.float32; cv2.setNumThreads(1); H, W, FPS = 1080, 1920, 60; K.H, K.W = H, W; OUT = os.environ['NXV_OUT']; SKY = json.loads(pathlib.Path(os.environ.get('SKY', D / 'data/sky.json')).read_text())
_q = np.arange(65536) / 65535; _l = np.where(_q <= .04045, _q / 12.92, ((_q + .055) / 1.055) ** 2.4).astype(f32); _s = np.where(_q <= .0031308, _q * 12.92, 1.055 * np.maximum(_q, 1e-9) ** (1 / 2.4) - .055).astype(f32); at = lambda t: lambda c: t.take((np.clip(c, 0, 1) * 65535 + .5).astype(np.uint16)); K.lin, K.srgb = at(_l), at(_s)
hexv = lambda h: K.hx(h.lstrip('#')); tohex = lambda v: ''.join(f'{int(round(float(np.clip(x, 0, 1)) * 255)):02x}' for x in _s.take((np.clip(v, 0, 1) * 65535).astype(int))); PORES = K.B(np.random.default_rng(5).normal(0, 1, (H, W)).astype(f32), 1.1) * 2.6


def lights(t):
    """what comes from the left, from the right and from the front: colour (linear) and power"""
    l, r, f = np.zeros(3), np.zeros(3), np.zeros(3)
    for s in SKY:
        u = t - s['t']
        if u < 0 or u > 2.6: continue
        e = (math.exp(-u * 3.0) + .16 * math.exp(-u * 1.1)) * min(1., s['r'] / 380) * (1.5 if s['kind'] == 'willow' else 1.); c = hexv(s['q']) * .8 + hexv(s['q2']) * .2; c = c / max(c.max(), 1e-3); k = np.clip((s['x'] - 900) / 900, 0, 1); l += c * e * (1 - k); r += c * e * k; f += (c * .30 + np.array([.80, .74, .70]) * .70) * e * .50      # on her face mostly their light, little of their colour: green and red skin looked ill
    return l, r, f


def shut(a, r=75):
    """the corner where the hair meets the neck is closed for the lights only: their edge was falling on her jaw"""
    e = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (r // 3 | 1, r // 3 | 1)); o = cv2.morphologyEx(cv2.resize(a, (W // 3, H // 3), interpolation=cv2.INTER_AREA), cv2.MORPH_CLOSE, e); o = K.B(cv2.resize(o, (W, H)), 2.); return np.ascontiguousarray(np.maximum(a, o)).astype(f32)


def one(n):
    t = n / FPS; h = cv2.cvtColor(cv2.imread(f'{OUT}/f/{n:04d}.png', cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA).astype(f32) / 255; a, c = np.ascontiguousarray(h[..., 3]), np.ascontiguousarray(h[..., :3]); l, r, f = lights(t); base = hexv('7f9bff')
    up = lambda v, lo: (lambda m: (tohex(v / m), float(m)))(max(float(v.max()), lo))
    kl, kr = up(l * 3.0 + base * .8, .05), up(r * 3.0 + base * .8, .05); fr = np.array([1., .93, .90]) * .54 + f * .80; fr[...] = np.minimum(fr, 1.35); m = float(fr.max()); amb = hexv('2438b8') * .55 + f * .30; ma = float(amb.max())
    S = dict(key=(tohex(fr / m), m, (-.45 if l.sum() > r.sum() else -.15, -.62, .64)), l=kl, r=kr, amb=(tohex(amb / ma), ma * .62)); p, sk = fast.light(K, c, shut(a), S); K.H = H; p = [p[i] * (1 + .035 * PORES * sk) for i in range(3)]
    q = cv2.split(c); cl = K.B(np.clip((q[2] - np.maximum(q[0], q[1]) - .08) / .14, 0, 1), 1.) * a; g = np.maximum(np.maximum(p[0], p[1]), p[2]); p = [p[i] * (1 - cl) + cl * (p[i] * .80 / (1 + .75 * g) + g * (.030, .058, .035)[i]) for i in range(3)]      # wool, not paint
    y = np.linspace(0, 1, H, dtype=f32)[:, None]; dn = 1 - .62 * np.clip((y - .60) / .40, 0, 1) ** 1.2; p = np.dstack([x * dn for x in p]).astype(f32)
    p = eyes(p, n, t); al = np.clip((K.B(a, .8) - .12) / .80, 0, 1); rim = np.clip(1 - K.B(shut(a), 7), 0, 1) * al; p += rim[..., None] * (f * .9 + base * .12).astype(f32)      # the sky comes round her edge
    v = K.srgb(K.curve(p * 1.18, 1.10)); return np.dstack([v, al])


TR = {}
def eyes(p, n, t):
    """the shells that are in front of her are two small lights in each eye"""
    if not TR: TR.update(json.load(open(f'{OUT}/eyes.json')) if os.path.exists(f'{OUT}/eyes.json') else {'none': 1})
    q = TR.get(str(n))
    if not q: return p
    pw = lambda s, u: min(1., u / .05) * math.exp(-u * 2.2) * 1.5; on = [(s, t - s['t']) for s in SKY if 0 < t - s['t'] < 1.5 and s['r'] >= 250]; much = min(1., 1.25 / max(1e-6, sum(pw(s, u) for s, u in on)))      # many at once: small lights, never white eyes
    for s, u in on:
        e = pw(s, u) * much; c = hexv(s['q']) * .5 + .5
        for x, y, R, o in q:
            if o < .3: continue
            X, Y = x + (s['x'] - 960) / 960 * R * .42, y - R * .34 + (s['y'] - 230) / 300 * R * .2; r = R * (.10 + .16 * min(1., u * 2)); x0, x1, y0, y1 = int(X - R), int(X + R) + 1, int(Y - R), int(Y + R) + 1; yy, xx = np.mgrid[y0:y1, x0:x1].astype(f32); d = np.hypot(xx - X, yy - Y); an = np.arctan2(yy - Y, xx - X); g = np.exp(-(d / (r * .55)) ** 2) + .7 * np.exp(-((d - r) / (r * .35)) ** 2) * (.5 + .5 * np.cos(an * 9)) ** 2; p[y0:y1, x0:x1] += (g * e * o)[..., None].astype(f32) * c.astype(f32)
    return p


if __name__ == '__main__':
    O = pathlib.Path(os.environ['NXV_WORK']) / os.environ.get('HER', 'her'); O.mkdir(parents=True, exist_ok=True)
    if sys.argv[1] == 'part':
        for n in range(810)[int(sys.argv[2])::int(sys.argv[3])]:
            f = O / f'{n:04d}.webp'
            if f.exists() or not os.path.exists(f'{OUT}/f/{n:04d}.png'): continue
            v = (one(n) * 255 + .5).astype(np.uint8); cv2.imwrite(str(f) + '.tmp.webp', cv2.cvtColor(v, cv2.COLOR_RGBA2BGRA), [cv2.IMWRITE_WEBP_QUALITY, 95]); os.rename(str(f) + '.tmp.webp', f)
    else:
        I = []
        for t in map(float, sys.argv[3:]): v = one(int(round(t * FPS))); I.append(cv2.resize(v[..., :3] * v[..., 3:] + f32([.03, .05, .18]) * (1 - v[..., 3:]), (960, 540), interpolation=cv2.INTER_AREA))
        o = np.vstack([np.hstack(I[i:i + 2] + [np.zeros((540, 960, 3), f32)] * (2 - len(I[i:i + 2]))) for i in range(0, len(I), 2)]); cv2.imwrite(sys.argv[2], (np.clip(o, 0, 1) * 255).astype(np.uint8)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 92])

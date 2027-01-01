"""Mandy in the light of the site: her pictures (cut out, even light: ../mandy-presents/film.py with ACT = mandy/) → the warm spotlight of the page in front, its cobalt on both edges, and what happens on the screen: the colour of each card that passes, red when $KIT falls, green at every check, gold at the find.
    SERIES=…/mandy-series python3 her.py part i n         $NXV_OUT/f/0000.png → $NXV_WORK/her/0000.webp      python3 her.py still OUT.jpg 1.0 14.1 …"""
import json, math, os, pathlib, sys
import cv2, numpy as np
D = pathlib.Path(__file__).resolve().parent; S_ = os.environ['SERIES']; sys.path[:0] = [S_, S_ + '/../mandy-set']; import look as K, fast
f32 = np.float32; cv2.setNumThreads(1); H, W, FPS = 1080, 1920, 60; K.H, K.W = H, W; OUT = os.environ['NXV_OUT']; F = json.loads((D / 'data/film.json').read_text())
_q = np.arange(65536) / 65535; _l = np.where(_q <= .04045, _q / 12.92, ((_q + .055) / 1.055) ** 2.4).astype(f32); _s = np.where(_q <= .0031308, _q * 12.92, 1.055 * np.maximum(_q, 1e-9) ** (1 / 2.4) - .055).astype(f32); tab = lambda t: lambda c: t.take((np.clip(c, 0, 1) * 65535 + .5).astype(np.uint16)); K.lin, K.srgb = tab(_l), tab(_s)
hx = lambda h: K.hx(h.lstrip('#')); tohex = lambda v: ''.join(f'{int(round(float(np.clip(x, 0, 1)) * 255)):02x}' for x in _s.take((np.clip(v, 0, 1) * 65535).astype(int))); PORES = K.B(np.random.default_rng(5).normal(0, 1, (H, W)).astype(f32), 1.1) * 2.6
NET = dict(robinhood='31ce81', base='4f6dff', ink='9a6bff'); COB, GOLD, GREEN, RED = '7f9bff', 'ffc766', '5fe3a1', 'ff5a52'
# (second, from the left or from the right, colour, how strong, how long it takes to go)
HIT = [(i * .5, 'l', NET[r['net']], 1.0, 1.5) for i, r in enumerate(F['up'][:3])] + [(13.5 + .5 * i if i < 8 else 17.25 + .25 * (i - 8), 'r' if i % 2 else 'l', NET[r['net']], 1.15, .55) for i, r in enumerate(F['up'][3:21])] + [(19.4, s, GOLD, .9, 1.2) for s in 'lr']
HIT += [(22.9, 'l', RED, 1.7, 1.5), (24.55, 'l', GOLD, .8, 2.2)] + [(t, 'r', GREEN, 1.25, .95) for t in (40.0, 41.5, 43.05, 45.0, 47.35, 49.85)] + [(54.95, 'r', RED, 1.35, 1.1)] + [(61.7, 'l', GOLD, 1.0, 2.6)]
E_ = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (91, 91))


def whole(a):
    """for the light there is no hole between her hair and her shoulder: a light from the side painted her jaw there"""
    s = cv2.resize(a, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA); p = cv2.copyMakeBorder((s * 255 + .5).astype(np.uint8), 60, 60, 60, 60, cv2.BORDER_REPLICATE); q = cv2.erode(cv2.morphologyEx(p, cv2.MORPH_CLOSE, E_), np.ones((5, 5), np.uint8))[60:-60, 60:-60].astype(f32) / 255
    return np.ascontiguousarray(np.maximum(a, cv2.resize(q, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_LINEAR)).astype(f32))


def lights(t):
    o = dict(l=hx(COB) * .85, r=hx(COB) * .85, f=np.zeros(3))
    for a, s, q, p, d in HIT:
        u = t - a
        if -.10 < u < d * 4: e = p * min(1., (u + .10) / .12) * math.exp(-max(0., u) / d * 1.5); c = hx(q); o[s] = o[s] * (1 - .55 * min(1., e)) + c * e * 1.05; o['f'] += (c * .25 + np.array([.80, .74, .70]) * .75 * c.max()) * e * .07
    return o['l'], o['r'], o['f']


def one(n):
    t = n / FPS; h = cv2.cvtColor(cv2.imread(f'{OUT}/f/{n:04d}.png', cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA).astype(f32) / 255; a, c = np.ascontiguousarray(h[..., 3]), np.ascontiguousarray(h[..., :3]); l, r, f = lights(t); w = whole(a); up = lambda v: (tohex(v / v.max()), float(v.max()))
    fr = np.array([1., .945, .885]) * .93 + f; am = hx('2a45ff') * .30; S = dict(key=(tohex(fr / fr.max()), float(fr.max()), (-.30 if t > 36 and t < 57 else -.40, -.58, .70)), l=up(l * 1.75), r=up(r * 1.75), amb=up(am)); p, sk = fast.light(K, c, w, S); K.H = H; p = [p[i] * (1 + .030 * PORES * sk) for i in range(3)]
    q = cv2.split(c); cl = K.B(np.clip((q[2] - np.maximum(q[0], q[1]) - .08) / .14, 0, 1), 1.) * a; g = np.maximum(np.maximum(p[0], p[1]), p[2]); p = [p[i] * (1 - cl) + cl * (p[i] * .92 / (1 + .55 * g)) for i in range(3)]      # wool, not paint
    y = np.linspace(0, 1, H, dtype=f32)[:, None]; dn = 1 - .55 * np.clip((y - .64) / .36, 0, 1) ** 1.3; p = np.dstack([x * dn for x in p]).astype(f32); al = np.clip((K.B(a, .8) - .12) / .80, 0, 1)
    x = np.linspace(0, 1, W, dtype=f32)[None, :, None]; rim = (np.clip(1 - K.B(w, 7), 0, 1) * al)[..., None]; p += rim * ((1 - x) * l.astype(f32) + x * r.astype(f32)) * .22                                    # the page comes round her edge
    v = K.srgb(K.curve(p * 1.12, 1.10)); v = np.clip(cv2.addWeighted(v, 1.22, K.B(v, 1.3), -.22, 0), 0, 1); return np.dstack([v, al])


if __name__ == '__main__':
    O = pathlib.Path(os.environ['NXV_WORK']) / os.environ.get('HER', 'her'); O.mkdir(parents=True, exist_ok=True)
    if sys.argv[1] == 'part':
        for n in range(4080)[int(sys.argv[2])::int(sys.argv[3])]:
            f = O / f'{n:04d}.webp'
            if f.exists() or not os.path.exists(f'{OUT}/f/{n:04d}.png'): continue
            v = (one(n) * 255 + .5).astype(np.uint8); cv2.imwrite(str(f) + '.tmp.webp', cv2.cvtColor(v, cv2.COLOR_RGBA2BGRA), [cv2.IMWRITE_WEBP_QUALITY, 95]); os.rename(str(f) + '.tmp.webp', f)
    else:
        I = []
        for t in map(float, sys.argv[3:]): v = one(int(round(t * FPS))); I.append(cv2.resize(v[..., :3] * v[..., 3:] + f32([.03, .05, .18]) * (1 - v[..., 3:]), (960, 540), interpolation=cv2.INTER_AREA))
        o = np.vstack([np.hstack(I[i:i + 2] + [np.zeros((540, 960, 3), f32)] * (2 - len(I[i:i + 2]))) for i in range(0, len(I), 2)]); cv2.imwrite(sys.argv[2], (np.clip(o, 0, 1) * 255).astype(np.uint8)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 92])

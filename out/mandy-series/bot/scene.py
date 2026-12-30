"""MANDY ON TELEGRAM: what is seen at the second t. Her and her places are drawn here; the phone, the nine filters and the charts come ready from ui/rec.js (WORK/ov), and her face for the round messages is made here first:
    python scene.py WORK pip i n        → WORK/pip/NNNN.jpg, thirty a second, before ui/rec.js"""
import os, sys
if __name__ == '__main__': D_ = os.path.dirname(os.path.abspath(__file__)); WK_, CMD = sys.argv[1], sys.argv[2:]; sys.argv = ['common', D_, WK_]; sys.path[:0] = [D_ + '/..', D_, D_ + '/../../mandy-presents']; import common; sys.modules['common'] = common
C = sys.modules['common']; import act; import cv2, numpy as np; from common import W, H, ss, out, lerp, k01, hx, pop, f32
DUR = act.DUR; HER = act.SHOTS; ROUNDS = ('pa', 'pb', 'pd', 'pe', 'pf')
# the places in between where she is not, or only in the round message
CUT = {k: s['a'] for k, s in act.SHOTS.items() if k not in ROUNDS} | dict(rain=4., nine=7., wait=19., bell=25.25, two=31.5, out=41., you=48., end=67.); shot = lambda t: max((k for k in CUT if CUT[k] <= t + 1e-6), key=lambda k: CUT[k])
HER = {k: v for k, v in HER.items() if k not in ROUNDS}; JUMP = [2., 5.62, 16.5, 29., 36.75, 40.5, 58.5, 63.5]; CUTS = sorted([*CUT.values(), *JUMP, DUR])
CA = '0xe3dc40f3951b4a4079ec689e6e59e57be2707fd6'
C.WALLS['amber'] = (('ff8a00', .95), ('ffe0a6', 1.)); C.S_['amber'] = dict(key=('fffaf0', 1.02, (-.55, -.5, .7)), l=('ffb13d', 1.4), r=('ffd9a0', 1.4), amb=('ff8a00', .26), ev=1.)
LIT = lambda c: C.S_['blue' if c == 'night' else c]


def wall(st, t, L, z=.97, ring=1.):
    """the paper wall, and the seconds where its colour changes. L: [(second, colour)…]"""
    i = max(j for j, (a, _) in enumerate(L) if a <= t + 1e-6); a, c = L[i]
    if i == 0 or t > a + .5: return C.studio(st, t, c, z, ring=ring), LIT(c)
    b = L[i - 1][1]; return C.studio(st, t, c, z, was=b, at=a, ring=ring), C.mix(LIT(b), LIT(c), ss(t, a, a + .2))


def layer(v, t, sway=True):
    """the picture of ui/rec.js on top, with the grain of the film"""
    p = f'{C.WK}/ov/{int(round(t * C.FPS)):04d}.png'; o = cv2.imread(p, cv2.IMREAD_UNCHANGED)
    if o is None: raise FileNotFoundError(p)
    a = o[..., 3:].astype(f32) / 255; g = C.K.grain((H, W), int(round(t * C.FPS))) * .008; return np.clip(v * (1 - a) + (o[..., 2::-1].astype(f32) / 255 + g) * a, 0, 1)


def soft(st, key, make):
    """a place without her does not move: it is made once"""
    if key not in st.st: st.st[key] = make()
    return st.st[key]


def picture(st, t):
    k = shot(t); a = CUT[k]
    C.Y0 = 1668 if k in ('aa', 'ag', 'aj') else 1540 if k in ('ab', 'ah') else 1486                                      # with the phone in front of her the words go under what the phone says
    if k == 'end':
        L = [(67, 'Mandy', 470, '0e1a5e', 210, 'bc700'), (67.25, 'on Telegram', 640, '1230ff', 170, 'bc700'), (67.5, 'coming soon', 790, '5a668e', 80, 'bc600'), (68, '$NEXORA', 1010, '1230ff', 110, 'bc700')] + [(68.125 + .125 * i, CA[14 * i:14 * i + 14], 1130 + 104 * i, '0e1a5e', 108, 'bc700') for i in range(3)] + [(68.75, 'a demo of how it will work. not advice', 1470, '5a668e', 50, 'bc600')]
        return C.words(st, C.page(L, t), t, CUTS)
    if k in ('rain', 'nine', 'wait', 'bell', 'two', 'out', 'you'):                             # the wall, out of focus, and what is on it
        L = dict(rain=[(4., 'blue'), (5.62, 'red')], nine=[(7., 'night'), (13.72, 'green')], wait=[(19., 'night')], bell=[(25.25, 'night'), (25.98, 'blue')], two=[(31.5, 'blue'), (32.12, 'green')], out=[(41., 'red')], you=[(48., 'blue'), (52.44, 'night'), (56., 'green')])[k]; i = max(j for j, (b, _) in enumerate(L) if b <= t + 1e-6); g = 0. if k in ('nine', 'wait') else 1.                # words stand where the ring would be
        if i and t < L[i][0] + .5: s = wall(st, t, L, ring=g)[0]; v = C.film(st, s, t)
        else: v = soft(st, ('w', L[i][1], g), lambda: C.film(st, C.studio(st, 0., L[i][1], .97, ring=g), 0.)); v = np.clip(v + C.K.grain((H, W), int(round(t * C.FPS))) * .010, 0, 1)
        return C.words(st, layer(v, t), t, CUTS)
    z = 1.12 + .012 * np.sin(t * .5) + .09 * any(p <= t < q for p, q in ((2., 4.), (16.5, 19.), (36.75, 38.), (58.5, 61.)))
    if k in ('aa', 'ab', 'ae', 'ag', 'ah', 'aj'):
        lamp = 1 - .78 * ss(t, 36.0, 36.9) if k == 'ae' else 1.; s = C.room(st, t, z, dx=dict(aa=0, ab=8, ae=-8, ag=6, ah=-10, aj=0)[k], lamp=lamp); S = C.DAY if lamp == 1 else C.mix(C.DAY, 'blue', (1 - lamp) * .9)
        if k == 'ae': S = {**S, 'ev': S['ev'] * lerp(1., .92, (1 - lamp))}
    elif k == 'ac': s = C.studio(st, t, 'night', .97); S = C.S_['blue']
    elif k == 'ad': s, S = wall(st, t, [(28., 'blue'), (28.9, 'ink'), (29.75, 'green'), (30.6, 'amber')], .97 + .01 * (t - a))
    elif k == 'af': st.nm = (232, 128); s = C.studio(st, t, 'red', .97 + .012 * (t - a), word='OUT', a=40.62); st.nm = None; S = C.S_['red']
    elif k == 'ai': s = C.studio(st, t, 'blue', .97 + .008 * (t - a)); S = C.S_['blue']
    v = C.film(st, C.her(st, t, s, S), t)
    if k == 'ah': v = C.confetti(v, t, 58.5, n=64)
    return C.words(st, layer(v, t), t, CUTS)


def round_(st, t, n=2):
    """her face alone, in the round message"""
    c, x, y = act.ROUND[0], *act.CAM['pd'][0][2:]; z = 1.12 + .012 * np.sin(t * .5); v = C.film(st, C.her(st, t, C.room(st, t, z), C.DAY), t); r = 455; y = 770; q = v[y - r:y + r, x - r:x + r]; return cv2.resize(q, (520, 520), interpolation=cv2.INTER_AREA)


if __name__ == '__main__':
    st = C.Set(); i, n = int(CMD[1]), int(CMD[2]); os.makedirs(C.WK + '/pip', exist_ok=True); F = [f for k in ROUNDS for f in range(act.first(k), act.first(k) + act.count(k)) if f % 2 == 0]
    for f in F[i::n]:
        p = f'{C.WK}/pip/{f:04d}.jpg'
        if os.path.exists(p) or not os.path.exists(f'{C.WK}/f/{f:04d}.png'): continue
        cv2.imwrite(p + '.tmp.jpg', (round_(st, f / C.FPS)[..., ::-1] * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95]); os.rename(p + '.tmp.jpg', p)

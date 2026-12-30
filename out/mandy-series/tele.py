"""What the films about the bot share: the wall behind the phone, the drawn layer (ui/rec.js → WORK/ov), her cut out of the film before (REUSE), the last page."""
import json, os, sys, cv2, numpy as np
C = sys.modules['common']; W, H, f32 = C.W, C.H, C.f32; CA = '0xe3dc40f3951b4a4079ec689e6e59e57be2707fd6'
C.WALLS['amber'] = (('ff8a00', .95), ('ffe0a6', 1.)); C.S_['amber'] = dict(key=('fffaf0', 1.02, (-.55, -.5, .7)), l=('ffb13d', 1.4), r=('ffd9a0', 1.4), amb=('ff8a00', .26), ev=1.)
LIT = lambda c: C.S_['blue' if c == 'night' else c]


def wall(st, t, L, z=.97, ring=1.):
    """the paper wall, and the seconds where its colour changes. L: [(second, colour)…]"""
    i = max(j for j, (a, _) in enumerate(L) if a <= t + 1e-6); a, c = L[i]
    if i == 0 or t > a + .5: return C.studio(st, t, c, z, ring=ring), LIT(c)
    b = L[i - 1][1]; return C.studio(st, t, c, z, was=b, at=a, ring=ring), C.mix(LIT(b), LIT(c), C.ss(t, a, a + .2))


def empty(st, t, L, ring=1.):
    """the wall with nobody in front of it: made once, only the grain moves"""
    i = max(j for j, (a, _) in enumerate(L) if a <= t + 1e-6)
    if i and t < L[i][0] + .5: return C.film(st, wall(st, t, L, ring=ring)[0], t)
    k = ('wall', L[i][1], ring)
    if k not in st.st: st.st[k] = C.film(st, C.studio(st, 0., L[i][1], .97, ring=ring), 0.)
    return np.clip(st.st[k] + C.K.grain((H, W), int(round(t * C.FPS))) * .010, 0, 1)


def layer(v, t):
    p = f'{C.WK}/ov/{int(round(t * C.FPS)):04d}.png'; o = cv2.imread(p, cv2.IMREAD_UNCHANGED)
    if o is None: raise FileNotFoundError(p)
    a = o[..., 3:].astype(f32) / 255; g = C.K.grain((H, W), int(round(t * C.FPS))) * .008; return np.clip(v * (1 - a) + (o[..., 2::-1].astype(f32) / 255 + g) * a, 0, 1)


def end(t, a, foot='a demo of how it will work. not advice'):
    return C.page([(a, 'Mandy', 470, '0e1a5e', 210, 'bc700'), (a + .25, 'on Telegram', 640, '1230ff', 170, 'bc700'), (a + .5, 'coming soon', 790, '5a668e', 80, 'bc600'), (a + .75, '$NEXORA', 1010, '1230ff', 110, 'bc700')] + [(a + .875 + .125 * i, CA[14 * i:14 * i + 14], 1130 + 104 * i, '0e1a5e', 108, 'bc700') for i in range(3)] + [(a + 1.25, foot, 1470, '5a668e', 50, 'bc600')], t)


def reuse(act, old):
    """her cut-outs of another film take their new numbers in WORK/f.   python common.py is not needed: python tele.py EPISODE WORK OLD_WORK"""
    T = {}; new = {}
    for p in ('b07', 'b04', 'b05'):
        if os.path.exists(f'{old}/track.{p}.json'): T.update(json.load(open(f'{old}/track.{p}.json')))
    os.makedirs(C.WK + '/f', exist_ok=True)
    for k, (a, z, o, _) in act.REUSE.items():
        for f in range(int(round((z - a) * 60))):
            n, m = int(round(a * 60)) + f, int(round(o * 60)) + f; q = f'{C.WK}/f/{n:04d}.png'; os.path.lexists(q) and os.remove(q); os.symlink(os.path.realpath(f'{old}/f/{m:04d}.png'), q); new[str(n)] = T[str(m)]
    json.dump(new, open(C.WK + '/track.reuse.json', 'w')); print(len(new), 'pictures of her from', old)

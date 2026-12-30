"""YOU ASKED: what is seen at the second t. The questions are paper that falls into the picture; two of the answers are in another place."""
import sys
C = sys.modules['common']; import act; import numpy as np; from common import W, H, ss, out, lerp, k01, hx, pop
DUR = act.DUR; CUT = {k: s['a'] for k, s in act.SHOTS.items()} | dict(end=24.); shot = lambda t: max((k for k in CUT if CUT[k] <= t + 1e-6), key=lambda k: CUT[k]); HER = act.SHOTS; JUMP = [2.5, 8., 19.5, 20.75, 23.]
CUTS = sorted([*CUT.values(), *JUMP, DUR]); BLUE = 1.70
ASK = [(.40, 1.001, 'Ask me anything', 'type something...', ('1230ff', '4f86ff'), .20), (1., 4.5, 'YOU ASKED', 'favorite color?', ('1230ff', '4f86ff'), 0.), (4.5, 10., 'YOU ASKED', 'are you single?', ('ff2f7d', 'ff8a5c'), 0.), (10., 11., 'YOU ASKED', 'perfect date?', ('7a2bff', 'ff5fb0'), 0.),
       (14., 15., 'YOU ASKED', 'and what ruins it?', ('7a2bff', 'ff5fb0'), 0.), (17., 22., 'YOU ASKED', 'any trading advice?', ('0b8f5a', '39d98a'), 0.), (22., 24., 'YOU ASKED', 'are you real?', ('0e1a5e', '1230ff'), 0.)]


near = lambda t: any(a <= t < b for a, b in ((8., 10.), (19.5, 20.75), (23., 24.)))                          # she comes nearer: the paper makes room for her chin


def questions(st, v, t):
    for i, (a, z, h, b, c, l) in enumerate(ASK):
        if a <= t < z - 1e-6 and not (i == 0 and t >= 1.):
            s = C.sticker(st, h, b, 720 if len(b) < 16 else 800, c, ink='9aa4c8' if i == 0 else '0e1a5e'); u = pop(t, a - .06, 2.6, .52); r = (-3.5, 3., -2.5, 3., -3., 2.5, -3.)[i]; hold = max(0., t - a); x = W / 2 + 4 * np.sin(hold * 1.1 + i)
            v = C.paste(v, s, x, 1262 + 52 * near(t) - 40 * (1 - min(u, 1.)) + 3 * np.sin(hold * 1.7), s.shape[1] * (.80 + .20 * u), roll=r * u + .5 * np.sin(hold * .9), al=k01(t, a - .04, a + .05), shadow=.36)
    return v


def picture(st, t):
    k = shot(t)
    if k == 'end': return C.card([(24., 'next question.', 940, (242, 244, 250), 96)], t)
    if k == 'fa': s = C.files(st, t, 1.02 + .02 * (t - 11) / 3); S = C.FILES
    elif k == 'fb': s = C.studio(st, t, 'red', .96 + .02 * (t - 15) / 2, word='RED FLAG', a=15.02, e=99., size=None); S = C.S_['red']
    else:
        z = 1.12 + .012 * np.sin(t * .5); z += .10 * any(a <= t < b for a, b in ((2.5, 4.5), (8., 10.), (19.5, 20.75), (23., 24.))); u = 0.
        if k == 'ab': u = ss(t, BLUE - .04, BLUE + .10) * (1 - .0 * ss(t, 4., 4.5))
        s = C.room(st, t, z, dx={'aa': 0, 'ab': 6, 'ac': -14, 'ad': 10, 'ae': 10, 'af': -8, 'ag': 0}[k], flood=u); S = C.mix(C.DAY, 'blue', u) if u else C.DAY
    v = C.film(st, C.her(st, t, s, S, gold=k == 'fa'), t, day=k != 'fa')
    if k == 'fa': v = C.weave(v, t)
    return C.words(st, questions(st, v, t), t, CUTS, gold=[(11., 14.)])

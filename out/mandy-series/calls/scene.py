"""NOBODY CALLS BACK: what is seen at the second t (the drawn layer: stage.js)"""
import sys, numpy as np; C = sys.modules['common']; import act, tele as T; from common import ss, lerp
DUR = act.DUR; HER = {**act.SHOTS, **act.REUSE}; CUT = dict(a=0., top=3.25, b=6.25, stay=7.5, ae=11.5, list=14., aj=15.5, end=17.5); shot = lambda t: max((k for k in CUT if CUT[k] <= t + 1e-6), key=lambda k: CUT[k]); CUTS = sorted([*CUT.values(), 1.25, 12.75, DUR])


def picture(st, t):
    k = shot(t); a = CUT[k]; C.Y0 = dict(aj=1668, a=1560, b=1540, ae=1540).get(k, 1486)
    if k == 'end': return T.end(t, a)
    if k in ('top', 'list'): return C.words(st, T.layer(T.empty(st, t, [(a, 'night' if k == 'top' else 'blue')], ring=0.), t), t, CUTS)
    if k == 'stay': return C.words(st, T.layer(T.empty(st, t, [(7.5, 'blue'), (8.2, 'ink'), (9.62, 'green')]), t), t, CUTS)
    if k == 'a': s, S = T.wall(st, t, [(0., 'ink'), (1.44, 'night')], .97 + .010 * t)
    elif k == 'b': s = C.studio(st, t, 'blue', .97 + .012 * (t - a)); S = C.S_['blue']
    elif k == 'ae': s = C.studio(st, t, 'red', .97 + .010 * (t - a)); S = C.S_['red']
    else: s = C.room(st, t, 1.12 + .012 * np.sin(t * .5)); S = C.DAY
    v = C.film(st, C.her(st, t, s, S), t); on = dict(a=.25, b=99., ae=12.7, aj=15.5)[k]
    return C.words(st, T.layer(v, t) if t >= on - 1e-6 else v, t, CUTS)

"""DID ANYBODY TELL YOU?: what is seen at the second t (the drawn layer: stage.js)"""
import sys, numpy as np; C = sys.modules['common']; import act, tele as T; from common import ss, lerp
DUR = act.DUR; HER = act.SHOTS; CUT = dict(a=0., nobody=4., b=5., xmas=6.25, alert=10., after=12., c=14.5, end=16.5); shot = lambda t: max((k for k in CUT if CUT[k] <= t + 1e-6), key=lambda k: CUT[k]); CUTS = sorted([*CUT.values(), 1.75, DUR])


def picture(st, t):
    k = shot(t); a = CUT[k]; C.Y0 = 1540
    if k == 'end': return T.end(t, a)
    if k == 'nobody': return C.card([(4.30, 'nobody did.', 940, (236, 238, 245), 92)], t, sign=False)
    if k in ('xmas', 'after'): return C.words(st, T.layer(T.empty(st, t, [(a, 'night')], ring=0.), t), t, CUTS)
    if k == 'alert': return C.words(st, T.layer(T.empty(st, t, [(a, 'red')]), t), t, CUTS)
    if k == 'a': st.nm = (232, 128); s = C.studio(st, t, 'red', .97 + .010 * t, word='SOLD' if t < 1.75 else None, a=1.14); st.nm = None; S = C.S_['red']
    elif k == 'b': s = C.studio(st, t, 'blue', .97 + .012 * (t - a)); S = C.S_['blue']
    else: s = C.room(st, t, 1.14 + .10 * (t >= 15.5), dx=0); S = C.DAY
    v = C.film(st, C.her(st, t, s, S), t)
    return C.words(st, T.layer(v, t) if 1.75 <= t + 1e-6 and k == 'a' else v, t, CUTS)

"""CLOSE THE TABS: what is seen at the second t (the drawn layer: stage.js)"""
import sys, numpy as np; C = sys.modules['common']; import act, tele as T; from common import ss, lerp
DUR = act.DUR; HER = {**act.SHOTS, **act.REUSE}; CUT = dict(a=0., ag=4.75, scan=6., ah=12., end=16.); shot = lambda t: max((k for k in CUT if CUT[k] <= t + 1e-6), key=lambda k: CUT[k]); CUTS = sorted([*CUT.values(), 3., 14., DUR])


def picture(st, t):
    k = shot(t); a = CUT[k]; C.Y0 = dict(a=1548, ag=1668, scan=1486, ah=1540, end=1486)[k]
    if k == 'end': return T.end(t, a)
    if k == 'scan': return C.words(st, T.layer(T.empty(st, t, [(6., 'blue'), (9., 'green'), (9.5, 'night'), (11., 'red')]), t), t, CUTS)
    if k == 'ah': st.nm = (232, 128); s = C.studio(st, t, 'green', .97 + .008 * (t - a), word='@YOU', a=13.86); st.nm = None; S = C.S_['green']
    else: s = C.room(st, t, 1.12 + .012 * np.sin(t * .5) + .09 * (3. <= t < 4.75), dx=dict(a=0, ag=6)[k]); S = C.DAY
    v = C.film(st, C.her(st, t, s, S), t)
    if k == 'ah': v = C.confetti(v, t, 14., n=64)
    return C.words(st, T.layer(v, t) if .25 <= t + 1e-6 and (k != 'ah' or t >= 13.9 - 1e-6) else v, t, CUTS)

"""TOO EARLY: the pictures of the good cop and the black cards (../good-cop/eps/day.py). The pictures of the bad cop come finished from cop.js; join.py puts them all in a row."""
import sys; sys.path.insert(0, __file__.rsplit('/', 2)[0] + '/good-cop/eps'); import act, plan, day as D; from day import C, W, H, ss, np
CARDS = dict(c1=(8., 10.), c2=(18., 19.5), end=(31.5, 34.)); DUR, HER, SPAN, CUTS, shot = D.setup(act, CARDS); VIEW = dict(t1=(0., 1.), t2=(1.2, 1.), t3=(-1.2, 1.06), t4=(.4, 1.)); w_ = D.WHITE


def picture(st, t):
    k = shot(t); n = int(round(t * 30))
    if k == 'noir': return np.zeros((H, W, 3), np.float32)
    if k == 'c1': return C.card([(8., "he's a trading bot.", 880, w_, 86), (9., "he's always early.", 990, w_, 86)], t)
    if k == 'c2': return C.card([(18., 'so she tried saying nothing.', 940, w_, 82)], t)
    if k == 'end': return D.onblack(C.card([(31.5, 'case dismissed.', 880, w_, 86), (32.5, 'it was delicious.', 990, w_, 86)], t), D.drawn(n), n)
    a, b = SPAN[k]; u = (t - a) / (b - a); z = 1 + .035 * u; yaw, q = VIEW[k]; s = D.room(yaw, -3.9, 1.14 * z * q); v = C.her(st, t, s, D.ROOM); v = D.stand(v, D.drawn(n), z); v = C.film(st, v, t, day=True)
    if k == 't1': v = D.name(st, v, t, .35, 2.55)
    return C.words(st, v, t, CUTS)

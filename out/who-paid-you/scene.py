"""WHO PAID YOU?: the pictures of the good cop and the black cards (../good-cop/eps/day.py). The pictures of the bad cop come finished from cop.js; ../good-cop/eps/join.py puts them all in a row."""
import sys; sys.path.insert(0, __file__.rsplit('/', 2)[0] + '/good-cop/eps'); import act, plan, day as D; from day import C, W, H, ss, np
CARDS = dict(c1=(13.5, 15.5), c2=(36.5, 38.), end=(38., 40.)); DUR, HER, SPAN, CUTS, shot = D.setup(act, CARDS); VIEW = dict(v1=(0., 1.), v2=(1.2, 1.), v3=(-1.2, 1.03)); w_ = D.WHITE


def picture(st, t):
    k = shot(t); n = int(round(t * 30))
    if k == 'noir': return np.zeros((H, W, 3), np.float32)
    if k == 'c1': return C.card([(13.5, 'hour two.', 880, w_, 86), (14.5, 'he asks the questions.', 990, w_, 86)], t)
    if k == 'c2': return C.card([(36.5, 'one cracker', 880, w_, 86), (37., 'per opinion.', 990, w_, 86)], t)
    if k == 'end': return C.words(st, D.onblack(np.zeros((H, W, 3), np.float32), D.drawn(n), n), t, CUTS)
    a, b = SPAN[k]; u = (t - a) / (b - a); z = 1 + .035 * u; yaw, q = VIEW[k]; s = D.room(yaw, -3.9, 1.14 * z * q); v = C.her(st, t, s, D.ROOM); v = D.stand(v, D.drawn(n), z); v = C.film(st, v, t, day=True)
    if k == 'v1': v = D.name(st, v, t, 1.48, 3.0)
    return C.words(st, v, t, CUTS)

"""IN OR OUT: what is seen at the second t. facts.json says where each word on the paper comes from."""
import sys
C = sys.modules['common']; import act; import numpy as np; from common import W, H, ss, out, lerp, k01, hx, pop
DUR = act.DUR; CUT = {k: s['a'] for k, s in act.SHOTS.items()}; shot = lambda t: max((k for k in CUT if CUT[k] <= t + 1e-6), key=lambda k: CUT[k]); HER = act.SHOTS; JUMP = [1., 4., 7., 10.5, 13.5, 16., 19.]; CUTS = sorted([*CUT.values(), *JUMP, DUR])
# token, network, what was read, the colour comes at, the word comes at, in?, its red flag, roll
CASE = dict(ib=('$NYSE', 'Robinhood', 'sold all of it, 40 seconds after launch', 3., 4.25, 0, '', 2.5), ic=('$CUBS', 'Robinhood', 'burned 1.44% of the supply', 5.75, 6.5, 1, 'red flag: rivals cost less, says its own site', -2.5), id=('$HRGL', 'Robinhood', 'sent money to a wallet. that wallet sold', 9., 10.75, 0, '', 2.5),
            ie=('$OMEGA', 'Robinhood', '3.76% locked until Jan 2028', 13.5, 14., 1, 'red flag: the rewards are not on yet', -2.5), ig=('$KELD', 'Base', 'bought twice. sold: zero', 15.5, 16.25, 1, 'red flag: the token has no use, says its site', 2.5))


def picture(st, t):
    k = shot(t); a = CUT[k]
    if k in CASE:
        sym, net, say, wv, wd, ok, foot, r = CASE[k]; z = .97 + .008 * (t - a); col = 'green' if ok else 'red'; q = ss(t, wv, wv + .2)
        s = C.studio(st, t, col, z, was='night', at=wv, word='IN' if ok else 'OUT', a=wd) if t >= wv - .05 else C.studio(st, t, 'night', z); S = C.mix('blue', col, q); v = C.film(st, C.her(st, t, s, S), t)
        p = C.sticker(st, f'{sym} on {net}', say, 860, ('0a9a55', '3ad98c') if ok and t >= wv else ('d1061f', 'ff5a4a') if not ok and t >= wv else ('1230ff', '4f86ff'), size=78, left=True, foot=foot); u = pop(t, a - .04, 2.6, .52); Y = 1462 - p.shape[0] / 2; v = C.paste(v, p, W / 2, Y + 3 * np.sin(t * 1.7), p.shape[1] * (.8 + .2 * u), roll=r * u, al=k01(t, a - .02, a + .06), shadow=.36)
        v = C.stamp(st, v, 'IN' if ok else 'OUT', 880, Y - p.shape[0] / 2 + 34, t, wd, col='00a65a' if ok else 'e5102a', size=132, roll=9 if r > 0 else -9)
    else:
        z = 1.12 + .012 * np.sin(t * .5) + .09 * (1. <= t < 2. or t >= 19.); v = C.film(st, C.her(st, t, C.room(st, t, z, dx=8 if k == 'ia' else -8), C.DAY), t)
        if k == 'ia' and t >= .0: p = C.sticker(st, 'IN OR OUT', '5 devs. who stays?', 820, size=100); u = pop(t, .20, 2.6, .52); v = C.paste(v, p, W / 2, 1300, p.shape[1] * (.8 + .2 * u), roll=-2.5 * u, al=k01(t, .22, .30), shadow=.36)
        if k == 'ih': p = C.sticker(st, 'TODAY', '3 in. 2 out.', 860, size=112, foot='what the wallet of each dev did, read on Dec 30, 2026. not advice'); u = pop(t, 16.96, 2.6, .52); v = C.paste(v, p, W / 2, 1462 - p.shape[0] / 2, p.shape[1] * (.8 + .2 * u), roll=2. * u, al=k01(t, 16.98, 17.06), shadow=.36)
    return C.words(st, v, t, CUTS)

"""THE NAME GAME: what is seen at the second t."""
import sys
C = sys.modules['common']; import act; import numpy as np; from common import W, H, ss, out, lerp, k01, hx, pop, K
DUR = act.DUR; CUT = {k: s['a'] for k, s in act.SHOTS.items()} | dict(end=19.); shot = lambda t: max((k for k in CUT if CUT[k] <= t + 1e-6), key=lambda k: CUT[k]); HER = act.SHOTS; JUMP = [2., 6., 8.5, 12.5, 14.25, 17.5]; CUTS = sorted([*CUT.values(), *JUMP, DUR])
CA = '0xe3dc40f3951b4a4079ec689e6e59e57be2707fd6'
# second, x, y, size, in front of her?
NINE = [(.75, 540, 1262, 300, 1), (1.5, 128, 760, 190, 0), (1.75, 952, 690, 205, 0), (2., 120, 1120, 250, 1), (2.25, 962, 1090, 260, 1), (2.5, 176, 486, 150, 0), (2.75, 904, 470, 160, 0), (3., 262, 1352, 200, 1), (3.25, 836, 1364, 215, 1)]
# second, wall, network, address (as its own explorer writes it), the stamp, roll
PICK = dict(nc=(7., 'ink', 'SOLANA', 'EHWx…Apump', 8.5, 3.), nd=(9., 'blue', 'TON', 'EQCd…jHZSi', 10.5, -3.), ne=(11., 'night', 'XRP LEDGER', 'rLcs…sxKM5', 12.5, 2.5))
LIGHT = dict(ink='ink', blue='blue', night='day')


def balls(st, v, t, front):
    """linear before her, finished picture after her"""
    b = C.bubble(st); L = []
    if t < 4.:
        for i, (a, x, y, w, f) in enumerate(NINE):
            if t >= a - .03: u = pop(t, a - .04, 2.8, .45); L.append((y, x + 6 * np.sin(t * 1.3 + i * 2), y + 9 * np.sin(t * 1.7 + i), w * u, f))
    else:
        sp = 1.05 * (t - 4) + .55 * (t - 4) ** 2 - .55 * max(0, t - 6) ** 2 * 1.9; e = out(t, 4., 4.4)
        for i in range(9): an = 2 * np.pi * i / 9 + sp; f = np.sin(an); L.append((f, 540 + (455 + 60 * (1 - e)) * np.cos(an), 882 + 312 * f, (165 + 62 * f) * (.6 + .4 * e), f > .12))
    for z, x, y, w, f in sorted(L):
        if bool(f) != front: continue
        if front: v = C.paste(v, b, x, y, w, shadow=.34, soft=22, drop=26)
        else: q = np.dstack([K.lin(b[..., :3]) * b[..., 3:], b[..., 3]]); v = C.lay(v, q, x, y, w, soft=2.2 if t < 4 else .8, gain=1.05)
    return v


def picture(st, t):
    k = shot(t)
    if k == 'end':
        L = [(19., 'ours is this one', 400, '0e1a5e', 74, 'bc600'), (19., '$NEXORA', 520, '1230ff', 190, 'bc700')] + [(19.125 + .125 * i, CA[14 * i:14 * i + 14], 752 + 118 * i, '0e1a5e', 124, 'bc700') for i in range(3)] + [(19.5, 'Robinhood Chain', 1126, '1230ff', 66, 'bc600'), (19.75, 'nine tokens use this name', 1270, '5a668e', 48, 'bc600'), (19.75, 'DEX Screener, Dec 30, 2026', 1330, '5a668e', 48, 'bc600')]
        return C.words(st, C.page(L, t), t, CUTS)
    z = 1.12 + .012 * np.sin(t * .5) + .09 * any(a <= t < b for a, b in ((2., 4.), (14.25, 16.), (17.5, 19.)))
    if k in ('na', 'nf', 'ng'):
        u = ss(t, 13.44, 13.56) if k == 'nf' else 0.; s = C.room(st, t, z, dx={'na': 0, 'nf': 8, 'ng': -10}[k], flood=u); S = C.mix(C.DAY, 'blue', u) if u else C.DAY
    elif k == 'nb': s = C.studio(st, t, 'blue', .97 + .01 * (t - 4)); S = C.S_['blue']
    else: a, wall, *_ = PICK[k]; s = C.studio(st, t, wall, .97 + .012 * (t - a), was='night' if wall != 'night' else 'blue', at=a); S = C.S_['ink'] if wall == 'ink' else C.S_['blue']
    if t < 7: s = balls(st, s, t, False)
    v = C.film(st, C.her(st, t, s, S), t)
    if t < 7: v = balls(st, v, t, True)
    if k == 'nb': q = C.sticker(st, '9 TOKENS CALLED NEXORA', 'one of them is ours', 860, size=92); u = pop(t, 3.96, 2.6, .52); v = C.paste(v, q, W / 2, 1316 + 3 * np.sin(t * 1.7), q.shape[1] * (.8 + .2 * u), roll=-2.5 * u, al=1., shadow=.36)
    if k in PICK:
        a, wall, net, ad, p, r = PICK[k]; q = C.sticker(st, net, ad, 860, ('5b1fe0', 'a45cff') if wall == 'ink' else ('0a62ff', '4fb4ff') if wall == 'blue' else ('0e1a5e', '2a55ff'), size=112); u = pop(t, a - .04, 2.6, .52); v = C.paste(v, q, W / 2, 1284 + 3 * np.sin(t * 1.7), q.shape[1] * (.8 + .2 * u), roll=r * u, al=1., shadow=.36)
        x, y = 170, 1130 + 6 * np.sin(t * 2.1)
        if t < p: v = C.paste(v, C.bubble(st), x, y, 236 * pop(t, a + .08, 2.7, .45), shadow=.34, soft=20, drop=22)
        v = C.burst(v, x, y, 118, t, p, seed=int(a)); v = C.stamp(st, v, 'NOT OURS', 742, 1098, t, p + .0, size=118, roll=-7 if r > 0 else 6)
    if k == 'nf':
        v = C.confetti(v, t, 13.5, n=64)                                            # it falls behind the paper: the address stays clean
        q = C.sticker(st, 'NEXORA', '0xe3dc…7fd6', 860, right='ROBINHOOD CHAIN', size=124); u = pop(t, 12.96, 2.4, .42); v = C.paste(v, q, W / 2, 1284 + 3 * np.sin(t * 1.7), q.shape[1] * (.78 + .22 * u), roll=-2. * u, al=1., shadow=.36); v = C.stamp(st, v, 'OURS', 214, 1146, t, 14.25, col='00a65a', size=118, roll=-9)
    return C.words(st, v, t, CUTS)

"""What the act.py of every episode shares: 60 pictures a second, 120 beats a minute, the lips of the sounds (../mandy-presents/phones.py), the third round of the picture (V3), always close (the owner: "um close bem fechado")."""
import os, sys, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.environ['KIT3'], D + '/../mandy-presents']; import perform as P, phones
FPS, B, OH = 60, .5, 1920; SATIN = LEAN = V3 = 1; HP, HARD, ODD = 'happy:.5,neutral:.5', 'neutral:.6,contempt:.4', 'neutral:.6,surprise:.4'; HAND = FORE = {}
KEYS = ('dp', 'dy', 'dr', 'ax', 'ay', 'smile', 'brow', 'kl', 'kr', 'sq', 'arch')
frame = lambda S, f: {**{k: float(S[k][f]) for k in KEYS}, 'E': S['E'][f]}
READ = (0, -15)                                                                  # the paper is under her chin


def cast(SHOTS, VO):
    for S in SHOTS.values(): S.update(rig='N', mum=1, seal=1., cold=S.get('cold', 0.), idle=('neutral', S['seed'] % 4), breath=S.get('breath', []), nod=S.get('nod', []), say=S.get('say', []), blink=S.get('blink', []), look=S.get('look', [(-1, 0, 0)]), stare=S.get('stare', True))
    p0 = phones.player(P, SHOTS, VO)

    def play(k):
        """eyes=[(a, b, 'lr')]: shut from a to b, one or both"""
        S = p0(k); t = SHOTS[k]['a'] + np.arange(len(S['kl'])) / FPS
        for a, b, w in SHOTS[k].get('eyes', []):
            u = np.clip((t - a) / .11, 0, 1); v = np.clip((t - b) / .20, 0, 1); q = u * u * (3 - 2 * u) * (1 - v * v * (3 - 2 * v))
            for e in w: S['k' + e] = np.maximum(S['k' + e], q)
        return S
    first = lambda k: int(round(SHOTS[k]['a'] * FPS)); count = lambda k: int(round((SHOTS[k]['b'] - SHOTS[k]['a']) * FPS)); return play, first, count
EASE = lambda k, i: False


def report(SHOTS, play, count, first):
    for k in SHOTS: S = play(k); print(k, SHOTS[k]['pic'], first(k), count(k), 'jaw %.3f' % max(S['E'][f, 19, 1] - S['E'][f, 20, 1] for f in range(count(k))), 'round %.2f' % S['round'].max())

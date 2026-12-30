"""Which faces have to be made, on a machine where each one takes long (30/12/2026: ten a minute): one in every STEP, and every other one that cannot be read off its neighbours: the lips that meet on an M, a B or a P, a blink, a quick turn of the head. mend.py makes the ones in between.
    ACT=… python3 keys.py STEP > FILE        lines: shot picture photo"""
import os, sys, numpy as np
sys.path[:0] = [os.environ['ACT'], os.environ['KIT3']]; import act
STEP = int(sys.argv[1]); N = 0
for k in act.SHOTS:
    S = act.play(k); n = act.count(k); E = np.asarray(S['E'])[:n]; sig = [((E[:, 19, 1] - E[:, 20, 1]), .0042)] + [(np.asarray(S[q], float)[:n], t) for q, t in (('kl', .22), ('kr', .22), ('dp', .9), ('dy', .9), ('dr', .9), ('ax', 2.), ('ay', 2.))]; F = sorted({*range(0, n, STEP), n - 1})
    while True:
        e = np.max([np.abs(np.interp(np.arange(n), F, v[F]) - v) / t for v, t in sig], 0); i = int(e.argmax())
        if e[i] < 1: break
        F = sorted({*F, i})
    print(*(f"{k} {f} {act.SHOTS[k]['pic']}" for f in F), sep='\n'); N += len(F); print(k, n, len(F), file=sys.stderr)
print(N, 'faces', file=sys.stderr)

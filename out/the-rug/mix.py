"""The sound of THE RUG (../good-cop/eps/sound.py)"""
import os, sys, numpy as np; D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D, D + '/../good-cop/eps']; import plan, acting, act; from sound import *
X = Mix(plan.DUR, plan.DAY + plan.FLOOR, plan.NIGHT + [(6.5, 9), (17.5, 19), (32, 33.5), (35.5, 38)])
X.music(level=[(0, 1), (1.22, 1), (1.25, 0), (1.5, 0), (1.52, 1), (16.05, 1), (16.08, 0), (16.5, 0), (16.52, 1), (25., 1), (25.3, .55), (26.5, .55), (27.9, .55), (28., 0), (28.5, 0), (29.56, 0), (29.58, .85), (30.4, .85), (30.5, 0), (30.52, 1), (40, 1)])
X.voices(act.VO, acting.VO, lv=dict(crooked=1.05, stood=.92), keep=('low', 'never'))
X.put(fx('flop'), plan.FLOP - .01, .75, np.interp(np.arange(len(fx('flop'))), [0, 9000], [.25, -.2])); X.put(fx('shake', a=.30, rate=1.1), 15.02, .30, .1); X.put(fx('button'), plan.BUT1, .24, -.1); X.put(fx('sock'), plan.SOCK1, .38, -.3); X.put(fx('flop', rate=1.35), plan.DROP, .42, .3)
for s, g in zip(plan.TUG, (.42, .6)): X.put(fx('tug'), s - .05, g, .0, .06)
X.put(fx('yank'), plan.YANK - .06, .80, .0, .05); X.put(fx('fall', hp=34), plan.THUD - .10, 1., .0, .22); X.put(fx('hat', hp=60), plan.HATL, .50, .0, .12); X.put(fx('sock', rate=.8), 19.3, .12, -.4, .1)
for t in (3., 6.5, 9., 17.5, 19., 26.5, 856 / 30, 32., 33.5, 35.5): X.sfx('tick', t, 2.2)
for t in (13.5, 23., 25., 28., 30.5): X.sfx('tick', t, 1.4)
for n, t, g in (('swoosh', .25, .7), ('wallet', .31, .9), ('tick', 3.17, 5.), ('swoosh', 2.30, .5), ('swoosh', plan.GRAB, .6), ('swoosh', plan.SLIP, .8), ('swoosh', plan.THUD + .16, .35)): X.sfx(n, t, g)
X.master()

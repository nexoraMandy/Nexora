"""The sound of WHO PAID YOU? (../good-cop/eps/sound.py; the voice of the parrot: bird.py)"""
import os, sys, numpy as np; D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D, D + '/../good-cop/eps']; import plan, acting, act, bird; from sound import *
X = Mix(plan.DUR, plan.DAY, plan.NIGHT + [(13.5, 15.5), (36.5, 40)])
X.music(level=[(0, 1), (21.85, 1), (21.95, .12), (22.68, .12), (22.75, 1), (29.85, 1), (29.9, 0), (30.72, 0), (30.75, 1), (40, 1)], hush=[(0, 0), (20.3, 0), (20.5, .8), (22.7, .8), (22.8, 0), (28.0, 1), (29.4, 1), (29.6, 0), (40, 0)])
X.voices(act.VO, acting.VO, lv=dict(same=1.05, work=.95), keep=('names', 'follow'))
night = lambda t: any(a <= t < b for a, b in plan.NIGHT)
for k in bird.SAYS: t, x = bird.voice(k); X.voice(x, t, 1.0, CLUB if night(t) else ROOM, .15 if night(t) else .08, .32, pan=.22 if t < 38 else 0.)
fl = fx('flap', hp=240); [X.put(fl, t, g, .25, .1 if night(t) else .03) for t, g in ((.04, .26), (2.58, .16), (10.0, .12), (12.28, .18), (22.0, .2), (26.6, .15), (30.9, .24), (38.3, .30))]
X.put(fx('squawk'), 1.27, .10, .25, .02); X.put(fx('perch', hp=500), 3.35, .14, .1, .03); X.put(fx('perch', hp=500), 8.30, .12, .1, .12); X.put(fx('wood', hp=300, z=.5), 17.35, .07, .2, .1)
X.put(fx('crack', a=.02), plan.B1 - .05, .52, .2, .02); X.put(fx('crunch', a=.05, z=.5, rate=1.15), plan.B2, .30, .2, .02); X.put(fx('crunch', a=.12, z=.35, rate=1.3), plan.B2 + .22, .14, .2, .02); X.put(fx('pop2', hp=300), plan.POP, .16, 0., .1); X.put(fx('down', rate=.9), 15.56, .30, .3, .12)
for t in (5., 13.5, 15.5, 25., 33.5, 36.5, 38.): X.sfx('tick', t, 2.2)
for t in (19., 28.): X.sfx('tick', t, 1.4)
for n, t, g in (('swoosh', 1.42, .7), ('wallet', 1.49, .9), ('tick', 5.17, 5.), ('swoosh', 2.85, .5), ('swoosh', plan.GIVE, .6)): X.sfx(n, t, g)
X.master()

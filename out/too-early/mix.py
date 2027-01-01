"""The sound of TOO EARLY (../good-cop/eps/sound.py)"""
import os, sys, numpy as np; D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D, D + '/../good-cop/eps']; import plan, acting, act; from sound import *; import rubber as Rb
X = Mix(plan.DUR, [(0, 4.5), (15, 18), (25.5, 27.5), (29.5, 31.5)], [(4.5, 10), (10, 15), (18, 25.5), (27.5, 29.5), (31.5, 34)])
X.music(level=[(0, 1), (1.22, 1), (1.25, 0), (2.0, 0), (2.02, 1), (3.22, 1), (3.25, 0), (3.60, 0), (3.62, 1), (16.46, 1), (16.5, 0), (17.0, 0), (17.02, 1), (40, 1)], hush=[(0, 0), (25.5, 0), (25.52, 1), (27.3, 1), (27.4, 0), (40, 0)])      # he answers, and the island stops too
X.voices(act.VO, acting.VO, lv=dict(butter=1.1, done=1.04), keep=('find', 'flag'))
pop, pop2, down, ding = fx('pop'), fx('pop2', hp=300), fx('down'), fx('ding', hp=400)
for t, _ in plan.POP: w = .10 if any(a <= t < b for a, b in plan.NIGHT) else .03; X.put(pop, t - .004, .52, .12, w); X.put(pop2, t, .20, .12, w); X.put(down, t + .46, .10, .12, w)
for s in plan.SINK[:3]: X.put(down, s + .08, .26, .2, .03 if s < 4.5 else .10)
X.put(fx('dish'), plan.BUT + .02, .30, np.linspace(-1, -.35, len(fx('dish')))); X.put(ding, 24., .20, .12, .12); X.put(pop2, 24., .10, .12, .1)
r = fx('rattle'); r = np.concatenate([r[int(.10 * SR):int(1.25 * SR)]] * 4)[:int(3.5 * SR)]; X.put(r * np.interp(np.arange(len(r)) / SR, [0, 1.1, 2.0, 3.3, 3.5], [0, .25, .9, .5, 0]), 20.5, .34, .1, .10)
h = np.random.default_rng(3).standard_normal(int(4. * SR)); h = bq(bq(h, 'high', 3200), 'low', 9000); h /= np.abs(h).max(); X.put(h * np.interp(np.arange(len(h)) / SR, [0, 1., 2., 3.3, 4.], [0, .3, 1., .5, 0]), 20.6, .075, .1)                                                            # steam
X.put(fx('crunch'), 25.52, .62, .02); c = fx('chew'); X.put(c, 25.95, .24, .02); X.put(fx('crunch', a=.1, z=.35), 26.62, .16, .02); X.put(fx('crunch', a=.12, z=.3, rate=.9), 27.0, .12, .02)
q = lambda t, k, p, sd, d: X.put(Rb.squeak(p, d, sd), t - .015, .135 * k, -.35); q(16.5, .9, 1.95, 7, .15); q(16.72, .7, 2.1, 8, .11)
for t in (4.5, 8., 10., 18., 19.5, 21.5, 22.5, 27.5, 31.5): X.sfx('tick', t, 2.2)
for t in (15., 25.5, 29.5): X.sfx('tick', t, 1.4)
for n, t, g in (('swoosh', .30, .7), ('wallet', .36, .9), ('tick', 4.67, 5.), ('swoosh', 2.40, .5)): X.sfx(n, t, g)
X.master()

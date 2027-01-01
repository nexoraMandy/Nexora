"""The music of the film, 120 BPM, on the clock of the picture: the prices are read from data/film.json and go up as notes, every number lands on a beat, and the sounds of the pages are the site's own (sfx.sh).   NXV_VO=folder of the lines python3 score.py → audio/film.wav"""
import json, os, pathlib, subprocess
import numpy as np
from synth import *
D = pathlib.Path(__file__).resolve().parent; F = json.loads((D / 'data/film.json').read_text()); KIT = F['far'][0]; VO = pathlib.Path(os.environ['NXV_VO']); b_ = lambda sec: sec * 2
PENTA = [0, 2, 4, 7, 9]; scale = lambda k, root=60: root + 12 * (k // 5) + PENTA[k % 5]; up = lambda c, o=12: [m + o for m in c]
Am, Fm, Cm, Gm = (33, (57, 60, 64)), (41, (57, 60, 65)), (36, (55, 60, 64)), (43, (55, 59, 62)); LOOP = [Am, Fm, Cm, Gm]; BRIGHT = [Fm, Gm, Am, Cm]
s = Song(136)
def site(n, sec, g=1., cut=None):                                                      # a sound of the site, as its page plays it
    y = np.fromfile(D / f'audio/sfx/{n}.f32', np.float32).reshape(-1, 2).astype(float); y = y[:int(cut * SR)] if cut else y; s.FX.add(fade(y, .001, .05), b_(sec), g)
def hitb(b, c, g=1.): s.FX.add(boom(1.8), b, .9 * g); s.stab(up(c[1], 0), b, 1.15 * g, .7); s.DR.add(clap(), b, .8 * g)
def price(a, z, v, root=60, n=12, g=.5):                                               # a[beats] → z: the price, in notes
    lo, hi = min(v), max(v)
    for i, x in enumerate(v): b = a + (z - a) * i / len(v); s.note(scale(int(round((x - lo) / max(1e-9, hi - lo) * n)), root), b, g * (.75 + .4 * i / len(v)), .4, .5, (-1) ** i * .25); s.DR.add(tick(2300), b, .3)
def along(L, t0, t1, n):                                                               # the price every n-th of the way, as it was on the chain
    o, j = [], 0
    for i in range(n):
        t = t0 + (t1 - t0) * i / (n - 1)
        while j < len(L) - 1 and L[j + 1][0] <= t: j += 1
        o.append(L[j][1])
    return o
# 0-4 the three of the day, one on each beat
for i, (c, m) in enumerate(((Am, 76), (Fm, 81), (Cm, 84))): hitb(i, c, 1.15 if i == 0 else .85); s.note(m, i, .9, .9, .7, (0, -.3, .3)[i]); site('token', i / 2, .8)
s.CH.add(pad((57, 64, 69), 2.2, .05), 0, .5); s.groove(3, 7, [Cm], 2); s.FX.add(sweep(1.5), 4.9, .7); s.roll(6.5, 8, .4); [s.note(m, 6 + i * .25, .45, .4, .5, (-1) ** i * .3) for i, m in enumerate((69, 72, 76, 79, 81, 84, 88, 91))]
# 4-13 third, second, first
for i, r in enumerate(F['up'][:3][::-1]):
    a = 8 + 6 * i; c = (Am, Fm, Cm)[i]; hitb(a, c, .95 + .15 * i); site('swoosh', a / 2 - .2, 1.1); L = r['line']; price(a + .75, a + 3.5, along(L, F['at'] - 86400 if not r['new'] else r['found'], F['at'], 11), 60 + (0, 2, 4)[i], 9 + i)
    s.groove(a, a + 5.5, [c, (Fm, Cm, Gm)[i]], 2 if i < 2 else 3); w = a + 3.5; s.stab(up(c[1]), w, 1.1 + .15 * i, .7); s.FX.add(boom(1.5), w, .8); s.DR.add(clap(), w, .9); site('chime', w / 2, .55 + .12 * i, 2.2); s.FX.add(sweep(.55), a + 4.9, .5)
# 13-21 the cards: one on every beat, then two
s.groove(26, 38.5, BRIGHT, 3); site('swoosh', 13., 1.1)
for i in range(len(F['up'][3:21])): a = 27 + i if i < 8 else 34.5 + .5 * (i - 8); c = BRIGHT[int(a - 26) // 4 % 4][1]; s.note(c[i % 3] + 12 + 12 * (i // 3 % 2), a, .62, .5, .5, (-1) ** i * .4); s.DR.add(tom(50 + i), a, .35, (-1) ** i * .4); site('swoosh', a / 2 - .12, .55, .5)
s.roll(36.5, 38.5, .5); s.FX.add(sweep(1.1), 36.3, .7); w = b_(19.35); s.FX.add(boom(2.), w, 1.2); s.stab(up(Gm[1]), w, 1.35, 1.); s.DR.add(clap(), w, 1.); s.k(w); [s.note(m, w + .5 + i * .25, .5, .6, .7, (i - 1.5) * .3) for i, m in enumerate((79, 83, 86, 91))]; s.k(40); s.k(41); s.FX.add(sweep(.5), 41.1, .5)
# 21-27 the one that fell today; the clock goes back
s.CH.add(pad((45, 52, 57), 3.4, .25), 42, .7); s.FX.add(boom(1.5), 42, .6); [s.K.add(heart(1.), b) for b in (43, 43.35, 44.5, 44.85)]; L = KIT['life']; price(42.6, 45.5, along(L, F['at'] - 86400, F['at'], 10), 48, 9, .32)
s.FX.add(fall(1.5), 45.8, .75); s.DR.add(deny(), 45.8, .7); s.FX.add(boom(1.8), 45.8, .9); site('err', 22.9, 1.2)
for i in range(22): q = i / 21; s.DR.add(tick(3000 - 1500 * q, .025), 49 + 4.7 * q ** .8, .5, (-.3, .3)[i % 2])
s.FX.add(sweep(2.3, False), 49, .6); s.FX.add(sweep(1.0), 52, .6); s.CH.add(pad((41, 53, 57, 60), 2.5, .8), 48.9, .55)
# 27-30.75 found here: gold
s.FX.add(boom(2.6), 54, 1.1); s.stab(up(Cm[1], 0), 54, 1.1, 1.); s.FX.add(chime((84, 88, 91), 2.), 54, .9); s.CH.add(pad((48, 55, 60, 64), 3.9, .05), 54, .75); site('wallet', 27., 1.); [(s.LD.add(bell(m), b), s.RV.add(bell(m), b, .6)) for m, b in ((79, 54), (76, 55), (84, 56), (79, 57), (88, 58.7))]; site('token', 28., .9); site('token', 29.35, .9); [s.K.add(heart(.9), b) for b in (56, 58, 58.35, 60)]
# 30.75-36 the climb: the price is the melody
a, z = 61.5, 69.8; sm_ = lambda x: x * x * (3 - 2 * x); kk = lambda b: (lambda q: q * .45 + .55 * sm_(q))(min(1., max(0., (b - a) / (z - a)))); T0, T1, PK = KIT['found'], F['at'], KIT['peakAt']; run, m = [], 0.
for p in L: m = max(m, p[1]); run.append([p[0], m])
top = next(b for b in np.arange(a, z, .01) if kk(b) >= (PK - T0) / (T1 - T0)); cap = lambda t: next((p[1] for p in reversed(L) if p[0] <= t), L[0][1]); lo, hi = np.log(KIT['ip']), np.log(KIT['mp']); n = int((z - a) * 4)
for i in range(n): b = a + i * .25; v = (np.log(cap(T0 + kk(b) * (T1 - T0))) - lo) / (hi - lo); s.note(scale(max(0, int(round(v * 17))), 52), b, .52, .42, .5, (-1) ** i * .22); s.DR.add(hat(.03, 9000), b, .3)
[s.k(b, .9) for b in np.arange(61.5, top - 1, 1.)]; s.FX.add(sweep((top - 62) / 2), 62, 1.); s.roll(top - 2.5, top, .6); [s.CH.add(pad(tuple(c[1]), 1.9, .1), b, .6) for b, c in ((61.5, Am), (64, Fm))]
s.FX.add(boom(2.6), top, 1.3); s.stab(up(Cm[1]), top, 1.5, 1.2); s.DR.add(clap(), top, 1.1); s.FX.add(chime((91, 96), 1.6), top, .7); s.groove(top, 69., [Cm, Gm], 2)
for i, b in enumerate((69.4, 69.64, 69.88)): s.stab(up((Fm, Gm, Cm)[i][1], 0), b, .8 + .15 * i, .5); s.DR.add(tom(52 + 4 * i), b, .6); site('token', b / 2, .8)
s.CH.add(pad((48, 55, 64), 1.3, .05), 69.9, .6); s.FX.add(sweep(.5), 71, .5)
# 36-52 the six checks: a quiet groove under her, and a chord that gains a note at each tick
for b in range(72, 104):
    if b % 2 == 0: s.k(b, .62)
    s.DR.add(hat(.05, 7500), b + .5, .42, .15); r, c = LOOP[(b - 72) // 4 % 4]; [s.BS.add(bass(r + q, .24), b + o, .6) for o, q in ((0, 0), (.75, 12))] if b % 2 == 0 else s.DR.add(snare(), b, .22)
    if (b - 72) % 4 == 0: s.CH.add(pad(tuple(c), 2.1, .12), b, .42)
for i in range(64): r, c = LOOP[i // 8 % 4]; s.note(c[(0, 2, 1, 2)[i % 4]] + 12, 72 + i * .5, .20, .35, .5, (-1) ** i * .35)
s.stab(up(Am[1], 0), 72, .9, .5); site('swell', 36., .7, 3.)
for i, sec in enumerate((40.0, 41.5, 43.05, 45.0, 47.35, 49.85)): b = b_(sec); m = (76, 79, 81, 84, 88, 91)[i]; s.FX.add(chime((m, m + 7), 1.3), b, .7); s.LD.add(bell(m - 12, 1.4), b, .5); s.RV.add(bell(m - 12, 1.4), b, .5); s.DR.add(tom(54 + 2 * i), b, .7); site('token', sec, .9); s.K.add(kick(.7), b)
s.stab(up(Cm[1]), 99.7, .9, .9); [s.note(m, 100 + i * .25, .4, .5, .6, (i - 2) * .25) for i, m in enumerate((84, 88, 91, 96, 100))]
# 52-56.5 what is not on the list
s.CH.add(pad((45, 52, 57, 60), 2.9, .1), 104, .6); [s.K.add(heart(.9), b) for b in (104, 104.35, 106, 106.35, 108, 108.35)]; [s.DR.add(tick(1900 if i % 2 else 1500), 104 + i * .5, .5, (-.3, .3)[i % 2]) for i in range(11)]; s.DR.add(deny(), 109.9, .9); s.FX.add(fall(1.), 109.9, .45); s.FX.add(boom(1.6), 109.9, 1.); site('err', 54.95, 1.2); s.FX.add(sweep(1.1), 110.9, .7); s.roll(111.5, 113, .45)
# 56.5-61 the others: one screen on each beat
s.groove(113, 121, [Fm, Gm], 3); hitb(113, Fm, .9); site('swoosh', 56.5, 1.)
for i, r in enumerate(F['far'][1:5]): b = 114 + i; s.stab(up((Fm, Fm, Fm, Gm)[i][1], 0), b, .9, .35); site('wallet', b / 2, .8); price(b + .1, b + 1.9, along(r['life'], r['found'], F['at'], 7), 65 + 2 * i, 8, .3)
s.FX.add(sweep(.6), 120.8, .5)
# 61-68 the close
for b, c, d in ((122, Am, 2.1), (126, Fm, 2.1), (130, Cm, 3.)): s.CH.add(pad(tuple(c[1]), d, .08), b, .75); s.BS.add(bass(c[0], 1.1), b, .75); s.k(b, .8); s.stab(up(c[1], 0), b, .7, .7)
[s.DR.add(hat(.08, 6500), b + .5, .3) for b in range(122, 130)]; [s.DR.add(clap(), b, .28) for b in (124, 128)]; [s.k(b, .6) for b in (124, 128)]; site('swell', 61.7, .8, 4.)
for i, m in enumerate((72, 76, 79, 84, 88, 91)): s.LD.add(bell(m, 1.6), 123.4 + i * .5, .55); s.RV.add(bell(m, 1.6), 123.4 + i * .5, .5)
[(s.LD.add(bell(m, 2.4), 130 + i * .5, .6), s.RV.add(bell(m, 2.4), 130 + i * .5, .6)) for i, m in enumerate((88, 91, 96))]; s.FX.add(boom(2.4), 130, .6)
# her voice: where each line starts in the film, and the part of the recording that is used (mandy/act.py)
LINES = [('top', .40, .03, 2.07), ('more', 13.20, .03, 1.80), ('down', 21.15, .03, 3.05), ('back', 24.55, .03, 1.43), ('here', 27.0, .03, 3.65), ('why', 36.20, .03, 1.66), ('found', 37.98, .03, 1.05), ('real', 39.70, .03, 4.77), ('sold', 44.90, .03, 2.10), ('side', 47.20, .03, 2.11), ('hold', 49.70, .03, 1.90), ('not', 52.30, .03, 3.83), ('end', 61.40, .03, 3.83)]
def line(n, a, z):
    y = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(VO / f'{n}.mp3'), '-af', 'highpass=f=85', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32); y = y[int(a * SR):int(z * SR)].astype(float); return fade(y / np.sqrt(np.sort(y ** 2)[int(len(y) * .5):].mean()) * .25, .006, .03)
s.finish('film', voice=[(line(n, a, z), t + a, 1.) for n, t, a, z in LINES]); print('top of the climb at', round(top / 2, 2), 's')

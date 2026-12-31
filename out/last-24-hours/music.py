"""The music of the film, 120 BPM, on the clock of the picture: the price of each token goes up as notes, every firework is heard where it is seen, and the last scene is Auld Lang Syne (traditional, 1788, public domain) in bells.   python3 music.py → audio/film.wav"""
import json, pathlib, subprocess
import numpy as np
from synth import *
import synth
D = pathlib.Path(__file__).resolve().parent; F, KL, SKY = [json.loads((D / f'data/{f}.json').read_text()) for f in ('film', 'climb', 'sky')]; PENTA = [0, 3, 5, 7, 10]; scale = lambda k, root: root + 12 * (k // 5) + PENTA[k % 5]; up = lambda c, o=12: [m + o for m in c]
def chords(t=0): return [(r + t, [m + t for m in c]) for r, c in ((36, (60, 63, 67)), (44, (56, 60, 63)), (39, (58, 63, 67)), (46, (58, 62, 65)))]
def at(L, t):
    for a, b in zip(L, L[1:]):
        if b[0] >= t: return a[1] + (b[1] - a[1]) * (t - a[0]) / max(1, b[0] - a[0])
    return L[-1][1]
s = Song(109); C = chords()
# the clock of the last day
s.FX.add(boom(2.2), 0, 1.); s.stab(up(C[0][1], 0), 0, 1.1, .8); s.CH.add(pad(tuple(C[0][1]), 4., .05), 0, .6); s.stab(up(C[2][1], 0), 1.5, 1., .7); s.FX.add(boom(1.4), 1.5, .6); s.note(82, 1.5, .8, 1.2, .9)
for i in range(16): s.DR.add(tick(2900 if i % 2 else 2200), i * .5, .55, (-.25, .25)[i % 2])
[s.k(b, .8) for b in (4, 5, 6, 7)]; s.FX.add(sweep(1.7), 4.6, .7); s.roll(6.5, 8, .4); [s.note(m, 4 + i * .5, .45, .5, .6, (-1) ** i * .3) for i, m in enumerate((67, 70, 72, 75, 72, 75, 79, 82))]
# the site at work: one cut every three beats
s.groove(8, 17, [C[0], C[1]], 2)
for b, c in ((8, C[0]), (11, C[1]), (14, C[2])): s.FX.add(boom(1.3), b, .8); s.stab(up(c[1], 0), b, 1.15, .6); s.note(c[1][2] + 12, b, .7); s.note(c[1][0] + 24, b + .75, .5); s.note(c[1][1] + 12, b + 1.5, .5)
for i in range(14): s.DR.add(tick(1500 + 90 * i, .02), 11.3 + i * .12, .5, i / 7 - 1)
[(s.note(m, 16.9 + i * .28, .75, .6, .7, (i - 2) * .3), s.DR.add(tom(52 + 3 * i), 16.9 + i * .28, .5)) for i, m in enumerate((72, 75, 79, 82, 84))]; s.FX.add(sweep(1.5), 17, .8); s.roll(18.25, 20, .55); s.k(17); s.k(18); s.k(19)
# the five: up, and the burst
for i, r in enumerate(F['five'][::-1]):
    a = 20 + 6 * i; n = 8 if i == 4 else 6; C = chords(i); L = r['line']; lo, hi = min(p[1] for p in L), r['ip'] * (1 + r['peak'] / 100); tt = max(L, key=lambda p: p[1] if p[1] <= hi * 1.02 else 0)[0]
    s.FX.add(whistle(1.), a, .55); s.FX.add(sweep(1.), a, .5); s.k(a, .9); s.k(a + 1, .8)
    for q in range(8): t = L[0][0] + (tt - L[0][0]) * ((q + 1) / 8) ** 1.7; k = round((min(at(L, t), hi) - lo) / (hi - lo) * 11); s.note(scale(k, 60 + i), a + q * .25, .45 + .05 * q, .4, .5, (-1) ** q * .25); s.DR.add(tick(2200), a + q * .25, .4)
    w = a + 2; g = 1.25 if i == 4 else 1.; s.FX.add(bang(1.), w, 1.2 * g); s.FX.add(boom(2.), w, 1. * g); s.FX.add(crackle(1.3), w + .7, .55); s.stab(up(C[0][1]), w, 1.35 * g, .9); s.DR.add(clap(), w, 1.); s.FX.add(bang(.6), w + .5, .55)
    s.groove(w, a + n, [C[0], C[2], C[1]], 3); [s.note(up(C[0][1])[(0, 2, 1, 2, 0, 1)[j]] + (12 if j in (1, 3) else 0), w + .75 + j * .25, .5, .4, .6) for j in range(6)]; s.FX.add(chime((72 + i, 79 + i)), w + 1.8, .4)
    if i == 4: s.FX.add(bang(.8), w + 1, .7); s.FX.add(sweep(.5), w + 2, .5); [s.note(C[1][1][j % 3] + 12 + 12 * (j // 3 % 2), w + 3 + j * .25, .4, .35, .5, (-1) ** j * .3) for j in range(10)]; s.FX.add(fall(.8), a + 6.6, .5)
    else: s.roll(a + n - .75, a + n, .3)
# one more thing: almost nothing
C = chords(); [s.RV.add(pluck(m, 1.2), b, 1.1) or s.LD.add(pluck(m, 1.2), b, .8) for m, b in ((67, 52.6), (72, 53.0), (75, 53.5))]; s.CH.add(pad((48, 55, 63), 1.6, .4), 52.6, .35); s.FX.add(chime((87, 94, 99), 1.4), 54.5, .5); s.FX.add(sweep(.55), 54.9, .5)
# the climb: the price is the melody, the drum runs out of breath
u = lambda k: min(1., k / 10) ** 1.12; H = lambda x: at([[p[0], p[2]] for p in KL], x); top = KL[-1][2]
for q in range(40): b = 56 + q * .25; k = round((H(u(q * .25)) + .25) / (top + .25) * 17); s.note(scale(k, 48), b, .5 + .012 * q, .45, .5, (-1) ** q * .22); s.DR.add(hat(.03, 9000), b, .25 + .01 * q)
[s.k(b, .9) for b in (56, 57, 58, 59, 60, 61)]; [s.k(62 + i * .5, .85) for i in range(4)]; [s.k(64 + i * .25, .8) for i in range(6)]; [s.CH.add(pad(tuple(c), 1.6, .1), b, .55) for b, c in ((56, C[0][1]), (59, C[1][1]), (62, C[3][1]))]; [s.DR.add(clap(), b, .5) for b in (57, 59, 61, 63)]
s.FX.add(sweep(4.7), 56.2, 1.); s.roll(61, 65.5, .7, .125); s.FX.add(whistle(2.6, 420, 3000), 60.3, .8)
# the top
s.FX.add(bang(1.4), 66, 1.9); s.FX.add(boom(3.), 66, 1.5); s.stab(up(C[1][1]), 66, 1.6, 1.4); s.DR.add(clap(), 66, 1.1); s.FX.add(crackle(2.4, 260), 66.9, .8); s.CH.add(pad(tuple(C[1][1]), 2.4, .03), 66, .8); P = [C[1], C[3], C[0], C[2]]; s.groove(66, 82, P, 3, 81)
for d, g in ((1, .7), (1.5, .7), (2, .6), (3, .5), (3.5, .5), (5, .45), (6, .45), (8, .35), (9, .35), (10.5, .35), (12, .35), (13, .35), (14, .35)): s.FX.add(bang(.7), 66 + d, g)
for j in range(4): c = P[j][1]; [s.note(c[m] + o, 66 + 4 * j + q, .62, .5, .6, p) for m, o, q, p in ((0, 24, 0, 0), (2, 12, .75, -.3), (1, 24, 1.5, .3), (2, 12, 2, -.2), (0, 24, 2.75, .2), (1, 12, 3.25, -.3))]
s.FX.add(sweep(.5), 74.3, .5); s.DR.add(tick(1800), 76.2, .8); s.FX.add(chime((75, 82, 87)), 76.5, .7); s.FX.add(sweep(.9, False), 81, .5)
# the year: Auld Lang Syne
E, Bb, Ab = (39, (58, 63, 67)), (34, (58, 62, 65)), (32, (56, 60, 63)); BAR = [(86, E), (90, Bb), (94, E), (98, Ab), (102, E), (106, E)]
s.CH.add(pad((55, 58, 63), 2.2, .5), 82, .55); s.FX.add(boom(1.6), 82, .5)
for i, m in enumerate((63, 67, 70, 75)): s.FX.add(bang(.6), 83 + i, .75); s.LD.add(bell(m + 12), 83 + i, .8); s.RV.add(bell(m + 12), 83 + i, .6)
for b, (r, c) in BAR: d = 2.1 if b < 106 else 1.5; s.CH.add(pad(c, d, .06), b, .85); s.BS.add(bass(r, 1.2), b, .9); s.BS.add(bass(r, .5), b + 2.5, .7); s.stab(up(c, 0), b, .8, .8); [s.k(b + q, .8) for q in ((0, 2) if b < 106 else (0,))]; [s.DR.add(hat(.08, 6500), b + q, .3) for q in (1, 2, 3)] if b < 106 else None; s.DR.add(clap(), b + 2, .35) if b < 106 else None
TUNE = [(85, 1, 58), (86, 1.5, 63), (87.5, .5, 63), (88, 1, 63), (89, 1, 67), (90, 1.5, 65), (91.5, .5, 63), (92, 1, 65), (93, 1, 67), (94, 1.5, 63), (95.5, .5, 63), (96, 1, 67), (97, 1, 70), (98, 3, 72), (101, 1, 72), (102, 1.5, 70), (103.5, .5, 67), (104, 1, 67), (105, 1, 63), (106, 3, 63)]
for b, d, m in TUNE: s.LD.add(bell(m + 12, 1.1 + d * .6), b, 1.05); s.RV.add(bell(m + 12, 1.4), b, .55); s.note(m, b, .42, .7, .4, .15)
s.FX.add(bang(1.3), 90, 1.4); s.FX.add(boom(2.6), 90, 1.1); s.FX.add(crackle(2.4, 240), 90.8, .7)
for f in SKY:
    if f['t'] > 2.2 and abs(f['t'] - 4) > .05: s.FX.add(bang(f['r'] / 420), 82 + f['t'] * 2, .30 + .5 * f['r'] / 420); s.FX.add(crackle(1.2, 60), 82 + f['t'] * 2 + 1.1, .30)
wav = lambda f: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(D / 'vo' / f), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32); loud = lambda y: y / np.sqrt(np.sort(y ** 2)[int(len(y) * .5):].mean())
s.finish('film', voice=[(loud(wav('hny.mp3')) * .26, 41 + 5.02, 1.), (loud(wav('cal.mp3')) * .24, 41 + 7.42, 1.)])

"""The music of the two films, 120 BPM, on the clock of the pictures, with the instruments of ../last-24-hours/synth.py.   python3 music.py kit13|hello → audio/NAME.wav"""
import json, pathlib, subprocess, sys
import numpy as np
D = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(D / '../last-24-hours')); from synth import *; import synth; D = pathlib.Path(__file__).resolve().parent; synth.D = D; O = D / '../last-24-hours'
N = json.loads((D / 'data/films.json').read_text()); KL = json.loads((D / 'data/climb.json').read_text()); PENTA = [0, 3, 5, 7, 10]; scale = lambda k, root: root + 12 * (k // 5) + PENTA[k % 5]; up = lambda c, o=12: [m + o for m in c]
def chords(t=0): return [(r + t, [m + t for m in c]) for r, c in ((36, (60, 63, 67)), (44, (56, 60, 63)), (39, (58, 63, 67)), (46, (58, 62, 65)))]
def at(L, t):
    for a, b in zip(L, L[1:]):
        if b[0] >= t: return a[1] + (b[1] - a[1]) * (t - a[0]) / max(1e-9, b[0] - a[0])
    return L[-1][1]
wav = lambda p: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(p), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32); loud = lambda y: y / np.sqrt(np.sort(y ** 2)[int(len(y) * .5):].mean()); back = lambda y: y[::-1].copy()
E_, Bb, Ab = (39, (58, 63, 67)), (34, (58, 62, 65)), (32, (56, 60, 63))
def top(s, a, z, stop, tail=True):                                                       # the burst of the highest one, and four bars on it
    C = chords(); s.FX.add(bang(1.4), a, 1.9); s.FX.add(boom(3.), a, 1.5); s.stab(up(C[1][1]), a, 1.6, 1.4); s.DR.add(clap(), a, 1.1); s.FX.add(crackle(2.4, 260), a + .9, .8); s.CH.add(pad(tuple(C[1][1]), 2.4, .03), a, .8); P = [C[1], C[3], C[0], C[2]]; s.groove(a, z, P, 3, stop)
    for d, g in ((1, .7), (1.5, .7), (2, .6), (3, .5), (3.5, .5), (5, .45), (6, .45), (8, .35), (9, .35), (10.5, .35), (12, .35)):
        if a + d < z: s.FX.add(bang(.7), a + d, g)
    for j in range(4):
        c = P[j][1]
        for m, o, q, p in ((0, 24, 0, 0), (2, 12, .75, -.3), (1, 24, 1.5, .3), (2, 12, 2, -.2), (0, 24, 2.75, .2), (1, 12, 3.25, -.3)):
            if a + 4 * j + q < z - .3: s.note(c[m] + o, a + 4 * j + q, .62, .5, .6, p)
def road(s, a, n):                                                                      # the climb: the price is the melody
    C = chords(); u = lambda k: min(1., k / n) ** 1.06; H = lambda x: at([[p[0], p[2]] for p in KL], x); hi = KL[-1][2]
    for q in range(int(n * 4)): b = a + q * .25; k = round((H(u(q * .25)) + .3) / (hi + .3) * 17); s.note(scale(k, 48), b, .5 + .4 * q / (n * 4), .45, .5, (-1) ** q * .22); s.DR.add(hat(.03, 9000), b, .22 + .4 * q / (n * 4))
    for i in range(int(n)):
        b = a + i
        if i < 4: s.k(b, .55) if i % 2 == 0 else None                                    # it falls: half asleep
        elif i < n - 4: s.k(b, .9); s.DR.add(clap(), b, .5) if i % 2 else None
    [s.k(a + n - 4 + i * .5, .85) for i in range(4)]; [s.k(a + n - 2 + i * .25, .8) for i in range(6)]
    for i, ch in enumerate((0, 1, 3, 2, 0, 1)):
        if a + i * 3 < a + n - 1: s.CH.add(pad(tuple(C[ch][1]), 1.6, .1), a + i * 3, .55); s.BS.add(bass(C[ch][0], .9), a + i * 3, .8)
    s.FX.add(sweep(4.7), a + n - 9.8, 1.); s.roll(a + n - 5, a + n - .5, .7, .125); s.FX.add(whistle(2.6, 420, 3000), a + n - 5.7, .8)
def lang(s, o, sky):                                                                    # the year: Auld Lang Syne (traditional, 1788, public domain); o = the beat of her first picture
    s.CH.add(pad((55, 58, 63), 2.2, .5), o, .55); s.FX.add(boom(1.6), o, .5)
    for i, m in enumerate((63, 67, 70, 75)): s.FX.add(bang(.6), o + 1 + i, .75); s.LD.add(bell(m + 12), o + 1 + i, .8); s.RV.add(bell(m + 12), o + 1 + i, .6)
    BAR = [(4, E_), (8, Bb), (12, E_), (16, Ab), (20, E_), (24, E_)]
    for b, (r, c) in BAR: L = b == 24; b += o; s.CH.add(pad(c, 1.5 if L else 2.1, .06), b, .85); s.BS.add(bass(r, 1.2), b, .9); s.BS.add(bass(r, .5), b + 2.5, .7); s.stab(up(c, 0), b, .8, .8); [s.k(b + q, .8) for q in ((0,) if L else (0, 2))]; None if L else ([s.DR.add(hat(.08, 6500), b + q, .3) for q in (1, 2, 3)], s.DR.add(clap(), b + 2, .35))
    for b, d, m in [(3, 1, 58), (4, 1.5, 63), (5.5, .5, 63), (6, 1, 63), (7, 1, 67), (8, 1.5, 65), (9.5, .5, 63), (10, 1, 65), (11, 1, 67), (12, 1.5, 63), (13.5, .5, 63), (14, 1, 67), (15, 1, 70), (16, 3, 72), (19, 1, 72), (20, 1.5, 70), (21.5, .5, 67), (22, 1, 67), (23, 1, 63), (24, 3, 63)]: s.LD.add(bell(m + 12, 1.1 + d * .6), o + b, 1.05); s.RV.add(bell(m + 12, 1.4), o + b, .55); s.note(m, o + b, .42, .7, .4, .15)
    s.FX.add(bang(1.3), o + 8, 1.4); s.FX.add(boom(2.6), o + 8, 1.1); s.FX.add(crackle(2.4, 240), o + 8.8, .7)
    for f in sky:
        if f['t'] > 2.2 and abs(f['t'] - 4) > .05: s.FX.add(bang(f['r'] / 420), o + f['t'] * 2, .30 + .5 * f['r'] / 420); s.FX.add(crackle(1.2, 60), o + f['t'] * 2 + 1.1, .30)

def kit13():
    s = Song(102); C = chords()
    # the top, and the fireworks run backwards
    s.FX.add(bang(1.5), 0, 1.8); s.FX.add(boom(2.6), 0, 1.4); s.stab(up(C[1][1]), 0, 1.5, 1.2); s.CH.add(pad(tuple(C[1][1]), 2.2, .02), 0, .8); s.FX.add(crackle(2.2, 240), .7, .8); [s.FX.add(bang(.7), b, .6) for b in (1, 1.5, 2, 3, 3.5)]; [s.k(b, .9) for b in (0, 1, 2, 3, 4)]; [s.DR.add(clap(), b, .7) for b in (1, 3)]; [s.note(C[1][1][j % 3] + 12 + 12 * (j % 2), .5 + j * .25, .5, .4, .6, (-1) ** j * .3) for j in range(16)]
    for b, g in ((5.0, .8), (5.9, .7), (6.5, .9)): s.FX.add(back(bang(.9)), b - .2, g)
    s.FX.add(back(crackle(1.35, 260)), 4.7, .9); s.FX.add(whistle(1.3, 2600, 240), 4.75, .8); s.FX.add(sweep(1.35, False), 4.7, .9); [s.note(scale(16 - i, 48), 4.8 + i * .16, .5, .2, .4, (-1) ** i * .3) for i in range(16)]; [s.DR.add(tick(3000 - 120 * i), 4.75 + i * .16, .5) for i in range(16)]
    # on the site
    s.FX.add(boom(1.8), 8, .9); s.stab(up(C[0][1], 0), 8, 1.1, .7); s.groove(8, 17, [C[0], C[1]], 2); [s.note(m, 8 + q, .55) for q, m in ((.75, 72), (1.5, 75), (2.75, 79), (3.5, 75), (4.25, 84))]; s.DR.add(tick(1700), 13.62, 1.1); s.DR.add(tick(2600), 13.72, .8); s.FX.add(chime((75, 82, 87)), 13.7, .8); s.FX.add(sweep(.8), 12.2, .5); s.stab(up(C[2][1], 0), 13.75, 1., .7); [s.note(m, 14.25 + i * .5, .55, .5, .6) for i, m in enumerate((79, 82, 87, 91))]; s.roll(17, 18, .3)
    # who
    s.FX.add(boom(1.3), 18, .8); s.stab(up(C[1][1], 0), 18, 1., .6); s.CH.add(pad(tuple(C[1][1]), 2.8, .1), 18, .6); [s.k(b, .7) for b in (18, 20, 22)]; [s.DR.add(hat(.06, 7000), 18.5 + i, .35) for i in range(5)]; s.BS.add(bass(44, .8), 18, .8); s.BS.add(bass(46, .8), 21, .7)
    s.FX.add(boom(1.3), 23.6, .8); s.stab(up(C[0][1], 0), 23.6, 1., .6); s.CH.add(pad(tuple(C[0][1]), 2.6, .1), 23.6, .6); s.FX.add(chime((79, 86, 91), 1.5), 25.4, .9); s.note(91, 25.4, .7, 1.); [s.k(b, .7) for b in (23.6, 25.6, 27)]; s.FX.add(sweep(.9), 27.2, .6); s.roll(28, 29, .3)
    road(s, 29, 18); top(s, 47, 55, 54); s.FX.add(sweep(.7, False), 54.8, .7)
    # the card: a heart under the floor, and then it turns
    L = 56; s.CH.add(pad((36, 43, 48), 4.4, 1.2), L, .9); s.CH.add(pad((60, 67, 72), 3.6, 1.6), L + 1, .34); s.FX.add(boom(2.4), L + .4, .8)
    for i, m in enumerate((72, 79, 84, 87, 91, 96)): s.LD.add(bell(m, 1.6), L + 1.2 + i * .62, .42); s.RV.add(bell(m, 1.8), L + 1.2 + i * .62, .6)
    s.FX.add(sweep(2.6), L + 2.8, .8); s.FX.add(whistle(1.5, 300, 2600), L + 5, .55); [(s.DR.add(heart(), L + b, 1.8), s.FX.add(boom(.8), L + b, .5 + .08 * i)) for i, b in enumerate((4.8, 5.8, 6.8, 7.3, 7.65))]; [s.FX.add(sweep(.16), L + b, .45) for b in (6.6, 7.0, 7.3, 7.5, 7.7)]; s.roll(L + 5.8, L + 7.75, .55, .125)
    R = L + 8; s.FX.add(bang(1.7), R, 2.1); s.FX.add(boom(3.4), R, 1.7); s.stab([m + 12 for m in E_[1]] + [79], R, 1.7, 1.8); s.CH.add(pad(E_[1] + (70, 75), 4., .02), R, 1.); s.FX.add(crackle(2.8, 320), R + .7, .9); s.FX.add(chime((87, 94, 99, 103), 2.2), R + .1, 1.); s.DR.add(clap(), R, 1.2)
    s.groove(R, R + 9, [E_, Bb], 3); [s.note(m, R + q, .7, .7, .7, p) for q, m, p in ((.5, 87, -.2), (1, 91, .2), (1.5, 94, 0), (2.5, 91, .25), (3, 87, -.25), (4, 86, 0), (4.5, 89, .2), (5, 94, -.2), (6, 91, 0), (6.5, 89, .2), (7, 87, -.2), (8, 91, 0), (8.5, 94, .2))]; [s.FX.add(bang(.7), R + d, .5) for d in (1, 1.5, 2.5, 3, 7.5, 8)]; s.CH.add(pad(Bb[1], 2.4, .1), R + 4, .8); s.CH.add(pad(Ab[1], 1.8, .1), R + 8, .8); [s.FX.add(chime((91 + i, 98 + i), 1.2), R + b, .5) for i, b in enumerate((3.7, 5.2))]
    s.FX.add(whistle(.8, 600, 3200), R + 9.1, .9); s.FX.add(sweep(.8), R + 9.1, .8)
    lang(s, 75, json.loads((O / 'data/sky.json').read_text()))
    s.finish('kit13', voice=[(loud(wav(D / 'vo/check.mp3')) * .24, 9 + 2.5 * .5, 1.), (loud(wav(D / 'vo/sold.mp3')) * .25, 9 + 6.2 * .5, 1.), (loud(wav(O / 'vo/hny.mp3')) * .26, 37.5 + 5.02, 1.), (loud(wav(O / 'vo/cal.mp3')) * .24, 37.5 + 7.42, 1.)])
def hello():
    s = Song(81.4); C = chords(); fly = N['fly']
    # three seconds to midnight
    s.CH.add(pad((55, 58, 62), 2.8, .5), 0, .7); s.FX.add(sweep(2.9), .1, .9); s.roll(3, 5.9, .5, .125); s.FX.add(whistle(2., 400, 3000), 1.9, .5)
    for i, m in enumerate((62, 65, 70)): b = 2 * i; s.DR.add(tick(2400), b, 1.3); s.DR.add(tick(1700), b + 1, .7); s.DR.add(heart(), b, 1.7); s.FX.add(boom(1.2), b, .7 + .15 * i); s.LD.add(bell(m + 12, 1.6), b, 1.); s.RV.add(bell(m + 12), b, .7); s.note(m, b, .6); s.FX.add(bang(.5), b + .1, .4); s.FX.add(bang(.5), b + 1, .3)
    M = 6; s.FX.add(bang(1.8), M, 2.1); s.FX.add(boom(3.4), M, 1.7); s.stab([m + 12 for m in E_[1]] + [79], M, 1.6, 1.5); s.CH.add(pad(E_[1] + (70, 75), 2.6, .02), M, 1.); s.FX.add(crackle(2.4, 300), M + .6, .9); s.DR.add(clap(), M, 1.2); s.FX.add(chime((87, 94, 99, 103), 2.), M + .1, .9); [s.FX.add(bang(.8), M + d, .6) for d in (.5, .8, 1.2, 1.6, 2.1, 2.5, 3, 3.4)]
    s.groove(M, 10, [E_, Bb], 2); [(s.LD.add(bell(m + 12, .9), M + q, .8), s.RV.add(bell(m + 12, 1.), M + q, .5)) for q, m in ((.5, 63), (1.25, 63), (1.5, 63), (2, 67), (2.5, 65), (3.25, 63), (3.5, 65))]
    # here is what I found: one after the other, always higher
    s.CH.add(pad(tuple(C[0][1]), 1.6, .2), 10, .6); s.FX.add(boom(1.6), 10, .7); s.FX.add(sweep(1.5), 10.4, .8); s.roll(12.3, 13.3, .4); a = 13.4; R = fly[3:][::-1]
    for i, r in enumerate(R):
        b = a + i * .75; g = .8 + .5 * i / len(R); s.FX.add(bang(.8 + .4 * i / len(R)), b, .9 * g); s.stab(up(C[i // 4 % 4][1]), b, .75 * g, .3); s.note(scale(i, 60) + 12, b, .8, .6, .7, (-.35, .35, 0)[i % 3]); s.note(scale(i, 60) + 24, b + .25, .4, .4, .7, (.3, -.3, 0)[i % 3]); s.FX.add(crackle(.9, 60), b + .5, .4); s.FX.add(whistle(.25, 900 + 60 * i, 2400), b - .5, .25)
    n = len(R) * .75; [s.k(b, .9) for b in range(14, int(a + n))]; [s.DR.add(hat(.05, 8000), 13.5 + i * .5, .4) for i in range(int(n * 2))]; [s.DR.add(clap(), b, .8) for b in range(15, int(a + n), 2)]; [s.BS.add(bass(C[(b - 14) // 4 % 4][0] + 12 * (q > .4), .16), b + q, .9) for b in range(14, int(a + n)) for q in (.25, .75)]
    e = a + n; s.FX.add(boom(2.2), e + .3, 1.); s.CH.add(pad(tuple(C[1][1]), 1.9, .2), e + .3, .7); [s.note(m, e + 1.1 + i * .3, .6, .7, .8, (i - 2) * .3) for i, m in enumerate((72, 75, 79, 82, 87))]; s.FX.add(sweep(1.6), 27, .9); s.roll(28, 30, .55); [s.k(b, .8) for b in (27, 28, 29)]
    # the three: up, and the burst
    for j, (x, len_, upk) in enumerate(((30, 9, 2), (39, 9, 2), (48, 11, 3))):
        r = fly[2 - j]; C = chords(2 * j); L = r['line']; hi = r['ip'] * (1 + r['peak'] / 100); lo = min(p[1] for p in L); tt = max(L, key=lambda p: p[1] if p[1] <= hi * 1.02 else 0)[0]; w = x + upk; g = (1., 1.1, 1.45)[j]
        s.FX.add(whistle(upk * .5), x, .55); s.FX.add(sweep(upk * .5), x, .6); [s.k(x + i, .9) for i in range(upk)]; None if j < 2 else s.roll(x + .5, x + 2.9, .5, .125)
        for q in range(upk * 4): t = L[0][0] + (tt - L[0][0]) * ((q + 1) / (upk * 4)) ** (1.35 if j == 2 else 1.6); k = round((min(at(L, t), hi) - lo) / (hi - lo) * 12); s.note(scale(k, 60 + j), x + q * .25, .45 + .04 * q, .4, .5, (-1) ** q * .25); s.DR.add(tick(2200), x + q * .25, .4)
        if j == 2: top(s, w, x + len_, x + len_ - .5)
        else: s.FX.add(bang(1.), w, 1.3 * g); s.FX.add(boom(2.), w, 1. * g); s.FX.add(crackle(1.3), w + .7, .55); s.stab(up(C[0][1]), w, 1.35 * g, .9); s.DR.add(clap(), w, 1.); [s.FX.add(bang(.6), w + d, .5) for d in (.5, .9)]; s.groove(w, x + len_, [C[0], C[2], C[1]], 3); [s.note(up(C[0][1])[(0, 2, 1, 2, 0, 1)[i % 6]] + (12 if i % 2 else 0), w + .75 + i * .5, .5, .4, .6, (-1) ** i * .25) for i in range(11)]; s.FX.add(chime((72 + j, 79 + j)), w + 1.8, .4); s.roll(x + len_ - .75, x + len_, .3)
    # the three cards on the stage
    P = 59; s.CH.add(pad((51, 58, 63), 1.4, .3), P, .8); [(s.FX.add(sweep(.35, False), P + b, .7), s.note(m, P + b + .4, .7, .6, .8, p), s.DR.add(tom(50 + i * 4), P + b + .3, .8)) for i, (b, m, p) in enumerate(((.15, 75, -.5), (.6, 79, .5), (1.1, 82, 0)))]; Z = P + 2; s.FX.add(bang(1.5), Z, 1.7); s.FX.add(boom(2.8), Z, 1.4); s.stab([m + 12 for m in E_[1]], Z, 1.5, 1.4); s.CH.add(pad(E_[1] + (70, 75), 3.4, .02), Z, .95); s.FX.add(crackle(2.2, 260), Z + .7, .8); s.FX.add(chime((87, 94, 99), 2.), Z + .1, .9); s.groove(Z, 68, [E_, Bb], 3, 67); [s.FX.add(bang(.7), Z + d, .45) for d in (.5, 1, 2, 2.5, 4, 4.5, 5.5)]; [s.note(m, Z + q, .65, .7, .7, p) for q, m, p in ((.5, 87, -.2), (1, 91, .2), (1.5, 94, 0), (2.5, 91, .25), (3, 87, -.25), (4, 86, 0), (4.5, 89, .2), (5, 94, -.2), (6, 91, 0))]; s.FX.add(sweep(.9, False), 68, .6)
    # she again: the end of Auld Lang Syne (traditional, 1788, public domain)
    o = 69; [(s.CH.add(pad(c, 2.1, .08), o + b, .85), s.BS.add(bass(r, 1.1), o + b, .85), s.stab(c, o + b, .7, .8)) for b, (r, c) in ((0, Ab), (3, E_), (5.3, E_), (8, Bb), (9.5, E_))]; [s.k(o + b, .7) for b in (0, 2, 4, 5.3, 7.3, 9.5)]
    for b, d, m in ((0, 2, 72), (2, 1, 72), (3, 1.2, 70), (4.25, .5, 67), (4.75, .5, 67), (5.3, 1.4, 70), (6.7, .6, 67), (7.3, .7, 65), (8., 1.2, 65), (9.5, 2.4, 63)): s.LD.add(bell(m + 12, 1.1 + d * .6), o + b, 1.); s.RV.add(bell(m + 12, 1.4), o + b, .55); s.note(m, o + b, .4, .7, .4, .15)
    s.FX.add(bang(1.3), o + 5.3, 1.4); s.FX.add(boom(2.6), o + 5.3, 1.1); s.FX.add(crackle(2.4, 240), o + 6, .7)
    for f in json.loads((D / 'data/sky2.json').read_text()):
        if f['t'] > 7.2 and abs(f['t'] - 9.97) > .06: s.FX.add(bang(f['r'] / 420), o + (f['t'] - 7.3) * 2, .3 + .45 * f['r'] / 420); s.FX.add(crackle(1.2, 60), o + (f['t'] - 7.3) * 2 + 1.1, .3)
    s.finish('hello', voice=[(loud(wav(O / 'vo/hny.mp3')) * .27, 3.02, 1.), (loud(wav(D / 'vo/found.mp3')) * .25, 5.35, 1.), (loud(wav(O / 'vo/cal.mp3')) * .24, 34.5 + 7.42 - 7.3, 1.)])
if __name__ == '__main__': globals()[sys.argv[1]]()

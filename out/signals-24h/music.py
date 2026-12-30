"""The music of the three films, 120 BPM, on the same clock as the pictures: the prices are the melody of the races, each trade of the day is a note, each character that differs is a note.   python3 music.py signals|wallet|stay -> audio/<film>.wav"""
import json, pathlib, sys
from synth import *
D = pathlib.Path(__file__).resolve().parent; PENTA = [0, 3, 5, 7, 10]; scale = lambda k, root: root + 12 * (k // 5) + PENTA[k % 5]; up = lambda c, o=12: [m + o for m in c]
def chords(t=0): return [(r + t, [m + t for m in c]) for r, c in ((36, (60, 63, 67)), (44, (56, 60, 63)), (39, (58, 63, 67)), (46, (58, 62, 65)))]
def ending(s, b, t=0):   # the last eight beats
    C = chords(t); [(s.k(b + i * 2), s.stab(up(c, 0), b + i * 2, 1.1, .6), s.FX.add(boom(1.5), b + i * 2, .5), s.BS.add(bass(r, .6), b + i * 2, .8)) for i, (r, c) in enumerate((C[1], C[3]))]; s.stab(up(C[0][1], 0), b + 4, 1.2, 1.6); s.FX.add(boom(2.4), b + 4, .9); s.k(b + 4); s.CH.add(pad(tuple(C[0][1]), 2., .05), b + 4, .6); [s.note(C[0][1][i % 3] + 12 * (1 + i // 3), b + .5 * i, .5, .8, .8, (-1) ** i * .3) for i in range(9)]

def signals():
    d = json.loads((D / 'data.json').read_text()); s = Song(82); C = chords()
    for i in range(3): s.k(i); s.stab(up(C[(0, 2, 3)[i]][1], 0), i, 1.15, .45); s.FX.add(boom(.9), i, .5); s.DR.add(clap(), i, .5); s.note(C[(0, 2, 3)[i]][1][2] + 12, i, .8, .7, .7)
    for b in range(3, 8): s.k(b, .85); [s.DR.add(hat(.03, 9000), b + q * .25, .3) for q in range(4)]; s.DR.add(hat(.1, 6000), b + .5, .6); s.BS.add(bass(C[1][0] if b < 6 else C[3][0], .22), b + .5, .9)
    for b, m in ((4.1, 67), (4.35, 70), (4.7, 72), (5.0, 75), (5.3, 79)): s.note(m, b, .55, .5, .6)
    s.roll(6.5, 8, .5); s.FX.add(sweep(1.2), 5.6, .7)
    for i, n in enumerate(d['order']):
        a = 8 + 18 * i; t = 2 * i; C = chords(t); L = d['top'][n][0]['line']; lo, hi = min(p[1] for p in L), max(p[1] for p in L)
        s.k(a); s.FX.add(boom(1.8), a, 1.); s.stab(up(C[0][1], 0), a, 1.25, .7); s.DR.add(clap(), a, .8); s.DR.add(clap(), a + 1, .7); s.k(a + 1, .8); s.CH.add(pad(tuple(C[0][1]), 1., .05), a, .6); s.FX.add(sweep(.5), a + 1, .4); s.note(C[0][1][0] + 24, a + .5, .5); s.note(C[0][1][2] + 24, a + 1.5, .5)
        def g(h):
            if h <= L[0][0]: return 0
            for p, q in zip(L, L[1:]):
                if q[0] >= h: return p[1] + (q[1] - p[1]) * (h - p[0]) / max(.001, q[0] - p[0])
            return L[-1][1]
        r0 = a + 2; s.groove(r0, r0 + 8, [C[0], C[1]], 2, r0 + 7); s.CH.add(pad(tuple(C[0][1]), 2., .2), r0, .35); s.CH.add(pad(tuple(C[1][1]), 2., .2), r0 + 4, .4)
        for q in range(33):   # the price of the leader, four times a beat
            h = q / 32 * 24; k = round((g(h) - lo) / max(1, hi - lo) * 12); m = scale(k, 60 + t); acc = q % 4 == 0; s.note(m, r0 + q * .25, (.72 if acc else .42) * (.7 + .3 * q / 32), .4, .5, (-1) ** q * .22)
            if acc: s.DR.add(tick(2200), r0 + q * .25, .5)
        s.roll(r0 + 6, r0 + 8, .55); s.FX.add(sweep(2.), r0 + 4, .75); w = r0 + 8
        s.FX.add(boom(2.2), w, 1.1); s.stab(up(C[0][1]), w, 1.35, .9); s.DR.add(clap(), w, 1.); s.groove(w, w + 8, [C[0], C[2]], 3, w + 7); s.stab(up(C[0][1]), w + .85, .9, .4); s.FX.add(boom(1.), w + .85, .55); [s.note(up(C[0][1])[(0, 2, 1, 2, 0, 1)[j]] + (12 if j in (1, 3) else 0), w + 1.5 + j * .25, .5, .4, .6) for j in range(6)]
        if d['top'][n][0]['flag']: s.FX.add(deny(), w + 3, .85)
        else: s.FX.add(chime((72 + t, 79 + t)), w + 3, .5)
        for j in range(2): s.note(C[2][1][j] + 24, w + 4 + j * .5, .8, .6, .7); s.DR.add(tom(60 + 5 * j), w + 4 + j * .5, .6)
        [s.note(C[2][1][j % 3] + 12 + 12 * (j // 3 % 2), w + 5.25 + j * .25, .34, .35, .5, (-1) ** j * .3) for j in range(8)]; s.FX.add(sweep(.55), w + 6.9, .6)
    a = 62; C = chords(4); nb = d['n']; s.FX.add(boom(1.8), a, .9); s.CH.add(pad(tuple(C[1][1]), 3.4, .1), a, .7); s.k(a)
    for i in range(nb): s.DR.add(tick(1200 + 40 * i, .02), a + i / nb * 1.5 + .12, .45, (i / nb - .5) * 1.4)
    for i in range(8): s.note(scale(3 + i, 64), a + 2.75 + i * .125, .5, .5, .6)
    s.stab(up(C[2][1]), a + 3, 1., .6); s.FX.add(boom(1.), a + 3, .6); s.FX.add(fall(1.2), a + 4.6, .7); s.stab(up(C[0][1], -12), a + 5, 1.1, .7); s.FX.add(boom(1.6), a + 5, 1.); [s.k(a + b, .8) for b in (3, 4, 5, 6)]; s.roll(a + 6, a + 7, .35); s.FX.add(sweep(.5), a + 6, .5)
    s.FX.add(boom(2.), a + 7, 1.1); s.stab(up(C[1][1]), a + 7, 1.3, .8); s.groove(a + 7, a + 12, [C[1], C[3]], 3, a + 11); s.note(C[1][1][0] + 24, a + 8, .8); s.roll(a + 11, a + 12, .4); ending(s, 74, 4); s.finish('signals')

def wallet():
    f = json.loads((D / 'facts.json').read_text()); s = Song(56); C = chords(-1); dif = [x != y for x, y in zip(f['real'], f['fake'])]
    s.FX.add(boom(2.), 0, .9); s.CH.add(pad(tuple(C[0][1]), 3., .05), 0, .5); [(s.note(74, b, 1., .9, .9), s.FX.add(boom(.8), b, .6), s.k(b)) for b in (1, 2)]   # the same note twice
    for b in range(0, 18): s.FX.add(heart(), b, .5) if b not in (1, 2) else 0
    for i in range(12): s.DR.add(tick(3000 if i % 2 else 2400), 2.5 + i * .25, .35)
    s.stab([49, 52, 59, 62], 5, 1.2, .8); s.FX.add(boom(1.6), 5, .9); s.FX.add(sweep(1.4), 5.2, .6); s.FX.add(boom(1.4), 8, .8); s.stab(up(C[0][1], 0), 8, .8, .4)
    io = lambda x: 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2; q = np.linspace(0, 1, 4001); pos = np.array([-1 + 43 * io(x) for x in q]); m = 0
    for i, d in enumerate(dif):   # the light passes: what differs sings, what is equal only ticks
        b = 10 + 4 * q[np.argmax(pos >= i)]
        if d: s.note(scale(2 + m % 11, 59), b, .5, .35, .4, i / 21 - 1); m += 1
        else: s.DR.add(tick(900, .02), b, .4, i / 21 - 1)
    [s.k(b, .8) for b in range(10, 14)]; s.FX.add(sweep(1.6), 10.8, .5); s.FX.add(boom(2.), 14, 1.1); s.stab(up(C[1][1], 0), 14, 1.2, .9); s.k(14); [s.DR.add(hat(.03, 9000), 14 + i * .25, .3) for i in range(14)]; s.k(16); s.DR.add(clap(), 15, .6); s.DR.add(clap(), 17, .6)
    s.groove(18, 23, [C[0]], 2); [s.note(C[0][1][i % 3] + 12, 19.5 + i * .22, .6, .5, .6) for i in range(5)]; s.FX.add(chime((71, 78)), 20.4, .5)
    s.FX.add(boom(1.8), 23, 1.); s.stab([47, 50, 53, 59], 23, 1.2, .8, 3200); s.groove(23, 31, [C[1], C[3]], 2, 30); [s.note(m, b, .55, .5, .6) for m, b in ((71, 24), (70, 24.25), (66, 24.5), (65, 24.75))]; s.FX.add(deny(), 25.3, .9); s.FX.add(fall(.9), 24.4, .4); s.stab(up(C[3][1], 0), 27.4, 1., .5); s.roll(30, 31, .4); s.FX.add(sweep(.6), 29.8, .5)
    s.FX.add(boom(1.6), 31, .8); s.CH.add(pad((47, 54, 59), 2.4, .1), 31, .5)   # which one: only the clock
    for i in range(20): s.DR.add(tick(3000 if i % 2 else 2300), 31 + i * .25, .5)
    for i in range(3): s.DR.add(tom(55 + 3 * i), 31.7 + i * .45, .7); s.note(74, 33.6 + i * .7, .7, .5, .7)
    [s.FX.add(heart(), 31 + b, .8) for b in range(5)]; s.FX.add(boom(2.), 36, 1.); s.stab(up(C[2][1], 0), 36, 1.2, .8); s.FX.add(chime((70, 74, 77)), 36.05, .8); s.FX.add(deny(), 36.45, .8); s.FX.add(deny(), 36.8, .8); s.groove(36, 41, [C[2]], 2, 40); s.roll(40, 41, .45); s.FX.add(sweep(.7), 39.6, .6)
    s.FX.add(boom(2.), 41, 1.1); s.stab(up(C[1][1]), 41, 1.3, .7); s.groove(41, 48, [C[1], C[3]], 3, 47); s.stab(up(C[2][1]), 42, 1.1, .6); s.FX.add(chime((74, 77, 82)), 42.5, .7); [s.note(C[1][1][i % 3] + 12 * (1 + i // 3), 43 + i * .25, .5, .4, .6, (-1) ** i * .3) for i in range(12)]; s.roll(47, 48, .4)
    s.stab(up(C[0][1]), 48, 1., .5); [s.DR.add(tick(1500 + 40 * i, .02), 48.4 + i * .029 * 2, .4, i / 21 - 1) for i in range(42)]; ending(s, 48, -1); s.finish('wallet')

def stay():
    d = json.loads((D / 'stay.json').read_text()); s = Song(61); C = chords(2); ev = d['ev']
    s.FX.add(boom(2.), 0, .9); s.CH.add(pad(tuple(C[0][1]), 3.2, .05), 0, .6); [s.DR.add(tick(3000 if i % 2 else 2300), i * .5, .55) for i in range(12)]; s.k(0); s.k(2); s.stab(up(C[1][1], 0), 2, 1.1, .7); s.FX.add(boom(1.2), 2, .7); s.roll(5, 6, .35); s.FX.add(sweep(.9), 4.2, .6)
    [s.note(scale(k, 62), b, .45, .6, .8, p) for k, b, p in ((4, .5, -.4), (6, 1.25, .4), (5, 2.75, -.2), (8, 3.5, .5), (7, 4.25, -.5))]
    g = np.zeros(97)   # the same clock as the picture: half by trades, half by time
    for e in ev: g[min(95, e[0] // 900)] += 1
    w = .5 / 96 + .5 * g[:96] / len(ev); cum = np.concatenate([[0], np.cumsum(w)]); beat = lambda x: 14 * (cum[(i := min(95, int(x // 900)))] + w[i] * (x - i * 900) / 900)
    s.FX.add(boom(1.8), 6, 1.); s.groove(6, 21, [C[0], C[1], C[2], C[3]], 2, 20); [s.CH.add(pad(tuple(C[i][1]), 2., .15), 6 + 4 * i, .35) for i in range(4)]; slot = {}
    for e in ev: slot.setdefault(round((6.6 + beat(e[0])) * 4) / 4, []).append(e)
    for b, L in slot.items():   # every trade is there: the ones that fall together ring together
        for j, e in enumerate(sorted({(x[1] % 6, x[3]) for x in L})[:3]): r, c = C[int(b - 6) // 4 % 4]; s.note(c[e[0] % 3] + (24 if e[1] else 12) + (12 if e[0] > 4 else 0), b, .28 + .06 * min(5, len(L)), .35, .5, (e[0] - 2.5) / 3.2)
    s.roll(19, 20.6, .4); s.FX.add(sweep(1.4), 17.8, .5); s.FX.add(boom(2.), 20.7, 1.1); s.stab(up(C[2][1]), 20.7, 1.2, .8)
    a = 23; s.FX.add(boom(1.4), a, .8); s.stab(up(C[0][1], 0), a, .9, .5); [s.DR.add(tick(1400 + 12 * i, .02), a + .4 + i / 96, .35, (i % 16) / 8 - 1) for i in range(96)]
    for i in range(32): s.DR.add(tick(3000 if i % 2 else 2300), a + 2 + i * .25, .7 if i % 2 == 0 else .45)
    for b in range(8): s.k(a + 2 + b, .55 + .05 * b); s.BS.add(bass(C[0][0] if b < 4 else C[1][0], .3), a + 2 + b + .5, .5 + .05 * b)
    med = d['median']
    for i, x in enumerate(sorted(d['stays'])):   # each way out is a drop that falls
        if x <= med: b = a + 2 + 8 * x / med; s.note(scale(9 - i % 9, 62), b, .26, .3, .5, ((i * 7) % 16) / 8 - 1); s.DR.add(tom(66 - i % 12, .1), b, .3)
    s.FX.add(sweep(2.), a + 6, .6); s.roll(a + 9, a + 10, .4); s.FX.add(boom(2.6), a + 10, 1.3); s.stab([50, 53, 57, 62], a + 10, 1.3, 1.2, 3600); s.k(a + 10); s.FX.add(sweep(1.5), a + 11.5, .8); [s.DR.add(tick(2600), a + 11.5 + 3 * (1 - (1 - i / 40) ** 2), .5) for i in range(40)]; s.FX.add(boom(1.8), a + 14.5, .9); s.stab(up(C[1][1], 0), a + 14.5, 1., .7); s.roll(a + 15.75, a + 16.5, .35)
    a = 39.5; s.FX.add(boom(1.8), a, 1.); s.stab(up(C[0][1]), a, 1.2, .6); s.stab(up(C[1][1]), a + 1, 1.1, .5); s.FX.add(fall(1.4), a + 2, .8); s.FX.add(boom(1.8), a + 2, 1.1); s.stab([50, 53, 57], a + 2, 1.2, .9, 3000)
    for b in range(4): s.k(a + 2 + b, .8); s.DR.add(hat(.1, 6000), a + 2.5 + b, .6); s.BS.add(bass(C[1][0], .25), a + 2.5 + b, .8)
    s.roll(a + 5, a + 6, .4); b0 = a + 6; s.FX.add(boom(1.6), b0, 1.); s.stab(up(C[2][1]), b0, 1.2, .5); s.stab(up(C[3][1]), b0 + .6, 1.1, .5)
    for b in range(7): s.k(b0 + b); s.DR.add(hat(.1, 6000), b0 + b + .5, .7); [s.DR.add(hat(.03, 9000), b0 + b + q * .25, .3) for q in range(4)]; s.DR.add(clap(), b0 + b, .85) if b % 2 else 0; r, c = C[(0, 0, 1, 1, 2, 2, 3)[b]]; s.BS.add(bass(r, .26), b0 + b + .5, .95); s.BS.add(bass(r + 12, .14), b0 + b + .75, .7); s.CH.add(stab(tuple(up(c)), .26, 4200), b0 + b + .5, .5); [s.note(c[(q + b) % 3] + 24, b0 + b + q * .25, .3, .3, .5, (-1) ** q * .3) for q in range(4)] if b > 1 else 0
    ending(s, 52.5, 2); s.finish('stay')
{'signals': signals, 'wallet': wallet, 'stay': stay}[sys.argv[1]]()

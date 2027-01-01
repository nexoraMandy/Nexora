"""AULD LANG SWING: the music of FOURTEEN FILES. 150 to the minute with a swing: a beat is .4 s = 12 pictures, a bar 1.6 s, and the fourteen cases are one chorus of thirty-two bars (A A B A), each played by somebody else. The tune
under all of it is Auld Lang Syne (Scots air, 18th century, nobody's), hidden in D minor and walked over by the bass: nobody is supposed to notice before midnight, when the band turns to F major and plays it open.
Everything is a recording of a real instrument (CC0; ../last-show/band.py and stage.py).
    NXV_WORK=… NXV_BAND=… python3 music.py → $NXV_WORK/music.wav"""
import os, sys
import numpy as np, soundfile as sf
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/../last-show'); from band import Part, SR, K, V, C, rnd; import stage
B, BAR, LEN = .4, 1.6, 89.6; DR = K + 'karoryfer.swirly-drums/Samples/'; rnd.seed(2027); r = np.random.default_rng(2027); X = {}
LV = dict(bass=-17.5, piano=-24, low=-25, clar=-22.5, trumpet=-22.5, open=-22.5, stab=-24, bone=-23, bonest=-24, tuba=-23.5, vibes=-24.5, glock=-29, xylo=-25.5, pizz=-26, cpizz=-26, violin=-23.5, viola=-27, cello=-25, ctrem=-27, vtrem=-29, harp=-26, honky=-25.5, bsst=-25, bowed=-30, flute=-25, ride=-34.5, hats=-35, brush=-32, orch=-21.5, box=-24)
KEY = dict(low='piano', box='glock')
P = lambda n: X.setdefault(n, Part(n, LEN)); sw = lambda q: (lambda a, f: a + (f * 4 / 3 if f <= .5 else 2 / 3 + (f - .5) * 2 / 3))(*divmod(q, 1.0)); T = lambda t0, q, late=0.: t0 + sw(q) * B + late
def note(p, t, n, d, v=.6, **o):
    v = min(v, 1.)
    try: P(p).note(t, n, d, v, **({'k': KEY[p]} if p in KEY else {}), **o)
    except ValueError: P(p).note(t, n, min(d, .3), v, **({'k': KEY[p]} if p in KEY else {}), **{**o, 'rel': .06, 'at': min(o.get('at', .004), .02)})
timp = lambda t, v, k: P('orch').hit(t, V + 'Percussion/Timpani/*.wav', v, k, d=1.2, rel=.5, cut=1700, hum=.0005)
def crash(t, k, d=1.6): P('orch').hit(t, DR + 'crash/crash_vl*.wav', .3, k, d=d, rel=.8, cut=6500, hum=.0005)
def splash(t, k): P('orch').hit(t, DR + 'splash/splash_vl*.wav', .4, k, d=.5, rel=.4, cut=7000, hum=.0005)
def snare(t, v, k=.5): P('brush').hit(t, DR + 'snare_main/snare_hit_vl*_top.wav', v, k, cut=6000, hum=.0015)
def kick(t, v=.4, k=.6): P('orch').hit(t, DR + 'marching_kick/marching_kick_vl*_reso.wav', v, k, d=.35, rel=.1, cut=900, hum=.001)
def roll(a, z, v0, v1, k=15): n = max(1, int((z - a) * k)); [timp(a + (z - a) * i / n, .3, v0 + (v1 - v0) * i / n) for i in range(n)]
def rush(a, z, v0, v1, k=20): n = max(1, int((z - a) * k)); [snare(a + (z - a) * i / n, .12 + .3 * i / n, v0 + (v1 - v0) * i / n) for i in range(n)]
def time_(t, bars=1, v=1., ride=1, stir=1):                                              # the drummer: brushes going round, the ride (ding, ding-a), the foot on two and four
    for b in range(int(bars * 4)):
        a = t + b * B; ride and P('ride').hit(a, DR + 'ride/ride_vl*.wav', .30 if b % 2 else .24, .55 * v, d=.5, rel=.3, cut=8200, hum=.002)
        if b % 2: ride and P('ride').hit(T(a, .5), DR + 'ride/ride_vl*.wav', .16, .36 * v, d=.3, rel=.2, cut=7600, hum=.002); P('hats').hit(a, DR + 'hat_foot/hh_foot_vl*.wav', .45, .6 * v, cut=7000, hum=.0015); snare(a, .16, .36 * v)
        stir and P('brush').hit(a, DR + f'snare_stir/stir_dl{1 + b % 4}_rr*.wav', .9, .30 * v, d=B * 1.1, off=.6 + .4 * (b % 3), at=.05, rel=.12)
# the harmony of eight bars: two chords in a bar (root of the bass, what the left hand holds)
DM, D6, GM, A7, BB, EH, F6, C7, AM = (38, (53, 57, 60, 64)), (38, (53, 57, 59, 64)), (43, (53, 58, 62, 65)), (45, (55, 58, 61, 65)), (46, (53, 57, 60, 62)), (40, (55, 58, 62, 64)), (41, (57, 60, 62, 67)), (36, (52, 58, 62, 64)), (45, (55, 60, 64, 67))
HA = [(DM, DM), (GM, A7), (DM, D6), (BB, A7), (DM, F6), (EH, A7), (BB, A7), (DM, DM)]; HB = [(F6, F6), (GM, C7), (AM, AM), (BB, BB), (DM, DM), (EH, A7), (BB, A7), (DM, DM)]
def walk(t, h, nx, v=.62):                                                              # four in a bar: root, a step or a chord note, root of the second chord, and the half tone below or above what comes next
    a, b = h[0][0], h[1][0]; up = [n - 12 if n > 50 else n for n in h[0][1]]; mid = b if b != a else a + 7 if a < 41 else a - 5; two = min(up, key=lambda n: abs(n - (a + mid) / 2) + (n == a) * 9); four = nx + (1 if nx < mid else -1)
    for q, (n, k) in enumerate(((a, 1.), (two, .82), (mid, .95), (four, .85))): note('bass', t + q * B - .004, n, B * .92, v * k, rel=.06, hum=.0025)
    r.random() < .4 and note('bass', T(t, 3.5), nx, .09, v * .45, rel=.04, hum=.002)
def comp(t, h, v=.40, kind=0, who='piano'):                                               # the left hand answers between the beats
    for q, d in ((0, .5), (1.5, .16)) if kind == 0 else ((1.5, .3), (3.5, .16)) if kind == 1 else ((1, .14), (3, .14)): [note(who, T(t, q) + .003 * j, n, d * B * 1.6, v, rel=.07, hum=.003) for j, n in enumerate(h[1 if q >= 2 else 0][1])]
# ---- the tune (F major pentatonic; it sits on D minor as if it had been written there): a bar a line, (beat, note, beats)
TA = [[(-1, 60, .9), (0, 65, 1.4), (1.5, 65, .45), (2, 65, .9), (3, 69, .9)], [(0, 67, 1.4), (1.5, 65, .45), (2, 67, .9), (3, 69, .9)], [(0, 65, 1.4), (1.5, 65, .45), (2, 69, .9), (3, 72, .9)], [(0, 74, 2.8)],
      [(-1, 74, .9), (0, 72, 1.4), (1.5, 69, .45), (2, 69, .9), (3, 65, .9)], [(0, 67, 1.4), (1.5, 65, .45), (2, 67, .9), (3, 69, .9)], [(0, 65, 1.4), (1.5, 62, .45), (2, 62, .9), (3, 60, .9)], [(0, 65, 2.8)]]
TB = [[(-1, 74, .9), (0, 72, 1.4), (1.5, 69, .45), (2, 69, .9), (3, 65, .9)], [(0, 67, 1.4), (1.5, 65, .45), (2, 67, .9), (3, 74, .9)], [(0, 72, 1.4), (1.5, 69, .45), (2, 69, .9), (3, 72, .9)], [(0, 74, 2.8)]] + TA[4:]
def tune(p, t, bars, v=.62, up=0, short=1., line=1, **o):                                 # line: in one breath
    N = [(T(t + j * BAR, q), n + up, d * B * short, .15 if q in (0, 2) else 0) for j, b in enumerate(bars) for q, n, d in b if q >= 0 or j or o.get('pick', 1)]; o.pop('pick', 0)
    if line: P(p).line(N, v=v, **o)
    else: [note(p, a, n, d, v * (1 + a_), rel=.08, hum=.004, **o) for a, n, d, a_ in N]
def sting(t, ns, v=.7, d=.16): [note(p, t, n + u, d, v, rel=.08, hum=.001) for n in ns for p, u in (('bonest', 0), ('stab', 12))]; [note('piano', t, n, d, v * .9, rel=.08, hum=.001) for n in ns]; note('bass', t - .003, ns[0] - 12 if ns[0] > 49 else ns[0], d * 1.6, v, rel=.07, hum=.001)
def pad(p, t, ns, d, v=.34, at=.3, rel=.4, sw=None): [note(p, t, n, d, v, at=at, rel=rel, **({'swell': sw} if sw else {})) for n in ns]
def run(p, t, ns, dt, v=.5, d=None, **o): [note(p, t + dt * i, n, d or dt * .9, v, rel=o.get('rel', .06), hum=.002) for i, n in enumerate(ns)]
bar = lambda n, c=9.6: c + BAR * n
# 0 – 3.2 · a tube warms up; from far away, the first notes of something everybody knows
pad('ctrem', .3, (38, 45), 2.8, .26, at=1.4, rel=.2, sw=[(0, .3), (.8, .8), (1, 1.3)]); [note('vibes', T(1.2, q), n, d, .32, rel=.7) for q, n, d in ((0, 60, 1.), (1, 65, 1.4), (2.5, 65, .4), (3, 65, .9), (4, 69, 1.4))]; note('bass', .1, 38, 1.4, .46, rel=.5); note('bass', 2.4, 45, .5, .42, rel=.2); [note('bass', 2.8 + .2 * i, n, .16, .5, rel=.05) for i, n in enumerate((40, 37))]
time_(1.6, 1, .5, ride=0)
# 3.2 – 8 · her. Two in a bar; the piano says very little
for j, (h, nx) in enumerate(((HA[0], 43), (HA[1], 38), (HA[2], 45))): t = 3.2 + BAR * j; note('bass', t, h[0][0], .7, .55, rel=.1); note('bass', t + 2 * B, h[1][0] if h[1][0] != h[0][0] else 45, .55, .50, rel=.1); note('bass', T(t, 3.5), nx + 1, .10, .34, rel=.05); time_(t, 1, .55, ride=0); comp(t, h, .27, 1)
run('vibes', 6.2, (69, 72, 76), .07, .28, .8, rel=.7)
# 8 – 9.6 · the finger comes down: nobody plays; everybody on the key
run('cpizz', 8.0, (45, 46, 47, 48, 49), .16, .42, .12); rush(8.2, 8.78, .03, .34); sting(8.8, (50, 57, 61, 65), .92, .34); timp(8.8, .95, 1.1); crash(8.8, .40); run('clar', 9.2, (57, 60, 62, 64), .1, .55, .09)
# ---- the chorus: who has the tune, and what the case does to it
for n in range(32):
    h = (HA, HA, HB, HA)[n // 8][n % 8]; nx = (HA, HA, HB, HA)[min(n + 1, 31) // 8][(n + 1) % 8][0][0]; t = bar(n); off = n in (10, 11, 12) or n >= 26
    if off: continue
    walk(t, h, nx, .64 if n < 28 else .5); time_(t, 1, .62 if n in (13, 14, 15) else .9, stir=n % 2); comp(t, h, .40, n % 3, 'piano')
# 001 the till: a clarinet, and a bell for every sack
tune('clar', bar(0), TA[0:2], .66); [note('box', bar(0) + 1.22 + B * i, n, .5, .5, rel=.5) for i, n in enumerate((81, 84, 86, 89, 93))]
# 002 nineteen seconds: the wood ticks, then the floor is gone
tune('clar', bar(2), TA[2:4], .60, pick=0); [note('xylo', bar(2) + .8 + .2 * i, 74 if i % 2 else 81, .08, .40 + .03 * i, rel=.05, hum=.001) for i in range(9)]; run('piano', bar(2) + 2.6, (86, 82, 79, 74, 70, 67, 62), .05, .55); timp(bar(2) + 2.6, .7, .8)
# 003 twenty-five of them fall
tune('trumpet', bar(4), TA[4:6], .60); [note('xylo', bar(4) + 1.0 + .068 * i, (89, 86, 84, 81, 79, 77, 74, 72, 69, 67, 65, 62, 60, 57)[i % 14] - 12 * (i // 14) + 5 * (i // 14), .05, .34 + .012 * i, rel=.05, hum=.001) for i in range(25)]; sting(bar(4) + 2.86, (50, 56, 62), .6)
# 004 clean hands: the mute, on tiptoe
tune('trumpet', bar(6), TA[6:8], .58, pick=0); run('pizz', bar(6) + .8, (69, 74, 70, 77, 72, 76, 69, 74, 70, 77, 72), .128, .46, .1); [note('bonest', bar(6) + 2.18 + .09 * i, n, .07, .5, rel=.05, hum=.001) for i, n in enumerate((57, 56, 55, 54, 53))]
# 005 two payments: one asks, the other answers
P('bone').line([(T(bar(8), q), n - 12, d * B, 0) for q, n, d in TA[0][1:]], v=.60); P('clar').line([(T(bar(9), q), n, d * B, 0) for q, n, d in TA[1]], v=.58); sting(bar(8) + 2.15, (57, 61, 64), .5)
# 006 the music box: the band stops, the comb plays, always the same, a little too even
BOX = [65, 69, 72, 69, 67, 70, 74, 70]; [note('box', bar(10) + .2 * i, BOX[i % 8] + 12, .3, .50 if i % 4 else .62, rel=.5, hum=.0005) for i in range(22)]; [note('harp', bar(10) + .8 * i, (53, 55)[i % 2], .6, .30, rel=.4, hum=.001) for i in range(6)]; pad('ctrem', bar(11), (50, 56), 3.1, .24, at=.8, rel=.06, sw=[(0, .3), (1, 1.5)]); note('box', bar(12) + 1.24, 83, .3, .34, rel=.3)
# 007 not a sale: a low fire; the stamp; and it lifts
pad('cello', bar(13), (46, 53), 2.3, .34, at=.3, rel=.1); P('bone').line([(T(bar(13), q), n - 12, d * B, 0) for q, n, d in TA[4]], v=.56); sting(bar(13) + 2.4, (50, 57, 62, 65), .85, .24); timp(bar(13) + 2.4, .9, 1.); P('open').line([(T(bar(14), 2.5) + .2, 65, .2, 0), (T(bar(15), 0), 69, .35, .2), (T(bar(15), 1), 72, .35, 0), (T(bar(15), 2), 77, .55, .3)], v=.50)
# 008 four signatures: four strokes of the bow, and a question
tune('viola', bar(16), TB[0:2], .52); [note('cpizz', bar(16) + .85 + .475 * i, n, .2, .62, rel=.1) for i, n in enumerate((45, 48, 50, 53))]; pad('vtrem', bar(17), (74, 80), 1.55, .28, at=.6, rel=.04, sw=[(0, .3), (1, 1.4)])
# 009 the suitcase hops: tuba and piccolo ideas
[note('tuba', bar(18) + .8 + a, n, .18, .7, rel=.08, hum=.001) for a, n in ((0, 45), (.4, 40), (.8, 46), (1.2, 41), (1.6, 45), (2.0, 38))]; tune('flute', bar(18), TB[2:4], .50, 12, pick=0); [run('harp', bar(18) + a, (69, 74, 77, 81), .035, .4, .3, rel=.3) for a in (1.38, 2.18, 2.98)]
# 010 faster than you: xylophone, always just before
[(note('xylo', bar(20) + .8 + B * i - .05, n, .07, .72, rel=.05, hum=.0005), note('xylo', bar(20) + .8 + B * i, n + 12, .1, .82, rel=.07, hum=.0005), snare(bar(20) + .8 + B * i, .4, .5)) for i, n in enumerate((69, 72, 70, 74, 73, 76))]; tune('clar', bar(20), TB[4:6], .46)
# 011 one, two, four …: the same three notes from more and more players
for i, a in enumerate((.8, 1.0, 1.2, 1.4, 1.6, 1.8, 2.0)):
    for p, u in (('clar', 0), ('pizz', 0), ('xylo', 12), ('stab', 0), ('vibes', 0), ('bonest', -12), ('piano', 12))[:i + 1]: note(p, bar(22) + a, (65, 67, 69, 70, 72, 74, 76)[i] + u, .13, .46 + .03 * i, rel=.06, hum=.001)
note('vibes', bar(22) + 2.3, 77, .9, .5, rel=.6); note('box', bar(22) + 2.32, 89, .6, .42, rel=.5)
# 012 bread: six cuts, stride piano
for i in range(6): a = bar(24) + .8 + .4 * i; note('low', a, (38, 45)[i % 2] - 12 * (i % 2 == 0) + 0, .14, .6, rel=.05); [note('honky', T(a, .5), n, .09, .44, rel=.05) for n in (62, 65, 69)]; snare(a + .02, .3, .34)
tune('honky', bar(24), TA[0:2], .58, 12, line=0)
# 013 strings attached: a march for tin feet; she looks up; and there is somebody there
for i in range(6): t = bar(26) + .8 * i; note('bsst', t, (38, 45)[i % 2], .16, .66, rel=.06); note('tuba', t, (38, 33)[i % 2], .16, .5, rel=.06); [note('honky', t + .4, n, .10, .42, rel=.05) for n in (57, 62, 65)]; snare(t + .4, .3, .42); i < 3 and snare(T(t + .4, .5), .15, .3)
tune('xylo', bar(26), TA[2:4], .52, 12, line=0, short=.4); pad('ctrem', bar(27) + .8, (50, 56), 3.9, .30, at=1.2, rel=.05, sw=[(0, .3), (.6, .8), (1, 1.6)]); pad('vtrem', bar(28) + .8, (74, 80), 2.35, .26, at=1., rel=.04, sw=[(0, .3), (1, 1.6)]); sting(bar(29), (50, 56, 60, 65), .5, .3); [note('bowed', bar(29), n, 1.4, .36, at=.5, rel=.2) for n in (68, 74)]
# 014 the double: every note is said twice
[(note('vibes', T(bar(30), q), n, d * B, .46, rel=.6), note('bowed', T(bar(30), q) + .2, n, d * B + .2, .30, at=.10, rel=.4)) for q, n, d in ((0, 65, 1.4), (1.5, 65, .4), (2, 69, .9), (3, 72, .9), (4, 74, 1.4))]; note('bass', bar(30), 46, 1.2, .5, rel=.3); note('bass', bar(31), 45, .7, .5, rel=.2); pad('vtrem', bar(31) - .3, (73, 79, 82), 1.46, .34, at=.7, rel=.02, sw=[(0, .2), (1, 1.8)]); roll(59.7, 60.36, .05, .55)
# 60.8 – 67.2 · all of them. The tune, for once at its own pace
timp(60.8, .8, .9); crash(60.8, .22, 2.4); note('bass', 60.8, 38, 1.4, .6, rel=.4)
for j, (lo, c) in enumerate(((41, (57, 60, 65)), (36, (55, 58, 64)), (38, (57, 60, 65)), (34, (58, 62, 65)))): t = 60.8 + BAR * j; pad('viola', t + .05, c, 1.6, .30, at=.35, rel=.35); pad('cello', t + .05, (lo + 12,), 1.6, .32, at=.3, rel=.3); j and note('bass', t, lo if lo > 35 else lo + 12, 1.2, .44, rel=.3); [note('harp', t + .2 * q, (c[0] - 12, c[0], c[1], c[2], c[1] + 12, c[2] + 12, c[1] + 12, c[2])[q], .4, .26, rel=.5) for q in range(8)]
P('clar').line([(60.8 + .4 * q, n, d * .4, a) for q, n, d, a in ((1, 60, .95, 0), (2, 65, 1.45, .1), (3.5, 65, .5, 0), (4, 65, .95, 0), (5, 69, .95, .2), (6, 67, 1.45, 0), (7.5, 65, .5, 0), (8, 67, .95, 0), (9, 69, .95, .1), (10, 65, 1.45, 0), (11.5, 65, .5, 0), (12, 69, .95, .1), (13, 72, .95, .2), (14, 74, 1.7, .3))], v=.40, vib=16, arch=.3)
# 67.2 – 70.4 · four, three, two, one
for j in range(4):
    t = 67.2 + .8 * j; u = (0, 1, 2, 4)[j]; g = .55 + .11 * j; note('bass', t, 36 + (0, 1, 2, 4)[j], .34, g + .1, rel=.07, hum=.001); note('low', t, 36 + u, .3, g, rel=.07, hum=.001); [note(p, t, n + u, .26, g, rel=.08, hum=.001) for n in (55, 58, 64) for p in ('bonest', 'piano')]; timp(t, .7, .5 + .13 * j); [note('pizz', t + .2 * q, (67, 70, 72, 76)[q] + u, .12, .42 + .06 * j, rel=.06, hum=.001) for q in range(4)]; snare(t + .4, .3 + .08 * j, .5); j > 1 and [snare(t + a, .3, .34) for a in (.2, .6)]
rush(69.0, 70.38, .06, .62, 22); roll(69.4, 70.38, .10, .80); pad('vtrem', 68.8, (79, 82, 88), 1.58, .42, at=.5, rel=.02, sw=[(0, .3), (1, 1.8)]); run('clar', 70.0, (67, 69, 70, 72, 74, 76), .066, .7, .06); note('open', 70.0, 74, .34, .66, rel=.04)
# 70.4 – 80 · midnight, in F: the whole band, and at last the tune as everybody sings it
MJ = [((41, (57, 60, 65)), (38, (57, 60, 65))), ((43, (58, 62, 65)), (36, (58, 60, 64))), ((41, (57, 60, 65)), (45, (57, 60, 63))), ((46, (58, 62, 65)), (46, (58, 61, 65))), ((41, (57, 60, 65)), (38, (57, 60, 66))), ((43, (58, 62, 65)), (36, (58, 60, 64)))]
timp(70.4, 1., 1.3); crash(70.4, .55, 2.6); kick(70.4, .8, .9)
for j, h in enumerate(MJ):
    t = 70.4 + BAR * j; f = 1. if j < 3 else .52; nx = MJ[min(j + 1, 5)][0][0]; walk(t, h, nx, .72 * (1 if j < 3 else .8)); time_(t, 1, 1.25 * f + .15); comp(t, h, .5 * f + .06, j % 2)
    for q, d in ((0, .9), (1.5, .3), (3, .5)) if j < 3 else ((1.5, .3),): [note('bone', T(t, q), n, d * B, .52 * f, rel=.09, swell=[(0, 1.1), (.4, .7), (1, .6)], hum=.002) for n in h[1 if q >= 2 else 0][1][:2]]
    if j < 3: kick(t, .5, .5); snare(t + B, .5, .55); snare(t + 3 * B, .55, .6); [note('tuba', t + q * B, h[q // 2][0], .28, .6, rel=.08) for q in (0, 2)]
for p, up, v in (('open', 0, .74), ('violin', 12, .56), ('clar', 12, .52)): P(p).line([(T(70.4 + BAR * j, q), n + up, d * B, .15 if q in (0, 2) else 0) for j in range(3) for q, n, d in TB[j] if q >= 0], v=v, vib=22 if p == 'violin' else 12)
[note('box', T(70.4, q), n + 12, .3, .5, rel=.4) for q, n in ((0, 84), (1.5, 81), (2, 81), (3, 77), (4, 79), (5.5, 77), (6, 79), (7, 86), (8, 84), (9.5, 81), (10, 81), (11, 84))]; crash(75.2, .24, 1.6)
P('violin').line([(75.2, 86, 1.1, .1)] + [(T(75.2 + BAR, q), n + 12, d * B, 0) for q, n, d in TA[4]] + [(T(75.2 + 2 * BAR, q), n + 12, d * B, 0) for q, n, d in TA[5]], v=.40, vib=22)
snare(79.6, .5, .5); sting(79.6, (55, 58, 64), .5, .12)
# 80 – 84.8 · one more number. Only the keys; then a low string and a mute that asks
note('bass', 81.4, 38, .5, .6, rel=.2); note('bass', 81.6, 38, 1.1, .50, rel=.3); pad('ctrem', 81.7, (50, 56), 1.45, .28, at=.5, rel=.05, sw=[(0, .3), (1, 1.3)]); P('trumpet').line([(82.0, 65, .3, 0), (82.4, 68, .5, .1)], v=.34); [note('bass', 83.2 + a, n, .3, .42, rel=.08) for a, n in ((.4, 38), (.8, 41), (1.2, 44))]
# 84.8 – end · the sign; and the last line of the song, which he left out until now
note('bass', 84.8, 38, 1.3, .7, rel=.4); [note(p, 84.8, n, 1., .5, rel=.4, swell=[(0, 1.1), (.2, .5), (1, .3)]) for n in (50, 57, 60, 65) for p in ('bone',)]; crash(84.8, .22, 2.2); timp(84.8, .7, .8)
for t, h, nx in ((84.8, HA[0], 46), (86.4, HA[6], 38)): time_(t, 1, .6); comp(t, h, .30, 1); t > 85 and walk(t, h, nx, .46)
P('clar').line([(T(85.2, q), n, d * B, 0) for q, n, d in ((1, 69, .45), (1.5, 67, .45), (2, 65, .9))], v=.40); P('clar').line([(T(86.4, q) + 0., n, d * B, 0) for q, n, d in ((0, 65, 1.4), (1.5, 62, .45), (2, 62, .9), (3, 60, .9), (4, 65, 3.2))], v=.44, vib=18)
note('bass', 88.0, 38, .9, .54, rel=.5); [note('piano', 88.0 + .012 * j, n, 1.0, .32, rel=.6) for j, n in enumerate((53, 57, 60, 64))]; run('vibes', 88.3, (69, 72, 76, 79), .1, .30, .9, rel=.7); note('box', 88.8, 89, .5, .3, rel=.4)
stage.AT.update(xylo=(2.0, 3.0, 1.0, 1.0), honky=(-2.0, 2.8, 1.0, .85), bsst=(-1.2, 2.4, 1.1, 1.0), glock=(2.6, 3.0, 1.0, 1.1)); WHO = dict(low='piano', box='glock', ride='drums', hats='drums', brush='brush'); N = int(LEN * SR); dry, far = np.zeros((N, 2)), np.zeros((N, 2)); db = lambda x: 10 ** (x / 20)
if __name__ == '__main__':
    for n, p in X.items():
        x = p.y.astype(np.float64)[:N]; e = np.sqrt((x[:N // 2400 * 2400] ** 2).mean(1).reshape(-1, 2400).mean(1)); on = e[e > e.max() * .16]; x = x * db(LV[n]) / np.sqrt((on ** 2).mean()); a, b_, f = stage.place(x, WHO.get(n, n)); dry += a + .55 * b_; far += f
    y = dry + .36 * stage.tail(far, (1.4, 1.15, .65), seed=5); y = np.tanh(y * .8) / .8; t = np.arange(N) / SR
    y *= np.interp(t, [0, 3.0, 3.4, 7.9, 8.1, 51.0, 51.3, 55.8, 56.0, 60.7, 60.8], [1, 1, 1.32, 1.32, 1, 1, 1.75, 1.75, 1.15, 1, 1])[:, None]
    y *= np.interp(t, [0, 60.33, 60.39, 60.79, 60.80, 80.0, 80.08, 81.35, 81.4, 84.66, 84.74, 84.79, 84.8, LEN - .7, LEN - .05], [1, 1, .06, .06, 1, 1, .12, .12, 1, 1, .2, .2, 1, 1, 0])[:, None]
    sf.write(os.environ['NXV_WORK'] + '/music.wav', y, SR, subtype='FLOAT'); print(sorted(X), 'peak', round(float(np.abs(y).max()), 2)); print('by second', ' '.join(f'{s}:{20 * np.log10(np.sqrt((y[s * SR:(s + 1) * SR] ** 2).mean()) + 1e-9):.0f}' for s in range(89)))

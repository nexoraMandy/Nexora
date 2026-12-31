"""TWO OF HER: the tango of THE DOUBLE. D minor, 120 to the minute, two beats in a bar: a bar is one second, so the clock on the wall ticks on every first beat, and midnight (72 s) is a first beat too. A small typical orchestra: bandoneon
(two harmonicas), violins, piano, upright bass, with xylophone and timpani for the works. Everything is a recording of a real instrument (CC0; ../last-show/band.py and stage.py). The tune is original. When the double speaks, the
violin plays what the bandoneon has just played, a quarter of a second late. After midnight: Auld Lang Syne (Scots air, 18th century, nobody's), slow and in minor.
    NXV_WORK=… NXV_BAND=… python3 music.py → $NXV_WORK/music.wav"""
import glob, os, sys
import numpy as np, soundfile as sf
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/../last-show'); from band import Part, SR, K, V, C, rnd; import stage
B, LEN = .5, 102.4; DR = K + 'karoryfer.swirly-drums/Samples/'; rnd.seed(14); X = {}
LV = dict(bass=-18.5, bdn=-21.5, pah=-26, piano=-22.5, low=-23.5, violin=-23.5, viola=-27, cello=-23.5, pizz=-26.5, cpizz=-26, brush=-31, orch=-20.5, xylo=-26, ctrem=-26.5, vtrem=-28, harp=-26, bowed=-30, glass=-28.5, vibes=-26.5, clar=-25, bone=-25.5, tuba=-25, solo=-22, echo=-25.5, snare=-28)
KEY = dict(pah='bdn', low='piano', solo='bdn', echo='violin')
P = lambda n: X.setdefault(n, Part(n, LEN))
def note(p, t, n, d, v=.6, **o):
    try: P(p).note(t, n, d, v, **({'k': KEY[p]} if p in KEY else {}), **o)
    except ValueError: P(p).note(t, n, min(d, .3), v, **({'k': KEY[p]} if p in KEY else {}), **{**o, 'rel': .06, 'at': min(o.get('at', .004), .02)})      # a recording that is over sooner than the note
timp = lambda t, v, k: P('orch').hit(t, V + 'Percussion/Timpani/*.wav', v, k, d=1.2, rel=.5, cut=1700, hum=.0005)
def crash(t, k, d=1.6): P('orch').hit(t, DR + 'crash/crash_vl*.wav', .3, k, d=d, rel=.8, cut=6000, hum=.0005)
def snare(t, v, k=.5): P('snare').hit(t, DR + 'snare_main/snare_hit_vl*_top.wav', v, k, cut=6500, hum=.0015)
def roll(a, z, v0, v1, k=11): n = max(1, int((z - a) * k)); [timp(a + (z - a) * i / n, .3, v0 + (v1 - v0) * i / n) for i in range(n)]
# ---- the tune, one bar a line: (when in the bar, note, how long). Bars 0-7: the first half; 8-15: the second, higher
A7, DM, GM, EB, Dm7 = (57, 61, 64), (57, 62, 65), (58, 62, 67), (58, 63, 67), (56, 62, 65)
TUNE = [[(0, 69, .36), (.375, 70, .12), (.5, 69, .24), (.75, 65, .24)], [(0, 62, .42), (.5, 64, .12), (.625, 65, .12), (.75, 67, .12), (.875, 68, .12)], [(0, 69, .36), (.375, 67, .12), (.5, 64, .24), (.75, 61, .24)], [(0, 64, .42), (.5, 57, .12), (.625, 61, .12), (.75, 64, .12), (.875, 67, .12)],
        [(0, 70, .36), (.375, 74, .12), (.5, 70, .24), (.75, 67, .24)], [(0, 69, .36), (.375, 65, .12), (.5, 62, .24), (.75, 65, .24)], [(0, 63, .24), (.25, 67, .24), (.5, 61, .24), (.75, 64, .24)], [(0, 62, .24), (.5, 74, .18)],
        [(0, 77, .36), (.375, 76, .12), (.5, 74, .24), (.75, 69, .24)], [(0, 74, .48), (.5, 72, .12), (.625, 70, .12), (.75, 69, .12), (.875, 67, .12)], [(0, 76, .36), (.375, 74, .12), (.5, 73, .24), (.75, 69, .24)], [(0, 73, .42), (.5, 69, .12), (.625, 73, .12), (.75, 76, .12), (.875, 79, .12)],
        [(0, 82, .36), (.375, 81, .12), (.5, 79, .24), (.75, 74, .24)], [(0, 81, .36), (.375, 77, .12), (.5, 74, .24), (.75, 69, .24)], [(0, 75, .24), (.25, 70, .24), (.5, 73, .24), (.75, 76, .24)], [(0, 74, .24), (.5, 86, .18)]]
HARM = [(38, DM), (38, DM), (45, A7), (45, A7), (43, GM), (38, DM), (39, EB), (38, DM)] * 2
def tune(t, i, v=.62, who=('bdn',), up=0, late=0., short=1.): [note(p, t + a + late, n + up, d * short, v * (1.12 if a in (0, .5) else .92), rel=.05, at=.006, hum=.003) for p in who for a, n, d in TUNE[i]]
def drag(t, n, v=.6):                                                               # the arrastre: the bass is pulled up into the beat
    for j in range(3): note('bass', t - .19 + .06 * j, n - 3 + j, .07, v * (.45 + .15 * j), rel=.03, hum=.001); note('cpizz', t - .19 + .06 * j, n + 9 + j, .06, v * .5, rel=.03, hum=.001)
def marc(t, i, v=.6, ch=.55, sync=0, pull=0):                                       # the four in the floor: bass and piano on each beat, short chords; or the syncopa
    lo, c = HARM[i]
    if pull: drag(t, lo, v)
    for q, k in ((0, 1.), (.5, .82)): note('bass', t + q - .003, lo if q == 0 else (lo + 7 if lo < 43 else lo - 5), .34, v * k, rel=.08, hum=.0015); note('low', t + q, lo, .26, v * k * .95, rel=.08, hum=.0015)
    for q, k in (((.125, .8), (.25, 1.15), (.625, .8), (.75, 1.)) if sync else ((0, 1.1), (.5, .95))): [note('pah', t + q + .003 * j, n, .13, ch * k, at=.008, rel=.05, hum=.002) for j, n in enumerate(c)]; [note('piano', t + q + .002 * j, n + 12, .12, ch * k * .8, rel=.05, hum=.002) for j, n in enumerate(c)]
def chan(t, lo, c, v=.9, d=.34): note('bass', t - .003, lo, d, v, rel=.12, hum=.0008); note('low', t, lo, d, v, rel=.12, hum=.0008); [note('low', t, lo - 12, d, v, rel=.12, hum=.0008) for _ in (0,)]; [note(p, t, n + u, d, v * .95, at=.005, rel=.09, hum=.0008) for n in c for p, u in (('bdn', 0), ('piano', 12), ('violin', 12))]; timp(t, .8, .75 * v)
def pad(p, t, ns, d, v=.34, at=.3, rel=.4, sw=None): [note(p, t, n, d, v, at=at, rel=rel, **({'swell': sw} if sw else {})) for n in ns]
# 0 – 3 · the clock. Something is already playing in the next room
pad('ctrem', 0, (38, 45), 2.9, .30, at=1.6, rel=.1, sw=[(0, .3), (.8, .8), (1, 1.5)]); note('vibes', .5, 69, .9, .30, rel=.6); note('vibes', 1., 70, .5, .28, rel=.5); note('vibes', 1.5, 69, .9, .30, rel=.6); note('vibes', 2., 65, .9, .30, rel=.6); note('bass', 0, 26 + 12, 1.2, .5, rel=.4); note('bass', 2, 38, .4, .5, rel=.2); roll(2.2, 3., .05, .42); [note('piano', 2.5 + .125 * i, n, .12, .4 + .07 * i, rel=.05) for i, n in enumerate((57, 61, 64, 67))]
# 3 – 6 · the ball
for j, i in enumerate((0, 1, 2)): tune(3 + j, i, .78, ('bdn', 'violin')); marc(3 + j, i, .80, .66, sync=j == 1, pull=j == 0); snare(3 + j, .3); snare(3.75 + j, .25, .35)
timp(3, .9, 1.); crash(3, .34); tune(3, 0, .5, ('violin',), 12); [note('piano', 5.5 + .125 * i, n, .12, .6, rel=.05) for i, n in enumerate((81, 79, 76, 73))]
# 6 – 10 · her face: the orchestra steps back
for j, i in enumerate((3, 4, 5, 6)): marc(6 + j, i, .46, .26); [note('pizz', 6 + j + a, n + 12, .14, .40, rel=.1) for a, n, d in TUNE[i] if d > .2]; tune(6 + j, i, .30, ('bdn',), 0, short=.9) if j > 2 else None
roll(9.4, 10., .08, .4); [note('piano', 9.5 + .125 * i, n, .12, .5, rel=.05) for i, n in enumerate((69, 73, 76, 81))]
# 10 – 14 · among the dancers; then every head turns, and the orchestra stops with them
for j, i in enumerate((8, 9)): tune(10 + j, i, .74, ('bdn', 'violin')); marc(10 + j, i, .74, .6, sync=j == 1, pull=j == 0); snare(10 + j, .3); snare(10.75 + j, .25, .35)
timp(10, .8, .8)
for j, (lo, c) in enumerate(((45, A7), (46, (58, 62, 65)), (47, (59, 62, 68)), (49, (61, 64, 70)))): chan(12 + .5 * j, lo, c, .62 + .08 * j, .16)
pad('vtrem', 13.5, (76, 82), .5, .40, at=.02, rel=.06)
# 14 – 20 · the bandoneon says it, the violin says it again, a quarter of a second late
for j, i in enumerate((0, 1, 2, 3)): tune(14 + j, i, .40, ('solo',), short=1.); tune(14 + j, i, .34, ('echo',), 12, late=.25, short=.9); lo = HARM[i][0]; note('bass', 14 + j, lo, .42, .46, rel=.1); note('bass', 14.5 + j, lo + (7 if lo < 43 else -5), .36, .36, rel=.1)
pad('vtrem', 18.2, (74, 80), 1.7, .30, at=.1, rel=.1, sw=[(0, .6), (.5, 1), (1, .5)]); pad('ctrem', 18.2, (50, 56), 1.7, .34, at=.05, rel=.1, sw=[(0, 1), (1, .5)]); note('bass', 18.2, 38, 1.2, .5, rel=.4); note('bass', 19.5, 45, .3, .5, rel=.1); drag(20, 38, .5)
# 20 – 28 · two cards: the same two notes at the beginning, the same two at the end. Then what is between them opens, leaf by leaf
for a, n in ((20, 62), (20.5, 69), (21.5, 70), (22, 69)): note('pizz', a, n, .2, .55, rel=.12); note('cpizz', a, n - 12, .2, .5, rel=.12); note('pizz', a + .125, n, .2, .42, rel=.12, hum=.001)
note('bass', 20, 38, .8, .55, rel=.2); note('bass', 21.5, 45, .4, .5, rel=.2); roll(22.4, 23, .05, .3)
for j, (lo, c) in enumerate(((38, DM), (41, (57, 60, 65)), (44, (56, 59, 65)), (45, (57, 61, 67)))): a = 23 + .5 * j; [note(p, a, n + u, .24, .50 + .09 * j, rel=.07, hum=.001) for n in c for p, u in (('piano', 12), ('pah', 0))]; note('bass', a, lo, .3, .6 + .07 * j, rel=.08); timp(a, .5, .35 + .1 * j); [note('harp', a + .035 * q, n, .5, .40, rel=.3, hum=.001) for q, n in enumerate((c[0] + 12, c[1] + 12, c[2] + 12, c[0] + 24))]
pad('vtrem', 24.75, (73, 79), 1.22, .40, at=.1, rel=.03, sw=[(0, .5), (1, 1.5)]); pad('ctrem', 24.75, (49, 55), 1.22, .40, at=.1, rel=.03, sw=[(0, .5), (1, 1.5)]); roll(25.2, 26, .1, .55)
chan(26, 38, (56, 62, 65), .92, .5); [note('bone', 26, n, 1.1, .5, rel=.5, swell=[(0, 1.1), (.15, .5), (1, .2)]) for n in (44, 50, 56)]; pad('viola', 26.4, (56, 62, 65), 1.4, .30, at=.3, rel=.3); note('bass', 27, 37, .4, .5, rel=.1); note('bass', 27.5, 36, .4, .55, rel=.1); roll(27.3, 28, .08, .5)
# 28 – 32 · the works: one little figure, again, and again, and again
FIG = (0, 69), (.125, 70), (.25, 69), (.375, 65), (.5, 62), (.625, 65), (.75, 61), (.875, 64)
for j in range(4):
    u = j; [note('xylo', 28 + j + a, n + u + 12, .1, .52 + .04 * j, rel=.08, hum=.0015) for a, n in FIG]; [note('piano', 28 + j + a, n + u, .1, .46 + .04 * j, rel=.05, hum=.0015) for a, n in FIG]; [note('clar', 28 + j + a, n + u + 12, .1, .40, rel=.05, hum=.002) for a, n in FIG]
    for q in (0, .5): note('bass', 28 + j + q, 38 + u, .3, .72, rel=.08, hum=.001); note('low', 28 + j + q, 26 + u, .22, .66, rel=.08, hum=.001); timp(28 + j + q, .7, .62); note('tuba', 28 + j + q, 38 + u, .22, .5, rel=.08); snare(28.25 + j + q, .3, .45)
    [note('bone', 28 + j + .5, n + u, .16, .48, rel=.08) for n in (50, 56, 62)]
# 32 – 36 · paper money, and crumbs
for j, i in enumerate((8, 9, 10, 11)): marc(32 + j, i, .50, .34, sync=j > 1); [note('pizz', 32 + j + a, n, .13, .46, rel=.09) for a, n, d in TUNE[i]]; j < 2 or [note('xylo', 32 + j + .0625 * q, (81, 82, 84, 86, 88, 89, 91, 93, 94, 93, 91, 89, 88, 86, 85, 82)[(q * 5 + j) % 16], .06, .30, rel=.07, hum=.003) for q in range(16)]
chan(33, 45, A7, .5, .16); drag(34, 43, .5)
# 36 – 44 · nobody laughs here: a cello, alone with the piano
P('cello').line([(36, 57, .5, 0), (36.5, 62, .75, .2), (37.25, 64, .25, 0), (37.5, 65, 1.0, .4), (38.5, 64, .5, 0), (39, 61, .95, .1)], v=.50, vib=28, breath=0, arch=.4); P('cello').line([(40, 57, .5, 0), (40.5, 58, .5, .2), (41, 62, .9, .4), (42, 61, .7, 0), (42.7, 58, .3, 0), (43, 57, .95, 0)], v=.52, vib=28, breath=0, arch=.4)
for a, lo, c in ((36, 38, DM), (37.5, 38, (57, 62, 65)), (39, 45, A7), (40, 43, GM), (41, 43, (58, 62, 67)), (42, 45, A7), (43, 45, (55, 61, 64))): note('low', a, lo, .9, .42, rel=.3); [note('piano', a + .5 + .01 * j, n, .4, .28, rel=.2) for j, n in enumerate(c)]; note('bass', a, lo, .8, .4, rel=.2)
note('glass', 42, 81, 1.6, .34, at=.3, rel=.4); note('vibes', 41, 86, .8, .34, rel=.5)
# 44 – 50 · the purse goes from hand to hand: the oldest tango there is, one foot after the other
HAB = ((0, 38), (.375, 45), (.5, 45), (.75, 49)), ((0, 38), (.375, 45), (.5, 41), (.75, 45)), ((0, 43), (.375, 50), (.5, 46), (.75, 50)), ((0, 45), (.375, 52), (.5, 49), (.75, 45))
for j, h in enumerate((0, 1, 2, 3, 1, 3)): [note('bass', 44 + j + a, n, .2, .62 if a in (0, .5) else .5, rel=.07) for a, n in HAB[h]]; [note('cpizz', 44 + j + a, n + 12, .15, .44, rel=.08) for a, n in HAB[h]]
P('solo').line([(44.5, 69, .25, 0), (44.75, 70, .25, 0), (45, 74, .5, .3), (45.5, 73, .25, 0), (45.75, 70, .25, 0), (46, 69, .75, .2), (46.75, 65, .25, 0), (47, 67, .5, .2), (47.5, 65, .25, 0), (47.75, 64, .25, 0), (48, 61, .5, .2), (48.5, 64, .25, 0), (48.75, 67, .25, 0), (49, 65, .5, 0), (49.5, 64, .45, 0)], v=.56, vib=12, k='bdn', breath=0, scoop=0, arch=.3)
for a, n in ((45, 74), (46, 77), (47, 79), (48, 81)): [note('harp', a - .16 + .04 * q, n - 12 + 3 * q, .3, .34, rel=.25, hum=.001) for q in range(5)]; snare(a, .4, .5); [note('piano', a, m, .15, .5, rel=.06) for m in (n, n - 5)]
# 50 – 58 · what she got wrong: a held breath. Before "Read the middle", nothing
pad('pah', 50, (57, 62), 3.8, .26, at=.6, rel=.4); note('pah', 50, 53, 1.9, .24, at=.6, rel=.3); note('pah', 52, 52, 1.8, .24, at=.3, rel=.4); note('bass', 50, 38, 1.4, .46, rel=.4); note('bass', 52, 37, 1.2, .44, rel=.4); note('bass', 54, 36, 1.0, .44, rel=.5); note('piano', 54, 63, .8, .34, rel=.5); note('piano', 54.5, 60, .8, .30, rel=.6)
note('piano', 56.5, 62, 1.2, .46, rel=.6); note('piano', 56.5, 74, 1.2, .36, rel=.6); note('low', 56.5, 26, 1.3, .55, rel=.6); note('bass', 56.5, 38, 1.2, .55, rel=.5); pad('vtrem', 56.9, (69, 75), 1.05, .30, at=.6, rel=.04, sw=[(0, .2), (1, 1.6)]); roll(57.4, 58, .05, .35)
# 58 – 62 · the hall of glasses: one tune, four times over itself
for q in range(4): [note(('vibes', 'pizz', 'glass', 'harp')[q], 58 + j + a + .25 * q, n + (12, 12, 12, 24)[q], d if q else .4, (.42, .36, .34, .30)[q], rel=(.3, .1, .2, .3)[q], **({'at': .05} if q == 2 else {})) for j, i in enumerate((0, 1, 2)) for a, n, d in TUNE[i] if d > .2]
note('bass', 58, 38, .9, .5, rel=.3); note('bass', 59, 41, .8, .45, rel=.3)
for j, (lo, c) in enumerate(((44, (56, 59, 65)), (45, (57, 60, 66)), (46, (58, 61, 67)), (47, (59, 62, 68)))): a = 60 + .5 * j; [note(p, a, n + u, .16, .44 + .08 * j, rel=.06, hum=.001) for n in c for p, u in (('piano', 12), ('pah', 0))]; note('bass', a, lo, .25, .6, rel=.07); timp(a, .5, .3 + .1 * j)
roll(61.5, 62, .3, .6, 13)
# 62 – 72 · ten bars, and each stands half a tone higher than the last
for j in range(10):
    t = 62 + j; u = j; g = .62 + .035 * j; chan(t, 38 + u, tuple(n + u for n in (57, 62, 65)) if j % 2 == 0 else tuple(n + u for n in (56, 60, 65)), g, .20); crash(t, .16 + .012 * j, .7); lo = 38 + u
    note('bass', t + .5, lo + 7 - (12 if lo + 7 > 50 else 0), .28, g, rel=.07); note('low', t + .5, lo, .22, g, rel=.07); snare(t + .5, .5, .6); j > 4 and [snare(t + a, .35, .4) for a in (.25, .625, .75, .875)]
    run = (62, 65, 69, 68, 69, 65, 62, 61); [note('violin', t + .125 * q, run[q] + u + 12 * (j > 5), .11, .50 + .03 * j, rel=.05, at=.006, hum=.002) for q in range(8) if q]; [note('piano', t + .125 * q, run[q] + u, .1, .46 + .03 * j, rel=.05, hum=.002) for q in range(8) if q]
    j > 6 and [note('xylo', t + .125 * q, run[q] + u + 12, .1, .5, rel=.06, hum=.002) for q in range(8) if q]; [note('bone', t, n + u, .5, .44 + .02 * j, rel=.1, swell=[(0, 1.1), (.3, .5), (1, .7)]) for n in (50, 57)] if j > 3 else None
roll(69, 71.95, .12, .80, 14); pad('vtrem', 70, (83, 86), 1.95, .5, at=.4, rel=.03, sw=[(0, .3), (1, 1.6)]); pad('ctrem', 70, (59, 62), 1.95, .5, at=.4, rel=.03, sw=[(0, .3), (1, 1.6)])
# 72 – 78 · midnight. The bell (mix.py), and a low string that does not know yet
note('bass', 72, 26 + 12, 2.6, .85, rel=1.4); note('low', 72, 26, 3., .8, rel=1.6); timp(72, .95, 1.1); crash(72, .30, 2.4); pad('bowed', 72.6, (69, 74), 4.6, .34, at=1.2, rel=.4); pad('glass', 73, (81, 88), 4.2, .32, at=1.4, rel=.3); pad('ctrem', 74.6, (50, 56), 2.88, .36, at=1.6, rel=.03, sw=[(0, .3), (1, 1.5)]); [note('harp', 73 + .18 * q, (98, 93, 89, 86, 81, 77, 74, 69, 65, 62, 57, 53, 50, 45, 41, 38)[q], .5, .30, rel=.5) for q in range(16)]
# 78 – 90 · Auld Lang Syne, as somebody plays it who stayed until the end
AULD = [(78, 62, .72, .1), (78.75, 62, .25, 0), (79, 62, .5, 0), (79.5, 65, .5, .2), (80, 64, .75, 0), (80.75, 62, .25, 0), (81, 64, .5, 0), (81.5, 65, .5, 0), (82, 62, .75, 0), (82.75, 62, .25, 0), (83, 65, .5, .1), (83.5, 69, .5, .2), (84, 70, 1.5, .5)]
P('solo').line(AULD, v=.46, vib=14, k='bdn', breath=0, scoop=0, arch=.34); note('bass', 78, 38, 1.6, .40, rel=.4); note('bass', 80, 45, 1.6, .40, rel=.4); note('bass', 82, 38, 1.4, .40, rel=.4); pad('viola', 80, (57, 61), 1.9, .24, at=.4, rel=.4); pad('viola', 82, (57, 62), 1.9, .26, at=.4, rel=.3)
P('violin').line([(85.5, 70, .5, 0), (86, 69, .75, .3), (86.75, 65, .25, 0), (87, 65, .5, 0), (87.5, 62, .5, 0), (88, 64, .75, .1), (88.75, 62, .25, 0), (89, 64, .5, 0), (89.5, 61, .48, 0)], v=.50, vib=24, breath=0, arch=.3)
for a, lo, c in ((84, 43, (55, 58, 62)), (86, 38, (57, 62, 65)), (88, 45, (57, 61, 64))): note('bass', a, lo, 1.7, .5, rel=.3); pad('viola', a, c, 1.95, .32, at=.25, rel=.3); pad('cello', a, (lo,), 1.95, .36, at=.2, rel=.3); [note('piano', a + .5 * q, c[q % 3] + 12, .45, .28, rel=.2) for q in range(4)]
# 90 – 96 · the folder: two feet that walk away. The stamp
for j, (lo, n) in enumerate(((38, 62), (37, 61), (36, 60), (35, 59), (34, 58), (33, 57), (33, 57))): note('bass', 90 + .5 * j, lo, .3, .5, rel=.08); note('cpizz', 90 + .5 * j, n, .15, .36, rel=.1)
roll(93.3, 94, .05, .4); timp(94, .85, 1.); note('bass', 94, 38, 1.3, .74, rel=.5); note('low', 94, 26, 1.3, .7, rel=.5); [note('bone', 94, n, 1.2, .42, rel=.5, swell=[(0, 1.1), (.15, .5), (1, .2)]) for n in (50, 56, 62)]; pad('vtrem', 94.6, (76, 82), 1.36, .34, at=.5, rel=.03, sw=[(0, .3), (1, 1.4)])
# 96 – end · the sign. The tune once more, far away; and the two chords every tango ends with, the last one almost not there
chan(96, 38, DM, .82, .6); crash(96, .2, 2.); pad('viola', 96.4, (57, 62, 65), 2.4, .30, at=.4, rel=.6)
P('solo').line([(97, 69, .36, .1), (97.375, 70, .125, 0), (97.5, 69, .25, 0), (97.75, 65, .25, 0), (98, 62, .5, 0), (98.5, 64, .125, 0), (98.625, 65, .125, 0), (98.75, 67, .125, 0), (98.875, 68, .125, 0), (99, 69, .375, .2), (99.375, 67, .125, 0), (99.5, 64, .25, 0), (99.75, 61, .22, 0)], v=.46, vib=8, k='bdn', breath=0, scoop=0, arch=.25); [note('bass', 97 + j, n, .3, .42, rel=.1) for j, n in ((0, 38), (.5, 45), (1, 38), (1.5, 45), (2, 45), (2.5, 40))]
chan(100, 45, A7, .74, .22); chan(100.5, 38, DM, .34, .30)
stage.AT.update(xylo=(2.0, 3.0, 1.0, 1.0)); WHO = dict(pah='bdn', solo='bdn', low='piano', echo='violin', snare='drums'); N = int(LEN * SR); dry, far = np.zeros((N, 2)), np.zeros((N, 2)); db = lambda x: 10 ** (x / 20)
for n, p in X.items():
    x = p.y.astype(np.float64)[:N]; e = np.sqrt((x[:N // 2400 * 2400] ** 2).mean(1).reshape(-1, 2400).mean(1)); on = e[e > e.max() * .16]; x = x * db(LV[n]) / np.sqrt((on ** 2).mean()); a, b_, f = stage.place(x, WHO.get(n, n)); dry += a + .55 * b_; far += f
y = dry + .42 * stage.tail(far, (1.7, 1.45, .75), seed=5); y = np.tanh(y * .8) / .8; t = np.arange(N) / SR
y *= np.interp(t, [0, 55.0, 55.5, 56.42, 56.48, LEN - .7, LEN - .05], [1, 1, .15, .15, 1, 1, 0])[:, None]                                        # silence is written too
if __name__ == '__main__': sf.write(os.environ['NXV_WORK'] + '/music.wav', y, SR, subtype='FLOAT'); print(sorted(X), 'peak', round(float(np.abs(y).max()), 2)); print('by second', ' '.join(f'{s}:{20 * np.log10(np.sqrt((y[s * SR:(s + 1) * SR] ** 2).mean()) + 1e-9):.0f}' for s in range(102)))

"""The music of STRINGS ATTACHED: an original march for a puppet house, D minor, 120 to the minute (a beat = .5 s, a bar of four = 2 s; every cut falls on a bar).
It is played almost only with PLUCKED strings, because every note of it is somebody pulling a string: pizzicato, harp, a mandolin that shakes. The little tune says
each note twice, like a machine. Whoever pulls has no tune at all, only one low chord that never resolves. When the strings go loose, the notes fall down with
them. It closes with the five notes that end every file. Played by band.py: free recordings (CC0) of real instruments.
    NXV_WORK=… python3 score.py → stems in NXV_WORK/stems/*.wav"""
import os
import numpy as np, soundfile as sf
from band import Part, SR, V, K, W, rnd
DUR = 77.5; BR = 2.0; B = BR / 4; b_ = lambda bar, q=0: bar * BR + q * B; os.makedirs(W + '/stems', exist_ok=True); P = lambda n, **o: Part(n, DUR, **o)
ms, bass, piano, vib, bow, gl, gls = P('strum', pan=.22, width=.8), P('bass', width=.5), P('piano', pan=-.20, width=.9), P('vibes', pan=.28), P('bowed', pan=.2), P('glock', pan=.34, width=.7), P('glass', pan=.1, width=1)
harp, tpt, opn, bones, tuba, horn, stab, bst = P('harp', pan=-.30, width=.9), P('trumpet', pan=.08), P('open', pan=.24), P('bone', pan=-.14), P('tuba', pan=-.05), P('horn', pan=-.28), P('stab', pan=.28), P('bonest', pan=-.20)
ct, vt, cel, vln, vla, pz, cpz = P('ctrem', pan=-.25), P('vtrem', pan=.25), P('cello', pan=-.22), P('violin', pan=.30), P('viola', pan=.05), P('pizz', pan=.36), P('cpizz', pan=-.36)
clar, bsn, slo, sax, bdn, flute = P('clar', pan=-.12), P('bsn', pan=-.16), P('slo', pan=.10), P('sax', pan=-.20), P('bdn', pan=.16, width=.8), P('flute', pan=.2)
br, orc = P('brush', width=1), P('orch', width=1)
D, Q = K + 'karoryfer.swirly-drums/Samples/', V + 'Percussion/'
drum = lambda t, v, d=None: orc.hit(t, Q + 'BDrumNewhit_v*_Sum.wav', v, 1.0, d=d, rel=.25); timp = lambda t, n, v, d=1.4: orc.hit(t, Q + 'Timpani/Timpani1_Hit_v*_Sum.wav', v, .9, d=d, rate=2 ** ((n - 41.46) / 12), rel=.4); gong = lambda t, w, g=.6, d=4: orc.hit(t, Q + f'gongHit_{w}.wav', 1, g, d=d, rel=1.6); swell = lambda t, w, g=.6, d=None, off=0: orc.hit(t, Q + f'susCymb1-cresc-{w}_v1.wav', 1, g, d=d, off=off); tri = lambda t, g=.3: orc.hit(t, Q + 'Triangle6-Hit_v*_Sum.wav', .9, g)
cym = lambda t, v, d=None: orc.hit(t, D + 'crash/crash_vl*.wav', v, .7, d=d, rel=.4); tap = lambda t, v: br.hit(t, D + 'snare_main/snare_hit_vl*_top.wav', v, .55, cut=6000)
def troll(t0, t1, n, a, z):                                                     # a roll on the timpani
    k = int((t1 - t0) / .085); [timp(t0 + (t1 - t0) * i / k, n, a + (z - a) * (i / k) ** 1.5, .3) for i in range(k)]
def stir(t, d, v=.4, k=0): br.hit(t, D + f'snare_stir/stir_dl{1 + k % 4}_rr*.wav', .9, v, d=d, off=.8 + .7 * (k % 5), at=.06, rel=.14)
SW = [(0, .70), (.20, .95), (.6, 1), (1, .60)]
def trem(t, n, d, v, r=.078, swell=1):                                          # plucked back and forth on two strings, faster than one can count
    k = max(1, int(round(d / r)))
    for i in range(k):
        u = i / max(1, k - 1); g = v * (.74 + .26 * np.sin(np.pi * min(1, u * 1.1 + .12)) if swell else 1) * (1.12 if i == 0 else (.94 if i % 2 else 1) * rnd.uniform(.92, 1.04)); ms.note(t + i * d / k, n, r * 1.25, g, rel=.07, hum=.002); ms.note(t + i * d / k + .004, n + .06, r * 1.25, g * .75, rel=.07, hum=.002)
# the tune, bar by bar: (beat, note, beats). Everything twice, like a machine
TUNE = [[(0, 74, .5), (.5, 74, .5), (1, 77, .5), (1.5, 74, .5), (2, 81, 1), (3, 80, .5), (3.5, 81, .5)], [(0, 79, .5), (.5, 79, .5), (1, 76, .5), (1.5, 73, .5), (2, 76, 1), (3, 69, 1)],
        [(0, 74, .5), (.5, 74, .5), (1, 77, .5), (1.5, 74, .5), (2, 82, 1), (3, 81, .5), (3.5, 79, .5)], [(0, 77, .5), (.5, 77, .5), (1, 76, .5), (1.5, 73, .5), (2, 74, 1.6)]]
CH = [(38, 45, [57, 62, 65]), (33, 40, [55, 61, 64]), (43, 38, [58, 62, 67]), (33, 38, [57, 61, 65])]
def sing(who, bar, k, tr=0, v=.6, sh=.55, **o):                                 # one bar of it, by somebody; short, as if a hand let go of every note
    for q, n, l in TUNE[k]:
        t, d = b_(bar, q) + .004, l * B; n += tr; a = v * (1.08 if q in (0, 2) else .92)
        if who is ms and l >= 1: trem(t, n, d * .95, a)
        elif who in (harp, piano, vib, gl, pz, cpz, ms): who.note(t, n, max(.12, d * sh), a, rel=.12)
        else: who.note(t, n, d * (sh if l < 1 else .82), a, bend=.5 if q == 0 else .2, bt=.05, vib=20 if l >= 1 else 0, at=o.get('at', .012), rel=.06)
def march(bar, k, v=.6, full=1, tr=0):                                          # low on one and three, high on two and four; and feet
    a, c, ns = CH[k]
    for q, lo in ((0, a), (2, c)): bass.note(b_(bar, q), lo + tr, .26, v * 1.1, rel=.05); cpz.note(b_(bar, q), lo + 12 + tr, .16, v); full and tuba.note(b_(bar, q), max(31, lo + tr), .20, v * .8)
    for q in (1, 3): pz.chord(b_(bar, q), [n + tr for n in ns], .12, v * .8, .004); harp.chord(b_(bar, q), [n + tr for n in ns], .3, v * .52, .004, rel=.1); full and horn.chord(b_(bar, q), [n + tr for n in ns[:2]], .13, v * .5, at=.008)
    for q in range(4): tap(b_(bar, q), v * (.62 if q % 2 else .40)); full > 1 and tap(b_(bar, q + .5), v * .24)
    full and [drum(b_(bar, q), v * .62) for q in (0, 2)]
def hitall(t, lo, ns, d, v): bones.chord(t, ns[:3], d, v * .9, at=.012, rel=.2, bend=.3); opn.chord(t, [n + 12 for n in ns[1:3]], d, v * .7, at=.012, rel=.2, bend=.3); tuba.note(t, max(31, lo), min(d, .5), v); piano.chord(t, [lo - 12, lo, lo + 12] + ns, d * 1.3, v * .85, .003, rel=.3); bass.note(t, lo, d, v); drum(t, v); timp(t, lo if lo > 34 else lo + 12, v * .9, min(1.8, d * 1.5)); stab.chord(t, [n + 12 for n in ns[1:3]], .14, v * .7); bst.chord(t, ns[:2], .14, v * .7)
def pluck(t, v=.6, ns=(38, 50, 57, 62)): pz.chord(t, [n + 12 for n in ns[1:]], .16, v, .003); cpz.chord(t, ns[:2], .22, v, .003); harp.chord(t, list(ns), .9, v * .8, .006, rel=.3); stab.chord(t, [ns[-1] + 1, ns[-1] + 7], .10, v * .5)
def dark(t, d, v=.6): bones.chord(t, [38, 45, 51], d, v, at=.25, rel=.3); tuba.note(t, 38, min(.5, d), v); bass.note(t, 26, d, v, rel=.4); bsn.chord(t, [44, 50], d, v * .6, at=.2, rel=.3); ct.chord(t, [38, 44], d, v * .7, at=.4, rel=.2)      # whoever pulls: one chord that never resolves
def fall_(t, n, d, v, down=9): slo.note(t, n, d, v, vib=0, at=.01, rel=.2, fall=down); cel.note(t, n - 12, d, v * .8, at=.02, rel=.2, fall=down); pz.note(t, n, .2, v)

# ===== bar 0 · her, and one string
harp.note(.255, 74, 1.7, .62, rel=.5); pz.note(.255, 74, .3, .7); gls.chord(.3, [74, 75], 1.6, .26, at=.8, rel=.1); bass.note(.02, 26, 1.8, .42, rel=.2); [tap(b_(0, q), .20) for q in (1, 2, 3)]; swell(b_(0, 2), 'Short', .5, .96, .7); troll(b_(0, 3), b_(1) - .02, 38, .12, .5)
# ===== bar 1-2 · eighty of them, exactly on the beat
hitall(b_(1), 38, [50, 57, 62], .30, .78); cym(b_(1), .5, 1.0)
for i in (0, 1): march(1 + i, i, .66, 1); sing(pz, 1 + i, i, 0, .74); sing(ms, 1 + i, i, 0, .56); sing(bsn, 1 + i, i, -24, .52)
sing(gl, 2, 1, 0, .28)
# ===== bar 3-5 · up the strings; a glove; no face
UP = [38, 41, 45, 50, 51, 53, 57, 56, 58, 62, 61, 63, 65, 69, 68, 70, 74, 73, 75, 77, 81, 80, 82, 86, 85, 87, 89, 93]
hitall(b_(3), 38, [50, 57, 62], .5, .6)
for i, n in enumerate(UP): t = b_(3) + .25 + i * .125; v = .34 + .010 * i; harp.note(t, n, .6, v, rel=.2, hum=.001); pz.note(t, n if n > 54 else n + 12, .1, v * .8, hum=.001); i > 12 and ms.note(t, n, .11, v * .8, hum=.001)
ct.chord(b_(3) + .3, [38, 45], 3.4, .40, at=1.4, rel=.2); vt.chord(b_(4), [69, 74, 80], 1.95, .36, at=1.2, rel=.05); swell(b_(4, 1), 'Short', .7, 1.46, .2)
gong(b_(4, 3.2), 'mf', .36, 4); dark(b_(5) - .3, 2.2, .62)
for i, t in enumerate((10, 10.5, 11, 11.5)): pluck(t, .56 + .06 * i, ((38, 50, 57, 62), (38, 51, 57, 63), (38, 50, 56, 62), (37, 49, 55, 61))[i]); timp(t, 38, .4 + .07 * i, .4)
# ===== bar 6 · follow the money
bass.note(b_(6), 38, .9, .5); vib.chord(b_(6), [65, 69, 76], 1.0, .30, .01); bass.note(b_(6, 2), 33, .8, .48); vib.chord(b_(6, 2), [67, 73, 76], .9, .26, .01); [tap(b_(6, q), .16) for q in (1, 3)]; clar.note(b_(6, 3), 69, .4, .30, bend=.4)
# ===== bar 7-9 · one of them under a lamp. A clock; a coin; and the arm goes up
for i in range(6): q = i * .5; cpz.note(b_(7) + q, 38 if i % 2 == 0 else 45, .14, .34); i % 2 and pz.note(b_(7) + q, 74, .08, .22)
bass.note(b_(7), 26, 1.4, .40, rel=.4); [gl.note(b_(7, q), n, .5, .24) for q, n in ((0, 86), (1, 89), (2, 88))]
COIN, YANK = 15.45, 17.45
[(gl.note(COIN + i * .055, n, .8, .44 - .04 * i, hum=.001), harp.note(COIN + i * .055, n - 12, .8, .40 - .03 * i, hum=.001)) for i, n in enumerate((81, 86, 89, 93))]; bass.note(b_(8), 34, .5, .42)
for i in range(3): cpz.note(b_(8) + i * .5, 38 if i % 2 == 0 else 45, .14, .36); tap(b_(8) + i * .5 + .25, .15)
troll(16.9, YANK - .02, 38, .08, .55); swell(YANK - .72, 'Short', .6, .72, .9)
hitall(YANK, 38, [50, 56, 62], .22, .80); pluck(YANK, .9, (38, 50, 56, 63)); vt.chord(YANK + .06, [74, 75, 80], .95, .50, at=.02, rel=.4)
bass.note(b_(9), 37, .8, .42); bass.note(b_(9, 2), 36, .8, .42); [cpz.note(b_(9, q), n, .16, .36) for q, n in ((0, 49), (1, 49), (2, 48), (3, 48))]; vt.chord(b_(9, .5), [73, 79], 1.6, .30, at=1.3, rel=.05); ms.note(b_(9, 3.5), 73, .2, .36)
# ===== bar 10-11 · out it goes, and back it comes
OUT, IN = (20.5, 22.0), (21.25, 22.75); RUN = [50, 53, 57, 62, 65, 69, 74, 77, 81, 86]
march(10, 0, .52, 0); march(11, 1, .54, 0)
for t in OUT: [(harp.note(t + i * .035, n, .5, .50 + .02 * i, hum=.001), pz.note(t + i * .035, n + (0 if n > 54 else 12), .1, .5, hum=.001)) for i, n in enumerate(RUN)]; gl.note(t + .33, 86, .5, .4); cym(t, .30, .5)
for t in IN: [(harp.note(t + i * .035, n - 1 if t > 22 else n, .5, .62 - .015 * i, hum=.001), ms.note(t + i * .035, n - 1 if t > 22 else n, .09, .5, hum=.001)) for i, n in enumerate(reversed(RUN))]; timp(t + .34, 38 if t < 22 else 33 + 12, .7, .6); bst.chord(t + .34, [50, 57], .12, .5)
# ===== bar 12-15 · nine signs, a beat each; then the show
UPS = [(38, [50, 57, 62]), (38, [50, 57, 62]), (39, [51, 57, 63]), (40, [52, 58, 64]), (41, [53, 57, 65]), (42, [54, 60, 66]), (43, [55, 58, 67]), (44, [56, 62, 68]), (45, [57, 61, 69])]
for i, (lo, ns) in enumerate(UPS): t = 24 + i * .5; w = .56 + .045 * i; bones.chord(t, ns, .16, w, at=.008, rel=.06); stab.chord(t, [n + 12 for n in ns[1:]], .11, w * .7); pz.chord(t, [n + 12 for n in ns], .12, w); bass.note(t, lo, .24, w); piano.chord(t, [lo - 12, lo], .3, w * .8, .002, rel=.1); drum(t, w); tap(t + .25, w * .5); i > 3 and tpt.note(t, ns[2] + 12, .14, w * .7)
cym(28.0, .8, 1.6); gong(28.0, 'mf', .22, 2.4)
for i, k in ((14, 0), (15, 3)): march(i, k, .72, 2); sing(pz, i, k, 0, .70); sing(ms, i, k, 0, .60); sing(clar, i, k, -12, .44)
sing(bsn, 13, 1, -24, .5); [harp.note(b_(13, 1 + i * .25), n, .3, .40, hum=.001) for i, n in enumerate((57, 61, 64, 67, 69, 73, 76, 79, 81, 85))]
troll(b_(15, 2), b_(16) - .04, 38, .3, .8)
# ===== bar 16-18 · the empty house
piano.chord(b_(16), [26, 38], 2.0, .50, .002, rel=.6); gls.chord(b_(16) + .1, [74, 81], 2.0, .30, at=.6, rel=.5); harp.note(b_(16, 2), 62, 1.2, .26); harp.note(b_(16, 3), 61, 1.2, .24)
swell(34.34 - .5, 'Short', .5, .5, 1.1); hitall(34.34, 38, [50, 56, 63], .16, .66); pluck(34.34, .8, (38, 50, 56, 63)); vt.chord(34.44, [74, 80], 1.5, .34, at=.02, rel=.3); ct.chord(34.44, [38, 44], 1.5, .34, at=.1, rel=.3)
bass.note(b_(18), 34, .9, .46); bass.note(b_(18, 2), 33, .9, .44); harp.chord(b_(18), [58, 62, 65], .9, .30, .02); harp.chord(b_(18, 2), [55, 61, 64], .9, .28, .02); clar.note(b_(18), 77, .9, .42, bend=.8, vib=18, at=.04); clar.note(b_(18, 2), 76, .45, .36, at=.03); clar.note(b_(18, 3), 73, .5, .34, vib=16, at=.03)
# ===== bar 19-22 · the curtain. Seven hundred and twenty-nine of them
troll(b_(19), b_(20) - .02, 38, .16, .80); [tap(b_(19) + i * .0833, .10 + .40 * i / 24) for i in range(24)]; swell(b_(19, 1), 'Short', .8, 1.46, .2); vt.chord(b_(19), [69, 73, 79], 1.95, .42, at=1.6, rel=.03)
for i, k in enumerate((0, 1, 2)):
    bar = 20 + i; march(bar, k, .84, 2); sing(pz, bar, k, 0, .84); sing(ms, bar, k, 0, .78); sing(vln, bar, k, 0, .62, sh=.5); sing(tpt, bar, k, 0, .60, sh=.6); sing(slo, bar, k, -12, .62, sh=.6); sing(bsn, bar, k, -24, .6); sing(gl, bar, k, 12 if k != 2 else 0, .30)
    lo, _, ns = CH[k]; hitall(b_(bar), lo + (12 if lo < 36 else 0), [n - 7 if j == 0 else n for j, n in enumerate(ns)], .22, .80); [drum(b_(bar, q), .55) for q in (1, 3)]
cym(b_(20), .9, 2.2); cym(b_(21), .7, 1.6); cym(b_(22), .8, 1.6); swell(b_(22, 2), 'Short', .6, .96, .7)
# ===== bar 23-25 · a door that pays, and four that sign
gong(b_(23), 'f', .34, 4); dark(b_(23), 1.9, .50); [cpz.note(b_(23 + i, q), n, .16, .50) for i, row in enumerate(((38, 38, 41, 38), (37, 37, 40, 37), (36, 36, 39, 33))) for q, n in enumerate(row)]
[(harp.note(47.25 + i * .06, n, .4, .34, hum=.001), gl.note(47.25 + i * .06, n + 12, .3, .20, hum=.001)) for i, n in enumerate((62, 65, 69, 74, 77, 74, 69, 65, 62, 57))]
for i, t in enumerate((48.6, 48.72, 48.84, 48.96, 50.0, 50.12, 50.24, 50.36)): n = (62, 61, 60, 59)[i % 4]; pz.chord(t, [n, n + 6], .10, .74); cpz.note(t, n - 24, .14, .7); timp(t, 38, .46, .2); bst.chord(t, [n - 12, n - 6], .09, .42)
bass.note(b_(24), 37, .9, .5); bass.note(b_(25), 36, .8, .5); bass.note(b_(25, 2), 33, .8, .5); clar.note(b_(25, 1), 66, .9, .34, bend=.6, vib=16); clar.note(b_(25, 3), 61, .5, .30); vt.chord(b_(25), [72, 78], 1.9, .24, at=1.2, rel=.05)
# ===== bar 26-27 · a string between two fingers
bass.note(b_(26), 38, 1.6, .46); vib.chord(b_(26), [65, 69, 72, 76], 1.6, .28, .02); harp.note(b_(26, 2), 74, 1.2, .24); bass.note(b_(27), 34, .9, .44); vib.chord(b_(27), [65, 68, 74], .9, .26, .02); bass.note(b_(27, 2), 33, .8, .44); [tap(b_(26 + i, q), .13) for i in (0, 1) for q in (1, 3)]
harp.note(55.32, 81, 1.0, .60, rel=.3); pz.note(55.32, 81, .3, .7); [harp.note(55.40 + i * .06, n, .5, .34, hum=.001) for i, n in enumerate((74, 69, 65, 62, 57, 53, 50))]
# ===== bar 28-29 · they all look up. There you are
ct.chord(b_(28), [38, 39, 45], 2.0, .52, at=1.2, rel=.03); vt.chord(b_(28), [68, 74, 75], 2.0, .46, at=1.5, rel=.03); troll(b_(28, 1), b_(29) - .03, 38, .06, .7); [pz.note(b_(28) + i * .125, 62 + (i * 7) % 12, .08, .20 + .03 * i, hum=.001) for i in range(15)]; swell(b_(28, 1), 'Short', .7, 1.47, .2)
piano.chord(b_(29), [26, 38], 1.8, .56, .002, rel=.3); drum(b_(29), .6); vib.chord(b_(29, 1.2), [69, 74, 80], 1.2, .30, .02); bass.note(b_(29, 2), 37, .8, .44); swell(b_(29, 2), 'Short', .6, .96, .7)
# ===== bar 30-31 · the balcony. The lamp goes out, and there is nobody
gong(b_(30), 'f', .46, 1.4); drum(b_(30), .8); dark(b_(30), 1.45, .86); piano.chord(b_(30), [21, 26, 33, 38], 1.4, .72, .002, rel=.05); timp(b_(30, 1), 38, .5, .4); timp(b_(30, 2), 38, .6, .4)
harp.note(62.5, 74, 1.4, .40, rel=.5); harp.note(63.0, 73, 1.4, .32, rel=.5); harp.note(63.5, 68, .5, .26, rel=.3); gls.chord(62.1, [73, 74], 1.85, .28, at=.6, rel=.04)
# ===== bar 32-33 · loose; and then somebody takes them up again
fall_(64.04, 74, .7, .56); fall_(64.16, 69, .8, .48); fall_(64.30, 62, .9, .44, 11); [harp.note(64.05 + i * .05, n, .4, .42 - .02 * i, hum=.001) for i, n in enumerate((86, 81, 80, 77, 74, 73, 69, 65, 62, 57, 53, 50))]
bass.note(b_(32, 1), 26, 1.6, .40, rel=.3); troll(b_(33) - .02, 66.48, 38, .1, .9); swell(65.6, 'Short', .8, .88, .7); [tap(66.0 + i * .0625, .14 + .06 * i) for i in range(8)]
T_ = 66.5; hitall(T_, 38, [50, 57, 62], .24, 1.0); pluck(T_, 1.0); cym(T_, .95, 1.5); gong(T_, 'f', .34, 1.8)
for i, q in enumerate((0, .5, 1, 1.5, 2)): n = (74, 74, 77, 74, 81)[i]; [p.note(T_ + q * B, n + tr, .16 if q < 2 else .30, w, hum=.001) for p, tr, w in ((pz, 0, .9), (ms, 0, .86), (tpt, 0, .62), (slo, -12, .62), (vln, 0, .6), (bsn, -24, .6))]
for q in (1, 2): t = T_ + q * B; pz.chord(t, [57, 62, 65], .12, .8); cpz.note(t, 45 if q == 1 else 38, .16, .8); bass.note(t, 33 if q == 1 else 38, .24, .8); drum(t, .6); tap(t, .6); horn.chord(t, [57, 62], .13, .5, at=.008); tap(t - .25, .3)
# ===== bar 34-37 · the sign, and the five notes with which every file closes
def night(t, low, ns, v, d): bass.note(t, low, d, v); bones.chord(t, ns[:3], d * .92, v * .74, at=.02, rel=.2, off=.02, bend=.2); opn.chord(t, ns[3:], d * .92, v * .66, at=.02, rel=.2, off=.02, bend=.2); piano.chord(t, [low, low + 12] + [n + 12 for n in ns[1:4]], d, v * .72, .005, rel=.3); drum(t, .8, .8); stab.chord(t, ns[3:], .12, v * .6); timp(t, low if low > 34 else low + 12, .8, 1)
harp.note(b_(34), 38, .8, .4); cpz.note(b_(34), 38, .2, .5); night(68.5, 38, [50, 53, 60, 64, 69], .92, .46); cym(68.5, .8, 1.4); night(69.0, 34, [50, 56, 60, 65, 72], .90, .9); cym(69.0, .6, 1.4)
for bar, k in ((35, 0), (36, 1)): march(bar, k, .44, 0); sing(pz, bar, k, 0, .46); bar == 35 and sing(ms, bar, k, 0, .30); sing(clar, bar, k, -12, .26)
for t, n, l in ((74.0, 69, .22), (74.25, 74, .22), (74.5, 76, .22), (74.75, 77, .22), (75.0, 78, .95)): [p.note(t, n + tr, l, v, bend=.4, bt=.06, at=.012, rel=.2, vib=24 if l > .5 else 0) for p, v, tr in ((tpt, .80, 0), (opn, .46, 0), (clar, .56, -12))]; vib.note(t, n + 12, .6, .4); pz.note(t, n, .12, .7); trem(t, n, l, .5) if l > .5 else ms.note(t, n, .2, .6)
bass.note(74.0, 33, .24, .66); bass.note(74.5, 40, .22, .62); bass.note(74.75, 33, .22, .66); night(75.0, 38, [50, 54, 61, 64, 71], .80, .95); [harp.note(75.04 + i * .035, n, .8, .36 + .01 * i, rel=.5) for i, n in enumerate((50, 54, 57, 61, 64, 66, 69, 73, 76, 78, 81, 85, 88))]

for p in {id(v): v for v in list(globals().values()) if isinstance(v, Part)}.values(): sf.write(f'{W}/stems/{p.n}.wav', p.y, SR, subtype='FLOAT'); print(p.n, round(float(np.abs(p.y).max()), 2), end=' · ')

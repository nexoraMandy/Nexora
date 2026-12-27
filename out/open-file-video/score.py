"""The music of OPEN THE FILE: the march of STRINGS ATTACHED again (../strings-attached/score.py), cut short for a visit to the site. D minor, 120 to the minute; every word, click and cut of film.js falls on a beat.
    source ENV; NXV_WORK=… python3 score.py → stems in NXV_WORK/stems/*.wav"""
import os, sys
D_ = os.path.dirname(os.path.abspath(__file__)); K_ = os.path.abspath(D_ + '/../strings-attached'); sys.path[:0] = [K_]; src = open(K_ + '/score.py').read(); exec(src[:src.index('# ===== bar 0')].replace('DUR = 77.5', 'DUR = 40.0')); exec([l for l in src.split('\n') if l.startswith('def night(')][0])
at = lambda t: t / BR                                                            # seconds → bars
def full(t, k, v, vio=1):                                                        # everybody
    bar = at(t); march(bar, k, v, 2); sing(pz, bar, k, 0, v); sing(ms, bar, k, 0, v * .92); sing(clar, bar, k, -12, v * .6); sing(bsn, bar, k, -24, v * .7)
    if vio: sing(vln, bar, k, 0, v * .72, sh=.5); sing(tpt, bar, k, 0, v * .70, sh=.6); sing(slo, bar, k, -12, v * .72, sh=.6)
def slam(t, v=.8, k=0): lo, _, ns = CH[k]; hitall(t, lo + (12 if lo < 36 else 0), [n - 7 if j == 0 else n for j, n in enumerate(ns)], .24, v); pluck(t, v); cym(t, v * .7, 1.0)
def clock(t0, t1, v=.36): [(cpz.note(t0 + i * .25, (38, 50, 45, 50)[i % 4], .12, v * (1.15 if i % 2 == 0 else .8)), i % 2 == 0 and tap(t0 + i * .25, v * .5)) for i in range(int(round((t1 - t0) / .25)))]
def run(t, a, z, v, d=.035): S_ = [50, 53, 57, 62, 65, 69, 74, 77, 81, 86, 89, 93][a:z]; [(harp.note(t + i * d, n, .6, v, hum=.001), pz.note(t + i * d, n if n > 54 else n + 12, .1, v * .8, hum=.001)) for i, n in enumerate(S_)]
# 0 · she is already talking
bass.note(.01, 26, 1.8, .46, rel=.2); harp.note(.02, 62, 1.6, .5, rel=.4); clock(0, 2, .34); vt.chord(1.0, [69, 74], .98, .26, at=.8, rel=.03); swell(1.04, 'Short', .55, .94, .7)
# 2 · letters in the bar of the browser, Enter, and the door
slam(2.0, .62); clock(2.25, 3.5, .46); [pz.note(2.25 + i * .125, n, .08, .34 + .02 * i, hum=.001) for i, n in enumerate((62, 62, 65, 62, 69, 68, 69, 74, 73, 74))]; pluck(3.6, .9, (38, 50, 57, 65)); timp(3.6, 38, .6, .6); bass.note(3.6, 38, .8, .5)
harp.note(4.0, 74, .8, .3); pluck(4.5, .8, (38, 50, 56, 62)); timp(5.0, 38, .5, .8); bass.note(4.5, 26, 2.2, .52, rel=.3); dark(4.6, 2.2, .46); troll(6.0, 7.96, 38, .06, .72); vt.chord(5.6, [69, 74, 80], 2.36, .46, at=2.0, rel=.02); ct.chord(5.6, [38, 45], 2.36, .40, at=1.8, rel=.02); [(harp.note(t, n, .7, .40 + .02 * i, hum=.001), pz.note(t, n, .12, .5)) for i, (t, n) in enumerate(zip((5.19, 5.37, 5.55, 5.64, 5.81, 5.99, 6.16, 6.28, 6.42), (62, 65, 69, 68, 69, 74, 73, 74, 77)))]; pluck(7.0, .9, (38, 50, 57, 65)); timp(7.0, 38, .7, .7); gl.note(7.0, 86, .9, .4); [harp.note(7.125 + i * .125, n, .4, .34 + .03 * i, hum=.001) for i, n in enumerate((62, 65, 69, 73, 77, 81, 85))]; swell(6.52, 'Short', .9, 1.46, .2)
# 8 · the office. The tune
slam(8.0, .84); full(8, 0, .50, 0); slam(10.0, .80, 1); full(10, 1, .66, 0); slam(12.0, .52, 2); [bass.note(12 + i * .5, n, .26, .7) for i, n in enumerate((43, 38))]; pz.chord(12.5, [58, 62, 67], .12, .6); [gl.note(12.45 + i * .06, n, .7, .40 - .04 * i, hum=.001) for i, n in enumerate((74, 79, 82, 86))]; troll(12.5, 12.97, 38, .2, .7)
# 13 · sixty of them, on the beat; a string, another string, and the one that has none
slam(13.0, .84); march(at(13), 0, .60, 1); sing(pz, at(13), 0, 0, .52); [pluck(t, .85, ns) for t, ns in ((14.0, (38, 50, 57, 63)), (14.5, (38, 51, 56, 62)))]
run(15.0, 0, 12, .55, .04); [gl.note(15.0 + i * .08, n, .9, .46 - .03 * i, hum=.001) for i, n in enumerate((81, 86, 89, 93))]; vib.chord(15.0, [65, 69, 74, 77], .95, .42, .01); bass.note(15.0, 38, .9, .46); troll(15.4, 15.97, 38, .15, .85); swell(15.1, 'Short', .8, .86, .7)
slam(16.0, 1.0); full(16, 0, .84); gong(16.0, 'mf', .26, 2.6)
# 18 · the board; a tap
slam(18.0, .84, 1); march(at(18), 1, .54, 1); sing(clar, at(18), 1, 0, .50); sing(pz, at(18), 1, 0, .44); march(at(20), 2, .54, 1); sing(ms, at(20), 2, 0, .52); sing(pz, at(20), 2, 0, .44); pluck(20.0, .9, (43, 50, 58, 67)); run(20.02, 3, 10, .34); troll(21.4, 21.97, 38, .10, .6)
# 22 · to read, one wants quiet
slam(22.0, .74); bass.note(22.5, 38, 1.4, .46); vib.chord(22.5, [65, 69, 76], 1.4, .30, .01); [tap(22 + i * .5, .16) for i in range(1, 12)]
for t, lo, ns in ((24, 34, [65, 70, 74]), (25, 33, [64, 67, 73]), (26, 38, [65, 69, 76]), (27, 33, [64, 67, 73])): bass.note(t, lo, .9, .48); vib.chord(t, ns, .9, .32, .01); harp.chord(t + .5, [n - 12 for n in ns], .45, .30, .012)
sing(pz, at(24), 2, 0, .34); sing(clar, at(24), 2, 0, .34); sing(pz, at(26), 3, 0, .40); sing(harp, at(26), 3, 0, .30); troll(27.4, 27.97, 38, .10, .7); swell(27.1, 'Short', .7, .86, .7)
# 28 · the hash, and what the chain says
slam(28.0, .84); clock(28.5, 29.5, .50); pluck(29.5, 1.0, (38, 50, 57, 62)); timp(29.5, 38, .7, .6); [gl.note(29.62 + i * .07, n, .9, .44 - .03 * i, hum=.001) for i, n in enumerate((74, 77, 81, 86, 89))]; bass.note(29.5, 34, .46, .6); bass.note(30.0, 33, .9, .6); vib.chord(30.0, [64, 69, 73, 76], .9, .36, .01); troll(30.4, 30.97, 38, .10, .6)
# 31 · in the pocket
slam(31.0, .66); march(at(31), 0, .42, 0); sing(gl, at(31), 0, 0, .28); sing(pz, at(31), 0, 0, .46); sing(clar, at(31), 0, -12, .28); troll(32.5, 32.97, 38, .12, .7)
# 33 · goodbye, and the five notes with which every file closes
night(33.0, 38, [50, 53, 60, 64, 69], .84, .9); cym(33.0, .7, 1.8); bass.note(34.0, 34, .9, .40); vib.chord(34.0, [65, 68, 74], .9, .24, .02); bass.note(35.0, 33, .9, .40); vib.chord(35.0, [64, 67, 73], .9, .26, .02); [tap(34 + i * .5, .13) for i in range(4)]
for t, n, l in ((36.0, 69, .22), (36.25, 74, .22), (36.5, 76, .22), (36.75, 77, .22), (37.0, 78, .95)): [p.note(t, n + tr, l, v, bend=.4, bt=.06, at=.012, rel=.2, vib=24 if l > .5 else 0) for p, v, tr in ((tpt, .80, 0), (opn, .46, 0), (clar, .56, -12))]; vib.note(t, n + 12, .6, .4); pz.note(t, n, .12, .7); trem(t, n, l, .5) if l > .5 else ms.note(t, n, .2, .6)
bass.note(36.0, 33, .24, .66); bass.note(36.5, 40, .22, .62); bass.note(36.75, 33, .22, .66); night(37.0, 38, [50, 54, 61, 64, 71], .80, 1.0); [harp.note(37.04 + i * .035, n, .8, .36 + .01 * i, rel=.5) for i, n in enumerate((50, 54, 57, 61, 64, 66, 69, 73, 76, 78, 81, 85, 88))]
for p in {id(v): v for v in list(globals().values()) if isinstance(v, Part)}.values(): sf.write(f'{W}/stems/{p.n}.wav', p.y, SR, subtype='FLOAT')
print('stems of', DUR, 's')

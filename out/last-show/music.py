"""THE LAST WALTZ: the music of THE LAST SHOW. G minor, 90 to the minute, three in a bar: a beat is 2/3 s = 20 pictures, a bar is two seconds, and the film cuts on bars. A music box carries the tune (its comb is made
here, tine by tine; everything else is a recording of a real instrument, CC0): alone at first, then a theatre band wakes up behind it, tuba, upright bass, two reeds and brushes; and then the spring runs down. When the
robot says how many had bought a ticket there is no music at all. The last note of the tune is missing until the sign lights up. Original.
    NXV_WORK=… NXV_BAND=… python3 music.py → $NXV_WORK/music.wav"""
import glob, os, sys
import numpy as np, soundfile as sf
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); from band import Part, SR, K, V, C, rnd; import stage
B, BAR, LEN = 2 / 3, 2., 75.4; DR = K + 'karoryfer.swirly-drums/Samples/'; rnd.seed(13); r = np.random.default_rng(13); X = {}
LV = dict(box=-21.5, boxlow=-26, bass=-19.5, tuba=-25, bdn=-25.5, pah=-28.5, pizz=-28, cpizz=-28, brush=-31, hats=-35, cello=-24, viola=-28, violin=-27, vibes=-28, bowed=-31, glass=-29.5, trumpet=-24, ctrem=-29, vtrem=-31, harp=-26, orch=-23, xylo=-27, clar=-26, bone=-28, honky=-28, bsn=-28)
P = lambda n: X.setdefault(n, Part(n, LEN)); T = lambda b, q=0.: b * BAR + q * B                      # bar, beat → seconds
# ---- the comb: a steel tine that is plucked. The note, a clear partial far above it that dies at once, the pin that lets go, and the wood it is screwed on
def tine(n, d=1.9, v=.7):
    f = 440 * 2 ** ((n - 69 + r.normal(0, .035)) / 12); m = int(d * SR); t = np.arange(m) / SR; q = 1.5 + max(0, n - 72) * .055; y = np.sin(2 * np.pi * f * t) * np.exp(-t * q) + .20 * np.sin(2 * np.pi * f * 2.003 * t + 1) * np.exp(-t * q * 2.2) + (.34 * v) * np.sin(2 * np.pi * f * 6.27 * t) * np.exp(-t * 26) * (f * 6.27 < 17000) + .10 * v * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t * 60) * (f * 9.2 < 17000)
    y += .10 * r.standard_normal(m) * np.exp(-t * 900) + .16 * np.sin(2 * np.pi * 410 * t) * np.exp(-t * 55) + .10 * np.sin(2 * np.pi * 873 * t) * np.exp(-t * 80); y *= np.minimum(1, t / .0006) * np.minimum(1, (d - t) / .05); return (np.stack([y, y], 1) * .16 * (.25 + .75 * v)).astype(np.float32)
def box(t, n, v=.66, part='box'): P(part).add(t + rnd.gauss(0, .003), tine(n, 2.2 if n < 80 else 1.7, v))
# the tune: eight bars, (beat, note, length). Bars 6 and 7 lean on A flat, the floor that is not there; bar 8 is home
TUNE = [[(0, 74, 1), (1, 79, .5), (1.5, 81, .5), (2, 82, 1)], [(0, 81, 1.5), (1.5, 79, .5), (2, 78, 1)], [(0, 79, 1), (1, 75, 1), (2, 72, 1)], [(0, 74, 2), (2, 78, .5), (2.5, 81, .5)],
        [(0, 82, 1), (1, 86, .5), (1.5, 84, .5), (2, 82, 1)], [(0, 84, 1.5), (1.5, 82, .5), (2, 80, 1)], [(0, 81, 1), (1, 78, .5), (1.5, 75, .5), (2, 74, .5), (2.5, 72, .5)], [(0, 70, 1), (1, 74, 1), (2, 79, 1)]]
HARM = [(43, (58, 62, 67)), (42, (57, 62, 66)), (39, (58, 60, 67)), (38, (57, 60, 66)), (43, (58, 62, 67)), (44, (60, 63, 68)), (38, (57, 60, 66)), (43, (58, 62, 67))]             # the floor and the two that answer
def tune(bar, i, v=.66, up=12, warp=None, only=None):
    """bar i of the tune on the box, an octave up; where the harmony changes a low tine speaks too"""
    f = warp or (lambda q: q)
    for q, n, d in TUNE[i]:
        if only is None or q in only: box(T(bar, f(q)), n + up, v * (1.08 if q == 0 else .92))
    if v > .4 and only is None: [box(T(bar, f(q)), n, .30 * v / .66, 'boxlow') for q, n in ((0, HARM[i][0] + 24), (1, HARM[i][1][0] + 12), (2, HARM[i][1][1] + 12))]
def oom(bar, i, v=.6, tuba=0., reeds=0., short=0., d=.9):
    lo, ch = HARM[i]; P('bass').note(T(bar) - .004, lo - (12 if lo > 45 else 0), d * B, v, rel=.12, hum=.002)
    if tuba: P('tuba').note(T(bar), lo - 12 if lo > 40 else lo, .42, tuba, rel=.12, hum=.002)
    for q in (1, 2):
        if reeds: [P('pah').note(T(bar, q) + .004 * j, n, .26, reeds, k='bdn', at=.012, rel=.09, hum=.002) for j, n in enumerate(ch)]
        if short: [(P('cpizz') if n < 60 else P('pizz')).note(T(bar, q) + .003 * j, n, .20, short, rel=.12, hum=.002) for j, n in enumerate(ch)]
def drums(bar, k=1., cym=0):
    P('brush').hit(T(bar), DR + f'snare_stir/stir_dl{1 + bar % 4}_rr*.wav', .7, .30 * k, d=B * 1.1, off=.8, at=.05, rel=.12)
    for q in (1, 2): P('brush').hit(T(bar, q) + .003, DR + 'snare_main/snare_hit_vl*_top.wav', .26, .40 * k, cut=5200, hum=.002)
    P('hats').hit(T(bar, 2.5), DR + ('hat_tight/*_vl*.wav' if glob.glob(DR + 'hat_tight/*_vl*.wav') else 'hat_tight/*.wav'), .3, .5 * k, cut=8000, hum=.002)
    if cym: P('orch').hit(T(bar), DR + 'crash/crash_vl*.wav', .2, .30 * cym, d=1.6, rel=.8, cut=5600, hum=.001)
timp = lambda t, v, k: P('orch').hit(t, V + 'Percussion/Timpani/*.wav', v, k, d=1.2, rel=.5, cut=1700, hum=.0005)
# 0 – 3 · an empty stage, one lamp. Somebody gave the box two turns before leaving
tune(1, 0, .46, warp=lambda q: q * 1.02); tune(2, 1, .42, warp=lambda q: q * 1.05)
[P('glass').note(T(a), n, 3.8, .34, at=1.2, rel=1.2) for a, n in ((.4, 55), (.4, 62), (2, 57), (2, 66))]; P('bass').note(T(2) - .004, 38, 1.7, .40, rel=.4)
# 3 – 6 · her face, twice
tune(3, 2, .44); tune(4, 3, .40); tune(5, 0, .36, only=(0, 2)); [P('bass').note(T(b) - .004, n, 1.5, .50, rel=.3) for b, n in ((3, 39), (4, 38), (5, 43))]; [P('bowed').note(T(4), n, 3.7, .36, at=.6, rel=.9) for n in (69, 72)]; P('cello').line([(T(3), 55, 2.0, 0), (T(4), 54, 2.0, 0), (T(5), 50, 1.9, 0)], v=.34, vib=18, breath=0, scoop=.1, bright=.6)
# 6 – 8 · a finger under the chin of number seventeen
[P('ctrem').note(T(6), n, 2.6, .34, at=1.2, rel=.10, swell=[(0, .3), (.8, 1), (1, 1.3)]) for n in (50, 56)]; [P('vtrem').note(T(6), n, 2.6, .26, at=1.4, rel=.08, swell=[(0, .1), (1, 1.4)]) for n in (74, 80)]
for i, n in enumerate((62, 66, 69, 72, 75, 78)): P('harp').note(T(6) + .82 + .075 * i, n + 12, 1.4, .34, rel=.5, hum=.001)
P('bass').note(T(6.67) - .004, 38, 1.4, .58, rel=.4); box(T(6.67), 98, .5); box(T(6.67) + .10, 97, .3); [P('bowed').note(T(7), n, 1.8, .32, at=.4, rel=.5) for n in (66, 75)]
# 8 – 10 · how many shows? and what he answers: one foot of the waltz, then the other
P('bass').note(T(8) - .004, 43, .5, .62, rel=.15); P('bass').note(T(8, 2) - .004, 42, .5, .50, rel=.15); [P('pizz').note(T(8, 2.5), n, .2, .5, rel=.1) for n in (69, 75)]
P('bass').note(T(9) - .004, 38, .5, .66, rel=.15); P('tuba').note(T(9), 38, .5, .5, rel=.15); timp(T(9), .3, .4)
for q in (1, 2): [P('pah').note(T(9, q), n, .24, .42, k='bdn', at=.012, rel=.08) for n in (57, 60, 66)]
for i in range(6): timp(T(9, 2) + i * B / 6, .25, .16 + .06 * i)
# 10 – 13 · the troupe dances, a hundred and twenty-nine times
for j, i in enumerate((4, 5, 6)):
    b = 10 + j; tune(b, i, .72); oom(b, i, .70, tuba=.62, reeds=.52, short=.50); drums(b, 1., cym=j == 0); P('bdn').line([(T(b, q), n, d * B * .96, 0) for q, n, d in TUNE[i]], v=.56, vib=10, breath=0, scoop=0, rel=.08); [P('xylo').note(T(b, q), n, .3, .42, hum=.002) for q, n, d in TUNE[i]]
    P('clar').line([(T(b, q), n, B * .9, 0) for q, n in ((0, HARM[i][1][2]), (1, HARM[i][1][1]), (2, HARM[i][1][0]))], v=.42, vib=0, breath=0, scoop=0, k='clar')
timp(T(10), .6, .8); timp(T(12, 2), .5, .5); [timp(T(12, 2) + .11 * k, .4, .3 + .1 * k) for k in range(1, 6)]
# 13 – 15 · it fooled her once
tune(13, 0, .38, only=(0, 1, 2)); tune(14, 6, .38); P('bass').note(T(13) - .004, 43, 1.6, .55, rel=.3); P('bass').note(T(14) - .004, 38, 1.4, .52, rel=.3); [P('viola').note(T(13), n, 1.95, .34, at=.25, rel=.3) for n in (58, 62)]; [P('viola').note(T(14), n, 1.8, .36, at=.12, rel=.25) for n in (57, 60, 66)]
for i in range(8): timp(T(14, 1.5) + i * B * 1.5 / 8, .3, .10 + .07 * i)
# 15 – 18 · a full house, and every pair of hands on the beat. Then the spring runs down, in the middle of a bar
for j, i in enumerate((0, 1)):
    b = 15 + j; k = 1. if j == 0 else .62; tune(b, i, .70 * k ** .5); oom(b, i, .66 * k ** .4, tuba=.60 * k, reeds=.50 * k, short=.46 * k); drums(b, k, cym=j == 0); P('bdn').line([(T(b, q), n, d * B * .96, 0) for q, n, d in TUNE[i]], v=.54 * k, vib=10, breath=0, scoop=0, rel=.08)
timp(T(15), .6, .8)
RUN = [79, 75, 72, 74, 78]; t = T(17); g_ = .36
for n in RUN: box(t, n + 12, .46 - .05 * RUN.index(n)); t += g_; g_ *= 1.36                              # slower, and slower
P('bass').note(T(17) - .004, 39, 1.5, .5, rel=.4); [P('pah').note(T(17, q), n, .24, v, k='bdn', at=.014, rel=.1) for q, v in ((1, .34), (2.15, .22)) for n in (58, 60, 67)]
# 18 – 20 · nothing. After "one", one tine
box(38.30, 98, .50)
# 20 – 22 · what is left of the tune, and wine glasses
tune(20, 0, .40, only=(0, 1, 2)); tune(21, 1, .36, only=(0, 2)); [P('glass').note(T(20), n, 3.6, .40, at=.5, rel=.6) for n in (55, 62, 70)]; P('bass').note(T(20) - .004, 43, 1.8, .5, rel=.5); P('bass').note(T(21) - .004, 42, 1.6, .46, rel=.4)
# 22 – 25 · the curtain falls, and the money goes up the strings: everybody runs, and then everybody drops
t0, t1 = T(22), T(23, 1.5)
for i in range(34): u = i / 33; q = (62, 66, 69, 72, 75, 78, 81, 84); P('harp').note(t0 + (t1 - t0) * (1 - (1 - u) ** 1.0) * .98, q[i % 8] + 12 * (i // 12), .7, .34 + .16 * u, rel=.4, hum=.002)
[P('ctrem').note(t0, n, t1 - t0, .52, at=.15, rel=.05, swell=[(0, .6), (.6, .9), (1, 1.5)]) for n in (50, 56)]; [P('vtrem').note(t0, n, t1 - t0, .46, at=.2, rel=.05, swell=[(0, .4), (.6, .8), (1, 1.6)]) for n in (74, 77, 83)]
for i in range(int((t1 - t0) / .083)): timp(t0 + i * .083, .3, .06 + .016 * i)
for q in range(4): P('bass').note(T(22, q) - .004, (38, 39, 42, 44)[q], .55, .62, rel=.1); P('tuba').note(T(22, q), (38, 39, 42, 44)[q], .3, .55, rel=.1)
timp(t1, .9, 1.1); P('orch').hit(t1, DR + 'crash/crash_vl*.wav', .24, .34, d=1.5, rel=.9, cut=5200, hum=.0005); P('bass').note(t1 - .004, 38, 1.6, .74, rel=.5); [P('bone').note(t1, n, 1.2, .48, rel=.5, swell=[(0, 1.1), (.15, .5), (1, .2)]) for n in (50, 56, 60)]
for i in range(20): u = i / 19; P('xylo').note(t1 + .10 + 1.35 * u ** .82, [86, 84, 83, 80, 78, 77, 75, 74, 72, 71, 69, 68, 66, 65, 63, 62, 60, 59, 57, 56][i], .25, .62 - .28 * u, hum=.004); i % 2 or P('cpizz').note(t1 + .12 + 1.35 * u ** .82, [62, 60, 59, 56, 54, 53, 51, 50, 48, 47][i // 2], .2, .5 - .2 * u)
P('bass').note(T(24, 2), 31, .9, .6, rel=.4)
# 25 – 27 · the tills
P('cello').line([(T(25), 55, B * 1.5, .2), (T(25, 1.5), 57, B * .5, 0), (T(25, 2), 58, B, .3), (T(26), 57, B * 1.5, 0), (T(26, 1.5), 55, B * .5, 0), (T(26, 2), 54, B * .98, 0)], v=.52, vib=26, breath=0, arch=.3); [P('bowed').note(T(25), n, 3.8, .38, at=.5, rel=.6) for n in (62, 70)]; P('bass').note(T(25) - .004, 43, 1.8, .5, rel=.4); P('bass').note(T(26) - .004, 38, 1.7, .5, rel=.4); box(T(26, 2), 90, .30)
# 27 – 30 · the balcony: two bars of wood on their nails, and a muted trumpet that knows the tune
P('trumpet').line([(T(27, q), n - 12, d * B, 0) for q, n, d in TUNE[4]] + [(T(28, q), n - 12, d * B, .1) for q, n, d in TUNE[5]] + [(T(29), 69, B, 0), (T(29, 1), 66, B * 1.7, -.2)], v=.50, vib=22, k='trumpet', arch=.42, bright=.8)
for b, ch, lo in ((27, (58, 62, 67), 43), (28, (60, 63, 68), 44), (29, (57, 60, 66), 38)): [P('viola').note(T(b), n, 1.96, .34, at=.18, rel=.3) for n in ch]; P('bass').note(T(b) - .004, lo - 0, 1.6, .5, rel=.3); P('glass').note(T(b), ch[2] + 12, 1.9, .30, at=.5, rel=.5)
# 30 – 32 · the folder, the stamp
P('bass').note(T(30) - .004, 43, .5, .6, rel=.15); P('bass').note(T(30, 1.5) - .004, 42, .5, .5, rel=.15); [timp(T(30, 1.5) + .083 * i, .3, .06 + .035 * i) for i in range(12)]; timp(T(31), .85, 1.0); P('bass').note(T(31) - .004, 31, 1.5, .74, rel=.5); [P('bone').note(T(31), n, 1.3, .42, rel=.5, swell=[(0, 1.1), (.15, .5), (1, .2)]) for n in (43, 50, 58)]; P('orch').hit(T(31), DR + 'crash/crash_vl*.wav', .2, .20, d=1.4, rel=.8, cut=5000, hum=.0005)
# 32 – 34 · two words. The tune goes to its last bar but one, and the lamp goes out before the note it wants
tune(32, 4, .40, only=(0, 1, 2)); box(T(33) + .90, 93, .34); box(T(33) + 1.24, 90, .34); [P('glass').note(T(32), n, 3.0, .32, at=.4, rel=.4) for n in (55, 62)]; P('bass').note(T(32) - .004, 43, 1.7, .5, rel=.4); P('bass').note(T(33) - .004, 38, 1.1, .46, rel=.3)
# 35 – end · there it is
box(T(35), 91, .72); box(T(35) + .02, 79, .6); box(T(35), 67, .5, 'boxlow'); timp(T(35), .5, .6); P('bass').note(T(35) - .004, 31, 2.6, .66, rel=.8); [P('viola').note(T(35), n, 3.6, .36, at=.25, rel=1.2, swell=[(0, 1), (.6, .8), (1, .2)]) for n in (58, 62, 67)]; [P('vibes').note(T(35) + .05 * j, n, 2.8, .38, rel=1.2) for j, n in enumerate((67, 74, 79, 82))]
for q, n in ((3, 82), (4, 86), (5.1, 91)): box(T(35, q), n + (0 if n > 90 else 12), .36 - .04 * q)
WHO = dict(box='glock', boxlow='glock', hats='drums', pah='bdn'); stage.AT.update(glock=(.35, 1.7, .9, 1.2), xylo=(2.0, 3.0, 1.0, 1.0)); N = int(LEN * SR); dry, far = np.zeros((N, 2)), np.zeros((N, 2)); db = lambda x: 10 ** (x / 20)
for n, p in X.items():
    x = p.y.astype(np.float64)[:N]; e = np.sqrt((x[:N // 2400 * 2400] ** 2).mean(1).reshape(-1, 2400).mean(1)); on = e[e > e.max() * .16]; x = x * db(LV[n]) / np.sqrt((on ** 2).mean()); a, b_, f = stage.place(x, WHO.get(n, n)); dry += a + .55 * b_; far += f
y = dry + .46 * stage.tail(far, (1.9, 1.6, .8), seed=5); y = np.tanh(y * .8) / .8
# silence is written too: from the last tine of the spring to the word, and in the dark
t = np.arange(N) / SR; y *= np.interp(t, [0, 35.9, 36.5, 38.0, 38.2, 67.32, 67.5, 69.9, 69.96, LEN - 2.2, LEN - .05], [1, 1, .0, .0, 1, 1, .0, .0, 1, 1, 0])[:, None]
if __name__ == '__main__': sf.write(os.environ['NXV_WORK'] + '/music.wav', y, SR, subtype='FLOAT'); print(sorted(X), 'peak', round(float(np.abs(y).max()), 2)); print('by bar', ' '.join(f'{b}:{20 * np.log10(np.sqrt((y[int(b * 2 * SR):int((b + 1) * 2 * SR)] ** 2).mean()) + 1e-9):.0f}' for b in range(37)))

# The music of the film, composed for it: 120 beats a minute, every landing of a column on a beat. python3 score.py → audio/mix.wav (node render_sfx.js … first, for the effects of the site)
# Two moments are data: from beat 32.5 each note is the floor read from the contract at that hour (it never goes back); the fall goes down the same steps the climb went up.
import json, os, subprocess
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
H = os.path.dirname(os.path.abspath(__file__)); SR = 48000; B = 60 / 120; N = int(round(96 * B * SR)); PAD = SR * 4; rng = np.random.default_rng(4)
bus = {k: np.zeros((N + PAD, 2)) for k in ('kick', 'drum', 'bass', 'syn', 'lead', 'fx', 'site')}; send = np.zeros((N + PAD, 2)); dly = np.zeros((N + PAD, 2)); kicks = []
f0 = lambda m: 440 * 2 ** ((m - 69) / 12); T = lambda d: np.arange(int(d * SR)) / SR
def filt(x, kind, f, o=2): return sosfilt(butter(o, np.array(f) / (SR / 2), kind, output='sos'), x, axis=0)
def put(b, beat, x, g=1., pan=0., rev=0., dl=0.):
    if x.ndim == 1: x = np.stack([x * np.cos((pan + 1) * np.pi / 4), x * np.sin((pan + 1) * np.pi / 4)], 1) * 1.414
    i = int(round(beat * B * SR)); x = x[:max(0, N + PAD - i)] * g; bus[b][i:i + len(x)] += x
    if rev: send[i:i + len(x)] += x * rev
    if dl: dly[i:i + len(x)] += x * dl
# ── drums
def _kick(): t = T(.42); p = 2 * np.pi * (53 * t + (165 / 34) * (1 - np.exp(-34 * t))); return np.tanh(1.9 * np.sin(p) * np.exp(-t * 7.5)) * .95 + filt(rng.normal(size=len(t)), 'high', 3000) * np.exp(-t * 420) * .22
KICK = _kick()
def _clap():
    t = T(.34); n = filt(rng.normal(size=(len(t), 2)), 'band', [900, 5200]); e = sum(np.where(t >= d, np.exp(-(t - d) * k), 0) * a for d, k, a in ((0, 210, .7), (.011, 210, .8), (.023, 24, 1.)))
    return n * e[:, None] * .62
CLAP = _clap(); hat = lambda d: filt(rng.normal(size=int(.3 * SR)), 'high', 7800, 4) * np.exp(-T(.3) * d) * .5; HC, HO = hat(95), hat(17)
def _snare(): t = T(.22); return filt(rng.normal(size=len(t)), 'band', [1200, 9000]) * np.exp(-t * 26) * .5 + np.sin(2 * np.pi * 196 * t) * np.exp(-t * 32) * .5
SN = _snare()
def kick(b, g=1.): put('kick', b, KICK, g); kicks.append((b, g))
def groove(a, z, kk=1, cl=1, hh=1, oh=1, g=1.):
    for i in range(int(round((z - a) * 4))):
        b = a + i / 4
        if kk and i % 4 == 0: kick(b, g)
        if cl and i % 8 == 4: put('drum', b, CLAP, .9 * g, rev=.16)
        if hh: put('drum', b, HC, (.5, .22, .36, .26)[i % 4] * g, pan=(-.25, .3)[i % 2])
        if oh and i % 4 == 2: put('drum', b, HO, .5 * g, pan=.1)
# ── voices: sums of harmonics, so nothing folds back
def saw(f, t, cut, det=0.):
    n = int(min(46, 15000 / f)); h = np.arange(1, n + 1)[:, None]; ph = 2 * np.pi * f * 2 ** (det / 1200) * t[None] + rng.uniform(0, 6.28); c = cut if np.ndim(cut) else np.full(len(t), cut)
    return (np.sin(h * ph) / h * np.exp(-(h * f / c[None]) ** 1.6)).sum(0) * .6
_c = {}
def stab(notes, d=.34, cut=5200, atk=.004, dec=9.):
    k = (tuple(notes), d, cut, atk, dec)
    if k not in _c:
        t = T(d); env = np.minimum(1, t / atk) * np.exp(-t * dec) * np.minimum(1, (d - t) / .03); c = 500 + cut * np.exp(-t * 6); L = np.zeros(len(t)); R = np.zeros(len(t))
        for m in notes:
            for j, dt in enumerate((-13, -7, -2, 3, 8, 14)): v = saw(f0(m), t, c, dt); p = (j / 5) * 2 - 1; L += v * (1 - p * .8); R += v * (1 + p * .8)
        _c[k] = np.stack([L, R], 1) * env[:, None] / (len(notes) * 6) * 3.1
    return _c[k]
def pad(notes, d, c0, c1):
    t = T(d); c = np.linspace(c0, c1, len(t)); L = np.zeros(len(t)); R = np.zeros(len(t))
    for m in notes:
        for j, dt in enumerate((-11, -3, 4, 12)): v = saw(f0(m), t, c, dt); p = (j / 3) * 2 - 1; L += v * (1 - p * .9); R += v * (1 + p * .9)
    return np.stack([L, R], 1) * (np.minimum(1, t / .12) * np.minimum(1, (d - t) / .16))[:, None] / (len(notes) * 4) * 1.7
def bass(m, d, cut=900): t = T(d); e = np.minimum(1, t / .004) * np.minimum(1, (d - t) / .02); return np.tanh(1.5 * (saw(f0(m), t, 180 + cut * np.exp(-t * 15)) * .8 + np.sin(2 * np.pi * f0(m) * t) * .75) * e) * .62
def pluck(m, d=.5, br=1.): t = T(d); f = f0(m); return (np.sin(2 * np.pi * f * t + 2.1 * br * np.exp(-t * 16) * np.sin(4 * np.pi * f * t)) * np.exp(-t * 8) + .35 * np.sin(4 * np.pi * f * t) * np.exp(-t * 14)) * np.minimum(1, t / .002) * .5
def noise_rise(d, a=400, z=9000):
    t = T(d); n = rng.normal(size=(len(t), 2)); lo = filt(n, 'band', [a, a * 3]); mi = filt(n, 'band', [1800, 5000]); hi = filt(n, 'high', z * .7); k = (t / d)[:, None]
    return (lo * np.clip(1 - k * 1.6, 0, 1) + mi * np.clip(1 - np.abs(k - .55) * 2.2, 0, 1) + hi * np.clip(k * 1.8 - .8, 0, 1)) * k ** 1.7 * .34
def whoosh(d=.34): t = T(d); n = filt(rng.normal(size=(len(t), 2)), 'band', [500, 6500]); return n * (np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2.4)[:, None] * .3
def crash(d=2.2): t = T(d); return filt(rng.normal(size=(len(t), 2)), 'high', 3800) * np.exp(-t * 2.6)[:, None] * .3
def boom(d=1.7): t = T(d); return np.tanh(2 * np.sin(2 * np.pi * (34 * t + 70 / 9 * (1 - np.exp(-9 * t)))) * np.exp(-t * 2.4)) * .9

# ── the instrument of this film: a stone that is struck (a lithophone): a clear note, its high partials that die at once, and the knock of the mallet
_st = {}
def stone(m, d=1.3, hard=1.):
    k = (m, d, hard)
    if k not in _st:
        t = T(d); f = f0(m); x = sum(a * np.sin(2 * np.pi * f * r * t + p) * np.exp(-t * q) for r, a, q, p in ((1, 1, 3.4, 0), (2.76, .42 * hard, 11, .4), (5.4, .2 * hard, 24, 1.1), (8.93, .1 * hard, 46, 2.)) if f * r < 17000)
        _st[k] = (x + filt(rng.normal(size=len(t)), 'band', [700, 4200]) * np.exp(-t * 150) * .5 * hard) * np.minimum(1, t / .0015) * .5
    return _st[k]
def slab(m, d=1.6): t = T(d); return (np.tanh(1.6 * stone(m, d, 1.4)) * .8 + np.sin(2 * np.pi * (f0(m - 24) * t + 9 * (1 - np.exp(-12 * t)))) * np.exp(-t * 3.4) * .8 + filt(rng.normal(size=len(t)), 'low', 900) * np.exp(-t * 30) * .8)   # a column that lands
def shaker(a, z, g=.3):
    for i in range(int(round((z - a) * 4))): put('drum', a + i / 4, HC, (.55, .3, .45, .35)[i % 4] * g, pan=(-.3, .35)[i % 2])
DM, BB, FM, CM, GM, AM = [50, 57, 62, 65], [46, 53, 58, 62], [53, 57, 60, 65], [48, 55, 60, 64], [43, 50, 55, 58], [45, 52, 57, 60]; RO = {id(DM): 38, id(BB): 34, id(FM): 29, id(CM): 36, id(GM): 31, id(AM): 33}; up = lambda c, n=12: [m + n for m in c]
def hit(b, ch, g=1., d=.4, cut=4600, rev=.35, dec=8.): put('syn', b, stab(ch, d, cut, dec=dec), g, rev=rev, dl=.12)
def line(a, z, ch, pat=(1, 0, 0, 1, 0, 0, 1, 0), oct=(0, 0, 0, 0, 0, 0, 12, 0), g=1., cut=700):
    for i in range(int(round((z - a) * 4))):
        if pat[i % 8]: put('bass', a + i / 4, bass(RO[id(ch)] + oct[i % 8], B * .42, cut), g)
def walk(a, z, ch, g=.5, st=.25, o=12, pat=(0, 1, 2, 3, 2, 1, 3, 2)):
    for i in range(int(round((z - a) / st))): put('lead', a + i * st, stone(ch[pat[i % 8]] + o, .8, .7), g * (1 if i % 2 == 0 else .72), pan=(-.4, .4)[i % 2], rev=.22, dl=.22)
def roll(a, z, g0=.25, g1=.7):
    n = int(round((z - a) * 8)); [put('drum', a + i / 8, SN, g0 + (g1 - g0) * i / max(1, n - 1), pan=.1 * (-1) ** i) for i in range(n)]
SCALE = [50 + 12 * o + n for o in range(4) for n in (0, 3, 5, 7, 10)]; D = json.load(open(H + '/data/film.json'))

# ── 0–8 the climb: a column a beat, a note a column
put('fx', 0, crash(), .8); groove(0, 7.5); shaker(0, 8)
for i, m in enumerate((62, 65, 67, 69, 72, 74, 77, 79)): put('lead', i, slab(m), 1.15, rev=.3, dl=.25); put('lead', i + .5, stone(m + 12, .7), .42, pan=.3 * (-1) ** i, rev=.3)
for a, c in ((0, DM), (2, BB), (4, FM), (6, CM)): line(a, min(a + 2, 7.5), c, (1, 0, 1, 1, 0, 1, 1, 0), g=1.05, cut=1100); put('syn', a, pad(up(c), 2 * B, 900 + a * 200, 1500 + a * 350), .5, rev=.15); hit(a, up(c), .8); hit(a + .75, up(c), .5); hit(a + 1.5, up(c), .6)
put('fx', 5, noise_rise(3 * B), 1.2); roll(7, 8)
# 8–14 the top
put('fx', 8, boom(2.4), 1.15); put('fx', 8, crash(3), 1.1); put('lead', 8, slab(74, 2.4), 1.3, rev=.5, dl=.4)
for i, c in enumerate((BB, FM, CM)): a = 8 + 2 * i; line(a, a + (2 if i < 2 else 1.5), c, g=1.1, cut=1000); put('syn', a, pad(up(c) + c, (2 if i < 2 else 1.6) * B, 2600, 4600), .85, rev=.25); hit(a, up(c), 1., .5, 6000, .4, 6.); hit(a + .75, up(c), .6); hit(a + 1.5, up(c), .7)
groove(8, 13.5); shaker(8, 13.5)
for b, m in ((8.5, 86), (9, 84), (9.75, 81), (10.5, 77), (11, 81), (11.75, 84), (12.5, 88), (13, 84)): put('lead', b, stone(m, 1.4), .72, rev=.45, dl=.4)
put('fx', 13.4, whoosh(.5), 1.2, rev=.3)
# ── 14–25 the vault. A drop of ETH every half a beat, on the picture
put('fx', 14, boom(1.6), .8); kick(14); shaker(16, 24.5, .24)
for i in range(8): put('lead', 14.7 + i * .5, pluck((86, 89, 93, 91, 86, 96, 93, 89)[i], .9, 1.3), .62, pan=-.4 + .11 * i, rev=.55, dl=.45)
for i, c in enumerate((DM, BB, FM, CM, GM)): a = 14 + 2 * i; line(a, min(a + 2, 24.5), c, g=.9, cut=520); put('syn', a, pad(c + [c[2] + 12], 2 * B, 700, 1500), .62, rev=.25); walk(a, min(a + 2, 24.5), c, .3)
groove(16, 24.5, cl=0, oh=0, g=.8); [put('drum', b, CLAP, .55, rev=.35) for b in (17, 19, 21, 23)]; put('fx', 18.6, whoosh(.45), 1., rev=.2)
for i, m in enumerate((65, 65, 77, 69)): put('lead', 20 + i, slab(m), 1.05, rev=.3); put('drum', 20 + i, CLAP, .5, rev=.3)
[put('lead', 24 + .08 * i, stone((77, 81, 84, 89)[i], 1.4), .6, rev=.5, dl=.3) for i in range(4)]; roll(24.5, 25, .3, .6); put('fx', 24.4, noise_rise(.6 * B), .9)
# ── 25–30 the fall: the same steps, going down
for i, m in enumerate((74, 70, 67, 69, 62)): put('lead', 25 + i, slab(m - (12 if i == 4 else 0)), 1.2, rev=.35, dl=.3); kick(25 + i, 1.05); hit(25 + i, [m - 12, m - 9, m - 5], .9, .5, 3000, .4, 6.); put('drum', 25 + i, CLAP, .5, rev=.4)
for i, c in enumerate((GM, DM)): line(25 + 2 * i, 27 + 2 * i, c, (1, 1, 1, 1, 1, 1, 1, 1), (0,) * 8, .8, 600)
put('fx', 25, crash(1.6), .7); put('fx', 29, boom(2.4), 1.25); put('fx', 29, crash(2.4), .6); shaker(25, 29)
# 30–32.5 almost nothing
put('syn', 30, pad([38, 45, 50], 2.6 * B, 240, 620), .8, rev=.4)
for b, m in ((30.15, 77), (30.4, 74), (31.1, 69), (31.6, 72)): put('lead', b, stone(m, 1.8, .5), .7, rev=.75, dl=.55)
# ── 32.5–41 the floor: a note every quarter of a beat, the reading of that hour put on the scale. It never goes back
FL = np.array(D['floors']); fx = lambda b: np.interp(D['found'] + (D['at'] - D['found']) * np.clip((b - 32.5) / 5.2, 0, 1), FL[:, 0], FL[:, 1]); put('fx', 32.5, boom(1.2), .7); last = -1
for i in range(21):
    b = 32.5 + i / 4; k = max(last, int(round((fx(b) / D['floor']) ** .62 * 18))); last = k; put('lead', b, stone(SCALE[k], 1., .8 + i / 40), .62 + .018 * i, pan=(-.35, .35)[i % 2], rev=.3, dl=.3)
for b in np.arange(32.5, 37.5, 1): kick(b, .85)
for b in np.arange(35, 37.5, .5): put('drum', b + .25, HO, .4)
for i, (c, z) in enumerate(((DM, 34.5), (BB, 36.5), (CM, 37.75))): a = 32.5 + 2 * i; put('syn', a, pad(c + up(c), (z - a) * B, 500 + 700 * i, 1100 + 1300 * i), .7, rev=.2); line(a, z, c, g=.95, cut=600 + 200 * i)
put('fx', 34.5, noise_rise(3.2 * B), 1.1); roll(36.75, 37.75)
put('fx', 37.75, boom(1.6), .9); put('fx', 37.75, crash(2.4), .9); put('syn', 37.75, pad(up(FM) + FM, 3.1 * B, 4200, 1800), .95, rev=.3); line(37.75, 40.75, FM, (1, 0, 1, 1, 0, 1, 1, 0), g=1.1, cut=900); groove(37.75, 40.75, cl=0); [put('drum', b, CLAP, .8, rev=.2) for b in (38.75, 40.75)]
for b, m in ((37.75, 89), (38.5, 84), (39.25, 81), (39.75, 84), (40.25, 89)): put('lead', b, stone(m, 1.5), .8, rev=.45, dl=.4)
# ── 41–49 the size
put('fx', 41, boom(1.4), .6); [put('lead', 41 + b, stone(m, 1.6, .5), .75, rev=.6, dl=.4) for b, m in ((0, 69), (.5, 72), (1, 65), (1.5, 69))]; put('syn', 41, pad([45, 52, 57], 2 * B, 260, 500), .6, rev=.3)
put('fx', 43, noise_rise(2 * B), 1.5); [put('lead', 43 + i / 8, stone(SCALE[2 + i], .6), .3 + .02 * i, pan=(-.4, .4)[i % 2], rev=.3) for i in range(16)]; put('syn', 43, pad([45, 57, 64], 2 * B, 400, 5200), .7, rev=.2)
put('fx', 45.6, boom(2.2), 1.2); put('fx', 45.6, crash(2.4), .8); put('lead', 45.6, slab(57, 2.4), 1.3, rev=.5); put('drum', 45.6, CLAP, .8, rev=.5); put('syn', 45.6, pad([33, 45, 52, 57, 60], 3.1 * B, 1500, 500), .85, rev=.35)
[put('lead', b, stone(m, 1.4, .6), .6, rev=.6, dl=.45) for b, m in ((46.5, 76), (47, 72), (47.75, 69), (48.25, 71))]; put('fx', 48.4, whoosh(.4), 1.1, rev=.2)
# ── 49–57 stake, burn
put('fx', 49, crash(1.8), .75); groove(49, 56.5); shaker(49, 57)
for i, c in enumerate((DM, BB, FM, CM)): a = 49 + 2 * i; line(a, min(a + 2, 56.5), c, (1, 0, 1, 1, 0, 0, 1, 0), g=1.05, cut=800); put('syn', a, pad(up(c), (2 if i < 3 else 1.5) * B, 1100, 2300), .5, rev=.15); hit(a, up(c), .8); hit(a + 1.5, up(c), .55); walk(a, min(a + 2, 56.5), c, .32)
PA = [v for _, v in D['paid'][-5:]]
for i, v in enumerate(PA): put('lead', 49.35 + i * .3, slab(62 + int(24 * (v / max(PA)) ** .5)), .55 + .5 * (v > 0), rev=.35, dl=.2)
put('fx', 53.9, noise_rise(1.1 * B)[::-1], .8); put('fx', 54.9, boom(1.6), .9); [put('lead', 54.95 + .1 * i, stone((74, 77, 81, 86, 89)[i], 1.5), .62, pan=-.4 + .2 * i, rev=.5, dl=.35) for i in range(5)]; roll(56.5, 57, .3, .6)
# ── 57–69 the dev: a line, a hit
put('fx', 57, crash(1.6), .7); groove(57, 63.5, oh=0); shaker(57, 63.5, .24)
for a, z, c in ((57, 59, DM), (59, 61, GM), (61, 63.5, BB)): line(a, z, c, (1, 0, 0, 1, 0, 1, 0, 0), g=1., cut=650); put('syn', a, pad(c + up(c)[1:3], (z - a) * B, 700, 1500), .55, rev=.2)
for b, m in ((57, 62), (58.6, 65), (60.5, 58), (62.3, 67)): put('lead', b, slab(m), 1.1, rev=.35, dl=.3); hit(b, [m, m + 3, m + 7], .7, .5, 4000, .4, 6.)
[put('lead', 60.6 + .1 * i, stone(74 - 3 * i, .7), .4, rev=.4) for i in range(8)]; [put('lead', 62.4 + .09 * i, stone((77, 79, 82, 84, 86, 89, 91, 94)[i], .8), .42, rev=.4) for i in range(8)]
put('fx', 64, boom(2.4), 1.2); put('lead', 64, slab(62, 2.4), 1.3, rev=.6, dl=.4); put('syn', 64, pad(FM + up(FM), 1.8 * B, 3000, 700), .7, rev=.4)   # Sold zero.
put('fx', 65.6, whoosh(.4), 1., rev=.2); groove(66, 68.5, oh=0, g=.9); line(66, 68.5, DM, g=.95, cut=600); put('syn', 66, pad(DM + [69], 2.6 * B, 800, 1900), .6, rev=.2); [put('lead', 66.15 + .12 * i, stone((62, 65, 67, 69, 72, 74)[i] + 12, 1.1), .62, pan=-.4 + .16 * i, rev=.4, dl=.3) for i in range(6)]
# ── 69–77 the risks
put('fx', 69, boom(2.), .8); put('syn', 69, pad([38, 45, 50, 53], 8 * B, 320, 900), .8, rev=.35); [put('bass', 69 + i / 2, bass(38 if i < 8 else 34, B * .4, 260), .7) for i in range(15)]
for i, m in enumerate((50, 49, 46)): b = 70 + 1.5 * i; put('fx', b, boom(1.8), 1.05); put('lead', b, slab(m + 12, 2.), 1.25, rev=.5, dl=.3); put('drum', b, CLAP, .7, rev=.6); hit(b, [m, m + 7, m + 12, m + 15], .9, .7, 2600, .5, 4.)
put('fx', 74.6, noise_rise(2.4 * B), 1.3); roll(76, 77, .15, .7)
# ── 77–88 found by NEXORA
put('fx', 77, boom(2.), 1.1); put('fx', 77, crash(2.8), 1.05); groove(77, 87.5); shaker(77, 88)
for i, c in enumerate((BB, FM, CM, DM, BB, CM)): a, z = 77 + 2 * i, min(79 + 2 * i, 87.6); 0 if a >= z else (line(a, z, c, (1, 0, 1, 1, 0, 1, 1, 0), g=1.1, cut=1000), put('syn', a, pad(up(c) + c, (z - a) * B, 2000, 3800), .72, rev=.2), hit(a, up(c), .9), hit(a + .75, up(c), .5), a + 1.5 < z and hit(a + 1.5, up(c), .65), walk(a, z, c, .3))
for b, m in ((77, 86), (77.75, 84), (78.5, 81), (79, 77), (79.6, 81), (80.2, 84), (81, 88), (81.75, 86)): put('lead', b, stone(m, 1.5), .85, rev=.4, dl=.35)
put('fx', 82.2, whoosh(.5), 1.3, rev=.3); [put('lead', 82.5 + .28 * i, slab((65, 69, 72)[i]), .9, rev=.3) for i in range(3)]; put('lead', 83.9, slab(77), 1.1, rev=.4); put('fx', 85, whoosh(.4), 1., rev=.2); put('lead', 85.5, stone(89, 1.6), .8, rev=.5, dl=.4); put('fx', 86, noise_rise(2 * B), 1.3); roll(87.5, 88)
# ── 88–96 the name
kick(88, 1.15); put('fx', 88, boom(2.8), 1.2); put('fx', 88, crash(3.4), 1.); t = 8 * B; put('syn', 88, pad([38, 50, 57, 62, 65, 69, 74], t, 4600, 600) * np.exp(-T(t) * .5)[:, None], 1.2, rev=.35)
for b, m in ((88, 74), (88.5, 77), (89, 81), (89.5, 84), (90, 86), (91, 81), (92, 77), (93, 74)): put('lead', b, stone(m, 2.2, .7), .85, rev=.6, dl=.45)

# ── the effects of the site, at the volume of the site
def site(name, b, g=1.):
    p = f'{H}/audio/sfx/{name}.f32'
    if os.path.exists(p): put('site', b, np.fromfile(p, np.float32).reshape(-1, 2).astype(float), g)
site('chime', 8); site('swoosh', 13.6); site('swoosh', 82.3); site('token', 77.1); site('wallet', 66); site('chime', 88); [site('tick', b) for b in (20, 21, 22, 23, 57, 58.6, 60.5, 62.3)]

# ── the desk
L = N + PAD; duck = np.ones(L); r = int(.23 * SR); sh = 1 - .72 * (1 - (np.arange(r) / r)) ** 1.6
for b, g in kicks: i = int(round(b * B * SR)); z = min(L, i + r); duck[i:z] = np.minimum(duck[i:z], 1 - (1 - sh[:z - i]) * min(1, g))
ir_t = T(2.1); ir = filt(rng.normal(size=(len(ir_t), 2)), 'band', [260, 7600]) * np.exp(-ir_t * 3.4)[:, None]; ir[:int(.012 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0)); wet = np.stack([fftconvolve(send[:, c], ir[:, c])[:L] for c in (0, 1)], 1)
d = int(.75 * B * SR); echo = np.zeros_like(dly); s = filt(filt(dly, 'high', 500), 'low', 5200)
for k in range(1, 6): e = np.zeros_like(s); e[d * k:] = s[:-d * k] * .5 ** k; echo += e if k % 2 else e[:, ::-1]
du = duck[:, None]; mid = lambda x, w: np.stack([(x[:, 0] + x[:, 1]) / 2] * 2, 1) * (1 - w) + x * w
G = {'kick': .46, 'drum': 1.1, 'bass': .46, 'syn': 1.0, 'lead': .58, 'fx': .42, 'site': 1.3}
mix = bus['kick'] * G['kick'] + bus['drum'] * G['drum'] + mid(filt(bus['bass'], 'low', 5200) * du, 0) * G['bass'] + filt(bus['syn'], 'high', 150) * (.25 + .75 * du) * G['syn'] + bus['lead'] * G['lead'] * (.6 + .4 * du) + bus['fx'] * G['fx'] + (wet * .42 + echo * .3) * (.45 + .55 * du) * .6 + bus['site'] * G['site']
mix = filt(mix[:N], 'high', 28); f = int(1.3 * SR); mix[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.4
mix = np.tanh(mix * 1.15 / max(1e-9, np.percentile(np.abs(mix), 99.9)) * .95); os.makedirs(H + '/audio', exist_ok=True); raw = H + '/audio/raw.f32'; mix.astype(np.float32).tofile(raw)
for n, x in bus.items(): print(f'{n:5} rms {np.sqrt((x[:N] ** 2).mean()) * G[n]:.4f}')
m = subprocess.run(['ffmpeg', '-hide_banner', '-f', 'f32le', '-ar', '48000', '-ac', '2', '-i', raw, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; gain = -13.2 - float(m.rsplit('I:', 1)[1].split('LUFS')[0])
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', '48000', '-ac', '2', '-i', raw, '-af', f'volume={gain:.2f}dB,alimiter=limit=0.84:attack=3:release=60:level=false:asc=1', '-c:a', 'pcm_s24le', H + '/audio/mix.wav'], check=True); os.remove(raw)

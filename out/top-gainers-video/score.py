# The music of the film, composed for it: 128 beats a minute, every cut on a beat. python3 score.py → audio/mix.wav (the effects of the site on top, at their own volume: node render_sfx.js …)
# In the climb of $STAFFA (beats 48 to 56) the melody is its price: each note is the value of that hour, put on the scale.
import json, os, subprocess
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
H = os.path.dirname(os.path.abspath(__file__)); SR = 48000; B = 60 / 128; N = int(round(100 * B * SR)); PAD = SR * 4; rng = np.random.default_rng(4)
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
AM, FM, CM, GM, EM = [57, 60, 64, 69], [53, 57, 60, 65], [55, 60, 64, 67], [55, 59, 62, 67], [52, 55, 59, 64]; RO = {id(AM): 33, id(FM): 29, id(CM): 36, id(GM): 31, id(EM): 28}
def hit(b, ch, g=1., d=.34, cut=5200, rev=.3, dec=9.): put('syn', b, stab(ch, d, cut, dec=dec), g, rev=rev, dl=.12)
def line(a, z, ch, pat=(1, 0, 1, 1, 0, 1, 1, 0), oct=(0, 0, 0, 12, 0, 0, 12, 0), g=1., cut=900):
    for i in range(int(round((z - a) * 4))):
        if pat[i % 8]: put('bass', a + i / 4, bass(RO[id(ch)] + oct[i % 8], B * .235, cut), g)
def arp(a, z, ch, g=.5, st=.25, up=12):
    q = [ch[0], ch[1], ch[2], ch[3], ch[2], ch[1]]
    for i in range(int(round((z - a) / st))): put('lead', a + i * st, pluck(q[i % 6] + up + (12 if i % 12 > 6 else 0)), g, pan=(-.45, .45)[i % 2], rev=.22, dl=.3)

# ── A 0–4: a hit on every cut
put('fx', 0, crash(), .8); put('fx', 0, boom(), .8); groove(0, 4); line(0, 4, AM, g=1.05, cut=1300)
for b, c, u in ((0, AM, 0), (1, AM, 0), (1.5, CM, 0), (2, FM, 0), (2.5, GM, 0), (3, AM, 12), (3.2, AM, 12), (3.4, CM, 12), (3.6, CM, 12), (3.8, GM, 12)): hit(b, [m + u for m in c], 1.05 if b < 3 else .8, .3 if b < 3 else .16)
for i in range(8): put('drum', 3 + i / 8, SN, .25 + .06 * i, pan=.1 * (-1) ** i)
# ── B 4–8: stop time
for b, c, g in ((4, AM, 1.15), (5, FM, 1.2)): kick(b, 1.1); hit(b, c, g, .5, 6200, .5, 6.); put('drum', b, CLAP, .8, rev=.4); put('fx', b, boom(.8), .5)
kick(6, 1.1); put('fx', 6, boom(), .9); put('fx', 6, crash(), .7); put('syn', 6, pad([m + 12 for m in CM] + [48, 55], 2 * B, 900, 6500), .95, rev=.35); arp(6, 8, CM, .42, .25, 24); put('fx', 6, noise_rise(2 * B), 1.0)
for i in range(4): put('drum', 7.5 + i / 8, SN, .3 + .1 * i)
# ── C 8–16: the site, one stop a beat
put('fx', 8, crash(), .8); groove(8, 14.5); groove(15, 16, cl=0)
for a, c in ((8, AM), (10, FM), (12, CM), (14, GM)): line(a, a + 2, c, g=1.05, cut=1100); put('syn', a, pad(c, 2 * B, 1100, 2100), .36, rev=.12)
for i, c in enumerate((AM, AM, FM, FM, CM, CM, GM, GM)): hit(8 + i, [m + 12 for m in c], .72 if i else 1.); put('fx', 8 + i - .3, whoosh(.3), .75 if i else 0, rev=.15)
arp(8, 14.5, AM, .3); put('fx', 14.5, whoosh(.5), 1.2, rev=.3); put('fx', 15, boom(.9), .7); put('fx', 15, crash(1.2), .5)
for i in range(6): put('lead', 14.62 + .04 * i * 1.6, pluck(76 + (0, 3, 5, 7, 10, 12)[i]), .55, pan=-.5 + .2 * i, rev=.35, dl=.3)
for i in range(4): put('drum', 15.5 + i / 8, SN, .35 + .1 * i)
# ── D 16–20: three lights
kick(16, 1.1); put('fx', 16, boom(), .9); put('syn', 16, pad([45, 57, 60, 64], 4 * B, 380, 2600), .8, rev=.3)
for i, c in enumerate(([57, 60, 64], [60, 64, 67], [64, 69, 72, 76])): b = 17 + i; kick(b, 1.05); put('drum', b, CLAP, .85, rev=.45); hit(b, c, .95 + .12 * i, .5, 5200, .5, 5.5); put('fx', b, boom(.7), .5)
put('fx', 18, noise_rise(2 * B), 1.15)
for i in range(8): put('drum', 19 + i / 8, SN, .18 + .07 * i)
# ── E 20–44: the three
for k, (c1, c2) in enumerate(((AM, FM), (CM, GM), (FM, GM))):
    a = 20 + 8 * k; put('fx', a, crash(), .85); put('fx', a, boom(.8), .55); groove(a, a + 7.5); line(a, a + 4, c1, g=1.05); line(a + 4, a + 7.5, c2, g=1.05)
    for b, c in ((a, c1), (a + 4, c2)): put('syn', b, pad(c, (4 if b == a else 3.5) * B, 900, 2700), .44, rev=.15)
    hit(a, [m + 12 for m in c1], 1.1, .5, 6000, .4, 6.); hit(a + 1.5, [m + 12 for m in c1], .6); hit(a + 4, [m + 12 for m in c2], 1.1, .5, 6000, .4, 6.); hit(a + 5.5, [m + 12 for m in c2], .7); hit(a + 6, [m + 12 for m in c2], .8)
    for i, b in enumerate((2, 2.5, 3)): put('lead', a + b, pluck((c1[1], c1[2], c1[3])[i] + 24, .8), .95, rev=.4, dl=.4)
    arp(a, a + 2, c1, .26); arp(a + 3.25, a + 7.5, c2, .3); put('fx', a + 3.75, whoosh(.4), 1., rev=.2); put('fx', a + 7.3, whoosh(.36), 1.2, rev=.2); put('fx', a + 6.5, noise_rise(1.4 * B), .8)
    for i in range(4): put('drum', a + 7.5 + i / 8, SN, .3 + .1 * i)
# ── F 44–48: almost nothing
put('fx', 44, boom(2.2), 1.); put('syn', 44, pad([45, 52, 57], 4 * B, 260, 700), .7, rev=.35)
for b, m in ((44.15, 76), (44.35, 72), (45.1, 69), (45.3, 71), (45.5, 76)): put('lead', b, pluck(m, 1.4, .5), .7, rev=.7, dl=.5)
# 48–56: the climb. A note every quarter of a beat: the price of that hour
C = json.load(open(H + '/data/charts.json'))['$STAFFA']; D = json.load(open(H + '/data/film.json')); W = next(t for t in D['tokens'] if t['sym'] == '$STAFFA'); pk = max(q[2] for q in C if q[0] >= W['found']); ip = next(i for i, q in enumerate(C) if q[2] == pk)
P = [(W['found'], W['atFound'])] + [(q[0] + 3600, q[1]) for q in C[:ip] if q[0] + 3600 > W['found'] + 900] + [(W['peakAt'], W['atFound'] * (1 + W['peak']))]; X = np.array([p[0] for p in P]); Y = np.array([p[1] for p in P]); SC = [57 + 12 * o + n for o in range(4) for n in (0, 3, 5, 7, 10)]
def price(b):
    k = np.clip(((b - 48) / 7.55 - .02) / .98, 0, 1); e = .56 * (k / .42) ** 1.15 if k < .42 else .56 + .44 * ((k - .42) / .58) ** 1.35; return np.interp(X[0] + (X[-1] - X[0]) * e, X, Y)
for i in range(30):
    b = 48 + i / 4; v = np.log(price(b) / W['atFound'] * 1.12) / np.log(5.5); put('lead', b, pluck(SC[int(np.clip(v * 17 + 1, 0, 19))], .45, 1 + i / 30), .5 + .5 * i / 30, pan=(-.35, .35)[i % 2], rev=.3, dl=.35)
for b in np.arange(48, 52, 1): kick(b, .8)
for b in np.arange(52, 54, .5): kick(b, .85)
for b in np.arange(54, 55.5, .25): kick(b, .8)
for i in range(16): put('drum', 51.5 + i / 4, SN, .1 + .02 * i)
for i in range(8): put('drum', 54.5 + i / 8, SN, .4 + .05 * i)
for i in range(4): put('syn', 48 + 2 * i if i < 3 else 54, pad([45, 57, 60, 64 + (0, 1, 3, 5)[i]], (2 if i < 3 else 1.55) * B, (300, 500, 900, 1600)[i], (500, 900, 1600, 5200)[i]), .72, rev=.2)
put('fx', 50, noise_rise(5.55 * B), 1.7)
# 56–64: the top
put('fx', 56, boom(2.4), 1.15); put('fx', 56, crash(3.2), 1.1); groove(56, 63.5); seq = (FM, GM, AM, CM)
for i, c in enumerate(seq): a = 56 + 2 * i; line(a, a + (2 if i < 3 else 1.5), c, g=1.1, cut=1400); put('syn', a, pad([m + 12 for m in c] + c, (2 if i < 3 else 1.5) * B, 3200, 5200), .82, rev=.22); [hit(a + s, [m + 12 for m in c], g, .4, 7000, .35, 7.) for s, g in ((0, 1.1), (.75, .75), (1.5, .85)) if a + s < 63.5]
for b, m in ((56, 81), (56.75, 79), (57.5, 77), (58, 79), (58.75, 83), (59.5, 86), (60, 88), (60.75, 86), (61.5, 84), (62, 88), (62.75, 91), (63.25, 88)): put('lead', b, pluck(m, .9, 1.3), .95, rev=.4, dl=.4); put('lead', b, pluck(m - 12, .9), .5, rev=.2)
put('fx', 63.2, whoosh(.4), 1.2, rev=.2); [put('drum', 63.5 + i / 8, SN, .35 + .1 * i) for i in range(4)]
# ── G 64–80: the list, a step a beat; then the ten
put('fx', 64, crash(), .8); groove(64, 71.5); prog = (AM, FM, CM, GM)
for i, c in enumerate(prog): a = 64 + 2 * i; line(a, a + (2 if i < 3 else 1.5), c, g=1.05); put('syn', a, pad(c, (2 if i < 3 else 1.5) * B, 1000, 2400), .4, rev=.12)
for i in range(7): c = prog[min(3, i // 2)]; hit(64 + i, [m + 12 for m in c], .85); put('lead', 64 + i, pluck((69, 72, 76, 77, 79, 83, 84)[i] + 12, .7, 1.4), .85, rev=.35, dl=.35); put('fx', 64 + i - .28, whoosh(.26), .55 if i else 0)
for i in range(4): put('drum', 71 + i / 8, SN, .2 + .1 * i)
put('fx', 71.35, whoosh(.5), 1.3, rev=.3); put('fx', 72, crash(), .85); put('fx', 72, boom(.8), .6); groove(72, 79.5)
for i, c in enumerate((FM, GM, AM, CM)): a = 72 + 2 * i; line(a, a + (2 if i < 3 else 1.5), c, g=1.08, cut=1200); put('syn', a, pad([m + 12 for m in c], (2 if i < 3 else 1.5) * B, 1800, 4200), .6, rev=.18); [hit(a + s, [m + 12 for m in c], g) for s, g in ((0, .95), (.75, .6), (1.5, .7)) if a + s < 79.5]
for i in range(10): put('lead', 72.4 + .12 * i, pluck((69, 72, 74, 76, 79, 81, 84, 86, 88, 91)[i], .5, 1.2), .7, pan=-.6 + .13 * i, rev=.35, dl=.25)
arp(74, 79.5, AM, .26)   # and the five that step forward
for i in range(5): put('lead', 75 + i, pluck((81, 88, 76, 84, 79)[i] + 12, .8, 1.5), .85, rev=.4, dl=.4)
True; [put('drum', 79.5 + i / 8, SN, .3 + .1 * i) for i in range(4)]
# ── H 80–88: the phone
put('fx', 80, crash(1.6), .6); kick(80); groove(80, 84, kk=0, oh=0, g=.9); groove(84, 87.5)
for i, c in enumerate((AM, FM, CM, GM)): a = 80 + 2 * i; line(a, a + (2 if i < 3 else 1.5), c, g=.85 if i < 2 else 1.05, cut=600 if i < 2 else 1100); put('syn', a, pad(c, (2 if i < 3 else 1.5) * B, 800, 2000 + 700 * i), .48, rev=.15); hit(a, [m + 12 for m in c], .95, .5, 5600, .4, 6.); (kick(a) if i == 1 else None)
arp(80, 87.5, CM, .28)
for i in range(5): put('lead', 85.6 + .1 * i, pluck((76, 79, 83, 86, 91)[i], .7, 1.2), .8, pan=-.5 + .25 * i, rev=.4, dl=.3)
put('fx', 85.4, whoosh(.45), 1., rev=.2); put('fx', 86.5, noise_rise(1.5 * B), 1.1); [put('drum', 87.5 + i / 8, SN, .3 + .1 * i) for i in range(4)]
# ── I 88–100: the question, the name
put('fx', 88, boom(2), .9); put('syn', 88, pad([45, 52, 57, 60], 3.6 * B, 300, 1100), .7, rev=.4)
for b, m in ((88.05, 76), (88.3, 72), (88.6, 74), (89.5, 79), (89.75, 76)): put('lead', b, pluck(m, 1.4, .6), .75, rev=.7, dl=.5)
put('fx', 90, noise_rise(1.95 * B), 1.2); kick(92, 1.15); put('fx', 92, boom(2.6), 1.15); put('fx', 92, crash(3.4), 1.)
t = 8 * B; put('syn', 92, pad([36, 48, 55, 60, 64, 67, 71, 76], t, 5200, 700) * np.exp(-T(t) * .42)[:, None], 1.25, rev=.35)
for b, m in ((92, 88), (92.5, 91), (93, 95), (93.5, 91), (94, 100), (95, 95), (96, 91), (97, 88)): put('lead', b, pluck(m - 12, 1.6, .8), .7, rev=.6, dl=.5)

# ── the effects of the site, at the volume of the site
def site(name, b, g=1.):
    p = f'{H}/audio/sfx/{name}.f32'
    if os.path.exists(p): x = np.fromfile(p, np.float32).reshape(-1, 2).astype(float); put('site', b, x, g)
for b in (8, 9, 10, 11, 12, 13, 14): site('tick', b)
for k in range(3): site('token', 20 + 8 * k); site('blip', 25.5 + 8 * k); site('blip', 26 + 8 * k); site('swoosh', 23.9 + 8 * k)
for i in range(7): site('tick', 64 + i)
for b in (82, 84): site('tick', b)
site('chime', 56); site('swoosh', 14.6); site('chime', 92); site('wallet', 84.4)

# ── the desk
L = N + PAD; duck = np.ones(L); r = int(.23 * SR); sh = 1 - .72 * (1 - (np.arange(r) / r)) ** 1.6
for b, g in kicks: i = int(round(b * B * SR)); z = min(L, i + r); duck[i:z] = np.minimum(duck[i:z], 1 - (1 - sh[:z - i]) * min(1, g))
ir_t = T(2.1); ir = filt(rng.normal(size=(len(ir_t), 2)), 'band', [260, 7600]) * np.exp(-ir_t * 3.4)[:, None]; ir[:int(.012 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0)); wet = np.stack([fftconvolve(send[:, c], ir[:, c])[:L] for c in (0, 1)], 1)
d = int(.75 * B * SR); echo = np.zeros_like(dly); s = filt(filt(dly, 'high', 500), 'low', 5200)
for k in range(1, 6): e = np.zeros_like(s); e[d * k:] = s[:-d * k] * .5 ** k; echo += e if k % 2 else e[:, ::-1]
du = duck[:, None]; mid = lambda x, w: np.stack([(x[:, 0] + x[:, 1]) / 2] * 2, 1) * (1 - w) + x * w
G = {'kick': .46, 'drum': .88, 'bass': .48, 'syn': 1.0, 'lead': .74, 'fx': .4, 'site': 1.3}
mix = bus['kick'] * G['kick'] + bus['drum'] * G['drum'] + mid(filt(bus['bass'], 'low', 5200) * du, 0) * G['bass'] + filt(bus['syn'], 'high', 150) * (.25 + .75 * du) * G['syn'] + bus['lead'] * G['lead'] * (.6 + .4 * du) + bus['fx'] * G['fx'] + (wet * .42 + echo * .3) * (.45 + .55 * du) * .6 + bus['site'] * G['site']
mix = filt(mix[:N], 'high', 28); f = int(1.3 * SR); mix[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.4
mix = np.tanh(mix * 1.15 / max(1e-9, np.percentile(np.abs(mix), 99.9)) * .95); os.makedirs(H + '/audio', exist_ok=True); raw = H + '/audio/raw.f32'; mix.astype(np.float32).tofile(raw)
for n, x in bus.items(): print(f'{n:5} rms {np.sqrt((x[:N] ** 2).mean()) * G[n]:.4f}')
m = subprocess.run(['ffmpeg', '-hide_banner', '-f', 'f32le', '-ar', '48000', '-ac', '2', '-i', raw, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; gain = -13.2 - float(m.rsplit('I:', 1)[1].split('LUFS')[0])
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', '48000', '-ac', '2', '-i', raw, '-af', f'volume={gain:.2f}dB,alimiter=limit=0.84:attack=3:release=60:level=false:asc=1', '-c:a', 'pcm_s24le', H + '/audio/mix.wav'], check=True); os.remove(raw)

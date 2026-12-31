"""The sound of FOURTEEN FILES: the swing of music.py, the recorded lines of Mandy (lines.json), the tin troupe that counts (tinvoice.py), the harp of her wink (assets/noir) and the noises, all of them made here:
a tube that warms up, keys, a till, tiles, coins, a fire, bread, tin feet, a glass that breaks, a page that is torn off, fireworks.
    NXV_WORK=… python3 mix.py → $NXV_WORK/mix.wav (−14 LUFS, true peak ≤ −1 dB) · python3 mix.py fx → the noises alone, to listen to them"""
import glob, json, os, re, subprocess, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve
D = os.path.dirname(os.path.abspath(__file__)); W = os.environ['NXV_WORK']; SR = 48000; B = .4; LEN = 89.6; N = int(LEN * SR); T = np.arange(N) / SR; db = lambda x: 10 ** (x / 20); hs2 = 0
bq = lambda x, k, f, o=2: sosfilt(butter(o, f, k, fs=SR, output='sos'), x, axis=0); R = np.random.default_rng(10)
def dec(p, ch=2): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).astype(np.float64).reshape(-1, ch)
def room(sec, damp, seed):
    n = int(sec * SR); r = np.random.default_rng(seed); t = np.arange(n) / SR; o = r.standard_normal((n, 2)) * np.exp(-6.9 * t / sec)[:, None]; o = bq(bq(o, 'highpass', 190), 'lowpass', damp); return o / np.sqrt((o ** 2).sum(0))
wet = lambda x, ir: np.stack([fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in (0, 1)], 1); Rm, Hl = room(.8, 4300, 5), room(2.1, 3600, 9)
# ---- the music
mu = np.zeros((N, 2)); x = sf.read(W + '/music.wav')[0]; mu[:min(N, len(x))] = x[:N] * db(-2.0)
# ---- noises
fx = np.zeros((N, 2)); air = np.zeros((N, 2))
def put(x, t, gain=0., pan=0., to=None):
    to = fx if to is None else to; i = int(t * SR); x = np.asarray(x) * db(gain); p = (pan + 1) * np.pi / 4; j = max(0, -i); x = x[j:N - max(i, 0)]; i = max(i, 0)
    if len(x): to[i:i + len(x), 0] += x * np.cos(p) * 1.41; to[i:i + len(x), 1] += x * np.sin(p) * 1.41
def ring(F, d, seed=0, click=.4, bright=900.):
    """a thing that is struck: [(Hz, loud, how fast it dies)…]"""
    n = int(d * SR); t = np.arange(n) / SR; r = np.random.default_rng(seed); y = sum(a * np.sin(2 * np.pi * f * t + r.uniform(0, 6)) * np.exp(-t * q) for f, a, q in F); y += click * r.standard_normal(n) * np.exp(-t * bright); y *= np.minimum(1, t / .0004); return y / np.abs(y).max()
def hiss(d, lo, hi, env, seed=0): n = int(d * SR); r = np.random.default_rng(seed); x = bq(r.standard_normal(n), 'band', [lo, hi]); u = np.arange(n) / n; y = x * np.interp(u, [p[0] for p in env], [p[1] for p in env]); return y / (np.abs(y).max() + 1e-9)
bell = lambda s=0: ring([(2093, 1, 1.5), (2099, .8, 1.7), (4310, .34, 2.6), (5870, .30, 3.5), (7440, .16, 6), (9320, .10, 9), (1046, .10, 3)], 3.2, s, .5, 1400)
def brass(s, big=1.): r = np.random.default_rng(s); f0 = r.uniform(210, 420) / big; return ring([(f0 * k * r.uniform(.98, 1.02), a, q) for k, a, q in ((1, .9, 26), (2.31, .7, 34), (3.87, .6, 30), (5.93, .45, 44), (8.2, .3, 60), (11.7, .2, 90))], .5, s, .9, 260)
thud = lambda s=0, f=62, d=.45: ring([(f, 1, 9), (f * 1.62, .5, 15), (f * 2.9, .25, 28)], d, s, .5, 160)
coin = lambda s=0, d=.7: ring([(3150, .8, 9), (5210, .9, 12), (7420, .7, 16), (9950, .5, 24), (12300, .25, 34)], d, s, .3, 2200)
tick = lambda s=0, f=2600: ring([(f, .7, 330), (f * 1.7, .4, 420), (f * .37, .5, 210)], .05, s, .6, 700)
def servo(d, f0, f1, s=0): n = int(d * SR); u = np.linspace(0, 1, n); f = f0 + (f1 - f0) * np.sin(u * np.pi / 2); ph = 2 * np.pi * np.cumsum(f) / SR; y = .5 * np.sign(np.sin(ph)) + .5 * np.sin(ph * 2.01) + .5 * np.random.default_rng(s).standard_normal(n); return bq(y, 'band', [500, 4200]) * np.sin(np.pi * u) ** .7
buzz = lambda d, s=0: (lambda n: bq(np.sign(np.sin(2 * np.pi * 120 * np.arange(n) / SR)) * (.6 + .4 * np.random.default_rng(s).standard_normal(n)), 'band', [900, 6000]))(int(d * SR))
hs = lambda n: ((np.sin(n * 127.1 + 311.7) * 43758.5453) % 1 + 1) % 1                          # only so that the noises are spread; the picture has its own
def latch(s=0): return ring([(1850, 1, 38), (3420, .8, 46), (5630, .5, 70), (780, .6, 34)], .28, s, .9, 900)
def clap(s, n=26, spread=.012):
    """many hands at once: too many, and too exactly together, to be an audience that likes the show"""
    r = np.random.default_rng(s); L_ = int(.32 * SR); y = np.zeros((L_, 2))
    for _ in range(n): d = int(abs(r.normal(0, spread)) * SR); m = L_ - d; t = np.arange(m) / SR; f = r.uniform(850, 1900); x = bq(r.standard_normal(m), 'band', [f * .7, f * 1.9]) * np.exp(-t * r.uniform(60, 120)); p = r.uniform(.15, 1.4); y[d:, 0] += x * np.cos(p); y[d:, 1] += x * np.sin(p)
    return y / np.abs(y).max()
def puts(x, t, gain): i = int(t * SR); x = x[:N - i]; fx[i:i + len(x)] += x * db(gain)
def shimmer(d, s=0):
    r = np.random.default_rng(s); y = np.zeros(int(d * SR)); 
    for _ in range(int(26 * d)): a = r.uniform(0, d * .8); q = ring([(r.uniform(3000, 6200), 1, 22), (r.uniform(6500, 9800), .5, 34)], .3, int(r.integers(1e6)), .1, 1500) * r.uniform(.15, 1) * (1 - a / d); i = int(a * SR); m = min(len(q), len(y) - i); y[i:i + m] += q[:m]
    return y / np.abs(y).max()
def creak(d, s=0): n = int(d * SR); r = np.random.default_rng(s); u = np.linspace(0, 1, n); f = 95 + 60 * np.sin(u * 2.2) + 14 * np.sin(u * 31); ph = np.cumsum(f) / SR; y = ((ph % 1) < .06).astype(float); return bq(y + .02 * r.standard_normal(n), 'band', [500, 3800]) * np.sin(np.pi * u) ** .6
velvet = lambda d, s=0: hiss(d, 180, 2400, [(0, 0), (.18, 1), (.7, .7), (1, 0)], s)
heel = lambda s=0: ring([(165, 1, 42), (410, .7, 60), (1240, .5, 110), (2600, .25, 160)], .22, s, .8, 420)
def slam(t, k=0.): put(thud(1, 52, .8), t, -5 + k); put(thud(2, 96, .3), t, -9 + k); put(latch(3), t + .012, -13 + k, -.1); put(latch(4), t + .03, -15 + k, .1); put(shimmer(.5, 5), t + .02, -20 + k); put(hiss(.10, 300, 5000, [(0, 1), (1, 0)], 6), t, -14 + k)
def opens(t, k=0., d=.8): put(creak(d * .7, 7), t, -27 + k); put(hiss(d, 250, 3200, [(0, 0), (.3, 1), (1, 0)], 8), t, -27 + k); put(shimmer(1.5, 9), t + .12, -21 + k); put(sum(np.sin(2 * np.pi * f * np.arange(int(2.2 * SR)) / SR) * a for f, a in ((587.3, .5), (880, .35), (1174.7, .25), (1760, .12))) * np.interp(np.arange(int(2.2 * SR)) / SR, [0, .35, 2.2], [0, 1, 0]) ** 1.5, t + .05, -32 + k)

def tin_(s, big=1.):
    """a sheet of tin that is hit: many small modes, none of them in tune, and it is over quickly"""
    r = np.random.default_rng(s); f0 = r.uniform(300, 620) / big; return ring([(f0 * k * r.uniform(.96, 1.04), a, q) for k, a, q in ((1, .8, 30), (1.58, .7, 34), (2.44, .75, 38), (3.61, .6, 46), (5.2, .5, 60), (7.7, .35, 80), (10.9, .22, 110))], .30, s, 1.0, 330)
def crowd(s, n, spread, f, w=1.):
    r = np.random.default_rng(s); L_ = int((.45 + spread * 3) * SR); y = np.zeros((L_, 2))
    for q in range(n): x = f(int(r.integers(1e6))) * r.uniform(.4, 1); d = int(abs(r.normal(0, spread)) * SR); x = x[:L_ - d]; p = np.pi / 4 + w * r.uniform(-.7, .7); y[d:d + len(x), 0] += x * np.cos(p); y[d:d + len(x), 1] += x * np.sin(p)
    return y / np.abs(y).max()

def paper(d, s): return hiss(d, 1800, 11000, [(0, 0), (.1, 1), (.25, .3), (.5, .8), (1, 0)], s)
def clunk(s=0, big=1.): return ring([(196 / big, .9, 22), (523 / big, .7, 34), (1180 / big, .6, 52), (2350, .5, 90), (3900, .35, 140)], .35, s, .8, 380)                       # a tooth of a large wheel lets go
def tock(t, g, s=0): put(clunk(3 + s % 2, 1. + .12 * (s % 2)), t, g, -.08 + .16 * (s % 2)); put(tick(5 + s % 2, 2100 - 400 * (s % 2)), t + .004, g - 6)
def breaks(t, k=0., s=0, big=1.):
    """a glass as tall as a door: the blow, the sheet that sings for an instant, the pieces, and the pieces on the floor"""
    r = np.random.default_rng(900 + s); put(thud(s, 74, .4), t, -10 + k); put(hiss(.09, 900, 14000, [(0, 1), (.3, .5), (1, 0)], s), t, -10 + k); put(ring([(1870, .7, 14), (2930, .9, 17), (4410, 1, 20), (6630, .8, 26), (9120, .6, 34)], .5, s, .9, 500), t, -11 + k)
    L_ = int(1.9 * SR); y = np.zeros((L_, 2))
    for q in range(int(110 * big)):
        a = r.exponential(.10) if q < 50 * big else .35 + r.exponential(.28); a = min(a, 1.6); f = r.uniform(2300, 7600); x = ring([(f, 1, r.uniform(18, 60)), (f * r.uniform(1.4, 1.9), .7, r.uniform(30, 90)), (f * r.uniform(2.1, 2.6), .4, 110)], .28, int(r.integers(1e6)), .7, 1200) * r.uniform(.12, 1) ** 1.6; i = int(a * SR); x = x[:L_ - i]; p = r.uniform(.1, 1.47); y[i:i + len(x), 0] += x * np.cos(p); y[i:i + len(x), 1] += x * np.sin(p)
    puts(y / np.abs(y).max(), t, -9 + k)
def toll(t, g):                                                                 # the bell of the tower: hum, prime, minor third, fifth, octave, and what is above
    n = int(6.5 * SR); u = np.arange(n) / SR; f = 146.8; y = sum(a * np.sin(2 * np.pi * f * k * (1 + e) * u + i) * np.exp(-u * q) for i, (k, a, q, e) in enumerate(((.5, .7, .35, 0), (1, .9, .55, .001), (1.2, .85, .7, 0), (1.5, .45, .9, .002), (2, .8, 1.0, 0), (2.01, .4, 1.1, 0), (2.67, .4, 1.8, 0), (3.01, .4, 2.3, 0), (4.15, .32, 3.2, 0), (5.43, .22, 4.6, 0), (6.8, .16, 6.5, 0)))); y += 1.4 * np.random.default_rng(3).standard_normal(n) * np.exp(-u * 160); y *= np.minimum(1, u / .001); put(y / np.abs(y).max(), t, g)
def boom(t, g, p, s):                                                           # a rocket far away: the flower, a moment later the drum, then the crackle
    r = np.random.default_rng(s); d = .10 + .12 * r.random(); n = int(1.5 * SR); u = np.arange(n) / SR; y = bq(r.standard_normal(n), 'lowpass', 190) * np.exp(-u * 5) * 5 + .5 * bq(r.standard_normal(n), 'lowpass', 900) * np.exp(-u * 11); put(y / np.abs(y).max(), t + d, g, p)
    for _ in range(26): put(tick(int(r.integers(1e5)), r.uniform(1800, 5200)), t + d + .28 + r.uniform(0, 1.0), g - 15 + r.uniform(-7, 3), np.clip(p + r.uniform(-.3, .3), -1, 1))
SA, RO = json.load(open(D + '/lines.json')), json.load(open(D + '/robots.json')); r_ = np.random.default_rng(170)
CASE = [9.6, 12.8, 16.0, 19.2, 22.4, 25.6, 30.4, 35.2, 38.4, 41.6, 44.8, 48.0, 51.2, 57.6]
wood = lambda s=0, f=210, d=.2: ring([(f, 1, 46), (f * 2.4, .7, 62), (f * 4.6, .45, 90), (f * 8.1, .25, 140)], d, s, .7, 380)
key = lambda s=0: ring([(980 + 60 * (s % 5), .8, 150), (2350 + 90 * (s % 3), .7, 210), (410, .7, 120), (5200, .3, 320)], .10, s, .9, 900)
def relay(t, g=-15, p=0., s=0): put(ring([(1320, .9, 120), (2870, .7, 170), (340, .8, 70)], .16, 700 + s, 1., 700), t, g, p); put(tick(701 + s, 3100), t + .022, g - 5, p)
def blip(t, g=-24, d=.09, f0=900, f1=2600): n = int(d * SR); u = np.linspace(0, 1, n); put(np.sin(2 * np.pi * np.cumsum(f0 + (f1 - f0) * u ** .5) / SR) * np.sin(np.pi * u) ** .5 + .4 * np.random.default_rng(5).standard_normal(n) * (1 - u) ** 2, t, g)
def whoosh(t, d=.46, g=-20, p0=0., p1=.5, s=0): n = int(d * SR); u = np.linspace(0, 1, n); r = np.random.default_rng(s); y = sum(bq(r.standard_normal(n), 'band', [a, a * 2.2]) * np.interp(u, [0, c, 1], [0, 1, 0]) for a, c in ((260, .35), (700, .55), (1700, .75))); y /= np.abs(y).max(); p = (np.linspace(p0, p1, n) + 1) * np.pi / 4; puts(np.stack([y * np.cos(p), y * np.sin(p)], 1) * 1.41, t, g)
# 0 · the tube
relay(.10, -9); put(thud(1, 70, .5), .10, -13); n = int(1.3 * SR); u = np.arange(n) / SR; put(np.sin(2 * np.pi * (7900 * u + 900 * u ** 2)) * np.exp(-u * 3.2) * np.minimum(1, u / .05), .12, -37); put(buzz(1.2, 3) * np.exp(-u[:int(1.2 * SR)] * 2.4), .12, -26); [put(tick(20 + i, 3000 + 2600 * hs(i)), .16 + 1.0 * hs(i + 3) ** 2, -27 - 8 * hs(i + 5), r_.uniform(-.4, .4)) for i in range(24)]
[put(key(i), .8 + i / 22, -23 + 2 * hs(i), -.1) for i in range(17) if i not in (8, 11)]; [put(tick(60 + i, 1900), 1.6 + .8 * i / 11, -30) for i in range(11)]; [put(tick(80 + i, 2300), 2.4 + .6 * i / 16, -32) for i in range(16)]
put(velvet(.6, 90), 3.12, -26)
# 8 · the key
put(velvet(.5, 91), 8.1, -23, .3); put(ring([(520, 1, 40), (1180, .8, 60), (2600, .5, 100), (165, .9, 30)], .3, 92, 1., 380), 8.8, -7, .15); relay(8.83, -14, 0, 1); put(thud(93, 60, .5), 8.8, -9)
# every case: the picture jumps, something comes out of the glass, and it lands
for i, a in enumerate(CASE):
    p = .45 if i % 2 == 0 else -.45; p = 0 if i in (3, 12) else p; relay(a, -13, 0, 2 + i); blip(a + .01, -25, .08); whoosh(a + .26, .50, -17, 0, p, 30 + i); put(blip.__name__ and ring([(1240, .6, 9), (1870, .5, 12), (2790, .3, 16)], .5, 50 + i, .1, 900), a + .36, -31)
    put(thud(70 + i, 58 + 5 * (i % 4), .5), a + .76, -9 if i != 2 else -20, p)
c = lambda i: CASE[i - 1]
# 001 the till
for i in range(5):
    a = c(1) + 1.22 + B * i; put(thud(100 + i, 120, .18), a, -15, .4); [put(coin(110 + i * 7 + q, .4), a + .02 * q + .02 * hs(q + i), -19 - q, .35 + .1 * (q % 3 - 1)) for q in range(6)]; put(wood(120 + i, 240), a - .16, -23, .4); put(bell(i) * .6, a + .03, -25, .4)
# 002 the clock
[put(tock_, c(2) + .8 + 1.8 * i / 19, -15 + .25 * i, -.4) for i in range(20) for tock_ in (ring([(1750 - 350 * (i % 2), 1, 90), (3300, .5, 130), (620, .6, 70)], .12, 130 + i % 2, .8, 700),)]; put(bell(7), c(2) + 2.6, -14, -.4); whoosh(c(2) + 2.58, .5, -15, -.2, -1., 131); [put(coin(140 + i, .3), c(2) + 2.6 + .5 * hs(i), -21 - 6 * hs(i + 2), -.2 - .8 * hs(i + 4)) for i in range(22)]
# 003 the tiles
[put(ring([(1050 + 260 * hs(i), 1, 95), (2500 + 500 * hs(i + 2), .7, 130), (4300, .3, 190)], .10, 170 + i, .9, 800), c(3) + 1.12 + .068 * i, -14 - 3 * hs(i + 1), .75 - .5 * i / 24) for i in range(25)]; put(wood(199, 150, .3), c(3) + 2.86, -9, .25); [put(tick(200 + i, 1700), c(3) + .30 + .014 * i + .42, -25, .6 - .4 * i / 24) for i in range(25)]
# 004 the gloves
for i in range(11): p = -.8 + 1.6 * i / 10; put(velvet(.18, 220 + i), c(4) + .80 + .128 * i - .06, -27, p * .4); put(coin(230 + i, .5), c(4) + 1.10 + .128 * i, -17, p); put(ring([(1900, 1, 20), (3700, .5, 28)], .3, 240 + i, .2, 900), c(4) + 1.10 + .128 * i, -25, p)
[(whoosh(c(4) + 2.18 + .09 * i, .22, -21, p, p, 250 + i), put(coin(260 + i, .25), c(4) + 2.18 + .09 * i, -21, p)) for i, p in enumerate((-.6, -.3, .1, .5, .8))]
# 005 the scales
[put(coin(270 + i, .4), c(5) + .84 + .06 * i, -19, -.6) for i in range(8)]; [put(coin(280 + i, .4), c(5) + 1.62 + .06 * i, -19, -.3) for i in range(8)]; put(creak(.5, 290), c(5) + .9, -31, -.45); put(creak(.6, 291), c(5) + 1.65, -31, -.45); put(brass(292, 1.2), c(5) + 2.15, -16, -.45)
# 006 the box: a wheel under the comb
[put(tick(300 + i % 5, 1300 + 200 * (i % 5)), c(6) + .2 * i, -31, .35) for i in range(24)]; [puts(crowd(310 + i, 9, .012, lambda s: velvet(.12, s)), c(6) + .2 * i, -31) for i in range(4, 23)]
# 007 the fire, the stamp
n = int(3.9 * SR); u = np.arange(n) / SR; f_ = bq(np.random.default_rng(320).standard_normal((n, 2)), 'band', [110, 1500]) * (1 + .5 * np.sin(2 * np.pi * 7.3 * u) * np.sin(2 * np.pi * 3.1 * u))[:, None]; f_ /= np.abs(f_).max(); puts(f_ * np.interp(u, [0, .35, 2.2, 3.1, 3.9], [0, 1, .9, .3, 0])[:, None] * [1.2, .7], c(7) + .85, -15); [put(tick(330 + i, 1500 + 2200 * hs(i)), c(7) + 1.0 + 2.8 * hs(i + 7), -20 - 8 * hs(i + 9), -.5 + .3 * hs(i)) for i in range(60)]; put(hiss(.3, 300, 3000, [(0, 0), (.3, 1), (1, 0)], 331), c(7) + .84, -17, -.45)
put(paper(.3, 332), c(7) + .55, -22, -.1); put(thud(333, 58, .6), c(7) + 2.4, -4, -.1); put(ring([(240, 1, 30), (520, .6, 42), (1130, .3, 70)], .3, 334, .8, 200), c(7) + 2.4, -10, -.1)
# 008 the pen
put(paper(.35, 340), c(8) + .5, -19, .35); [put(hiss(.40, 2200, 9000, [(0, 0), (.1, .8), (.3, .3), (.45, 1), (.6, .4), (.8, .9), (1, 0)], 341 + i), c(8) + .86 + .475 * i, -20, .3 + .1 * (i % 2)) for i in range(4)]; [put(wood(345 + i, 420, .1), c(8) + .84 + .475 * i, -21, .35) for i in range(4)]
# 009 the suitcase
for i, a in enumerate((.8, 1.6, 2.4)): a += c(9); p = -.35 - .2 * i; put(thud(350 + i, 74, .35), a, -8, p); put(latch(353 + i), a + .06, -14, p); [put(coin(360 + i * 9 + q, .35), a + .12 + .018 * q, -18 - .7 * q, p) for q in range(8)]; put(latch(356 + i), a + .48, -16, p); put(wood(357 + i, 170), a + .50, -14, p); whoosh(a + .52, .30, -20, p, p - .2, 358 + i)
# 010 the hand
for i in range(6): a = c(10) + .8 + B * i; put(servo(.16, 260, 640, 380 + i), a - .20, -26, .2); put(coin(390 + i, .3), a - .13, -20, .2); put(brass(400 + i, 1.1), a, -11, .1 + .06 * i); put(thud(410 + i, 105, .2), a, -11, .1 + .06 * i)
# 011 the coins that breed
for i, (a, k) in enumerate(zip((.8, 1.0, 1.2, 1.4, 1.6, 1.8, 2.0), (1, 1, 2, 4, 8, 14, 18))): [put(coin(420 + i * 20 + q, .35), c(11) + a + .012 * hs(q + i) * k ** .5, -15 - 3.4 * np.log2(k + 1) * .6, -.45 + .5 * (hs(q * 3 + i) - .5) * min(1, k / 6)) for q in range(k)]
put(ring([(2637, 1, 2.4), (5274, .4, 4), (7910, .2, 7)], 1.2, 560, .1, 900), c(11) + 2.34, -23, -.4)
# 012 bread
for i in range(6): a = c(12) + .8 + .4 * i; put(hiss(.14, 900, 6500, [(0, 0), (.3, 1), (.6, .5), (1, 0)], 570 + i), a - .12, -14, .4); [put(tick(580 + i * 6 + q, 1100 + 700 * hs(q)), a - .10 + .02 * q, -19, .4) for q in range(6)]; put(wood(590 + i, 190, .2), a + .02, -10, .4); put(thud(596 + i, 130, .15), a + .22, -19, .35)
# 013 tin feet, strings
for i in range(14): put(tin_(600 + i), c(13) + .74 + .03 * i, -17, (-1 if i % 2 == 0 else 1) * .3 * (1 + i // 2 % 3))
for i in range(2, 16): a = c(13) + B * i; q = -17 if i < 6 else -29 if i < 12 else -20; puts(crowd(620 + i, 14, .008, tin_), a, q)
put(creak(1.3, 640), 56.1, -21, -.4); put(creak(1.2, 641), 56.3, -23, .4); whoosh(56.0, 1.3, -21, 0, 0, 642)
# 014 the glass
put(shimmer(1.4, 650), c(14) + .5, -23, -.4); put(thud(651, 46, .7), c(14) + .78, -8, -.4); n = int(2.4 * SR); u = np.arange(n) / SR; put(np.sin(2 * np.pi * 622.3 * u + .5 * np.sin(2 * np.pi * 4.3 * u)) * np.interp(u / u[-1], [0, .5, 1], [0, 1, .6]), 58.35, -31, -.4)
breaks(60.4, 2.5, 5, 1.4); put(thud(652, 44, .9), 60.4, -6); put(thud(656, 50, .9), 60.8, -5); [puts(shimmer(.3, 653 + i)[:, None] * [.9, .5], a, -30) for i, a in enumerate((62.9, 64.3, 65.8))]
# the last four beats of the year: the clock, and everybody looks
for i in range(4): a = 67.2 + .8 * i; put(ring([(1400, 1, 60), (2900, .6, 90), (520, .8, 45)], .2, 670 + i, .9, 600), a, -10 + i, 0); put(clunk(680 + i), a, -12 + i); put(clunk(684 + i, 1.2), a + .4, -19 + i); puts(crowd(690 + i, 14, .014, tin_), a + .05, -23)
# midnight: a page is torn off, and the sky
put(hiss(.55, 1500, 12000, [(0, .2), (.1, 1), (.3, .55), (.55, .9), (1, 0)], 700), 70.40, -9, -.2); put(paper(.7, 701), 70.8, -16, -.4); toll(70.4, -8); toll(72.0, -14); toll(73.6, -16); [puts(crowd(710 + i, 16, .02, tin_), 72 + B * i, -18) for i in range(8)]
for i in range(26): t = 70.4 + (.1 + .2 * i if i < 6 else 1.2 + .4 * (i - 6)); t < 79.6 and boom(t, (-11 if t < 75.2 else -19) - 3 * (i % 3), (.6 if i % 2 else -.6), 800 + i)
for i in range(70): put(tick(900 + i, 2600 + 2600 * hs(i)), 70.6 + 4 * hs(i + 3), -33, r_.uniform(-.9, .9))
[put(coin(1000 + i, .3), 72.0 + 3.1 * hs(i), -23 - 5 * hs(i + 2), .3 + .6 * hs(i + 4)) for i in range(44)]; [put(ring([(1100, 1, 95), (2600, .6, 130)], .1, 1050 + i, .9, 800), 72.3 + .05 * i, -22, .1 + .8 * i / 24) for i in range(25)]
put(velvet(.5, 750), 76.55, -20, .3); put(velvet(.4, 751), 77.3, -23, .3)
# eight keys; and the answer
for i, a in enumerate((80.2, 80.3, 80.4, 80.5, 80.7, 80.8, 80.9, 81.0)): put(key(760 + i), a, -8, -.2 + .05 * i); put(thud(770 + i, 180, .1), a, -15)
relay(81.4, -13, 0, 40); n = int(.30 * SR); u = np.arange(n) / SR; [put(bq(np.sign(np.sin(2 * np.pi * f * u)), 'band', [140, 2400]) * np.minimum(1, u / .004) * np.interp(u, [0, .10, .13], [1, 1, 0]), 81.42 + d, -20) for d, f in ((0, 220), (.13, 174))]
w_ = dec(glob.glob(f'{D}/../../assets/noir/wink.*.mp3')[0]); w_ = w_ / np.abs(w_).max(); puts(w_, 84.24, -9)
# the sign, and the rain
for a, d in ((0, .04), (.13, .06), (.28, .5), (B, .05), (B + .16, .4)): put(buzz(d, 41), 84.88 + a, -25); put(tick(8, 1800), 84.88 + a, -21)
[put(key(790 + i), 87.0 + i / 34, -27, .1) for i in range(26)]
n = N - int(84.8 * SR); r1 = bq(np.random.default_rng(75).standard_normal((n, 2)), 'band', [500, 7000]) * .024; r1[:int(.4 * SR)] *= np.linspace(0, 1, int(.4 * SR))[:, None]; air[-n:] += r1; put(buzz(LEN - 85.8, 44) * .5, 85.8, -42, 0, air)
# the desk: a tube that hums, and rain on a window
n = int(84.7 * SR); h_ = bq(np.random.default_rng(76).standard_normal((n, 2)), 'band', [90, 1600]) * .0030; h_ += (.0016 * np.sin(2 * np.pi * 60 * np.arange(n) / SR) + .0009 * np.sin(2 * np.pi * 120 * np.arange(n) / SR))[:, None] * np.interp(np.arange(n) / SR, [0, .1, .6], [0, 0, 1])[:, None]; air[:n] += h_
fx = np.tanh(fx * 1.6) / 1.25; fx = fx + .16 * wet(fx, Rm) + .16 * wet(fx, Hl)
# ---- the voices
def deess(x, r=.36): h = sosfiltfilt(butter(2, [5500, 14000], 'band', fs=SR, output='sos'), x); q = lambda y, n: np.sqrt(np.convolve(y ** 2, np.ones(n) / n, 'same')); e = q(h, 192); v = q(x - h, 960); L = r * np.sqrt((v[v > v.max() * .15] ** 2).mean()); k = sosfiltfilt(butter(1, 90, fs=SR, output='sos'), np.minimum(1, L / np.maximum(e, 1e-9))); return x - h * (1 - np.clip(k, 0, 1))
vo, duck, spans, ro = np.zeros(N), np.zeros(N), {}, np.zeros((N, 2)); CUT = {}
for k, l in SA.items():
    p = f'{D}/../the-double/vo/{l["h"]}.mp3'; x = dec(p if os.path.exists(p) else f'{D}/../../assets/vo/en/{l["h"]}.bt1.mp3', 1)[:, 0]; a, b = max(0, l['w'][0] - .07), min(len(x) / SR, l['end'] + .30, *([l['next'] - .03] if l['next'] > l['end'] + .02 else [])); x = x[int(a * SR):int(b * SR)].copy(); f = int(.012 * SR); x[:f] *= np.linspace(0, 1, f); x[-4 * f:] *= np.linspace(1, 0, 4 * f)
    x = bq(x, 'highpass', 85); x += .22 * bq(x, 'highpass', 3000) + .16 * bq(bq(x, 'lowpass', 260), 'highpass', 110); e = np.sqrt(np.convolve(x ** 2, np.ones(960) / 960, 'same')) + 1e-6; x *= (np.maximum(e, .012) / .08) ** -.38; x = deess(x); x *= db(-15.0) / np.sqrt((x[e > e.max() * .15] ** 2).mean()); i = int((l['shift'] + a) * SR); vo[i:i + len(x)] += x; duck[max(0, i - 4800):i + len(x)] = 1; spans[k] = (i / SR, (i + len(x)) / SR); CUT[k] = (x, i)
for k, l in RO.items():                                                                 # everybody counts
    x, _ = sf.read(f'{W}/tin/{k}.wav'); m = np.sqrt((x[np.abs(x).max(1) > .03] ** 2).mean()); x = x * db(dict(clap=-23., happy=-15.5).get(k, -18.0 + .7 * list(RO).index(k))) / m; i = int((l['shift'] - l['w'][0]) * SR); x = x[:N - i]; ro[i:i + len(x)] += x; duck[max(0, i - 2400):i + len(x)] = np.maximum(duck[max(0, i - 2400):i + len(x)], .28); spans['r:' + k] = (l['shift'] + .05, l['shift'] + l['d'] - .1)
if 'fx' in sys.argv: sf.write(W + '/fx.wav', fx * .5, SR); print('fx.wav'); sys.exit()
rms = lambda x, a, b: 20 * np.log10(np.sqrt((x[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-9)
d_ = np.clip(sosfiltfilt(butter(1, 3.2, fs=SR, output='sos'), duck), 0, 1.15)[:, None]; mu = mu + .10 * wet(mu, Hl); mu *= db(-6.5 * d_); fx *= db(-4.0 * d_); vs = np.stack([vo, vo], 1); vs += .10 * wet(vs, Rm);
ro += .34 * wet(ro, Hl); vs += ro; x = mu + vs + fx + air; x *= np.interp(T, [0, .02, LEN - .60, LEN - .03, LEN], [0, 1, 1, 0, 0])[:, None]; x = bq(x, 'highpass', 28); x *= .7 / np.abs(x).max(); pre, out = W + '/pre.wav', W + '/mix.wav'; sf.write(pre, x, SR, subtype='FLOAT')
def meas(p): o = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1]), float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', o)[-1])
G = -14 - meas(pre)[0]
for _ in range(5):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', f'volume={G:.2f}dB,acompressor=threshold=0.35:ratio=2:attack=12:release=160:makeup=1,aresample=192000,alimiter=limit=0.82:attack=4:release=90:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', out], check=True); I, P = meas(out)
    if abs(I + 14) < .15: break
    G += -14 - I
print(f'{I:.2f} LUFS, peak {P:.2f} dB, gain {G:.1f}'); print('voice / music / noises:', {k: (round(rms(vs, *s)), round(rms(mu, *s)), round(rms(fx, *s))) for k, s in spans.items()}); print('sec music/fx', ' '.join(f'{s}:{rms(mu, s, s + 1):.0f}/{rms(fx + air, s, s + 1):.0f}' for s in range(int(LEN))))

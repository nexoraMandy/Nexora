"""The sound of THE DOUBLE: the tango of music.py, the recorded lines of Mandy (lines.json), the crowd that counts (tinvoice.py), the harp of her wink (assets/noir) and the noises, all of them made here: a clock, porcelain,
paper, brass lids, coins, glass that breaks, a bell, fireworks. The one in the mirror says the same words a quarter of a second late, through the glass.
    NXV_WORK=… python3 mix.py → $NXV_WORK/mix.wav (−14 LUFS, true peak ≤ −1 dB) · python3 mix.py fx → the noises alone, to listen to them"""
import glob, json, os, re, subprocess, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve
D = os.path.dirname(os.path.abspath(__file__)); W = os.environ['NXV_WORK']; SR = 48000; B = .5; LEN = 102.4; N = int(LEN * SR); T = np.arange(N) / SR; db = lambda x: 10 ** (x / 20); b_ = lambda n, q=0: n * 2 + q * B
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
# the clock: on every second, near or far
for s in range(73): tock(s, -11 if s < 3 else -27 if s < 6 else -31 if s < 20 else -34 if s < 54 else -20 if s < 58 else -29 if s < 62 else -9 + .35 * (s - 62) if s < 72 else -8, s)
[tock(s, -9 - 3 * (s < 69) + 2 * (s == 69), s) for s in (69,)]
# the ball: feet, cloth, a room full of people who do not speak
for i in range(6): puts(crowd(40 + i, 22, .016, heel), 3 + i * B, -20); puts(crowd(60 + i, 10, .05, lambda s: velvet(.3, s)), 3 + i * B, -27)
for i in range(4): puts(crowd(50 + i, 14, .012, heel), 10 + i * B, -15); puts(crowd(70 + i, 8, .05, lambda s: velvet(.32, s)), 10 + i * B, -21)
put(velvet(.9, 80), 2.7, -22)
for i in range(4): puts(crowd(80 + i, 16, .035, lambda s: velvet(.28, s)), 12 + i * B - .03, -17); puts(crowd(90 + i, 9, .03, lambda s: tick(s, 1500 + s % 900)), 12 + i * B + .16, -22)
# one eye shuts, in the glass
w_ = dec(glob.glob(f'{D}/../../assets/noir/wink.*.mp3')[0]); w_ = w_ / np.abs(w_).max(); puts(bq(w_, 'highpass', 500), 18.18, -10); puts(w_, 88.68, -9)
# two cards
put(velvet(.4, 100), 19.98, -24); put(paper(.30, 101), 20.1, -20, -.2); put(paper(.30, 102), 20.24, -22, .2)
for j, a in enumerate((23, 23.5, 24, 24.5)): put(paper(.16, 110 + j), a - .02, -14 + j, -.3 + .2 * j); put(ring([(640 + 60 * j, 1, 60), (1500, .6, 90), (3100, .4, 140)], .14, 114 + j, .9, 600), a + .10, -15 + j, .3 - .2 * j)
put(thud(120, 58, .6), 26, -6); put(thud(121, 110, .25), 26, -12); put(paper(.10, 122), 26.0, -16)
# the works: iron, twice a second
for i in range(8): a = 28 + i * B; k = 0 if i < 4 else -2; put(thud(130 + i, 54, .5), a, -6 + k); put(ring([(310, 1, 16), (742, .8, 22), (1650, .6, 34), (3300, .4, 60)], .4, 138 + i, 1., 300), a, -11 + k, -.2 + .1 * (i % 4)); put(hiss(.22, 900, 9000, [(0, 1), (.2, .4), (1, 0)], 146 + i), a + .02, -21 + k); put(servo(.18, 180, 330, 150 + i), a + .08, -31, .4 - .2 * (i % 5)); [put(tick(160 + i + q, 1600 + 120 * q), a + .06 + .035 * q, -25, .3) for q in range(4)]; put(ring([(2600, .8, 30), (4100, .7, 40)], .2, 170 + i, .4, 900), a + .2, -24, .2)
# paper money
for a, p, s in ((31.90, -.4, 180), (32.90, .4, 181), (39.88, -.4, 182), (40.88, .4, 183)): put(paper(.42, s), a, -17, p); put(thud(s, 130, .14), a + .40, -20, p)
# crumbs: a wall of small lids
for i in range(230): a = 34 + 1.95 * i / 230 + r_.uniform(-.02, .02); put(ring([(r_.uniform(900, 1500), 1, 50), (r_.uniform(2200, 3300), .7, 70), (r_.uniform(4500, 6500), .4, 110)], .12, 200 + i, .6, 900), a, -21 + r_.uniform(-7, 3), r_.uniform(-.95, .95)); i % 3 or put(coin(500 + i, .22), a + .03, -28 + r_.uniform(-4, 3), r_.uniform(-.9, .9))
for i in range(4): puts(crowd(440 + i, 30, .012, lambda s: ring([(1200 + s % 400, 1, 46), (2700, .6, 70)], .12, s, .7, 800)), 34 + i * B, -14)
# three hundred, under glass
put(ring([(1480, 1, 3.2), (2960, .5, 4.5), (4470, .3, 7)], 1.7, 450, .1, 800), 42.0, -25); [put(coin(460 + i, .4), 42.02 + .05 * i + .03 * hs(i), -24 - i, -.2 + .08 * i) for i in range(6)]
# from hand to hand
put(velvet(.5, 470), 44.05, -24)
for i, a in enumerate((45, 46, 47, 48)): p = -.3 + .2 * i; put(velvet(.42, 471 + i), a - .40, -22, p); put(thud(475 + i, 120, .2), a, -15, p); [put(coin(480 + i * 9 + q, .4), a - .02 + .025 * q + .02 * hs(q + i), -15 - .9 * q, p + .1 * (q % 3 - 1)) for q in range(9)]
for i, a in enumerate((44.2, 45, 46, 47, 48)): put(paper(.10, 520 + i), a, -23, .1); put(thud(525 + i, 190, .10), a + .06, -21, .1)
# the glasses hum
for a, f, g in ((58, 587.3, -29), (58, 880, -33), (60, 622.3, -30)): n = int(3.9 * SR) if a == 58 else int(1.95 * SR); u = np.arange(n) / SR; put(np.sin(2 * np.pi * f * u + .5 * np.sin(2 * np.pi * 4.3 * u)) * np.interp(u / u[-1], [0, .3, .9, 1], [0, 1, .8, 0]), a, g, .3 if f > 700 else -.3)
# ten seconds, ten glasses
for i in range(10): t = 62 + i; far = i in (4, 7); breaks(t, (-5 if far else 0) + .25 * i, i, .8 if far else 1.); put(thud(540 + i, 48, .6), t, -8 + .3 * i)
for i in range(5): puts(crowd(560 + i, 14, .05, lambda s: velvet(.3, s)), 62.1 + 2 * i, -21)
# midnight
toll(72, -5.5); toll(74, -13); toll(76, -17); put(np.sin(2 * np.pi * 36.7 * np.arange(int(3 * SR)) / SR) * np.exp(-np.arange(int(3 * SR)) / SR * 1.2), 72, -11)
for i in range(150): a = 72.95 + 3.0 * (i / 150) ** .85; put(tick(600 + i, 1500 + 2600 * hs(i)), a, -25 + 5 * np.sin(np.pi * i / 150) + r_.uniform(-4, 3), r_.uniform(-.8, .8))
breaks(77.5, 1.5, 21, 1.3); put(thud(760, 44, .9), 77.5, -5)
# after the ball: here and there a piece still falls
for i, a in enumerate((78.55, 79.9, 81.4, 83.1)): puts(shimmer(.35, 770 + i)[:, None] * [1 - .5 * (i % 2), .5 + .5 * (i % 2)], a, -29)
# the sky
for i, t in enumerate((84.0, 84.25, 84.5, 85.0, 85.25, 85.5, 86.0, 86.25, 86.5, 87.0, 87.25, 87.5, 87.75, 88.0, 88.25, 88.5, 89.0, 89.125, 89.25, 89.5, 89.75)): boom(t, -17 - 3 * (i % 3), (.65 if i % 2 else -.65), 800 + i)
# the folder, the stamp
put(hiss(.5, 300, 3800, [(0, 0), (.7, .8), (.92, 1), (1, .2)], 7), 90.03, -21); put(thud(6, 105, .25), 90.48, -13); put(hiss(.09, 700, 6000, [(0, 1), (1, 0)], 8), 90.48, -15); put(velvet(.5, 850), 92.7, -27, .3); put(thud(7, 58, .6), 94.0, -4); put(ring([(240, 1, 30), (520, .6, 42), (1130, .3, 70)], .3, 9, .8, 200), 94.0, -10); put(hiss(.18, 500, 3000, [(0, 0), (.4, 1), (1, 0)], 9), 94.28, -27)
# the sign, and the rain
for a, d in ((0, .04), (.13, .06), (.28, .5), (B, .05), (B + .16, .4)): put(buzz(d, 41), 96.10 + a, -25); put(tick(8, 1800), 96.10 + a, -21)
n = N - int(96 * SR); r1 = bq(np.random.default_rng(75).standard_normal((n, 2)), 'band', [500, 7000]) * .026; r1[:int(.4 * SR)] *= np.linspace(0, 1, int(.4 * SR))[:, None]; air[-n:] += r1; put(buzz(LEN - 97.0, 44) * .5, 97.0, -42, 0, air)
air += bq(np.random.default_rng(76).standard_normal((N, 2)), 'band', [70, 900]) * .0022
fx = np.tanh(fx * 1.6) / 1.25; fx = fx + .16 * wet(fx, Rm) + .16 * wet(fx, Hl)
# ---- the voices
def deess(x, r=.36): h = sosfiltfilt(butter(2, [5500, 14000], 'band', fs=SR, output='sos'), x); q = lambda y, n: np.sqrt(np.convolve(y ** 2, np.ones(n) / n, 'same')); e = q(h, 192); v = q(x - h, 960); L = r * np.sqrt((v[v > v.max() * .15] ** 2).mean()); k = sosfiltfilt(butter(1, 90, fs=SR, output='sos'), np.minimum(1, L / np.maximum(e, 1e-9))); return x - h * (1 - np.clip(k, 0, 1))
vo, duck, spans, ro = np.zeros(N), np.zeros(N), {}, np.zeros((N, 2)); CUT = {}
for k, l in SA.items():
    p = f'{D}/vo/{l["h"]}.mp3'; x = dec(p if os.path.exists(p) else f'{D}/../../assets/vo/en/{l["h"]}.bt1.mp3', 1)[:, 0]; a, b = max(0, l['w'][0] - .07), min(len(x) / SR, l['end'] + .30, *([l['next'] - .03] if l['next'] > l['end'] + .02 else [])); x = x[int(a * SR):int(b * SR)].copy(); f = int(.012 * SR); x[:f] *= np.linspace(0, 1, f); x[-4 * f:] *= np.linspace(1, 0, 4 * f)
    x = bq(x, 'highpass', 85); x += .22 * bq(x, 'highpass', 3000) + .16 * bq(bq(x, 'lowpass', 260), 'highpass', 110); e = np.sqrt(np.convolve(x ** 2, np.ones(960) / 960, 'same')) + 1e-6; x *= (np.maximum(e, .012) / .08) ** -.38; x = deess(x); x *= db(-15.0) / np.sqrt((x[e > e.max() * .15] ** 2).mean()); i = int((l['shift'] + a) * SR); vo[i:i + len(x)] += x; duck[max(0, i - 4800):i + len(x)] = 1; spans[k] = (i / SR, (i + len(x)) / SR); CUT[k] = (x, i)
# through the glass: the same words, thinner, with the hall round them
def glassy(x, st=0.):
    if st: n = int(len(x) / 2 ** (st / 12)); x = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x)
    y = bq(bq(x, 'highpass', 420), 'lowpass', 3600); return .8 * y + .5 * ring_mod(y)
def ring_mod(y): t = np.arange(len(y)) / SR; return y * np.sin(2 * np.pi * 7.5 * t) * .6
def ghost(x, t, g, p): i = int(t * SR); x = x[:N - i] * db(g); q = (p + 1) * np.pi / 4; ro[i:i + len(x), 0] += x * np.cos(q) * 1.41; ro[i:i + len(x), 1] += x * np.sin(q) * 1.41
x, i = CUT['names']; ghost(glassy(x), i / SR + .25, -7.5, .75)
x, i = CUT['swear']; a = SA['swear']['shift'] + SA['swear']['w'][5]; y = x[int((a - i / SR - .02) * SR):]
for t, st, p, g in ((60.0 + .06, 0, -.55, -8), (60.5, -1, .55, -7), (61.0, 1, -.9, -7.5), (61.5, -3, .9, -6.5)): ghost(glassy(y, st), t - .02, g, p); duck[int(t * SR):int((t + .6) * SR)] = np.maximum(duck[int(t * SR):int((t + .6) * SR)], .5)
for k, l in RO.items():                                                                 # everybody counts
    x, _ = sf.read(f'{W}/tin/{k}.wav'); m = np.sqrt((x[np.abs(x).max(1) > .03] ** 2).mean()); x = x * db((-19.0 + .35 * list(RO).index(k)) if k != 'cp1' else -19) / m; i = int((l['shift'] - l['w'][0]) * SR); x = x[:N - i]; ro[i:i + len(x)] += x; duck[max(0, i - 2400):i + len(x)] = np.maximum(duck[max(0, i - 2400):i + len(x)], .28); spans['r:' + k] = (l['shift'] + .05, l['shift'] + l['d'] - .1)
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

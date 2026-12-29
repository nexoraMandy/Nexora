"""The sound of THE SUITCASE: the band of the page (assets/band, 76 to the minute, the first beat .35 s into each file), the recorded lines of Mandy (lines.json), the harp of her wink (assets/noir) and the noises, all of
them made here: leather, brass, coin, velvet, lamps, paid hands that clap exactly together. Nothing is louder than a voice.
    NXV_WORK=… python3 mix.py → $NXV_WORK/mix.wav (−14 LUFS, true peak ≤ −1 dB) · python3 mix.py fx → the noises alone, to listen to them"""
import glob, json, os, re, subprocess, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve
D = os.path.dirname(os.path.abspath(__file__)); W = os.environ['NXV_WORK']; SR = 48000; B = 60 / 76; BAR = 4 * B; LEN = round(79 * B * 30) / 30; N = int(LEN * SR); T = np.arange(N) / SR; db = lambda x: 10 ** (x / 20); g = lambda n: round(n * B * 30) / 30
bq = lambda x, k, f, o=2: sosfilt(butter(o, f, k, fs=SR, output='sos'), x, axis=0); R = np.random.default_rng(10)
def dec(p, ch=2): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).astype(np.float64).reshape(-1, ch)
def room(sec, damp, seed):
    n = int(sec * SR); r = np.random.default_rng(seed); t = np.arange(n) / SR; o = r.standard_normal((n, 2)) * np.exp(-6.9 * t / sec)[:, None]; o = bq(bq(o, 'highpass', 190), 'lowpass', damp); return o / np.sqrt((o ** 2).sum(0))
wet = lambda x, ir: np.stack([fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in (0, 1)], 1); Rm, Hl = room(.8, 4300, 5), room(2.1, 3600, 9)
# ---- the music, bar by bar: (bar of the film, bars, piece, from its bar, how loud). It stops when the lid falls, and when she says that he never sold
mu = np.zeros((N, 2))
PCS = [(.25, 2.77, 'i2', 2, -20.5), (3.5, 5, 's1', 0, -19.5), (8.5, 3.72, 'c1', 0, -19.5), (13.5, 2.5, 'i1', 0, -20.0), (16, .84, 'k1', 4, -20.5), (17.5, 2.25, 's1', 4, -19.0)]; memo = {}
for at, n, k, a, lv in PCS:
    if k not in memo: memo[k] = dec(glob.glob(f'{D}/../../assets/band/{k}.*.mp3')[0])
    x = memo[k][int((.35 + a * BAR) * SR):int((.35 + (a + n) * BAR) * SR)].copy(); x *= db(lv) / np.sqrt((x ** 2).mean()); f = int(.02 * SR); x[:f] *= np.linspace(0, 1, f)[:, None]; e = int((.03 if at in (.25, 16) else .5 if at == 8.5 else .06) * SR); x[-e:] *= (np.linspace(1, 0, e) ** 1.4)[:, None]; i = int(at * BAR * SR); x = x[:N - i]; mu[i:i + len(x)] += x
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
SA = json.load(open(D + '/lines.json'))
# the lamps of the edge strike from the middle to the sides; the curtain; two latches
def foot(t0, k=0.):
    for j in range(13): a = t0 + .055 * abs(j - 6); put(tick(100 + j, 1500 + 90 * j), a, -21 + k, (j - 6) * .13); put(buzz(.05, j), a, -30 + k, (j - 6) * .13); put(buzz(.18, 40 + j), a + .22, -34 + k, (j - 6) * .13)
foot(.30); put(tick(1, 900), .12, -12); put(thud(9, 120, .2), .12, -18); put(buzz(.5, 9) * np.linspace(1, 0, int(.5 * SR)), .13, -28)          # and the spot, first of all
put(velvet(g(3) - g(1), 11), g(1) + .1, -21); put(ring([(2100, 1, 9), (3300, .6, 12)], .6, 9, .3) , g(1) + .12, -30)
for j in range(16): put(tick(140 + j, 2600 + 80 * (j % 5)), g(1) + .14 + .085 * j, -33, -.5 + j / 15)
for a, k, p in ((g(4), 0, -.15), (g(4.5), 0, .15)): put(latch(12), a, -9 + k, p); put(thud(3, 130, .2), a, -18, p)
opens(g(5) + .08, 3, .95)
# two minutes later: they clap, a glove shuts it, and it goes
for j in range(4): puts(clap(20 + j), g(11) + j * B / 2 * .5 + .02, -19) if j < 3 else None
put(velvet(.5, 13), g(11.4), -29, .4); slam(g(12), 1); put(np.sin(2 * np.pi * 36.7 * np.arange(int(1.7 * SR)) / SR) * np.exp(-np.arange(int(1.7 * SR)) / SR * 1.6), g(12), -14)
put(creak(.35, 14), g(12.75) - .05, -22); put(ring([(900, 1, 14), (2150, .5, 20)], .4, 15, .4), g(12.75), -26)
for j, a in enumerate((g(12.9), g(13.25), g(13.6))): put(heel(30 + j), a, -17 - 3 * j, .25 + .28 * j)
for j in range(13): put(tick(160 + j, 1300), g(12.5) + .03 * j, -30, (j - 6) * .13)
# her box: the curtain again, far away
put(bq(velvet(1.0, 16), 'lowpass', 1200), g(14) + .1, -27, .3); opens(g(15.5), -5)
# the name changes, the bulbs run round it; three lids
for j in range(6): a = g(18) + j * B / 2; put(tick(180 + j, 1100), a, -15); put(buzz(.07, 60 + j), a, -24); put(tick(190 + j, 2400), a + .04, -20)
n = int((g(21) - g(18)) * SR); put(buzz((g(21) - g(18)), 70) * .4, g(18), -38)
for j in range(3): a = g(21 + j); put(latch(200 + j), a - .01, -10, (j - 1) * .3); put(hiss(.22, 500, 6000, [(0, 0), (.5, 1), (1, 0)], 71 + j), a - .02, -18); put(thud(72 + j, 84, .3), a + .02, -11); put(shimmer(.7, 73 + j), a + .05, -17)
# from hand to hand
for j in range(3): a = g(26 + j) + .84 * B; put(velvet(.22, 80 + j), a - .14, -24, .3); put(creak(.16, 83 + j), a, -23); put(ring([(700, 1, 30), (1900, .5, 40)], .2, 86 + j, .5), a + .02, -23)
for j in range(6): put(heel(90 + j), g(26) + (j + .1) * B / 2, -18, .15 * (-1) ** j)
for j in range(5): put(hiss(.30, 200, 1500, [(0, 0), (.5, 1), (1, 0)], 100 + j), g(26) + .1 + .65 * j, -29, .5 * (-1) ** j)
# they all turn, at once
T1 = SA['aud']['shift'] + SA['aud']['w'][4]
for j in range(9): put(velvet(.30, 110 + j), T1 + .02 * j, -25, (j - 4) * .2)
put(thud(120, 70, .5), T1 + .30, -12); put(np.sin(2 * np.pi * 55 * np.arange(int(2 * SR)) / SR) * np.exp(-np.arange(int(2 * SR)) / SR * 1.3), T1 + .30, -20)
# one coin each
for j in range(7): a = g(34) + (j + .55) * B / 2; put(coin(130 + j, .5), a, -14 - .5 * j * 0, -.6 + j * .2); put(coin(140 + j, .25), a + .09, -23, -.6 + j * .2); put(tick(150 + j, 900), a, -22, -.6 + j * .2)
# the name, and its copy
for a, p in ((g(38) + .12, -.45), (g(39.5), .45)):
    for d, k in ((0, 0), (.13, -3), (.17, 0)): put(tick(160, 1500), a + d, -15 + k, p); put(buzz(.05 if k else .4, 161), a + d, -23 + k, p)
# the seat: a coin falls on it, and a glove takes it
put(coin(170, .5), g(44) + .55, -13); put(thud(171, 150, .12), g(44) + .55, -20)
for a, k in ((.70, -20), (.80, -25)): put(coin(172, .3), g(44) + a, k)
put(velvet(.7, 173), g(46.5) - .72, -25, .35); put(coin(174, .35), g(46.5) + .06, -19, .1); put(velvet(.8, 175), g(46.5) + .15, -25, .4)
# no sale
slam(g(51) + .12, 3); put(np.sin(2 * np.pi * 36.7 * np.arange(int(2.4 * SR)) / SR) * np.exp(-np.arange(int(2.4 * SR)) / SR * 1.2), g(51) + .12, -13)
# it goes away
for j in range(6): put(heel(180 + j), g(54) + (j + .05) * B / 2, -17 - 2.4 * j, .1 * (-1) ** j)
for j in range(3): put(creak(.16, 190 + j), g(54) + (j * 2 + 1) * B / 2, -28 - 2 * j)
# the folder, the stamp
put(hiss(.5, 300, 3800, [(0, 0), (.7, .8), (.92, 1), (1, .2)], 7), g(60) + .04, -22); put(thud(6, 105, .25), g(60) + .50, -13); put(hiss(.09, 700, 6000, [(0, 1), (1, 0)], 8), g(60) + .50, -15)
put(thud(7, 58, .6), g(62), -4); put(ring([(240, 1, 30), (520, .6, 42), (1130, .3, 70)], .3, 9, .8, 200), g(62), -10); put(coin(17, .4), g(62) + .05, -26, .5); put(coin(18, .4), g(62) + .17, -31, .5); put(hiss(.18, 500, 3000, [(0, 0), (.4, 1), (1, 0)], 9), g(62) + .28, -27)
# one eye shuts: the harp of the films. Then the lamp goes out
w_ = dec(glob.glob(f'{D}/../../assets/noir/wink.*.mp3')[0]); puts(w_ / np.abs(w_).max(), 52.02 - .02, -9); put(tick(3, 1300), g(67) + .30, -14); put(thud(8, 110, .15), g(67) + .30, -20)
# in the dark, two latches; it opens again, and they clap again
for a, p in ((g(69), -.15), (g(69.5), .15)): put(latch(12), a, -7, p); put(thud(3, 130, .2), a, -16, p)
opens(g(70), 3); foot(g(70) + .25, -2)
for j in range(8): a = g(71) + .02 + j * B / 2; puts(clap(230 + j, 30), a, -20 + (j == 0) * -3) if a < g(73) - .05 else None
# the sign, and the rain
for a, d in ((0, .04), (.13, .06), (.28, .5), (B, .05), (B + .16, .4)): put(buzz(d, 41), g(73) + .32 + a, -24); put(tick(8, 1800), g(73) + .32 + a, -20)
n = N - int(g(73) * SR); r1 = bq(np.random.default_rng(75).standard_normal((n, 2)), 'band', [500, 7000]) * .030; r1[:int(.5 * SR)] *= np.linspace(0, 1, int(.5 * SR))[:, None]; air[-n:] += r1; put(buzz(LEN - g(73) - 1.0, 44) * .5, g(73) + 1.0, -41, 0, air)
air += bq(np.random.default_rng(76).standard_normal((N, 2)), 'band', [70, 900]) * .0022
fx = np.tanh(fx * 1.6) / 1.25; fx = fx + .20 * wet(fx, Rm) + .10 * wet(fx, Hl)
# ---- the voices
def deess(x, r=.36): h = sosfiltfilt(butter(2, [5500, 14000], 'band', fs=SR, output='sos'), x); q = lambda y, n: np.sqrt(np.convolve(y ** 2, np.ones(n) / n, 'same')); e = q(h, 192); v = q(x - h, 960); L = r * np.sqrt((v[v > v.max() * .15] ** 2).mean()); k = sosfiltfilt(butter(1, 90, fs=SR, output='sos'), np.minimum(1, L / np.maximum(e, 1e-9))); return x - h * (1 - np.clip(k, 0, 1))
vo, duck, spans = np.zeros(N), np.zeros(N), {}
for k, l in SA.items():
    p = f'{D}/vo/{l["h"]}.mp3'; x = dec(p if os.path.exists(p) else f'{D}/../../assets/vo/en/{l["h"]}.bt1.mp3', 1)[:, 0]; a, b = l['use']; b += .10; a = max(0, a - .03); x = x[int(a * SR):int(b * SR)].copy(); f = int(.012 * SR); x[:f] *= np.linspace(0, 1, f); x[-4 * f:] *= np.linspace(1, 0, 4 * f)
    x = bq(x, 'highpass', 85); x += .22 * bq(x, 'highpass', 3000) + .16 * bq(bq(x, 'lowpass', 260), 'highpass', 110); e = np.sqrt(np.convolve(x ** 2, np.ones(960) / 960, 'same')) + 1e-6; x *= (np.maximum(e, .012) / .08) ** -.38; x = deess(x); x *= db(-15.0) / np.sqrt((x[e > e.max() * .15] ** 2).mean()); i = int((l['shift'] + a) * SR); vo[i:i + len(x)] += x; duck[max(0, i - 4800):i + len(x)] = 1; spans[k] = (i / SR, (i + len(x)) / SR)
if 'fx' in sys.argv: sf.write(W + '/fx.wav', fx * .5, SR); print('fx.wav'); sys.exit()
rms = lambda x, a, b: 20 * np.log10(np.sqrt((x[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-9)
d_ = np.clip(sosfiltfilt(butter(1, 3.2, fs=SR, output='sos'), duck), 0, 1.15)[:, None]; mu = mu + .10 * wet(mu, Hl); mu *= db(-6.0 * d_); fx *= db(-3.5 * d_); vs = np.stack([vo, vo], 1); vs += .10 * wet(vs, Rm);
x = mu + vs + fx + air; x *= np.interp(T, [0, .02, LEN - .60, LEN - .03, LEN], [0, 1, 1, 0, 0])[:, None]; x = bq(x, 'highpass', 28); x *= .7 / np.abs(x).max(); pre, out = W + '/pre.wav', W + '/mix.wav'; sf.write(pre, x, SR, subtype='FLOAT')
def meas(p): o = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1]), float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', o)[-1])
G = -14 - meas(pre)[0]
for _ in range(5):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', f'volume={G:.2f}dB,acompressor=threshold=0.35:ratio=2:attack=12:release=160:makeup=1,aresample=192000,alimiter=limit=0.82:attack=4:release=90:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', out], check=True); I, P = meas(out)
    if abs(I + 14) < .15: break
    G += -14 - I
print(f'{I:.2f} LUFS, peak {P:.2f} dB, gain {G:.1f}'); print('voice / music / noises:', {k: (round(rms(vs, *s)), round(rms(mu, *s)), round(rms(fx, *s))) for k, s in spans.items()}); print('sec music/fx', ' '.join(f'{s}:{rms(mu, s, s + 1):.0f}/{rms(fx + air, s, s + 1):.0f}' for s in range(int(LEN))))

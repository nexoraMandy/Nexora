"""The sound of THE LAST SHOW: the waltz of music.py, the recorded lines of Mandy (lines.json), the tin voices of the robots (tinvoice.py), the harp of her wink (assets/noir) and the noises, all of them made here:
tin, rope, coin, velvet, a bulb, a ticket. Nothing is louder than a voice, and between 36 and 38 seconds there is almost nothing at all.
    NXV_WORK=… python3 mix.py → $NXV_WORK/mix.wav (−14 LUFS, true peak ≤ −1 dB) · python3 mix.py fx → the noises alone, to listen to them"""
import glob, json, os, re, subprocess, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve
D = os.path.dirname(os.path.abspath(__file__)); W = os.environ['NXV_WORK']; SR = 48000; B = 2 / 3; LEN = 75.4; N = int(LEN * SR); T = np.arange(N) / SR; db = lambda x: 10 ** (x / 20); b_ = lambda n, q=0: n * 2 + q * B
bq = lambda x, k, f, o=2: sosfilt(butter(o, f, k, fs=SR, output='sos'), x, axis=0); R = np.random.default_rng(10)
def dec(p, ch=2): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).astype(np.float64).reshape(-1, ch)
def room(sec, damp, seed):
    n = int(sec * SR); r = np.random.default_rng(seed); t = np.arange(n) / SR; o = r.standard_normal((n, 2)) * np.exp(-6.9 * t / sec)[:, None]; o = bq(bq(o, 'highpass', 190), 'lowpass', damp); return o / np.sqrt((o ** 2).sum(0))
wet = lambda x, ir: np.stack([fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in (0, 1)], 1); Rm, Hl = room(.8, 4300, 5), room(2.1, 3600, 9)
# ---- the music
mu = np.zeros((N, 2)); x = sf.read(W + '/music.wav')[0]; mu[:min(N, len(x))] = x[:N] * db(-2.5)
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
def ratchet(t0, n, d, g): [put(tick(300 + i, 1700 + 160 * (i % 3)), t0 + d * i + .012 * np.sin(i * 1.7), g + (i % 5 == 0) * 2, -.1) for i in range(n)]
SA, RO = json.load(open(D + '/lines.json')), json.load(open(D + '/robots.json'))
# one bulb; somebody winds the box
put(tick(1, 900), .30, -13); put(thud(9, 120, .2), .30, -20); put(buzz(.05, 1), .30, -24); put(buzz(.05, 2), .44, -26); put(buzz(.6, 3) * np.linspace(1, .1, int(.6 * SR)), .52, -31)
for i, a in enumerate((.88, 1.22, 1.56)): ratchet(a, 6, .038, -20)
put(tick(9, 700), 1.94, -21); put(buzz(5.4, 4) * .4, .6, -46, .1, air)
# the finger under the chin; the neck comes up; two lamps
put(velvet(.6, 20), 12.0, -27, .4); put(tin_(21, 1.6), 12.56, -18, .1); put(creak(.80, 22), 12.55, -18); put(servo(.75, 210, 420, 23), 12.58, -36)
for a, k in ((13.34, -13), (13.47, -20), (13.51, -17)): put(tick(24, 1300), a, k); put(buzz(.05, 25), a, k - 10)
put(buzz(.5, 26) * np.linspace(1, 0, int(.5 * SR)), 13.6, -32); put(tick(27, 2100), 13.62, -26); put(tick(28, 1900), 19.62, -26); put(velvet(.6, 29), 13.8, -29, .5); put(servo(.3, 240, 300, 30), 18.9, -38)
# the show: every foot on the beat; a board falls, and is caught by its ropes
puts(crowd(31, 14, .010, lambda s: thud(s, 70, .3)), 20.0, -9); put(thud(32, 52, .7), 20.0, -9); put(buzz(.25, 33), 20.0, -26)
for i in range(9): a = 20 + i * B; puts(crowd(40 + i, 16, .012, lambda s: tin_(s, 1.4)), a, -15 + (i % 3 == 0) * 3); put(thud(60 + i, 78, .25), a, -13 + (i % 3 == 0) * 2)
for i in range(9): a = 21 + 1 / 3 + i * 2 / 9; p = (i % 3 - 1) * .45; put(hiss(.16, 400, 5200, [(0, 0), (.8, 1), (1, .3)], 70 + i), a, -29, p); put(ring([(310, 1, 22), (720, .6, 34), (1500, .4, 60)], .3, 80 + i, .8, 260), a + .16, -12, p); put(creak(.14, 90 + i), a + .20, -31, p)
# a full house: tin hands, all of them exactly together, until somebody asks
for i in range(6): puts(crowd(100 + i, 60, .010 if i < 5 else .06, lambda s: tin_(s, .9)), 30 + i * B, -6.0 - (i == 5) * 5)
for i in range(9): puts(tin_(120 + i, .9)[:, None] * [1, 1], 33.42 + .09 * i + .03 * (i % 3), -17 - 1.6 * i)
for i, a in enumerate((34.0, 34.36, 34.85, 35.5)): put(creak(.32, 130 + i), a + .06, -20 - i, (-.5, .4, -.2, .3)[i]); puts(crowd(140 + i, 10, .05, lambda s: tin_(s, 1.8)), a + .30, -22 - i)
put(tick(150, 700), 36.0, -14); put(thud(151, 95, .3), 36.0, -15)
# a lamp finds the seat
a = RO['one']['shift'] + .1; put(tick(152, 820), a, -11); put(thud(153, 105, .35), a, -14); put(buzz(.5, 154) * np.linspace(1, 0, int(.5 * SR)), a + .02, -30)
# paper
def paper(d, s): return hiss(d, 1800, 11000, [(0, 0), (.1, 1), (.25, .3), (.5, .8), (1, 0)], s)
put(velvet(.5, 160), 40.02, -28, -.4); put(paper(.10, 161), 40.54, -22, -.15); put(tick(162, 3100), 40.56, -25, -.15); put(paper(.34, 163), 40.75, -29); put(servo(.35, 200, 260, 164), 41.72, -38); puts(crowd(165, 12, .05, lambda s: tin_(s, 1.8)), 41.95, -31)
# the strings go tight, the money goes up, and everything falls
r_ = np.random.default_rng(170); put(creak(2.7, 170), 44.1, -22); put(np.sin(2 * np.pi * np.cumsum(np.linspace(34, 58, int(2.95 * SR))) / SR) * np.linspace(.05, 1, int(2.95 * SR)) ** 1.5, 44.05, -20)
for i in range(64): a = 44.12 + 2.8 * (i / 64) ** .8; put(coin(171 + i, .35), a, -20 + 5 * i / 64 + r_.uniform(-3, 2), r_.uniform(-.8, .8))
put(thud(240, 46, 1.0), 47.0, -3); put(thud(241, 88, .4), 47.0, -8); put(np.sin(2 * np.pi * 34 * np.arange(int(2 * SR)) / SR) * np.exp(-np.arange(int(2 * SR)) / SR * 1.5), 47.0, -13); put(hiss(.12, 300, 6000, [(0, 1), (1, 0)], 242), 47.0, -15)
for i in range(80): a = 47 + .04 + .055 * (i // 10) + .10 * hs(i + 11) + .035 * abs(i % 10 - 4.5) + .42; k = i // 10; put(tin_(250 + i, 1.0 + hs(i) * .9), a, -11 - 1.1 * k + r_.uniform(-3, 2), (i % 10 - 4.5) / 6); put(thud(330 + i, 95, .2), a, -17 - 1.2 * k, (i % 10 - 4.5) / 6); i % 3 or put(tin_(420 + i, .8), a + .19, -28 - k, (i % 10 - 4.5) / 6)
for i, a in enumerate((48.72, 48.95, 49.35)): put(creak(.20, 430 + i), a, -31 - i, (.4, -.5, .1)[i])
put(thud(434, 50, .8), 48.98, -12)
# three tills
for i, p in enumerate((-.4, 0, .4)): a = 50.0 + .09 * i; put(bell(440 + i), a, -20, p); put(ring([(420, 1, 24), (1130, .7, 34), (2500, .4, 50)], .3, 443 + i, .9, 260), a + .03, -16, p)
# wood on a rail, and rope
for i, a in enumerate((54.25, 55.1, 56.2)): put(ring([(260, 1, 40), (610, .6, 60), (1240, .3, 90)], .2, 450 + i, .7, 300), a, -24 - 2 * i, (-.35, .35, -.3)[i]); put(creak(.45, 460 + i), a + .12, -31, (-.35, .35, -.3)[i])
# the folder, the stamp
put(hiss(.5, 300, 3800, [(0, 0), (.7, .8), (.92, 1), (1, .2)], 7), 60.04, -22); put(thud(6, 105, .25), 60.50, -13); put(hiss(.09, 700, 6000, [(0, 1), (1, 0)], 8), 60.50, -15); put(thud(7, 58, .6), 62.0, -4); put(ring([(240, 1, 30), (520, .6, 42), (1130, .3, 70)], .3, 9, .8, 200), 62.0, -10); put(hiss(.18, 500, 3000, [(0, 0), (.4, 1), (1, 0)], 9), 62.28, -27)
# one eye shuts: the harp of the films. Then she puts the lamp out
w_ = dec(glob.glob(f'{D}/../../assets/noir/wink.*.mp3')[0]); puts(w_ / np.abs(w_).max(), 66.02 - .02, -9); put(tick(3, 1300), 67.31, -11); put(thud(8, 110, .15), 67.31, -17)
# in the dark, two eyes
for a, k in ((68.10, -17), (68.23, -24), (68.27, -21)): put(tick(24, 1300), a, k); put(buzz(.05, 25), a, k - 9)
put(tick(480, 1100), 69.90, -17)
# the sign, and the rain
for a, d in ((0, .04), (.13, .06), (.28, .5), (B, .05), (B + .16, .4)): put(buzz(d, 41), 70.10 + a, -25); put(tick(8, 1800), 70.10 + a, -21)
n = N - int(70 * SR); r1 = bq(np.random.default_rng(75).standard_normal((n, 2)), 'band', [500, 7000]) * .026; r1[:int(.4 * SR)] *= np.linspace(0, 1, int(.4 * SR))[:, None]; air[-n:] += r1; put(buzz(LEN - 71.0, 44) * .5, 71.0, -42, 0, air)
air += bq(np.random.default_rng(76).standard_normal((N, 2)), 'band', [70, 900]) * .0022
fx = np.tanh(fx * 1.6) / 1.25; fx = fx + .20 * wet(fx, Rm) + .10 * wet(fx, Hl)
# ---- the voices
def deess(x, r=.36): h = sosfiltfilt(butter(2, [5500, 14000], 'band', fs=SR, output='sos'), x); q = lambda y, n: np.sqrt(np.convolve(y ** 2, np.ones(n) / n, 'same')); e = q(h, 192); v = q(x - h, 960); L = r * np.sqrt((v[v > v.max() * .15] ** 2).mean()); k = sosfiltfilt(butter(1, 90, fs=SR, output='sos'), np.minimum(1, L / np.maximum(e, 1e-9))); return x - h * (1 - np.clip(k, 0, 1))
vo, duck, spans, ro = np.zeros(N), np.zeros(N), {}, np.zeros((N, 2))
for k, l in SA.items():
    p = f'{D}/vo/{l["h"]}.mp3'; x = dec(p if os.path.exists(p) else f'{D}/../../assets/vo/en/{l["h"]}.bt1.mp3', 1)[:, 0]; a, b = l['use']; b += .10; a = max(0, a - .03); x = x[int(a * SR):int(b * SR)].copy(); f = int(.012 * SR); x[:f] *= np.linspace(0, 1, f); x[-4 * f:] *= np.linspace(1, 0, 4 * f)
    x = bq(x, 'highpass', 85); x += .22 * bq(x, 'highpass', 3000) + .16 * bq(bq(x, 'lowpass', 260), 'highpass', 110); e = np.sqrt(np.convolve(x ** 2, np.ones(960) / 960, 'same')) + 1e-6; x *= (np.maximum(e, .012) / .08) ** -.38; x = deess(x); x *= db(-15.0) / np.sqrt((x[e > e.max() * .15] ** 2).mean()); i = int((l['shift'] + a) * SR); vo[i:i + len(x)] += x; duck[max(0, i - 4800):i + len(x)] = 1; spans[k] = (i / SR, (i + len(x)) / SR)
for k, l in RO.items():                                                                 # the tin voices, in the room where they stand
    x, _ = sf.read(f'{W}/tin/{k}.wav'); m = np.sqrt((x[np.abs(x).max(1) > .03] ** 2).mean()); x = x * db(-16.5 ) / m; i = int(l['shift'] * SR); x = x[:N - i]; ro[i:i + len(x)] += x; duck[max(0, i - 4800):i + len(x)] = 1; spans['r:' + k] = (l['shift'] + .1, l['shift'] + l['d'] - .1)
if 'fx' in sys.argv: sf.write(W + '/fx.wav', fx * .5, SR); print('fx.wav'); sys.exit()
rms = lambda x, a, b: 20 * np.log10(np.sqrt((x[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-9)
d_ = np.clip(sosfiltfilt(butter(1, 3.2, fs=SR, output='sos'), duck), 0, 1.15)[:, None]; mu = mu + .10 * wet(mu, Hl); mu *= db(-6.0 * d_); fx *= db(-3.5 * d_); vs = np.stack([vo, vo], 1); vs += .10 * wet(vs, Rm);
ro += .22 * wet(ro, Hl); vs += ro; x = mu + vs + fx + air; x *= np.interp(T, [0, .02, LEN - .60, LEN - .03, LEN], [0, 1, 1, 0, 0])[:, None]; x = bq(x, 'highpass', 28); x *= .7 / np.abs(x).max(); pre, out = W + '/pre.wav', W + '/mix.wav'; sf.write(pre, x, SR, subtype='FLOAT')
def meas(p): o = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1]), float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', o)[-1])
G = -14 - meas(pre)[0]
for _ in range(5):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', f'volume={G:.2f}dB,acompressor=threshold=0.35:ratio=2:attack=12:release=160:makeup=1,aresample=192000,alimiter=limit=0.82:attack=4:release=90:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', out], check=True); I, P = meas(out)
    if abs(I + 14) < .15: break
    G += -14 - I
print(f'{I:.2f} LUFS, peak {P:.2f} dB, gain {G:.1f}'); print('voice / music / noises:', {k: (round(rms(vs, *s)), round(rms(mu, *s)), round(rms(fx, *s))) for k, s in spans.items()}); print('sec music/fx', ' '.join(f'{s}:{rms(mu, s, s + 1):.0f}/{rms(fx + air, s, s + 1):.0f}' for s in range(int(LEN))))

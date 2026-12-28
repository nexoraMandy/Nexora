"""The sound of THE FASTEST HAND: the band of the page (assets/band, 76 to the minute, the first beat .35 s into each file), the recorded lines of Mandy (lines.json), the dealer (brassvoice.py) and the noises, all of
them made here: brass, coin, bell, paper, rubber, glass. Nothing is louder than a voice.
    NXV_WORK=… python3 mix.py → $NXV_WORK/mix.wav (−14 LUFS, true peak ≤ −1 dB) · python3 mix.py fx → the noises alone, to listen to them"""
import glob, json, os, re, subprocess, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve
D = os.path.dirname(os.path.abspath(__file__)); W = os.environ['NXV_WORK']; SR = 48000; B = 60 / 76; BAR = 4 * B; LEN = round(81 * B * 30) / 30; N = int(LEN * SR); T = np.arange(N) / SR; db = lambda x: 10 ** (x / 20); g = lambda n: round(n * B * 30) / 30
bq = lambda x, k, f, o=2: sosfilt(butter(o, f, k, fs=SR, output='sos'), x, axis=0); R = np.random.default_rng(10)
def dec(p, ch=2): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).astype(np.float64).reshape(-1, ch)
def room(sec, damp, seed):
    n = int(sec * SR); r = np.random.default_rng(seed); t = np.arange(n) / SR; o = r.standard_normal((n, 2)) * np.exp(-6.9 * t / sec)[:, None]; o = bq(bq(o, 'highpass', 190), 'lowpass', damp); return o / np.sqrt((o ** 2).sum(0))
wet = lambda x, ir: np.stack([fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in (0, 1)], 1); Rm, Hl = room(.8, 4300, 5), room(2.1, 3600, 9)
# ---- the music, bar by bar: (bar of the film, bars, piece, from its bar)
mu = np.zeros((N, 2)); # (bar of the film, bars, piece, from its bar, how loud)
PCS = [(0, 1.5, 'i1', 0, -19), (3, 8, 'i2', 0, -20.5), (11, 3, 'a1', 0, -19.5), (14, 3.55, 'k1', 0, -20.5), (18.75, 1.5, 'a1', 6.75, -18.5)]; memo = {}
for at, n, k, a, lv in PCS:
    if k not in memo: memo[k] = dec(glob.glob(f'{D}/../../assets/band/{k}.*.mp3')[0])
    x = memo[k][int((.35 + a * BAR) * SR):int((.35 + (a + n) * BAR) * SR)].copy(); x *= db(lv) / np.sqrt((x ** 2).mean()); f = int(.02 * SR); x[:f] *= np.linspace(0, 1, f)[:, None]; e = int((.5 if k == 'i1' else .9 if k == 'k1' else .06) * SR); x[-e:] *= (np.linspace(1, 0, e) ** 1.4)[:, None]; i = int(at * BAR * SR); x = x[:N - i]; mu[i:i + len(x)] += x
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
# the lamp
for a, d, k in ((.39, .055, -20), (.52, .04, -22), (.61, .5, -26)): put(tick(1, 1500), a, k + 2); put(buzz(d, 3), a, k - 6)
# the bell, the coin, a second and a half
BELL = 4.816; SLAM = BELL + 1.5
for q, k in ((BELL, 0), (g(71), -1)):
    put(tick(4, 900), q - .02, -16); put(bell(2), q, -9 + k, .25); put(coin(3), q + .03, -20 + k, -.15)
    for j, (a, v) in enumerate(((.41, -15), (.60, -19), (.70, -23))): put(coin(5 + j, .5), q + a, v + k, -.15)
    e = SLAM if q == BELL else g(75) - .3; a = q + .74; j = 0
    while a < e - .02: put(coin(20 + j, .12), a, -27 + 5 * min(1, (a - q) / 1.5) + k, -.15); a += .062 - .012 * min(1, (a - q) / 1.5) + .004 * np.sin(j); j += 1
for j in range(int((SLAM - g(5)) / (B / 4)) + 1): put(tick(60 + j % 2, 1900 if j % 2 else 2500), g(5) + j * B / 4, -27 + 5 * j / 12, .1 if j % 2 else -.1)
put(servo(.30, 180, 520, 7), SLAM - .27, -17)
put(thud(1, 48, .9), SLAM, -5); put(thud(2, 74), SLAM + .02, -9)
for j in range(11): put(brass(30 + j), SLAM + (0 if j == 0 else .02 + .10 * hs(j)), -12 - 4 * hs(j + 3), (j - 5) * .15)
put(coin(9, .4), SLAM + .004, -12); put(np.sin(2 * np.pi * 36.7 * np.arange(int(3.1 * SR)) / SR) * np.exp(-np.arange(int(3.1 * SR)) / SR * .9), SLAM, -15); put(np.sin(2 * np.pi * 73.6 * np.arange(int(3.1 * SR)) / SR) * np.exp(-np.arange(int(3.1 * SR)) / SR * 1.1), SLAM, -21); put(servo(.9, 420, 170, 8), SLAM + .48, -25)
for j in range(9): put(tick(80 + j, 1300), SLAM + .55 + .09 * j, -27, .3 - .07 * j)
# the cabinet lights up, bulb by bulb
put(thud(3, 90, .3), g(12), -17)
for j in range(19): put(tick(100 + j, 2300 + 60 * j), g(12) + .05 + .035 * j, -25, -.5 + j / 18)
put(buzz(.5, 9) * np.linspace(1, 0, int(.5 * SR)), g(12) + .02, -31)
for a, k in ((g(22) - .02, 0), (g(18), 0)): pass
RO, SA = json.load(open(D + '/robot.json')), json.load(open(D + '/lines.json')); RT = {'mine': g(9.4), 'count': g(18) + .22, 'zero': g(26), 'read': g(30) + .30, 'too': g(37) + .42, 'name': g(58) + .62, 'next': g(72.2)}
# the count: the wheels of the counter
for j in range(34): u = j / 33; put(tick(140 + j % 3, 1700 + 300 * (j % 2)), RT['count'] + .1 + 2.1 * (.5 - .5 * np.cos(np.pi * u)), -26, -.4)
put(ring([(1580, 1, 3.2), (3190, .4, 5), (4760, .2, 9)], 1.4, 5, .2), RT['count'] + 2.24, -22, -.4)
# twenty-four hands turn round, empty; he blinks
for j in range(24): put(brass(200 + j, .7), g(25) + .16 + .30 * hs(j + 11), -25 - 5 * hs(j), (j % 12 - 5.5) * .14); put(tick(230 + j, 1200), g(25) + .05 + .25 * hs(j + 5), -30, (j % 12 - 5.5) * .14)
put(servo(.5, 260, 420, 12), g(25), -29)
for a in (g(25) + .93, g(25) + 1.16): put(tick(4, 1700), a, -20)
# I buy: the eyes snap open, all the hands come down
tb = RT['read'] + RO['read']['w'][4]; put(tick(6, 2100), tb, -17); put(servo(.16, 200, 480, 13), tb + .04, -22); put(thud(4, 55, .7), tb + .22, -7)
for j in range(16): put(brass(260 + j), tb + .215 + .02 * hs(j), -16 - 4 * hs(j + 1), (j - 7.5) * .11)
# her coin slides over the lacquer
put(hiss(.72, 900, 5200, [(0, 0), (.15, .7), (.6, 1), (1, 0)], 5), g(34) + .55, -28); put(coin(14, .3), g(34) + 1.26, -24)
put(servo(.65, 170, 330, 15), g(37) + .13, -27); put(tick(7, 1400), g(37) + .78, -24)
put(ring([(3900, 1, 12), (6120, .6, 18)], .4, 8, .2), g(42) + .55, -28)
# the tape
e = np.linspace(0, 1, 46)
for j, u in enumerate(e): put(tick(300 + j % 4, 1500 + 200 * (j % 3)), g(45) + 2.2 * u ** 1.9, -23 - 6 * u, .1 * (-1) ** j)
put(hiss(2.2, 1400, 7000, [(0, 1), (.4, .5), (1, 0)], 6), g(45), -31)
for a, k in ((g(45) + .30, -13), (g(46) + .40, -16)): put(thud(5, 80, .3), a, k); put(tick(9, 700), a, k - 6)
# it never gets tired
for i in range(24):
    ph = hs(i * 3 + 1) * 3
    for m in range(12):
        a = ((m * 3 - ph) * B / 2); a += np.ceil((g(48) - a) / (1.5 * B)) * 1.5 * B if a < g(48) else 0; a += .2 * B / 2
        if g(48) <= a < g(52) - .05 and m < 3: put(brass(400 + i * 3 + m, .8), a, -21 - 5 * hs(i + m), (i % 12 - 5.5) * .13); put(coin(500 + i + m, .2), a + 1.35 * B, -31, (i % 12 - 5.5) * .13)
# he does not have that name: the light fails
for j in range(19): put(ring([(4200 + 300 * hs(j), 1, 60), (900, .4, 90)], .1, 40 + j, .8, 500), g(58) + .92 + 1.6 * hs(j + 5), -26, -.6 + j / 15)
for a, d in ((.12, .08), (.27, .06), (.41, .10)): put(buzz(d, 21), g(58) + a, -27)
n = int(1.2 * SR); u = np.linspace(0, 1, n); put(np.sin(2 * np.pi * np.cumsum(620 * (1 - u) ** 2 + 60) / SR) * (1 - u) ** 1.2, g(58) + 1.72, -29)
# the folder, the stamp
put(hiss(.5, 300, 3800, [(0, 0), (.7, .8), (.92, 1), (1, .2)], 7), g(62) + .04, -22); put(thud(6, 105, .25), g(62) + .50, -13); put(hiss(.09, 700, 6000, [(0, 1), (1, 0)], 8), g(62) + .50, -15)
put(thud(7, 58, .6), g(64), -4); put(ring([(240, 1, 30), (520, .6, 42), (1130, .3, 70)], .3, 9, .8, 200), g(64), -10); put(coin(17, .4), g(64) + .05, -26, .5); put(coin(18, .4), g(64) + .17, -31, .5); put(hiss(.18, 500, 3000, [(0, 0), (.4, 1), (1, 0)], 9), g(64) + .28, -27)
# two fingers on the felt; the lamp goes out
put(hiss(.35, 400, 2600, [(0, 0), (.3, 1), (1, 0)], 10), g(66) + 1.42, -32); put(tick(3, 1300), g(69) + .30, -14); put(thud(8, 110, .15), g(69) + .30, -20)
# two eyes in the dark
put(tick(6, 2100), g(71) + .55, -16); n = int(.35 * SR); put(buzz(.35, 30) * np.linspace(1, .1, n), g(71) + .56, -26); put(servo(.5, 150, 380, 31), g(71) + .9, -27); put(thud(9, 44, 1.4), g(73) + .12, -9)
# the sign, and the rain
for a, d in ((0, .04), (.13, .06), (.28, .5), (B, .05), (B + .16, .4)): put(buzz(d, 41), g(75) + .32 + a, -24); put(tick(8, 1800), g(75) + .32 + a, -20)
n = N - int(g(75) * SR); r1 = bq(np.random.default_rng(77).standard_normal((n, 2)), 'band', [500, 7000]) * .030; r1[:int(.5 * SR)] *= np.linspace(0, 1, int(.5 * SR))[:, None]; air[-n:] += r1; put(buzz(LEN - g(75) - 1.0, 44) * .5, g(75) + 1.0, -41, 0, air)
air += bq(np.random.default_rng(78).standard_normal((N, 2)), 'band', [70, 900]) * .0022
fx = np.tanh(fx * 1.6) / 1.25; fx = fx + .20 * wet(fx, Rm) + .10 * wet(fx, Hl)
# ---- the voices
def deess(x, r=.36): h = sosfiltfilt(butter(2, [5500, 14000], 'band', fs=SR, output='sos'), x); q = lambda y, n: np.sqrt(np.convolve(y ** 2, np.ones(n) / n, 'same')); e = q(h, 192); v = q(x - h, 960); L = r * np.sqrt((v[v > v.max() * .15] ** 2).mean()); k = sosfiltfilt(butter(1, 90, fs=SR, output='sos'), np.minimum(1, L / np.maximum(e, 1e-9))); return x - h * (1 - np.clip(k, 0, 1))
vo, rb, duck, spans = np.zeros(N), np.zeros((N, 2)), np.zeros(N), {}
for k, l in SA.items():
    if k == 'run': continue
    p = f'{D}/vo/{l["h"]}.mp3'; x = dec(p if os.path.exists(p) else f'{D}/../../assets/vo/en/{l["h"]}.bt1.mp3', 1)[:, 0]; a, b = l['use']; b += .10; a = max(0, a - .03); x = x[int(a * SR):int(b * SR)].copy(); f = int(.012 * SR); x[:f] *= np.linspace(0, 1, f); x[-4 * f:] *= np.linspace(1, 0, 4 * f)
    x = bq(x, 'highpass', 85); x += .22 * bq(x, 'highpass', 3000) + .16 * bq(bq(x, 'lowpass', 260), 'highpass', 110); e = np.sqrt(np.convolve(x ** 2, np.ones(960) / 960, 'same')) + 1e-6; x *= (np.maximum(e, .012) / .08) ** -.38; x = deess(x); x *= db(-15.0) / np.sqrt((x[e > e.max() * .15] ** 2).mean()); i = int((l['shift'] + a) * SR); vo[i:i + len(x)] += x; duck[max(0, i - 4800):i + len(x)] = 1; spans[k] = (i / SR, (i + len(x)) / SR)
for k, t0 in RT.items():
    x, _ = sf.read(f'{W}/brass/{k}.wav'); m = np.sqrt(np.convolve(x ** 2, np.ones(960) / 960, 'same')); x = x * db(-14.6 if k != 'next' else -15.5) / np.sqrt((x[m > m.max() * .2] ** 2).mean()); i = int(t0 * SR); n = min(len(x), N - i); rb[i:i + n] += x[:n, None]; d = int(RO[k]['d'] * SR); duck[max(0, i - 3840):i + d] = 1; spans['·' + k] = (t0, t0 + d / SR)
if 'fx' in sys.argv: sf.write(W + '/fx.wav', fx * .5, SR); print('fx.wav'); sys.exit()
rms = lambda x, a, b: 20 * np.log10(np.sqrt((x[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-9)
d_ = np.clip(sosfiltfilt(butter(1, 3.2, fs=SR, output='sos'), duck), 0, 1.15)[:, None]; mu = mu + .10 * wet(mu, Hl); mu *= db(-6.0 * d_); fx *= db(-3.5 * d_); vs = np.stack([vo, vo], 1); vs += .10 * wet(vs, Rm); vs += rb + .16 * wet(rb, Rm) + .10 * wet(rb, Hl)
x = mu + vs + fx + air; x *= np.interp(T, [0, .02, LEN - .60, LEN - .03, LEN], [0, 1, 1, 0, 0])[:, None]; x = bq(x, 'highpass', 28); x *= .7 / np.abs(x).max(); pre, out = W + '/pre.wav', W + '/mix.wav'; sf.write(pre, x, SR, subtype='FLOAT')
def meas(p): o = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1]), float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', o)[-1])
G = -14 - meas(pre)[0]
for _ in range(5):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', f'volume={G:.2f}dB,acompressor=threshold=0.35:ratio=2:attack=12:release=160:makeup=1,aresample=192000,alimiter=limit=0.82:attack=4:release=90:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', out], check=True); I, P = meas(out)
    if abs(I + 14) < .15: break
    G += -14 - I
print(f'{I:.2f} LUFS, peak {P:.2f} dB, gain {G:.1f}'); print('voice / music / noises:', {k: (round(rms(vs, *s)), round(rms(mu, *s)), round(rms(fx, *s))) for k, s in spans.items()}); print('sec music/fx', ' '.join(f'{s}:{rms(mu, s, s + 1):.0f}/{rms(fx + air, s, s + 1):.0f}' for s in range(int(LEN))))

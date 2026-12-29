"""The sound of THE HOUSE (for now its first ten seconds): the music of music.py, the recorded line of Mandy (lines.json), the harp of her wink (assets/noir) and the noises, all of them made here: wood, cloth, a hammer. Nothing is louder than a voice.
    NXV_WORK=… python3 mix.py → $NXV_WORK/mix.wav (−14 LUFS, true peak ≤ −1 dB)"""
import ast, glob, json, os, re, subprocess, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve
D = os.path.dirname(os.path.abspath(__file__)); W = os.environ['NXV_WORK']; SR = 48000; B = .5; LEN = 10.5; N = int(LEN * SR); T = np.arange(N) / SR; db = lambda x: 10 ** (x / 20); g = lambda n: n * B
bq = lambda x, k, f, o=2: sosfilt(butter(o, f, k, fs=SR, output='sos'), x, axis=0)
def dec(p, ch=2): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).astype(np.float64).reshape(-1, ch)
def room(sec, damp, seed):
    n = int(sec * SR); r = np.random.default_rng(seed); t = np.arange(n) / SR; o = r.standard_normal((n, 2)) * np.exp(-6.9 * t / sec)[:, None]; o = bq(bq(o, 'highpass', 190), 'lowpass', damp); return o / np.sqrt((o ** 2).sum(0))
wet = lambda x, ir: np.stack([fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in (0, 1)], 1); Rm, Hl = room(.8, 4300, 5), room(2.1, 3600, 9)
mu = sf.read(W + '/music.wav')[0][:N]; mu = np.concatenate([mu, np.zeros((N - len(mu), 2))]) * db(-1.5)
fx = np.zeros((N, 2)); air = np.zeros((N, 2))
def put(x, t, gain=0., pan=0., to=None):
    to = fx if to is None else to; i = int(t * SR); x = np.asarray(x) * db(gain); p = (pan + 1) * np.pi / 4; j = max(0, -i); x = x[j:N - max(i, 0)]; i = max(i, 0)
    if len(x): to[i:i + len(x), 0] += x * np.cos(p) * 1.41; to[i:i + len(x), 1] += x * np.sin(p) * 1.41
def ring(F, d, seed=0, click=.4, bright=900.):
    """a thing that is struck: [(Hz, loud, how fast it dies)…]"""
    n = int(d * SR); t = np.arange(n) / SR; r = np.random.default_rng(seed); y = sum(a * np.sin(2 * np.pi * f * t + r.uniform(0, 6)) * np.exp(-t * q) for f, a, q in F); y += click * r.standard_normal(n) * np.exp(-t * bright); y *= np.minimum(1, t / .0004); return y / np.abs(y).max()
def hiss(d, lo, hi, env, seed=0): n = int(d * SR); r = np.random.default_rng(seed); x = bq(r.standard_normal(n), 'band', [lo, hi]); u = np.arange(n) / n; y = x * np.interp(u, [p[0] for p in env], [p[1] for p in env]); return y / (np.abs(y).max() + 1e-9)
wood = lambda s=0, f=620., d=.22: ring([(f, 1, 44), (f * 2.41, .7, 62), (f * 4.2, .4, 95), (f * 6.9, .2, 140), (f * .48, .5, 34)], d, s, .7, 700)
cloth = lambda d, s=0: hiss(d, 240, 3000, [(0, 0), (.35, 1), (1, 0)], s)
thud = lambda s=0, f=62, d=.45: ring([(f, 1, 9), (f * 1.62, .5, 15), (f * 2.9, .25, 28)], d, s, .5, 160)
def hammer(t, k=0.):
    """a hammer of hard wood on its block: two woods that ring, a table under them, and the room"""
    put(ring([(1180, 1, 34), (1930, .9, 46), (2870, .6, 60), (4350, .35, 90), (590, .9, 26), (310, .6, 20)], .5, 5, .9, 520), t, -3 + k); put(ring([(815, 1, 30), (1540, .6, 44), (240, .8, 18)], .5, 6, .5, 300), t + .0015, -6 + k); put(thud(7, 88, .5), t, -6 + k); put(thud(8, 47, .9), t, -9 + k)
SA = json.load(open(D + '/lines.json')); HANDS = ast.literal_eval('[' + re.search(r'HANDS = \[(.*?)\];', open(D + '/roomset.js').read(), re.S).group(1) + ']')       # the same list as the picture
for j, (t, x, y, s) in enumerate(HANDS): put(cloth(.22, 20 + j), t - .10, -19 + 5 * (s - 1), (x - .5) * 1.5); put(wood(30 + j, 700 + 70 * j, .12), t, -12 + 5 * (s - 1), (x - .5) * 1.5)
for j in range(10): put(cloth(.16, 40 + j), g(15) - .08 + .012 * j, -27, (HANDS[j][1] - .5) * 1.5); put(wood(50 + j, 480 + 60 * j, .16), g(15) + .012 * j, -13, (HANDS[j][1] - .5) * 1.5)
hammer(g(19), 1); put(ring([(2600, .7, 330), (4400, .4, 420), (960, .5, 210)], .05, 3, .6, 700), g(19) + .02, -14)                     # and the lamps go out with it
w_ = dec(glob.glob(f'{D}/../../assets/noir/wink.*.mp3')[0]); w_ = w_ / np.abs(w_).max(); i = int((g(19) - .02) * SR); w_ = w_[:N - i]; fx[i:i + len(w_)] += w_ * db(-10)
air += bq(np.random.default_rng(76).standard_normal((N, 2)), 'band', [70, 900]) * .0020
fx = np.tanh(fx * 1.6) / 1.25; fx = fx + .20 * wet(fx, Rm) + .12 * wet(fx, Hl)
# ---- the voices
def deess(x, r=.36): h = sosfiltfilt(butter(2, [5500, 14000], 'band', fs=SR, output='sos'), x); q = lambda y, n: np.sqrt(np.convolve(y ** 2, np.ones(n) / n, 'same')); e = q(h, 192); v = q(x - h, 960); L = r * np.sqrt((v[v > v.max() * .15] ** 2).mean()); k = sosfiltfilt(butter(1, 90, fs=SR, output='sos'), np.minimum(1, L / np.maximum(e, 1e-9))); return x - h * (1 - np.clip(k, 0, 1))
vo, duck, spans = np.zeros(N), np.zeros(N), {}
for k, l in SA.items():
    p = f'{D}/vo/{l["h"]}.mp3'; x = dec(p if os.path.exists(p) else f'{D}/../../assets/vo/en/{l["h"]}.bt1.mp3', 1)[:, 0]; a, b = l['use']; b += .10; a = max(0, a - .03); x = x[int(a * SR):int(b * SR)].copy(); f = int(.012 * SR); x[:f] *= np.linspace(0, 1, f); x[-4 * f:] *= np.linspace(1, 0, 4 * f)
    x = bq(x, 'highpass', 85); x += .22 * bq(x, 'highpass', 3000) + .16 * bq(bq(x, 'lowpass', 260), 'highpass', 110); e = np.sqrt(np.convolve(x ** 2, np.ones(960) / 960, 'same')) + 1e-6; x *= (np.maximum(e, .012) / .08) ** -.38; x = deess(x); x *= db(-15.0) / np.sqrt((x[e > e.max() * .15] ** 2).mean()); i = int((l['shift'] + a) * SR); vo[i:i + len(x)] += x; duck[max(0, i - 4800):i + len(x)] = 1; spans[k] = (i / SR, (i + len(x)) / SR)
if 'fx' in sys.argv: sf.write(W + '/fx.wav', fx * .5, SR); print('fx.wav'); sys.exit()
rms = lambda x, a, b: 20 * np.log10(np.sqrt((x[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-9)
d_ = np.clip(sosfiltfilt(butter(1, 3.2, fs=SR, output='sos'), duck), 0, 1.15)[:, None]; mu *= db(-5.0 * d_); fx *= db(-3.5 * d_); vs = np.stack([vo, vo], 1); vs += .10 * wet(vs, Rm);
x = mu + vs + fx + air; x *= np.interp(T, [0, .02, LEN - .45, LEN - .03, LEN], [0, 1, 1, 0, 0])[:, None]; x = bq(x, 'highpass', 28); x *= .7 / np.abs(x).max(); pre, out = W + '/pre.wav', W + '/mix.wav'; sf.write(pre, x, SR, subtype='FLOAT')
def meas(p): o = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1]), float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', o)[-1])
G = -14 - meas(pre)[0]
for _ in range(5):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', f'volume={G:.2f}dB,acompressor=threshold=0.35:ratio=2:attack=12:release=160:makeup=1,aresample=192000,alimiter=limit=0.82:attack=4:release=90:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', out], check=True); I, P = meas(out)
    if abs(I + 14) < .15: break
    G += -14 - I
print(f'{I:.2f} LUFS, peak {P:.2f} dB, gain {G:.1f}'); print('voice / music / noises:', {k: (round(rms(vs, *s)), round(rms(mu, *s)), round(rms(fx, *s))) for k, s in spans.items()}); print('sec music/fx', ' '.join(f'{s}:{rms(mu, s, s + 1):.0f}/{rms(fx + air, s, s + 1):.0f}' for s in range(int(LEN))))

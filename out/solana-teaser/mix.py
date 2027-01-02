"""The sound of YOU DIDN'T SEE THAT: the music of music.py, three recorded lines of Mandy, the harp of her wink (assets/noir) and the noises, made here: keys, the coin that turns, the blow, the lid, the light that is left.
    NXV_WORK=… NXV_VO=… python3 mix.py WORK → WORK/mix.wav (−14 LUFS, true peak ≤ −1 dB)"""
import glob, os, re, subprocess, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
D = os.path.dirname(os.path.abspath(__file__)); W = os.environ['NXV_WORK']; OUT = sys.argv[1]; SR = 48000; LEN = 20.5; N = int(LEN * SR); db = lambda x: 10 ** (x / 20); HIT, LOOK = 766 / 60, 796 / 60
bq = lambda x, k, f, o=2: sosfilt(butter(o, f, k, fs=SR, output='sos'), x, axis=0)
def dec(p, ch=2): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).astype(np.float64).reshape(-1, ch)
def room(sec, damp, seed): n = int(sec * SR); o = np.random.default_rng(seed).standard_normal((n, 2)) * np.exp(-6.9 * np.arange(n) / SR / sec)[:, None]; o = bq(bq(o, 'highpass', 190), 'lowpass', damp); return o / np.sqrt((o ** 2).sum(0))
wet = lambda x, ir: np.stack([fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in (0, 1)], 1); Rm = room(.55, 5200, 5)
mu = np.zeros((N, 2)); x = sf.read(W + '/music.wav')[0]; mu[:min(N, len(x))] = x[:N] * db(-1.5); fx = np.zeros((N, 2)); vo = np.zeros((N, 2)); duck = np.ones(N)
def put(x, t, gain=0., pan=0., to=None):
    to = fx if to is None else to; i = int(t * SR); x = np.asarray(x) * db(gain); x = x if x.ndim == 2 else np.stack([x * np.cos((pan + 1) * np.pi / 4), x * np.sin((pan + 1) * np.pi / 4)], 1) * 1.41; x = x[max(0, -i):N - max(i, 0)]; to[max(i, 0):max(i, 0) + len(x)] += x
def ring(F, d, seed=0, click=.4, bright=900.): n = int(d * SR); t = np.arange(n) / SR; r = np.random.default_rng(seed); y = sum(a * np.sin(2 * np.pi * f * t + r.uniform(0, 6)) * np.exp(-t * q) for f, a, q in F) + click * r.standard_normal(n) * np.exp(-t * bright); y *= np.minimum(1, t / .0004); return y / np.abs(y).max()
def hiss(d, lo, hi, env, seed=0): n = int(d * SR); x = bq(np.random.default_rng(seed).standard_normal(n), 'band', [lo, hi]); y = x * np.interp(np.arange(n) / n, [p[0] for p in env], [p[1] for p in env]); return y / (np.abs(y).max() + 1e-9)
# a low key: the plate under it, the small scissors, and the way back up
def key(s): r = np.random.default_rng(s); q = r.uniform(.94, 1.07); a = ring([(310 * q, 1, 95), (880 * q, .7, 130), (1900 * q, .5, 210), (3600 * q, .25, 330)], .10, s, 1.3, 520); b = ring([(460 * q, .6, 150), (2300 * q, .5, 260)], .05, s + 50, .9, 800) * .34; o = np.zeros(int(.20 * SR)); o[:len(a)] += a; i = int(r.uniform(.075, .095) * SR); o[i:i + len(b)] += b; return o
for i, t in enumerate((1.0, 1.5, 6.0, 6.25, 6.5, 6.75, 7.0)): put(key(i + 3), t - .006, -9.5 if t < 2 else -11.5, -.25 if i in (0, 1, 4, 6) else .22)
put(hiss(2.6, 90, 420, [(0, 0), (.2, 1), (.8, .8), (1, 0)], 3), 0, -31); put(ring([(1480, 1, 7), (2217, .5, 9), (2960, .3, 14)], .7, 4, .0), 7.25, -27, 0)                              # the machine; its picture comes
# what goes by when the picture goes by her shoulder
put(hiss(1.1, 200, 2600, [(0, 0), (.35, 1), (1, 0)], 9), 5.38, -27, -.3)
# her eyes: a glass that is only touched
put(np.stack([ring([(2349, 1, 2.6), (2352, .8, 2.9), (4699, .25, 4)], 1.6, 6, 0.), ring([(2355, 1, 2.7), (2349, .6, 2.9), (3520, .2, 4)], 1.6, 7, 0.)], 1), 8.80, -29)
# the coin: every time its edge comes round (film.js, spin), slower and slower, a little lower each time
T0 = 9.9; TS = 12.75 - T0; u = np.linspace(0, 1, 40000); ang = 4.0 * TS * (u - .5 * u * u) + .22 * TS * u; last = 0
for h in np.arange(.5, ang[-1], .5):
    t = T0 + TS * np.interp(h, ang, u)
    if t < 616 / 60 or t > HIT - .03: continue
    k = (t - T0) / TS; put(ring([(3150 - 420 * k, .8, 16 - 6 * k), (5210 - 600 * k, .9, 20), (7420, .5, 26), (1240, .35, 30)], .34, int(h * 2), .25, 2200), t, -25 + 5 * k, .35 * np.sin(h * 2.2)); put(hiss(.10, 700, 5200, [(0, 0), (.3, 1), (1, 0)], int(h * 2) + 90), t - .03, -30 + 3 * k, .2)
# the sleeve comes, the hand falls on it, and there is nothing any more
put(hiss(.24, 250, 3400, [(0, 0), (.85, 1), (1, .2)], 12), HIT - .22, -15, -.3); put(ring([(52, 1, 9), (84, .6, 15), (150, .35, 28)], .8, 1, .4, 160), HIT, -3.5); put(ring([(210, 1, 40), (430, .7, 60), (1240, .4, 120), (2600, .2, 170)], .2, 2, 1.2, 420), HIT, -7); put(ring([(2600, .8, 60), (4700, .6, 80), (6900, .3, 100)], .12, 3, .4, 1500), HIT + .012, -17)
# the lid: her sleeve, the air, and the shut of it
put(hiss(.5, 200, 2200, [(0, 0), (.4, 1), (1, 0)], 15), 16.52, -27, .3); put(hiss(.75, 120, 1500, [(0, 0), (.85, 1), (1, 0)], 16), 16.78, -24); put(ring([(74, 1, 14), (128, .7, 20), (260, .4, 34)], .5, 21, .5, 200), 17.5, -6); put(ring([(620, 1, 60), (1480, .7, 80), (3100, .4, 120)], .14, 22, 1., 600), 17.5, -13)
# the light in the gap: two voices that slide together into the cursor
n = int(1.5 * SR); t = np.arange(n) / SR; e = np.interp(t, [0, .10, .9, 1.35, 1.5], [0, 1, .8, .5, 0]); y = np.stack([np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, 1.3], [587.3, 1174.7])) / SR), np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, 1.3], [1480, 1174.7])) / SR)], 1) * e[:, None]; put(y, 17.42, -35)
for i in range(6): put(ring([(1900, .8, 220), (3300, .5, 300)], .05, 70 + i, .7, 900), 19.0 + i / 12, -24, -.3 + .12 * i)
fx = fx + .16 * wet(fx, Rm)
# ---- her voice: recording, second of the video − second of the recording, the part that is used (act.py)
sys.path.insert(0, D); VO = dict(find=(2.42, .90, 2.62, 0.), found=(7.0, .02, 1.30, -.6), see=(14.0 + 1 / 60, .04, 1.08, .8))
for k, (sh, a, b, g) in VO.items():
    v = bq(dec(f"{os.environ['NXV_VO']}/{k}.mp3", 1)[:, 0], 'highpass', 85); i, j = int((a - .03) * SR) if a > .03 else 0, int((b + .05) * SR); v = v[i:j].copy(); f = int(.012 * SR); v[:f] *= np.linspace(0, 1, f); v[-3 * f:] *= np.linspace(1, 0, 3 * f); e = np.sqrt(np.convolve(v ** 2, np.ones(2400) / 2400, 'same')); v *= .155 / np.sqrt((v[e > e.max() * .15] ** 2).mean()) * db(g); t = sh + i / SR; put(v, t, 0, 0, vo); duck[int((t - .06) * SR):int(t * SR) + len(v)] = .46
vo += .085 * wet(vo, Rm); duck = sosfilt(butter(1, 3.2, fs=SR, output='sos'), duck - 1) + 1; h = dec(glob.glob(D + '/../../assets/noir/wink.*.mp3')[0]); put(h, 15.44 + 1 / 60 - .06, -7)
g = np.ones(N); i, j = int((HIT + .32) * SR), int(13.4 * SR); g[i:j] = np.linspace(1, 0, j - i) ** 1.5; fx[i:int(13.9 * SR)] *= np.r_[g[i:j], np.zeros(int(13.9 * SR) - j)][:, None]
X = mu * duck[:, None] + fx + vo; X = bq(X, 'highpass', 28); X *= np.clip((LEN - np.arange(N) / SR) / .25, 0, 1)[:, None]; R = lambda x: round(20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9), 1); print('dB  music', R(mu), ' noises', R(fx), ' voice', R(vo[int(3.4 * SR):int(5.0 * SR)]), ' music under it', R((mu * duck[:, None])[int(3.4 * SR):int(5.0 * SR)]))
sf.write(OUT + '/pre.wav', X / np.abs(X).max() * .7, SR, subtype='FLOAT')
def meas(p): o = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1]), float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', o)[-1])
G = -14 - meas(OUT + '/pre.wav')[0]
for _ in range(6):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', OUT + '/pre.wav', '-af', f'volume={G:.2f}dB,aresample=192000,alimiter=limit=0.82:attack=4:release=90:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', OUT + '/mix.wav'], check=True); I, TP = meas(OUT + '/mix.wav'); print(f'LUFS {I}  peak {TP}')
    if abs(I + 14) < .15: break
    G += -14 - I

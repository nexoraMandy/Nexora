"""O som dos filmes: a rádio do site a 120 BPM (TECHNO nos filtros, DEEP HOUSE no dia; a versão "_b" tem o filtro de agudos aberto), os efeitos do site no volume deles e as falas já gravadas da Mandy.
  BPM=120 node render_station.js TECHNO 74 audio/techno.f32 71   (e com LP=12000 → audio/techno_b.f32)   BPM=120 node render_station.js "DEEP HOUSE" 78 audio/deep.f32 75   (idem audio/deep_b.f32)
  node render_sfx.js swell swoosh token wallet chime rise pulse err rev blip tick      python3 voice.py
Uso: python3 mix.py filters | day | watch → audio/mix_<filme>.wav (−14 LUFS)."""
import json, os, subprocess, sys
import numpy as np
from scipy.signal import butter, sosfilt, sosfilt_zi
D = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(D, 'audio'); sys.path.insert(0, os.path.join(D, '..', 'nexora-trio', 'common'))
import synth as sy
FILM = sys.argv[1]; SR, TARGET = 48000, -14.0; f32 = lambda p, ch=2: np.fromfile(os.path.join(A, p), np.float32).astype(np.float64).reshape(-1, ch)      # noqa: E731
VD = {k: v['d'] for k, v in json.load(open(os.path.join(D, 'voice.json'))).items()}
if FILM == 'filters':
    DUR, SRC = 72.0, 'techno'; T0 = [4, 10, 16, 22, 29, 36, 43, 49, 56]; FX = [3, 3, 3, 4, 4, 4.3, 3, 3.6, 3]
    OPEN = [(1, 3.5)] + [(a + f + .95, b - .02) for a, f, b in zip(T0, FX, T0[1:] + [62])] + [(62, 69.2)]
    SWEEP = [(3.5, 4, 'highpass', 40, 900)] + [(b - .5, b, 'highpass', 40, 800) for b in T0[1:] + [62]] + [(66.5, 67, 'highpass', 40, 900), (69.5, 72, 'lowpass', 9000, 250)]
    VOICE = [(22.8, 'volume'), (31.45, 'sold'), (37.7, 'side'), (62.8, 'tomorrow')]
    SFX = [(0, 'pulse'), (0, 'swell'), (1, 'pulse'), (2, 'pulse')] + [(1 + i * .0625, 'token') for i in range(0, 9, 2)] + [(2.15 + i * .145, 'wallet') for i in range(9)] + [(b, 'pulse') for b in T0 + [62, 67, 67.5, 69]] + [(b - .4, 'swoosh') for b in T0 + [62]] \
        + [(a + f + .05, 'swoosh') for a, f in zip(T0, FX)] + [(a + f + .95, 'chime') for a, f in zip(T0, FX)] \
        + [(5.9, 'err'), (7.8, 'token'), (12.75, 'err'), (11.45, 'swoosh')] + [(17 + i * .5, 'token') for i in range(4)] + [(19.9 + i * .16, 'wallet') for i in range(6)] + [(23.5, 'err'), (27.5, 'wallet'), (31.3, 'err'), (34.4, 'token'), (38.55, 'err'), (41.45, 'wallet'), (44.5, 'rev'), (45.4, 'err'), (50.9, 'err'), (54.6, 'wallet'), (54.76, 'wallet'), (54.92, 'wallet'), (57.5, 'err'), (58, 'err'), (59.5, 'token'), (62, 'swell'), (69, 'chime')]
    DROP = [4, 62]
elif FILM == 'watch':      # SYNTHWAVE: LP=… node render_station.js SYNTHWAVE 49 audio/synth.f32 46 (e audio/synth_b.f32). Do lado do bot a música fica abafada; do lado da NEXORA ela abre
    DUR, SRC = 44.0, 'synth'; AT = [10 + n * .25 if n < 6 else 11.5 + (n - 6) * .125 if n < 28 else 15.5 if n == 28 else 16 + (n - 29) * .25 for n in range(38)]
    OPEN = [(2, 3), (7.5, 14.5), (15.5, 18.5), (19, 22.8), (30, 36), (38, 41)]
    SWEEP = [(0, 2, 'lowpass', 500, 4500), (2.6, 3, 'highpass', 40, 700), (6.5, 7.5, 'lowpass', 3000, 180), (14.5, 15.5, 'lowpass', 380, 900), (18.25, 19, 'highpass', 60, 1200), (22.8, 23.6, 'lowpass', 4000, 420), (23.6, 27, 'lowpass', 420, 520), (29.4, 30, 'highpass', 40, 900), (35.5, 36, 'highpass', 40, 800), (36, 38, 'lowpass', 420, 1400), (41, 44, 'lowpass', 9000, 250)]
    VOICE = [(8.4, 'check'), (19.35, 'sold'), (38.7, 'keep')]
    SFX = [(0, 'pulse'), (0, 'swell'), (1, 'pulse'), (1.38, 'token'), (2, 'pulse'), (3, 'pulse'), (2.86, 'swoosh'), (4, 'blip'), (4.7, 'rise'), (5, 'token'), (6.5, 'pulse'), (7.5, 'pulse'), (7.5, 'chime'), (9.75, 'swoosh')] + [(q, 'tick') for q in AT] + [(q, 'wallet') for q in AT[::4]] \
        + [(14.5, 'err'), (14.5, 'pulse'), (15.5, 'chime'), (15.5, 'pulse'), (19, 'err'), (19, 'pulse'), (19, 'swell'), (21, 'pulse'), (21, 'rev'), (22.95, 'swoosh'), (24, 'pulse'), (25, 'token'), (25.5, 'err'), (26.75, 'swoosh'), (27, 'pulse')] + [(27.6 + n * .125, 'token') for n in range(0, 11, 2)] + [(30, 'swell')] + [(30 + n * .125, 'tick') for n in range(24)] \
        + [(33, 'chime'), (33.5, 'pulse'), (33.5, 'err')] + [(33.6 + n * .125, 'wallet') for n in range(7)] + [(35.84, 'swoosh'), (36, 'pulse'), (37.84, 'swoosh'), (38, 'swell'), (38, 'pulse'), (38.5, 'pulse'), (39.84, 'swoosh'), (40, 'pulse'), (40, 'chime')]
    DROP = [7.5, 19, 38]
else:
    DUR, SRC = 75.0, 'deep'; CUT = [4, 8, 12, 16, 22, 32, 38, 40, 46, 50, 54, 58, 65, 69, 72]
    OPEN = [(2.5, 4), (8, 12), (14, 15.5), (17.25, 21.5), (30.6, 32), (33, 34), (35, 36), (37, 38.95), (39, 45.5), (46, 57.5), (62, 72.2)]
    SWEEP = [(0, 2.5, 'lowpass', 500, 5000), (3.5, 4, 'highpass', 40, 700), (4, 8, 'lowpass', 1200, 4200), (7.5, 8, 'highpass', 40, 900), (15.5, 17.25, 'highpass', 60, 500), (21.5, 22, 'highpass', 40, 900), (30.1, 30.6, 'highpass', 40, 900), (38.5, 39, 'highpass', 40, 1200), (45.5, 46, 'highpass', 40, 700), (59, 62, 'lowpass', 3500, 420), (61.5, 62, 'highpass', 40, 900), (64.5, 65, 'highpass', 40, 700), (72.4, 75, 'lowpass', 9000, 250)]
    VOICE = [(9.3, 'names'), (16.3, 'back'), (40.7, 'pool')]
    SFX = [(0, 'pulse'), (0, 'swell'), (2.5, 'pulse'), (3, 'err'), (.55, 'token'), (.8, 'token'), (1.0, 'wallet'), (1.15, 'token'), (1.4, 'token'), (1.7, 'wallet'), (2.0, 'token')] + [(b, 'pulse') for b in CUT] + [(b - .16, 'swoosh') for b in CUT if b != 8] \
        + [(5.5, 'token'), (8, 'swell'), (8.3, 'err'), (12.45, 'token'), (12.65, 'wallet'), (12.85, 'wallet'), (13.5, 'swoosh'), (14, 'pulse'), (14.1, 'chime')] + [(17.25 + i * .25, 'token' if i % 2 else 'wallet') for i in range(10)] + [(19.9, 'token')] \
        + [(24.45, 'wallet'), (24.6, 'chime'), (26.7, 'wallet'), (26.85, 'chime'), (28.95, 'wallet'), (29.1, 'chime'), (30.6, 'swell'), (30.6, 'pulse'), (32.4, 'err'), (33.05, 'chime'), (34, 'swoosh'), (34.3, 'err'), (35.05, 'chime'), (36, 'swoosh'), (36.9, 'token'), (37.05, 'chime'), (39, 'pulse'), (39, 'err')] \
        + [(41, 'token'), (43, 'rev'), (43.8, 'err'), (44.6, 'wallet'), (46.4, 'token'), (48.05, 'err'), (48.75, 'wallet'), (50.4, 'token')] + [(51 + i * .125, 'token') for i in range(0, 8, 2)] + [(52.6, 'err'), (54.3, 'token'), (55.1, 'swell'), (55.5, 'pulse'), (56.4, 'wallet'), (59, 'pulse'), (62, 'err'), (62, 'swell'), (62, 'pulse'), (63, 'chime'), (63, 'pulse')] + [(65.6 + i * .25, 'wallet') for i in range(5)] + [(69.25 + i * .25, 'token') for i in range(4)] + [(72, 'chime')]
    DROP = [8, 39, 62]
N = int(DUR * SR); tt = np.arange(N) / SR; i = lambda t: int(round(t * SR))      # noqa: E731


def sweep(x, t0, t1, kind, f0, f1, blk=128):
    a, b = i(t0), min(N, i(t1)); y = x.copy(); zi = None
    for n in range(a, b, blk):
        k = (n - a) / max(1, b - a); sos = butter(2, f0 * (f1 / f0) ** k, btype=kind, fs=SR, output='sos'); seg = x[n:min(b, n + blk)]
        if zi is None: zi = sosfilt_zi(sos)[:, :, None] * seg[0][None, None, :]
        o, zi = sosfilt(sos, seg, axis=0, zi=zi); y[n:n + len(seg)] = o
    return y


soft, bright = (f32(n)[i(.05):][:N] for n in (f'{SRC}.f32', f'{SRC}_b.f32')); op = np.zeros(N)
for a, b in OPEN: op[i(a):i(b)] = 1
op = np.convolve(op, np.ones(960) / 960, 'same')[:, None]; m = soft * (1 - op) + bright * op * 1.12
for q in SWEEP: m = sweep(m, *q)
g = np.ones(N)
for t0 in DROP: g[i(t0 - .125):i(t0)] = .12
end = DUR - 2.6; g[i(end):] *= np.clip(1 - (tt[i(end):] - end - .5) / 2.0, 0, 1) ** 1.5; g = np.convolve(g, np.ones(240) / 240, 'same')
duck = np.ones(N)
for t, k in VOICE: duck[i(t - .12):i(t + VD[k] + .1)] = {'check': .85, 'sold': .62, 'keep': .3}.get(k, .42) if FILM == 'watch' else .42
duck = np.convolve(duck, np.hanning(i(.18)) / np.hanning(i(.18)).sum(), 'same'); m *= (g * duck)[:, None]
s = np.zeros((N, 2))
for t, n in SFX:
    x = f32(f'sfx/{n}.f32'); a = i(max(0, t)); k = min(len(x), N - a); s[a:a + k] += x[:k] * (.8 if n in ('chime', 'swell') else 1)
s *= np.maximum(duck, .6)[:, None]; v = np.zeros((N, 2))
for t, k in VOICE: x = f32(f'v_{k}.f32', 1)[:, 0]; n = min(len(x), N - i(t)); v[i(t):i(t) + n] += x[:n, None] * (1.4 if k == 'keep' else 1)
VOZ = 10 ** (float(os.environ.get('VOZ', 7)) / 20); pre = os.path.join(A, f'pre_{FILM}.wav'); X = m + s + v * VOZ; sc = .7 / np.abs(X).max(); sy.SR = SR; sy._wr(pre, X[:, 0] * sc, X[:, 1] * sc)
I0, _ = sy._meas(pre); gain = TARGET - I0; out = os.path.join(A, f'mix_{FILM}.wav')
for it in range(6):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', f'volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.80:attack=4:release=90:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', out], check=True)
    I, TP = sy._meas(out); print(f'passo {it}: ganho {gain:+.2f} dB -> {I:.2f} LUFS, pico {TP:.2f} dBFS')
    if abs(I - TARGET) < .15 and TP <= -1.0: break
    gain += TARGET - I
os.remove(pre); db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)      # noqa: E731
print('voz − música+efeitos:', [(k, round(db(v[i(t):i(t + VD[k])] * VOZ) - db((m + s)[i(t):i(t + VD[k])]), 1)) for t, k in VOICE], 'dB'); print('nível por compasso:', [round(db((m + s)[i(2 * z):i(2 * z + 2)])) for z in range(int(DUR // 2))])

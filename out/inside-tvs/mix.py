"""The sound of each film, all of it from the site: a station of its radio at 120 a minute (out/scan-video/render_station.js) and its own effects. Only filters, levels and the pitch of some effects are ours.
Outside the TV the music is heard through the glass; it opens when the camera goes in, and closes again on the way out.   python3 mix.py 1|2|3 → $NXV_WORK/audio/mix-N.wav (-14 LUFS)"""
import json, os, re, subprocess, sys
import numpy as np
from scipy.signal import butter, sosfilt, sosfilt_zi
W = os.environ['NXV_WORK']; D = os.path.dirname(os.path.abspath(__file__)); SR = 48000; F = int(sys.argv[1])
DUR, OUT, ENDC, ST = {1: (26.5, 19.5, 22.9, 'synth'), 2: (27.0, 20.0, 23.4, 'techno'), 3: (27.0, 20.0, 23.4, 'orch')}[F]; N = int(DUR * SR); tt = np.arange(N) / SR
f32 = lambda p: np.fromfile(p, np.float32).astype(np.float64).reshape(-1, 2)
def sweep(x, t0, t1, kind, f0, f1, blk=128):
    a, b = int(t0 * SR), min(len(x), int(t1 * SR)); y = x.copy(); zi = None
    for i in range(a, b, blk):
        sos = butter(2, min(20000, f0 * (f1 / f0) ** ((i - a) / max(1, b - a))), btype=kind, fs=SR, output='sos'); seg = x[i:min(b, i + blk)]
        if zi is None: zi = sosfilt_zi(sos)[:, :, None] * seg[0][None, None, :]
        y[i:i + len(seg)], zi = sosfilt(sos, seg, axis=0, zi=zi)
    return y
src = f32(f'{W}/audio/{ST}.f32')[int(.05 * SR):]; m = np.zeros((N, 2)); k = min(N, len(src)); m[:k] = src[:k]; rms = np.sqrt(np.mean(m[int(6 * SR):int(18 * SR)] ** 2)); m *= .05 / rms
m = sweep(m, 0, 2.6, 'lowpass', 420, 480); m = sweep(m, 2.6, 4.0, 'lowpass', 480, 3200); m = sweep(m, OUT, OUT + 2.6, 'lowpass', 16000, 620); m = sweep(m, OUT + 2.6, DUR, 'lowpass', 620, 260)
g = np.interp(tt, [0, .5, 2.6, 3.9, 4.0, OUT, OUT + 2.6, DUR - 1.4, DUR - .1, DUR], [0, .75, .8, .62, 1, 1, .7, .55, 0, 0]); m *= g[:, None]
E = [(.15, 'swell', .8, 1), (2.45, 'rise', .9, 1), (3.35, 'swoosh', 1.1, 1), (4.0, 'pulse', .8, .8), (OUT - .15, 'swoosh', 1, .9), (OUT + 1.2, 'rev', .7, 1), (ENDC + .3, 'chime', .8, 1)]; semi = lambda n: 2 ** (n / 12)
if F == 1:
    B = json.load(open(D + '/data/brain.json')); hit = [10, 10.5, 11, 11.5, 12, 12.25, 12.5, 12.75, 13, 13.25, 13.5]
    E += [(5.0, 'blip', .6, 1), (6.95, 'wallet', 1, 1), (7.0, 'swoosh', .7, 1.2)] + [(t, 'token' if i < 2 else 'blip', .9, semi([0, 3, 5, 7, 10, 12, 15, 17, 19, 22, 24][i])) for i, t in enumerate(hit)] + [(13.5, 'chime', .8, 1), (13.85, 'swoosh', 1.1, .85), (14.1, 'rise', .5, .8)]
    n = len(B['ev']); rng = np.random.default_rng(3); E += [(14.25 + ((i + .5) / n) ** .86 * 5.3, 'tick', .10 + .14 * rng.random(), semi(rng.choice([0, 3, 5, 7, 12]))) for i in range(0, n, 23)]
elif F == 2:
    a = [5.5, 8, 10.5, 14, 16]; d = [7, 9.5, 12.5, 15, 16.5]; ok = [1, 0, 0, 0, 1]
    for x, y, o in zip(a, d, ok): E += [(x - .28, 'swoosh', .55, 1.25), (x, 'blip', .7, 1), (y, 'token' if o else 'err', .9 if o else .8, 1)]
    E += [(5.7 + .28 * i, 'tick', .7, semi(3 * i)) for i in range(3)] + [(8.44 + .125 * i, 'tick', .8, semi(i)) for i in range(6)] + [(10.55 + .02 * i, 'tick', .25, semi(i % 12)) for i in range(0, 24, 2)] + [(11.3 + .045 * i, 'tick', .30, semi(i / 2)) for i in range(24)] + [(12.5, 'pulse', .7, .9), (14.1, 'metal', .5, 1), (17.0, 'metal', .9, .8), (17.0, 'pulse', .8, .75), (17.5, 'rev', .8, .8), (17.7, 'swoosh', .9, .7), (18.6, 'swoosh', .8, .9)]
else:
    E += [(x / 2, 'tick', (.55 if x % 2 else .8) * (1 if x / 2 < OUT else max(.15, 1 - (x / 2 - OUT) / 4)), 1 if x % 2 else .84) for x in range(8, int(DUR * 2) - 4)] + [(7.5, 'swoosh', .8, 1), (10.5, 'swoosh', .9, 1.1), (11.0, 'err', .8, 1), (11.0, 'pulse', .6, .8), (13.5, 'metal', .9, 1), (13.5, 'pulse', .9, .75), (13.72, 'swoosh', .9, .75), (15.5, 'swoosh', .6, 1)] + [(16.05 + .055 * i, 'tick', .5, semi(i)) for i in range(1, 10)] + [(16.9, 'token', .8, 1)]
s = np.zeros((N, 2)); C = {}
for t, n, k, p in E:
    if n not in C: C[n] = f32(f'{W}/sfxr/{n}.f32')
    x = C[n]
    if abs(p - 1) > .003: q = np.arange(0, len(x) - 1, p); i = q.astype(int); f = (q - i)[:, None]; x = x[i] * (1 - f) + x[i + 1] * f
    i = int(t * SR); z = min(len(x), N - i)
    if z > 0: s[i:i + z] += x[:z] * k
pk = np.array([20 * np.log10(np.sqrt(np.mean(s[i:i + 4800] ** 2)) + 1e-9) for i in range(0, N, 4800)]); x = m + s * 1.0; x *= .7 / np.abs(x).max(); out = f'{W}/audio/mix-{F}.wav'; gain = 0
def meas(p): e = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('Summary')[-1]; return float(re.search(r'I:\s+(-?[\d.]+)', e)[1]), float(re.search(r'Peak:\s+(-?[\d.]+)', e)[1])
for it in range(6):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', f'volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.82:attack=4:release=90:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', out], input=x.astype(np.float32).tobytes(), check=True); I, P = meas(out)
    if abs(I + 14) < .2: break
    gain += -14 - I
print(F, f'{I:.2f} LUFS, peak {P:.2f}', '| music', round(20 * np.log10(np.sqrt(np.mean(m[6 * SR:18 * SR] ** 2))), 1), 'effects', round(20 * np.log10(np.sqrt(np.mean(s[6 * SR:18 * SR] ** 2)) + 1e-9), 1), 'loudest effect', round(pk.max(), 1), 'dB')

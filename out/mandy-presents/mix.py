"""The sound: the station CITY POP of the radio of the site at 109.09 to the minute (a beat = .55 s), the sounds of the site at their own volume, and her voice.   python3 mix.py FOLDER  → FOLDER/mix.wav (−14 LUFS)
  BPM=109.090909 node ../scan-video/render_station.js "CITY POP" 34 FOLDER/city.f32 30      node ../scan-video/render_sfx.js swell swoosh token wallet tick chime rise pulse rev      (→ FOLDER/sfx)"""
import os, subprocess, sys, numpy as np
from scipy.signal import butter, sosfilt, sosfilt_zi
D = os.path.dirname(os.path.abspath(__file__)); A = os.path.abspath(sys.argv[1]); sys.path[:0] = [D, D + '/../nexora-trio/common']; import synth as sy, act
SR, DUR, B = 48000, act.DUR, act.B; N = int(DUR * SR); tt = np.arange(N) / SR; f32 = lambda p: np.fromfile(p, np.float32).astype(np.float64).reshape(-1, 2)
def sweep(x, a, b, kind, f0, f1, blk=128):
    y = x.copy(); zi = None
    for i in range(a, b, blk):
        f = f0 * (f1 / f0) ** ((i - a) / max(1, b - a)); sos = butter(2, f, btype=kind, fs=SR, output='sos'); seg = x[i:min(b, i + blk)]
        if zi is None: zi = sosfilt_zi(sos)[:, :, None] * seg[0][None, None, :]
        out, zi = sosfilt(sos, seg, axis=0, zi=zi); y[i:i + len(seg)] = out
    return y
m = f32(A + '/city.f32')[int(.05 * SR):][:N].copy(); m = sweep(m, 0, int(2.2 * SR), 'lowpass', 500, 16000)
for t0 in (5.5, 11.55, 24.75): a, b = int((t0 - B) * SR), int(t0 * SR); m[a:b] = sweep(m, a, b, 'highpass', 30, 700)[a:b]
a, b = int(19.25 * SR), int(19.8 * SR); m[a:b] = sweep(m, a, b, 'highpass', 30, 1800)[a:b] * np.linspace(1, .25, b - a)[:, None]; a, b = b, int(21.45 * SR); m[a:b] = sweep(m[:b], a, b, 'lowpass', 420, 900)[a:b]                      # the red flag: the band goes under water
m *= np.clip((DUR - tt) / .9, 0, 1)[:, None] ** 1.3
# her voice: every line as loud as the others, the music goes down under it as on the site
V = np.zeros(N); duck = np.ones(N); hp = butter(2, 85, btype='high', fs=SR, output='sos')
for k, (h, _, sh, (x, y)) in act.VO.items():
    v = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f"{os.environ['NXV_VO']}/{h}.mp3", '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(np.float64)
    a, b = max(0, int((x - .04) * SR)), min(len(v), int((y + .10) * SR)); v = sosfilt(hp, v)[a:b]; f = int(.02 * SR); v[:f] *= np.linspace(0, 1, f); v[-f * 3:] *= np.linspace(1, 0, f * 3); e = np.sqrt(np.convolve(v ** 2, np.ones(2400) / 2400, 'same')); v *= .135 / np.sqrt((v[e > e.max() * .15] ** 2).mean()); i = int(sh * SR) + a; n = min(len(v), N - i); V[i:i + n] += v[:n]; duck[max(0, i - int(.06 * SR)):i + n] = .40
sos = butter(1, 2.6, fs=SR, output='sos'); duck = np.maximum(.38, sosfilt(sos, duck, zi=sosfilt_zi(sos) * 1.)[0]); m *= duck[:, None]; V = np.tanh(V * 1.15) / 1.15
SFX = [(0., 'swell', .8), (.05, 'swoosh', .8), (.18, 'token', .7), (.34, 'token', .6), (1.86, 'swoosh', 1.), (2.2, 'pulse', .9), (2.75, 'tick', 1.6), (2.77, 'token', 1.2), (3.30, 'wallet', .9), (5.08, 'swoosh', 1.), (5.5, 'chime', .8), (7.06, 'swoosh', .9), (8.71, 'swoosh', .9), (11.55, 'swoosh', 1.)] + [(x, 'tick', 1.2) for x in (12.10, 13.20, 13.475, 13.75, 15.12)] + \
      [(14.85, 'wallet', 1.2), (15.34, 'swoosh', .9), (15.95, 'token', 1.), (17.6, 'pulse', 1.5), (17.6, 'tick', 2.), (19.52, 'swoosh', 1.), (19.8, 'pulse', 1.7), (19.8, 'rev', 1.1), (22.53, 'token', 1.), (22.88, 'token', 1.), (23.08, 'token', 1.), (24.55, 'swoosh', 1.), (25.08, 'chime', 1.)]
s = np.zeros((N, 2))
for t, n, g in SFX: x = f32(f'{A}/sfx/{n}.f32') * g; i = int(t * SR); k = min(len(x), N - i); s[i:i + k] += x[:k]
r = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); on = duck < .5; print('dB: voice %.1f  music under her %.1f  music alone %.1f  sounds %.1f' % (r(V[on]), r(m[on] * 2.7), r(m[~on] * 2.7), r(s * .6)))
L = float(os.environ.get('MUS', 2.7)); X = m * L + s * float(os.environ.get('SFX', .6)) + V[:, None]; X *= .7 / np.abs(X).max(); sy.SR = SR; pre = A + '/pre.wav'; sy._wr(pre, X[:, 0], X[:, 1]); I0, _ = sy._meas(pre); gain = -14 - I0
for _ in range(6):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', f'volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.82:attack=4:release=90:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', A + '/mix.wav'], check=True); I, TP = sy._meas(A + '/mix.wav'); print('LUFS %.2f  peak %.2f' % (I, TP))
    if abs(I + 14) < .15: break
    gain += -14 - I

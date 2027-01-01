"""The sound: the station DEEP HOUSE of the radio of the site at 120 to the minute, the sounds of the site, and Mandy (vo/; act.py says where each line is).
    BPM=120 node ../ink-video/render_station.js "DEEP HOUSE" 86 AUDIO/deep120.f32 82        node ../ooze-video/render_sfx.js swell swoosh token wallet chime rise pulse blip tick rev (→ AUDIO/sfx)
    python3 mix.py AUDIO → AUDIO/mix.wav (−14 LUFS)"""
import os, subprocess, sys, numpy as np
from scipy.signal import butter, sosfilt, sosfilt_zi, fftconvolve
D = os.path.dirname(os.path.abspath(__file__)); A = os.path.abspath(sys.argv[1]); os.environ.pop('KIT3', None); sys.path[:0] = [D, D + '/../nexora-trio/common']; import act, synth as sy
SR, DUR = 48000, act.DUR; N = int(DUR * SR); tt = np.arange(N) / SR; I_ = lambda t: int(round(t * SR)); raw = lambda p: np.fromfile(p, np.float32).astype(np.float64).reshape(-1, 2); rms = lambda x: np.sqrt((x ** 2).mean()); bq = lambda x, k, f, o=2: sosfilt(butter(o, f, k, fs=SR, output='sos'), x, axis=0)
dec = lambda p: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(np.float64)
R = lambda n, a, d, s, k: [(a + d * i, s, k) for i in range(n)]
SFX = [(0., 'swell', .8), *R(10, .75, .0625, 'token', .42), *R(13, 1.25, .125, 'blip', .42), (2.86, 'chime', .8), (5.05, 'rev', 1.3), (5.1, 'pulse', .9), (6.85, 'swoosh', 1.7), (7.5, 'swoosh', 1.), *R(17, 10.38, .125, 'blip', .42), (12.42, 'chime', .8), (14.45, 'swoosh', 2.2), (14.9, 'swoosh', 1.2), (16.46, 'pulse', 1.3), (16.48, 'wallet', 1.), *R(8, 16.6, .0625, 'token', .30), (19.02, 'token', .6),
       *R(5, 20.33, .0833, 'token', .50), *R(3, 21.06, .125, 'wallet', .55), (21.08, 'pulse', .8), (23.4, 'rev', .9), (23.95, 'swoosh', 1.2), *R(5, 24.45, .14, 'token', .5), *R(5, 25.75, .07, 'blip', .5), *[(t, 'wallet', .95) for t in (27.95, 29.45, 30.95, 32.45, 35.5)], *[(t, 'token', .7) for t in (27.97, 29.47, 30.97, 32.47, 35.52)], (37.3, 'swoosh', 1.5), *R(5, 38.08, .125, 'token', .9), (38.86, 'chime', 1.1), *R(5, 38.88, .125, 'blip', .5), (39.5, 'pulse', .9),
       (40., 'swoosh', 1.1), (42.6, 'tick', 1.8), (42.62, 'pulse', 1.5), (43.46, 'token', .9), (43.5, 'chime', .8), (44.5, 'swoosh', 1.9), *R(10, 45.95, .06, 'token', .45), (48.1, 'swoosh', 1.1), (48.9, 'tick', 2.2), (49.5, 'tick', 2.2), (50., 'tick', 2.2), (50.48, 'pulse', 2.), (50.5, 'wallet', 1.1), (51.08, 'rev', 1.), (51.82, 'wallet', .8), (54.02, 'swoosh', 1.3), (54.52, 'pulse', 2.), (55.48, 'rev', 1.6), (55.6, 'swoosh', 1.),
       (57., 'swoosh', 2.), *R(9, 57.15, .0833, 'blip', .45), *R(14, 58.1, .125, 'tick', .9), (59.8, 'chime', .7), (60.1, 'swoosh', 1.6), *R(10, 61.1, .0833, 'token', .36), (62.02, 'chime', 1.1), (62.75, 'swoosh', .8), (63.35, 'wallet', 1.1), (65.5, 'swoosh', 2.), *R(6, 67.5, .0833, 'tick', .8), (67.5, 'rev', 1.2), (68.3, 'swoosh', 1.1), (69.15, 'swoosh', 1.2), (69.5, 'token', .8), (70.75, 'swoosh', .8), (71.36, 'chime', 1.1), (72., 'swoosh', 1.2), (73.5, 'pulse', .7), (75.25, 'chime', 1.)]


def sweep(x, a, z, kind, f0, f1, blk=128):
    y = x.copy(); zi = None
    for i in range(I_(a), min(I_(z), len(x)), blk):
        k = (i - I_(a)) / (I_(z) - I_(a)); sos = butter(2, f0 * (f1 / f0) ** k, btype=kind, fs=SR, output='sos'); seg = x[i:min(I_(z), i + blk)]
        if zi is None: zi = sosfilt_zi(sos)[:, :, None] * seg[0][None, None, :]
        o, zi = sosfilt(sos, seg, axis=0, zi=zi); y[i:i + len(seg)] = o
    return y


m = raw(A + '/deep120.f32')[I_(.05):][:N]; m = np.pad(m, ((0, N - len(m)), (0, 0))); m = bq(m, 'high', 32); m *= .096 / rms(m[I_(8):I_(24)])
# only the bottom of it while the question is asked; it opens with the first wallet; it holds its breath while the clock runs to the second; it comes back with the map
g = np.interp(tt, [0, .3, 5.0, 5.1, 7.44, 7.5, 44.0, 44.05, 44.46, 44.5, 48.85, 48.95, 50.44, 50.5, 55.45, 55.6, 56.95, 57., 76.2, 77.4], [0, .85, .95, .40, .40, 1, 1, 0, 0, 1, 1, .05, .05, 1.05, 1.05, .55, .55, 1.05, 1.05, 0])
for a, z, k, p, q in ((0, 7.5, 'lowpass', 260, 1500), (7.5, 14.4, 'lowpass', 1800, 6000), (23., 24., 'highpass', 30, 600), (36.5, 37.35, 'highpass', 30, 800), (47.6, 48.9, 'highpass', 30, 700), (55.45, 57., 'lowpass', 1800, 260), (59.1, 60.1, 'highpass', 30, 600), (64.5, 65.5, 'highpass', 30, 700), (75., 77.5, 'lowpass', 9000, 260)): m = sweep(m, a, z, k, p, q)
m *= g[:, None]
r = np.random.default_rng(2); room = r.standard_normal((int(.6 * SR), 2)) * np.exp(-np.arange(int(.6 * SR)) / SR * 12)[:, None]; room = bq(bq(room, 'low', 5200), 'high', 300); room /= np.sqrt((room ** 2).sum(0)); V, duck = np.zeros((N, 2)), np.ones(N)
for h, _, sh, (x, y) in act.VO.values():
    v = bq(dec(f'{D}/vo/{h}.mp3'), 'high', 90); a, b = int((x - .03) * SR), min(len(v), int((y + .05) * SR)); a = max(0, a); v = v[a:b].copy(); f = int(.012 * SR); v[:f] *= np.linspace(0, 1, f); v[-3 * f:] *= np.linspace(1, 0, 3 * f); e = np.sqrt(np.convolve(v ** 2, np.ones(2400) / 2400, 'same')); v *= .155 / np.sqrt((v[e > e.max() * .15] ** 2).mean())
    L = len(v) + int(.4 * SR); q = np.pad(np.repeat(v[:, None], 2, 1), ((0, L - len(v)), (0, 0))) + np.stack([np.pad(fftconvolve(v, room[:, c]), (0, L))[:L] for c in (0, 1)], 1) * .10; i = int(sh * SR) + a; n = min(L, N - i); V[i:i + n] += q[:n]; duck[max(0, i - int(.05 * SR)):i + len(v)] = .36
sos = butter(1, 3.2, fs=SR, output='sos'); duck = np.maximum(.30, sosfilt(sos, duck, zi=sosfilt_zi(sos) * 1.)[0]); m *= duck[:, None]; V = np.tanh(V * 1.15) / 1.15; s = np.zeros((N, 2))
for t, n, k in SFX: x = raw(f'{A}/sfx/{n}.f32') * k; i = I_(t); q = min(len(x), N - i); s[i:i + q] += x[:q]
db = lambda x: 20 * np.log10(rms(x) + 1e-9); on = duck < .5; print('dB  voice %.1f  music under her %.1f  music alone %.1f  sounds %.1f' % (db(V[on]), db(m[on]), db(m[~on]), db(s * .6)))
X = m + s * .6 + V; X *= np.clip((DUR - tt) / .06, 0, 1)[:, None]; X *= .7 / np.abs(X).max(); sy.SR = SR; sy._wr(A + '/pre.wav', X[:, 0], X[:, 1]); I0, _ = sy._meas(A + '/pre.wav'); gain = -14 - I0
for _ in range(6):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', A + '/pre.wav', '-af', f'volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.82:attack=4:release=90:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', A + '/mix.wav'], check=True); I, TP = sy._meas(A + '/mix.wav'); print('LUFS %.2f  peak %.2f' % (I, TP))
    if abs(I + 14) < .15: break
    gain += -14 - I

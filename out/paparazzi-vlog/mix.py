"""The sound of the vlog: two stations of the radio of the site at 120 to the minute (CITY POP; SYNTHWAVE inside the city), the sounds of the site, and her voice (−14 LUFS). The camera is the "tick" of the site, twice.
    NXV_VO=… python3 mix.py MUSIC_FOLDER → MUSIC_FOLDER/mix.wav
MUSIC_FOLDER: city.f32, synth.f32 (BPM=120 node ../ink-video/render_station.js "CITY POP" 72 city.f32 68 · SYNTHWAVE 24 synth.f32 22), sfx/ (../ooze-video/render_sfx.js swell swoosh token wallet chime rise pulse blip tick rev)"""
import os, subprocess, sys, numpy as np
from scipy.signal import butter, sosfilt, sosfilt_zi, fftconvolve
D = os.path.dirname(os.path.abspath(__file__)); A = os.path.abspath(sys.argv[1]); sys.path[:0] = [D, D + '/../nexora-trio/common']; import synth as sy, act
SR, DUR = 48000, act.DUR; N = int(DUR * SR); tt = np.arange(N) / SR; I_ = lambda t: int(round(t * SR)); raw = lambda p: np.fromfile(p, np.float32).astype(np.float64).reshape(-1, 2); rms = lambda x: np.sqrt((x ** 2).mean()); bq = lambda x, k, f, o=2: sosfilt(butter(o, f, k, fs=SR, output='sos'), x, axis=0)
dec = lambda p: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(np.float64)
def gate(P, k=.004):
    g = np.zeros(N); [g.__setitem__(slice(max(0, I_(a)), I_(z)), 1) for a, z in P]; n = int(k * SR); return np.convolve(np.pad(g, (n, n), 'edge'), np.ones(2 * n + 1) / (2 * n + 1), 'valid')[:N][:, None]
LEVEL = .080; S_, T, K, W, C, P, B = 'swoosh', 'tick', 'token', 'wallet', 'chime', 'pulse', 'blip'
def take(p): m = raw(p)[I_(.05):]; m = bq(m, 'high', 34); return m * LEVEL / rms(m[I_(6):I_(18)])
c, s = take(A + '/city.f32'), take(A + '/synth.f32'); c = np.pad(c, ((0, max(0, N - len(c))), (0, 0)))[:N]; m = c.copy()
CITY = (41.25, 47.84); g = gate([CITY]); q = np.zeros((N, 2)); n = min(len(s), I_(CITY[1]) - I_(CITY[0])); q[I_(CITY[0]):I_(CITY[0]) + n] = s[:n]; m = m * (1 - g) + q * g * 1.05
# behind a door until the paper lands; nothing at all on "Wait." and on the stamp; nothing while she stares at you; and behind a door again when there is somebody at the window
for a, z, f, k in ((0., 2.96, 480, 1.1), (22.5, 23.5, 1400, .95), (37.25, 39., 700, 1.05), (57.5, 60.96, 420, 1.1)): w = gate([(a, z)]); m = m * (1 - w) + bq(m, 'low', f) * w * k
m *= 1 - gate([(20.52, 21.48), (36.42, 37.22), (47.84, 48.0), (49., 51.98)])
SNAP = lambda t, k=1.: [(t, T, 2.6 * k), (t + .055, T, 1.9 * k), (t, S_, .5 * k)]
SFX = [*SNAP(1.02, .8), *SNAP(2.22), *SNAP(2.46, .8), *SNAP(2.86), (2.98, S_, 1.5), (3.18, S_, 1.), (3.42, P, .9), (3.42, W, .7), (5.20, S_, .45), (5.66, S_, 1.1), (6.82, W, .7), (6.98, K, .8), (7.09, K, .8), (7.48, S_, 1.1), (7.80, C, .55), (9.48, S_, .9), (10.18, S_, .4), (11.0, S_, .6), (11.32, K, .8), (13.85, K, .8), (15.52, W, .9), (16.45, K, .8), *[(16.9 + .05 * i, B, .55) for i in range(8)], (17.98, S_, .8), (19., T, 2.),
       *[(20.0 + .05 * i, T, 1.1) for i in range(11)], (20.52, P, 1.), *[(20.94 + .045 * i, T, 1.1) for i in range(11)], (21.49, S_, .9), (21.56, C, .7), (21.80, S_, .45), (22.02, K, .6), (22.49, S_, .6), (23.48, S_, .9), (24.86, K, .8), (25.24, S_, .9), (26.38, K, .8), (27.24, S_, .8), (27.42, S_, .6), (28.45, S_, .5), (29.14, K, .8), (29.20, C, .5), (29.49, S_, 1.), (31.24, S_, .9), (31.40, S_, .35), (33.89, S_, 1.), (34.74, C, .9), (34.74, W, .8),
       (35.49, S_, .7), (36.40, P, 1.7), (36.40, W, 1.), (37.24, T, 2.), (38.98, S_, .9), (40., K, .7), *[(40.3 + .036 * i, T, .9) for i in range(18)], (41.05, 'rise', .0), (41.22, S_, 1.3), (41.25, P, 1.), (43.02, S_, 1.1), (44.05, K, .8), (44.98, S_, .9), (45.5, S_, .35), (45.00, W, .5), *SNAP(45.26, .5), *SNAP(45.62, .5), *SNAP(45.98, .7), (46.40, S_, .6), (47.02, B, .9), (47.14, B, .9), *SNAP(47.82, 1.15), (48.12, W, .9), (48.98, S_, .6), *SNAP(51.44), (51.98, S_, .9), (53.20, C, .5), (53.74, S_, .9), (55.22, S_, .6), (57.08, C, .7), (57.49, S_, .5), *SNAP(58.84, .6), *SNAP(60.32, .8), *SNAP(60.96, 1.2), (60.98, P, 1.3), (61.30, W, .9), (61.92, K, .7), *SNAP(62.48, .5)]
r = np.random.default_rng(2); room = r.standard_normal((int(.5 * SR), 2)) * np.exp(-np.arange(int(.5 * SR)) / SR * 15)[:, None]; room = bq(bq(room, 'low', 5200), 'high', 300); room /= np.sqrt((room ** 2).sum(0)); V, duck = np.zeros((N, 2)), np.ones(N)
for rec, _, sh, (x, y) in act.VO.values():
    v = bq(dec(f"{os.environ['NXV_VO']}/{rec}.mp3"), 'high', 90); a, b = max(0, int((x - .03) * SR)), min(len(v), int((y + .05) * SR)); v = v[a:b].copy(); f = int(.012 * SR); v[:f] *= np.linspace(0, 1, f); v[-3 * f:] *= np.linspace(1, 0, 3 * f); e = np.sqrt(np.convolve(v ** 2, np.ones(2400) / 2400, 'same')); v *= .155 / np.sqrt((v[e > e.max() * .15] ** 2).mean())
    L = len(v) + int(.3 * SR); q = np.pad(np.repeat(v[:, None], 2, 1), ((0, L - len(v)), (0, 0))) + np.stack([np.pad(fftconvolve(v, room[:, k]), (0, L))[:L] for k in (0, 1)], 1) * .10; i = int(sh * SR) + a; n = min(L, N - i); V[i:i + n] += q[:n]; duck[max(0, i - int(.05 * SR)):i + len(v)] = .34
sos = butter(1, 3.2, fs=SR, output='sos'); duck = np.maximum(.29, sosfilt(sos, duck, zi=sosfilt_zi(sos) * 1.)[0]); m *= duck[:, None]; V = np.tanh(V * 1.15) / 1.15; s = np.zeros((N, 2))
for t, k, g in SFX: x = raw(f'{A}/sfx/{k}.f32') * g; i = I_(t); n = min(len(x), N - i); s[i:i + n] += x[:n]
m *= np.interp(tt, [0, .25, 62.2, 64], [0, 1, 1, 0])[:, None]; R = lambda x: 20 * np.log10(rms(x) + 1e-9); on = duck < .5; print('dB  voice %.1f  under her %.1f  music alone %.1f  sounds %.1f' % (R(V[on]), R(m[on]), R(m[~on]), R(s * .6)))
X = m + s * .6 + V; X *= np.clip((DUR - tt) / .05, 0, 1)[:, None]; X *= .7 / np.abs(X).max(); sy.SR = SR; pre = A + '/pre.wav'; sy._wr(pre, X[:, 0], X[:, 1]); I0, _ = sy._meas(pre); gain = -14 - I0
for _ in range(6):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', f'volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.82:attack=4:release=90:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', A + '/mix.wav'], check=True); I, TP = sy._meas(A + '/mix.wav'); print('LUFS %.2f  peak %.2f' % (I, TP))
    if abs(I + 14) < .15: break
    gain += -14 - I

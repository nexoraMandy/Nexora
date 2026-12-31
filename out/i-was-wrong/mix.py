"""The sound: the station DOWNTEMPO of the radio of the site at 120 to the minute, the sounds of the site, and Mandy: only recordings that were already there, cut in their own silences (act.py says where).
    BPM=120 node ../ink-video/render_station.js DOWNTEMPO 42 AUDIO/down120.f32 38        node ../ooze-video/render_sfx.js swell swoosh token wallet chime rise pulse blip (→ AUDIO/sfx)
    NXV_VO=FOLDER python3 mix.py AUDIO → AUDIO/mix.wav (−14 LUFS)"""
import os, subprocess, sys, numpy as np
from scipy.signal import butter, sosfilt, sosfilt_zi, fftconvolve
D = os.path.dirname(os.path.abspath(__file__)); A = os.path.abspath(sys.argv[1]); VO_ = os.environ['NXV_VO']; sys.path.insert(0, D + '/../nexora-trio/common'); import synth as sy
SR, DUR = 48000, 34.; N = int(DUR * SR); tt = np.arange(N) / SR; I_ = lambda t: int(round(t * SR)); raw = lambda p: np.fromfile(p, np.float32).astype(np.float64).reshape(-1, 2); rms = lambda x: np.sqrt((x ** 2).mean()); bq = lambda x, k, f, o=2: sosfilt(butter(o, f, k, fs=SR, output='sos'), x, axis=0)
dec = lambda p: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(np.float64)
# the pieces of her recordings and where each one is said, out of act.py
q = open(D + '/act.py').read(); ns = {}; exec(q[q.index('MY, FR'):q.index('B7 = ')], ns); VO = [(h, sh, p) for h, _, sh, p in ns['VO'].values()]
SFX = [(0., 'swell', .8), (2.5, 'swoosh', 1.6)] + [(2.62 + .11 * i, 'token', .42) for i in range(13)] + [(5.7, 'swoosh', 1.4)] + [(5.78 + .124 * i, 'blip', .50) for i in range(22)] + [(8.72, 'pulse', .9), (11., 'swoosh', 2.2), (13.2, 'swoosh', 1.2), (15.1, 'chime', .8), (16.5, 'swoosh', 1.5), (18.0, 'token', .8), (18.3, 'wallet', 1.), (18.78, 'wallet', 1.1), (19.0, 'chime', 1.1), (20.5, 'swoosh', 1.5), (22.2, 'pulse', 1.6),
       (22.8, 'token', .8), (22.98, 'token', .8), (24.5, 'swoosh', 1.4), (27.5, 'swoosh', 1.5), (28.62, 'wallet', .8), (28.9, 'blip', .8), (29.06, 'blip', .8), (29.10, 'wallet', .8), (29.22, 'blip', .8), (30.5, 'swoosh', 1.), (33.06, 'token', .9), (33.1, 'chime', .9)]


def sweep(x, a, z, kind, f0, f1, blk=128):
    y = x.copy(); zi = None
    for i in range(I_(a), I_(z), blk):
        k = (i - I_(a)) / (I_(z) - I_(a)); sos = butter(2, f0 * (f1 / f0) ** k, btype=kind, fs=SR, output='sos'); seg = x[i:min(I_(z), i + blk)]
        if zi is None: zi = sosfilt_zi(sos)[:, :, None] * seg[0][None, None, :]
        o, zi = sosfilt(sos, seg, axis=0, zi=zi); y[i:i + len(seg)] = o
    return y


m = raw(A + '/down120.f32')[I_(.05):][:N]; m = np.pad(m, ((0, N - len(m)), (0, 0))); m = bq(m, 'high', 32); m *= .080 / rms(m[I_(8):I_(16)])
# a confession is quiet: only the bottom of the music until the map opens; it goes under water while the price falls, and stops for one beat before she says what she learned
m = sweep(m, 0, 2.5, 'lowpass', 240, 900); g = np.interp(tt, [0, .3, 2.48, 2.5, 20.5, 22.1, 22.2, 24.45, 24.5, 27.0, 27.08, 27.49, 27.5, 33.2, 34], [0, .75, .8, 1, 1, .9, .7, .7, .75, .75, 0, 0, 1.05, 1.05, 0])
m = sweep(m, 10.4, 11., 'highpass', 30, 420); m = sweep(m, 22.2, 27.05, 'lowpass', 1500, 380); m = sweep(m, 33.2, 34., 'lowpass', 9000, 300); m *= g[:, None]
r = np.random.default_rng(2); room = r.standard_normal((int(.6 * SR), 2)) * np.exp(-np.arange(int(.6 * SR)) / SR * 12)[:, None]; room = bq(bq(room, 'low', 5200), 'high', 300); room /= np.sqrt((room ** 2).sum(0)); V, duck = np.zeros((N, 2)), np.ones(N)
for k, sh, (x, y) in VO:
    v = bq(dec(f'{VO_}/{k}.mp3'), 'high', 90); a, b = int((x - .03) * SR), min(len(v), int((y + .05) * SR)); a = max(0, a); v = v[a:b].copy(); f = int(.012 * SR); v[:f] *= np.linspace(0, 1, f); v[-3 * f:] *= np.linspace(1, 0, 3 * f); e = np.sqrt(np.convolve(v ** 2, np.ones(2400) / 2400, 'same')); v *= .155 / np.sqrt((v[e > e.max() * .15] ** 2).mean())
    L = len(v) + int(.4 * SR); q = np.pad(np.repeat(v[:, None], 2, 1), ((0, L - len(v)), (0, 0))) + np.stack([fftconvolve(v, room[:, c])[:L] for c in (0, 1)], 1) * .12 if len(v) + len(room) - 1 >= L else None; i = int(sh * SR) + a; n = min(L, N - i); V[i:i + n] += q[:n]; duck[max(0, i - int(.05 * SR)):i + len(v)] = .36
sos = butter(1, 3.2, fs=SR, output='sos'); duck = np.maximum(.30, sosfilt(sos, duck, zi=sosfilt_zi(sos) * 1.)[0]); m *= duck[:, None]; V = np.tanh(V * 1.15) / 1.15; s = np.zeros((N, 2))
for t, n, k in SFX: x = raw(f'{A}/sfx/{n}.f32') * k; i = I_(t); q = min(len(x), N - i); s[i:i + q] += x[:q]
db = lambda x: 20 * np.log10(rms(x) + 1e-9); on = duck < .5; print('dB  voice %.1f  music under her %.1f  music alone %.1f  sounds %.1f' % (db(V[on]), db(m[on]), db(m[~on]), db(s * .6)))
X = m + s * .6 + V; X *= np.clip((DUR - tt) / .06, 0, 1)[:, None]; X *= .7 / np.abs(X).max(); sy.SR = SR; sy._wr(A + '/pre.wav', X[:, 0], X[:, 1]); I0, _ = sy._meas(A + '/pre.wav'); gain = -14 - I0
for _ in range(6):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', A + '/pre.wav', '-af', f'volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.82:attack=4:release=90:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', A + '/mix.wav'], check=True); I, TP = sy._meas(A + '/mix.wav'); print('LUFS %.2f  peak %.2f' % (I, TP))
    if abs(I + 14) < .15: break
    gain += -14 - I

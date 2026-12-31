"""The sound: the station SYNTHWAVE of the radio of the site at 120 to the minute, the sounds of the site, and Mandy: recordings that were already there, and "Happy New Year!", made for this film (vo/happy.mp3).
    BPM=120 node ../ink-video/render_station.js SYNTHWAVE 44 AUDIO/synth120.f32 40        node render_sfx.js swell swoosh token wallet chime rise pulse (→ AUDIO/sfx)
    NXV_VO=FOLDER python3 mix.py AUDIO → AUDIO/mix.wav (−14 LUFS)"""
import os, subprocess, sys, numpy as np
from scipy.signal import butter, sosfilt, sosfilt_zi, fftconvolve
D = os.path.dirname(os.path.abspath(__file__)); A = os.path.abspath(sys.argv[1]); VO_ = os.environ['NXV_VO']; sys.path.insert(0, D + '/../nexora-trio/common'); import synth as sy
SR, DUR = 48000, 36.; N = int(DUR * SR); tt = np.arange(N) / SR; I_ = lambda t: int(round(t * SR)); raw = lambda p: np.fromfile(p, np.float32).astype(np.float64).reshape(-1, 2); rms = lambda x: np.sqrt((x ** 2).mean()); bq = lambda x, k, f, o=2: sosfilt(butter(o, f, k, fs=SR, output='sos'), x, axis=0)
dec = lambda p: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(np.float64)
# recording: second of the film − second of the recording, the part that is used
VO = [('found', .22, (.05, .98)), ('numbers', 7.67, (.04, 2.32)), ('still', 20.98, (.05, .72)), ('never', 23.16, (.07, 1.08)), ('burned', 24.55, (.05, 1.24)), ('nets1', 27.45, (.03, .90)), ('happy', 30.02, (.03, 1.26)), ('year', 30.17, (1.56, 3.36))]
SFX = [(0., 'swell', .9), (1.5, 'pulse', .5), (2.25, 'swoosh', 1.)] + [(3 + .25 * i, 'token', .55 if i else .8) for i in range(13)] + [x for a in (7., 10., 13., 16.) for x in ((a, 'swoosh', 2.2), (a + 1.2, 'wallet', 1.1))] + [(13.5, 'token', .6), (16.5, 'token', .6), (19., 'swoosh', 1.8)] + [(19.75 + .125 * i, 'token', .22) for i in range(12)] + [(21., 'chime', 1.1), (23.3, 'wallet', .7), (24.62, 'wallet', .7), (25.45, 'token', .7), (26.4, 'rise', .9), (27., 'pulse', 1.1), (28.5, 'token', .6), (28.75, 'token', .6), (29., 'token', .6), (29.4, 'rise', .8), (30., 'pulse', 1.2), (30., 'chime', 1.)] + [(t, 'pulse', .40) for t in (30.5, 31., 32., 32.5, 33., 34., 34.5, 35.)] + [(34., 'chime', .8)]


def sweep(x, a, z, kind, f0, f1, blk=128):
    y = x.copy(); zi = None
    for i in range(I_(a), I_(z), blk):
        k = (i - I_(a)) / (I_(z) - I_(a)); sos = butter(2, f0 * (f1 / f0) ** k, btype=kind, fs=SR, output='sos'); seg = x[i:min(I_(z), i + blk)]
        if zi is None: zi = sosfilt_zi(sos)[:, :, None] * seg[0][None, None, :]
        o, zi = sosfilt(sos, seg, axis=0, zi=zi); y[i:i + len(seg)] = o
    return y


m = raw(A + '/synth120.f32')[I_(.05):][:N]; m = np.pad(m, ((0, N - len(m)), (0, 0))); m = bq(m, 'high', 32); m *= .080 / rms(m[I_(8):I_(16)])
m = sweep(m, 0, 3, 'lowpass', 320, 15000); g = np.interp(tt, [0, .2, 3, 3.01, 19, 19.2, 20.9, 21.0, 26.4, 26.98, 27, 35.1, 36], [0, .8, .85, 1, 1, .8, .8, 1, 1, .55, 1.06, 1.06, 0])
for t in (10., 13., 16.): m = sweep(m, t, t + 1.2, 'highpass', 30, 420)                      # in the air, between two wallets, the floor goes away
m = sweep(m, 19.1, 20.98, 'lowpass', 1400, 420); m = sweep(m, 26.4, 27., 'highpass', 30, 1100); m = sweep(m, 35.1, 36., 'lowpass', 14000, 300); m *= g[:, None]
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

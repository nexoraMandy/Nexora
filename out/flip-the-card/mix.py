"""The sound: the station CITY POP of the radio of the site at 120 to the minute, the sounds of the site, one drum roll and one blow made here for the card, and Mandy: only recordings that were already there (act.py says which pieces).
    BPM=120 node ../ink-video/render_station.js "CITY POP" 42 AUDIO/st.f32 38        node ../ooze-video/render_sfx.js swell swoosh token wallet chime rise pulse blip tick (→ AUDIO/sfx)
    NXV_VO=FOLDER python3 mix.py AUDIO → AUDIO/mix.wav (−14 LUFS)"""
import os, subprocess, sys, numpy as np
from scipy.signal import butter, sosfilt, sosfilt_zi, fftconvolve
D = os.path.dirname(os.path.abspath(__file__)); A = os.path.abspath(sys.argv[1]); VO_ = os.environ['NXV_VO']; sys.path.insert(0, D + '/../nexora-trio/common'); import synth as sy
SR, DUR = 48000, 35.; N = int(DUR * SR); tt = np.arange(N) / SR; I_ = lambda t: int(round(t * SR)); raw = lambda p: np.fromfile(p, np.float32).astype(np.float64).reshape(-1, 2); rms = lambda x: np.sqrt((x ** 2).mean()); bq = lambda x, k, f, o=2: sosfilt(butter(o, f, btype=k, fs=SR, output='sos'), x, axis=0)
dec = lambda p: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(np.float64)
q = open(D + '/act.py').read(); ns = {}; exec(q[q.index('IN, PA'):q.index('B7 = ')], ns); VO = [(h, sh, p) for h, _, sh, p in ns['VO'].values()]
SFX = [(0., 'swell', .7), (2.5, 'swoosh', 1.7), (2.98, 'pulse', .8), (3.35, 'token', .7), (4.05, 'swoosh', 1.0), (4.5, 'wallet', 1.), (5., 'blip', 1.1), (5.3, 'token', .5), (6.5, 'swoosh', 1.5)] + [(t, 'chime', .55) for t in (7.5, 8., 8.5, 9.78, 10.6, 11.1)] + [(t, 'token', .8) for t in (7.5, 8., 8.5, 9.78, 10.6, 11.1)] + [(6.7 + .25 * i, 'blip', .16) for i in range(20)] + \
      [(11.75, 'wallet', 1.2), (11.77, 'chime', 1.), (12.5, 'swoosh', 1.), (13.25, 'blip', 1.1), (13.5, 'swell', 1.), (18.75, 'token', .6), (20.35, 'swoosh', 1.5), (22.85, 'swoosh', 1.6), (23.22, 'wallet', 1.1), (23.64, 'token', .7), (24.42, 'swoosh', 1.5), (24.72, 'wallet', 1.1), (25.14, 'token', .7), (25.92, 'swoosh', 1.5), (26.22, 'wallet', 1.1), (26.64, 'token', .7), (27.45, 'swoosh', 1.5)] + [(27.55 + .06 * i, 'token', .6) for i in range(4)] + \
      [(28.42, 'swoosh', 1.7), (28.9, 'pulse', .8), (31.45, 'swoosh', 1.3)] + [(31.6 + .07 * i, 'token', .6) for i in range(3)] + [(33.18, 'chime', .9), (33.28, 'pulse', .8), (34.34, 'blip', .5)]


def sweep(x, a, z, kind, f0, f1, blk=128):
    y = x.copy(); zi = None
    for i in range(I_(a), min(len(x), I_(z)), blk):
        k = (i - I_(a)) / (I_(z) - I_(a)); sos = butter(2, f0 * (f1 / f0) ** k, btype=kind, fs=SR, output='sos'); seg = x[i:min(I_(z), i + blk)]
        if zi is None: zi = sosfilt_zi(sos)[:, :, None] * seg[0][None, None, :]
        o, zi = sosfilt(sos, seg, axis=0, zi=zi); y[i:i + len(seg)] = o
    return y


rng = np.random.default_rng(4)
def heart(t):                                                                     # two soft knocks, low
    x = np.arange(int(.34 * SR)) / SR; return sum(np.pad(np.sin(2 * np.pi * (46 * x + 30 * (1 - np.exp(-x * 30)) / 30)) * np.exp(-x * 17) * g, (int(d * SR), int((.2 - d) * SR))) for d, g in ((0, 1.), (.17, .62)))
def boom():                                                                       # the blow when it turns: the skin, the air, the metal of the edge
    x = np.arange(int(2.6 * SR)) / SR; low = np.sin(2 * np.pi * (38 * x + 90 * (1 - np.exp(-x * 14)) / 14)) * np.exp(-x * 2.6); air = bq(rng.standard_normal(len(x)), 'low', 5200) * np.exp(-x * 5) * .34; ring_ = sum(np.sin(2 * np.pi * f * x + p) * np.exp(-x * d) for f, p, d in ((1174.7, 0, 2.2), (1760, 1, 2.6), (2349.3, 2, 3.2), (3520, .4, 4.4))) * .055; return low * .95 + air + ring_
def rise(d):                                                                      # air that opens for d seconds and stops dead
    n = rng.standard_normal((int(d * SR), 2)); u = np.linspace(0, 1, len(n)); o = np.zeros_like(n); z = None
    for i in range(0, len(n), 256):
        f = 220 * 22 ** u[i]; sos = butter(2, [f, min(f * 2.4, 20000)], btype='bandpass', fs=SR, output='sos'); z = np.zeros((sos.shape[0], 2, 2)) if z is None else z; o[i:i + 256], z = sosfilt(sos, n[i:i + 256], axis=0, zi=z)
    return o * (u ** 2.6)[:, None]
m = raw(A + '/st.f32')[I_(.05):][:N]; m = np.pad(m, ((0, N - len(m)), (0, 0))); m = bq(m, 'high', 30); m *= .085 / rms(m[I_(8):I_(16)])
# the room has the music far away; the scan opens it; in the dark only the heart is left; the card brings everything back
m = sweep(m, 0, 2.95, 'lowpass', 420, 2600); m = sweep(m, 12.5, 13.5, 'highpass', 30, 700); m = sweep(m, 13.5, 16.9, 'lowpass', 260, 900); m = sweep(m, 28.42, 31.5, 'lowpass', 1500, 2600); m = sweep(m, 34.2, 35., 'lowpass', 6000, 260)
g = np.interp(tt, [0, .2, 2.9, 2.95, 13.45, 13.5, 14., 16.45, 16.5, 17.1, 17.14, 28.4, 28.45, 31.45, 31.5, 34.3, 35.], [.4, .8, .9, 1., 1., .5, .42, .5, 0, 0, 1.25, 1.2, .8, .8, 1.05, 1., 0]); m *= g[:, None]
r = np.random.default_rng(2); room = r.standard_normal((int(.6 * SR), 2)) * np.exp(-np.arange(int(.6 * SR)) / SR * 12)[:, None]; room = bq(bq(room, 'low', 5200), 'high', 300); room /= np.sqrt((room ** 2).sum(0)); V, duck = np.zeros((N, 2)), np.ones(N)
for k, sh, (x, y) in VO:
    v = bq(dec(f'{VO_}/{k}.mp3'), 'high', 90); a, b = max(0, int((x - .03) * SR)), min(len(v), int((y + .05) * SR)); v = v[a:b].copy(); f = int(.012 * SR); v[:f] *= np.linspace(0, 1, f); v[-3 * f:] *= np.linspace(1, 0, 3 * f); v *= .135 / rms(v[np.abs(v) > .02 * np.abs(v).max()])
    L = len(v) + int(.4 * SR); w = np.pad(np.repeat(v[:, None], 2, 1), ((0, L - len(v)), (0, 0))) + np.stack([fftconvolve(v, room[:, c])[:L] if len(v) + len(room) - 1 >= L else np.pad(fftconvolve(v, room[:, c]), (0, L))[:L] for c in (0, 1)], 1) * .12; i = int(sh * SR) + a; z = min(N, i + L); V[i:z] += w[:z - i]; duck[max(0, i - I_(.06)):min(N, i + len(v))] = .36
sos = butter(1, 3.2, fs=SR, output='sos'); duck = np.maximum(.30, sosfilt(sos, duck, zi=sosfilt_zi(sos) * 1.)[0]); m *= duck[:, None]; V = np.tanh(V * 1.15) / 1.15; s = np.zeros((N, 2))
def add(x, t, k): x = x if x.ndim == 2 else np.repeat(x[:, None], 2, 1); i = I_(t); z = min(len(x), N - i); s[i:i + z] += x[:z] * k
for t, n, k in SFX: add(raw(f'{A}/sfx/{n}.f32'), t, k)
for t, k in ((15.5, .26), (16., .30), (16.5, .36)): add(heart(t), t, k)
add(rise(2.2), 14.86, .30); add(boom(), 17.12, .46); [add(boom()[:I_(1.1)] * np.linspace(1, 0, I_(1.1)), t, .17) for t in (23.38, 24.88, 26.38)]
db = lambda x: 20 * np.log10(rms(x) + 1e-9); on = duck < .5; print('dB  voice %.1f  music under her %.1f  music alone %.1f  sounds %.1f' % (db(V[on]), db(m[on]), db(m[~on]), db(s * .6)))
X = m + s * .6 + V; X *= np.clip((DUR - tt) / .06, 0, 1)[:, None]; X *= .7 / np.abs(X).max(); sy.SR = SR; sy._wr(A + '/pre.wav', X[:, 0], X[:, 1]); I0, _ = sy._meas(A + '/pre.wav'); gain = -14 - I0
for _ in range(6):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', A + '/pre.wav', '-af', f'volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.82:attack=4:release=90:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', A + '/mix.wav'], check=True); I, P = sy._meas(A + '/mix.wav'); print('%.1f LUFS, peak %.1f' % (I, P))
    if abs(I + 14) < .15: break
    gain += -14 - I

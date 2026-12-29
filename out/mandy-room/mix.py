"""The sound: DEEP HOUSE of the radio of the site at 120 to the minute, the band of the MANDY FILES when the light turns gold, the sounds of the site, her voice.   python3 mix.py FOLDER BAND.mp3 [second]  → FOLDER/mix.wav (−14 LUFS)
  BPM=120 node ../scan-video/render_station.js "DEEP HOUSE" 26 FOLDER/house.f32 22      node ../scan-video/render_sfx.js swell swoosh token wallet tick chime rise pulse rev      (→ FOLDER/sfx)"""
import os, subprocess, sys, numpy as np
from scipy.signal import butter, sosfilt, sosfilt_zi
D = os.path.dirname(os.path.abspath(__file__)); A = os.path.abspath(sys.argv[1]); sys.path[:0] = [D, D + '/../nexora-trio/common']; import synth as sy, act
SR, DUR, B = 48000, act.DUR, act.B; N = int(DUR * SR); tt = np.arange(N) / SR; f32 = lambda p: np.fromfile(p, np.float32).astype(np.float64).reshape(-1, 2); I_ = lambda t: int(round(t * SR))
def dec(p, a=0, n=None, ch=2): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-i', p, *(['-t', str(n)] if n else []), '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(np.float64).reshape(-1, ch)
def sweep(x, a, b, kind, f0, f1, blk=128):
    y = x.copy(); zi = None
    for i in range(a, b, blk):
        f = f0 * (f1 / f0) ** ((i - a) / max(1, b - a)); sos = butter(2, f, btype=kind, fs=SR, output='sos'); seg = x[i:min(b, i + blk)]
        if zi is None: zi = sosfilt_zi(sos)[:, :, None] * seg[0][None, None, :]
        out, zi = sosfilt(sos, seg, axis=0, zi=zi); y[i:i + len(seg)] = out
    return y
env = lambda P: np.interp(tt, [p[0] for p in P], [p[1] for p in P])
h = f32(A + '/house.f32')[I_(.05):][:N + SR]; bar = 2.                                                    # a bar of the house is two seconds, so any even second may be moved to any other
m = h[:N].copy(); m = sweep(m, 0, I_(.5), 'lowpass', 260, 900); m = sweep(m, I_(.5), I_(8), 'lowpass', 1500, 9000)     # the room: soft, it opens little by little
m = sweep(m, I_(8.), I_(9.5), 'lowpass', 300, 900) ; m[I_(8.):I_(9.5)] *= .55                                          # the lamps go off
a, b = I_(12.5), I_(14.5); m[a:b] = sweep(m, a, b, 'lowpass', 520, 240)[a:b] * .62                                      # red flag: under water
m[I_(17.):] = sweep(m, I_(17.), I_(19.), 'lowpass', 7000, 9000)[I_(17.):]; m = sweep(m, I_(19.), N, 'lowpass', 700, 220)
m *= env([(0, .55), (.12, .7), (.5, 1), (14.42, 1), (14.5, 0), (16.98, 0), (17., 1), (19., 1), (19.06, .55), (19.5, .42), (20., 0)])[:, None]
g = dec(sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 0, 2.9); g *= np.sqrt((h[I_(10):I_(12)] ** 2).mean() / (g ** 2).mean()) * 1.25; k = min(len(g), I_(2.62)); w = np.ones(k); q = I_(.02); w[:q] = np.linspace(0, 1, q); q = I_(.16); w[-q:] = np.linspace(1, 0, q); m[I_(14.5):I_(14.5) + k] += g[:k] * w[:, None]
V = np.zeros(N); duck = np.ones(N); hp = butter(2, 85, btype='high', fs=SR, output='sos')
for k, (r_, _, sh, (x, y)) in act.VO.items():
    v = dec(f"{os.environ['NXV_VO']}/{r_}.mp3", ch=1)[:, 0]; a, b = max(0, int((x - .03) * SR)), min(len(v), int((y + .05) * SR)); v = sosfilt(hp, v)[a:b]; f = int(.012 * SR); v[:f] *= np.linspace(0, 1, f); v[-f * 3:] *= np.linspace(1, 0, f * 3); e = np.sqrt(np.convolve(v ** 2, np.ones(2400) / 2400, 'same')); v *= .135 / np.sqrt((v[e > e.max() * .15] ** 2).mean()); i = int(sh * SR) + a; n = min(len(v), N - i); V[i:i + n] += v[:n]; duck[max(0, i - int(.06 * SR)):i + n] = .40
sos = butter(1, 2.6, fs=SR, output='sos'); duck = np.maximum(.38, sosfilt(sos, duck, zi=sosfilt_zi(sos) * 1.)[0]); m *= duck[:, None]; V = np.tanh(V * 1.15) / 1.15
SFX = [(0., 'swell', .8), (.16, 'tick', 2.4), (.16, 'pulse', .8), (2.40, 'token', 1.0), (3.34, 'swoosh', .8), (3.52, 'wallet', 1.2), (4.2, 'token', .9), (8., 'tick', 2.6), (8., 'pulse', 1.3), (9., 'rise', .9), (9.02, 'chime', .8), (9.5, 'swoosh', 1.1), (9.56, 'token', .8), (10.5, 'swoosh', 1.1), (10.56, 'token', .8), (11.5, 'swoosh', 1.1), (11.56, 'token', .8),
       (12.5, 'pulse', 1.0), (12.5, 'rev', .6), (14.5, 'tick', 2.2), (17., 'tick', 2.), (17., 'swoosh', .8), (19., 'tick', 2.6), (19., 'pulse', 1.2)]
s = np.zeros((N, 2))
for t, n, g_ in SFX: x = f32(f'{A}/sfx/{n}.f32') * g_; i = int(t * SR); k = min(len(x), N - i); s[i:i + k] += x[:k]
r = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); on = duck < .5; L = float(os.environ.get('MUS', 1.65)); print('dB: voice %.1f  music under her %.1f  music alone %.1f  sounds %.1f' % (r(V[on]), r(m[on] * L), r(m[~on] * L), r(s * .6)))
X = m * L + s * float(os.environ.get('SFX', .6)) + V[:, None]; X *= np.clip((DUR - tt) / .12, 0, 1)[:, None]; X *= .7 / np.abs(X).max(); sy.SR = SR; pre = A + '/pre.wav'; sy._wr(pre, X[:, 0], X[:, 1]); I0, _ = sy._meas(pre); gain = -14 - I0
for _ in range(6):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', f'volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.82:attack=4:release=90:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', A + '/mix.wav'], check=True); I, TP = sy._meas(A + '/mix.wav'); print('LUFS %.2f  peak %.2f' % (I, TP))
    if abs(I + 14) < .15: break
    gain += -14 - I

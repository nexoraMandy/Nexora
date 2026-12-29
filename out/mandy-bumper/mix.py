"""The sound: the house of her room, cut dead by the jazz and back in the same bar; her voice; almost nothing else.   python3 mix.py FOLDER → FOLDER/mix.wav (−14 LUFS)
FOLDER: house.f32 and sfx/ (as in ../mandy-room/mix.py), jazz.wav and far.wav (jazz.py)"""
import os, subprocess, sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, sosfilt_zi, fftconvolve
D = os.path.dirname(os.path.abspath(__file__)); A = os.path.abspath(sys.argv[1]); sys.path[:0] = [D, D + '/../nexora-trio/common']; import synth as sy, act
SR, DUR = 48000, act.DUR; N = int(DUR * SR); tt = np.arange(N) / SR; f32 = lambda p: np.fromfile(p, np.float32).astype(np.float64).reshape(-1, 2); I_ = lambda t: int(round(t * SR)); env = lambda P: np.interp(tt, [p[0] for p in P], [p[1] for p in P])
def dec(p, af='anull'): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-af', af, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(np.float64)
bq = lambda x, k, f, o=2: sosfilt(butter(o, f, k, fs=SR, output='sos'), x, axis=0)
# where the jazz is: exactly the pictures that are gold or black
JAZZ = [(1.5, 3.), (5.5, 7.), (9., 11.5), (14., 15.), (act.FLIP[0], act.FLIP[1]), (act.FLIP[2], 18.), (19., 20.)]; g = np.zeros(N)
for a, z in JAZZ: g[I_(a):I_(z)] = 1
k = int(.003 * SR); g = np.convolve(np.pad(g, (k, k), 'edge'), np.ones(k) / k, 'same')[k:-k]
h = f32(A + '/house.f32')[I_(.05):][:N]; h = bq(h, 'high', 34); listen = bq(h, 'low', 420); w = env([(0, 0), (12.70, 0), (12.78, 1), (13.22, 1), (13.30, 0), (20, 0)])[:, None]; h = h * (1 - w) + listen * w * .55                          # she listens: the room holds its breath
h *= env([(0, 1), (15., 1), (15.001, .55), (15.77, .55), (15.78, 1), (20, 1)])[:, None]; j = sf.read(A + '/jazz.wav')[0][:N]; j = np.pad(j, ((0, N - len(j)), (0, 0)))
rms = lambda x: np.sqrt((x ** 2).mean()); j_ = j * (g[:, None] * (1 - ((tt >= 18.) & (tt < 19.))[:, None]) + ((tt >= 18.5) & (tt < 19.))[:, None])          # the two notes of the saxophone in her room stay
H_ = h * (1 - g)[:, None]; M = H_ * float(os.environ.get('HOUSE', 1.75)) + j_ * float(os.environ.get('JAZZ', .80)); far = sf.read(A + '/far.wav')[0]; far = bq(far, 'low', 750) * [[.45, 1.]]; r = np.random.default_rng(2); ir = r.standard_normal((int(.7 * SR), 2)) * np.exp(-np.arange(int(.7 * SR)) / SR * 7)[:, None]; ir /= np.sqrt((ir ** 2).sum(0)); far = far * .5 + np.stack([fftconvolve(far[:, c], ir[:, c])[:len(far)] for c in (0, 1)], 1); far *= .085 / rms(far)
i = I_(12.72); e = np.clip(np.arange(len(far)) / SR / .12, 0, 1) * np.clip((13.30 - 12.72 - np.arange(len(far)) / SR) / .10, 0, 1); n = min(len(far), N - i); M[i:i + n] += (far * e[:, None])[:n]
# her voice: in the room as it is; in the files nearer, lower, with the walls of the club (the catchphrase keeps its own pitch: it is never changed)
V = np.zeros((N, 2)); duck = np.ones(N); club = r.standard_normal((int(.9 * SR), 2)) * np.exp(-np.arange(int(.9 * SR)) / SR * 6.5)[:, None]; club = bq(club, 'low', 2600); club /= np.sqrt((club ** 2).sum(0))
for key, (rec, _, sh, (x, y)) in act.VO.items():
    hard = key in ('back', 'sec', 'no'); v = dec(f"{os.environ['NXV_VO']}/{rec}.mp3", 'aresample=44100,asetrate=44100*0.94,aresample=44100,atempo=1.0638' if key in ('sec', 'no') else 'anull'); v = bq(v, 'high', 70 if hard else 85); a, b = max(0, int((x - .03) * SR)), min(len(v), int((y + .05) * SR)); v = v[a:b].copy(); f = int(.012 * SR); v[:f] *= np.linspace(0, 1, f); v[-f * 3:] *= np.linspace(1, 0, f * 3)
    if hard: v = v + .55 * bq(v, 'low', 230)
    e = np.sqrt(np.convolve(v ** 2, np.ones(2400) / 2400, 'same')); v *= (.165 if hard else .150) / np.sqrt((v[e > e.max() * .15] ** 2).mean()); i = int(sh * SR) + a; x2 = np.repeat(v[:, None], 2, 1)
    if hard: L = len(v) + int(.35 * SR); wet = np.stack([fftconvolve(v, club[:, c])[:L] for c in (0, 1)], 1) * .16; x2 = np.pad(x2, ((0, L - len(v)), (0, 0))) + wet
    n = min(len(x2), N - i); V[i:i + n] += x2[:n]; duck[max(0, i - int(.05 * SR)):i + len(v)] = .27 if hard else .33
for a, z in JAZZ:                                                                # nothing of one place is heard in the other
    q = I_(z); w = int(.06 * SR)
    if z < 18.: V[q:q + w] *= np.linspace(1, 0, w)[:len(V[q:q + w]), None] if act.FLIP[0] - .1 > z or z > act.FLIP[2] + .1 else 1
sos = butter(1, 3.2, fs=SR, output='sos'); duck = np.maximum(.25, sosfilt(sos, duck, zi=sosfilt_zi(sos) * 1.)[0]); M *= duck[:, None]; V = np.tanh(V * 1.15) / 1.15; s = np.zeros((N, 2))
for t, n_, g_ in [(0., 'tick', 1.6), (1.5, 'tick', 2.4), (5.5, 'tick', 2.4), (9., 'tick', 2.4), (14., 'tick', 2.4), (3., 'tick', 1.4), (7., 'tick', 1.4), (11.5, 'tick', 1.4), (15., 'tick', 1.4), (18., 'tick', 1.4), (18.86, 'blip', .8)]: x = f32(f'{A}/sfx/{n_}.f32') * g_; i = I_(t); k = min(len(x), N - i); s[i:i + k] += x[:k]
R = lambda x: 20 * np.log10(rms(x) + 1e-9); on = duck < .5; S_ = lambda a, z: slice(I_(a), I_(z)); print('dB  voice %.1f  under her %.1f | room %.1f  jazz: %s' % (R(V[on]), R(M[on]), R(M[S_(5., 5.45)]), ' '.join('%.1f' % R(M[S_(a, a + .4)]) for a in (1.5, 5.5, 9., 14., 16.5, 19.))))
X = M + s * .5 + V; X *= np.clip((DUR - tt) / .06, 0, 1)[:, None]; X *= .7 / np.abs(X).max(); sy.SR = SR; pre = A + '/pre.wav'; sy._wr(pre, X[:, 0], X[:, 1]); I0, _ = sy._meas(pre); gain = -14 - I0
for _ in range(6):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', f'volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.82:attack=4:release=90:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', A + '/mix.wav'], check=True); I, TP = sy._meas(A + '/mix.wav'); print('LUFS %.2f  peak %.2f' % (I, TP))
    if abs(I + 14) < .15: break
    gain += -14 - I

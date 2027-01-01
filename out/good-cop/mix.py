"""The sound of GOOD COP, BAD COP: the island of her room (AKU AKU BEAT, a station of the site, at 120), cut dead by the jazz of the other one and back in the same bar; the two voices, which are one; the whale (rubber.py), which has the last word. −14 LUFS.
    NXV_VO=… python3 mix.py WORK FOLDER → WORK/mix.wav       FOLDER: aku.f32 (BPM=120 node ../base-video/render_station.js "AKU AKU BEAT" 40 aku.f32 37), jazz.wav (jazz.py), sfx/ (../ooze-video/render_sfx.js)"""
import os, subprocess, sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, sosfilt_zi, fftconvolve
D = os.path.dirname(os.path.abspath(__file__)); A, F = map(os.path.abspath, sys.argv[1:3]); sys.path[:0] = [D, D + '/../nexora-trio/common']; import synth as sy, plan, rubber as Rb
SR, DUR = 48000, 35.5; N = int(DUR * SR); tt = np.arange(N) / SR; I_ = lambda t: int(round(t * SR)); raw = lambda p: np.fromfile(p, np.float32).astype(np.float64).reshape(-1, 2); rms = lambda x: np.sqrt((x ** 2).mean()); bq = lambda x, k, f, o=2: sosfilt(butter(o, f, k, fs=SR, output='sos'), x, axis=0)
def dec(p, af='anull'): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-af', af, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(np.float64)
def gate(P, ms=.003): g = np.zeros(N); [g.__setitem__(slice(max(0, I_(a)), I_(z)), 1) for a, z in P]; k = int(ms * SR) | 1; return np.convolve(np.pad(g, (k // 2, k // 2), 'edge'), np.ones(k) / k, 'valid')[:, None]
env = lambda P: np.interp(tt, [p[0] for p in P], [p[1] for p in P])[:, None]
# ---- where each world is heard: exactly where it is seen
DAY = [(0, 2), (3.5, 5), (11, 13.5), (18, 20.5), (21, 22), (31.5, 34)]; NOIR = [(2, 3.5), (5, 7.5), (7.5, 9), (9, 11), (13.5, 15.5), (15.5, 18), (20.5, 21), (22, 24.9), (26.5, 31.5), (34, 35.5)]
a = raw(F + '/aku.f32')[I_(.05):][:N]; a = bq(a, 'high', 34); a *= .118 / rms(a[I_(4):I_(20)]); hush = bq(a, 'low', 700)
w = env([(0, 0), (12.08, 0), (12.14, 1), (13.0, 1), (13.06, 0), (19.18, 0), (19.24, 1), (20.4, 1), (20.5, 0), (40, 0)]); a = a * (1 - w) + hush * w * .5; a *= env([(0, 1), (19.46, 1), (19.5, 0), (20.0, 0), (20.02, 1), (33.42, 1), (33.47, 0), (40, 0)])      # she breathes in; she leans over; the cap; and the squeak of the little one is heard alone
j = sf.read(F + '/jazz.wav')[0][:N]; j = np.pad(j, ((0, N - len(j)), (0, 0))); j = bq(j, 'high', 32); M = a * gate(DAY) + j * gate(NOIR) * .76
# ---- the voices. She is near and sweet; the other one is nearer, lower, in a room with walls (a catchphrase keeps its own pitch: it is never changed)
V, duck = np.zeros((N, 2)), np.ones(N); r = np.random.default_rng(2); ir = lambda d, lo, n=.8: (lambda x: x / np.sqrt((x ** 2).sum(0)))(bq(r.standard_normal((int(n * SR), 2)) * np.exp(-np.arange(int(n * SR)) / SR * d)[:, None], 'low', lo)); CLUB, ROOM = ir(6.5, 2600), ir(15, 5200)
def vos(f, name): q = open(D + '/' + f).read(); ns = {}; i = q.index('VO = '); exec('HI = "x"; HANG = "x"\n' + q[i:q.index('\nSHOTS' if name else '\nB7', i)], ns); return ns['VO']
LV = dict(oops=1.12, juice=1.05, back=.96)
for hard, L in ((0, vos('act.py', 0)), (1, vos('acting.py', 1))):
    for key, (rec, _, sh, (p, e_)) in L.items():
        low = hard and key != 'back'; v = dec(f"{os.environ['NXV_VO']}/{rec}.mp3", 'aresample=44100,asetrate=44100*0.94,aresample=44100,atempo=1.0638' if low else 'anull'); v = bq(v, 'high', 70 if hard else 92); i0, i1 = max(0, int((p - .03) * SR)), min(len(v), int((e_ + .05) * SR)); v = v[i0:i1].copy(); f = int(.012 * SR); v[:f] *= np.linspace(0, 1, f); v[-3 * f:] *= np.linspace(1, 0, 3 * f)
        if hard: v = v + .50 * bq(v, 'low', 240)
        q = np.sqrt(np.convolve(v ** 2, np.ones(2400) / 2400, 'same')); v *= .160 * LV.get(key, 1.) / np.sqrt((v[q > q.max() * .15] ** 2).mean()); i = I_(sh) + i0; n = len(v) + int(.45 * SR); x = np.pad(np.repeat(v[:, None], 2, 1), ((0, n - len(v)), (0, 0))); k = CLUB if hard else ROOM; x = x + np.stack([fftconvolve(v, k[:, c])[:n] if len(v) + len(k) - 1 >= n else np.pad(fftconvolve(v, k[:, c]), (0, n))[:n] for c in (0, 1)], 1) * (.16 if hard else .09); n = min(n, N - i); V[i:i + n] += x[:n]; duck[max(0, i - int(.05 * SR)):i + len(v)] = .30 if hard else .32
sos = butter(1, 3.2, fs=SR, output='sos'); duck = np.maximum(.26, sosfilt(sos, duck, zi=sosfilt_zi(sos) * 1.)[0]); M *= duck[:, None]; V = np.tanh(V * 1.15) / 1.15
# ---- the whale, and the rest of what happens
s = np.zeros((N, 2))
def put(x, t, g, pan=0., wall=0.):
    """pan −1 … 1, a number or one for each sample; wall: how much of the room"""
    i = I_(t); p = np.clip(np.broadcast_to(pan, len(x)), -1, 1); y = np.stack([x * np.sqrt((1 - p) / 2), x * np.sqrt((1 + p) / 2)], 1) * g * 1.414
    if wall: n = len(x) + int(.4 * SR); y = np.pad(y, ((0, n - len(x)), (0, 0))) + np.stack([np.pad(fftconvolve(x, CLUB[:, c]), (0, n))[:n] for c in (0, 1)], 1) * g * wall
    n = min(len(y), N - i); s[i:i + n] += y[:n]
q = lambda t, k, p=1., seed=1, pan=.15, wall=0., d=.24: put(Rb.squeak(p, d, seed), t - .015, .135 * k, pan, wall)
q(1.50, 1., 1., 1); q(3.15, .75, .92, 2, wall=.16, d=.18); q(4.50, .9, 1.08, 3, d=.20); q(7.10, 1.2, 1.12, 4, wall=.18, d=.30); put(Rb.blow(.95), 12.10, .26, .15); q(13.06, .5, 1.5, 5, d=.10)
q(15.62, 1.05, .82, 6, .25, .18, .30); q(16.18, .85, 1.95, 7, -.35, .18, .13); q(16.34, .8, 2.1, 8, -.35, .18, .12); q(16.72, .9, .86, 9, .25, .18, .22); q(17.66, .7, 1.9, 10, -.35, .2, .12); q(18.92, .6, 1.3, 11, d=.12)
put(Rb.cap(), 19.5, .34, .15, .05); put(Rb.leave(.55, 21) * np.linspace(.35, 1, int(.55 * SR)), 19.56, .26, .15); q(19.60, .9, 2.1, 12, -.35, 0, .14)
t_ = Rb.T(4.38); path = np.interp(t_ + 20.08, [20.08, 20.5, 20.52, 20.92, 20.94, 21.34, 21.56, 21.98, 22.2, 22.94, 23.04, 23.34, 23.48, 23.86, 24.0, 24.46], [.1, .2, -1, 1, .9, -1, -1, 1, -1, 1, 1, -1, -1, .9, .3, 0]); near = np.interp(t_ + 20.08, [20.08, 20.3, 20.5, 20.72, 20.94, 21.14, 21.3, 21.46, 21.77, 22., 22.24, 22.58, 22.95, 23.19, 23.42, 23.66, 23.95, 24.46], [1, .7, .5, 1., .5, .8, .4, .35, 1.25, .5, .7, 1.2, .5, 1.3, .5, .8, .55, 1.]); put(Rb.leave(4.38, 33) * near, 20.08, .30, path, .05)
put(Rb.splat(), 24.49, .40, 0, .10); put(Rb.pf(.17, 41), 24.76, .20, 0, .1); put(Rb.pf(.11, 42), 25.02, .15, 0, .1); put(Rb.pf(.26, 43), 26.16, .17, 0, .1)
for i, (t, g) in enumerate([(27.02, .7), (27.13, .9), (27.21, .6), (27.36, .8), (27.5, 1.), (27.58, .6), (27.74, .8), (27.93, .7), (28.12, .55), (28.44, .5), (28.97, .45), (29.52, .6), (30.05, .35), (31.02, .9)]): put(Rb.coin(60 + i, 1. + .5 * np.sin(i * 2.3)), t, .10 * g, .7 * np.sin(i * 1.7), .06)
q(33.50, .8, 2.0, 13, .4, 0, .15); q(33.72, .55, 2.2, 14, .4, 0, .10); put(Rb.slide(), 3.94, .30, np.linspace(-1, -.4, int(.22 * SR)))
sfx = lambda n, t, g: s.__setitem__(slice(I_(t), I_(t) + (k := min(len(x := raw(f'{F}/sfx/{n}.f32')), N - I_(t)))), s[I_(t):I_(t) + k] + x[:k] * g * .6)
for t in (2., 5., 7.5, 9., 13.5, 15.5, 20.5, 22., 23., 34.): sfx('tick', t, 2.2)
for t in (3.5, 11., 18., 21., 31.5): sfx('tick', t, 1.4)
for n, t, g in ((('swoosh', .90, .8), ('wallet', .96, .9), ('tick', 2.17, 5.), ('token', 4.16, .9), ('tick', 26.5, 2.), ('chime', 27.5, .7))): sfx(n, t, g)
R = lambda x: 20 * np.log10(rms(x) + 1e-9); on = duck < .5; print('dB  voice %.1f  under her %.1f  sounds %.1f | room %.1f  jazz %s' % (R(V[on]), R(M[on]), R(s), R(M[I_(4.72):I_(5)]), ' '.join('%.1f' % R(M[I_(t):I_(t + .5)]) for t in (2, 5, 7.5, 9, 14.5, 15.5, 22.3, 34.3))))
X = M + s + V; X *= np.clip((DUR - tt) / .08, 0, 1)[:, None]; X *= .7 / np.abs(X).max(); sy.SR = SR; pre = A + '/pre.wav'; sy._wr(pre, X[:, 0], X[:, 1]); I0, _ = sy._meas(pre); gain = -14 - I0
for _ in range(6):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', f'volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.82:attack=4:release=90:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', A + '/mix.wav'], check=True); I, TP = sy._meas(A + '/mix.wav'); print('LUFS %.2f  peak %.2f' % (I, TP))
    if abs(I + 14) < .15: break
    gain += -14 - I

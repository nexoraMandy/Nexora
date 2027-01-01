"""The sound of a vlog (from ../coffee-first/mix.py): one station of the radio of the site, where it goes under water, stops or comes back, her voice in the place where she is, only the sounds of the site (−14 LUFS).
    NXV_VO=FOLDER python3 mix.py FILM WORK MUSIC_FOLDER → WORK/mix.wav          FILM/sound.py: MUSIC, UNDER [(a, z, Hz, gain)], STOP [(a, z)], SFX [(second, sound, gain)], ROOMS, WHERE"""
import os, subprocess, sys, numpy as np
from scipy.signal import butter, sosfilt, sosfilt_zi, fftconvolve
D = os.path.dirname(os.path.abspath(__file__)); E, A, F = map(os.path.abspath, sys.argv[1:4]); sys.path[:0] = [E, D + '/../nexora-trio/common']; import act, synth as sy, sound as S_
SR, DUR = 48000, act.DUR; N = int(DUR * SR); tt = np.arange(N) / SR; I_ = lambda t: int(round(t * SR)); raw = lambda p: np.fromfile(p, np.float32).astype(np.float64).reshape(-1, 2); rms = lambda x: np.sqrt((x ** 2).mean()); bq = lambda x, k, f, o=2: sosfilt(butter(o, f, k, fs=SR, output='sos'), x, axis=0)
dec = lambda p: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(np.float64)


def gate(P, s=.004): g = np.zeros(N); [g.__setitem__(slice(max(0, I_(a)), I_(z)), 1) for a, z in P]; k = int(s * SR) | 1; return np.convolve(np.pad(g, (k // 2, k // 2), 'edge'), np.ones(k) / k, 'valid')[:, None]


LEVEL = .078; m = raw(f'{F}/{S_.MUSIC}.f32')[I_(.05):][:N]; m = np.pad(m, ((0, N - len(m)), (0, 0))); m = bq(m, 'high', 34); m *= LEVEL / rms(m[I_(8):I_(20)])
for a, z, f, g in S_.UNDER: w = gate([(a, z)], .05); m = m * (1 - w) + bq(m, 'low', f) * w * g
for a, z in S_.STOP: m *= 1 - gate([(a, z)], .012)
V, duck = np.zeros((N, 2)), np.ones(N); r = np.random.default_rng(2)
for key, (rec, _, sh, (p, e_)) in act.VO.items():
    t0 = sh + p; pl = [n for b, n in S_.WHERE if b <= t0 + .05][-1]; dry, k, dull = S_.ROOMS[pl]; ir = r.standard_normal((int(.7 * SR), 2)) * np.exp(-np.arange(int(.7 * SR)) / SR * dry)[:, None]; ir = bq(bq(ir, 'low', dull), 'high', 260); ir /= np.sqrt((ir ** 2).sum(0))
    v = bq(dec(f"{os.environ['NXV_VO']}/{rec}.mp3"), 'high', 78 if key in S_.LOW else 92); i0, i1 = max(0, int((p - .03) * SR)), min(len(v), int((e_ + .05) * SR)); v = v[i0:i1].copy(); f = int(.012 * SR); v[:f] *= np.linspace(0, 1, f); v[-3 * f:] *= np.linspace(1, 0, 3 * f)
    if key in S_.LOW: v = v + .32 * bq(v, 'low', 260)                                        # near the microphone, low
    e = np.sqrt(np.convolve(v ** 2, np.ones(2400) / 2400, 'same')); v *= .155 * (.92 if key in S_.LOW else 1) / np.sqrt((v[e > e.max() * .15] ** 2).mean()); i = int(sh * SR) + i0; L = len(v) + int(.5 * SR); w = np.pad(np.repeat(v[:, None], 2, 1), ((0, L - len(v)), (0, 0))); c = np.stack([np.pad(fftconvolve(v, ir[:, j]), (0, L))[:L] for j in (0, 1)], 1); w = w + c * k; n = min(L, N - i); V[i:i + n] += w[:n]; duck[max(0, i - int(.05 * SR)):i + len(v)] = .34
sos = butter(1, 3.2, fs=SR, output='sos'); duck = np.maximum(.29, sosfilt(sos, duck, zi=sosfilt_zi(sos) * 1.)[0]); m *= duck[:, None]; V = np.tanh(V * 1.15) / 1.15; s = np.zeros((N, 2))
for t, n, g in S_.SFX: x = raw(f'{F}/sfx/{n}.f32') * g; i = I_(max(0, t)); k = min(len(x), N - i); s[i:i + k] += x[:k]
R = lambda x: 20 * np.log10(rms(x) + 1e-9); on = duck < .5; print('dB  voice %.1f  under her %.1f  music alone %.1f  sounds %.1f' % (R(V[on]), R(m[on]), R(m[~on]), R(s * .6)))
X = m + s * .6 + V; X *= np.clip((DUR - tt) / .12, 0, 1)[:, None]; X *= .7 / np.abs(X).max(); sy.SR = SR; pre = A + '/pre.wav'; sy._wr(pre, X[:, 0], X[:, 1]); I0, _ = sy._meas(pre); gain = -14 - I0
for _ in range(6):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', f'volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.82:attack=4:release=90:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', A + '/mix.wav'], check=True); I, TP = sy._meas(A + '/mix.wav'); print('LUFS %.2f  peak %.2f' % (I, TP))
    if abs(I + 14) < .15: break
    gain += -14 - I

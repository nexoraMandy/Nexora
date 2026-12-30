"""The sound of an episode: one music of the radio of the site at 120 to the minute, places where it goes under water, stops or changes for another one, the sounds of the site at their volume, her voice (−14 LUFS).
    NXV_VO=… python3 mix.py EPISODE WORK MUSIC_FOLDER → WORK/mix.wav        EPISODE/sound.py: MUSIC, UNDER [(a, z, Hz, gain)], STOP [(a, z)], OTHER [(a, z, file, from, gain)], SFX [(second, sound, gain)], LOW {line}
MUSIC_FOLDER: NAME.f32 (BPM=120 node ../ink-video/render_station.js "AKU AKU BEAT" 26 aku.f32 24), sfx/ (../scan-video/render_sfx.js), jazz.wav (../mandy-bumper/jazz.py)"""
import os, subprocess, sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, sosfilt_zi, fftconvolve
D = os.path.dirname(os.path.abspath(__file__)); EP, A, F = map(os.path.abspath, sys.argv[1:4]); sys.path[:0] = [EP, D + '/../nexora-trio/common']; import synth as sy, act, sound
SR, DUR = 48000, act.DUR; N = int(DUR * SR); tt = np.arange(N) / SR; I_ = lambda t: int(round(t * SR)); raw = lambda p: np.fromfile(p, np.float32).astype(np.float64).reshape(-1, 2); rms = lambda x: np.sqrt((x ** 2).mean()); bq = lambda x, k, f, o=2: sosfilt(butter(o, f, k, fs=SR, output='sos'), x, axis=0)
def dec(p, ch=1, af='anull'): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-af', af, '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(np.float64).reshape(-1, ch)
def gate(P):                                                                      # 1 inside, 3 ms at the edges: a cut, without a click
    g = np.zeros(N); [g.__setitem__(slice(max(0, I_(a)), I_(z)), 1) for a, z in P]; k = int(.003 * SR); return np.convolve(np.pad(g, (k, k), 'edge'), np.ones(k) / k, 'same')[k:-k][:, None]
LEVEL = .078                                                                      # what the house of the first films measured, at its gain there
m = raw(f'{F}/{sound.MUSIC}.f32')[I_(.05):]; m = np.concatenate([m[:I_(22)]] * (int(DUR // 22) + 1))[:N]; m = bq(m, 'high', 34); m *= LEVEL / rms(m[I_(4):I_(12)])                                    # its bars are two seconds long: at 22 it may begin again
for a, z, f, g in sound.UNDER: w = gate([(a, z)]); m = m * (1 - w) + bq(m, 'low', f) * w * g
for a, z in sound.STOP: m *= 1 - gate([(a, z)])
for a, z, p, at, g in sound.OTHER:
    x = dec(p if '/' in p else f'{F}/{p}', 2)[I_(at):I_(at + z - a)]; x = np.pad(x, ((0, I_(z) - I_(a) - len(x)), (0, 0))) if len(x) < I_(z) - I_(a) else x[:I_(z) - I_(a)]; w = gate([(a, z)]); m *= 1 - w; y = np.zeros((N, 2)); y[I_(a):I_(z)] = x * LEVEL * g / rms(x[np.abs(x).max(1) > .01]); m += y * w
r = np.random.default_rng(2); room = r.standard_normal((int(.5 * SR), 2)) * np.exp(-np.arange(int(.5 * SR)) / SR * 15)[:, None]; room = bq(bq(room, 'low', 5200), 'high', 300); room /= np.sqrt((room ** 2).sum(0)); club = r.standard_normal((int(.9 * SR), 2)) * np.exp(-np.arange(int(.9 * SR)) / SR * 6.5)[:, None]; club = bq(club, 'low', 2600); club /= np.sqrt((club ** 2).sum(0))
V, duck = np.zeros((N, 2)), np.ones(N)
for key, (rec, _, sh, (x, y)) in act.VO.items():                                  # her voice, with the walls of the place around it
    hard = key in getattr(sound, 'LOW', ()); v = bq(dec(f"{os.environ['NXV_VO']}/{rec}.mp3")[:, 0], 'high', 70 if hard else 90); a, b = max(0, int((x - .03) * SR)), min(len(v), int((y + .05) * SR)); v = v[a:b].copy(); f = int(.012 * SR); v[:f] *= np.linspace(0, 1, f); v[-3 * f:] *= np.linspace(1, 0, 3 * f)
    if hard: v = v + .5 * bq(v, 'low', 230)
    e = np.sqrt(np.convolve(v ** 2, np.ones(2400) / 2400, 'same')); v *= .155 / np.sqrt((v[e > e.max() * .15] ** 2).mean()); i = int(sh * SR) + a; ir, k = (club, .16) if hard else (room, .10); L = len(v) + int(.3 * SR); q = np.pad(np.repeat(v[:, None], 2, 1), ((0, L - len(v)), (0, 0))) + np.stack([fftconvolve(v, ir[:, c])[:L] if len(v) + len(ir) - 1 >= L else np.pad(fftconvolve(v, ir[:, c]), (0, L))[:L] for c in (0, 1)], 1) * k
    n = min(L, N - i); V[i:i + n] += q[:n]; duck[max(0, i - int(.05 * SR)):i + len(v)] = .32
sos = butter(1, 3.2, fs=SR, output='sos'); duck = np.maximum(.28, sosfilt(sos, duck, zi=sosfilt_zi(sos) * 1.)[0]); m *= duck[:, None]; V = np.tanh(V * 1.15) / 1.15; s = np.zeros((N, 2))
for t, n, g in sound.SFX: x = raw(f'{F}/sfx/{n}.f32') * g; i = I_(t); k = min(len(x), N - i); s[i:i + k] += x[:k]
for a, z in getattr(sound, 'HUSH', []): w = gate([(a, z)]); s *= 1 - w                                                                                        # nothing at all
R = lambda x: 20 * np.log10(rms(x) + 1e-9); on = duck < .5; print('dB  voice %.1f  under her %.1f  music alone %.1f  sounds %.1f' % (R(V[on]), R(m[on]), R(m[~on]), R(s * .6)))
X = m * float(os.environ.get('MUS', 1.)) + s * .6 + V; X *= np.clip((DUR - tt) / .05, 0, 1)[:, None]; X *= .7 / np.abs(X).max(); sy.SR = SR; pre = A + '/pre.wav'; sy._wr(pre, X[:, 0], X[:, 1]); I0, _ = sy._meas(pre); gain = -14 - I0
for _ in range(6):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', f'volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.82:attack=4:release=90:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', A + '/mix.wav'], check=True); I, TP = sy._meas(A + '/mix.wav'); print('LUFS %.2f  peak %.2f' % (I, TP))
    if abs(I + 14) < .15: break
    gain += -14 - I

"""The sound of an episode: the island of her room (AKU AKU BEAT, a station of the site, at 120), cut dead by the jazz of the other one and back in the same bar; the two voices, which are one; and the noises of the suspect. −14 LUFS. An episode's mix.py uses it:
    X = Mix(34., DAY, NIGHT); X.music(env, hush); X.voices(act.VO, acting.VO); X.put(…) …; X.master()       run with  WORK (mix.wav goes there) and FOLDER (aku.f32, jazz.wav, sfx/) as arguments"""
import os, subprocess, sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, sosfilt_zi, fftconvolve, resample_poly
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D, D + '/..', D + '/../../nexora-trio/common']; import synth as sy; SR = 48000
rms = lambda x: np.sqrt((x ** 2).mean()); bq = lambda x, k, f, o=2: sosfilt(butter(o, f, k, fs=SR, output='sos'), x, axis=0); dB = lambda x: 20 * np.log10(rms(x) + 1e-9)
def dec(p, af='anull'): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-af', af, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(np.float64)
def raw(p): return np.fromfile(p, np.float32).astype(np.float64).reshape(-1, 2)
_r = np.random.default_rng(2); _ir = lambda d, lo, n=.8: (lambda x: x / np.sqrt((x ** 2).sum(0)))(bq(_r.standard_normal((int(n * SR), 2)) * np.exp(-np.arange(int(n * SR)) / SR * d)[:, None], 'low', lo)); CLUB, ROOM = _ir(6.5, 2600), _ir(15, 5200)


def fx(name, peak=1., a=0., z=None, hp=70, rate=1.):
    """a noise of fx/, from its first sound on, at one loudness"""
    x = dec(f'{D}/fx/{name}.mp3', 'anull' if rate == 1 else f'asetrate=44100*{rate},aresample=48000'); x = bq(x, 'high', hp); on = np.flatnonzero(np.abs(x) > np.abs(x).max() * .06); x = x[max(0, on[0] - 96):]; x = x[int(a * SR):None if z is None else int(z * SR)].copy(); f = 96; x[:f] *= np.linspace(0, 1, f); k = min(len(x) // 3, 1200); x[-k:] *= np.linspace(1, 0, k); return x / np.abs(x).max() * peak


class Mix:
    def __init__(s, dur, day, night):
        s.A, s.F = map(os.path.abspath, sys.argv[1:3]); s.dur = dur; s.N = int(dur * SR); s.tt = np.arange(s.N) / SR; s.day, s.night = day, night; s.M, s.V, s.s = (np.zeros((s.N, 2)) for _ in range(3)); s.duck = np.ones(s.N)
    def gate(s, P, ms=.003): g = np.zeros(s.N); [g.__setitem__(slice(max(0, int(a * SR)), int(z * SR)), 1) for a, z in P]; k = int(ms * SR) | 1; return np.convolve(np.pad(g, (k // 2, k // 2), 'edge'), np.ones(k) / k, 'valid')[:, None]
    def env(s, P): return np.interp(s.tt, [p[0] for p in P], [p[1] for p in P])[:, None]


    def music(s, level=((0, 1), (99, 1)), hush=((0, 0), (99, 0)), jazz=.76, aku=.118):
        """level: how loud her island is; hush: 1 = heard from far, when something matters more"""
        a = raw(s.F + '/aku.f32')[int(.05 * SR):][:s.N]; a = np.pad(a, ((0, s.N - len(a)), (0, 0))); a = bq(a, 'high', 34); a *= aku / rms(a[4 * SR:20 * SR]); w = s.env(hush); a = (a * (1 - w) + bq(a, 'low', 700) * w * .5) * s.env(level); j = sf.read(s.F + '/jazz.wav')[0][:s.N]; j = np.pad(j, ((0, s.N - len(j)), (0, 0))); j = bq(j, 'high', 32); s.M = a * s.gate(s.day) + j * s.gate(s.night) * jazz


    def voices(s, good, bad, lv={}, keep=(), own=()):
        """she is near and sweet; the other one is nearer, lower, in a room with walls (keep: a catchphrase keeps its own pitch: it is never changed).  lv: how loud a line is"""
        for hard, L in ((0, good), (1, bad)):
            for key, (rec, _, sh, (p, e_)) in L.items():
                if key in own: continue
                low = hard and key not in keep; v = dec(f"{os.environ['NXV_VO']}/{rec}.mp3", 'aresample=44100,asetrate=44100*0.94,aresample=44100,atempo=1.0638' if low else 'anull'); v = bq(v, 'high', 70 if hard else 92); i0, i1 = max(0, int((p - .03) * SR)), min(len(v), int((e_ + .05) * SR)); v = v[i0:i1].copy(); f = int(.012 * SR); v[:f] *= np.linspace(0, 1, f); v[-3 * f:] *= np.linspace(1, 0, 3 * f)
                if hard: v = v + .50 * bq(v, 'low', 240)
                s.voice(v, sh + i0 / SR, lv.get(key, 1.), CLUB if hard else ROOM, .16 if hard else .09, .30 if hard else .32)
    def voice(s, v, t, g=1., k=ROOM, wet=.09, under=.32, pan=0.):
        q = np.sqrt(np.convolve(v ** 2, np.ones(2400) / 2400, 'same')); v = v * .160 * g / np.sqrt((v[q > q.max() * .15] ** 2).mean()); i = int(t * SR); n = len(v) + int(.45 * SR); x = np.pad(np.stack([v * np.sqrt(1 - pan), v * np.sqrt(1 + pan)], 1), ((0, n - len(v)), (0, 0))); x = x + np.stack([np.pad(fftconvolve(v, k[:, c]), (0, n))[:n] for c in (0, 1)], 1) * wet; n = min(n, s.N - i); s.V[i:i + n] += x[:n]; s.duck[max(0, i - int(.05 * SR)):i + len(v)] = under


    def put(s, x, t, g, pan=0., wall=0.):
        """pan −1 … 1, a number or one for each sample; wall: how much of the room"""
        i = int(round(t * SR)); p = np.clip(np.broadcast_to(pan, len(x)), -1, 1); y = np.stack([x * np.sqrt((1 - p) / 2), x * np.sqrt((1 + p) / 2)], 1) * g * 1.414
        if wall: n = len(x) + int(.4 * SR); y = np.pad(y, ((0, n - len(x)), (0, 0))) + np.stack([np.pad(fftconvolve(x, CLUB[:, c]), (0, n))[:n] for c in (0, 1)], 1) * g * wall
        n = min(len(y), s.N - i); s.s[i:i + n] += y[:n]
    def sfx(s, n, t, g): x = raw(f'{s.F}/sfx/{n}.f32'); i = int(round(t * SR)); k = min(len(x), s.N - i); s.s[i:i + k] += x[:k] * g * .6


    def master(s):
        sos = butter(1, 3.2, fs=SR, output='sos'); dk = np.maximum(.26, sosfilt(sos, s.duck, zi=sosfilt_zi(sos) * 1.)[0]); M = s.M * dk[:, None]; V = np.tanh(s.V * 1.15) / 1.15; on = s.duck < .5; print('dB  voice %.1f  under it %.1f  noises %.1f' % (dB(V[on]), dB(M[on]), dB(s.s)))
        X = M + s.s + V; X *= np.clip((s.dur - s.tt) / .08, 0, 1)[:, None]; X *= .7 / np.abs(X).max(); sy.SR = SR; pre = s.A + '/pre.wav'; sy._wr(pre, X[:, 0], X[:, 1]); I0, _ = sy._meas(pre); gain = -14 - I0
        for _ in range(6):
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', f'volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.82:attack=4:release=90:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', s.A + '/mix.wav'], check=True); I, TP = sy._meas(s.A + '/mix.wav'); print('LUFS %.2f  peak %.2f' % (I, TP))
            if abs(I + 14) < .15: break
            gain += -14 - I

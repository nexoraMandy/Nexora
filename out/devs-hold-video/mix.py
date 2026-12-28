"""Som de "Who holds it?": SYNTHWAVE do rádio do site a 120 BPM (a mesma música, com o filtro de agudos aberto nas quedas), os efeitos do site no volume deles e duas falas já gravadas da Mandy.
  BPM=120 node render_station.js SYNTHWAVE 34 audio/m_synth.f32 31     BPM=120 LP=12000 node render_station.js SYNTHWAVE 34 audio/m_bright.f32 31
  node render_sfx.js swell swoosh token wallet chime rise pulse        ffmpeg -i ../../assets/vo/en/{0e5ae4b8,d54c0ecc}.bt1.mp3 -ac 1 -ar 48000 -f f32le audio/{…}.f32
Uso: python3 mix.py → audio/mix.wav (−14 LUFS)."""
import os, subprocess, sys
import numpy as np
from scipy.signal import butter, sosfilt, sosfilt_zi
D = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(D, 'audio')
sys.path.insert(0, os.path.join(D, '..', 'nexora-trio', 'common'))
import synth as sy
SR, DUR = 48000, 29.0
N = int(DUR * SR); tt = np.arange(N) / SR; TARGET = -14.0
f32 = lambda p, ch=2: np.fromfile(os.path.join(A, p), np.float32).astype(np.float64).reshape(-1, ch)      # noqa: E731
i = lambda t: int(round((t if t < 8 else t + 2) * SR))      # script time (film.js): from 8 s on the film runs 2 s later, after the four labels      # noqa: E731


def sweep(x, t0, t1, kind, f0, f1, blk=128):
    a, b = i(t0), min(N, i(t1)); y = x.copy(); zi = None
    for n in range(a, b, blk):
        k = (n - a) / max(1, b - a); sos = butter(2, f0 * (f1 / f0) ** k, btype=kind, fs=SR, output='sos'); seg = x[n:min(b, n + blk)]
        if zi is None: zi = sosfilt_zi(sos)[:, :, None] * seg[0][None, None, :]
        out, zi = sosfilt(sos, seg, axis=0, zi=zi); y[n:n + len(seg)] = out
    return y


soft, bright = (f32(n)[i(.05):][:N] for n in ('m_synth.f32', 'm_bright.f32'))
open_ = np.zeros(N)
for a, b in ((0, 2), (6, 15), (18, 25)): open_[i(a):i(b)] = 1
k = np.ones(480) / 480; open_ = np.convolve(open_, k, 'same')[:, None]
m = soft * (1 - open_) + bright * open_ * 1.12
m = sweep(m, 2, 4, 'highpass', 170, 240); m = sweep(m, 2, 4, 'lowpass', 900, 2600)       # the break: no kick, a veil, her voice
m = sweep(m, 5.5, 6, 'highpass', 60, 1400); m = sweep(m, 11.5, 12, 'highpass', 30, 500); m = sweep(m, 15, 16, 'highpass', 200, 1100); m = sweep(m, 17.5, 18, 'highpass', 80, 1500); m = sweep(m, 19.5, 20, 'highpass', 30, 700)
m = sweep(m, 25, 27, 'highpass', 150, 160); m = sweep(m, 25, 27, 'lowpass', 9000, 300)
g = np.ones(N)
for t0 in (6, 18): g[i(t0 - .125):i(t0)] = .12                                              # a breath right before the drop
g[i(2):i(4)] = .75; g[i(5):i(5.5)] = .72; g[i(25.2):] *= np.clip(1 - (tt[i(25.2):] - 27.2) / 1.75, 0, 1) ** 1.5
g = np.convolve(g, np.ones(240) / 240, 'same'); m *= g[:, None]
SFX = [(0, 'pulse'), (0, 'swell'), (1, 'token'), (1.5, 'wallet'), (2, 'swoosh'), (4, 'pulse'), (4.5, 'token'), (4.75, 'token'), (6, 'pulse'), (6, 'swell'), (7, 'pulse'), (7.5, 'chime'), (8, 'swoosh'), (8.5, 'token'), (9, 'token'), (9.5, 'wallet'), (10, 'swoosh'), (10.5, 'token'), (11, 'pulse'),
       (12, 'pulse'), (12.25, 'token'), (12.5, 'wallet'), (13, 'swoosh'), (14, 'pulse'), (15, 'swoosh'), (16, 'pulse'), (16.5, 'token'), (17, 'wallet'), (18, 'pulse'), (18, 'swell'), (18.5, 'token'), (19, 'chime'), (20, 'pulse'), (20.5, 'token'), (21, 'pulse'), (22, 'wallet'), (24, 'pulse'), (24, 'chime'), (24.5, 'token')]
s = np.zeros((N, 2)); LABELS = [(8, 'token'), (8.5, 'token'), (9, 'token'), (9.5, 'pulse'), (9.5, 'wallet')]
for a, name in [(i(t), n) for t, n in SFX] + [(int(t * SR), n) for t, n in LABELS]:
    x = f32(f'sfx/{name}.f32'); n = min(len(x), N - a); s[a:a + n] += x[:n]
v = np.zeros((N, 2))
for t, name, cut in ((2.5, '0e5ae4b8', None), (5.0, 'd54c0ecc', 1.0)):      # 1.0: the recording goes on with "Not one cent."; the word ends before it
    x = f32(f'{name}.f32', 1)[:, 0]; x = x[:i(cut)] if cut else x; x = x.copy(); x[-960:] *= np.linspace(1, 0, 960); v[i(t):i(t) + len(x)] += x[:, None]
VOZ = 10 ** (float(os.environ.get('VOZ', 7)) / 20)
pre = os.path.join(A, 'pre.wav'); X = m + s + v * VOZ; sc = .7 / np.abs(X).max(); sy.SR = SR; sy._wr(pre, X[:, 0] * sc, X[:, 1] * sc)
I0, _ = sy._meas(pre); gain = TARGET - I0; out = os.path.join(A, 'mix.wav')
for it in range(6):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', f'volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.80:attack=4:release=90:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', out], check=True)
    I, TP = sy._meas(out); print(f'passo {it}: ganho {gain:+.2f} dB -> {I:.2f} LUFS, pico {TP:.2f} dBFS')
    if abs(I - TARGET) < .15 and TP <= -1.0: break
    gain += TARGET - I
os.remove(pre); db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)      # noqa: E731
print('voz − música+efeitos:', [round(db(v[i(a):i(b)] * VOZ) - db((m + s)[i(a):i(b)]), 1) for a, b in ((2.55, 3.85), (5.1, 5.95))], 'dB'); print('música por compasso:', [round(db(m[i(2 * z):i(2 * z + 2)]), 1) for z in range(4)])

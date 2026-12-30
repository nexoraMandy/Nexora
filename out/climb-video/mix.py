"""Som de "One went up the most": a estação CITY POP do rádio do site a 120 BPM, os efeitos do site no volume deles e uma fala já gravada da Mandy ("The dev never sold.").
  BPM=120 LP=12000 node render_station.js "CITY POP" 30 audio/m_cityb.f32 26.5     node render_sfx.js swell swoosh token wallet chime rise pulse
  ffmpeg -i ../../assets/vo/en/d54c0ecc.bt1.mp3 -ac 1 -ar 48000 -f f32le audio/d54c0ecc.f32
Uso: python3 mix.py → audio/mix.wav (−14 LUFS)."""
import os, subprocess, sys
import numpy as np
from scipy.signal import butter, sosfilt, sosfilt_zi
D = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(D, 'audio'); sys.path.insert(0, os.path.join(D, '..', 'nexora-trio', 'common'))
import synth as sy
SR, DUR, TARGET = 48000, 26.0, -14.0; N = int(DUR * SR); tt = np.arange(N) / SR
f32 = lambda p, ch=2: np.fromfile(os.path.join(A, p), np.float32).astype(np.float64).reshape(-1, ch)      # noqa: E731
i = lambda t: int(round(t * SR))      # noqa: E731


def sweep(x, t0, t1, kind, f0, f1, blk=128):
    a, b = i(t0), min(N, i(t1)); y = x.copy(); zi = None
    for n in range(a, b, blk):
        k = (n - a) / max(1, b - a); sos = butter(2, f0 * (f1 / f0) ** k, btype=kind, fs=SR, output='sos'); seg = x[n:min(b, n + blk)]
        if zi is None: zi = sosfilt_zi(sos)[:, :, None] * seg[0][None, None, :]
        out, zi = sosfilt(sos, seg, axis=0, zi=zi); y[n:n + len(seg)] = out
    return y


m = f32('m_cityb.f32')[i(.05):][:N] * 1.75                                                   # this station is quieter than the others: lifted to the level of DEEP HOUSE
m = sweep(m, 0, 3, 'highpass', 190, 170); m = sweep(m, 0, 3, 'lowpass', 1100, 7000)          # opening: a veil that lifts, no kick
m = sweep(m, 4.5, 5, 'highpass', 40, 900)                                                    # the first place on the drop
m = sweep(m, 8, 9, 'highpass', 170, 170); m = sweep(m, 8, 9, 'lowpass', 1500, 1500); m = sweep(m, 9, 10, 'highpass', 170, 1500)       # the white line, the find, a breath
m = sweep(m, 15.5, 16, 'highpass', 40, 700); m = sweep(m, 18, 19, 'highpass', 200, 200); m = sweep(m, 18, 19, 'lowpass', 1600, 2600)   # her voice
m = sweep(m, 21.5, 22, 'highpass', 40, 900); m = sweep(m, 24, 26, 'lowpass', 12000, 500)
g = np.ones(N)
for t0 in (5, 10, 22): g[i(t0 - .12):i(t0)] = .10
g[i(18):i(19)] = .85; g[i(24):] *= np.clip(1 - (tt[i(24):] - 24.2) / 1.7, 0, 1) ** 1.5; g = np.convolve(g, np.ones(240) / 240, 'same'); m *= g[:, None]
SFX = [(0, 'swell'), (.55, 'swoosh'), (1, 'token'), (1.5, 'wallet'), (2.7, 'swoosh'), (3, 'token'), (3.5, 'token'), (4, 'token'), (4.5, 'token'), (5, 'pulse'), (5, 'swell'), (5, 'wallet'), (6, 'pulse'), (6.5, 'wallet'), (7.5, 'swoosh'), (9, 'pulse'), (9, 'chime'),
       (10, 'pulse'), (10, 'swell'), (13, 'pulse'), (13, 'chime'), (14.5, 'token'), (14.75, 'wallet'), (16, 'pulse'), (16.8, 'token'), (17.6, 'swoosh'), (18, 'wallet'), (19, 'wallet'), (20, 'pulse'), (22, 'pulse'), (22, 'swell'), (22.5, 'chime')]
s = np.zeros((N, 2))
for t, name in SFX: x = f32(f'sfx/{name}.f32'); a = i(t); n = min(len(x), N - a); s[a:a + n] += x[:n] * .6
v = np.zeros((N, 2)); x = f32('d54c0ecc.f32', 1)[:i(1.0), 0].copy(); x[-960:] *= np.linspace(1, 0, 960); v[i(18.02):i(18.02) + len(x)] += x[:, None]          # 1.0: the recording goes on with "Not one cent."
VOZ = 10 ** (float(os.environ.get('VOZ', -1)) / 20)
pre = os.path.join(A, 'pre.wav'); X = m + s + v * VOZ; sc = .7 / np.abs(X).max(); sy.SR = SR; sy._wr(pre, X[:, 0] * sc, X[:, 1] * sc)
I0, _ = sy._meas(pre); gain = TARGET - I0; out = os.path.join(A, 'mix.wav')
for it in range(6):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', f'volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.80:attack=4:release=90:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', out], check=True)
    I, TP = sy._meas(out); print(f'passo {it}: ganho {gain:+.2f} dB -> {I:.2f} LUFS, pico {TP:.2f} dBFS')
    if abs(I - TARGET) < .15 and TP <= -1.0: break
    gain += TARGET - I
os.remove(pre); db = lambda x: round(float(20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)), 1)      # noqa: E731
print('voz − música+efeitos:', round(db(v[i(18.05):i(18.95)] * VOZ) - db((m + s)[i(18.05):i(18.95)]), 1), 'dB; música, por compasso:', [db(m[i(2 * z):i(2 * z + 2)]) for z in range(13)], '; efeitos:', [db(s[i(2 * z):i(2 * z + 2)]) for z in range(13)])

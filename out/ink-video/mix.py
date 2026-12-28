"""Som do vídeo da Ink (out/ink-video): a estação DEEP HOUSE do rádio do site a 120 BPM e os efeitos do site no volume deles; sem voz.
  BPM=120 node ../base-video/render_station.js "DEEP HOUSE" 16 audio/house120.f32 13     node render_sfx.js swell swoosh token chime rise pulse
Uso: python3 mix.py → audio/mix.wav (−14 LUFS)."""
import os, subprocess, sys
import numpy as np
from scipy.signal import butter, sosfilt, sosfilt_zi
D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(D, '..', 'nexora-trio', 'common'))
import synth as sy
SR, DUR, BEAT = 48000, 10.0, .5
LANG = 'ink'
N = int(round(DUR * SR)); tt = np.arange(N) / SR
TARGET = float(os.environ.get('LUFS', -14.0))
SFX = [(0.0, 'swell'), (1.0, 'pulse'), (2.2, 'swoosh')] + [(2.5 + .5 * k, 'token') for k in range(8)] + [(5.9, 'rise'), (6.5, 'pulse'), (7.25, 'chime')]


def f32(p):
    return np.fromfile(p, np.float32).astype(np.float64).reshape(-1, 2)


def sweep(x, a, b, kind, f0, f1, blk=128):
    """filtro de 2ª ordem com a frequência indo de f0 a f1 (exponencial) entre as amostras a e b; o estado passa de bloco a bloco"""
    y = x.copy(); zi = None
    for i in range(a, b, blk):
        k = (i - a) / max(1, b - a); f = f0 * (f1 / f0) ** k
        sos = butter(2, f, btype=kind, fs=SR, output='sos')
        seg = x[i:min(b, i + blk)]
        if zi is None: zi = sosfilt_zi(sos)[:, :, None] * seg[0][None, None, :]
        out, zi = sosfilt(sos, seg, axis=0, zi=zi); y[i:i + len(seg)] = out
    return y


mus = f32(os.path.join(D, 'audio', 'house120.f32'))[int(.05 * SR):]
if len(mus) < N: raise SystemExit(f'música curta: {len(mus) / SR:.1f} s < {DUR} s')
m = mus[:N].copy()
m = sweep(m, 0, int(1.0 * SR), 'lowpass', 160, 900); m = sweep(m, int(1.0 * SR), int(2.5 * SR), 'lowpass', 900, 16000)
g = np.ones(N)
a, b = int(.8 * SR), int(1.0 * SR); g[a:b] = np.linspace(1, .3, b - a)  # respiro antes de a gota cair
for t0 in (2.5, 6.5):
    a, b = int((t0 - BEAT) * SR), int(t0 * SR)
    m[a:b] = sweep(m, a, b, 'highpass', 30, 900)[a:b]
a = int(9.3 * SR); m[a:] = sweep(m, a, N, 'lowpass', 16000, 250)[a:]
j = int(9.3 * SR); g[j:] *= np.clip(1 - (tt[j:] - 9.3) / (DUR - 9.3), 0, 1) ** 1.4
m *= g[:, None]

s = np.zeros((N, 2))
for t, name in SFX:
    x = f32(os.path.join(D, 'audio', 'sfx', name + '.f32')); i0 = int(round(t * SR)); n = min(len(x), N - i0)
    if n > 0: s[i0:i0 + n] += x[:n]

L = m[:, 0] + s[:, 0]; R = m[:, 1] + s[:, 1]
A = os.path.join(D, 'audio'); pre = os.path.join(A, f'mix_pre_{LANG}.wav')
pk = max(np.abs(L).max(), np.abs(R).max()); sc = .7 / pk
sy.SR = SR; sy._wr(pre, L * sc, R * sc)
I0, _ = sy._meas(pre); gain = TARGET - I0
out = os.path.join(A, 'mix.wav')
for it in range(6):
    af = f'volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.80:attack=4:release=90:level=disabled,aresample=48000'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', af, '-c:a', 'pcm_s24le', out], check=True)
    I, TP = sy._meas(out)
    print(f'passo {it}: ganho {gain:+.2f} dB -> {I:.2f} LUFS, pico {TP:.2f} dBFS')
    if abs(I - TARGET) < .15 and TP <= -1.0: break
    gain += TARGET - I
os.remove(pre)
db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
mm = m.mean(1)
for t, name in SFX:
    a, b = int(t * SR), int((t + .4) * SR)
    print(f"{name:7s} {t:6.2f}: efeito − música {db(s[a:b].mean(1)) - db(mm[a:b]):+.1f} dB")

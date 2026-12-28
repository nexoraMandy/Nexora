"""Som do vídeo do card (out/ink-card-video): a estação SYNTHWAVE do rádio do site a 120 BPM e os efeitos do site no volume deles; sem voz.
  BPM=120 node ../base-video/render_station.js "SYNTHWAVE" 30 audio/synth120.f32 27     node ../ink-video/render_sfx.js (com os nomes de SFX; ver o README)
Uso: python3 mix.py → audio/mix.wav (−14 LUFS)."""
import os, subprocess, sys
import numpy as np
from scipy.signal import butter, sosfilt, sosfilt_zi
D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(D, '..', 'nexora-trio', 'common'))
import synth as sy
SR, DUR, BEAT = 48000, 24.0, .5
LANG = 'ink'
N = int(round(DUR * SR)); tt = np.arange(N) / SR
TARGET = float(os.environ.get('LUFS', -14.0))
SOFT = {'pulse': .5, 'chime': .55}                     # the two loudest of the site come down here: the music leads
SFX = [(0.0, 'pulse'), (.9, 'swoosh'), (1.35, 'tick'), (2.25, 'blip'), (3.0, 'token'), (3.9, 'swoosh')] + [(t, 'token') for t in (5.0, 6.0, 7.0, 8.5, 9.5)] + [(9.3, 'rise'), (10.0, 'pulse'), (10.05, 'chime'), (11.4, 'swoosh'), (12.75, 'tick'), (13.15, 'swoosh'), (15.45, 'swoosh'), (17.45, 'swoosh'),
       (18.5, 'chime'), (20.9, 'rise'), (21.5, 'pulse'), (22.5, 'chime')]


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


mus = f32(os.path.join(D, 'audio', 'synth120.f32'))[int(.05 * SR):]
if len(mus) < N: raise SystemExit(f'música curta: {len(mus) / SR:.1f} s < {DUR} s')
m = mus[:N].copy()
m = sweep(m, 0, int(1.0 * SR), 'lowpass', 500, 2600); m = sweep(m, int(1.0 * SR), int(4.0 * SR), 'lowpass', 2600, 16000)
g = np.ones(N)
for t0 in (4.0, 10.0, 13.5, 21.5):
    a, b = int((t0 - BEAT) * SR), int(t0 * SR)
    m[a:b] = sweep(m, a, b, 'highpass', 30, 900)[a:b]
a = int(23.0 * SR); m[a:] = sweep(m, a, N, 'lowpass', 16000, 250)[a:]
j = int(23.0 * SR); g[j:] *= np.clip(1 - (tt[j:] - 23.0) / (DUR - 23.0), 0, 1) ** 1.4
m *= g[:, None]

s = np.zeros((N, 2))
for t, name in SFX:
    x = f32(os.path.join(D, 'audio', 'sfx', name + '.f32')); i0 = int(round(t * SR)); n = min(len(x), N - i0)
    if n > 0: s[i0:i0 + n] += x[:n] * SOFT.get(name, 1)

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

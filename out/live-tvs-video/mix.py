"""The sound of the film, all of it from the site: the DEEP HOUSE station of its radio at 120 a minute (out/scan-video/render_station.js), its own effects at their real volume, at the moments when the
page itself played them (rec.js dbg → sounds.json), and two recorded lines of Mandy where the page asked for them. Only filters and levels are ours. → $NXV_WORK/audio/mix.wav (-14 LUFS)"""
import json, os, re, subprocess
import numpy as np
from scipy.signal import butter, sosfilt, sosfilt_zi
W = os.environ['NXV_WORK']; D = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(D + '/../..'); SR = 48000; DUR = 65.0; N = int(DUR * SR); tt = np.arange(N) / SR
f32 = lambda p: np.fromfile(p, np.float32).astype(np.float64).reshape(-1, 2)
def voice(p): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).astype(np.float64)
def sweep(x, t0, t1, kind, f0, f1, blk=128):
    a, b = int(t0 * SR), min(len(x), int(t1 * SR)); y = x.copy(); zi = None
    for i in range(a, b, blk):
        sos = butter(2, f0 * (f1 / f0) ** ((i - a) / max(1, b - a)), btype=kind, fs=SR, output='sos'); seg = x[i:min(b, i + blk)]
        if zi is None: zi = sosfilt_zi(sos)[:, :, None] * seg[0][None, None, :]
        y[i:i + len(seg)], zi = sosfilt(sos, seg, axis=0, zi=zi)
    return y
S = json.load(open(W + '/sounds.json')); SFX = [((t - S['t0']) / 1000, n) for t, n in S['sfx']]
# the music: its first note on the second 2, where the page opens; it opens with the page, holds its breath while the clock runs faster, and comes back whole when our token starts and when the answer arrives
src = f32(W + '/audio/deep.f32')[int(.05 * SR):]; m = np.zeros((N, 2)); a = int(2 * SR); m[a:] = src[:N - a]; rms = np.sqrt(np.mean(m[int(18 * SR):int(28 * SR)] ** 2))
m = sweep(m, 2, 5, 'lowpass', 260, 15000); m = sweep(m, 15.5, 17, 'highpass', 30, 500); m = sweep(m, 29, 31, 'highpass', 40, 1100); m = sweep(m, 46, 50, 'highpass', 30, 1300); m = sweep(m, 61, DUR, 'lowpass', 15000, 300)
g = np.interp(tt, [0, 2, 3.5, 5, 6.5, 15.5, 17, 43, 50, 61.5, 64.6, DUR], [0, .55, .8, .8, .62, .62, 1, .92, 1, .95, 0, 0]); m *= g[:, None]
# Mandy: the two lines, when the page asked for them; the second one stops the first, as on the site; the music goes down while she speaks
vo = np.zeros(N); hp = butter(2, 80, btype='high', fs=SR, output='sos'); first = {}
for t, u in S['vo']: first.setdefault(u, t)
L = sorted((t + .12, u) for u, t in first.items()); duck = np.ones(N)
for k, (t, u) in enumerate(L):
    x = sosfilt(hp, voice(f'{ROOT}/assets/{u}')); env = np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, 'same')); x *= rms * 1.5 / np.sqrt(np.mean(x[env > env.max() * .1] ** 2)); end = t + len(x) / SR
    if k + 1 < len(L) and end > L[k + 1][0]: end = L[k + 1][0] - .05; x = x[:int((end - t) * SR)]; x[-2400:] *= np.linspace(1, 0, 2400)
    i = int(t * SR); vo[i:i + len(x)] += x; duck[(tt > t - .05) & (tt < end)] = .42; print(f'{t:.2f}-{end:.2f} {u}')
v = 1.0; sm = np.empty(N)
for i in range(0, N, 64): v += (duck[i] - v) * (1 - np.exp(-64 / SR / .2)); sm[i:i + 64] = v
m *= sm[:, None]
s = np.zeros((N, 2)); add = [(17, 'swoosh'), (20, 'blip'), (22, 'blip'), (24, 'blip'), (26, 'blip'), (29, 'swoosh'), (31, 'blip'), (34, 'tick'), (34.05, 'swoosh'), (37.5, 'swoosh'), (50, 'pulse'), (57.5, 'rev'), (61.5, 'chime')]
for t, n in SFX + add:
    x = f32(f'{W}/sfxr/audio/sfx/{n}.f32'); i = int(t * SR); k = min(len(x), N - i); s[i:i + k] += x[:k] * (.5 if n == 'pulse' else .8 if n == 'chime' else 1)
x = m + s + vo[:, None]; x *= .7 / np.abs(x).max(); out = W + '/audio/mix.wav'; gain = 0
def meas(p): e = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('Summary')[-1]; return float(re.search(r'I:\s+(-?[\d.]+)', e)[1]), float(re.search(r'Peak:\s+(-?[\d.]+)', e)[1])
for it in range(5):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', f'volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.82:attack=4:release=90:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', out], input=x.astype(np.float32).tobytes(), check=True)
    I, P = meas(out); print(f'{gain:+.2f} dB → {I:.2f} LUFS, peak {P:.2f}')
    if abs(I + 14) < .2: break
    gain += -14 - I
for a, b in [(3, 5), (7, 10), (12, 14), (18, 28), (31, 42), (46, 50), (50, 58)]: q = slice(int(a * SR), int(b * SR)); print(f'{a}-{b}s', *[f'{n} {20 * np.log10(np.sqrt(np.mean(z[q] ** 2)) + 1e-9):.1f}' for n, z in (('music', m), ('voice', vo), ('effects', s))])

"""The sound: two stations of the radio of the site at 120 to the minute (../base-video/render_station.js, its own engine), SYNTHWAVE with the kick of TECHNO under it, and the effects of the
site at their real volume (render_sfx.js). Only filter and gain here: the music waits behind a wall for four beats, holds its breath, and opens when the mark lands.
   NXV_WORK=FOLDER python3 mix.py → $NXV_WORK/mix.wav (−14 LUFS, true peak ≤ −1 dB)"""
import os, re, subprocess
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
D = os.path.dirname(os.path.abspath(__file__)); BV = D + '/../base-video'; W = os.environ['NXV_WORK']; SR = 48000; LEN = 10.0; N = int(LEN * SR); t = np.arange(N) / SR
FX = [(0, 'swell', 1), (0, 'token', 1), (.5, 'token', .7), (1, 'token', 1), (1.5, 'token', 1), (2, 'pulse', .8), (2, 'chime', .6), (2.5, 'swoosh', 1), (4, 'swoosh', 1), (4.5, 'blip', 1.3), (5, 'tick', 1.3), (5.5, 'tick', 1.3), (5.66, 'chime', .5), (6.5, 'swoosh', 1), (7, 'token', 1), (7.25, 'blip', 1.2), (7.5, 'chime', .6)]
os.makedirs(W + '/audio', exist_ok=True); ST = {n: f'{W}/audio/st_{n}.f32' for n in ('SYNTHWAVE', 'TECHNO')}
for n, p in ST.items():
    if not os.path.exists(p): subprocess.run(['node', BV + '/render_station.js', n, '26', p, '23'], check=True, env={**os.environ, 'BPM': '120'})
miss = [n for n in sorted({n for _a, n, _g in FX}) if not os.path.exists(f'{BV}/audio/sfx/{n}.f32')]
if miss: subprocess.run(['node', BV + '/render_sfx.js', *miss], check=True)
f32 = lambda p: np.fromfile(p, np.float32).astype(np.float64).reshape(-1, 2)
cut = lambda n: f32(ST[n])[int((.05 + 2.0) * SR):][:N].copy()                # the first note falls on 0
a = cut('SYNTHWAVE'); air = sosfilt(butter(1, 1800, 'highpass', fs=SR, output='sos'), a, axis=0); m = a + 1.1 * air + .55 * sosfilt(butter(2, 140, 'lowpass', fs=SR, output='sos'), cut('TECHNO'), axis=0); assert len(m) == N
def level(x, amt=.6, win=.09):                                              # the gain follows the music, so that what sounds between two beats is heard
    e = np.sqrt(sosfilt(butter(1, 1 / (2 * np.pi * win), 'lowpass', fs=SR, output='sos'), (x ** 2).mean(1)).clip(1e-12)); g = (np.maximum(e, 4e-3) / e.max()) ** -amt; return x * np.minimum(g, 6)[:, None]
m = level(m); m *= .075 / np.sqrt((m ** 2).mean())
lo = sosfilt(butter(4, 260, 'lowpass', fs=SR, output='sos'), m, axis=0); mid = sosfilt(butter(2, 1100, 'lowpass', fs=SR, output='sos'), m, axis=0)
k = np.clip((t - .9) / .9, 0, 1)[:, None]; wall = (lo * (1 - k) + mid * k) * (.40 + .25 * k); wall *= 1 - np.clip((t - 1.84) / .05, 0, 1)[:, None]
o = np.clip((t - 1.994) / .004, 0, 1)[:, None]; m = wall * (1 - o) + m * o; end = (np.clip((LEN - .02 - t) / .30, 0, 1) ** 1.2)[:, None]; s = np.zeros((N, 2))
for at, n, g in FX: x = f32(f'{BV}/audio/sfx/{n}.f32'); i = int(at * SR); q = min(len(x), N - i); s[i:i + q] += x[:q] * g
x = (m + s) * end; x *= .7 / np.abs(x).max(); pre, out = W + '/pre.wav', W + '/mix.wav'; sf.write(pre, x, SR, subtype='FLOAT')
def meas(p): o = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1]), float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', o)[-1])
G = -14 - meas(pre)[0]
for _ in range(6):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', f'volume={G:.2f}dB,aresample=192000,alimiter=limit=0.80:attack=4:release=90:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', out], check=True); I, P = meas(out)
    if abs(I + 14) < .15: break
    G += -14 - I
os.remove(pre); print(f'{I:.2f} LUFS, peak {P:.2f} dB')

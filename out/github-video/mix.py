"""O som: a narracao, a fala da Mandy, os cliques (efeito do proprio site) e a radio LO-FI do site bem baixinha.
mix.py PASTA_TRABALHO REPO -> PASTA/mix.wav     (lofi.f32 = render_station.js "LO-FI BEATS" 100 ... 97)"""
import sys, json, subprocess, numpy as np, soundfile as sf
D, REPO = sys.argv[1:3]; SR = 48000; T = json.load(open('timeline.json')); I = json.load(open(D + '/info.json')); N = int((T['total'] + .2) * SR)
def up(a, sr): n = int(len(a) * SR / sr); return np.interp(np.arange(n) * sr / SR, np.arange(len(a)), a)
voz = np.zeros(N)
def put(b, a, t, g=1.): i = int(t * SR); a = a[:len(b) - i]; b[i:i + len(a)] += g * a
for l in T['lines']:
    a, sr = sf.read(f"{D}/vo/{l['id']}.wav"); put(voz, up(a, sr), l['a'])
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', REPO + '/assets/vo/pt/81491270.js3.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
man = np.frombuffer(raw, 'f4').astype(float); fala = voz[np.abs(voz) > .01]; put(voz, man, I['mandy'], np.sqrt((fala ** 2).mean()) / np.sqrt((man[np.abs(man) > .01] ** 2).mean()))
mus = np.fromfile(D + '/lofi.f32', 'f4').reshape(-1, 2).astype(float); bar = 4 * 60 / 78; a0, L, x = int(.05 * SR), int(31 * bar * SR), int(.05 * SR)
seg = mus[a0:a0 + L + x].copy(); w = np.linspace(0, 1, x)[:, None]; seg[-x:] *= 1 - w; seg0 = seg.copy(); seg0[:x] *= w; bed = np.zeros((N + L + x, 2)); i = 0
while i < N: bed[i:i + L + x] += seg if i == 0 else seg0; i += L
bed = bed[:N]; r = lambda a: np.sqrt((a ** 2).mean()); bed *= r(fala) / r(bed) * 10 ** (-23 / 20)
env = np.convolve((np.abs(voz) > .006).astype(float), np.ones(SR // 3) / (SR // 3), 'same') if False else None
cl = np.fromfile(REPO + '/out/scan-day-video/audio/sfx/tick.f32', 'f4').reshape(-1, 2).astype(float); fx = np.zeros((N, 2))
for t in I['clicks']: i = int(t * SR); k = min(len(cl), N - i); fx[i:i + k] += cl[:k]
fade = np.ones(N); k = int(2 * SR); fade[-k:] = np.linspace(1, 0, k); fade[:SR] = np.linspace(0, 1, SR)
out = voz[:, None] + bed * fade[:, None] + fx * (r(fala) / max(1e-6, np.abs(cl).max()) * .9); sf.write(D + '/raw.wav', out / max(1, np.abs(out).max()) * .9, SR)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', D + '/raw.wav', '-af', 'loudnorm=I=-15:TP=-1.5:LRA=9', '-ar', '48000', D + '/mix.wav'], check=True); print('mix.wav', round(N / SR, 1), 's')

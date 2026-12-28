"""The voices of the robots, made here at no cost: espeak-ng says the words (GPL program, its output is free to use) and a vocoder of 26 bands makes a tin throat sing them on one note of the score.
A chorus is seven of them, each a hair late and out of tune, spread over the stage.
    NXV_WORK=… python3 tinvoice.py → $NXV_WORK/tin/NAME.wav (stereo, 48 kHz) and robots.json: text, second it starts, second of every word"""
import json, os, re, subprocess, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve, resample_poly
D = os.path.dirname(os.path.abspath(__file__)); W = os.environ['NXV_WORK']; SR = 48000; os.makedirs(W + '/tin', exist_ok=True)
hz = lambda n: 440 * 2 ** ((n - 69) / 12)
# name: (what is said, when, note, how many, words a minute)
SAID = {'money': ('First, the money.', 14.30, 45, 1, 122), 'launch': ('Two seconds later, the launch.', 16.70, 45, 1, 118), 'buys': ('Five thousand, nine hundred and four buys.', 26.70, 38, 7, 142), 'us': ('That was us.', 30.40, 38, 7, 112),
        'ninety': ('Ninety-seven.', 32.55, 45, 1, 96), 'you': ('That was you.', 34.40, 45, 1, 104), 'show': ('New show. Same till.', 38.55, 38, 7, 118), 'ours': ('Seventeen trades were not ours.', 42.60, 38, 7, 126),
        'never': ('We never pay.', 46.55, 41, 4, 112), 'sign': ('We only sign.', 48.60, 41, 4, 112), 'who': ('Who pulls the strings?', 56.45, 38, 7, 108), 'know': ('We do not know.', 64.45, 38, 7, 100)}


def word_times(text, wpm, voice):
    """where each word begins, from the program's own events: every word said after a mark"""
    out = []; p = subprocess.run(['espeak-ng', '-v', voice, '-s', str(wpm), '-p', '22', '-a', '180', '-g', '3', '--stdout', text], capture_output=True, check=True).stdout; open(W + '/tin/_.wav', 'wb').write(p); x, sr = sf.read(W + '/tin/_.wav'); return resample_poly(x, SR, sr)


def vocode(x, f0, seed=0):
    r = np.random.default_rng(seed); n = len(x); t = np.arange(n) / SR; ph = 2 * np.pi * np.cumsum(f0 * (1 + .0025 * np.sin(2 * np.pi * 5.1 * t + seed) + r.normal(0, .002))) / SR if np.ndim(f0) else 2 * np.pi * f0 * (1 + r.normal(0, .003)) * t + r.uniform(0, 6)
    saw = (ph / np.pi) % 2 - 1; pul = np.sign(np.sin(ph) + .55); c = .6 * saw + .5 * pul + .30 * np.sign(np.sin(ph * 2.005)); ns = r.standard_normal(n); c += .10 * ns; E = np.geomspace(110, 8200, 27); y = np.zeros(n)
    x = x + .6 * sosfilt(butter(1, 1800, 'highpass', fs=SR, output='sos'), x)
    for a, b in zip(E, E[1:]):
        s = butter(2, [a, b], 'band', fs=SR, output='sos'); e = np.maximum(0, sosfiltfilt(butter(2, 42, fs=SR, output='sos'), np.abs(sosfilt(s, x)))); y += sosfilt(s, sosfilt(s, c if a < 2300 else .35 * c + .9 * ns)) * e * (1 + (a > 2300) * .8)
    y += .10 * x * np.sin(2 * np.pi * 61 * t) + .16 * sosfilt(butter(2, 1500, 'highpass', fs=SR, output='sos'), x)                                                                                 # a little of the mouth that speaks inside, shaken
    k = np.zeros(int(.05 * SR)); k[0] = 1
    for d, g in ((.00115, .55), (.00197, -.42), (.0031, .34), (.0047, -.24), (.0079, .16)): k[int(d * SR)] += g
    y = fftconvolve(y, k)[:n]; y = sosfilt(butter(2, [170, 6200], 'band', fs=SR, output='sos'), y); y /= np.abs(y).max() + 1e-9; return np.tanh(y * 2.2) / np.tanh(2.2)


if __name__ == '__main__':
    J = {}; from align import align, words; import align as al
    for name, (text, t0, note, k, wpm) in SAID.items():
        x = word_times(text, wpm, 'en-us+m3'); i = np.nonzero(np.abs(x) > .01)[0]; x = x[max(0, i[0] - 200):i[-1] + 2400]; w16 = resample_poly(x, 1, 3).astype(np.float32); al.wav = lambda h, sr=16000: w16
        A, sc, L = align(name, text.replace('-', ' ')); w = words(A); out = np.zeros((len(x) + int(.5 * SR), 2)); r = np.random.default_rng(7)
        for q in range(k):
            y = vocode(x, hz(note + (12 if k > 1 and q in (2, 5) else 0) + (7 if q == 3 and k > 4 else 0)), q + 1); d = int((0 if q == 0 else r.uniform(.004, .040)) * SR); p = 0 if k == 1 else np.linspace(-.85, .85, k)[(q * 3) % k]; g = 1 if q == 0 else .62; out[d:d + len(y), 0] += y * g * np.cos((p + 1) * np.pi / 4) * 1.41; out[d:d + len(y), 1] += y * g * np.sin((p + 1) * np.pi / 4) * 1.41
        out *= .5 / np.abs(out).max(); sf.write(f'{W}/tin/{name}.wav', out, SR, subtype='FLOAT'); e = np.sqrt(np.convolve(out.mean(1) ** 2, np.ones(1600) / 1600, 'same'))[::800]; e = e / e.max()
        ws = [round(a, 3) for a, *_ in w]; n = len(text.split()); hy = text.split(); 
        if len(ws) != n: ws = [ws[0]] + ws[2:] if name == 'ninety' else ws[:n]
        J[name] = dict(t=text, shift=t0, w=ws, d=round(L, 2), e=[round(float(v), 2) for v in e]); print(f'{name:7} {t0:6.2f} → {t0 + L:6.2f}  score {sc:.2f}', ws)
    json.dump(J, open(D + '/robots.json', 'w'), separators=(',', ':'))

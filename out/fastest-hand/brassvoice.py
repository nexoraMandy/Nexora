"""The voice of the dealer, made here at no cost: espeak-ng says the words and a throat of brass repeats them. Not the tin voice of case 013 (seven of them, high, on strings): one voice, low and slow, out of a horn
in a box of glass, with the key of a machine that falls before every word.
    NXV_WORK=… python3 brassvoice.py [test] → $NXV_WORK/brass/NAME.wav (mono, 48 kHz) and robot.json: text, how long, second of every word, how loud (60 a second). test: what a speech recogniser understands of it"""
import json, os, subprocess, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve, resample_poly
D = os.path.dirname(os.path.abspath(__file__)); W = os.environ['NXV_WORK']; SR = 48000; os.makedirs(W + '/brass', exist_ok=True); sys.path.insert(0, D + '/../mandy-3d')
hz = lambda n: 440 * 2 ** ((n - 69) / 12)
# name: [(words, notes of the voice: from, to, words a minute, silence after)…]
SAID = {'mine': [('Mine.', 40, 35, 105, 0)], 'count': [('One thousand', 38, 38, 128, .10), ('and seventy-three.', 39, 33, 122, 0)], 'zero': [('Zero.', 38, 31, 96, 0)], 'read': [('I do not read.', 38, 36, 122, .34), ('I buy.', 40, 33, 100, 0)],
        'too': [('That one, too.', 39, 33, 112, 0)], 'name': [('I do not have', 38, 38, 120, .04), ('that name.', 37, 32, 104, 0)], 'next': [('Next.', 40, 34, 100, 0)]}


def espeak(text, wpm, v):
    subprocess.run(['espeak-ng', '-v', v, '-s', str(wpm), '-p', '30', '-a', '180', '-g', '2', '-w', W + '/brass/_.wav', text], check=True); x, sr = sf.read(W + '/brass/_.wav'); x = resample_poly(x, SR, sr); i = np.nonzero(np.abs(x) > .012)[0]; return x[max(0, i[0] - 300):i[-1] + 1800]


def horn(x, f0, f1, seed=0):
    r = np.random.default_rng(seed); n = len(x); t = np.arange(n) / SR; k = np.linspace(0, 1, n) ** 1.6; f = hz(f0 + (f1 - f0) * k) * (1 + .004 * np.sin(2 * np.pi * 4.3 * t)); ph = 2 * np.pi * np.cumsum(f) / SR; saw = (ph / np.pi) % 2 - 1
    c = saw + .45 * np.sign(np.sin(ph * 2 + .4)) + .5 * ((ph * 1.004 / np.pi) % 2 - 1); ns = r.standard_normal(n); x = x + .9 * sosfilt(butter(1, 1500, 'highpass', fs=SR, output='sos'), x); E = np.geomspace(90, 9000, 33); y = np.zeros(n)
    for a, b in zip(E, E[1:]):
        s = butter(2, [a, b], 'band', fs=SR, output='sos'); e = np.maximum(0, sosfiltfilt(butter(2, 48, fs=SR, output='sos'), np.abs(sosfilt(s, x)))); g = 1.0 if a < 2600 else 1.7; y += sosfilt(s, sosfilt(s, c if a < 2600 else .30 * c + ns)) * e * g
    y = y / (np.abs(y).max() + 1e-9); y = np.tanh(y * 1.8) / np.tanh(1.8)
    for q, g, w in ((390, 1.0, 5), (820, .7, 6), (1650, .55, 6)): y += g * .22 * sosfilt(butter(1, [q * (1 - .5 / w), q * (1 + .5 / w)], 'band', fs=SR, output='sos'), y)          # the bell of the horn rings with it
    d = x / (np.abs(x).max() + 1e-9); y += .26 * sosfilt(butter(2, 1100, 'highpass', fs=SR, output='sos'), d) + .08 * d * np.sin(2 * np.pi * 47 * t)          # the mouth inside, for the words to be understood
    return sosfilt(butter(2, [70, 7600], 'band', fs=SR, output='sos'), y)


def key(seed):
    """the key of the machine that falls before a word"""
    r = np.random.default_rng(seed); n = int(.05 * SR); t = np.arange(n) / SR; y = r.standard_normal(n) * np.exp(-t * 480) * .8; return y + sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in ((2150, .35, 190), (3380, .2, 260), (610, .4, 150)))


def box(y, seed=3):
    """the cabinet round him: near walls of glass, then the room"""
    r = np.random.default_rng(seed); n = int(.9 * SR); t = np.arange(n) / SR; k = r.standard_normal(n) * np.exp(-t * 11) * .030 + r.standard_normal(n) * np.exp(-t * 46) * .055; k[:int(.004 * SR)] = 0; k = sosfilt(butter(2, [260, 5200], 'band', fs=SR, output='sos'), k); k[0] = 1
    for d, g in ((.0031, .30), (.0052, -.22), (.0089, .17), (.0137, .12)): k[int(d * SR)] += g
    return fftconvolve(np.concatenate([y, np.zeros(n)]), k)[:len(y) + int(.7 * SR)]


if __name__ == '__main__':
    import align as al; J = {}; V = os.environ.get('V', 'en-gb+m3')
    for name, P in SAID.items():
        parts, dry = [], []
        for i, (s, a, b, wpm, gap) in enumerate(P): x = espeak(s, wpm, V); parts += [horn(x, a, b, i), np.zeros(int(gap * SR))]; dry += [x, np.zeros(int(gap * SR))]
        y, x = np.concatenate(parts), np.concatenate(dry); text = ' '.join(p[0] for p in P); al.wav = lambda h, sr=16000: resample_poly(x, 1, 3).astype(np.float32); A, sc, L = al.align(name, text.replace(',', '')); w = al.words(A); ws = [a for a, *_ in w]
        if len(ws) > len(text.split()): ws = [q for i, q in enumerate(ws) if w[i][2] != 'THREE']
        lead = int(.05 * SR); y = np.concatenate([np.zeros(lead), y, np.zeros(int(.1 * SR))]) * .8
        for i, q in enumerate(ws): c = key(i + 1); j = max(0, lead + int((q - .045) * SR)); y[j:j + len(c)] += c * .16
        env = np.sqrt(np.convolve(y ** 2, np.ones(1600) / 1600, 'same'))[::800]; y = box(y); y *= .5 / np.abs(y).max(); sf.write(f'{W}/brass/{name}.wav', y, SR, subtype='FLOAT')
        J[name] = dict(t=text, w=[round(q + .05, 3) for q in ws], d=round(L + .05, 2), e=[round(float(v), 2) for v in env / env.max()]); msg = ''
        if len(sys.argv) > 1:
            z = resample_poly(y, 1, 3).astype(np.float32); s = al.ort.InferenceSession(al.M + '/w2v_model_quantized.onnx'); o = s.run(None, {s.get_inputs()[0].name: ((z - z.mean()) / (z.std() + 1e-7))[None]})[0][0].argmax(1); inv = {v: k for k, v in al.EN.items()}; msg = ''.join(inv[c] for i, c in enumerate(o) if c and (i == 0 or c != o[i - 1])).replace('|', ' ')
        print(f'{name:6} {L:5.2f} s', J[name]['w'], msg)
    json.dump(J, open(D + '/robot.json', 'w'), separators=(',', ':'))

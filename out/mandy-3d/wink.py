"""The sound of her wink: seven strings of a concert harp, one after the other, as in the films (recordings of VCSL, public domain, brought by setup.sh; no synthesis)
python3 wink.py FOLDER_OF_THE_HARP OUT.wav"""
import glob, os, re, subprocess, sys, numpy as np
SR = 48000; PC = {n: i for i, n in enumerate('C C# D D# E F F# G G# A A# B'.split())}; NOTES = (61, 64, 67, 70, 73, 76, 82)


def load(p, rate=1.):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2); on = np.argmax(np.abs(x).max(1) > .02 * np.abs(x).max()); x = x[max(0, on - 48):]
    t = np.arange(0, min(len(x) - 2, 3.2 * SR * rate), rate); i = t.astype(int); f = (t - i)[:, None]; return x[i] * (1 - f) + x[i + 1] * f


def harp(folder):
    S = {}
    for p in glob.glob(glob.escape(folder) + '/*_mf*.wav'): m = re.search(r'_([A-G]#?)(\d)_mf', p); S[PC[m[1]] + 12 * (int(m[2]) + 1)] = p
    o = np.zeros((int(2.6 * SR), 2), np.float32)
    for k, n in enumerate(NOTES):
        q = min(S, key=lambda a: abs(a - n)); x = load(S[q], 2 ** ((n - q) / 12)); x = x / np.abs(x).max() * (.62 + .05 * k + (.12 if k == 6 else 0)); a = int(.030 * k * SR); m = min(len(x), len(o) - a); e = np.exp(-np.arange(m) / SR / 1.1)[:, None]; pan = .5 - .16 + .05 * k
        o[a:a + m] += x[:m] * e * np.array([np.cos(pan * np.pi / 2), np.sin(pan * np.pi / 2)]) * 1.2
    o *= np.minimum(1, (len(o) - np.arange(len(o))) / (.5 * SR))[:, None]; return o / np.abs(o).max() * .5


if __name__ == '__main__': subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', sys.argv[2]], input=harp(sys.argv[1]).astype(np.float32).tobytes(), check=True)

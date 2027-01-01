"""The voice of the whale, made here (no recording): rubber that squeaks, air that goes in, a cap, air that leaves, what falls on a hat, and coins. 48 kHz, stereo.   squeak(pitch, seconds, seed) · blow(seconds) · cap() · leave(seconds, pan) · splat() · pf(seconds) · coin(seed, size) · slide(seconds)"""
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; bq = lambda x, k, f, o=2: sosfilt(butter(o, f, k, fs=SR, output='sos'), x, axis=0); T = lambda s: np.arange(int(s * SR)) / SR
def slow(n, hz, seed, k=3):
    """a number that wanders"""
    r = np.random.default_rng(seed); m = int(n / SR * hz) + 4; p = r.normal(0, 1, m); return np.interp(np.arange(n) / SR * hz, np.arange(m), np.convolve(np.pad(p, (k, k), 'edge'), np.hanning(2 * k + 1) / np.hanning(2 * k + 1).sum(), 'valid'))
def rub(f, seed, duty=.16):
    """a finger on a balloon: it sticks and lets go, f times a second, never quite the same"""
    n = len(f); f = f * (1 + .022 * slow(n, 90, seed, 1)); ph = np.cumsum(f) / SR; x = ph % 1; y = np.where(x < duty, x / duty, (1 - x) / (1 - duty)) - .5; y = np.diff(y, prepend=y[0]) * 24; return np.tanh(y * 1.3)
def out(x, a=.006, b=.03): n = len(x); e = np.minimum(1, np.minimum(np.arange(n) / (a * SR), (n - np.arange(n)) / (b * SR))); return x * e
def body(x, *F): return sum(g * bq(x, 'band', (f * .82, f * 1.2), 1) for f, g in F)


def squeak(p=1., s=.26, seed=1):
    t = T(s); u = t / s; f = p * (760 + 620 * np.sin(np.clip(u * 1.25, 0, 1) * np.pi) ** .8 - 190 * u + 60 * np.sin(u * 19)); x = rub(f, seed); g = np.random.default_rng(seed + 50).normal(0, 1, len(t)) * .10; x = body(x + g, (1150 * p, 1.), (2300 * p, .9), (3900, .5)); e = np.sin(np.clip(u * 1.02, 0, 1) * np.pi) ** .5 * (1 - .55 * np.exp(-((u - .46) / .07) ** 2)); return out(x * e) / 1.2
def blow(s=.95, seed=3):
    """he takes more than she does"""
    t = T(s); u = t / s; f = 360 + 980 * u ** 1.5 + 70 * np.sin(t * 42) * u; x = body(rub(f, seed, .12), (900, .8), (1900, 1.), (3300, .6)); stick = (.45 + .55 * (np.sin(2 * np.pi * np.cumsum(17 + 26 * u) / SR) > -.2)); air = bq(np.random.default_rng(seed).normal(0, 1, len(t)), 'band', (1400, 6500)) * .22 * np.sin(np.pi * u) ** .6; return out(x * stick * (.25 + .75 * u) * .8 + air, .05, .03)
def cap(): t = T(.16); r = np.random.default_rng(9); x = np.sin(2 * np.pi * np.cumsum(620 * np.exp(-t * 26) + 130) / SR) * np.exp(-t * 34) * 1.1 + bq(r.normal(0, 1, len(t)), 'band', (1500, 9000)) * np.exp(-t * 130) * .9; return out(x, .0005, .02)
def leave(s, seed=5, dull=0.):
    """the lips of the valve: they flap when the air goes through them, lower and lower as it runs out"""
    t = T(s); u = t / s; n = len(t); w = slow(n, 7, seed); w2 = slow(n, 19, seed + 1); f = (150 - 74 * u) * 2 ** (w * .55 + w2 * .20); flap = np.tanh(rub(f, seed + 2, .30) * 2.2); whistle = body(rub(f * (6 + 2 * np.sin(t * 5)), seed + 3, .2), (1500, 1.), (2900, .6)) * np.clip(slow(n, 5, seed + 4) * 1.2, 0, 1) * (1 - u) * .7; r = np.random.default_rng(seed); air = bq(r.normal(0, 1, n), 'band', (700, 7500)) * (.20 + .5 * np.clip(.5 + .5 * np.sin(2 * np.pi * np.cumsum(f) / SR), 0, 1) ** 2) * .55
    return out(body(flap, (210, .9), (520, 1.), (1250, .9), (2700, .5)) * 1.0 + whistle + air * (1 - .5 * u), .02, .03)
def splat(seed=7): t = T(.42); r = np.random.default_rng(seed); n = r.normal(0, 1, len(t)); x = bq(n, 'band', (180, 1500)) * np.exp(-t * 26) * 1.5 + bq(n, 'high', 2600) * np.exp(-t * 60) * .55 + np.sin(2 * np.pi * np.cumsum(120 * np.exp(-t * 14) + 46) / SR) * np.exp(-t * 17) * 1.1; fl = bq(r.normal(0, 1, len(t)), 'band', (500, 3800)) * np.exp(-((t - .10) / .018) ** 2) * .5 + bq(r.normal(0, 1, len(t)), 'band', (500, 3000)) * np.exp(-((t - .19) / .02) ** 2) * .30; return out(x + fl, .0008, .05)
def pf(s, seed): return leave(s, seed) * np.sin(np.pi * np.clip(T(s) / s, 0, 1)) ** .5 * .55
def coin(seed, size=1.): r = np.random.default_rng(seed); t = T(.5); f0 = r.uniform(3300, 4700) / size ** .5; x = sum(a * np.sin(2 * np.pi * f0 * k * t + r.uniform(0, 6)) * np.exp(-t * d) for k, a, d in ((1, 1., 13), (1.47, .7, 17), (2.09, .6, 24), (2.56, .35, 30), (3.4, .25, 42))); return out(x * .32 + bq(r.normal(0, 1, len(t)), 'high', 5000) * np.exp(-t * 240) * .3, .0004, .1)
def slide(s=.22): t = T(s); r = np.random.default_rng(4); return out(bq(r.normal(0, 1, len(t)), 'band', (420, 2600)) * np.sin(np.pi * t / s) ** .7 * .35, .01, .01)
if __name__ == '__main__':
    import soundfile as sf, sys; L = [squeak(1, .26, 1), squeak(1.05, .2, 2), squeak(1.9, .15, 3), squeak(1.9, .12, 4), blow(), cap(), leave(1.6), splat(), pf(.14, 11), pf(.2, 12), coin(1), coin(2, .7), slide()]; sf.write(sys.argv[1], np.concatenate([np.concatenate([x / max(1e-6, np.abs(x).max()) * .6, np.zeros(SR // 4)]) for x in L]), SR); print([round(float(np.abs(x).max()), 2) for x in L], [round(float(np.sqrt((x ** 2).mean())), 3) for x in L])

"""The instruments, all of them synthesised here (the ones of TODAY'S CLIMBERS, 30/12/2026), and the desk: every bus, the bow to the kick, the echo, the room, -14 LUFS."""
import functools, pathlib, re, subprocess
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
D = pathlib.Path(__file__).resolve().parent; SR = 48000; B = .5; rng = np.random.default_rng(120)
T = lambda d: np.arange(int(d * SR)) / SR; hz = lambda m: 440 * 2 ** ((m - 69) / 12)
flt = lambda x, f, k='low', o=2: sosfilt(butter(o, f, btype=k, fs=SR, output='sos'), x)
def fade(y, a=.002, r=.01):
    n, m = int(a * SR), int(r * SR); y = y.copy(); y[:n] *= (np.linspace(0, 1, n) if y.ndim == 1 else np.linspace(0, 1, n)[:, None]); y[-m:] *= (np.linspace(1, 0, m) if y.ndim == 1 else np.linspace(1, 0, m)[:, None]); return y
def saw(f, d, ph=0.):                                                                  # band-limited: sum of harmonics below 14 kHz
    t = T(d); k = np.arange(1, max(2, min(90, int(14000 / f)))); o = np.zeros(len(t))
    for h in k: o += np.sin(2 * np.pi * h * (f * t + ph)) / h
    return o * .6
def kick(v=1.):
    t = T(.42); f = 47 + 190 * np.exp(-t * 34) + 60 * np.exp(-t * 9); y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7.5); y = np.tanh(y * 2.1) * .82; y[:int(.006 * SR)] += rng.normal(0, .5, int(.006 * SR)) * np.linspace(1, 0, int(.006 * SR)); return fade(y * v, .0005, .05)
def clap():
    t = T(.34); e = sum(np.where(t >= o, np.exp(-(t - o) * 95), 0) for o in (0, .011, .022)) + np.where(t >= .03, np.exp(-(t - .03) * 17), 0) * .8; n = rng.normal(0, 1, (len(t), 2)); return fade(np.stack([flt(n[:, c], [850, 6200], 'band') for c in (0, 1)], 1) * e[:, None] * .5, .001, .05)
def hat(d=.05, hi=7500): t = T(d + .02); return fade(flt(rng.normal(0, 1, len(t)), hi, 'high') * np.exp(-t / d * 4) * .4)
def tom(m, d=.2): t = T(d); return fade(np.sin(2 * np.pi * np.cumsum(hz(m) * (1 + .8 * np.exp(-t * 45))) / SR) * np.exp(-t * 14), .001, .03)
def snare(): t = T(.16); return fade(flt(rng.normal(0, 1, len(t)), [1500, 9000], 'band') * np.exp(-t * 24) * .6 + np.sin(2 * np.pi * 205 * t) * np.exp(-t * 32) * .5)
def bass(m, d):                                                                        # the bouncing one: a sine that is bent by another, and a filtered saw on top
    t = T(d); f = hz(m); mod = np.exp(-t * 16) * 3.4 + .5; y = np.sin(2 * np.pi * f * t + mod * np.sin(2 * np.pi * f * t)) * .8 + flt(saw(f, d), 620) * .5; return fade(np.tanh(y * 1.5) * np.exp(-t * 2.4), .003, .03)
def pluck(m, d=.55, br=1.):
    t = T(d); o = np.zeros((len(t), 2))
    for c, det in ((0, -.06), (1, .06)):
        y = saw(hz(m + det), d, .1 + c * .3) + .5 * saw(hz(m + 12 - det), d, .2); a, b = flt(y, 900), flt(y, 7200); e = np.exp(-t * 13)[:]; o[:, c] = (a * (1 - e) + b * e * br) * np.exp(-t * 6.5) + np.sin(2 * np.pi * hz(m + 24) * t) * np.exp(-t * 20) * .28
    return fade(o * .5, .0015, .04)
def stab(ms, d=.32, cut=5200):
    t = T(d); o = np.zeros((len(t), 2))
    for m in ms:
        for j, det in enumerate((-.13, -.07, 0, .06, .12)): o[:, j % 2] += saw(hz(m + det), d, rng.random()) * .5; o[:, 1 - j % 2] += saw(hz(m + det), d, rng.random()) * .22
    o = np.stack([flt(flt(o[:, c], cut), 180, 'high') for c in (0, 1)], 1); return fade(o * np.exp(-t * 5.5)[:, None] / len(ms) * .85, .002, .06)
def pad(ms, d, a=.3): y = sum(np.stack([flt(saw(hz(m + s * .08), d, rng.random()), 1500) for s in (-1, 1)], 1) for m in ms) / len(ms); return fade(y * .7, a, .35)
def sweep(d, up=True):                                                                 # noise that opens (or closes)
    n = int(d * SR); x = rng.normal(0, 1, (n, 2)); o = np.zeros((n, 2)); blk = 1024; k = np.arange(0, n, blk)
    for i in k:
        q = i / n if up else 1 - i / n; f = 300 * (38 ** q); w = min(n, i + blk + 256) - i; h = np.sin(np.pi * np.clip((np.arange(w) + .5) / 256, 0, .5)) * np.sin(np.pi * np.clip((w - np.arange(w) - .5) / 256, 0, .5)); y = np.stack([flt(x[i:i + w, c], [f * .6, min(f * 1.7, 20000)], 'band') for c in (0, 1)], 1); o[i:i + w] += y * h[:, None]
    q = np.arange(n) / n; return fade(o * ((q if up else 1 - q) ** 1.7)[:, None] * .9, .005, .012)
def boom(d=1.9): t = T(d); y = np.sin(2 * np.pi * np.cumsum(34 + 90 * np.exp(-t * 6)) / SR) * np.exp(-t * 2.3); n = np.stack([flt(rng.normal(0, 1, len(t)), 2600) for _ in (0, 1)], 1) * np.exp(-t * 7)[:, None] * .5; return fade(np.tanh(y * 1.8)[:, None] * .8 + n, .001, .2)
def fall(d=1.7): t = T(d); f = 1250 * (.045 ** (t / d)); ph = 2 * np.pi * np.cumsum(f) / SR; y = np.sin(ph) + .4 * np.sin(2 * ph) + .25 * np.sin(3.01 * ph); return fade(flt(y, 5000) * (1 - t / d) ** .7 * .4, .004, .1)
def deny(): t = T(.3); y = np.sign(np.sin(2 * np.pi * 87.3 * t)) * .6 + np.sign(np.sin(2 * np.pi * 92.5 * t)) * .6; return fade(flt(y, 1900) * np.where((t < .11) | (t > .14), 1, .1) * .55, .001, .05)
def tick(f=2600, d=.03): t = T(d + .02); return fade(np.sin(2 * np.pi * f * t) * np.exp(-t / d * 5) * .5 + flt(rng.normal(0, 1, len(t)), 6000, 'high') * np.exp(-t * 260) * .3, .0004, .006)
def chime(ms, d=1.6): t = T(d); y = sum(np.sin(2 * np.pi * hz(m) * t) * np.exp(-t * (3 + i)) + .35 * np.sin(2 * np.pi * hz(m) * 2.76 * t) * np.exp(-t * 9) for i, m in enumerate(ms)); return fade(y / len(ms) * .8, .001, .1)
def bang(r=1.):                                                                        # a shell far away: the thud, and the air that comes back
    t = T(1.5); y = np.sin(2 * np.pi * np.cumsum(38 + 70 * np.exp(-t * 9)) / SR) * np.exp(-t * 4.2); n = np.stack([flt(rng.normal(0, 1, len(t)), 900 + 900 * r) for _ in (0, 1)], 1) * (np.exp(-t * 9) + .12 * np.exp(-t * 2.4))[:, None]; return fade(np.tanh(y * 1.6)[:, None] * .7 + n * .7, .002, .2)
def crackle(d=1.3, n=90):                                                              # the stars going out
    o = np.zeros((int((d + .05) * SR), 2)); q = flt(rng.normal(0, 1, int(.012 * SR)), 3200, 'high') * np.exp(-T(.012) * 420)
    for x in rng.beta(1.6, 2.2, n): i = int(x * d * SR); p = rng.random(); o[i:i + len(q)] += q[:, None] * rng.uniform(.15, 1.) * np.array([np.sqrt(1 - p), np.sqrt(p)])
    return fade(o * .8, .002, .05)
def whistle(d=1., a=700, b=2300): t = T(d); f = a * (b / a) ** ((t / d) ** .8) * (1 + .012 * np.sin(2 * np.pi * 27 * t)); return fade(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** .7 * .22 + flt(rng.normal(0, 1, len(t)), [1500, 6000], 'band') * (t / d) ** 2 * .10, .02, .03)
def bell(m, d=2.2): t = T(d); f = hz(m); y = np.sin(2 * np.pi * f * t) * np.exp(-t * 2.2) + .5 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 3.4) + .22 * np.sin(2 * np.pi * 3.01 * f * t) * np.exp(-t * 6) + .12 * np.sin(2 * np.pi * 5.4 * f * t) * np.exp(-t * 12); return fade(y * .5, .002, .1)
def heart(v=1.): t = T(.3); return fade(np.sin(2 * np.pi * np.cumsum(44 + 40 * np.exp(-t * 26)) / SR) * np.exp(-t * 13) * v, .001, .05)
for f in ('hat', 'clap', 'snare', 'tom', 'bass', 'pluck', 'tick', 'deny'): globals()[f] = functools.lru_cache(None)(globals()[f])
class Bus:
    def __init__(s, n): s.n, s.x = n, np.zeros((n, 2))
    def add(s, y, beat, g=1., pan=0.):
        i = int(round(beat * B * SR)); y = y if y.ndim == 2 else np.stack([y * np.sqrt((1 - pan) / 2) * 1.414, y * np.sqrt((1 + pan) / 2) * 1.414], 1); n = min(len(y), s.n - i)
        if n > 0 and i >= 0: s.x[i:i + n] += y[:n] * g
class Song:
    def __init__(s, beats):
        s.n = int(beats * B * SR); s.kicks = []
        for b in ('K', 'DR', 'BS', 'LD', 'CH', 'FX', 'RV'): setattr(s, b, Bus(s.n))
    def k(s, b, v=1.): s.K.add(kick(v), b); s.kicks.append((b, v))
    def note(s, m, b, g=.8, d=.55, rv=.4, pan=0.): s.LD.add(pluck(m, d), b, g, pan); s.RV.add(pluck(m, d), b, g * rv)
    def stab(s, ms, b, g=1., d=.4, cut=5200, rv=.5): s.CH.add(stab(tuple(ms), d, cut), b, g); s.RV.add(stab(tuple(ms), d * .7, cut), b, g * rv)
    def roll(s, a, z, g=.4, step=.125):
        n = int(round((z - a) / step)); [s.DR.add(snare(), a + i * step, g * (.2 + .8 * i / n), (-1) ** i * .15) for i in range(n)]
    def groove(s, a, z, chords, lv=2, kick_to=None):   # four on the floor: chords = one root and three notes for each bar
        for b in range(int(a), int(z)):
            r, c = chords[(b - int(a)) // 4 % len(chords)]
            if kick_to is None or b < kick_to: s.k(b)
            s.DR.add(hat(.10, 6000), b + .5, .7, .1); [s.DR.add(hat(.03, 9000), b + q * .25, (.18, .34, .26, .4)[q] * (1 if lv > 1 else .6), (-.35, .3, -.2, .35)[q]) for q in range(4)]
            if (b - int(a)) % 2: s.DR.add(clap(), b, .9)
            [s.BS.add(bass(r + m, l + .06), b + q, .95) for q, m, l in ((.5, 0, .2), (.75, 12, .12))]
            if lv > 2: [s.CH.add(stab(tuple(c), .26, 4200), b + q, .55) for q in ((0, .75) if b % 2 == 0 else (.5,))]
    def finish(s, name, voice=()):
        N = s.n; duck = np.ones(N)
        for b, v in s.kicks: i = int(b * B * SR); n = int(.30 * SR); q = np.arange(n) / n; e = 1 - .78 * v * (1 - q ** .75); j = min(N, i + n); duck[i:j] = np.minimum(duck[i:j], e[:j - i])
        dl = np.zeros((N, 2)); d3 = int(.75 * B * SR)
        for i in range(1, 5): dl[i * d3:, i % 2] += s.LD.x[:N - i * d3].mean(1) * .42 ** i
        ir = rng.normal(0, 1, (int(1.8 * SR), 2)) * np.exp(-T(1.8) * 3.8)[:, None]; ir = np.stack([flt(flt(ir[:, c], 6000), 350, 'high') for c in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0))
        wet = np.stack([fftconvolve(s.RV.x[:, c] + .18 * s.CH.x[:, c] + .12 * s.DR.x[:, c] + .2 * s.LD.x[:, c], ir[:, c])[:N] for c in (0, 1)], 1); air = lambda x, g, f=2200: x + g * np.stack([flt(x[:, c], f, 'high', 1) for c in (0, 1)], 1)
        bed = s.BS.x * .46 + air(s.LD.x, 1.2) * 1.25 + air(dl, .8) * .8 + air(np.stack([flt(s.CH.x[:, c], 260, 'high') for c in (0, 1)], 1), 1.4) * 1.5 + wet * .55; mix = bed * duck[:, None] + s.K.x * .62 + air(s.DR.x, .4) * .85 + s.FX.x * .5
        mix *= .20 / np.sqrt(np.sort((mix ** 2).mean(1))[int(N * .3):].mean()); mix[-int(.6 * SR):] *= np.linspace(1, 0, int(.6 * SR))[:, None] ** 1.5; duc = np.ones(N)
        for y, sec, g in voice:                                                        # she speaks: everything else goes down
            i, n = int(sec * SR), len(y); e = np.zeros(N); e[max(0, i - int(.10 * SR)):i + n + int(.12 * SR)] = 1; e = np.clip(fftconvolve(e, np.hanning(int(.22 * SR)) / np.hanning(int(.22 * SR)).sum(), 'same'), 0, 1); duc = np.minimum(duc, 1 - .62 * e)
        mix = np.tanh(mix * 1.15) / 1.15 * duc[:, None]
        for y, sec, g in voice: i = int(sec * SR); n = min(len(y), N - i); mix[i:i + n] += y[:n, None] * g
        A = D / 'audio'; A.mkdir(exist_ok=True); p = A / f'{name}.f32'; mix.astype(np.float32).tofile(p); gain = 0.
        for it in range(5):
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', '48000', '-i', str(p), '-af', f'volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.84:attack=3:release=70:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', str(A / f'{name}.wav')], check=True)
            e = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(A / f'{name}.wav'), '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1]); P = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', e)[-1])
            if abs(I + 14) < .2: break
            gain += -14 - I
        p.unlink(); lv = [20 * np.log10(np.sqrt((mix[int(b * 4 * B * SR):int((b + 1) * 4 * B * SR)] ** 2).mean()) + 1e-9) for b in range(int(N / SR / B / 4))]; print(name, f'{N / SR:.1f} s, {I} LUFS, peak {P} | level per bar', ' '.join(f'{x:.0f}' for x in lv))

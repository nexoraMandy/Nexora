"""The music, made for this video: 128 BPM, F minor. Every sound is synthesised here.   python3 music.py -> audio/mix.wav (-14 LUFS)
The melody of the bars 2 to 7 is the price of each token (score.json). The voice and the site stay out of the way: everything bows to the kick."""
import json, os, re, subprocess, pathlib
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
D = pathlib.Path(__file__).resolve().parent; S = json.loads((D / 'score.json').read_text()); SR = 48000; B = S['beat']; N = int(S['dur'] * SR); rng = np.random.default_rng(128)
T = lambda d: np.arange(int(d * SR)) / SR; hz = lambda m: 440 * 2 ** ((m - 69) / 12)
flt = lambda x, f, k='low', o=2: sosfilt(butter(o, f, btype=k, fs=SR, output='sos'), x)
class Bus:
    def __init__(s): s.x = np.zeros((N, 2))
    def add(s, y, beat, g=1., pan=0.):
        i = int(round(beat * B * SR)); y = y if y.ndim == 2 else np.stack([y * np.sqrt((1 - pan) / 2) * 1.414, y * np.sqrt((1 + pan) / 2) * 1.414], 1); n = min(len(y), N - i)
        if n > 0: s.x[i:i + n] += y[:n] * g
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

K, DR, BS, LD, CH, FX, RV = (Bus() for _ in range(7)); kicks = []
def k(b, v=1.): K.add(kick(v), b); kicks.append((b, v))
FM, DB, AB, EB = [53, 56, 60, 63], [49, 53, 56, 60], [56, 60, 63, 67], [51, 55, 58, 65]; ROOT = {id(FM): 41, id(DB): 37, id(AB): 44, id(EB): 39}
bar = {2: FM, 3: DB, 4: AB, 5: EB, 6: FM, 7: DB, 8: AB, 9: EB, 10: FM, 11: DB, 14: FM, 15: FM, 16: FM, 17: DB, 18: FM, 19: EB, 20: DB, 21: AB}
up = lambda c, o=12: [m + o for m in c]
# bar 0: three hits and an answer.  bar 1: the title, one word per beat, and the roll
for b, c in ((0, FM), (1, AB), (2, EB)): k(b); FX.add(boom(.9), b, .5); CH.add(stab(up(c), .42), b, 1.15); RV.add(stab(up(c), .3), b, .5); DR.add(clap(), b, .55); LD.add(pluck(c[2] + 24, .6), b, .7)
k(3); CH.add(stab(up(DB), .5), 3, 1.1); DR.add(clap(), 3, .8); [LD.add(pluck(m, .4), 3 + i * .25, .55) for i, m in enumerate((77, 80, 84, 89))]
for i in range(3): k(4 + i, .9); CH.add(stab(up([FM, AB, EB][i]), .4, 3000 + 1500 * i), 4 + i, 1.); BS.add(bass([41, 44, 39][i], .35), 4 + i + .5, .7)
for i in range(16): DR.add(snare(), 4 + i * .25 if i < 12 else 7 + (i - 12) * .125, .12 + .035 * i, (-1) ** i * .15)
FX.add(sweep(4 * B), 4, .55)
# bars 2 to 11: the beat
for b4 in range(2, 12):
    c = bar[b4]; o = b4 * 4; r = ROOT[id(c)]; lv = min(3, (b4 - 2) // 2)
    for i in range(4):
        if not (b4 == 11 and i == 3): k(o + i)
        DR.add(hat(.10, 6000), o + i + .5, .75, .1)
        for q in range(4): DR.add(hat(.03, 9000), o + i + q * .25, (.18, .34, .26, .4)[q] * (1 if lv else .6), (-.35, .3, -.2, .35)[q])
        if i % 2: DR.add(clap(), o + i, .95)
    for q, m, l in ((.5, 0, .2), (.75, 12, .12), (1.5, 0, .2), (2.5, 0, .2), (2.75, 7, .1), (3.25, 12, .12), (3.5, 0, .2)): BS.add(bass(r + m, l + .06), o + q, .95)
    if lv >= 1:
        for q in ((0, 1.5, 2.75) if b4 < 8 else ()): CH.add(stab(up(c), .3), o + q, .62)
    if lv >= 2 and b4 < 8: CH.add(pad(up(c), 4 * B), o, .28)
# the prices: every landing is a note; the highest one rings, the slam is a chord
for t in S['top']:
    s = t['start']; FX.add(boom(1.2), s, .5)
    for j, h in enumerate(t['hops']):
        g = .85 if j != t['peak'] else 1.15; LD.add(pluck(h[4] + 12, .6, 1.15), h[3], g); RV.add(pluck(h[4] + 12, .5), h[3], .45 if j != t['peak'] else .9); DR.add(tom(h[4] - 12, .12), h[3], .35)
        if t['i'] == 0: LD.add(pluck(h[4] + 24, .4), h[3], .3)
    e = t['hops'][-1][3]; FX.add(sweep((t['slam'] - e) * B), e, .4); FX.add(boom(1.4), t['slam'], .75); DR.add(clap(), t['slam'], 1.); c = bar[int(t['slam'] // 4)]; CH.add(stab(up(c), .8), t['slam'], 1.35); RV.add(stab(up(c), .5), t['slam'], .8)
    for i, m in enumerate((0, 2, 3, 2, 3)): LD.add(pluck(up(c, 24)[m], .3), t['slam'] + .75 + i * .25 + (.25 if i > 2 else 0), .42)
for c in S['cards']: LD.add(pluck(c['n'] + 12, .45), c['b'], .7); RV.add(pluck(c['n'] + 12, .4), c['b'], .35); CH.add(stab(up(bar[int(c['b'] // 4)]), .26), c['b'], .85 if c['b'] < 40 else .6)
for i in range(16): m = up(bar[11], 24 if i % 8 < 4 else 36)[i % 4]; LD.add(pluck(m, .3), 44 + i * .25, .3 + .02 * i); DR.add(snare(), 46 + i * .125, .1 + .03 * i) if i < 15 else 0
FX.add(sweep(3.6 * B), 44, .5)
# bars 12 and 13: it holds its breath while the dots are counted
CH.add(pad(up(DB), 4.2 * B, .1), 48, .5); CH.add(pad(up(EB), 3.4 * B, .1), 52, .55)
for i in range(28): LD.add(pluck(65 + 12 * (i // 14) + PENT if (PENT := [0, 3, 5, 7, 10, 12, 15, 12, 10, 7, 5, 3, 5, 7][i % 14]) is not None else 65, .2, .6), 48 + i * .25, .17 + .006 * i, (-1) ** i * .5); DR.add(hat(.02, 9500), 48 + i * .25, .3)
for b in (48, 50, 52, 54): k(b, .55)
FX.add(sweep(3.5 * B), 52, .6)
# bar 14: they fall.  bar 15: what is left
k(56); FX.add(boom(2.6), 56, 1.25); FX.add(fall(), 56, .75); FX.add(sweep(1.6, False), 56, .6); DR.add(clap(), 58, .8); k(59, .8); BS.add(bass(29 + 12, .5), 56, .8)
for i in range(14): DR.add(tom(60 - 2 * i, .16), 56.5 + i * .19, .35 - .015 * i, (-1) ** i * .4)
for b in (60, 61, 62, 63): k(b, .95)
for b in (60, 62): CH.add(stab(up(FM if b == 60 else AB), .5), b, 1.); RV.add(stab(up(FM), .4), b, .5)
DR.add(clap(), 61, .8); DR.add(clap(), 63, .8); [LD.add(pluck(m, .3), 62 + i * .25, .42) for i, m in enumerate((77, 80, 84, 89, 84, 80, 77, 72))]; [BS.add(bass(41, .2), b, .8) for b in (60.5, 61.5, 62.5, 63.5)]
# bars 16 to 19: up is not enough
for b4 in range(16, 20):
    c = bar[b4]; r = ROOT[id(c)]
    for i in range(4):
        if b4 * 4 + i < 78: k(b4 * 4 + i)
        DR.add(hat(.10, 6000), b4 * 4 + i + .5, .7); [DR.add(hat(.03, 9000), b4 * 4 + i + q * .25, .22) for q in range(4)]
        if i % 2: DR.add(clap(), b4 * 4 + i, .9)
        if b4 * 4 + i < 78: BS.add(bass(r, .26), b4 * 4 + i + .5, .95); BS.add(bass(r + 12, .14), b4 * 4 + i + .75, .7)
for b in (64, 65, 66, 67): CH.add(stab(up(FM if b < 67 else DB), .35, 3500), b, .9)
for x in S['rej']: LD.add(pluck(89 if x['b'] == 68 else 84, .7), x['b'], .9); RV.add(pluck(89, .5), x['b'], .6); CH.add(stab(up(DB), .3), x['b'], .8); FX.add(deny(), x['x'], 1.); FX.add(boom(.9), x['x'], .7); DR.add(clap(), x['x'], .7)
for i in range(16): DR.add(snare(), 78 + i * .125, .12 + .04 * i)
FX.add(sweep(2 * B), 78, .6)
# the end
for b, c in ((80, DB), (81, EB), (82, AB), (84, AB)): k(b); FX.add(boom(1.6), b, .7 if b < 84 else 1.1); CH.add(stab(up(c), .5 if b < 84 else 1.8, 5200), b, 1.25); RV.add(stab(up(c), .5), b, .9); DR.add(clap(), b, .8)
k(83, .7); DR.add(clap(), 83, .7); [BS.add(bass(ROOT[id(c)], .3), b, .8) for b, c in ((80.5, DB), (81.5, EB), (82.5, AB), (83.5, AB))]
CH.add(pad(up(AB), 4.4 * B, .02), 84, .6); BS.add(bass(32 + 12, 1.6), 84, .7); [LD.add(pluck(m, .9), 84 + i * .5, .5 - .06 * i) for i, m in enumerate((80, 84, 87, 92, 96))]; [RV.add(pluck(m, .9), 84 + i * .5, .5) for i, m in enumerate((80, 84, 87, 92, 96))]

duck = np.ones(N)
for b, v in kicks: i = int(b * B * SR); n = int(.30 * SR); q = np.arange(n) / n; e = 1 - .78 * v * (1 - q ** .75); j = min(N, i + n); duck[i:j] = np.minimum(duck[i:j], e[:j - i])
dl = np.zeros((N, 2)); d3 = int(.75 * B * SR)
for i in range(1, 5): dl[i * d3:, i % 2] += LD.x[:N - i * d3].mean(1) * .42 ** i
ir = rng.normal(0, 1, (int(1.5 * SR), 2)) * np.exp(-T(1.5) * 4.2)[:, None]; ir = np.stack([flt(flt(ir[:, c], 6000), 350, 'high') for c in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0))
wet = np.stack([fftconvolve(RV.x[:, c] + .18 * CH.x[:, c] + .12 * DR.x[:, c] + .2 * LD.x[:, c], ir[:, c])[:N] for c in (0, 1)], 1)
air = lambda x, g, f=2200: x + g * np.stack([flt(x[:, c], f, 'high', 1) for c in (0, 1)], 1)       # most people will hear it on a phone: the notes and the claps have to carry it, not the bass
bed = BS.x * .46 + air(LD.x, 1.2) * 1.25 + air(dl, .8) * .8 + air(np.stack([flt(CH.x[:, c], 260, 'high') for c in (0, 1)], 1), 1.4) * 1.5 + wet * .55
mus = bed * duck[:, None] + K.x * .62 + air(DR.x, .4) * .85 + FX.x * .5
mus *= .20 / np.sqrt((mus[int(8 * B * SR):int(44 * B * SR)] ** 2).mean())
# the voice, and the music that steps back for it
vo = np.zeros((N, 2)); side = np.ones(N)
for name, b in S['voice']:
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(D / 'vo' / f'{name}.mp3'), '-f', 'f32le', '-ac', '1', '-ar', '48000', '-'], capture_output=True, check=True).stdout, np.float32).astype(float)
    if name == 'flag': x = x[:int(1.50 * SR)]
    on = np.where(np.abs(x) > .02)[0]; x = fade(x[max(0, on[0] - 700):on[-1] + 2600], .004, .04); x = flt(x, 110, 'high'); x = x + .9 * flt(x, 1800, 'high', 1); x = np.tanh(x / np.sqrt(np.mean(x[np.abs(x) > .01] ** 2)) * .42) / .42 * .185; i = int(b * B * SR); n = min(len(x), N - i); vo[i:i + n] += x[:n, None]; a, z = max(0, i - int(.05 * SR)), min(N, i + n + int(.12 * SR)); side[a:z] = .36 if name in ('enough', 'flag') else .5
    print(f'{name:8s} {b * B:6.2f} -> {b * B + n / SR:6.2f} s')
side = fftconvolve(side - 1, np.hanning(int(.12 * SR)) / np.hanning(int(.12 * SR)).sum(), 'same') + 1
vw = np.stack([fftconvolve(vo[:, c], ir[:, c])[:N] for c in (0, 1)], 1); mix = mus * side[:, None] + vo + vw * .08
mix[-int(.5 * SR):] *= np.linspace(1, 0, int(.5 * SR))[:, None] ** 1.5; mix = np.tanh(mix * 1.15) / 1.15
A = D / 'audio'; A.mkdir(exist_ok=True); mix.astype(np.float32).tofile(A / 'pre.f32'); (vo).astype(np.float32).tofile(A / 'vo.f32')
gain = 0.
for it in range(5):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', '48000', '-i', str(A / 'pre.f32'), '-af', f'volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.84:attack=3:release=70:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', str(A / 'mix.wav')], check=True)
    e = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(A / 'mix.wav'), '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1]); P = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', e)[-1]); print(f'{gain:+.2f} dB -> {I} LUFS, peak {P}')
    if abs(I + 14) < .2: break
    gain += -14 - I
m = np.abs(mix).mean(1); print('level per bar', ' '.join(f'{20 * np.log10(np.sqrt((mix[int(b * 4 * B * SR):int((b + 1) * 4 * B * SR)] ** 2).mean()) + 1e-9):.0f}' for b in range(22)))

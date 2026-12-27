#!/usr/bin/env python3
"""The sound of the film: original music (120 BPM, D minor; the five notes of NEXORA, A D E F A, are the five bubbles of the opening and come back at the end) and one sound for every thing that moves.
   python3 score.py → audio/mix.wav (48 kHz, −14 LUFS). The climbs are heard: the notes under each one are its real price. Every dot of the filter has its tick, at the second the film gives it (data/hits.json).
   In the office plays the band of the MANDY FILES page (assets/band) and the noises are the ones of that page (foley.js). Site effects at the volume of the site: render_sfx.js. Her voice: cues.track()."""
import json, os, subprocess, tempfile, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
import cues
SR, B = 48000, .5; HERE = os.path.dirname(os.path.abspath(__file__)); END = cues.END; N = int(END * SR); rng = np.random.default_rng(7)
A = os.path.join(HERE, 'audio'); os.makedirs(A, exist_ok=True)
def bus(): return np.zeros((N, 2))
def put(b, t, x, g=1., pan=0.):
    i = int(round(t * SR)); x = x if x.ndim == 2 else np.stack([x * np.cos((pan + 1) * np.pi / 4), x * np.sin((pan + 1) * np.pi / 4)], 1) * 1.2
    if i < 0: x = x[-i:]; i = 0
    n = min(len(x), N - i)
    if n > 0: b[i:i + n] += x[:n] * g
def filt(x, kind, f, o=2): return sosfilt(butter(o, f, kind, fs=SR, output='sos'), x, axis=0)
def T(d): return np.arange(int(d * SR)) / SR
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def kick(d=.42, f0=165, f1=46, k=1.): t = T(d); ph = 2 * np.pi * (f1 * t + (f0 - f1) * .030 * (1 - np.exp(-t / .030))); return np.tanh(1.5 * np.sin(ph) * np.exp(-t / .15)) * k + filt(rng.normal(size=len(t)), 'high', 3000) * np.exp(-t / .003) * .10
def snap(): t = T(.22); n = filt(filt(rng.normal(size=len(t)), 'high', 1300), 'low', 5200); e = sum(np.where(t >= o, np.exp(-np.maximum(0, t - o) / w), 0) * a for o, w, a in ((0, .003, .5), (.009, .003, .6), (.019, .028, 1.))); return n * e * .62
def clap(): t = T(.30); n = filt(filt(rng.normal(size=len(t)), 'high', 900), 'low', 7500); e = sum(np.where(t >= o, np.exp(-np.maximum(0, t - o) / w), 0) * a for o, w, a in ((0, .006, .7), (.011, .006, .7), (.023, .06, 1.))); return n * e * .5
def hat(d=.035): t = T(d * 5); return filt(rng.normal(size=len(t)), 'high', 8500, 4) * np.exp(-t / d) * .5
def shaker(): t = T(.08); return filt(rng.normal(size=len(t)), 'band', (5200, 11000)) * np.minimum(1, t / .012) * np.exp(-t / .022) * .5
def tom(f=70, d=.9): t = T(d); return np.sin(2 * np.pi * (f * t + f * .9 * .05 * (1 - np.exp(-t / .05)))) * np.exp(-t / (d * .28))
def boom(f=38, d=2.6): t = T(d); return np.tanh(1.7 * np.sin(2 * np.pi * (f * t + f * 1.6 * .09 * (1 - np.exp(-t / .09)))) * np.exp(-t / (d * .27))) + filt(rng.normal(size=len(t)), 'low', 420) * np.exp(-t / .10) * .8
def pluck(m, d=.5, br=1.): t = T(d); f = hz(m); return np.sin(2 * np.pi * f * t + br * 1.9 * np.exp(-t / .045) * np.sin(2 * np.pi * 2 * f * t) + .5 * br * np.exp(-t / .012) * np.sin(2 * np.pi * 7 * f * t)) * np.minimum(1, t / .0015) * np.exp(-t / (d * .30)) * np.minimum(1, (d - t) / .02)
def bass(m, d): t = T(d); f = hz(m); e = np.minimum(1, t / .006) * np.minimum(1, np.maximum(0, d - t) / .03) * (.55 + .45 * np.exp(-t / .12)); return np.tanh(1.25 * (np.sin(2 * np.pi * f * t) + .30 * np.sin(4 * np.pi * f * t) + .10 * np.sin(6 * np.pi * f * t))) * e
def pad(ms, d, lo=300, hi=1500, at=.4, rl=.6):
    t = T(d + rl); o = np.zeros((len(t), 2))
    for m in ms:
        for k, c in enumerate((-9, -4, 0, 5, 8)):
            f = hz(m) * 2 ** (c / 1200); s = 2 * ((f * t + rng.random()) % 1) - 1; p = (k - 2) / 2.6; o[:, 0] += s * (1 - p) * .5; o[:, 1] += s * (1 + p) * .5
    a, b = filt(o, 'low', lo, 2), filt(o, 'low', hi, 2); w = np.clip(t / d, 0, 1)[:, None] ** 1.4; e = (np.clip(t / at, 0, 1) * np.clip((d + rl - t) / rl, 0, 1))[:, None]; return (a * (1 - w) + b * w) * e / (len(ms) * 2.4)
def noise(d, up=True, f=(500, 9000)):
    n = rng.normal(size=(int(d * SR), 2)); t = np.linspace(0, 1, len(n)); o = np.zeros_like(n); K = 14
    for i in range(K): c = f[0] * (f[1] / f[0]) ** ((i + .5) / K); w = np.exp(-(((t if up else 1 - t) - (i + .5) / K) * K / 1.5) ** 2); o += filt(n, 'band', (c * .75, min(c * 1.33, 22000))) * w[:, None]
    e = t ** 2.2 if up else np.minimum(1, t / .06) * (1 - t) ** 2; return o * e[:, None]
# ---- played by hand: piano and mallets through FluidSynth
def play(notes, prog, gain=.8):
    import struct
    ev = [];
    for t, m, d, v in notes: ev += [(t, 1, m, v), (t + d, 0, m, 0)]
    ev.sort(key=lambda e: (e[0], e[1])); tk = 960; vl = lambda n: bytes([(n >> 7 & 127) | 128, n & 127]) if n > 127 and n < 16384 else bytes([n]) if n < 128 else bytes([(n >> 14 & 127) | 128, (n >> 7 & 127) | 128, n & 127])
    d = b'\x00\xc0' + bytes([prog]) + b'\x00\xb0\x5b\x00' + b'\x00\xb0\x5d\x00'; last = 0
    for t, on, m, v in ev: k = int(round(t * 2 * tk)); d += vl(k - last) + bytes([0x90 if on else 0x80, m, v]); last = k
    d += b'\x00\xff\x2f\x00'; mid = b'MThd' + struct.pack('>IHHH', 6, 0, 1, tk) + b'MTrk' + struct.pack('>I', len(d) + 7) + b'\x00\xff\x51\x03' + (500000).to_bytes(3, 'big') + d
    f = tempfile.mktemp('.mid'); open(f, 'wb').write(mid); w = f + '.wav'; subprocess.run(['fluidsynth', '-ni', '-q', '-R', '0', '-C', '0', '-g', str(gain), '-r', str(SR), '-F', w, '/usr/share/sounds/sf3/MuseScore_General.sf3' if os.path.exists('/usr/share/sounds/sf3/MuseScore_General.sf3') else '/usr/share/sounds/sf3/MuseScore_General_Lite.sf3', f], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    x, _ = sf.read(w); os.remove(f); os.remove(w); o = bus(); n = min(N, len(x)); o[:n] = x[:n]; return o
Hh = json.load(open(HERE + '/data/hits.json')); FILM = json.load(open(HERE + '/data/film.json')); TK = {x['sym']: x for x in FILM['tokens']}
dr, bs, mu, pn, fx, wet, rm = (bus() for _ in range(7))                         # drums, bass, melody, piano, effects, what goes to the room, the band of the office
CH = {'Dm': (38, (62, 65, 69, 72, 76)), 'Bb': (34, (62, 65, 69, 70, 77)), 'F': (41, (60, 64, 67, 69, 77)), 'C': (36, (60, 62, 64, 67, 76)), 'Gm': (31, (62, 65, 70, 74, 77)), 'A': (33, (61, 64, 67, 69, 76))}
duck = np.ones(N); SC = [m for m in range(38, 110) if m % 12 in (2, 5, 7, 9, 0)]      # D minor, five notes
near = lambda m: min(SC, key=lambda x: abs(x - m))
def K(t, g=1.):
    put(dr, t, kick(), .66 * g); i = int(t * SR); n = int(.24 * SR); e = 1 - .62 * g * (1 - np.linspace(0, 1, n) ** .7); j = min(N, i + n)
    if j > i: duck[i:j] = np.minimum(duck[i:j], e[:j - i])
def both(b, t, x, g, w, pan=0.): put(b, t, x, g, pan); put(wet, t, x, w, -pan)
def groove(t0, t1, lv, prog=('Dm', 'Bb', 'F', 'C'), off=0, mel=1.):               # 1 plucks + soft kick · 2 + bass and snaps · 3 + hats · 4 + claps and stabs
    for b in np.arange(0, round((t1 - t0) / B)):
        t = t0 + b * B; r, ch = CH[prog[int((b + off) // 4) % len(prog)]]; k = int(b % 4); K(t, .62 if lv == 1 else 1.)
        if k in (1, 3): both(dr, t, snap(), .52 if lv < 4 else .42, .20); lv >= 4 and both(dr, t, clap(), .46, .16)
        if lv >= 2:
            for o, d, g in ((.5, .42, 1.),) if k != 3 else ((.5, .20, 1.), (.75, .20, .8)): put(bs, t + o * B, bass(r, d * B), .52 * g)
            if k == 0: put(bs, t, bass(r, .40 * B), .36)
        if lv >= 3:
            for o in (0, .25, .5, .75): put(dr, t + o * B + (.006 if o in (.25, .75) else 0), shaker(), .20 if o != .5 else .34, .3)
            put(dr, t + .5 * B, hat(.030), .16, -.2)
        PT = (0, 2, 4, 1, 3, 2, 4, 1); s = int(b * 2)
        for h in (0, 1):
            m = ch[PT[(s + h) % 8]] + (12 if (s + h) % 8 in (2, 6) else 0); x = pluck(m, .55, .7 if lv < 3 else 1.); p = .5 * (-1) ** (s + h); mel and (put(mu, t + h * .5 * B, x, .185 * mel, p), put(wet, t + h * .5 * B, x, .085 * mel, -p), put(mu, t + (h * .5 + .75) * B, x, .030 * mel, -p))
        if lv >= 4 and k in (0, 2): put(mu, t + (.75 * B if k == 2 else 0), pad(ch, .16, 900, 3200, .004, .12), .34)
        if k == 0: L = min(4 * B, t1 - t); put(mu, t, pad(ch[:4], L, 260, 620 + 260 * lv, .12, .3), .40 + .06 * lv)
def hit(t, g=1., big=False): both(fx, t, boom(40 if big else 46, 2.8 if big else 1.6), .62 * g, .06 * g); both(fx, t, clap(), .30 * g, .34 * g)
def up(t0, t1, g=.10): put(fx, t0, noise(t1 - t0), g)
def whoosh(t, g=.10, d=.4): put(fx, t - .05, noise(d, False, (300, 6500)), g)
SX = {}
def raw(n): 
    if n not in SX: SX[n] = np.fromfile(f'{A}/sfx/{n}.f32', '<f4').reshape(-1, 2).astype(float)
    return SX[n]
def site(n, t, g=1., pan=0., w=0.): x = raw(n); x = x * [1 - max(0, pan), 1 + min(0, pan)]; put(fx, t, x, g); w and put(wet, t, x, w)
def foley(n, t, pk, pan=0., w=.0, sp=1.):                                       # a noise of the office, brought to a level that can be heard on a phone
    x = raw('n_' + n)[int(.02 * SR):]; x = x / np.abs(x).max() * pk; q = np.arange(0, len(x) - 1, sp); x = np.stack([np.interp(q, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1) if sp != 1 else x; put(rm, t, x * [1 - max(0, pan) * .7, 1 + min(0, pan) * .7]); w and put(wet, t, x, w)
piano, mal = [], []
def th(t, st, v=80, last=1.2, o=0, to=None): [(piano if to is None else to).append((t + i * st, m + o, last if i == 4 else st * 1.7, min(127, v + i * 5))) for i, m in enumerate((69, 74, 76, 77, 81))]
def chord(t, name, d, v=60): r, ch = CH[name]; piano.append((t, r + 12, d, v)); [piano.append((t + i * .012, m, d, v - 6 + i)) for i, m in enumerate(ch[:4])]
def clang(t, f=900, g=.2, d=.5, pan=0.):                                         # a thin metal bar
    q = T(d); x = sum(a * np.sin(2 * np.pi * f * k * q) * np.exp(-q / (d * w)) for k, a, w in ((1, 1, .34), (2.76, .6, .2), (5.4, .35, .1), (8.9, .2, .05))); both(fx, t, x * np.minimum(1, q / .001), g, g * .7, pan)
def fall(t, d, f0, f1, g=.2): q = T(d); ph = 2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (q / d)) / SR; put(fx, t, np.sin(ph) * np.minimum(1, q / .02) * np.minimum(1, (d - q) / .03), g)

# ==== 0 · her hand opens: five bubbles, five notes
foley('torch', .02, .30, -.4); site('swell', .0, .9); put(mu, 0, pad(CH['Dm'][1], 2.2, 260, 900, .01, .6), .55); put(fx, 0, tom(64, 1.), .5); up(.35, 1.0, .06)
for i, m in enumerate((69, 74, 76, 77, 81)):
    t = 1.0 + i * .25; both(mu, t, pluck(m, .9, 1.3), .30, .24, -.3 + .15 * i); piano.append((t, m, .5 if i < 4 else 1.8, 88 + 5 * i)); site('token', t, .30, -.2 + .15 * i); K(t, .55 if i % 2 else .85)
hit(2.0, .55); groove(2.0, 3.5, 2); up(2.9, 4.0, .13); whoosh(3.45, .12, .55)
# ==== 4 · the climbs: every sixteenth is the real price
def climb(sym, a, pk, z, nx, base):
    s = TK[sym]['s']; X = np.array([q[0] for q in s]); Y = np.log([q[1] for q in s]); im = int(np.argmax(Y)); up_ = X[im]; lo, hi = Y.min(), Y[im]
    note = lambda v: near(base + 24 * (v - lo) / (hi - lo))
    for t in np.arange(a + .125, pk - .02, .125): u = up_ * (1 - (1 - np.clip((t - a - .12) / (pk - a - .12), 0, 1)) ** 1.7); k = (t - a) / (pk - a); both(mu, t, pluck(note(np.interp(u, X, Y)), .30, 1.2), .16 + .14 * k, .10 + .08 * k, -.6 + 1.0 * k)
    site('chime', pk, .30); hit(pk, .55); both(mu, pk, pluck(note(hi) + 12, 1.2, 1.4), .26, .24); put(fx, pk - .45, noise(.45), .10)
    e = z - (.55 if nx else .5)
    for t in np.arange(pk + .35, e, .25): u = (t - pk - .22) / (e - pk - .22); u = u ** 3 * (u * (6 * u - 15) + 10); both(mu, t, pluck(note(np.interp(up_ + (1 - up_) * u, X, Y)), .35, .8), .11, .12, .5)
    whoosh(z - .16, .12, .5)
hit(4.0, .8, True); groove(4.0, 8.0, 2, mel=.45); climb('$PRISM', 4.0, 5.5, 8.0, 1, 62)
hit(8.0, .5); groove(8.0, 10.5, 3, ('F', 'C'), mel=.45); climb('$SORI', 8.0, 8.75, 10.5, 1, 62); hit(10.5, .5); groove(10.5, 13.0, 3, ('Gm', 'Bb'), mel=.45); climb('$NTR', 10.5, 11.3, 13.0, 0, 64)
# the five side by side: they grow, then come down to where they are now
hit(13.0, .7, True); groove(13.0, 17.0, 4, ('Dm', 'Bb'))
for i, m in enumerate((81, 77, 76, 74, 69)): t = 13.25 + i * .125; both(mu, t, pluck(m, .7, 1.3), .24, .18, -.6 + .3 * i); put(dr, t, tom(150 - 14 * i, .3), .16, -.6 + .3 * i)
for i in range(5): [both(mu, 14.62 + i * .06 + j * .125, pluck(near(86 - 3 * i - 3 * j), .25, .7), .07, .07, -.6 + .3 * i) for j in range(6)]
put(fx, 16.85, noise(.7, False, (200, 5000)), .11); both(fx, 17.5, tom(48, 1.2), .5, .2)
# ==== 17.6 · the filter comes up out of the floor
for i, t in enumerate((17.9, 18.15, 18.40, 18.65)): clang(t + .12, (430, 520, 620, 740)[i], .13, .8, -.5 + .3 * i); both(fx, t + .12, tom((58, 65, 72, 80)[i], .6), .42, .10, -.4 + .25 * i); put(fx, t - .02, noise(.16), .05)
both(mu, 19.0, pad((62, 69, 74, 77), 1.2, 500, 2200, .02, .9), .20, .2); site('wallet', 19.0, .34, .5)
put(mu, 17.6, pad((50, 57, 62), 4.2, 160, 520, .6, .3), .55)
for i, t in enumerate(np.arange(18.0, 22.0, .25)): put(bs, t, bass(38, .19), .24 + .012 * i); i % 2 == 0 and K(t, .45)
for i, t in enumerate(Hh['arrive']): put(dr, t, pluck(86 + (i * 7) % 12, .05, 1.6), .035 + .02 * (i % 3), .9 * np.sin(i * 1.7) * .6 - .4)          # 576 of them
for i in range(14): put(dr, 19.4 + 1.45 * (i / 14) ** .8, hat(.012), .05 + .012 * i, -.4)
hit(20.86, .75); both(mu, 20.86, pluck(74, .9, 1.4), .22, .2, -.4); up(21.2, 22.0, .07)
# the gates: named one by one, and every token that is turned away falls with a pebble
for i, t in enumerate(np.arange(22.0, 27.0, .5)): K(t, .95); put(dr, t + .25, hat(.030), .20, -.2); [put(dr, t + o, shaker(), .22 + .01 * i, .3) for o in (.125, .375)]; i % 2 and both(dr, t, snap(), .5, .2)
for i, t in enumerate(np.arange(22.0, 27.0, .25)): r = (38, 38, 34, 34, 31, 33)[min(5, int((t - 22) / .9))]; put(bs, t, bass(r + (12 if i % 4 == 3 else 0), .2), .42)
for t, n, d in ((22.0, 'Dm', 1.4), (23.4, 'Bb', 1.4), (24.8, 'Gm', 1.1), (25.9, 'A', 1.15)): put(mu, t, pad(CH[n][1][:4], d, 300, 1500, .03, .2), .42)
for i, t in enumerate((22.0, 22.66, 23.40, 24.30)): hit(t, .55); clang(t, (330, 294, 262, 220)[i], .16, .7, -.5 + .3 * i); q = T(.32); put(fx, t, filt(np.sign(np.sin(2 * np.pi * 55 * q)) * np.exp(-q / .12), 'low', 700), .22)
for i, (t, g) in enumerate(Hh['gate']): i % 2 == 0 and put(dr, t, filt(rng.normal(size=1200), 'band', (2600 - 300 * g, 6000)) * np.exp(-np.arange(1200) / 190), .10, -.5 + .3 * g)
peb = [filt(rng.normal(size=2600), 'band', (260 + 60 * k, 1300 + 160 * k)) * np.exp(-np.arange(2600) / (330 + 40 * k)) for k in range(6)]
for i, (t, g) in enumerate(Hh['land']): put(dr, t, peb[i % 6], .15 if t < 27.1 else .06, -.6 + .32 * g)
for i, t in enumerate(Hh['in']): both(mu, t, pluck((74, 77, 81, 84, 86, 89, 93)[(i * 3) % 7], .5, .8), .085 if t < 27.2 else .05, .10, .55)                                 # 61 went in
put(fx, 26.8, noise(.62), .17)
# 515 · never got in · 61
hit(27.42, 1.15, True); both(fx, 27.42, tom(41, 1.8), .55, .2); put(mu, 27.42, pad((38, 50, 57, 62, 65), 1.5, 180, 700, .01, .5), .7)
for i in range(12): put(dr, 28.24 + i * .022, pluck(62, .05, 1.5), .06)
K(28.24, .8); both(fx, 28.75, clap(), .3, .3); site('chime', 28.75, .34, .4); [both(mu, 28.75 + i * .05, pluck(m, 1.0, 1.2), .15, .16, .5) for i, m in enumerate((69, 72, 77, 81))]; put(mu, 28.75, pad(CH['F'][1][:4], 1.0, 400, 2600, .02, .3), .35)
up(28.9, 30.0, .20); put(fx, 29.45, noise(.55), .16)
# ==== 30 · the map of the site: 61 bubbles, and the radar that never stops
hit(30.0, .95, True); groove(30.0, 33.5, 4)
for i in range(61): t = 30.05 + i * .016; put(mu, t, pluck(near(62 + i * .5), .35, 1.), .055, .8 * np.sin(i * 2.4)); i % 3 == 0 and put(wet, t, pluck(near(62 + i * .5), .35, 1.), .06)
for t in (31.35, 32.60): both(mu, t, pluck(93, 1.1, .3), .13, .26, -.3); put(mu, t + .375, pluck(93, .8, .3), .05, .4); put(mu, t + .75, pluck(93, .6, .3), .025, -.4)
put(fx, 33.5, noise(.75, True, (250, 6000)), .16); K(34.25, .7)
# ---- $JELLY: a heart that beats, tokens that change hands, and the sale
put(mu, 34.2, pad((50, 55, 62, 65), 1.6, 180, 700, .1, .3), .6); put(mu, 35.8, pad((46, 53, 58, 62), .75, 200, 900, .05, .1), .6); put(mu, 36.55, pad((45, 52, 57, 61), .8, 300, 1500, .02, .05), .6)
for t in np.arange(34.5, 37.3, .5): put(dr, t, tom(52, .35), .5); put(dr, t + .16, tom(48, .30), .28)
site('wallet', 34.45, .34, -.4); site('wallet', 34.75, .34)
for i, t in enumerate(np.arange(34.95, 35.90, .16)): both(mu, t, pluck((74, 77, 81)[i % 3], .3, .8), .12, .12, -.5 + .1 * i); site('token', t, .13, -.3 + .1 * i)
clang(36.05, 587, .12, .7); put(fx, 35.75, noise(.32), .05)
for i, t in enumerate(np.arange(36.25, 37.05, .13)): both(mu, t, pluck((81, 77, 74, 70, 69, 65, 62)[i], .3, 1.2), .15, .12, .1 * i)
hit(36.55, .6); site('err', 36.55, 1.6, .5); put(fx, 37.12, noise(.60), .15)
hit(37.72, 1.2, True); foley('stamp', 37.72, .50, 0, .25); both(fx, 37.72, tom(44, 1.4), .5, .2); put(mu, 37.72, pad((38, 45, 50, 56), .9, 260, 1000, .01, .4), .6)
put(fx, 38.5, noise(.5), .13); [put(dr, 38.75 + i * .0625, snap(), .12 + .08 * i) for i in range(4)]
# ---- 19 fall, one after the other, down the scale; 42 come together; 17 light up, up the scale
hit(39.0, .8, True); groove(39.0, 41.5, 4, ('Gm', 'Bb'), mel=0); dn = [m for m in SC if 45 <= m <= 90][::-1]
for i, (t, x) in enumerate(Hh['fall']): p = (x - 960) / 1000; both(mu, t, pluck(dn[i % len(dn)], .45, 1.6), .22, .14, p); put(dr, t, tom(190 - 6 * i, .28), .26, p); put(fx, t, filt(noise(.18, False, (300, 3000)), 'low', 3500), .05)
put(fx, 41.5, noise(1.0, True, (300, 5000)), .08); groove(41.5, 42.5, 1, ('F',), mel=.8); hit(42.5, .5); groove(42.5, 44.5, 4, ('F', 'C'), mel=.35); us = [m for m in SC if m >= 62]
for i, (t, x) in enumerate(Hh['lit']): both(mu, t, pluck(us[i], .8, 1.1), .20, .18, (x - 960) / 1000); put(dr, t, hat(.012), .10, (x - 960) / 1000)
site('chime', 44.24, .42); both(mu, 44.25, pad((69, 72, 77, 81), .4, 900, 3600, .004, .4), .30, .3); put(fx, 44.45, noise(.55), .14)
# ==== 45 · sharper
hit(45.0, .7, True); groove(45.0, 47.5, 3, ('Dm', 'Bb'), mel=.5)
for t, f, g in ((45.15, 520, .16), (46.12, 780, .19), (46.80, 1240, .23)): clang(t + .06, f, g, 1.1); both(fx, t, noise(.35, True, (2500, 11000)), .10, .08); put(dr, t + .06, snap(), .3)
hit(46.75, .5); put(fx, 47.3, noise(.3), .08)
# ==== 47.6 · the rug: the song goes up with the price and is pulled away with it
groove(47.5, 48.5, 4, ('Dm',), mel=0)
for i, m in enumerate((62, 65, 64, 69, 67, 72, 71, 76)): both(mu, 47.62 + i * .125, pluck(m + 5, .3, 1.3), .20, .12, -.6 + .08 * i)
put(fx, 48.0, noise(.4, True, (300, 3000)), .08); foley('flap', 48.42, .12, .5)
PULL = 48.60; whoosh(PULL + .02, .26, .7); fall(PULL + .02, .72, 880, 120, .10); hit(PULL, .5)
for i in range(6): put(dr, PULL + .10 + i * .055, filt(noise(.08, False, (300, 2500)), 'low', 2400), .10)
foley('door', 49.33, .28, 0, .1); clang(49.36, 180, .16, .5); hit(49.36, .55); fall(49.38, .26, 520, 90, .16); hit(49.62, .9, True); both(fx, 49.62, tom(38, 1.4), .6, .1)
up(49.62, 49.98, .10); hit(49.98, 1.1, True); clang(49.98, 392, .14, 1.2); put(mu, 49.98, pad((38, 50, 57, 62, 69), .55, 500, 2400, .004, .5), .75); [foley('flap', 50.05 + i * .17, .10 - .015 * i, .3) for i in range(4)]
# three stopwatches
put(fx, 50.65, noise(.35), .09)
for i, t in enumerate(np.arange(51.0, 53.0, .125)): foley('tock', t, .15 if t < 52.2 else .05, .4 * (-1) ** i, 0, 1 + .02 * i)
for t in np.arange(51.0, 53.0, .5): K(t, .9); put(dr, t + .25, hat(.03), .16)
for t, r, n in ((51.0, 34, 'Bb'), (52.0, 31, 'Gm')): put(mu, t, pad(CH[n][1][:4], 1.0, 260, 1000, .03, .2), .45); [put(bs, t + o, bass(r, .2), .42) for o in (0, .25, .5, .75)]
for i, t in enumerate((51.62, 51.87, 52.12)): foley('stamp', t, .42, -.6 + .6 * i, .12); put(dr, t, tom((90, 80, 68)[i], .5), .45, -.5 + .5 * i); both(fx, t, clap(), .22, .2)
# the wallets lose points
hit(53.0, .5); groove(53.0, 55.0, 2, ('Dm',), mel=.5); [site('wallet', 53.3 + i * .1, .30, -.5 + .5 * i) for i in range(3)]
for i in range(3): t = 54.25 + i * .16; p = -.5 + .5 * i; site('err', t, 1.0, p); [both(mu, t + j * .11, pluck(m - i, .4, 1.4), .20, .12, p) for j, m in enumerate((77, 73, 69, 65))]
put(fx, 55.1, noise(.28, False, (300, 5000)), .10)
# ==== 55.4 · the file is typed, stamped and put away
put(mu, 55.25, pad((50, 53, 57, 60), 1.6, 180, 620, .15, .4), .55); foley('paper', 55.40, .16, 0, .05)
for i in range(16): foley('key', 55.50 + i * .0442, .24 + .05 * (i % 3), .15 * (-1) ** i, .02, 1 + .03 * (i % 4))
foley('bell', 56.20, .07, .2, .06); foley('stamp', 56.28, .62, 0, .2); hit(56.28, .5); whoosh(56.80, .10, .5); foley('paper', 56.72, .22, -.2)
# ==== 57.2 · the office: the band of the page, two bars and a half
band = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', HERE + '/../../assets/band/a1.e447b9a4.mp3', '-ar', str(SR), '-ac', '2', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).reshape(-1, 2).astype(float); PRE = .35
x = band[:int((PRE + 7.92) * SR)].copy(); n = int(.25 * SR); x[:n] *= np.linspace(0, 1, n)[:, None]; n = int(.30 * SR); x[-n:] *= (np.linspace(1, 0, n) ** 1.5)[:, None]; put(rm, 57.2 - PRE, x, 1.35)
foley('door', 57.18, .20, -.4)
for j in range(10): a = 57.15 + j * .22; foley('paper', a + .06, .11 + .02 * (j % 3), -.5, .02, 1 + .06 * (j % 4)); a + .78 < 59.6 and foley('card', a + .74, .26, -.4, .05, .92 + .05 * (j % 4))
q = T(.5); shut = np.sin(2 * np.pi * (62 * q + 3 * (1 - np.exp(-q / .03)))) * np.exp(-q / .10) + filt(rng.normal(size=len(q)), 'low', 900) * np.exp(-q / .035) * .8
def thud(t, g): put(rm, t, shut, g, -.35); put(wet, t, shut, g * .35)
put(rm, 59.57, filt(noise(.18), 'low', 1600), .16, ); thud(59.75, .62); foley('torch', 59.77, .22, -.4)
roll = T(1.0); k = 1 - roll; put(rm, 60.55, filt(rng.normal(size=len(roll)), 'band', (180, 900)) * k * (.6 + .4 * np.sin(2 * np.pi * 11 * roll * (1 - .4 * roll))), .16); [foley('coin', 60.72 + d, .10 * (1 - d), -.1 + .2 * d) for d in (0, .27, .50, .68, .80)]
foley('snap', 62.25, .55, .5, .25); put(rm, 62.27, filt(noise(.22, False, (200, 1600)), 'low', 1800), .22); thud(62.47, .34)
for i in range(8): both(rm, 62.55 + i * .05, pluck(62 + 3 * i, .30, 1.5), .06, .06, -.3 + .06 * i)
foley('stamp', 63.02, .62, 0, .3); foley('sting', 63.02, .34, 0, .2); thud(63.02, .5)
foley('torch', 64.72, .34, 0); foley('torch', 65.22, .34, .4)
# ==== 65.2 · NEXORA, live on Pons
site('swell', 65.2, .8); put(mu, 65.25, pad(CH['Bb'][1][:4], .95, 300, 2000, .05, .1), .5); up(65.6, 66.25, .13)
[both(mu, 65.5 + i * .05, pluck(m, .5, 1.), .12, .12, -.6 + .1 * i) for i, m in enumerate((62, 65, 69, 74, 77, 81))]
hit(66.25, 1.05, True); site('chime', 66.25, .36); groove(66.25, 69.25, 4, ('Dm', 'Bb'), mel=.35); th(66.25, .25, 92, 1.0); th(66.25, .25, 84, 1.0, 12, mal); th(68.25, .25, 98, 2.2); th(68.25, .25, 90, 2.0, 12, mal)
hit(69.25, 1., True); chord(69.25, 'Dm', 1.7, 88); put(mu, 69.25, pad((50, 57, 62, 65, 69, 74), .8, 500, 2600, .005, 1.0), .7); both(mu, 69.25, pluck(86, 1.6, 1.), .2, .24)

# ==== the rug is pulled from under the song too: everything that was playing slows down to nothing in .45 s
def tape(b, t, d=.45): i, n = int(t * SR), int(d * SR); s = b[i:i + n].copy(); p = np.linspace(0, 1, n); q = (p - p ** 2 / 2) * n; b[i:i + n] = np.stack([np.interp(q, np.arange(n), s[:, c]) for c in (0, 1)], 1) * (1 - p[:, None]) ** .6; b[i + n:int(49.30 * SR)] = 0
for t in np.arange(48.5, 49.0, .5): K(t); put(bs, t, bass(38, .4), .5); put(mu, t, pad(CH['Dm'][1], .5, 900, 2200, .01, .1), .6); put(dr, t + .25, hat(.03), .2)
[tape(b, PULL) for b in (dr, bs, mu)]
pn += play(piano, 0, .9); pn += play(mal, 12, .8)
# ==== room, duck, voice, level
n = int(2.2 * SR); t = np.arange(n) / SR; ir = rng.normal(size=(n, 2)) * np.exp(-t / .40)[:, None]; ir = filt(filt(ir, 'high', 260), 'low', 6800); ir[:int(.012 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0)).max()
rev = np.stack([fftconvolve(wet[:, c] + pn[:, c] * .30 + mu[:, c] * .10, ir[:, c])[:N] for c in (0, 1)], 1); d2 = duck[:, None]
v, _ = cues.track(); v = filt(v[:N], 'high', 85); v = np.pad(v, (0, max(0, N - len(v)))); e = np.sqrt(np.maximum(0, sosfilt(butter(2, 7, 'low', fs=SR, output='sos'), v ** 2))); e = np.clip(e / np.percentile(e[e > e.max() * .05], 60), 0, 1); hold = np.maximum.accumulate
h = int(.28 * SR); from_ = np.maximum(e, np.concatenate([e[int(.10 * SR):], np.zeros(int(.10 * SR))])); g_ = sosfilt(butter(1, 3.2, 'low', fs=SR, output='sos'), np.clip(from_ * 1.6, 0, 1)); talk = np.clip(g_, 0, 1)[:, None]                                    # opens a little before she speaks
music = dr * .95 + bs * d2 + mu * (.35 + .65 * d2) + pn * (.6 + .4 * d2) + rev * (.5 + .5 * d2) * .9; music = filt(music, 'high', 26); music /= max(1e-9, np.percentile(np.abs(music), 99.95)) / .80; fx_ = filt(fx, 'high', 26) / .95; rm_ = rm
mid = filt(music, 'band', (900, 4200)); music = music - mid * .55 * talk; bed = music * (1 - .64 * talk) + fx_ * .72 * (1 - .52 * talk) + rm_ * (1 - .60 * talk)          # under her voice the band steps back, first where the words are
bed = np.tanh(bed * 1.05); f = int(.75 * SR); bed[-f:] *= (np.linspace(1, 0, f) ** 1.4)[:, None]
sf.write(A + '/bed.wav', bed, SR, 'PCM_24'); sf.write(A + '/her.wav', np.stack([v, v], 1), SR, 'PCM_24')
def meas(p): q = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('Summary')[1]; g = lambda k: float(q.split(k)[1].split()[0]); return g('I:'), g('Peak:')
gb, gv = -15.8 - meas(A + '/bed.wav')[0], -14.0 - meas(A + '/her.wav')[0]; g = 0.
for _ in range(4):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', A + '/bed.wav', '-i', A + '/her.wav', '-filter_complex', f'[0]bass=g=-3:f=110:w=0.6,treble=g=4:f=5200:w=0.6,volume={gb + g}dB[a];[1]equalizer=f=3200:t=q:w=1:g=2,acompressor=threshold=-20dB:ratio=2.2:attack=6:release=120:makeup=1.4,volume={gv + g}dB[b];[a][b]amix=2:normalize=0,alimiter=limit=0.84:attack=3:release=80:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', A + '/mix.wav'], check=True); I, P = meas(A + '/mix.wav')
    if abs(I + 14) < .2: break
    g += -14 - I
print(f'{sf.info(A + "/mix.wav").duration:.2f}s  {I:.1f} LUFS  peak {P:.1f} dB  bed {gb + g:+.1f} dB, voice {gv + g:+.1f} dB')

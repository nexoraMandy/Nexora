#!/usr/bin/env python3
"""The music of "One address": original, 120 BPM, A major; everything is made here (synthesis in numpy + a few real instruments by FluidSynth, MuseScore General, MIT).
python3 music.py → audio/film.wav (48 kHz). b = beats of half a second OF THE MUSIC; at(x) turns a beat of film.js into one of these (BARS, read from film.js).
The only effects are the ones of the site, at their own volume (render_sfx.js); the voice is what Mandy has already recorded for the site (assets/vo/en)."""
import json, os, re, struct, subprocess, tempfile
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; HERE = os.path.dirname(os.path.abspath(__file__)); A = HERE + '/audio'; os.makedirs(A, exist_ok=True)
SRC = open(HERE + '/film.js').read(); END = float(re.search(r'END = ([\d.]+)', SRC)[1]); BARS = json.loads(re.search(r'const BARS = (\[\[.*?\]\]);', SRC)[1]); at = lambda x: float(np.interp(x, [q[1] for q in BARS], [q[0] for q in BARS]))
N = int((END * .5 + 5) * SR); R = np.random.default_rng(7); hz = lambda m: 440 * 2 ** ((m - 69) / 12); T = lambda d: np.arange(max(1, int(d * SR))) / SR
filt = lambda x, kind, f, o=2: sosfilt(butter(o, f, kind, fs=SR, output='sos'), x, axis=0)
NOTE = {n: i for i, n in enumerate(['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'])}
def m(s): r = re.match(r'([A-G]#?)(-?\d)$', s); return NOTE[r[1]] + 12 * (int(r[2]) + 1)
ms = lambda s: [m(q) for q in s.split()]
BUS = {k: np.zeros((N, 2)) for k in ('drum', 'bass', 'pad', 'pluck', 'lead', 'fx', 'real', 'dark')}; SEND = np.zeros((N, 2)); VO = np.zeros(N); KICKS = []
def put(bus, b, x, g=1., pan=0., send=0.):
    i = int(b * .5 * SR); x = x if x.ndim == 2 else np.stack([x * np.cos((pan + 1) * np.pi / 4), x * np.sin((pan + 1) * np.pi / 4)], 1) * 1.41; k = min(len(x), N - i)
    if k > 0 and i >= 0: BUS[bus][i:i + k] += x[:k] * g; SEND[i:i + k] += x[:k] * g * send
# ---- the drums
def kick(b, v=1.): t = T(.42); f = 44 + 92 * np.exp(-t * 34); put('drum', b, (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7.5) + .22 * R.normal(size=len(t)) * np.exp(-t * 420)) * v * .92); KICKS.append((b, v))
NZ = R.normal(size=SR * 4); hp = {}
def noise(d, lo, hi, dec): k = (d, lo, hi, dec); hp.setdefault(k, filt(filt(NZ[:int(d * SR)], 'high', lo), 'low', hi) * np.exp(-T(d) * dec)); return hp[k]
def clap(b, v=1.): [put('drum', b + o, noise(.24, 900, 6800, 26), v * g, .08, .30) for o, g in ((0, .24), (.018, .20), (.04, .42))]
def snap(b, v=1.): put('drum', b, noise(.12, 1700, 5200, 62), v * .60, -.15, .45); t = T(.05); put('drum', b, np.sin(2 * np.pi * 1850 * t) * np.exp(-t * 130), v * .10, -.15, .3)
def hat(b, v=1., o=0, pan=.25): put('drum', b, noise(.30 if o else .07, 7600, 15000, 13 if o else 78), v * .40, pan, .06)
def shake(b, v=1.): t = T(.09); put('drum', b, noise(.09, 5200, 12000, 20) * np.minimum(1, t / .022), v * .34, -.35, .08)
def boom(b, v=1.): t = T(3.4); f = 33 + 40 * np.exp(-t * 7); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.5) + .30 * filt(R.normal(size=len(t)), 'low', 420) * np.exp(-t * 3.2); put('dark', b, np.tanh(x * 1.5) * v * .75, 1, 0, .30)
def rise(b0, b1, v=1., lo=500, hi=9000):                                              # air that opens until the beat
    d = (b1 - b0) * .5; t = T(d); k = t / d; x = R.normal(size=(len(t), 2)); y = np.zeros_like(x); st = 24
    for i in range(st): a, z = int(len(t) * i / st), int(len(t) * (i + 1) / st); f = lo * (hi / lo) ** (i / st); a0 = max(0, a - 900); q = filt(x[a0:z], 'band', [f * .72, min(21000, f * 1.45)]); w = np.ones(z - a0); w[:a - a0] = np.linspace(0, 1, a - a0) if a > a0 else 1; y[a0:z] += q * w[:, None]
    put('fx', b0, y * (k ** 2.4)[:, None] * np.minimum(1, (d - t) / .03)[:, None], .22 * v, 0, .2)
def cym(b, v=1.): t = T(3.2); x = filt(R.normal(size=(len(t), 2)), 'high', 4200); put('fx', b, x * (np.exp(-t * 1.9) * np.minimum(1, t / .004))[:, None], .15 * v, 0, .3)
# ---- the notes
CA = {}
def pluck(b, p, v=1., br=1., pan=0., bus='pluck', send=.34, dec=1.):                 # glass: a round body and a short bright edge
    k = (p, round(br, 2), round(dec, 2))
    if k not in CA: t = T(1.5 * dec); f = hz(p); x = sum(np.sin(2 * np.pi * f * h * (1 + .0004 * h * h) * t + h) * np.exp(-t * (3.6 + 2.6 * h) / dec) / h ** (1.65 - .8 * br) for h in range(1, 9) if f * h < 16000); x += .30 * br * np.sin(2 * np.pi * f * 3.5 * t) * np.exp(-t * 38); CA[k] = x * np.minimum(1, t / .0025) * np.minimum(1, (t[-1] - t) / .05)
    put(bus, b, CA[k], v * .20, pan, send)
def bell(b, p, v=1., pan=0.): t = T(3.4); f = hz(p); x = np.sin(2 * np.pi * f * t + 1.7 * np.exp(-t * 5) * np.sin(2 * np.pi * f * 3.01 * t)) * np.exp(-t * 1.9) + .35 * np.sin(2 * np.pi * f * 2.002 * t) * np.exp(-t * 3.4); put('lead', b, x * np.minimum(1, t / .003), v * .17, pan, .65)
saw = lambda f, t, ph: 2 * ((f * t + ph) % 1) - 1
def pad(b, ps, d, v=1., cut=1500, a=.5, r=.7, bus='pad'):                            # wide and warm
    t = T(d * .5 + r); x = np.zeros((len(t), 2))
    for p in ps:
        for c in (0, 1): x[:, c] += sum(saw(hz(p) * 2 ** (q / 1200), t, R.random()) for q in ((-7, 5, 12) if c else (-12, -4, 8)))
    e = np.minimum(1, t / a) * np.minimum(1, np.maximum(0, t[-1] - t) / r); put(bus, b, filt(filt(x, 'low', cut), 'high', 130) * e[:, None], v * .040 / len(ps) ** .5, 0, .42)
def bass(b, p, d, v=1., cut=420): t = T(d * .5); f = hz(p); x = np.sin(2 * np.pi * f * t) + .42 * filt(saw(f, t, 0) + saw(f * 1.004, t, .3), 'low', cut); put('bass', b, np.tanh(x * 1.2) * np.minimum(1, t / .006) * np.minimum(1, np.maximum(0, t[-1] - t) / .04), v * .30)
def lead(b, s, v=1., step=1., cut=2600):                                              # the tune: 'A4:2 E5:1 -:1'
    for q in s.split():
        p, _, l = q.partition(':'); l = float(l or 1) * step
        if p != '-': t = T(l * .5 + .28); f = hz(m(p)) * (1 + .0035 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t / .5)); ph = 2 * np.pi * np.cumsum(f) / SR; x = np.sin(ph) + .5 * np.sin(2 * ph) + .28 * np.sin(3 * ph) + .12 * np.sin(4 * ph); e = np.minimum(1, t / .03) * np.minimum(1, np.maximum(0, t[-1] - t) / .28); y = filt(x, 'low', cut) * e; put('lead', b, y, v * .085, .1, .55); put('lead', b + .75, y, v * .024, -.5, .5); 
        b += l
    return b
def sfx(b, name, g=1.): x = np.fromfile(f'{A}/sfx/{name}.f32', np.float32).reshape(-1, 2); put('fx', b, x.astype(float), g * 1.0)
def voice(b, h, cut=None):
    w = tempfile.mktemp('.wav'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{HERE}/../../assets/vo/en/{h}.bt1.mp3', '-ac', '1', '-ar', str(SR), w], check=True); x, _ = sf.read(w); os.remove(w)
    if cut: x = x[int(cut[0] * SR):int(cut[1] * SR)].copy(); k = int(.012 * SR); x[:k] *= np.linspace(0, 1, k); k = int(.05 * SR); x[-k:] *= np.linspace(1, 0, k)
    i = int(b * .5 * SR); VO[i:i + len(x)] += x; print(f'voice {h} {b:.2f} → {b + len(x) / SR * 2:.2f}')
REAL = {}; PROG = dict(piano=0, marimba=12, pizz=45, str=48, cello=42, trem=44, harp=46, celesta=8, horn=60)
def n(ins, b, p, d, v): [REAL.setdefault(ins, []).append((b * .5 + .006 * i + abs(R.normal(0, .003)), q, d * .5, int(np.clip(v + R.normal(0, 2), 8, 122)))) for i, q in enumerate(p if isinstance(p, list) else [p])]
def play(ins, notes, g, pan, send, lp=None):
    ev = sorted([(t, 1, p, v) for t, p, d, v in notes] + [(t + d, 0, p, 0) for t, p, d, v in notes], key=lambda e: (e[0], e[1])); vl = lambda k: bytes([k]) if k < 128 else bytes([(k >> 7) | 128, k & 127]) if k < 16384 else bytes([(k >> 14) | 128, (k >> 7 & 127) | 128, k & 127]); D = b'\x00' + bytes([0xC0, PROG[ins]]) + b'\x00' + bytes([0xB0, 91, 0]) + b'\x00' + bytes([0xB0, 93, 0]); last = 0
    for t, on, p, v in ev: k = int(round(t * 1920)); D += vl(k - last) + bytes([0x90 if on else 0x80, p, v]); last = k
    D += b'\x00\xff\x2f\x00'; f = tempfile.mktemp('.mid'); open(f, 'wb').write(b'MThd' + struct.pack('>IHHH', 6, 0, 1, 960) + b'MTrk' + struct.pack('>I', len(D) + 7) + b'\x00\xff\x51\x03' + (500000).to_bytes(3, 'big') + D)
    subprocess.run(['fluidsynth', '-ni', '-q', '-R', '0', '-C', '0', '-g', '.5', '-r', str(SR), '-F', f + '.wav', '/usr/share/sounds/sf3/MuseScore_General.sf3', f], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); x, _ = sf.read(f + '.wav'); os.remove(f); os.remove(f + '.wav'); x = filt(x, 'low', lp) if lp else x; act = np.abs(x).max(1) > 1e-4; x *= g / max(1e-9, np.sqrt((x[act] ** 2).mean())); put('real', 0, x[:N] * np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)]) * 1.41, 1, 0, send)

# ---- the harmony: D · E · F#m · A (it always looks up); the arpeggio walks the chord in eighths
CH = {'D': ('D2', 'D4 F#4 A4 E5'), 'E': ('E2', 'E4 G#4 B4 E5'), 'Fm': ('F#2', 'F#4 A4 C#5 E5'), 'A': ('A1', 'E4 A4 C#5 E5'), 'Bm': ('B1', 'D4 F#4 B4 C#5'), 'A/C': ('C#2', 'E4 A4 C#5 E5')}
LOOP = ['D', 'E', 'Fm', 'A']; bar = lambda b: LOOP[int((b - 2) // 4) % 4]
def arp(b0, b1, v=1., br=.6, up=0, st=.5, pat=(0, 2, 1, 3, 2, 3, 1, 2), dec=.8, ch=None):
    b, i = b0, 0
    while b < b1 - 1e-6: c = ms(CH[ch or bar(b)][1]); k = pat[i % len(pat)]; pluck(b, c[k] + up, v * (1.1 if i % 4 == 0 else .8), br, (-.45, .35, -.15, .5)[k], dec=dec); b += st; i += 1
def bed(b0, b1, v=1., cut=1500, bs=1., pump=1, sub=1):
    b = b0
    while b < b1 - 1e-6:
        e = min(b1, b + 4 - (b - 2) % 4); r, c = CH[bar(b)]; pad(b, ms(c), e - b, v, cut, a=.12 if b > b0 else .3, r=.35)
        if sub: x = b; j = 0
        while sub and x < e - 1e-6: (j % 2 or not pump) and bass(x, m(r) + (12 if j % 8 == 7 else 0), .46 if pump else e - x, bs); x += .5 if pump else 99; j += 1
        b = e
def beat(b0, b1, k=1., c=1., h=1., s=0., sn=0.):
    b = b0
    while b < b1 - 1e-6:
        q = (b - 2) % 4; k and abs(b % 1) < 1e-6 and kick(b, k); (abs(q % 2 - 1) < 1e-6) and (c and clap(b, c), sn and snap(b, sn)); h and (abs(b % 1 - .5) < 1e-6 and hat(b, h, 1), hat(b, h * .45)); s and shake(b, s * (1.1 if b % .5 == 0 else .7)); b += .25

# 0 · one address: the characters fall into the glass
pad(0, ms('D3 A3 E4 F#4'), 4.2, 1.15, 1100, a=.9, r=.6); sfx(0, 'swell', .55); n('piano', 0, ms('D3 A3 E4'), 5, 54); rise(1.4, 4, .9)
for j in range(0, 42, 3): b = at(.8 + j * .064 + 1.05); pluck(b, ms('A4 B4 C#5 E5 F#5 A5 B5 C#6 E6 F#6 A6 B6 C#7 E7')[j // 3], .42 + .03 * (j // 3), .9, .5 - j / 42, dec=.6)
boom(4, .62); cym(4, .9); sfx(4, 'swoosh', .8); pad(4, ms('D3 A3 D4 F#4 A4 E5'), 6, 1.5, 2600, a=.02, r=.8); bass(4, m('D2'), 5.4, .8); n('piano', 4, ms('D3 A3 D4 F#4'), 5, 70)
for i, p in enumerate(ms('D5 F#5 A5 B5 D6 E6 F#6')): bell(at(4 + i * .28 + .55), p, .74, -.5 + i / 6)
arp(6, 10, .55, .7, 12); rise(8, 10, .7)
# 10 · step 1: copy the CA
bed(10, 22, .8, 1200, .85, pump=0); arp(10, 22, .95, .55); beat(10, 22, k=0, c=0, h=0, s=.8, sn=1.); [kick(b, .55) for b in (10, 14, 18)]; n('pizz', 10, ms('A3 E4'), .8, 60)
sfx(at(15.5), 'tick', 1.); [bell(at(15.5) + i * .25, p, .6, .3) for i, p in enumerate(ms('A5 E6'))]; sfx(at(17.6), 'swoosh', .55); rise(19.5, 22, .55)
# 22 · step 2: the terminal
bed(22, 34, .85, 1400, .95); arp(22, 34, .7, .5); beat(22, 34, k=.62, c=0, h=.35, s=.7, sn=.9); sfx(at(24.9), 'tick', 1.); sfx(at(25.3), 'swell', .5); voice(22.55, '63ad2eb7'); rise(31.5, 34, .55)
# 34 · step 3: paste, Enter
bed(34, 46, 1., 1900, 1.); arp(34, 46, .95, .7); arp(38, 46, .4, .8, 12, pat=(3, 1, 2, 0)); beat(34, 40, k=.72, c=.0, h=.5, s=.8, sn=1.); beat(40, 46, k=.85, c=.7, h=.6, s=.9); sfx(at(36.9), 'token', .8); e = at(40.5); sfx(e, 'pulse', .9); boom(40, .34); cym(40, .55); [bell(40 + i * .5, p, .7, -.2 + .4 * i) for i, p in enumerate(ms('E5 A5 C#6'))]; rise(43, 46, .8)
# 46 · the scan: one note under everything, a step higher at each check
for b in np.arange(46, 61.75, .5): bass(b, m('F#1') + (12 if (b * 2) % 4 == 3 else 0), .40, .80 + .010 * (b - 46), 260 + 26 * (b - 46))
for q, c in ((46, 'F#3 C#4 F#4'), (50, 'F#3 D4 F#4'), (54, 'F#3 C#4 E4 A4'), (58, 'E3 B3 E4 G#4')): pad(q, ms(c), 4, 1.0, 700 + 90 * (q - 46), a=.2, r=.4)
b, i = 46, 0
while b < 61.6: k = (b - 46) / 16; pluck(b, ms('F#4 C#5 A4 E5 C#5 F#5 E5 A5')[i % 8] + (12 if k > .55 and i % 2 else 0), .40 + .55 * k, .25 + .75 * k, .55 * np.sin(i * .7), dec=.45 + .2 * k); b += .25; i += 1
beat(46, 54, k=.0, c=0, h=.28, s=.7); [kick(b, .72) for b in np.arange(46, 54, 2)]; beat(54, 60, k=.85, c=.6, h=.6, s=.9)
for i, (q, p) in enumerate(zip((48, 50, 53, 56, 58), ms('F#5 A5 B5 C#6 E6'))): bell(q, p, .95, -.35 + .17 * i); bell(q, p - 12, .5); sfx(q, 'blip', 1.); sfx(q, 'token', .35)
[clap(60 + i * .25, .20 + .08 * i) for i in range(7)]; rise(57, 62, 1.1, 300, 11000)
boom(62, .55); cym(62, 1.1); sfx(62, 'chime', .85); pad(62, ms('A3 C#4 E4 A4 B4'), 4, 1.5, 3000, a=.02, r=1.2); bass(62, m('A1'), 3.6, .9); n('str', 62, ms('A4 C#5 E5 A5'), 4, 74); [bell(62 + i * .25, p, .7, .4 - .2 * i) for i, p in enumerate(ms('A5 C#6 E6 A6'))]
# 66 · here is what I found
voice(66.35, '9af218b9', (0, 1.30)); pad(66, ms('D3 A3 E4 F#4 A4'), 8, 1.2, 1500, a=.5, r=.5); n('piano', 66, ms('D3 A3 F#4 E5'), 4, 58); n('piano', 70, ms('E3 B3 G#4 E5'), 4, 60); bass(66, m('D2'), 3.8, .6); bass(70, m('E2'), 3.6, .6)
for i, p in enumerate(ms('F#5 A5 B5 D6 E6 F#6 A6')): bell(at(67 + i * .3 + .55), p, .74, (-.6, -.6, -.6, .6, .6, .6, .6)[i])
rise(70.5, 74, 1.1)
# 74 · the tour: the whole band; the tune enters with the price
boom(74, .42); cym(74, 1.); bed(74, 122, 1.05, 2100, 1.05); arp(74, 122, .95, .7); arp(74, 102, .38, .9, 12, pat=(3, 0, 2, 1)); beat(74, 94, k=.95, c=.85, h=.7, s=.9); beat(94, 102, k=.62, c=0, h=.4, s=.9, sn=1.); beat(102, 122, k=.95, c=.85, h=.75, s=.9)
lead(82, 'C#5:1.5 E5:1.5 F#5:3 E5:2 A5:1.5 G#5:1.5 E5:1', .95); n('str', 82, ms('A4 C#5'), 4, 60); n('str', 86, ms('A4 D5'), 4, 62); n('str', 90, ms('B4 E5'), 4, 64)
for i, q in enumerate((85.2, 87.2, 88.6)): bell(at(q), ms('E5 A5 C#6')[i], .85, -.3); sfx(at(q), 'token', .4)
n('piano', 94, ms('F#3 C#4 A4 E5'), 4, 60); n('piano', 98, ms('A3 E4 C#5'), 4, 60); lead(102, 'F#5:1.5 E5:1.5 A5:3', .85); lead(108, 'B5:1.5 A5:1.5 E5:3', .85); lead(114, 'C#6:1.5 B5:1.5 A5:2 F#5:1.5 E5:1.5', .9); arp(102, 122, .38, .9, 12, pat=(3, 0, 2, 1))
for x in (83, 94, 103, 109, 115, 123): sfx(at(x) - .1, 'swoosh', .62); cym(at(x), .55)
for x in (4.05, 9.35): pass
sfx(82.05, 'tick', .8); sfx(94, 'tick', .8); sfx(at(115 + 4.1), 'tick', 1.)
bed(122, 130, .9, 1500, .8); arp(122, 130, .75, .5); beat(122, 129, k=.62, c=0, h=.35, s=.7, sn=.9); sfx(at(123 + 2.6 / .34 * 1), 'tick', .6) if at(123 + 2.6 / .34) < 130 else None; rise(126, 130, .7)
# 130 · the dev's map: half the pace
pad(130, ms('D3 A3 E4 F#4'), 4, 1.2, 1500, a=.2, r=.5); pad(134, ms('E3 B3 E4 G#4'), 4, 1.2, 1500, a=.2, r=.5); pad(138, ms('F#3 C#4 E4 A4'), 4, 1.2, 1300, a=.2, r=.7); [bass(b, m(p), 3.7, .7) for b, p in ((130, 'D2'), (134, 'E2'), (138, 'F#2'))]
n('piano', 130, ms('D3 A3 F#4 E5'), 4, 62); n('piano', 134, ms('E3 B3 G#4 E5'), 4, 60); n('piano', 138, ms('F#3 C#4 A4 C#5'), 4, 58); arp(130, 141.5, .42, .35, st=1., dec=1.2); [kick(b, .5) for b in (130, 134, 138)]; [snap(b, .55) for b in (132, 136, 140)]; sfx(130, 'swoosh', .6); voice(at(135.7), 'd54c0ecc')
# 142 · a red one: everything stops
def drone(b, d, p, v=1.): t = T(d * .5); f = hz(p); e = np.minimum(1, t / .5) * np.minimum(1, np.maximum(0, t[-1] - t) / .6); x = np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 1.012 * t) + .5 * filt(saw(f * 2, t, 0) + saw(f * 2.012, t, .4), 'low', 240 + 0 * f); put('dark', b, x * e, v * .26, 0, .25)
drone(142, 28, m('F#1'), .9); [pluck(142.3 + j * .28, ms('F#4 G4')[j % 2] + (12 if j % 3 == 0 else 0), .34 + .02 * j, .5, -.4 + .06 * j, dec=.45) for j in range(12)]; rise(143.5, 146, .8, 200, 3000)
boom(146, 1.05); n('trem', 146, ms('F#3 G3 C4'), 4, 84); n('cello', 146, ms('F#2 C3'), 4, 78); sfx(146, 'rev', .9)
for b in np.arange(150, 162, 2): kick(b, .72); kick(b + .5, .42)
n('cello', 150, ms('F#2 C#3'), 4, 66); n('cello', 154, ms('D2 A2'), 4, 70); n('cello', 158, ms('G2 D3'), 3.8, 76); n('trem', 156, ms('F#4 A4'), 3, 50); n('trem', 159, ms('G4 C5'), 3, 66); [pluck(b, m(p), .5, .3, .3, dec=.7) for b, p in zip(np.arange(150, 162, .5), (['F#4', 'C#4', 'F#4', 'G4'] * 6))]
sfx(at(148 + 1.8 / .525), 'tick', 1.); sfx(156, 'swoosh', .6); voice(at(154.25), 'c2b78348'); rise(158.5, 161.8, 1., 200, 7000)
boom(162, 1.35); kick(162, 1.); cym(162, .8); clap(162, 1.4); n('cello', 162, ms('F#1 F#2'), 6, 92); n('piano', 162, ms('F#1 F#2 C#2'), 6, 98); n('piano', 165, m('C#4'), 3, 44); n('piano', 167, m('A3'), 3, 40)
# 170 · and when nobody is pasting?
for i in range(8): hat(170 + i * .5, .75 if i % 2 == 0 else .45); i % 2 == 0 and snap(170 + i * .5, .7)
pluck(170, m('A4'), .9, .6); pluck(171, m('B4'), .9, .6, -.3); pluck(172, m('C#5'), 1., .7, .3); pluck(173, m('E5'), 1.1, .8); rise(170.5, 174, 1.3, 300, 11000)
# 174 · five screens, the queue, the lists: it never stops
boom(174, .55); cym(174, 1.2); bed(174, 206, 1.2, 2600, 1.15); arp(174, 206, 1.05, .85); arp(174, 206, .46, 1., 12, st=.25, pat=(0, 2, 1, 3)); beat(174, 206, k=1., c=1., h=.95, s=1.)
[sfx(at(173.4 + i * .3), 'token', .55) for i in range(5)]; [bell(at(173.4 + i * .3) + .3, p, .7, -.6 + .3 * i) for i, p in enumerate(ms('D5 F#5 A5 D6 F#6'))]
lead(174, 'F#5:1.5 E5:1.5 F#5:1 E5:3 B4:1 C#5:1.5 E5:1.5 A5:1 G#5:1.5 E5:2.5', 1.); lead(190, 'F#5:1.5 E5:1.5 A5:1 G#5:3 B5:1 A5:1.5 C#6:1.5 A5:1 B5:1.5 E5:2.5', 1.05)
for q, c in ((174, 'F#4 A4 D5'), (178, 'G#4 B4 E5'), (182, 'A4 C#5 F#5'), (186, 'A4 C#5 E5'), (190, 'A4 D5 F#5'), (194, 'B4 E5 G#5'), (198, 'C#5 F#5 A5'), (202, 'C#5 E5 A5')): n('str', q, ms(c), 4, 66 + (q > 188) * 8)
for x in (180.8, 189, 192.6, 195.7): sfx(at(x), 'swoosh', .6); cym(at(x), .7)
voice(at(191.4), '23b540f6'); voice(at(197.0), '30428aec', (.54, 2.6)); boom(at(201), .4); sfx(at(201), 'rise', .5); rise(202.5, 206, .9)
# 206 · one address, everything about it
boom(206, .5); cym(206, 1.1); sfx(206, 'swell', .5); pad(206, ms('D3 A3 D4 F#4 A4 E5'), 4, 1.4, 2400, a=.02, r=.5); pad(210, ms('E3 B3 E4 G#4 B4'), 4, 1.25, 2000, a=.05, r=.5); pad(214, ms('A2 E3 A3 C#4 E4 B4'), 5.6, 1.25, 1700, a=.05, r=.8)
[bass(b, m(p), d, .75) for b, p, d in ((206, 'D2', 3.8), (210, 'E2', 3.8), (214, 'A1', 5.6))]; n('piano', 206, ms('D3 A3 F#4 A4'), 4, 70); n('piano', 210, ms('E3 B3 G#4 B4'), 4, 66); n('piano', 214, ms('A2 E3 A3 C#4 E4'), 6, 66); arp(206, 214, .6, .5); lead(206, 'F#5:1.5 E5:1.5 A5:1 G#5:3 E5:1 A5:5', .7, cut=2000)
for i, p in enumerate(ms('A5 C#6 E6 A6')): bell(214 + i * .5, p, .62, -.3 + .2 * i)

# ---- the mix
for ins, g, pan, send, lp in (('piano', .060, -.1, .30, None), ('pizz', .05, .2, .3, None), ('str', .036, .15, .5, 6500), ('cello', .070, -.1, .4, 3500), ('trem', .045, .2, .5, 5000)): ins in REAL and play(ins, REAL[ins], g, pan, send, lp)
duck = np.ones(N)                                                                    # the kick opens its own place
for b, v in KICKS: i = int(b * .5 * SR); t = T(.30); k = min(len(t), N - i); duck[i:i + k] = np.minimum(duck[i:i + k], 1 - .62 * v * (1 - t[:k] / .30) ** 1.6)
for k, a in (('bass', 1.), ('pad', .85), ('pluck', .35), ('lead', .22), ('real', .4)): BUS[k] *= (1 - a * (1 - duck))[:, None]
t = np.arange(int(2.6 * SR)) / SR; ir = R.normal(size=(len(t), 2)) * np.exp(-t / .62)[:, None]; ir = filt(filt(ir, 'high', 260), 'low', 6800); ir[:int(.018 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0)).max(); rev = np.stack([fftconvolve(SEND[:, c], ir[:, c])[:N] for c in (0, 1)], 1)
LV = dict(drum=.66, bass=.80, pad=1.85, pluck=1.75, lead=1.75, fx=.95, real=1.7, dark=.58); z = filt(sum(BUS[k] * g for k, g in LV.items()) + rev * .62, 'high', 26)
if os.environ.get('STEMS'): [print(k, round(20 * np.log10(np.sqrt((BUS[k][np.abs(BUS[k]).max(1) > 1e-3] ** 2).mean()) * LV[k] + 1e-9), 1)) for k in LV]
on = (np.convolve(np.abs(VO[::480]), np.ones(36) / 36, 'same') > .004).astype(float); w = np.hanning(44); on = np.convolve(on, w / w.sum(), 'same'); d = np.interp(np.arange(N), np.arange(len(on)) * 480, on)                 # under her voice the music steps back
v = filt(VO, 'high', 95); v /= np.sqrt((v[np.abs(v) > 1e-3] ** 2).mean()); ref = np.sqrt((z[int(74 * .5 * SR):int(120 * .5 * SR)] ** 2).mean()); body = z - .55 * filt(filt(z, 'high', 300), 'low', 4200) * d[:, None]; z = body * (1 - .44 * d)[:, None] + (v * ref * 1.12)[:, None]
if os.environ.get('STEMS'): q = d > .9; bp = lambda y: filt(filt(y, 'high', 300), 'low', 4000); print('voice over music', round(20 * np.log10(np.sqrt((bp(v * ref * 1.12)[q] ** 2).mean() / (bp((body * (1 - .44 * d)[:, None]).mean(1))[q] ** 2).mean())), 1), 'dB')
z = z + .55 * filt(z, 'high', 3800, 1); z = z[:int(END * .5 * SR)]; f = int(1.5 * SR); z[-f:] *= (np.cos(np.linspace(0, np.pi, f)) * .5 + .5)[:, None]; k = int(.012 * SR); z[:k] *= np.linspace(0, 1, k)[:, None]; z = np.tanh(z / np.abs(z).max() * 1.55) * .72
p = f'{A}/_film.wav'; sf.write(p, z, SR, 'PCM_24')
def meas(q): e = subprocess.run(['ffmpeg', '-hide_banner', '-i', q, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('Summary')[1]; return [float(e.split(k)[1].split()[0]) for k in ('I:', 'LRA:', 'Peak:')]
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', p, '-af', f'volume={-14.2 - meas(p)[0]}dB,alimiter=limit=0.80:attack=5:release=140:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', f'{A}/film.wav'], check=True); os.remove(p); print('film', f'{len(z) / SR:.2f}s', meas(f'{A}/film.wav'))

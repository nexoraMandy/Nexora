#!/usr/bin/env python3
"""The music of REDRAWN: original, D major, 120 BPM (b = beats of half a second). python3 music.py → audio/film.wav, data/notes.json (what every line of the film plays, and when).
Five strings are plucked; each is one line on the screen. The strings, drums, bass and pads are made here with numpy; piano, marimba, strings and harp are played by FluidSynth (MuseScore General, MIT)."""
import hashlib, json, os, struct, subprocess, tempfile
import numpy as np, soundfile as sf
from concurrent.futures import ThreadPoolExecutor
from scipy.signal import butter, sosfilt, fftconvolve, lfilter
HERE = os.path.dirname(os.path.abspath(__file__)); A = HERE + '/audio'; os.makedirs(A, exist_ok=True); os.makedirs(HERE + '/data', exist_ok=True)
SR = 48000; END = 168; N = int((END * .5 + 4) * SR); R = np.random.default_rng(7); CACHE = os.environ.get('NXV_WORK', tempfile.gettempdir()) + '/stems'; os.makedirs(CACHE, exist_ok=True)
NM = {n: i for i, n in enumerate(['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'])}
m = lambda s: NM[s[:-1]] + 12 * (int(s[-1]) + 1); hz = lambda p: 440 * 2 ** ((p - 69) / 12); T = lambda s: np.arange(int(s * SR)) / SR
def filt(x, kind, f, o=2): return sosfilt(butter(o, f, kind, fs=SR, output='sos'), x, axis=0)
bus = {k: np.zeros((N, 2)) for k in ('str', 'drum', 'low', 'pad', 'keys', 'air')}; notes = []; drums = []; runs = []
def put(b, bk, x, g=1., pan=0.):
    i = int(round(b * .5 * SR));
    if i < 0: x = x[-i:]; i = 0
    k = min(len(x), N - i)
    if k <= 0: return
    if x.ndim == 1: a = (pan + 1) * np.pi / 4; x = np.stack([x * np.cos(a), x * np.sin(a)], 1) * 1.41
    bus[bk][i:i + k] += x[:k] * g
# ---- a plucked string (Karplus and Strong), with the body of a small clean guitar and a drop of bell
_ks = {}
def string(p, d, v):
    key = (p, round(d, 2), int(v * 8))
    if key not in _ks:
        f = hz(p); n = SR / f - .5; L = int(n); fr = n - L; t = int(d * SR); ex = np.zeros(t); w = R.uniform(-1, 1, L); w = np.convolve(w, np.ones(3) / 3, 'same') if v < .8 else w; k = int(L * .23); w = w - np.roll(w, k); ex[:L] = w * np.hanning(L * 2)[L:] ** .15
        g = .5 * (.9965 if p < 62 else .9945); a = np.zeros(L + 3); a[0] = 1; a[L] -= g * (1 - fr); a[L + 1] -= g; a[L + 2] -= g * fr; y = lfilter([1.], a, ex); y = filt(y, 'low', 2600 + 5200 * v); y = filt(y, 'high', 90); tt = np.arange(t) / SR
        y /= np.abs(y).max() + 1e-9; y = y * np.exp(-tt * (1.1 if p < 66 else 1.5)) + .16 * v * np.sin(2 * np.pi * 2 * f * tt + 1.6 * np.exp(-tt * 9) * np.sin(2 * np.pi * 7.01 * f * tt)) * np.exp(-tt * 5.5); y[-int(.05 * SR):] *= np.linspace(1, 0, int(.05 * SR)); _ks[key] = y
    return _ks[key]
PAN = [-.55, .35, -.15, .5, 0.]
def pluck(b, line, p, v=.8, d=2.2, show=1): put(b, 'str', string(p, d, v), .30 * v, PAN[line]); (notes if show else runs).append([round(b, 4), line, round(float(v), 3), p])
def gliss(b0, b1, lo=50, v=.5):                                                    # the line that crosses the page: up the scale, faster and faster, to the note where it arrives
    S = [q for q in range(lo, lo + 40) if (q - 62) % 12 in (0, 2, 4, 6, 9)]
    for i, p in enumerate(S): k = i / len(S); pluck(b0 + (b1 - b0) * (1 - (1 - k) ** 1.25), i % 5, p, v * (.45 + .45 * k), 1.2, 0)
# ---- drums
def kick(b, v=1.): t = T(.42); f = 46 + 120 * np.exp(-t * 34); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 8.5); x[:240] += R.normal(0, .25, 240) * np.linspace(1, 0, 240); put(b, 'drum', np.tanh(1.7 * x) * .62, v); drums.append([b, 'k', v])
def clap(b, v=1.):
    t = T(.28); x = R.normal(size=len(t)); e = sum(np.where(t > d, np.exp(-(t - d) * 90), 0) for d in (0, .011, .022)) + 1.1 * np.where(t > .030, np.exp(-(t - .030) * 19), 0); y = filt(filt(x * e, 'high', 950), 'low', 7600); put(b, 'drum', np.stack([y, np.roll(y, 190)], 1) * .17, v); drums.append([b, 'c', v])
def snap(b, v=1.): t = T(.16); x = filt(R.normal(size=len(t)), 'band', [1700, 4200]) * np.exp(-t * 62) + .5 * np.sin(2 * np.pi * 2350 * t) * np.exp(-t * 75); put(b, 'drum', x * .42, v, .22); put(b + .02, 'air', x * .10, v, -.5); drums.append([b, 's', v])
def hat(b, v=1., o=0): t = T(.30 if o else .07); x = filt(R.normal(size=len(t)), 'high', 7800) * np.exp(-t * (13 if o else 75)); put(b, 'drum', x * .085, v, .3)
def shake(b, v=1.): t = T(.09); x = filt(R.normal(size=len(t)), 'band', [5200, 11000]) * np.minimum(1, t / .018) * np.exp(-t * 46); put(b, 'drum', x * .075, v, -.4)
def boom(b, v=1.): t = T(3.2); f = 38 + 40 * np.exp(-t * 7); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.5); put(b, 'low', np.tanh(1.5 * x) * .42, v); w = filt(R.normal(size=int(1.6 * SR)), 'low', 900) * np.exp(-T(1.6) * 3.2); put(b, 'air', np.stack([w, np.roll(w, 900)], 1) * .22, v); drums.append([b, 'b', v])
def rise(b0, b1, v=1.):
    n = int((b1 - b0) * .5 * SR); k = np.linspace(0, 1, n); x = R.normal(size=(n, 2)); out = np.zeros_like(x)
    for i in range(0, n, 2400): j = min(n, i + 2400); c = 300 * 26 ** k[i]; out[i:j] = filt(x[max(0, i - 2400):j], 'band', [c * .7, min(21000, c * 1.5)])[-(j - i):]
    put(b0, 'air', out * (k ** 2.4)[:, None] * .34, v)
def whoosh(b0, b1, v=1.):                                                          # the air of the line that crosses: from the left ear to the right ear
    n = int((b1 - b0) * .5 * SR); k = np.linspace(0, 1, n); x = filt(R.normal(size=n), 'band', [500, 5200]) * np.sin(np.pi * k) ** 1.6; a = k * np.pi / 2; put(b0, 'air', np.stack([x * np.cos(a), x * np.sin(a)], 1) * .30, v)
# ---- bass and pads
def bass(b, p, d, v=1.): t = T(d * .5); f = hz(p); e = np.minimum(1, t / .006) * np.minimum(1, np.maximum(0, d * .5 - t) / .04) * (.55 + .45 * np.exp(-t * 5)); x = np.sin(2 * np.pi * f * t) + .42 * np.sin(4 * np.pi * f * t + .3) + .16 * np.sin(6 * np.pi * f * t); put(b, 'low', np.tanh(1.3 * x) * e * .30, v)
def pad(b, ps, d, v=1., bright=.5, att=.6, rel=1.4):
    n = int((d * .5 + rel) * SR); t = np.arange(n) / SR; y = np.zeros((n, 2)); e = np.minimum(1, t / att) * np.where(t < d * .5, 1, np.exp(-(t - d * .5) * 3.4 / rel)); lfo = .5 + .5 * np.sin(2 * np.pi * .11 * (t + b * .5))
    for p in ps:
        for j, c in enumerate((-7, -2.5, 3, 8)):
            f = hz(p) * 2 ** (c / 1200); ph = R.uniform(0, 7); s = np.zeros(n)
            for h in range(1, 13):
                if f * h > 9000: break
                roll = np.exp(-(h - 1) * (1.05 - .75 * bright)) * (1 if h < 4 else .55 + .45 * lfo); s += np.sin(2 * np.pi * f * h * t + ph * h) * roll / h ** .55
            a = (j - 1.5) / 1.5 * .8; y[:, 0] += s * np.sqrt((1 - a) / 2); y[:, 1] += s * np.sqrt((1 + a) / 2)
    put(b, 'pad', y * e[:, None] * .020, v)
def stab(b, ps, d=.42, v=1., bright=.8): pad(b, ps, d, v * 2.0, bright, .006, .22)
# ---- FluidSynth: one instrument = one track
P = {}
def key(ins, b, ps, d, v):
    for i, q in enumerate(ps if isinstance(ps, (list, tuple)) else [ps]): P.setdefault(ins, []).append((max(0, b * .5 + float(R.normal(0, .004)) + .006 * i), q, d * .5, int(np.clip(v + R.normal(0, 2), 8, 122))))
PROG = dict(piano=0, celesta=8, marimba=12, harp=46, strings=48, slow=49, pizz=45, choir=52)
def play(ins, ns):
    ev = [];
    for t, p, d, v in ns: ev += [(t, 1, p, v), (t + d, 0, p, 0)]
    ev.sort(key=lambda e: (e[0], e[1])); tk = 960; vl = lambda n: bytes([n]) if n < 128 else bytes([(n >> 7) | 128, n & 127]) if n < 16384 else bytes([(n >> 14) | 128, (n >> 7 & 127) | 128, n & 127]); D = b'\x00' + bytes([0xC0, PROG[ins]]) + b'\x00\xb0\x5b\x00\x00\xb0\x5d\x00'; last = 0
    for t, on, p, v in ev: k = int(round(t * 2 * tk)); D += vl(k - last) + bytes([0x90 if on else 0x80, p, v]); last = k
    D += b'\x00\xff\x2f\x00'; mid = b'MThd' + struct.pack('>IHHH', 6, 0, 1, tk) + b'MTrk' + struct.pack('>I', len(D) + 7) + b'\x00\xff\x51\x03' + (500000).to_bytes(3, 'big') + D; k = f'{CACHE}/{hashlib.md5(mid).hexdigest()}.npy'
    if not os.path.exists(k): f = tempfile.mktemp('.mid'); open(f, 'wb').write(mid); subprocess.run(['fluidsynth', '-ni', '-q', '-R', '0', '-C', '0', '-g', '.5', '-r', str(SR), '-F', f + '.wav', '/usr/share/sounds/sf3/MuseScore_General.sf3', f], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); x, _ = sf.read(f + '.wav'); os.remove(f); os.remove(f + '.wav'); np.save(k, x.astype(np.float32))
    x = np.load(k); y = np.zeros((N, 2)); n = min(N, len(x)); y[:n] = x[:n]; return y
# ======== the song. The chords turn every four beats: Bm9, Gmaj9, D/F#, Asus. V: the five strings of each chord, from the lowest line to the highest
V = dict(Bm=['B3', 'F#4', 'A4', 'C#5', 'F#5'], G=['G3', 'D4', 'B4', 'D5', 'F#5'], D=['F#3', 'D4', 'A4', 'D5', 'E5'], A=['A3', 'E4', 'B4', 'C#5', 'E5'], Dh=['D3', 'A3', 'F#4', 'A4', 'D5']); V = {k: [m(q) for q in v] for k, v in V.items()}
B_ = dict(Bm=m('B1'), G=m('G1'), D=m('F#1'), A=m('A1'), Dh=m('D1') + 12); C_ = dict(Bm=['D4', 'F#4', 'A4', 'C#5'], G=['D4', 'F#4', 'A4', 'B4'], D=['D4', 'F#4', 'A4', 'E5'], A=['D4', 'E4', 'A4', 'C#5'], Dh=['D4', 'F#4', 'A4', 'E5']); C_ = {k: [m(q) for q in v] for k, v in C_.items()}
LOOP = ['Bm', 'G', 'D', 'A']; ch = lambda b: 'G' if 132 <= b < 136 else 'A' if 136 <= b < 140 else LOOP[int((b - (32 if b < 104 else 104)) // 4) % 4]
GR = [(0, 0, 1.), (.5, 2, .62), (.75, 3, .5), (1.25, 4, .85), (1.75, 1, .55), (2., 2, .72), (2.5, 3, .6), (2.75, 1, .5), (3.25, 4, .8), (3.75, 2, .55)]     # the figure: three, three, two
def figure(b, c, v=.8, skip=(), up=0):
    for a, l, k in GR:
        if (a not in skip): pluck(b + a, l, V[c][l] + up, v * k)
def groove(b, n, k=1., h=1., cl=1., sh=1.):
    for i in range(n):
        if k: kick(b + i, .95 * k)
        if cl and i % 2: clap(b + i, .9 * cl)
        if h: hat(b + i + .5, .9 * h, 1)
        if sh: [shake(b + i + j / 4, sh * (.9 if j == 2 else .5)) for j in range(4)]
def low(b, c, v=1.):
    for a, d in ((0, .7), (.75, .45), (1.5, .45), (2.25, .7), (3., .45), (3.5, .4)): bass(b + a, B_[c] + (12 if a in (1.5, 3.5) else 0), d, v)
# 0 · one line, then five
pluck(0, 2, m('D4'), 1., 4.); boom(0, .55); pad(0, [m('D3'), m('A3')], 15, .55, .1, 2.5)
pluck(2, 2, m('A4'), .62, 3.); pluck(3, 2, m('D5'), .55, 3.); pluck(4, 2, m('D4'), .9, 3.5); snap(5, .5); pluck(6, 2, m('F#5'), .6, 3.); snap(7, .6); pluck(7, 2, m('E5'), .5, 2.)
for i, (l, p) in enumerate(((2, 'D4'), (1, 'A3'), (3, 'F#4'), (0, 'D3'), (4, 'A4'))): pluck(8 + i * .5, l, m(p), .85, 3.5)
snap(9, .7); snap(11, .8); boom(8, .4); pad(8, [m('D3'), m('A3'), m('F#4'), m('E4')], 7, .7, .3, 1.2)
for i, (l, p) in enumerate(((4, 'E5'), (3, 'D5'), (2, 'A4'), (1, 'F#4'), (0, 'D4'))): pluck(12 + i * .25, l, m(p), .7, 2.4)
[snap(13 + i, .8) for i in (0, 2)]; [pluck(14 + i * .25, i % 5, V['Dh'][i % 5] + 12 * (i // 5), .45 + .06 * i, 1.6) for i in range(8)]; rise(13, 16, .55)
# 16 · before and after: the line crosses, and lands
for k, b in enumerate((16, 24)):
    c0, c1 = (('G', 'D'), ('Bm', 'A'))[k]; boom(b, .5); pad(b, C_[c0], 4, .8, .18, .4); pluck(b, 0, V[c0][0], .9, 3); pluck(b + .5, 2, V[c0][2], .5); pluck(b + 1.25, 3, V[c0][3], .5); snap(b + 1, .7)
    gliss(b + 2, b + 4, 50 if k == 0 else 54, .55); whoosh(b + 1.8, b + 4.3, .9); boom(b + 4, .8); clap(b + 4, .6); figure(b + 4, c1, .85); pad(b + 4, C_[c1], 4, 1., .45, .05); key('piano', b + 4, [V[c1][0] - 12] + C_[c1], 3.6, 66); [snap(b + 5 + 2 * i, .8) for i in (0, 1)]; [shake(b + 4 + i / 4, .5) for i in range(16)]; kick(b + 4, .8); kick(b + 6.5, .6)
rise(28.5, 32, 1.); [clap(31 + i / 4, .35 + .15 * i) for i in range(4)]
# 32 … 88 · the song
for b in range(32, 88, 4):
    c = ch(b); quiet = 64 <= b < 72; thin = 80 <= b < 88; figure(b, c, .9 if not thin else .8)
    if not quiet: groove(b, 4, 1., 0 if thin else 1., 1., .9)
    else: [kick(b + i, .75) for i in (0, 2.5)]; [snap(b + i, .9) for i in (1, 3)]; [shake(b + i / 4, .55) for i in range(16)]
    low(b, c, .95 if not quiet else .7); pad(b, C_[c], 4, .85 if not quiet else 1.05, .42 if not quiet else .22, .03)
    key('piano', b, [V[c][0] - 12, V[c][0]], 3.5, 62)
    if 40 <= b < 64 or b >= 72: [stab(b + a, C_[c], .3, .55 if not thin else .4) for a in (.5, 1.5, 2.25, 3.5)]
    if 48 <= b < 64 or 72 <= b < 80: [key('marimba', b + a / 4, V[c][(a * 3 + 1) % 5] + 12, .3, 60 if a % 3 else 78) for a in range(0, 16)]
    if b in (44, 60, 76): [clap(b + 3.5 + i / 4, .4) for i in range(2)]
for b, p, d in ((48, 'F#5', 3), (51, 'E5', 1), (52, 'D5', 3), (55, 'E5', 1), (56, 'F#5', 2.5), (58.5, 'A5', 1.5), (60, 'E5', 4), (72, 'F#5', 3), (75, 'A5', 1), (76, 'B5', 2.5), (78.5, 'A5', 1.5)): key('strings', b, [m(p), m(p) - 12], d, 70)
[pluck(64 + i, i % 5, V[ch(64 + i)][4 - i % 5] + 12, .5, 2.) for i in range(8)]                                 # the points of the price
rise(28 + 8, 40, .4); rise(60, 64, .5); boom(32, 1.); boom(48, .7); boom(64, .6); boom(72, .8); boom(80, .5); rise(85, 88, .8); [clap(86 + i / 2, .5) for i in range(2)]; [clap(87 + i / 4, .4 + .12 * i) for i in range(4)]
# 88 · the neurons: almost nothing, a heart, and pulses
boom(88, 1.); pad(88, [m('B2'), m('F#3')] + C_['Bm'], 8, 1.25, .16, .8, 2.4); pad(96, [m('G2'), m('D3')] + C_['G'], 4, 1.3, .22, .8, 2.); pad(100, [m('A2'), m('E3')] + C_['A'], 4, 1.4, .4, .5, 1.)
for b in range(88, 104, 2): t = T(.3); x = np.sin(2 * np.pi * np.cumsum(40 + 34 * np.exp(-t * 26)) / SR) * np.exp(-t * 12); [put(b + a, 'low', x * .55, v) for a, v in ((0, 1.), (.36, .6))]; drums.append([b, 'h', 1])
for i, (b, l, p) in enumerate(((89, 3, 'C#6'), (90.5, 1, 'F#5'), (91.25, 4, 'D6'), (92.5, 2, 'A5'), (93.25, 0, 'B4'), (94, 4, 'F#6'), (95, 3, 'C#6'), (95.5, 1, 'A5'), (96.5, 2, 'B5'), (97, 4, 'F#6'), (97.75, 0, 'D5'), (98.5, 3, 'D6'), (99.25, 1, 'A5'))): pluck(b, l, m(p), .5, 3.2); key('celesta', b, m(p), 1.5, 44)
key('choir', 88, [m('F#4'), m('B4')], 8, 46); key('choir', 96, [m('D4'), m('B4')], 4, 50); key('choir', 100, [m('E4'), m('A4'), m('C#5')], 4, 58); rise(97, 104, 1.1); [pluck(100 + i / 4, i % 5, V['A'][i % 5] + 12 * (i // 8), .3 + .035 * i, 1.4) for i in range(16)]; [clap(102 + i / 2, .3) for i in range(2)]; [clap(103 + i / 4, .35 + .1 * i) for i in range(4)]
# 104 … 140 · again, wider; the phone (120) is light; the last rows (132) climb
for b in range(104, 140, 4):
    c = ch(b); ph = 120 <= b < 132; figure(b, c, .9); low(b, c, 1. if not ph else .75); key('piano', b, [V[c][0] - 12, V[c][0]], 3.5, 64); pad(b, C_[c], 4, .95 if not ph else .7, .5 if not ph else .25, .03)
    if ph: [kick(b + i, .8) for i in (0, 1.5, 2.5)]; [snap(b + i, 1.) for i in (1, 3)]; [shake(b + i / 4, .7) for i in range(16)]; [key('marimba', b + a / 4, V[c][(a * 2) % 5] + 12, .3, 66 if a % 3 else 84) for a in range(16)]
    else: groove(b, 4, 1., 1., 1., 1.); [stab(b + a, C_[c], .3, .62) for a in (.5, 1.5, 2.25, 3.5)]; [key('marimba', b + a / 4, V[c][(a * 3 + 1) % 5] + 12, .3, 60 if a % 3 else 80) for a in range(16)]
for b, p, d in ((104, 'F#5', 3), (107, 'E5', 1), (108, 'D5', 3), (111, 'E5', 1), (112, 'F#5', 2.5), (114.5, 'A5', 1.5), (116, 'C#6', 4), (132, 'D6', 2), (134, 'B5', 2), (136, 'C#6', 1), (137, 'D6', 1), (138, 'E6', 2)): key('strings', b, [m(p), m(p) - 12], d, 76)
for i in range(5): pluck(104 + i, i, V[ch(104 + i)][i] + 12, .8, 2.4)                                             # the five screens
boom(104, 1.); boom(112, .5); boom(120, .6); gliss(122, 124, 54, .5); whoosh(121.8, 124.3, .8); boom(124, .5); rise(117, 120, .5); rise(132, 140, 1.); boom(132, .8); [clap(138 + i / 2, .35) for i in range(2)]; [clap(139 + i / 4, .4 + .12 * i) for i in range(4)]
# 140 · and next: the heart again, three wallets meet (leave 144, 144.5, 146; arrive 146, 146.5, 148), and the phone rings (150)
boom(140, 1.); pad(140, [m('B2'), m('F#3')] + C_['Bm'], 8, 1.25, .2, .05, 1.4); key('choir', 140, [m('F#4'), m('B4')], 8, 50); key('piano', 140, [m('B1'), m('B2'), m('F#3')], 6, 70)
for b in range(140, 156, 2): t = T(.3); x = np.sin(2 * np.pi * np.cumsum(40 + 34 * np.exp(-t * 26)) / SR) * np.exp(-t * 12); [put(b + a, 'low', x * .55, v) for a, v in ((0, 1.), (.36, .6))]; drums.append([b, 'h', 1])
for b, l, p, v in ((140, 2, 'B3', 1.), (141, 1, 'F#4', .8), (142.5, 0, 'D5', .4), (143.25, 3, 'C#5', .45), (144, 1, 'F#5', .75), (144.5, 0, 'B4', .75), (145, 2, 'A4', .35), (146, 3, 'C#6', .85), (146.5, 2, 'F#5', .5), (147, 4, 'A5', .4)): pluck(b, l, m(p), v, 3.4); v > .7 and key('celesta', b, m(p), 1.6, 50)
rise(144.5, 148, .9); boom(148, 1.); pad(148, [m('G2'), m('D3')] + C_['G'], 4, 1.2, .4, .04, .6); pad(152, [m('A2'), m('E3')] + C_['A'], 4, 1.25, .55, .1, .5); key('piano', 148, [m('G2'), m('D3'), m('B3')], 3.6, 66); key('piano', 152, [m('A2'), m('E3'), m('C#4')], 3.6, 68)
[pluck(148 + i * .125, 3 + i % 2, V['G'][i % 5] + 12 * (1 + i // 5), .3 + .03 * i, 1.6) for i in range(8)]                          # the gold runs from the synapse to the phone
for b, c in ((148, 'G'), (152, 'A')): figure(b, c, .62, (0, 2., 2.5) if b == 148 else (0,)); [kick(b + i, .7) for i in (0, 1.5, 2.5)]; [snap(b + i, .85) for i in (1, 3)]; [shake(b + i / 4, .5) for i in range(16)]
for b, L, v in ((150, ('D6', 'A6'), 92), (152, ('E6',), 74), (153.5, ('C#6',), 70)): [key(k, b + i * .125, m(p), 1.4, v - (k == 'marimba') * 14) for i, p in enumerate(L) for k in ('celesta', 'marimba')]; pluck(b, 3, m(L[0]) - 12, .85 if b == 150 else .6, 3.)
rise(152, 156, 1.); [clap(154 + i / 2, .3) for i in range(2)]; [clap(155 + i / 4, .4 + .12 * i) for i in range(4)]
# 156 · home, on one line
boom(156, 1.1); pad(156, [m('D2') + 12, m('A3')] + C_['Dh'], 9, 1.3, .4, .03, 3.); key('piano', 156, [m('D2'), m('D3'), m('A3'), m('F#4'), m('E5')], 8, 76); key('strings', 156, [m('D4'), m('A4'), m('F#5')], 8, 60)
for i, (l, p) in enumerate(((0, 'D3'), (1, 'A3'), (2, 'F#4'), (3, 'A4'), (4, 'D5'))): pluck(156 + i * .25, l, m(p), .9, 4.)
for b, l, p, v in ((158, 3, 'E5', .6), (159, 4, 'F#5', .6), (160, 2, 'A4', .55), (161, 3, 'D5', .5), (162, 2, 'D4', .9), (164, 2, 'D5', .4)): pluck(b, l, m(p), v, 4.)
[snap(b, .6) for b in (141, 143, 145)]
# the only effect that is not music: the click of the site, when the pointer or the thumb touches it (render_sfx.js tick)
for b in (73, 74.5, 76, 77.5, 126, 128, 130): x = np.fromfile(A + '/sfx/tick.f32', np.float32).reshape(-1, 2); put(b, 'keys', x * (.5 / np.abs(x).max()), .16)
# ======== the mix
def bands(x, n): S = np.abs(np.fft.rfft(x.mean(1) * np.hanning(len(x)))) ** 2; f = np.fft.rfftfreq(len(x), 1 / SR); print(n, ' '.join(f'{c}:{10 * np.log10(S[(f > c / 1.41) & (f < c * 1.41)].sum() / S.sum() + 1e-12):.0f}' for c in (31, 63, 125, 250, 500, 1000, 2000, 4000, 8000, 16000)))
def mix():
    with ThreadPoolExecutor(4) as ex: tr = dict(zip(P, ex.map(lambda q: play(*q), list(P.items()))))
    LV = dict(piano=.030, marimba=.020, strings=.030, celesta=.010, choir=.022, harp=.02)
    for k, x in tr.items(): act = np.abs(x).max(1) > 1e-4; x *= LV[k] / np.sqrt((x[act] ** 2).mean()); bus['keys'] += x * 1.5
    e = np.zeros(N)                                                                                                       # everything but the drums breathes with the kick
    for b, k, v in drums:
        if k == 'k': i = int(b * .5 * SR); n = int(.34 * SR); t = np.arange(n) / n; j = min(n, N - i); e[i:i + j] = np.maximum(e[i:i + j], (v * (1 - t) ** 1.6)[:j])
    duck = 1 - .50 * e; duck2 = 1 - .22 * e; bus['pad'] = filt(bus['pad'], 'high', 150) * duck[:, None]; bus['low'] *= (1 - .42 * e)[:, None]; bus['str'] *= duck2[:, None]; bus['keys'] = filt(bus['keys'], 'high', 110) * duck2[:, None]
    TG = dict(str=-20.5, drum=-21, low=-20.5, pad=-24.5, keys=-23.5, air=-35); lv = {k: 10 ** (TG[k] / 20) / np.sqrt((bus[k][:int(END * .5 * SR)] ** 2).mean()) for k in bus}; snd = dict(str=.42, drum=.09, low=0, pad=.30, keys=.40, air=.25)
    n = int(2.4 * SR); t = np.arange(n) / SR; ir = R.normal(size=(n, 2)) * np.exp(-t * 2.9)[:, None]; ir = filt(filt(ir, 'high', 260), 'low', 6200); ir[:int(.018 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0)).max(); S = sum(bus[k] * lv[k] * snd[k] for k in bus); S += .35 * np.concatenate([np.zeros((int(.375 * SR), 2)), (bus['str'] * lv['str'])[:-int(.375 * SR), ::-1]]) * .5   # and a dotted echo on the strings
    dry = sum(bus[k] * lv[k] for k in bus); wet = np.stack([fftconvolve(S[:, c], ir[:, c])[:N] for c in (0, 1)], 1); z = dry + wet * .85
    z = filt(z, 'high', 28); z = z[:int(END * .5 * SR)]; g = np.sqrt(np.maximum(1e-9, np.convolve((z ** 2).mean(1)[::480], np.hanning(26) / np.hanning(26).sum(), 'same'))); ref = np.percentile(g, 85); gr = np.minimum(1, (g / ref) ** -.22); gr = np.interp(np.arange(len(z)), np.arange(len(gr)) * 480, gr); z *= gr[:, None]; z = np.tanh(z / np.percentile(np.abs(z), 99.9) * .95); f = int(2.2 * SR); z[-f:] *= (np.cos(np.linspace(0, np.pi, f)) * .5 + .5)[:, None]
    p = f'{A}/_film.wav'; sf.write(p, z * .7, SR, 'PCM_24')
    def meas(q): e = subprocess.run(['ffmpeg', '-hide_banner', '-i', q, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('Summary')[1]; return [float(e.split(k)[1].split()[0]) for k in ('I:', 'LRA:', 'Peak:')]
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', p, '-af', f'volume={-14 - meas(p)[0]}dB,alimiter=limit=0.84:attack=4:release=120:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', f'{A}/film.wav'], check=True); os.remove(p); x, _ = sf.read(f'{A}/film.wav'); print(f'{len(x) / SR:.2f}s', 'LUFS LRA peak', meas(f'{A}/film.wav'))
    bands(x[int(20 * SR):int(28 * SR)], 'song'); bands(x[int(45 * SR):int(50 * SR)], 'neurons'); return x
if __name__ == '__main__':
    x = mix(); json.dump(dict(end=END, notes=sorted(notes), runs=sorted(runs), drums=sorted(drums, key=lambda d: d[0])), open(HERE + '/data/notes.json', 'w')); print(len(notes), 'notes', len(drums), 'drums')
    e = [round(float(20 * np.log10(np.sqrt((x[int(b * .5 * SR):int((b + 4) * .5 * SR)] ** 2).mean()) + 1e-9)), 1) for b in range(0, END, 4)]; print('level by bar', e)

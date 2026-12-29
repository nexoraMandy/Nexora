#!/usr/bin/env python3
"""The music of the five films. python3 music.py v1 … → audio/v1.wav (48 kHz). b = beats of half a second, as in vN.js.
Melodies: old carols whose authors died long ago (Leontovych's bells, 1916; Tchaikovsky's Sugar Plum Fairy, 1892; God Rest Ye Merry; Auld Lang Syne), arranged here; v5 is original.
Played by FluidSynth (MuseScore General, MIT). The only effects are the ones of the site, at their own volume (render_sfx.js)."""
import hashlib, json, os, re, struct, subprocess, sys, tempfile
import numpy as np, soundfile as sf
from concurrent.futures import ThreadPoolExecutor
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; HERE = os.path.dirname(os.path.abspath(__file__)); A = HERE + '/audio'; os.makedirs(A, exist_ok=True); CACHE = os.path.join(os.environ.get('NXV_WORK', tempfile.gettempdir()), 'stems'); os.makedirs(CACHE, exist_ok=True)
PROG = dict(piano=0, celesta=8, glock=9, box=10, vibes=11, marimba=12, bells=14, bass=32, violin=40, cello=42, trem=44, pizz=45, harp=46, timp=47, str=48, slow=49, choir=52, horn=60, brass=61, oboe=68, clar=71, flute=73, mute=59, muted=59, upright=32, tenor=66, ep=4)
hz = lambda m: 440 * 2 ** ((m - 69) / 12); T = lambda d: np.arange(int(d * SR)) / SR
filt = lambda x, kind, f, o=2: sosfilt(butter(o, f, kind, fs=SR, output='sos'), x, axis=0)
NOTE = {n: i for i, n in enumerate(['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'])} | {'Db': 1, 'Eb': 3, 'Gb': 6, 'Ab': 8, 'Bb': 10}
def m(s): r = re.match(r'([A-G][#b]?)(-?\d)$', s); return NOTE[r[1]] + 12 * (int(r[2]) + 1)
def ms(s): return [m(q) for q in s.split()]
class Band:
    def __init__(o, name):
        o.name = name; o.end = float(re.search(r'END = ([\d.]+)', open(f'{HERE}/{name}.js').read())[1]) * .5; o.N = int((o.end + 6) * SR); o.P = {}; o.fx = np.zeros((o.N, 2)); o.vo = np.zeros(o.N); o.r = np.random.default_rng(5); o.lvl = {}
    def n(o, ins, b, p, d, v, hum=1.):                                              # one note or a chord: at beat b, d beats long, v = how strong
        for i, q in enumerate(p if isinstance(p, (list, tuple)) else [p]): o.P.setdefault(ins, []).append((max(0, b * .5 + hum * (o.r.normal(0, .005) + .008 * i)), q, max(.05, d * .5), int(np.clip(v + o.r.normal(0, 2.2) * hum, 6, 124))))
    def line(o, ins, b, s, v, step=1., d=None, up=0):                               # 'D5:2 E5:1 -:1' → notes one after the other, lengths in steps
        for q in s.split(): p, _, l = q.partition(':'); l = float(l or 1); (p != '-') and o.n(ins, b, [m(x) + up for x in p.split('+')], l * step * (d or .96), v); b += l * step
        return b
    def sfx(o, b, name, g=1.): x = np.fromfile(f'{A}/sfx/{name}.f32', np.float32).reshape(-1, 2) * g; i = int(b * .5 * SR); k = min(len(x), o.N - i); o.fx[i:i + k] += x[:k]
    def voice(o, b, text, g=1., cut=None):                                                    # a line that Mandy has already recorded for the site; → what the film needs to write it as she says it
        h = 0x811c9dc5
        for c in text: h = ((h ^ ord(c)) * 0x01000193) & 0xffffffff
        f = f'{HERE}/../../assets/vo/en/{h:08x}.bt1.mp3'; w = tempfile.mktemp('.wav'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-ac', '1', '-ar', str(SR), w], check=True); x, _ = sf.read(w); os.remove(w); x = x if cut is None else x[int(cut[0] * SR):int(cut[1] * SR)] * np.minimum(1, np.minimum(np.arange(int(cut[1] * SR) - int(cut[0] * SR)), np.arange(int(cut[1] * SR) - int(cut[0] * SR))[::-1]) / (.012 * SR))[:len(x[int(cut[0] * SR):int(cut[1] * SR)])]; i = int(b * .5 * SR); o.vo[i:i + len(x)] += x * g
        e = [float(np.sqrt((x[k:k + 1600] ** 2).mean())) for k in range(0, len(x), 1600)]; t = max(e); return dict(s=text, b=b, d=len(x) / SR * 2, e=[round(min(1, v / t), 3) for v in e])
    def low(o, b, p, d, g=.3): t = T(d * .5); f = hz(p); e = np.minimum(1, t / .25) * np.minimum(1, np.maximum(0, d * .5 - t) / .6); x = (np.sin(2 * np.pi * f * t) + .2 * np.sin(4 * np.pi * f * t)) * e * g; i = int(b * .5 * SR); k = min(len(x), o.N - i); o.fx[i:i + k] += x[:k, None] * .30
    def play(o, ins, notes):
        dr = ins.startswith('kit'); prog = (int(ins[4:]) if '.' in ins else 48) if dr else PROG[ins.split('.')[0]]; c = 9 if dr else 0; ev = []
        for t, p, d, v in notes: ev += [(t, 1, p, v), (t + d, 0, p, 0)]
        ev.sort(key=lambda e: (e[0], e[1])); tk = 960; vl = lambda n: bytes([n]) if n < 128 else bytes([(n >> 7) | 128, n & 127]) if n < 16384 else bytes([(n >> 14) | 128, (n >> 7 & 127) | 128, n & 127])
        D = b'\x00' + bytes([0xC0 | c, prog]) + b'\x00' + bytes([0xB0 | c, 91, 0]) + b'\x00' + bytes([0xB0 | c, 93, 0]); last = 0
        for t, on, p, v in ev: k = int(round(t * 2 * tk)); D += vl(k - last) + bytes([(0x90 if on else 0x80) | c, p, v]); last = k
        D += b'\x00\xff\x2f\x00'; mid = b'MThd' + struct.pack('>IHHH', 6, 0, 1, tk) + b'MTrk' + struct.pack('>I', len(D) + 7) + b'\x00\xff\x51\x03' + (500000).to_bytes(3, 'big') + D
        key = f'{CACHE}/{hashlib.md5(mid).hexdigest()}.npy'                        # an instrument that did not change is not played again
        if os.path.exists(key): x = np.load(key); y = np.zeros((o.N, 2)); k = min(o.N, len(x)); y[:k] = x[:k]; return y
        f = tempfile.mktemp('.mid'); open(f, 'wb').write(mid); subprocess.run(['fluidsynth', '-ni', '-q', '-R', '0', '-C', '0', '-g', '.5', '-r', str(SR), '-F', f + '.wav', '/usr/share/sounds/sf3/MuseScore_General.sf3', f], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); x, _ = sf.read(f + '.wav'); os.remove(f); os.remove(f + '.wav'); np.save(key, x.astype(np.float32)); y = np.zeros((o.N, 2)); k = min(o.N, len(x)); y[:k] = x[:k]; return y
    def mix(o, lv, lufs=-15., fade=2.2, room=1.9, wet=.34):                          # lv: {instrument: (level, pan −1…1, how far, [low-pass])}
        dry = np.zeros((o.N, 2)); send = np.zeros((o.N, 2))
        with ThreadPoolExecutor(4) as ex: snd = dict(zip(o.P, ex.map(lambda q: o.play(*q), list(o.P.items()))))   # the instruments side by side
        for ins, notes in o.P.items():
            g, pan, far, *lp = lv[ins]; x = snd.pop(ins); x = filt(x, 'low', lp[0]) if lp else x; act = np.abs(x).max(1) > 1e-4; x *= g / max(1e-9, np.sqrt((x[act] ** 2).mean())); mid = x.mean(1); x = .35 * x + .65 * np.stack([mid * np.cos((pan + 1) * np.pi / 4), mid * np.sin((pan + 1) * np.pi / 4)], 1) * 1.41; dry += x * (1 - .45 * far); send += x * (.35 + far)
        n = int(room * 2.2 * SR); t = np.arange(n) / SR; ir = o.r.normal(size=(n, 2)) * np.exp(-t / (room * .36))[:, None]; ir = filt(filt(ir, 'high', 240), 'low', 5600); ir[:int(.022 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0)).max(); rev = np.stack([fftconvolve(send[:, c], ir[:, c])[:o.N] for c in (0, 1)], 1)
        z = filt(dry + rev * wet, 'high', 30) + o.fx * .5
        if getattr(o, 'post', None): z = o.post(z)                                  # the film may turn a piece of the sound around
        if o.vo.any():                                                              # under her voice the music steps back, like on the site
            on = (np.convolve(np.abs(o.vo[::480]), np.ones(40) / 40, 'same') > .004).astype(float); on = np.convolve(on, np.hanning(46) / np.hanning(46).sum(), 'same'); d = np.interp(np.arange(o.N), np.arange(len(on)) * 480, on); lev = np.sqrt((z[np.abs(z).max(1) > 1e-3] ** 2).mean()); v = filt(o.vo, 'high', 90); v *= lev * 1.75 / np.sqrt((v[np.abs(v) > 1e-3] ** 2).mean()); z = z * (1 - .58 * d)[:, None] + v[:, None]
        z = z[:int(o.end * SR)]; f = int(fade * SR); z[-f:] *= (np.cos(np.linspace(0, np.pi, f)) * .5 + .5)[:, None]; k = int(.01 * SR); z[:k] *= np.linspace(0, 1, k)[:, None]; z *= .7 / np.abs(z).max(); p = f'{A}/_{o.name}.wav'; sf.write(p, z, SR, 'PCM_24')
        def meas(q): e = subprocess.run(['ffmpeg', '-hide_banner', '-i', q, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('Summary')[1]; return [float(e.split(k)[1].split()[0]) for k in ('I:', 'Peak:')]
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', p, '-af', f'volume={lufs - meas(p)[0]}dB,alimiter=limit=0.85:attack=6:release=180:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', f'{A}/{o.name}.wav'], check=True); os.remove(p); print(o.name, f'{len(z) / SR:.2f}s', meas(f'{A}/{o.name}.wav'))


# ---- 1 · Leontovych's bells. A bar is two beats of the film (three quarters). When the pyramid turns, the four notes are played upside down; when the dev is verified, in major
def v1():
    o = Band('v1'); Q = 2 / 3; bell = lambda b, ins, v, ps='Bb5 A5 Bb5 G5', up=0, d=1.: [o.n(ins, b + a * Q, p + up, l * Q * d, v + k) for p, a, l, k in zip(ms(ps), (0, 1, 1.5, 2), (1, .5, .5, 1), (6, 0, -4, 1))]
    MIN = ms('G2 F2 Eb2 D2'); CH = {'Gm': 'G3 Bb3 D4 G4', 'F': 'A3 C4 F4 A4', 'Eb': 'G3 Bb3 Eb4 G4', 'D': 'A3 D4 F#4 A4', 'Cm': 'G3 C4 Eb4 G4', 'Bb': 'F3 Bb3 D4 F4', 'G': 'G3 B3 D4 G4', 'Dm': 'A3 D4 F4 A4', 'D/F#': 'A3 D4 F#4 A4', 'Em': 'G3 B3 E4 G4', 'C': 'G3 C4 E4 G4'}
    for k in range(4): bell(2 * k, 'celesta', 58 + 3 * k)                             # 0 Mandy
    o.n('slow', 0, ms('G3 D4'), 8, 34); o.n('harp', 0, m('G2'), 6, 50); o.n('glock', 6, m('D6'), 2, 34)
    for k in range(4, 8):                                                             # 8 the pyramid builds
        b = 2 * k; bell(b, 'celesta', 66); bell(b, 'harp', 48, up=-12); o.n('pizz', b, MIN[k % 4] + 12, 1, 62); o.n('slow', b, ms(CH[['Gm', 'F', 'Eb', 'D'][k % 4]])[:3], 2, 42)
    o.n('timp', 14.6, m('D3'), .6, 30); o.n('timp', 15.2, m('D3'), .8, 40)
    for k in range(8, 12):                                                            # 16 it turns: upside down
        b = 2 * k; bell(b, 'celesta', 68, 'G5 A5 G5 Bb5'); bell(b, 'harp', 56, 'G4 A4 G4 Bb4'); o.n('cello', b, ms('G2 A2 Bb2 C3')[k % 4], 2, 60); o.n('slow', b, ms(CH[['Gm', 'Dm', 'Bb', 'Cm'][k % 4]])[:3], 2, 46)
    o.n('glock', 16, m('G6'), 2, 44); o.n('glock', 18.6, m('D6'), 3, 48)
    for k in range(12, 33):                                                           # 24 the dev · 38 the tokens · 50 the wallets: each one wider
        b = 2 * k; j = (k - 12) % 4; c = ['Gm', 'F', 'Eb', 'D'][j]; s = 0 if b < 38 else 1 if b < 50 else 2; bell(b, 'celesta', 64 + 4 * s); s and bell(b, 'glock', 38 + 6 * s, up=12 if s == 2 else 0); bell(b, 'pizz', 48 + 7 * s, up=-12); o.n('str', b, ms(CH[c]), 2, 44 + 9 * s); o.n('cello', b, MIN[j], 2, 58 + 6 * s); s and o.n('bass', b, MIN[j], 1.6, 60)
        if s: [o.n('kit', b + q * Q, 83, .3, (54, 34, 40)[q] + 8 * s) for q in range(3)]
        if s == 2: o.n('timp', b, MIN[j] + (12 if MIN[j] < 40 else 0), 1.6, 50 + (k - 25) * 3); o.n('choir', b, [x + 12 for x in ms(CH[c])[:3]], 2, 44)
    for b0, s, v in ((30, 'D5:1.5 D5:.5 C5:1 Bb4:3 C5:1.5 C5:.5 Bb4:1 A4:3', 56), (38, 'G4:3 Bb4:3 D5:3 C5:3 Bb4:3 A4:3', 60), (50, 'G5:3 F5:3 Eb5:3 D5:3 D5:1.5 D5:.5 C5:1 Bb4:3 C5:1.5 C5:.5 Bb4:1 A4:3', 72)): o.line('horn', b0, s, v, Q); b0 == 50 and o.line('str', b0, s, v + 4, Q, up=12)
    o.sfx(54, 'tick', 1.)
    # 66 one new layer: almost nothing · 71 the star · 72 the same four notes, in major
    o.n('bells', 66, m('G4'), 5, 60); o.n('slow', 66, ms('G3 D4'), 5, 34); [o.n('celesta', 67 + i * 1.0, p, 2, 46) for i, p in enumerate(ms('Bb5 A5 Bb5 G5'))]
    for i, p in enumerate(ms('D5 G5 A5 B5 D6 G6 B6')): o.n('harp', 71 + i * .14, p, 3, 46 + 3 * i)
    o.n('bells', 72, m('G4'), 6, 82); o.n('timp', 72, m('G2'), 3, 66); o.n('choir', 72, ms('G4 B4 D5 G5'), 4, 60)
    MJ = [('G', 'G2'), ('D/F#', 'F#2'), ('Em', 'E2'), ('C', 'C3')]
    for k in range(36, 43): b = 2 * k; c, l = MJ[k % 4]; bell(b, 'celesta', 70, 'B5 A5 B5 G5'); bell(b, 'harp', 52, 'B4 A4 B4 G4'); o.n('str', b, ms(CH[c]), 2, 58); o.n('cello', b, m(l), 2, 62); o.n('pizz', b, m(l) + 12, 1, 54)
    o.line('horn', 74, 'D5:3 B4:3 G4:3 A4:3 B4:3 D5:3', 60, Q)
    for i, b in enumerate((80, 80.7, 81.4)): o.n('glock', b, ms('D6 G6 B6')[i], 2, 56)                  # the three checks
    # 86 no public dev: minor, few notes · 90 the mark
    for k, (c, l) in enumerate([('Gm', 'G2'), ('Eb', 'Eb2'), ('Gm', 'G2'), ('Cm', 'C3'), ('Eb', 'Eb2'), ('D', 'D2')]): b = 86 + 2 * k; o.n('slow', b, ms(CH[c])[:3], 2, 40); o.n('cello', b, m(l), 2, 50); o.n('celesta', b, m('Bb5'), 1, 48); o.n('celesta', b + 4 / 3, m('G5'), 1, 42)
    o.n('timp', 90, m('G2'), 2, 88); o.n('bells', 90, m('G3'), 5, 66); o.n('pizz', 90, ms('G2 G3'), 1, 80)
    # 98 the tree · 100 its star · 106 the end
    for k in range(49, 57): b = 2 * k; c, l = MJ[(k - 49) % 4]; v = 6 if b < 106 else -4; bell(b, 'celesta', 72 + v, 'B5 A5 B5 G5'); bell(b, 'glock', 46 + v, 'B5 A5 B5 G5'); bell(b, 'pizz', 54 + v, 'B4 A4 B4 G4'); o.n('str', b, ms(CH[c]), 2, 62 + v); o.n('cello', b, m(l), 2, 64 + v); o.n('choir', b, [x + 12 for x in ms(CH[c])[:3]], 2, 50 + v); [o.n('kit', b + q * Q, 83, .3, (58, 38, 44)[q] + v) for q in range(3)]
    o.line('horn', 98, 'D5:3 E5:3 G5:3 A5:3 B5:6', 74, Q); o.n('timp', 98, m('G2'), 2, 70); o.n('timp', 100, m('G2'), 3, 84); o.n('bells', 100, m('G4'), 6, 84); o.n('bells', 106, m('D5'), 6, 58)
    for a, p in zip((0, .8, 1.3, 1.9), ms('B5 A5 B5 G5')): o.n('celesta', 114 + a, p, 4, 58 - 3 * a)
    o.n('str', 114, ms('G3 D4 G4 B4'), 5, 44); o.n('harp', 114, ms('G2 D3 G3 B3 D4 G4'), 5, 50); o.n('cello', 114, m('G2'), 5, 48)
    o.mix(dict(celesta=(.060, -.25, .35), harp=(.050, .35, .4), glock=(.026, .3, .6), slow=(.055, 0, .7, 3800), str=(.080, -.1, .6, 6500), cello=(.060, .3, .5, 3000), pizz=(.060, -.35, .5), bass=(.050, .1, .2), timp=(.070, .1, .7), choir=(.045, 0, .9, 4200), horn=(.060, .35, .8, 3600), bells=(.045, -.3, .8), kit=(.024, .15, .6)))


# ---- 2 · the Sugar Plum Fairy, at her own step: a bar is four beats of the film. The three lids open on 38, 40 and 42
def v2():
    o = Band('v2'); H = dict(Em=('E2 B2', 'G3 B3 E4'), G=('G2 D3', 'G3 B3 D4'), A=('A2 E3', 'A3 C#4 E4'), Am=('A2 E3', 'A3 C4 E4'), EB=('B2 E3', 'G3 B3 E4'), B7=('B2 F#3', 'A3 B3 D#4'), C=('C3 G3', 'G3 C4 E4'), D=('D3 A3', 'F#3 A3 D4'), Bm=('B2 F#3', 'F#3 B3 D4'), E=('E2 B2', 'G#3 B3 E4'))
    P1 = '-:1 G6:.5 E6:.5 G6:1 F#6:1 D#6:1 E6:1 D6:.5 D6:.5 D6:1 C#6:.5 C#6:.5 C#6:1 C6:.5 C6:.5 C6:1 B5:.5 E6:.5 C6:.5 E6:.5 B5:1'; P2 = '-:1 G5:.5 E5:.5 G5:1 F#5:1 C6:1 B5:1 G6:.5 G6:.5 G6:1 F#6:.5 F#6:.5 F#6:1 E6:.5 E6:.5 E6:1 D#6:.5 F#6:.5 E6:.5 F#6:.5 D#6:1'
    T1 = '-:1 B5:.5 G5:.5 B5:1 A5:1 A5:1 G5:1 B5:.5 B5:.5 B5:1 A5:.5 A5:.5 A5:1 A5:.5 A5:.5 A5:1 G5:.5 B5:.5 A5:.5 B5:.5 G5:1'; T2 = '-:1 B4:.5 B4:.5 B4:1 A4:1 E5:1 E5:1 B5:.5 B5:.5 B5:1 A5:.5 A5:.5 A5:1 G5:.5 G5:.5 G5:1 F#5:.5 A5:.5 G5:.5 A5:.5 F#5:1'
    C1 = 'Em Em Em G A Am EB B7'.split(); C2 = 'Em Em Am Em B7 C B7 B7'.split()
    def pit(b, cs, v=54, st=0):
        for i, c in enumerate(cs): lo, hi = H[c]; q = b + 2 * i; o.n('pizz', q, m(lo.split()[0]), .8, v + 8); o.n('pizz', q + 1, ms(hi), .6, v); st and o.n('str', q, ms(hi), 2.05, st); st and o.n('cello', q, m(lo.split()[0]), 2, st + 6)
    pit(0, ['Em', 'Em', 'Em', 'Em'], 46); o.n('slow', 0, ms('E3 B3'), 8, 30); o.n('glock', 0, m('B6'), 2, 30); o.n('glock', 4, m('E6'), 2, 32)
    pit(8, C1, 48); o.line('celesta', 8, P1, 68); o.line('celesta', 8, T1, 48)
    for i, p in enumerate(ms('B3 A3 G3 F#3 E3')): o.n('clar', 23.25 + i * .15, p, .5, 58)
    pit(24, C2, 54, 30); o.line('celesta', 24, P2, 72); o.line('celesta', 24, T2, 52); o.line('flute', 24, P2, 40, up=0)
    for j, b in enumerate((38, 40, 42)): [o.n('harp', b - .36 + i * .09, p, 2.4, 50 + 3 * i) for i, p in enumerate(ms(('B4 D#5 F#5 A5 B5', 'D5 G5 B5 D6 G6', 'E5 A5 C6 E6 A6')[j]))]; o.n('glock', b, ms('B6 D7 E7')[j], 2, 62); o.n('timp', b, ms('B2 G2 A2')[j], 1, 46)
    # 40 a warm turn to major, while the three parts of the site come out of the boxes
    B = 'G D Em C G D C'.split(); pit(40, B, 50, 50); o.line('str', 40, 'B4:1.5 D5:.5 G5:2 F#5:1.5 E5:.5 D5:2 E5:1.5 F#5:.5 G5:1.5 B5:.5 A5:1.5 G5:.5 E5:2 D5:2 B4:1.5 D5:.5 E5:1.5 F#5:.5', 66); o.line('horn', 40, 'D4:4 A3:4 B3:4 C4:4 B3:4 A3:4', 46); [o.n('celesta', 41 + 2 * i + .5 * k, p + 12 * (k > 1), .5, 42) for i, c in enumerate(B[:7]) for k, p in enumerate(ms(H[c][1])[:2])]; o.n('bass', 40, m('G2'), 2, 50)
    # 54 the map, 66 the phone: the theme walks, one instrument after the other
    pit(54, C1, 60, 44); o.line('celesta', 54, P1, 74); o.line('celesta', 54, T1, 54); o.line('glock', 54, P1, 40); o.line('pizz', 54, T1, 46)
    for i, p in enumerate(ms('B3 A3 G3 F#3 E3')): o.n('clar', 69.25 + i * .15, p, .5, 64)
    pit(70, ['Am', 'Em', 'B7', 'B7'], 60, 46); o.line('flute', 70, '-:1 A5:.5 C6:.5 E6:1 D#6:.5 E6:.5 G6:1 F#6:.5 E6:.5 D#6:2', 62); o.line('clar', 70, 'C4:2 B3:2 A3:2', 50); [o.n('celesta', 74 + i * .5, p, .6, 48 + 3 * i) for i, p in enumerate(ms('B4 D#5 F#5 A5 B5 D#6 F#6 A6'))]; [o.n('timp', 76 + i * .25, m('B2'), .3, 30 + 6 * i) for i in range(8)]
    # 78 the white page: everybody
    pit(78, C1[:7] + ['EB'], 68, 66); o.line('celesta', 78, P1, 84); o.line('glock', 78, P1, 56); o.line('str', 78, P1, 74); o.line('str', 78, T1, 62); o.line('flute', 78, P1, 56, up=0); [o.n('horn', 78 + 2 * i, ms(H[c][1])[:2], 2, 50) for i, c in enumerate(C1[:7])]; o.n('timp', 78, m('E2'), 2, 84); o.n('kit', 78, 49, 3, 46); [o.n('kit', 78 + i, 81, .4, 40 if i % 2 else 54) for i in range(14)]
    o.n('timp', 92, m('E2'), 2, 70); o.n('bells', 92, m('E5'), 6, 60)
    # 94 the end: in major
    o.n('str', 94, ms('G#3 B3 E4 G#4'), 9, 46); o.n('cello', 94, ms('E2 B2'), 9, 48); [o.n('harp', 94 + i * .25, p, 5, 58 - i) for i, p in enumerate(ms('E3 B3 E4 G#4 B4 E5 G#5 B5'))]; o.line('celesta', 97, 'G#6:.5 E6:.5 G#6:1 F#6:1 B5:1 E6:4', 60, d=1.5); o.n('glock', 101, m('E7'), 3, 40)
    o.mix(dict(celesta=(.070, -.2, .35), harp=(.050, .35, .4), glock=(.026, .3, .6), slow=(.050, 0, .7, 3800), str=(.070, -.1, .6, 6500), cello=(.055, .3, .5, 3000), pizz=(.066, -.1, .45), bass=(.040, .1, .2), timp=(.060, .1, .7), horn=(.045, .35, .8, 3600), bells=(.038, -.3, .8), kit=(.018, .15, .6), flute=(.040, -.3, .5), clar=(.055, .35, .4)))


# ---- 3 · God Rest Ye Merry, Gentlemen, for a small band in a dark room: a walking bass, brushes, vibraphone, a trumpet with its mute
def v3():
    o = Band('v3'); W = 2 / 3
    L = [o.voice(b, s) for b, s in ((9., 'Welcome back. Where were we?'), (12.9, "Let me check this dev's wallet."), (16.4, 'The dev never sold. Not one cent.'), (20.9, 'Nice. Keep them coming.'))]; os.makedirs(HERE + '/data', exist_ok=True); json.dump(L, open(HERE + '/data/v3.json', 'w'))
    CH = {'Em6': ('E', 'G3 B3 C#4 F#4'), 'Em': ('E', 'G3 B3 D4 F#4'), 'C7': ('C', 'G3 Bb3 D4 E4'), 'Am7': ('A', 'G3 B3 C4 E4'), 'B7': ('B', 'A3 C4 D#4 F#4'), 'D7': ('D', 'F#3 A3 C4 E4'), 'G6': ('G', 'F#3 B3 D4 E4'), 'E7': ('E', 'G#3 B3 D4 F4'), 'F#7': ('F#', 'A#3 C4 E4 G4'), 'C': ('C', 'G3 B3 D4 E4')}
    F = dict(E=(0, 7, 3), C=(0, 7, 4), A=(0, 7, 3), B=(0, 6, 4), D=(0, 7, 4), G=(0, 7, 4)); F['F#'] = (0, 6, 4); R0 = lambda c: (lambda q: q if q >= 28 else q + 12)(NOTE[CH[c][0]] + 24)
    A_ = 'Em6 Em6 Em C7 Am7 B7 Em6 B7'.split(); C_ = 'Am7 D7 G6 B7 Em C7 F#7 B7'.split(); D_ = 'G6 E7 C B7 Em E7 Am7 D7 G6 C Em B7'.split()
    def walk(b, cs, nx, v=70):
        for i, c in enumerate(cs):
            r = R0(c); n = R0(cs[i + 1] if i + 1 < len(cs) else nx); q = b + 2 * i; f = F[CH[c][0]]; second = n + (1 if i % 3 else -1) if i % 2 else r + f[1] if n != r else r + f[2]; o.n('upright', q, r, .95, v + 6); o.n('upright', q + 1, second, .9, v); i % 4 == 3 and o.n('upright', q + 1 + W, second - 1 if second > n else second + 1, .3, v - 12)
    def comp(b, cs, v=46, ins='piano'):
        for i, c in enumerate(cs): p = ms(CH[c][1]); q = b + 2 * i; [o.n(ins, q + a, p, l, v + d) for a, l, d in (((W, .5, 4), (1 + W, .3, -4)) if i % 3 == 0 else ((1, .4, 0),) if i % 3 == 1 else ((W, .3, 0), (1.0 + W, .7, 5)))]
    def brush(b0, b1, v=44):
        for k in range(int(b0), int(b1)): o.n('kit.40', k, 40 if k % 2 == 0 else 38, .9, v + (6 if k % 2 else -4)); o.n('kit.40', k, 51, .4, v - 6); k % 2 and (o.n('kit.40', k + W, 51, .3, v - 14), o.n('kit.40', k, 44, .3, v - 4))
    M1 = 'E4:1 E4:1 B4:1 B4:1 A4:1 G4:1 F#4:1 E4:1 D4:1 E4:1 F#4:1 G4:1 A4:1 B4:3'; M2 = 'B4:1 C5:1 A4:1 B4:1 C5:1 D5:1 E5:1 B4:1 A4:1 G4:1 E4:1 F#4:1 G4:1 A4:2'; M3 = 'G4:1 A4:1 B4:2 C5:1 B4:1 B4:1 A4:1 G4:1 F#4:1 E4:2 G4:.67 F#4:.33 E4:1 A4:2 G4:1 A4:1 B4:1 C5:1 D5:1 E5:1 B4:1 A4:1 G4:1 F#4:1 E4:3'
    [o.n('upright', q, R0('Em') + d, .9, 74) for q, d in ((0, 0), (1, 7), (2, 10), (3, 7), (4, 5), (5, 3), (6, 1), (7, -1))]; o.n('vibes', 0, ms('E4 B4 F#5'), 4, 52); o.n('vibes', 3 + W, ms('G4 C#5'), 3, 44); o.n('kit.40', 0, 49, 3, 34); brush(2, 24, 40)
    walk(8, A_, 'Em', 62); comp(8, A_, 38); o.line('vibes', 7, M1, 52, d=1.5); walk(24, A_, 'Am7', 70); comp(24, A_, 46); o.line('mute', 23, M1, 74); brush(24, 40, 46); o.line('vibes', 26 + W, 'B5:.33 G5:.67 -:2 F#5:.33 E5:.67', 48); o.line('vibes', 36 + W, 'D#5:.33 F#5:.67 B5:1.5', 50)
    # 38.4 the tear · 41 the letters fall: the band opens up
    walk(40, C_[:4], 'Em', 80); comp(40, C_[:4], 58); walk(48, C_[4:], 'G6', 78); comp(48, C_[4:], 54); o.line('mute', 39, M2, 88); o.line('tenor', 39, M2, 62, up=-12); brush(40, 56, 54); o.n('kit.40', 41, 49, 4, 66); o.n('kit.40', 40.33, 38, .3, 50); o.n('kit.40', 40.67, 38, .3, 60); o.n('timp', 41, m('A2'), 3, 60); [o.n('glock', 42 + i * .12, p, 2, 44) for i, p in enumerate(ms('E6 G6 B6 E7'))]
    # 54 refrain: photographs, the thread
    walk(56, D_, 'Em6', 80); comp(56, D_, 56); o.line('mute', 54, M3, 84); o.line('vibes', 54, M3, 50, up=12, d=1.3); brush(56, 80, 54); [o.n('vibes', q, ms(p), 1.5, 56) for q, p in ((60, 'E5 B5'), (64, 'G5 D6'), (67, 'A5 E6'))]
    # 70 her model: the tenor asks, the vibraphone answers · 86 the first tune again
    walk(80, 'Em6 C7 Am7 B7'.split(), 'Em6', 74); comp(80, 'Em6 C7 Am7 B7'.split(), 50); brush(80, 88, 48); o.line('tenor', 80 + W, 'G4:.33 B4:1 E5:.67 D5:.33 B4:1 Bb4:1.67 A4:.33 C5:.67 E5:.33 D#5:2', 72); o.line('vibes', 84 + W, 'F#5:.33 A5:.67 C6:.33 B5:2', 54)
    walk(88, 'G6 C Em B7'.split(), 'Em6', 84); comp(88, 'G6 C Em B7'.split(), 60); brush(88, 96, 56); o.line('mute', 86, 'G4:1 A4:1 B4:1 C5:1 D5:1 E5:1 B4:1 A4:1 G4:1 F#4:1 E4:1.9', 92); o.line('tenor', 86, 'E4:1 F#4:1 G4:1 A4:1 B4:1 C5:1 G4:1 F#4:1 E4:1 D#4:1 B3:1.9', 66)
    o.n('kit.40', 96, 49, 4, 58); o.n('piano', 96, ms('E2 B2 G3 C#4 F#4'), 5, 70); o.line('vibes', 96 + W, 'E5:.33 G5:.67 B5:.33 C#6:.67 F#6:2.5', 58); [o.n('upright', 96 + i, p, .95, 70 - 3 * i) for i, p in enumerate(ms('E2 D2 C2 B1'))]; [o.n('upright', 100 + i, p, .95, 60) for i, p in enumerate(ms('A1 B1'))]; o.n('upright', 102, m('E2'), 5, 70); o.n('piano', 102, ms('G3 C#4 F#4 B4'), 5, 50); o.n('vibes', 102 + W, ms('E5 B5 F#6'), 5, 46); o.n('kit.40', 102, 49, 4, 36); brush(97, 102, 40)
    o.mix(dict(upright=(.085, 0, .12), piano=(.040, -.35, .35, 5200), vibes=(.050, .35, .45), mute=(.058, -.12, .45, 6500), tenor=(.040, .3, .45, 4200), timp=(.040, .1, .7), glock=(.016, .3, .7), **{'kit.40': (.030, .1, .3)}), room=1.4, wet=.30)


# ---- 4 · Auld Lang Syne: a music box alone, then the cello, then everybody. A bar is four beats; the lamps of the tree are lit on 9, from 12.4 and from 18.6
def v4():
    o = Band('v4'); H = dict(F=('F2 C3', 'A3 C4 F4'), C7=('C3 G2', 'G3 Bb3 C4 E4'), F7=('F2 C3', 'A3 Eb4 F4'), Bb=('Bb2 F2', 'Bb3 D4 F4'), Dm=('D3 A2', 'A3 D4 F4'), Am=('A2 E3', 'A3 C4 E4'), Gm=('G2 D3', 'G3 Bb3 D4'))
    V = 'C4:1 F4:1.5 E4:.5 F4:1 A4:1 G4:1.5 F4:.5 G4:1 A4:1 F4:1.5 F4:.5 A4:1 C5:1 D5:3 D5:1 C5:1.5 A4:.5 A4:1 F4:1 G4:1.5 F4:.5 G4:1 A4:1 F4:1.5 D4:.5 D4:1 C4:1 F4:3'; R = 'D5:1 C5:1.5 A4:.5 A4:1 F4:1 G4:1.5 F4:.5 G4:1 D5:1 C5:1.5 A4:.5 A4:1 C5:1 D5:3 D5:1 C5:1.5 A4:.5 A4:1 F4:1 G4:1.5 F4:.5 G4:1 A4:1 F4:1.5 D4:.5 D4:1 C4:1 F4:3'
    CV = 'F Dm C7 C7 F F7 Bb Bb F Am C7 C7 Bb C7 F Dm'.split(); CR = 'F Am C7 C7 F F7 Bb Gm F Am C7 C7 Bb C7 F F'.split()
    def arp(b, cs, ins, v, up=0, g=1.): [o.n(ins, b + 2 * i + j * .5, ([m(H[c][0].split()[0])] + ms(H[c][1])[:3])[j] + up * (j > 0), .9, v + (5 if j == 0 else 0)) for i, c in enumerate(cs) for j in range(4)]
    def bed(b, cs, v, ins='str'): [(o.n(ins, b + 2 * i, ms(H[c][1])[:3], 2.1, v), o.n('cello', b + 2 * i, m(H[c][0].split()[0]), 2, v + 6)) for i, c in enumerate(cs)]
    arp(0, ['F', 'Dm', 'Bb', 'C7'], 'harp', 50); o.n('slow', 0, ms('F3 C4'), 8, 32); o.line('box', 2, 'F5:1 A5:1 C6:2 D6:1 C6:1', 52, d=1.6)
    o.line('box', 7, V, 66, up=12, d=1.5); arp(8, CV[:8], 'harp', 42); [o.n('slow', 8 + 4 * i, ms(H[c][1])[:2], 4.2, 30) for i, c in enumerate(('F', 'C7', 'F', 'Bb'))]
    o.n('glock', 9, m('C7'), 3, 52); [o.n('glock', 12.6 + .75 * i, p, 2, 34 + 2 * i) for i, p in enumerate(ms('F6 A6 G6 C7 A6 D7 C7 F7'))]                                    # one lamp, nine more
    bed(24, CV[8:], 50); arp(24, CV[8:], 'harp', 54); o.line('str', 23, 'D5:1 C5:1.5 A4:.5 A4:1 F4:1 G4:1.5 F4:.5 G4:1 A4:1 F4:1.5 D4:.5 D4:1 C4:1 F4:3', 66); [o.n('harp', 18.8 + i * .2, p, 2, 36 + 2 * i) for i, p in enumerate(ms('C5 F5 A5 C6 D6 F6 A6 C7'))]; o.n('timp', 24, m('F2'), 2, 60); o.n('choir', 24, ms('A4 C5 F5'), 4, 48); o.n('bells', 25, m('F5'), 5, 60)
    # 38 use, 50 learn, 62 share, 74 shape: each verse has one voice more
    bed(40, CR, 44); arp(40, CR, 'pizz', 52); o.line('clar', 39, R, 74); o.line('box', 39, R, 40, up=12)
    bed(72, CR, 54); arp(72, CR, 'harp', 54); arp(72, CR, 'pizz', 46); o.line('str', 71, R, 74, up=0); o.line('horn', 71, R, 60, up=-12); o.line('box', 71, R, 46, up=12); [o.n('timp', 72 + 8 * i, m('F2'), 2, 56) for i in range(3)]; [o.n('choir', 80 + 2 * i, [x + 12 for x in ms(H[c][1])[:3]], 2, 40) for i, c in enumerate(CR[4:])]
    for q in (38, 50, 62, 74): o.n('glock', q + .9, ms('C7 D7 F7 A7')[(q - 38) // 12], 2, 46)
    # 100 the last long chord, the box says the first line again
    o.n('timp', 100, m('F2'), 3, 58); o.n('bells', 100, m('F5'), 6, 58); o.n('str', 104, ms('F3 C4 A4'), 5.5, 46); o.n('cello', 104, m('F2'), 5.5, 48); o.line('box', 103, 'C5:1 F5:1.5 E5:.5 F5:1 A5:3', 56, d=1.6)
    o.mix(dict(box=(.066, -.15, .4), harp=(.050, .35, .4), glock=(.020, .3, .65), slow=(.046, 0, .7, 3800), str=(.076, -.1, .6, 6500), cello=(.056, .3, .5, 3000), pizz=(.050, -.35, .5), timp=(.050, .1, .7), choir=(.034, 0, .9, 4200), horn=(.050, .35, .8, 3600), bells=(.036, -.3, .8), clar=(.056, .2, .45)))


# ---- 5 · original: a small waltz. Three notes are asked by the piano; each thing that is given takes them up and stays (the harp remembers, the flute speaks, the pizzicato touches, the celesta mirrors, the clarinet smiles, the timpani beat)
def v5pt():
    o = Band('v5pt'); v5(o)
def v5(o):
    C = {'D': ('D3', 'F#3 A3 E4'), 'Bm': ('B2', 'F#3 A3 D4'), 'G': ('G2', 'F#3 B3 D4'), 'A': ('A2', 'E3 B3 C#4'), 'Em': ('E3', 'G3 B3 D4'), 'F#m': ('F#2', 'E3 A3 C#4'), 'D/F#': ('F#2', 'A3 D4 E4'), 'D/A': ('A2', 'F#3 A3 D4'), 'A7': ('A2', 'E3 G3 C#4')}
    LOOP = [('D', 'Bm', 'G', 'A'), ('Em', 'A', 'F#m', 'Bm'), ('G', 'A', 'D/F#', 'G'), ('Bm', 'F#m', 'G', 'D/A'), ('Em', 'G', 'A', 'A7'), ('Bm', 'G', 'D', 'A7')]
    ASK = 'A4:1 D5:1 E5:1 F#5:2 E5:1 D5:1 B4:2 C#5:3'; T = ['A4:1 D5:1 E5:1 F#5:2 E5:1 D5:1 B4:2 C#5:3', 'B4:1 E5:1 F#5:1 G5:2 F#5:1 E5:1 C#5:2 D5:3', 'D5:1 G5:1 A5:1 B5:2 A5:1 F#5:1 D5:2 E5:3', 'F#5:1 B5:1 C#6:1 A5:2 F#5:1 D5:1 G5:2 F#5:3', 'G5:1 E5:1 F#5:1 G5:2 B5:1 A5:1 E5:2 G5:3', 'F#5:1 B5:1 D6:1 B5:2 G5:1 F#5:1 D5:2 E5:3']
    INV = 'F#5:1 C#5:1 B4:1 C#5:2 E5:1 F#5:1 A5:2 G5:3'
    o.n('piano', 0, ms('D3 A3'), 5, 48); o.line('piano', 1, 'A4:1 D5:1 E5:1 F#5:4', 62, d=1.5); o.n('slow', 2, ms('D3 A3 F#4'), 7, 30); o.n('glock', 5.6, m('F#6'), 3, 30)
    for i, c in enumerate(('G', 'A', 'Bm', 'A')): b = 8 + 3 * i; o.n('piano', b, m(C[c][0]), 2.8, 52); o.n('piano', b + 1, ms(C[c][1]), 1.6, 40); o.n('slow', b, ms(C[c][1]), 3, 34)
    o.line('piano', 8, ASK, 64, d=1.4)
    for k in range(6):
        b0 = 20 + 12 * k; v = 3 * k
        for i, c in enumerate(LOOP[k]):
            b = b0 + 3 * i; r = m(C[c][0]); h = ms(C[c][1]); o.n('cello', b, r, 2.9, 46 + v); o.n('slow' if k < 2 else 'str', b, h, 3, 38 + v); o.n('piano', b, r, 1, 50); [o.n('piano', b + 1 + j, h, .7, 36) for j in (0, 1)]
            [o.n('harp', b + .5 * j, ([r + 12] + [q + 12 for q in h] + [h[1] + 12, h[0] + 12])[j], .9, 44 + (4 if j == 0 else 0) + v // 2) for j in range(6)]
            if k >= 2: o.n('pizz', b, r, .8, 58); [o.n('pizz', b + 1 + j, h[:2], .5, 46) for j in (0, 1)]
            if k == 5: [o.n('timp', b + q, m('A2') if c == 'A7' else r if r >= 40 else r + 12, .4, w) for q, w in ((0, 62), (.42, 44), (2, 58), (2.42, 40))]
        lead = ['piano', 'flute', 'pizz', 'piano', 'clar', 'horn'][k]; o.line(lead, b0, T[k], [66, 74, 78, 64, 74, 66][k], up=-12 if lead == 'horn' else 0, d=1.3 if lead == 'piano' else .96)
        if k == 2: o.line('flute', b0 + 3, 'B5:3 A5:3 G5:3', 50)
        if k == 3: o.line('celesta', b0, INV, 66, up=12); o.line('celesta', b0, T[3], 44)
        if k == 4: o.line('glock', b0, T[4], 46, up=12); o.line('celesta', b0, T[4], 52)
        if k == 5: o.line('str', b0, T[5], 60); o.line('celesta', b0, T[5], 46)
        o.n('glock', b0 + .5, m('A6') + (0, 2, 5, 0, 2, 5)[k], 2, 34); [o.n('harp', b0 - .7 + .1 * j, p, 1.5, 34 + 2 * j) for j, p in enumerate(ms('D4 F#4 A4 B4 D5 E5 F#5'))]
    # 92 the tree: all of it together · 98.4 its star · 104 only the piano, and the question is answered
    for i, c in enumerate(('G', 'A', 'D', 'D')):
        b = 92 + 3 * i; r = m(C[c][0]); h = ms(C[c][1]); o.n('cello', b, r, 3, 70); o.n('str', b, h + [h[1] + 12], 3, 66); o.n('choir', b, [q + 12 for q in h], 3, 48); o.n('timp', b, r if r >= 40 else r + 12, 2, 64); o.n('pizz', b, r, .8, 64); [o.n('harp', b + .5 * j, ([r + 12] + [q + 12 for q in h] + [h[1] + 24, h[2] + 24])[j], 1.2, 56) for j in range(6)]
    o.line('str', 92, 'D5:1 G5:1 A5:1 B5:2 C#6:1 D6:6', 76); o.line('horn', 92, 'B4:3 C#5:3 D5:6', 66); o.line('flute', 92, 'D5:1 G5:1 A5:1 B5:2 C#6:1 D6:6', 60); [o.n('glock', 95 + .55 * i, p, 2, 48) for i, p in enumerate(ms('D6 E6 F#6 A6 B6 D7'))]; o.n('bells', 98.4, m('D5'), 6, 72); o.n('glock', 98.4, m('F#7'), 3, 50)
    o.n('piano', 104, ms('D3 A3'), 5, 52); o.line('piano', 104, 'A4:1 D5:1 E5:1 F#5:3', 60, d=1.5); o.n('piano', 110, ms('G2 D3 B3'), 3, 44); o.line('piano', 110, 'E5:1 D5:1.6', 54, d=1.6); o.n('piano', 112.6, ms('D3 A3 D4 F#4'), 5, 46); o.n('slow', 104, ms('F#3 A3 D4'), 8.6, 34); o.n('slow', 112.6, ms('F#3 A3 D4'), 5, 36); o.n('celesta', 113, m('A6'), 3, 40)
    o.mix(dict(piano=(.064, -.05, .35, 7000), slow=(.046, 0, .7, 3800), str=(.064, -.1, .6, 6000), cello=(.050, .3, .5, 3000), harp=(.044, .35, .4), pizz=(.050, -.35, .45), flute=(.044, -.25, .5), clar=(.050, .25, .45), celesta=(.042, .3, .4), glock=(.018, .3, .7), timp=(.044, .1, .6), horn=(.044, .35, .8, 3600), choir=(.032, 0, .9, 4200), bells=(.032, -.3, .8)), room=2.1, wet=.38)

# ---- 6 · Deck the Halls (Welsh, before 1800), at 160: a bar is three beats of the film, so every one of the six things is one line of the song. It steps up a tone on the white page
def v6():
    o = Band('v6'); Q = .75
    A = 'C5:1.5 Bb4:.5 A4:1 G4:1 F4:1 G4:1 A4:1 F4:1 G4:.5 A4:.5 Bb4:.5 G4:.5 A4:1.5 G4:.5 F4:1 E4:1 F4:2'; B = 'G4:1.5 A4:.5 Bb4:1 G4:1 A4:1.5 Bb4:.5 C5:1 G4:1 A4:.5 B4:.5 C5:1 D5:.5 E5:.5 F5:1 E5:1 D5:1 C5:2'; Z = 'C5:1.5 Bb4:.5 A4:1 G4:1 F4:1 G4:1 A4:1 F4:1 D5:.5 D5:.5 D5:.5 D5:.5 C5:1.5 Bb4:.5 A4:1 G4:1 F4:2'
    H = dict(F=('F2', 'A3 C4 F4'), C7=('C3', 'G3 Bb3 E4'), Bb=('Bb2', 'F3 Bb3 D4'), C=('C3', 'G3 C4 E4'), Dm=('D3', 'A3 D4 F4'), Am=('A2', 'A3 C4 E4'), G7=('G2', 'G3 B3 F4'), Fa=('A2', 'A3 C4 F4'))
    CA = 'F F Dm F C7 F C7 F'.split(); CB = 'C7 C7 F C Am Dm G7 C'.split(); CZ = 'F F Dm Fa Bb F C7 F'.split()
    def bed(b0, cs, up, v, ins='pizz', st=0, bass=1):                                 # two quarters of the song to a chord
        for i, c in enumerate(cs): b = b0 + 2 * Q * i; r = m(H[c][0]) + up; h = [q + up for q in ms(H[c][1])]; bass and o.n('bass', b, r, 1.3, v + 4); o.n(ins, b, r + 12, .6, v); o.n(ins, b + Q, h, .5, v - 6); st and o.n('str', b, h, 1.55, st); st and o.n('cello', b, r + (12 if r < 38 else 0), 1.5, st + 4)
    def kit(b0, n, k=0, c=0, h=0, s=0):                                                # n bars: feet, hands, shaker, sleigh bells
        for i in range(n):
            b = b0 + 4 * Q * i
            if k: [o.n('kit.25', b + q * Q, 36, .3, k + w) for q, w in ((0, 0), (1.5, -14), (2, -4))]
            if c: [o.n('kit.25', b + q * Q, 39, .3, c) for q in (1, 3)]
            if h: [o.n('kit.25', b + j * Q / 2, 70, .1, h + (8 if j % 2 else -4)) for j in range(8)]
            if s: [o.n('kit', b + q * Q, 83, .3, s + (6 if q == 0 else -6)) for q in range(4)]
    run = lambda b, p, ins='harp', d=.09, v=44: [o.n(ins, b + d * i, q, 1.6, v + 2 * i) for i, q in enumerate(ms(p))]
    # 0 Mandy: the first bar, slowly, on a celesta
    o.line('celesta', 0, 'C5:3 Bb4:1 A4:2 G4:2 F4:4', 58, Q, d=2.2); o.n('slow', 0, ms('F3 C4'), 9, 34); o.n('harp', 0, ms('F2 C3'), 5, 50); o.n('glock', 2.25, m('F6'), 2, 38); [o.n('pizz', b, m(p), .6, 40) for b, p in ((6, 'F3'), (6.75, 'A3'), (7.5, 'C4'), (8.25, 'E4'))]; o.sfx(0, 'swell', .8)
    # 9 three blinks: dev, tokens, wallets
    for i, (l, h) in enumerate((('D2', 'D3 A3 F4'), ('Bb2', 'F3 Bb3 D4'), ('C3', 'G3 Bb3 E4'))): b = 9 + 3 * i; o.n('cello', b, m(l), 2.9, 52); o.n('slow', b, ms(h), 3, 40 + 4 * i); [o.n('marimba', b + j * Q / 2, m(p) + 12, .4, 44 + (8 if j % 4 == 0 else 0)) for j, p in enumerate((h + ' ' + h.split()[1]).split() * 2)]; o.n('glock', b + .3, m(('A5', 'D6', 'E6')[i]), 2, 42); o.n('timp', b, m(l) + (12 if m(l) < 40 else 0), 1.2, 44); o.sfx(b, 'tick', .8)
    kit(9, 3, h=26)
    # 18 six balls fall into place, one note each; the hands say: go
    for i, p in enumerate(ms('C5 D5 E5 F5 G5 A5')): b = 18.375 + i * .375; o.n('celesta', b + .28, p, 1.6, 62 + 3 * i); o.n('glock', b + .28, p + 12, 1.6, 42 + 3 * i); o.n('pizz', b + .28, p - 12, .5, 50)
    o.n('slow', 18, ms('G3 Bb3 E4'), 6, 42); o.n('cello', 18, m('C3'), 5.8, 52); [o.n('timp', 21 + i * .375, m('C3'), .3, 34 + 7 * i) for i in range(8)]; [o.n('kit.25', 21 + q * Q, 39, .3, w) for q, w in ((1, 52), (3, 62), (3.5, 66))]; o.sfx(22.4, 'rise', .7)
    # 24 it remembers
    bed(24, CA, 0, 54); o.line('celesta', 24, A, 74, Q); o.line('glock', 24, A, 36, Q, up=12); kit(24, 4, k=74, h=30); [o.n('marimba', 28.875 + c * .375, m('F5') + (0, 4, 7, 12, 7, 4, 0, 4, 7, 12)[c], .4, 46) for c in range(10)]; o.n('timp', 33, m('C3'), 1.2, 56)
    # 36 it speaks: the phone rings on the bars
    bed(36, CA, 0, 56, 'marimba', 36); o.line('flute', 36, A, 70, Q, up=12); o.line('celesta', 36, A, 52, Q); kit(36, 4, k=80, c=54, h=34)
    for b in (39, 42, 45): o.sfx(b, 'chime', .9); o.n('glock', b, ms('C6 F6'), 2, 60)
    # 48 it tests: the way in is open, the way out is not
    bed(48, CB[:6], 0, 62, 'pizz', 0); o.line('pizz', 48, B[:B.index(' E5:1 D5:1')], 84, Q); o.line('clar', 48, B[:B.index(' E5:1 D5:1')], 60, Q); kit(48, 3, k=82, c=58, h=36); o.n('glock', 49.5, m('G5'), 1.5, 50); o.n('glock', 51, ms('C6 E6'), 2, 58); o.n('glock', 55.5, m('G5'), 1.5, 50)
    o.n('timp', 57, m('G2'), 2.4, 96); o.n('kit', 57, 36, 1, 78); o.n('cello', 57, ms('G2 Db3'), 2.2, 74); o.n('trem', 57, ms('G3 Bb3 Db4 E4'), 2.1, 56); o.line('celesta', 58.125, 'E5:.5 D5:.5 C5:1', 54, Q)
    # 60 it reads: strings, and then yours
    bed(60, CZ, 0, 58, 'pizz', 52); o.line('str', 60, Z, 72, Q); o.line('horn', 60, 'A4:4 F4:4 Bb4:2 A4:2 G4:2 F4:2', 54, Q, up=-12); kit(60, 4, k=82, c=58, h=36); run(65.4, 'F4 A4 C5 F5 A5 C6'); [o.n('glock', b, ms(p), 1.6, 50) for b, p in ((68, 'A5'), (68.4, 'C6'), (69, 'D6'))]; run(71.2, 'D4 F#4 A4 C5 D5 F#5 A5', v=48)
    # 72 the white page, a tone higher: everything opens
    bed(72, CA, 2, 62, 'marimba', 58); o.line('glock', 72, A, 58, Q, up=14); o.line('celesta', 72, A, 80, Q, up=2); o.line('pizz', 72, A, 60, Q, up=2); o.line('flute', 72, A, 58, Q, up=14); kit(72, 4, k=86, c=66, h=40, s=40); o.sfx(76.35, 'swoosh', .8); o.sfx(78, 'blip', 1.); o.sfx(81, 'blip', 1.)
    # 84 it has a pulse: two beats of a heart in every bar
    bed(84, CB, 2, 58, 'pizz', 56); o.line('str', 84, B, 74, Q, up=2); o.line('horn', 84, B, 56, Q, up=-10); kit(84, 4, c=54, h=34)
    for i in range(4): b = 84 + 3 * i; [o.n('kit.25', b + q, 36, .3, w) for q, w in ((0, 96), (.75, 76))]; [o.n('timp', b + q, m('G2'), .5, w) for q, w in ((0, 64), (.75, 48))]
    o.n('glock', 93, ms('G5 D6'), 2, 58); [o.n('timp', 94.5 + i * .1875, m('A2'), .2, 34 + 6 * i) for i in range(8)]; run(95.3, 'E4 A4 C#5 E5 A5 C#6 E6', v=52)
    # 96 all six: everybody, one more step up
    bed(96, CZ, 4, 70, 'pizz', 70); o.line('str', 96, Z, 88, Q, up=4); o.line('str', 96, Z, 74, Q, up=16); o.line('glock', 96, Z, 60, Q, up=16); o.line('celesta', 96, Z, 78, Q, up=4); o.line('horn', 96, Z, 74, Q, up=-8); o.line('flute', 96, Z, 56, Q, up=16); kit(96, 4, k=92, c=72, h=44, s=54); o.n('kit', 96, 49, 3, 54); [o.n('timp', 96 + 3 * i, m(p), 1.4, 74) for i, p in enumerate(('A2', 'F#2', 'D3', 'E2'))]; [o.n('choir', 96 + 1.5 * i, [q + 16 for q in ms(H[c][1])], 1.5, 48) for i, c in enumerate(CZ)]
    # 108 the end: the last bar once more, slowly
    o.n('timp', 108, m('A2'), 2, 72); o.n('bells', 108, m('A4'), 6, 64); o.n('str', 108, ms('C#4 E4 A4'), 10, 46); o.n('cello', 108, ms('A2 E3'), 10, 50); run(108.1, 'A3 C#4 E4 A4 C#5 E5 A5', d=.2, v=48); o.line('celesta', 111, 'E5:2 D5:1 C#5:1 B4:2 A4:4', 60, Q, d=2.); o.n('glock', 115.5, m('A6'), 3, 40); o.n('harp', 114, ms('A2 E3 C#4'), 4, 44)
    o.mix({**dict(celesta=(.066, -.2, .35), harp=(.044, .35, .4), glock=(.022, .3, .55), slow=(.050, 0, .7, 3800), str=(.068, -.1, .55, 6500), cello=(.050, .3, .5, 3000), pizz=(.064, -.3, .4), marimba=(.056, .3, .35), bass=(.056, 0, .1), timp=(.056, .1, .6), horn=(.048, .35, .75, 3600), choir=(.034, 0, .9, 4200), bells=(.034, -.3, .8), flute=(.044, -.25, .5), clar=(.044, .25, .4), trem=(.050, .1, .6, 5000), kit=(.030, .15, .5)), 'kit.25': (.075, 0, .12)}, room=1.6, wet=.28)


# ---- 7 · Jingle Bells (Pierpont, 1857), at 120: a beat of the song is a beat of the film. The three equal notes of the refrain are the three lights of "we are working on it", every time that it is said
def v7():
    o = Band('v7')
    H = dict(G=('G2', 'B3 D4 G4'), C=('C3', 'C4 E4 G4'), Am=('A2', 'A3 C4 E4'), A7=('A2', 'A3 C#4 G4'), D7=('D3', 'A3 C4 F#4'), Em=('E3', 'G3 B3 E4'), Bm=('B2', 'F#3 B3 D4'), Cm=('C3', 'C4 Eb4 G4'), B7=('B2', 'A3 B3 D#4'))
    R1 = 'B4:1 B4:1 B4:2 B4:1 B4:1 B4:2 B4:1 D5:1 G4:1.5 A4:.5 B4:4'; R2 = 'C5:1 C5:1 C5:1.5 C5:.5 C5:1 B4:1 B4:1 B4:.5 B4:.5 B4:1 A4:1 A4:1 B4:1 A4:2 D5:2'; R4 = 'C5:1 C5:1 C5:1.5 C5:.5 C5:1 B4:1 B4:1 B4:.5 B4:.5 D5:1 D5:1 C5:1 A4:1 G4:4'
    V1 = 'D4:1 B4:1 A4:1 G4:1 D4:3 D4:.5 D4:.5'; V2 = 'E4:1 C5:1 B4:1 A4:1 F#4:4 D5:1 D5:1 C5:1 A4:1 B4:4'
    def bed(b0, cs, v, ins='pizz', st=0, bass=1, step=4):                            # oom-pah: the bass on one, the chord on two, bass on three, chord on four
        for i, c in enumerate(cs):
            b = b0 + step * i; r = m(H[c][0]); h = ms(H[c][1]); f = r + 7 if r < 43 else r - 5
            for q in range(0, step, 2): bass and o.n('bass', b + q, r if q % 4 == 0 else f, .9, v + 4); o.n(ins, b + q, (r if q % 4 == 0 else f) + 12, .5, v - 4); o.n(ins, b + q + 1, h, .4, v - 8)
            st and o.n('str', b, h, step - .1, st); st and o.n('cello', b, r + (12 if r < 40 else 0), step - .1, st + 4)
    def bells(b0, n, v): [o.n('kit', b0 + i * .5, 83, .2, v + (10 if i % 2 == 0 else -8)) for i in range(n * 2)]
    def kit(b0, n, k=0, c=0, h=0):
        for b in range(b0, b0 + n):
            if k and (b - b0) % 2 == 0: o.n('kit.25', b, 36, .3, k)
            if c and (b - b0) % 2 == 1: o.n('kit.25', b, 39, .3, c)
            if h: [o.n('kit.25', b + j * .25, 70, .1, h + (8 if j % 2 else -4)) for j in range(4)]
    run = lambda b, p, ins='harp', d=.09, v=44: [o.n(ins, b + d * i, q, 1.6, v + 2 * i) for i, q in enumerate(ms(p))]
    def three(b, p='B5', v=76, low='B4'): [(o.n('glock', b + i, m(p), 1.4, v), o.n('celesta', b + i, ms(low + ' ' + p), 1.2, v + 4)) for i in range(3)]; o.sfx(b, 'tick', .7); o.sfx(b + 1, 'tick', .7); o.sfx(b + 2, 'tick', .7)
    # 0 what comes next? A music box looks for the song
    o.sfx(0, 'swell', .8); o.n('slow', 0, ms('G3 D4'), 8, 32); o.n('harp', 0, ms('G2 D3'), 5, 48); o.line('box', 0, 'D5:1 B5:1 A5:1 G5:1 D5:2', 60, d=1.8); [o.n('celesta', 5.2 + i * .8, m('D6'), .8, 34 + 4 * i) for i in range(3)]
    # 8 who made this token? in minor; then the three lights
    o.n('slow', 8, ms('E3 G3 B3'), 8, 42); o.n('cello', 8, m('E3') - 12 + 12, 7.8, 50); o.n('timp', 8, m('E3') - 0, 1.6, 48); [o.n('marimba', 8 + .5 * i, ms('E4 B4 G4 B4')[i % 4], .4, 40 + (8 if i % 4 == 0 else 0)) for i in range(8)]; three(12); o.n('pizz', 12, ms('E3 G3 B3'), .5, 52); o.n('pizz', 13, ms('G3 B3 E4'), .5, 54); o.n('pizz', 14, ms('A3 C4 F#4'), .5, 58); run(14.9, 'D4 F#4 A4 C5 D5 F#5 A5', v=50)
    # 16 the dev, verified: the refrain, everybody
    o.sfx(16, 'chime', 1.); o.n('timp', 16, m('G2'), 2, 76); o.n('bells', 16, m('G4'), 5, 58); bed(16, ['G'] * 4, 62, st=58); o.line('celesta', 16, R1, 76); o.line('glock', 16, R1, 54, up=12); o.line('str', 16, R1, 74, up=0); o.line('horn', 20, 'D4:4 G4:2 F#4:2 G4:4', 52); kit(16, 16, k=84, c=60, h=34); bells(16, 16, 44)
    for i in range(3): o.sfx(24 + i * .7, 'blip', .8)
    # 32 no public dev: the same song in the dark, and the mark falls on 36
    for i, (l, h) in enumerate((('E3', 'G3 B3 E4'), ('C3', 'G3 C4 Eb4'), ('B2', 'F#3 B3 D4'), ('D3', 'F#3 A3 C4'))): o.n('slow', 32 + 4 * i, ms(h), 4, 46); o.n('cello', 32 + 4 * i, m(l), 3.9, 56)
    o.line('clar', 32, 'B4:1 B4:1 B4:2', 66); o.n('timp', 36, m('C3'), 2.6, 92); o.n('kit', 36, 36, 1, 74); o.n('trem', 36, ms('G3 C4 Eb4'), 3, 50); o.sfx(36, 'pulse', 1.); [o.n('marimba', 37.5 + .5 * i, ms('G4 Eb4 C4 G4 Eb4')[i], .4, 40) for i in range(5)]; o.line('clar', 40, 'B4:1 D5:1 G4:1.5 A4:.5 B4:3', 58); o.line('celesta', 40, 'B4:1 D5:1 G4:1.5 A4:.5 B4:3', 46, up=12)
    # 48 which wallets are really good?
    o.n('slow', 48, ms('E3 G3 B3'), 4, 44); o.n('slow', 52, ms('D3 F#3 C4'), 4, 46); o.n('cello', 48, m('E3'), 3.9, 50); o.n('cello', 52, m('D3'), 3.9, 50); [o.n('marimba', 48 + .5 * i, ms('E4 B4 G4 B4')[i % 4], .4, 42 + (8 if i % 4 == 0 else 0)) for i in range(8)]; three(52); [o.n('pizz', 52 + i, ms(p), .5, 54 + 3 * i) for i, p in enumerate(('E3 G3 B3', 'G3 B3 E4', 'A3 C4 F#4'))]; [o.n('kit.25', 55 + .25 * i, 39, .2, 40 + 7 * i) for i in range(4)]
    # 56 the dev, the tokens, the wallets: the verse walks, one voice more at every step
    bed(56, ('G', 'G'), 58); o.line('clar', 56, V1, 74); o.line('pizz', 56, V1, 66, up=12); kit(56, 8, k=78, h=30); [o.n('timp', 56 + 2 * i, m('G2') + (0, 5, 7)[i], 1.2, 54 + 5 * i) for i in range(3)]; [o.sfx(56 + 2 * i, 'token', .8) for i in range(3)]
    # 64 the map: fewer (the weak ones fall, a harp runs down), and better
    bed(64, ('Am', 'D7', 'D7', 'G'), 60, 'pizz', 54); o.line('clar', 64, V2, 62); o.line('str', 64, V2, 72); o.line('flute', 64, V2, 52, up=12); kit(64, 15, k=82, c=54, h=34)
    [o.n('harp', 68.1 + .11 * i, p, 1.4, 56 - i) for i, p in enumerate(ms('F#6 D6 C6 A5 F#5 D5 C5 A4 F#4 D4 C4 A3'))]; o.sfx(68, 'rev', .7); run(72, 'D4 F#4 A4 C5 D5 F#5 A5 C6', v=52); o.sfx(72, 'rise', .8); [o.n('glock', 73 + .5 * i, p, 1.4, 48 + 2 * i) for i, p in enumerate(ms('A5 D6 F#6 A6'))]; o.n('bells', 76, m('G4'), 4, 54)
    # 80 can it open faster? The question is the song itself
    three(80, v=82); [o.n('pizz', 80 + i, ms('G3 B3 D4'), .5, 58) for i in range(3)]; o.n('slow', 78.6, ms('G3 D4'), 5, 36); bells(80, 4, 40); run(83.2, 'G4 A4 B4 D5 G5 B5', v=50)
    bed(84, ('G', 'G', 'G'), 66, st=54); o.line('celesta', 84, 'B4:1 B4:1 B4:2 B4:1 D5:1 G4:1.5 A4:.5 B4:2', 80); o.line('glock', 84, 'B4:1 B4:1 B4:2 B4:1 D5:1 G4:1.5 A4:.5 B4:2', 56, up=12); o.line('pizz', 84, 'B4:1 B4:1 B4:2 B4:1 D5:1 G4:1.5 A4:.5 B4:2', 70); kit(84, 11, k=88, c=66, h=44); bells(84, 11, 46); [o.n('harp', 84 + .25 * i, ms('G4 B4 D5 G5')[i % 4], .5, 44) for i in range(40)]; o.sfx(84, 'swoosh', .8); o.sfx(90, 'swoosh', .7)
    # 96 can Mandy do more?
    three(96, 'C6', 82, 'C5'); [o.n('pizz', 96 + i, ms('C4 E4 G4'), .5, 58) for i in range(3)]; o.n('slow', 94.6, ms('G3 C4'), 5, 36); bells(96, 4, 40); run(99.2, 'C5 E5 G5 C6 E6', v=50)
    bed(100, ('G', 'D7', 'G'), 68, st=62); o.line('str', 100, 'C5:1 B4:1 B4:1 B4:.5 B4:.5 D5:1 D5:1 C5:1 A4:1 G4:4', 82); o.line('str', 100, 'C5:1 B4:1 B4:1 B4:.5 B4:.5 D5:1 D5:1 C5:1 A4:1 G4:4', 62, up=12); o.line('celesta', 100, 'C5:1 B4:1 B4:1 B4:.5 B4:.5 D5:1 D5:1 C5:1 A4:1 G4:4', 76); o.line('horn', 100, 'G4:4 F#4:4 D4:4', 58); o.line('glock', 100, 'C5:1 B4:1 B4:1 B4:.5 B4:.5 D5:1 D5:1 C5:1 A4:1 G4:4', 54, up=12); kit(100, 11, k=90, c=70, h=44); bells(100, 11, 50); [o.sfx(q, 'tick', .8) for q in (100, 104, 108)]; o.n('timp', 108, m('G2'), 2, 76); o.n('kit', 108, 49, 2, 44)
    # 112 the white page: it is quiet, and it asks
    o.n('slow', 112, ms('C4 E4 G4'), 4, 40); o.n('slow', 116, ms('B3 D4 G4'), 4, 36); o.line('piano', 112, 'E5:1 E5:1 E5:2 D5:1 D5:1 D5:2', 58, d=1.6); o.n('piano', 112, ms('C3 G3'), 4, 46); o.n('piano', 116, ms('G2 D3'), 4, 44); [o.n('box', 116 + i, m('B5'), 1.2, 40) for i in range(3)]
    # 120 a day off? Everybody waits; the three lights; the last little step of the song
    o.line('bassoon', 120, 'D3:1 B3:1 A3:1 G3:1', 74) if 'bassoon' in PROG else o.line('clar', 120, 'D4:1 B4:1 A4:1 G4:1', 76, up=-12); [o.n('pizz', 120 + i, m(p), .4, 58) for i, p in enumerate(('G2', 'D3', 'G2', 'D3'))]
    three(124, v=86); [o.n('pizz', 124 + i, ms('G3 B3 D4'), .5, 62) for i in range(3)]; o.n('pizz', 127, m('D4'), .4, 64); o.n('pizz', 127.5, m('D4') + 2, .4, 60)
    # 128 the end
    o.n('timp', 128, m('G2'), 2, 74); o.n('bells', 128, m('G4'), 6, 62); bed(128, ('D7',), 58, st=56); o.line('str', 128, 'D5:1 D5:1 C5:1 A4:1 G4:6', 76, d=1.); o.line('celesta', 128, 'D5:1 D5:1 C5:1 A4:1 G4:6', 74, d=1.6); o.line('glock', 128, 'D5:1 D5:1 C5:1 A4:1 G4:6', 48, up=12); bells(128, 5, 44); o.n('str', 132, ms('G3 B3 D4'), 5.5, 54); o.n('cello', 132, m('G2') + 0, 5.5, 58); run(132, 'G3 B3 D4 G4 B4 D5 G5 B5', d=.14, v=50); [o.n('glock', 134.4 + i * .8, m('B6'), 1.6, 40 - 4 * i) for i in range(3)]
    o.mix({**dict(celesta=(.064, -.2, .35), box=(.050, -.1, .45), harp=(.044, .35, .4), glock=(.024, .3, .55), slow=(.048, 0, .7, 3800), str=(.066, -.1, .55, 6500), cello=(.050, .3, .5, 3000), pizz=(.062, -.3, .4), marimba=(.050, .3, .35), bass=(.054, 0, .1), timp=(.056, .1, .6), horn=(.046, .35, .75, 3600), bells=(.034, -.3, .8), flute=(.040, -.25, .5), clar=(.054, .25, .4), trem=(.046, .1, .6, 5000), piano=(.058, -.05, .4, 7000), kit=(.032, .15, .5)), 'kit.25': (.070, 0, .12)}, room=1.6, wet=.28)



# ---- 8 · an original piece for a clock (D major). Tick and tock are the two beats of everything; flash is played in sixteenths, fast in eighths, patient in long notes, and the hour strikes when its hand comes round
def v8():
    o = Band('v8')
    H = dict(D=('D3', 'A3 D4 F#4'), G=('G2', 'B3 D4 G4'), A=('A2', 'A3 C#4 E4'), Bm=('B2', 'F#3 B3 D4'), Em=('E3', 'G3 B3 E4'), A7=('A2', 'G3 C#4 E4'), F=('F#2', 'A3 C#4 F#4'), Gm=('G2', 'Bb3 D4 G4'))
    T1 = 'D5:1 A4:.5 B4:.5 D5:1 E5:1 F#5:1.5 E5:.5 D5:2'; T2 = 'E5:1 B4:.5 C#5:.5 E5:1 F#5:1 G5:1.5 F#5:.5 E5:2'; T3 = 'F#5:1 D5:.5 E5:.5 F#5:1 A5:1 B5:1.5 A5:.5 F#5:2'; T4 = 'G5:1 F#5:.5 E5:.5 D5:1 C#5:1 D5:4'
    def clock(b0, b1, v=54, step=1.):                                               # tick, tock: a small block of wood and a plucked string
        for i in range(int(round((b1 - b0) / step))): b = b0 + i * step; o.n('kit', b, 76 if i % 2 == 0 else 77, .2, v - 7 * (i % 2)); o.n('pizz', b, m('D4') if i % 2 == 0 else m('A3'), .3, v - 10)
    def bed(b0, cs, v, st=0, step=4, ins='pizz'):
        for i, c in enumerate(cs):
            b = b0 + step * i; r = m(H[c][0]); h = ms(H[c][1]); f = r + 7 if r < 43 else r - 5
            for q in range(0, step, 2): o.n('bass', b + q, (r if r < 45 else r - 12) if q % 4 == 0 else (f if f < 45 else f - 12), .9, v + 4); o.n(ins, b + q, (r if q % 4 == 0 else f) + 12, .5, v - 4); o.n(ins, b + q + 1, h, .4, v - 8)
            st and o.n('str', b, h, step - .1, st); st and o.n('cello', b, r, step - .1, st + 4)
    def kit(b0, n, k=0, c=0, h=0):
        for b in range(b0, b0 + n):
            if k and (b - b0) % 2 == 0: o.n('kit.25', b, 36, .3, k)
            if c and (b - b0) % 2 == 1: o.n('kit.25', b, 39, .3, c)
            if h: [o.n('kit.25', b + j * .25, 70, .1, h + (8 if j % 2 else -4)) for j in range(4)]
    run = lambda b, p, ins='harp', d=.09, v=44: [o.n(ins, b + d * i, q, 1.6, v + 2 * i) for i, q in enumerate(ms(p))]
    # 0 a wallet buys: the clock, and four notes. 6 it left: the clock stops
    o.sfx(0, 'swell', .8); clock(0, 6, 60); o.n('slow', 0, ms('D3 A3'), 6, 36); o.line('celesta', 1.5, 'D5:.5 F#5:.5 A5:1', 64, d=1.6); o.sfx(2.4, 'token', .8); o.line('celesta', 4, 'G5:.5 F#5:.5 E5:1', 56, d=1.6); o.sfx(6, 'rev', .7); o.n('timp', 6, m('B2'), 2, 62); o.n('slow', 6, ms('B2 F#3 D4'), 2.4, 46)
    # 8 we tested our own: every word on its beat, low
    for b, c, l in ((8, 'Bm', 1), (9, 'Bm', 1), (10, 'G', 1), (11, 'A7', 1.6)): r = m(H[c][0]); o.n('pizz', b, [r, r + 12], .6, 74); o.n('str', b, ms(H[c][1]), l * .9, 62); o.n('cello', b, r, l * .9, 66); o.n('kit', b, 76 if b % 2 == 0 else 77, .2, 58)
    o.n('timp', 11, m('A2'), 1.4, 64); run(12.2, 'A3 C#4 E4 G4 A4 C#5 E5', v=46)
    # 13 the map fills · 17 the ones that go, one block of wood for each group · 21 the others come closer · 23 the tune
    o.n('bells', 13, m('D4'), 5, 60); o.n('timp', 13, m('D3'), 2, 70); o.n('slow', 13, ms('D3 A3 D4 F#4'), 4, 50); [o.n('harp', 13 + .14 * i, p, 1.6, 44 + i) for i, p in enumerate(ms('D3 A3 D4 F#4 A4 D5 E5 F#5 A5 B5 D6 F#6'))]; clock(15, 17, 56)
    [o.n('kit', 17 + .2 * i, 77 if i % 2 else 76, .1, 62 - i) for i in range(18)]; [o.n('marimba', 17 + .2 * i, p, .25, 66 - i) for i, p in enumerate(ms('F#6 E6 D6 B5 A5 F#5 E5 D5 B4 A4 F#4 E4 D4 B3 A3 F#3 E3 D3'))]; o.n('trem', 17, ms('B3 D4 F#4'), 3.7, 46); o.n('cello', 17, m('B2'), 3.6, 52); o.sfx(17, 'rev', .5)
    o.n('slow', 20.8, ms('G3 B3 E4'), 2.2, 46); run(21.1, 'E4 G4 B4 C#5 E5 G5 A5 B5', d=.2, v=48); o.sfx(22, 'rise', .8); kit(23, 5, k=84, c=60, h=40); bed(23, ('D',), 66, 62); o.line('str', 23, 'F#5:1 D5:.5 E5:.5 F#5:1 A5:1 D5:1', 74); o.line('celesta', 23, 'F#5:1 D5:.5 E5:.5 F#5:1 A5:1 D5:1', 74); o.line('horn', 23, 'D4:2 A4:2', 54); o.n('timp', 23, m('D3'), 1.6, 72)
    # 28 the white page: only the clock and a piano
    clock(28, 32, 52); o.n('piano', 28, ms('D3 A3'), 4, 46); o.line('piano', 28, 'D5:1 F#5:.5 A5:.5 G5:.5 E5:1', 62, d=1.5)
    # 32 flash: sixteenths; three times in, three times out
    kit(32, 8, k=88, c=64, h=52); [o.n('marimba', 32 + .25 * i, ms('D5 A4 F#5 A4 E5 A4 F#5 D5')[i % 8], .22, 54 + (12 if i % 4 == 0 else 0)) for i in range(31)]
    for i, c in enumerate(('Bm', 'A')): r = m(H[c][0]); [o.n('bass', 32 + 4 * i + .5 * j, r, .4, 68 - 8 * (j % 2)) for j in range(8)]; o.n('str', 32 + 4 * i, ms(H[c][1]), 3.8, 44)
    for a, z in ((32.6, 33.6), (34.6, 35.4), (36.4, 37.6)): o.sfx(a, 'token', .7); [o.n('glock', a + j * (z - a) / 4, p, .4, 52 + 3 * j) for j, p in enumerate(ms('A5 B5 D6 E6'))]; o.sfx(z, 'swoosh', .7)
    # 40 fast: eighths; it walks, and leaves
    kit(40, 8, k=82, c=58, h=36); clock(40, 48, 58, .5); [o.n('bass', 40 + j, m('G2') if j < 4 else m('A2'), .8, 66) for j in range(8)]; o.line('clar', 40, T1, 70); o.line('pizz', 40, T1, 62, up=12); o.n('str', 40, ms('B3 D4 G4'), 3.9, 46); o.n('str', 44, ms('A3 C#4 E4'), 3.9, 46); o.sfx(40.6, 'token', .7); o.sfx(45, 'swoosh', .7); run(47.2, 'A4 C#5 E5 G5', d=.2, v=46)
    # 48 patient: long notes, one tick for two beats; at 52.6 the hour strikes
    clock(48, 58, 50, 2.); o.n('timp', 48, m('D3'), 2, 58); o.sfx(48.6, 'token', .7)
    for b, c, d in ((48, 'D', 4), (52, 'G', 2.6), (54.6, 'A7', 3.4)): o.n('slow', b, ms(H[c][1]), d + .2, 56); o.n('cello', b, m(H[c][0]), d, 60)
    o.line('violin', 48.6, 'A4:2 D5:2 F#5:3 E5:1 D5:1.4', 74); o.line('horn', 49, 'D4:3.6 G4:2 C#4:3', 50); [o.n('harp', 48 + .5 * i, p, 1.8, 42) for i, p in enumerate(ms('D3 A3 D4 F#4 A4 F#4 D4 A3 G2 D3 G3 B3 D4 B3 G3 D3 A2 E3 G3'))]; o.n('bells', 52.6, m('D4'), 6, 84); o.n('bells', 52.6, m('D3'), 6, 66); o.n('glock', 52.6, m('D6'), 2, 50)
    # 58 the site: the tune, everybody. 62 one tap
    bed(58, ('D', 'Bm', 'D'), 68, 60); kit(58, 12, k=88, c=66, h=44); clock(58, 70, 44); o.line('str', 58, T1, 80); o.line('celesta', 58, T1, 74); o.line('glock', 58, T1, 48, up=12); o.line('str', 66, 'G5:1 F#5:.5 E5:.5 D5:1 C#5:.8', 78); o.line('celesta', 66, 'G5:1 F#5:.5 E5:.5 D5:1 C#5:.8', 72); o.line('horn', 58, 'D4:4 F#4:4 G4:2 A4:2', 54); o.n('timp', 58, m('D3'), 2, 74); o.sfx(58, 'swoosh', .8); o.sfx(62, 'tick', 1.); run(62, 'D5 F#5 A5 D6 F#6', d=.12, v=52)
    # 70 six: a note for each · 76 five go, a note less each time, and the clock is alone · 81 one is still in
    o.n('slow', 70, ms('D3 A3 D4'), 6, 48); o.n('cello', 70, m('D3'), 6, 54); clock(70, 80, 46)
    for i, p in enumerate(ms('D5 E5 F#5 A5 B5 D6')): o.n('celesta', 70.6 + .5 * i, p, 1.6, 66 + 2 * i); o.n('pizz', 70.6 + .5 * i, p - 12, .4, 58); o.sfx(70.6 + .5 * i, 'token', .55)
    for j, (p, c) in enumerate(zip(ms('B5 A5 F#5 E5 D5'), (ms('B3 D4 F#4 B4'), ms('A3 D4 F#4'), ms('G3 B3 D4'), ms('G3 B3'), ms('G3')))): b = 76 + .8 * j; o.n('marimba', b, p, .5, 68 - 3 * j); o.n('kit', b, 77, .2, 64); o.n('str', b, c, .76, 52 - 5 * j); o.sfx(b, 'tick', .6)
    o.n('timp', 81, m('D3'), 3, 66); o.n('bells', 81, m('D4'), 5, 58); o.n('slow', 81, ms('D3 A3 D4 F#4'), 5.2, 58); o.n('cello', 81, m('D3'), 5, 62); o.line('violin', 81, 'F#5:1.5 E5:.5 D5:1 A5:2', 78); run(81, 'D4 F#4 A4 D5 F#5 A5', d=.1, v=48); [o.n('celesta', 81 + i, m('A5'), 1, 54 - 4 * i) for i in range(4)]
    # 86 the page of the token: quiet, walking
    bed(86, ('Em', 'A'), 60, 50); clock(86, 94, 46); kit(86, 8, k=70, h=32); o.line('clar', 86, T2, 68); o.line('celesta', 86, T2, 58, up=12); o.sfx(86, 'swoosh', .7); [o.sfx(87 + .5 * i, 'blip', .5) for i in range(2)]
    # 94 nine bought, all left: in minor. 100 we say it: the major comes back
    for i, c in enumerate(('Bm', 'Gm')): b = 94 + 3 * i; o.n('slow', b, ms(H[c][1]), 3, 50); o.n('cello', b, m(H[c][0]), 2.9, 56)
    clock(94, 97, 50); o.line('clar', 94.2, 'F#5:1 D5:1 B4:1.6', 62); o.sfx(97.6, 'tick', .9); o.n('celesta', 97.6, ms('Bb4 G5'), 2, 54); o.n('timp', 96.1, m('B2'), 1.4, 60)
    o.n('timp', 100, m('D3'), 2.4, 80); o.n('bells', 100, m('D4'), 5, 66); bed(100, ('D',), 66, 64); o.line('horn', 100, 'D4:1 F#4:1 A4:2', 66); o.line('str', 100, 'D5:1 F#5:1 A5:2', 76); kit(100, 4, k=84, c=62, h=40); run(103.1, 'A4 C#5 E5 G5 A5', v=48)
    # 104 ask Mandy: keys, and the answer
    bed(104, ('G', 'D'), 62, 46); o.n('bass', 112, m('A2'), .9, 64); o.n('pizz', 112, ms('A3 C#4 E4'), .4, 56); o.n('pizz', 113, ms('A3 C#4 G4'), .4, 58); kit(104, 10, k=76, c=52, h=36); [o.n('marimba', 104.9 + .17 * i, m('D5') + (0, 2, 4, 7)[i % 4], .15, 50 + 6 * (i % 3 == 0)) for i in range(14)]; o.sfx(104, 'swoosh', .7); o.sfx(107.4, 'blip', 1.); o.line('clar', 108, 'A5:1 F#5:.5 G5:.5 A5:1 F#5:1 E5:2', 66); o.line('pizz', 108, 'A5:1 F#5:.5 G5:.5 A5:1 F#5:1 E5:2', 58)
    # 114 the white page: three lines, three answers of a piano
    clock(114, 122, 46); [(o.line('piano', 114.2 + 2 * i, s, 64, d=1.5), o.n('piano', 114.2 + 2 * i, ms(l), 2.4, 46)) for i, (s, l) in enumerate((('D5:.5 E5:.5 F#5:1', 'D3 A3'), ('E5:.5 F#5:.5 G5:1', 'E3 B3'), ('F#5:.5 A5:.5 B5:1', 'G2 D3')))]; o.n('slow', 118.2, ms('G3 B3 D4'), 3.8, 42); o.n('piano', 120.2, ms('A2 E3 G3 C#4'), 2, 44); run(121.2, 'A3 C#4 E4 G4 A4 C#5 E5', v=46)
    # 122 the end: the tune once more, and the clock goes on alone
    o.n('timp', 122, m('D3'), 2, 78); o.n('bells', 122, m('D4'), 6, 66); bed(122, ('D', 'G'), 66, 62); kit(122, 7, k=84, c=60, h=40); o.line('str', 122, 'F#5:1 D5:.5 E5:.5 F#5:1 A5:1 G5:1 E5:1 D5:5', 80); o.line('celesta', 122, 'F#5:1 D5:.5 E5:.5 F#5:1 A5:1 G5:1 E5:1 D5:4', 74); o.line('glock', 122, 'F#5:1 D5:.5 E5:.5 F#5:1 A5:1 G5:1 E5:1 D5:4', 48, up=12); o.line('horn', 122, 'D4:4 B3:2 A3:4', 56); o.n('str', 128, ms('A3 D4 F#4'), 5.6, 54); o.n('cello', 128, m('D3'), 5.6, 58); run(128, 'D3 A3 D4 F#4 A4 D5 F#5 A5', d=.14, v=50); clock(128, 133, 54); o.n('bells', 128, m('D3'), 5, 50)
    o.mix({**dict(celesta=(.064, -.2, .35), harp=(.044, .35, .4), glock=(.024, .3, .55), slow=(.050, 0, .7, 3800), str=(.064, -.1, .55, 6500), violin=(.048, -.15, .5, 6000), cello=(.050, .3, .5, 3000), pizz=(.060, -.3, .35), marimba=(.054, .3, .3), bass=(.054, 0, .1), timp=(.056, .1, .6), horn=(.046, .35, .75, 3600), bells=(.036, -.3, .8), clar=(.052, .25, .4), trem=(.044, .1, .6, 5000), piano=(.060, -.05, .4, 7000), kit=(.034, .12, .22)), 'kit.25': (.066, 0, .12)}, room=1.6, wet=.28)


# ---- 9 · the inverted pyramid. D dorian, because its white keys mirror each other around D: the tune of the wallets goes up; when the pyramid turns, every step up becomes the same step down, and it is still in key.
# The band is the pyramid: the bass is the dev, chords and drums are the tokens, the tune is the wallets. The bass comes back alone, then the chords, and the tune only when the ground holds; at the end the tune and its mirror play together
def v9():
    o = Band('v9'); inv = lambda p, a=74: 2 * a - p
    H = dict(Dm=('D2', 'F3 A3 C4 E4'), G=('G2', 'F3 B3 D4 E4'), C=('C2', 'E3 G3 B3 D4'), F=('F2', 'E3 A3 C4 D4'), Em=('E2', 'D3 G3 B3 D4'), Am=('A2', 'E3 G3 C4 E4'), Bb=('Bb1', 'F3 A3 D4 F4'), A7=('A1', 'G3 C#4 F4 Bb4'), Gm=('G1', 'F3 Bb3 D4 A4'))
    TUNE = [('D5', 0, .5), ('F5', .5, .5), ('A5', 1, .75), ('C6', 1.75, .25), ('A5', 2, 1), ('G5', 3, .5), ('E5', 3.5, .5)]; TAIL = [('D5', 0, .5), ('E5', .5, .5), ('G5', 1, .75), ('A5', 1.75, .25), ('D5', 2, 1.8)]
    def tune(b, ins, v, t=TUNE, up=0, mir=0, d=.92): [o.n(i, b + a, (inv(m(p)) if mir else m(p)) + up, l * d, v + (6 if a % 1 == 0 else 0)) for i in ins.split() for p, a, l in t]
    def riff(b, c, v=78, n=4, busy=1):                                              # the bass: root, a push, the octave, a walk to the next bar
        r = m(H[c][0]); r += 12 if r < 28 else 0; P = [(0, 0, .8), (.75, 0, .2), (1.5, 12, .4), (2, 0, .4), (2.75, 7, .2), (3, 10, .4), (3.5, 7, .4)] if busy else [(0, 0, 1.6), (2, 7, .8), (3.5, 10, .4)]
        for a, k, l in P: a < n and o.n('bass', b + a, r + k, l, v + (6 if a == 0 else -2))
    def beat(b, n, k=96, s=86, h=46, ride=0, ghost=1):                              # the drums, swung a little
        for q in range(int(n * 4)):
            a = b + q * .25 + (.035 if q % 2 else 0); z = q % 16
            if z in (0, 6, 10): o.n('kit.8', a, 36, .2, k if z == 0 else k - 14)
            if z in (4, 12): o.n('kit.8', a, 38, .2, s); o.n('kit.8', a, 39, .2, s - 34)
            elif ghost and z in (7, 9, 15): o.n('kit.8', a, 38, .1, 26)
            if h: o.n('kit.8', a, 42 if z != 14 else 46, .12, h + (12 if z % 4 == 0 else 0) - (10 if z % 2 else 0))
            if ride and z % 4 == 0: o.n('kit.8', a, 51, .5, ride)
    snap = lambda b, n, v=58, step=2: [o.n('kit.8', b + 1 + step * i, 39, .1, v) for i in range(int(n / step))]
    def ch(b, c, v=54, ins='ep', at=((0, .5), (1.5, .4), (2.5, .9))): [o.n(ins, b + a, ms(H[c][1]), l, v + (5 if a == 0 else 0)) for a, l in at]
    stab = lambda b, c, v=92, d=.3: (o.n('brass', b, [p + 12 for p in ms(H[c][1])], d, v), o.n('brass', b, m(H[c][0]) + 24, d, v - 8))
    fill = lambda b, v=70: [o.n('kit.8', b + .25 * i, p, .2, v + 5 * i) for i, p in enumerate((48, 47, 45, 43))]
    # 0 the cover: the whole band; the turn of the word is answered by the mirror. 6 scissors: two hats, and the cut
    o.sfx(0, 'swell', .7); [riff(4 * i, c) for i, c in enumerate(('Dm', 'G'))]; beat(0, 6); [ch(4 * i, c) for i, c in enumerate(('Dm', 'G'))]; tune(0, 'vibes flute', 84, TUNE[:5]); stab(0, 'Dm'); tune(4, 'vibes flute', 82, TAIL); stab(2, 'Dm', 98); o.sfx(2, 'swoosh', .8); o.sfx(3.5, 'tick', .8); stab(4, 'G', 84)
    [o.n('kit.8', 6 + .5 * i, 46 if i % 2 else 42, .2, 84) for i in range(4)]; o.n('kit.8', 7.9, 49, 2, 84); o.sfx(7.9, 'swoosh', .9); fill(6.9, 56)
    # 10 the wallets: the tune, alone · 12.5 the tokens: chords under it · 15 the dev: at last a bass note, and it is the wrong one
    o.n('bass', 8, m('D2'), 1.6, 60); snap(8, 12, 54); tune(10, 'vibes', 86, TUNE[:4]); o.sfx(10, 'wallet', .8); [o.n('glock', 10.5 + .11 * i, p, .3, 44) for i, p in enumerate(ms('D6 E6 G6 A6 C7'))]; o.n('kit.8', 10, 36, .3, 92); [o.n('kit.8', 10 + .5 * i, 42, .1, 40 + 8 * (i % 2 == 0)) for i in range(20)]
    ch(12.5, 'F', 60, at=((0, 1.),)); ch(14, 'G', 56, at=((0, .8),)); tune(12.5, 'vibes', 80, TAIL[:4]); o.sfx(12.5, 'token', .8); o.n('kit.8', 12.5, 36, .3, 92); o.n('pizz', 12.5, ms('F3 A3'), .3, 60); o.n('pizz', 14, ms('G3 B3'), .3, 56)
    o.n('kit.8', 15, 36, .3, 96); o.n('bass', 15, m('Bb1') + 12, 1.4, 74); ch(15, 'Bb', 58, at=((0, 1.4),)); o.sfx(15, 'pulse', .8); o.n('bass', 16.5, m('A1') + 12, 2.6, 70); ch(16.5, 'A7', 52, at=((0, 2.4),)); tune(16.6, 'clar', 60, [('F5', 0, .5), ('E5', .5, .5), ('C#5', 1, 1.6)]); fill(19, 60)
    # 20 the token: seventeen notes, one for each wallet. 26 clean
    riff(20, 'Dm', 74, busy=0); stab(20.5, 'Dm', 80, .25); stab(21, 'F', 74, .25); beat(20, 6, 84, 66, 40); [o.n('vibes', 21.6 + .2 * i, p, .5, 60 + 2 * i) for i, p in enumerate(ms('D4 E4 F4 G4 A4 B4 C5 D5 E5 F5 G5 A5 B5 C6 D6 E6 F6'))]; [o.sfx(21.6 + .2 * i, 'token', .34) for i in range(0, 17, 2)]; riff(24, 'G', 76, 2, busy=0); ch(22, 'Dm', 46, at=((0, 1.6),)); ch(24, 'G', 48, at=((0, 1.6),))
    ch(26, 'C', 70, at=((0, 1.8),)); o.n('kit.8', 26, 36, .3, 100); o.n('kit.8', 26, 38, .3, 92); o.n('bass', 26, m('C2') + 12, 1.8, 74); o.sfx(26, 'chime', .8); o.n('glock', 26, ms('E6 G6 C7'), 1.4, 50)
    # 28 under it: the band is gone; the bass, a snap, and low strings. 33 sold
    o.sfx(28, 'rev', .8); o.n('timp', 28, m('D2') + 12, 2, 72); o.n('cello', 28, m('D2') + 12, 5, 50); o.n('trem', 29, ms('D3 F3 A3'), 4, 40); snap(28, 8, 50); [o.n('pizz', 28.8 + .5 * i, m(p), .3, 58) for i, p in enumerate('D3 F3 A3 G#3'.split())]
    for i, p in enumerate(ms('D4 F4 A4')): o.n('vibes', 30.5 + .5 * i, p, 1.4, 62); o.n('bass', 30.5 + .5 * i, m('D2') + 12, .3, 62); o.sfx(30.5 + .5 * i, 'wallet', .5)
    o.n('trem', 31.4, ms('G#3 B3 D4'), 1.6, 52); [o.n('kit.8', 32 + .25 * i, 42, .1, 40 + 10 * i) for i in range(4)]
    o.n('kit.8', 33, 36, .4, 112); o.n('kit.8', 33, 38, .4, 104); o.n('timp', 33, m('G#2'), 2, 92); stab(33, 'Bb', 100, .5); o.n('bass', 33, m('Bb1') + 12, 1.2, 88); o.sfx(33, 'tick', 1.); o.n('cello', 33, m('Bb1') + 12, 1.4, 60); o.n('clar', 34.2, m('D5'), .45, 58); o.n('clar', 34.7, m('C5'), .45, 56); o.n('clar', 35.2, m('A4'), .8, 54); o.n('bass', 34.5, m('A1') + 12, 1.2, 70); o.n('slow', 34.5, ms('G3 C#4 F4'), 1.5, 44)
    # 36 from the wrong end: a word, a hit
    for b, c in ((36, 'Dm'), (36.9, 'Gm'), (38, 'A7')): stab(b, c, 96, .4); o.n('bass', b, m(H[c][0]) + 12, .5, 88); o.n('kit.8', b, 36, .3, 104); o.n('kit.8', b, 49 if b == 36 else 38, .5, 84)
    [o.n('marimba', 38 + .045 * i * 2, p, .15, 60 + i) for i, p in enumerate(ms('D6 C6 B5 A5 G5 F5 E5 D5'))]; [o.n('kit.8', 38.8 + .1 * i, 38, .1, 34 + 6 * i) for i in range(12)]; o.sfx(38, 'swoosh', .6)
    # 40 the tune goes up… 44 …the pyramid turns, and the same tune comes down
    [riff(40, 'Dm', 80, 3)]; beat(40, 3, 92, 80, 44); ch(40, 'Dm', 56, at=((0, .5), (1.5, .4))); tune(40, 'vibes flute', 86, TUNE[:5]); o.sfx(42.6, 'rise', .8); [o.n('harp', 43 + .083 * i, p, .8, 46 + 2 * i) for i, p in enumerate(ms('D4 E4 F4 G4 A4 B4 C5 D5 E5 F5 G5 A5'))]; [o.n('kit.8', 43 + .125 * i, 38, .1, 40 + 7 * i) for i in range(8)]
    o.n('kit.8', 44, 49, 3, 104); o.n('kit.8', 44, 36, .4, 112); o.sfx(44, 'swoosh', 1.); o.n('timp', 44, m('D2') + 12, 2, 90); [o.n('harp', 44 + .083 * i, p, .8, 66 - 2 * i) for i, p in enumerate(ms('D6 C6 B5 A5 G5 F5 E5 D5 C5 B4 A4 G4'))]; stab(44.6, 'G', 100, .5); o.n('bass', 44.6, m('G2') - 12 + 12, 1, 88)
    riff(45, 'G', 80, 3); beat(45, 3, 92, 80, 44); tune(45, 'vibes flute', 84, [(p, a, l) for p, a, l in TUNE[:5]], mir=1); ch(45, 'G', 54, at=((.5, .4), (2, .6))); [o.sfx(46.4 + .4 * i, 'blip', .6) for i in range(3)]
    # 48 it stands on one wallet: everything stops but the bass
    stab(48, 'Dm', 90, .3); o.n('kit.8', 48, 36, .3, 104); stab(48.4, 'Dm', 84, .3); o.n('kit.8', 49, 36, .4, 110); o.n('timp', 49, m('D2') + 12, 2, 84); o.n('bass', 49, m('D2') + 12, 1.6, 100); o.sfx(49, 'pulse', 1.); [o.n('bass', 50.5 + a, m(p), l, 88) for p, a, l in (('D3', 0, .2), ('C3', .25, .2), ('A2', .5, .2), ('F2', .75, .2), ('D2', 1, .4))]
    # 52 the dev: a bass solo, a kick and a snap
    for i, c in enumerate(('Dm', 'Dm', 'G')): riff(52 + 4 * i, c, 94); [o.n('kit.8', 52 + 4 * i + a, 36, .3, 92) for a in (0, 1.5, 2.5)]; o.n('kit.8', 52 + 4 * i + 3.75, 42, .1, 50)
    snap(52, 12, 66); [o.n('kit.8', 52 + .5 * i, 42, .08, 30 + 8 * (i % 2 == 0)) for i in range(24)]; o.n('kit.8', 52, 49, 2, 80); o.sfx(52, 'swoosh', .8); [o.sfx(a, 'blip', .8) for a in (55, 57, 59)]; [o.n('muted', a, m(p), .3, 70) for a, p in ((55, 'A4'), (57, 'C5'), (59, 'D5'))]; [o.n('muted', 60.6 + .25 * i, m(p), .2, 72) for i, p in enumerate('D5 C5 A4 G4'.split())]; o.sfx(60.6, 'tick', .8); fill(63, 74)
    # 64 the tokens: chords and the drums
    for i, c in enumerate(('Dm', 'G', 'C')): riff(64 + 4 * i, c, 86); ch(64 + 4 * i, c, 64); o.n('pizz', 64 + 4 * i + 3, ms(H[c][1])[1:3], .3, 54)
    beat(64, 11.5, 98, 90, 50, ride=30); o.n('kit.8', 64, 49, 2, 92); stab(64, 'Dm', 88); o.sfx(64, 'swoosh', .8)
    for a in (67.2, 68.7, 70.2): stab(a, 'Bb' if a < 70 else 'F', 86, .22); o.sfx(a, 'tick', .9)
    [o.n('clar', 72 + .5 * i, m(p), .45, 64) for i, p in enumerate('G4 A4 B4 D5 E5 D5'.split())]; o.sfx(74.8, 'rise', .7); [o.n('kit.8', 75 + .125 * i, 38, .1, 44 + 7 * i) for i in range(8)]
    # 76 the ground holds: three hits · 78 and the tune is back
    for b, c in ((76, 'Dm'), (76.4, 'Dm'), (76.9, 'G')): stab(b, c, 92, .28); o.n('kit.8', b, 36, .3, 104); o.n('bass', b, m(H[c][0]) + 12, .3, 90)
    o.n('kit.8', 78, 49, 3, 106); o.n('timp', 78, m('D2') + 12, 2, 84); o.sfx(78, 'chime', .9)
    for i, c in enumerate(('Dm', 'G')): b = 78 + 4 * i; k = 4 if i == 0 else 2; riff(b, c, 88, k); ch(b, c, 60, at=((0, .5), (1.5, .4))); o.n('str', b, [p + 12 for p in ms(H[c][1])], k - .2, 60)
    beat(78, 6, 100, 92, 52, ride=36); tune(78, 'vibes flute tenor', 90); tune(82, 'vibes flute tenor', 88, TAIL[:4]); [o.sfx(79.4 + .315 * i, 'token', .4) for i in range(9)]
    # 84 the next days: the tune, then its mirror as an answer, then both at once
    for i, c in enumerate(('Dm', 'G', 'C', 'G')): b = 84 + 4 * i; riff(b, c, 88); ch(b, c, 60); o.n('str', b, [p + 12 for p in ms(H[c][1])], 3.8, 52)
    beat(84, 15, 100, 92, 52, ride=36); o.n('kit.8', 84, 49, 2, 92); o.n('kit.8', 92, 49, 2, 88); tune(84, 'vibes flute', 88); stab(87, 'Dm', 84, .25); tune(88, 'vibes tenor', 86, mir=1, up=0); tune(92, 'vibes flute tenor', 86); tune(92, 'muted', 66, mir=1); tune(96, 'vibes flute', 86, TAIL); tune(96, 'muted tenor', 64, TAIL, mir=1); o.sfx(84.6, 'swoosh', .7); o.sfx(86.6, 'tick', .8); o.sfx(88, 'swoosh', .7); o.sfx(92, 'swoosh', .7); o.sfx(95.6, 'chime', .6); fill(99, 78)
    # 100 the next cover: the whole band, the tune and the mirror meeting on D
    for i, c in enumerate(('Dm', 'G')): b = 100 + 4 * i; riff(b, c, 90); ch(b, c, 62); o.n('str', b, [p + 12 for p in ms(H[c][1])], 3.9, 60)
    beat(100, 8, 102, 94, 54, ride=38); o.n('kit.8', 100, 49, 3, 104); stab(100, 'Dm', 96); stab(102, 'Dm', 92, .25); stab(103, 'F', 90, .25); tune(100, 'vibes flute tenor', 92); tune(100, 'muted', 70, mir=1); tune(104, 'vibes flute tenor', 88, TAIL); tune(104, 'muted', 68, TAIL, mir=1); o.sfx(100.5, 'swoosh', .8)
    stab(108, 'Dm', 98, .5); o.n('kit.8', 108, 36, .4, 110); o.n('kit.8', 108, 49, 4, 100); o.n('bass', 108, m('D2') + 12, 3.4, 92); ch(108, 'Dm', 58, at=((0, 3.6),)); o.n('str', 108, ms('D4 A4 D5'), 3.6, 54); o.n('vibes', 108, ms('D5 F5 A5 D6'), 3.4, 66); [o.n('harp', 108.1 + .1 * i, p, 2, 50) for i, p in enumerate(ms('D3 A3 D4 F4 A4 C5 E5 A5 D6'))]
    o.mix({**dict(bass=(.082, 0, .04), ep=(.046, -.28, .18, 5200), vibes=(.060, .18, .30), flute=(.034, -.2, .4), tenor=(.040, .28, .3, 5200), muted=(.040, -.35, .35), brass=(.050, .1, .3, 6500), clar=(.044, -.25, .35), pizz=(.040, .3, .3), harp=(.034, .4, .4), str=(.040, 0, .55, 5600), slow=(.036, 0, .6, 3800), trem=(.040, .1, .55, 4600), cello=(.044, .2, .5, 2600), timp=(.052, .1, .5), glock=(.018, .3, .5), marimba=(.046, .3, .3)), 'kit.8': (.092, 0, .10)}, room=1.1, wet=.20, fade=1.8)


# ---- what films 10 and 11 have in common with 9: the bass that walks, the drums, the hits (H: chord → bass note, notes)
def rhythm(o, H):
    def riff(b, c, v=80, n=4, busy=1, up=12): r = m(H[c][0]); r += up if r < 28 else 0; [a < n and o.n('bass', b + a, r + k, l, v + (6 if a == 0 else -2)) for a, k, l in ([(0, 0, .8), (.75, 0, .2), (1.5, 12, .4), (2, 0, .4), (2.75, 7, .2), (3, 9, .4), (3.5, 7, .4)] if busy else [(0, 0, 1.6), (2, 7, .8), (3.5, 9, .4)])]
    def beat(b, n, k=96, s=86, h=46, ride=0, ghost=1, clap=1):
        for q in range(int(n * 4)):
            a = b + q * .25 + (.035 if q % 2 else 0); z = q % 16
            if k and z in (0, 6, 10): o.n('kit.8', a, 36, .2, k if z == 0 else k - 14)
            if s and z in (4, 12): o.n('kit.8', a, 38, .2, s); clap and o.n('kit.8', a, 39, .2, s - 30)
            elif s and ghost and z in (7, 9, 15): o.n('kit.8', a, 38, .1, 26)
            if h: o.n('kit.8', a, 42 if z != 14 else 46, .12, h + (12 if z % 4 == 0 else 0) - (10 if z % 2 else 0))
            if ride and z % 4 == 0: o.n('kit.8', a, 51, .5, ride)
    def ch(b, c, v=54, ins='ep', at=((0, .5), (1.5, .4), (2.5, .9))): [o.n(ins, b + a, ms(H[c][1]), l, v + (5 if a == 0 else 0)) for a, l in at]
    def stab(b, c, v=92, d=.3): o.n('brass', b, [p + 12 for p in ms(H[c][1])], d, v); o.n('brass', b, m(H[c][0]) + 24, d, v - 8)
    def tune(b, ins, v, t, up=0, d=.92, step=1.): [o.n(i, b + a * step, m(p) + up, l * d * step, v + (6 if a % 1 == 0 else 0)) for i in ins.split() for p, a, l in t]
    return riff, beat, ch, stab, tune, (lambda b, n, v=58, step=2: [o.n('kit.8', b + 1 + step * i, 39, .1, v) for i in range(int(n / step))]), (lambda b, v=70: [o.n('kit.8', b + .25 * i, p, .2, v + 5 * i) for i, p in enumerate((48, 47, 45, 43))]), (lambda b, k=96, c=0: (o.n('kit.8', b, 36, .3, k), c and o.n('kit.8', b, 49, 3, c)))
LV = {**dict(bass=(.082, 0, .04), ep=(.046, -.28, .18, 5200), vibes=(.058, .18, .30), flute=(.034, -.2, .4), tenor=(.040, .28, .3, 5200), muted=(.042, -.35, .3), brass=(.050, .1, .3, 6500), clar=(.044, -.25, .35), pizz=(.040, .3, .3), harp=(.034, .4, .4), str=(.040, 0, .55, 5600), slow=(.036, 0, .6, 3800), trem=(.040, .1, .55, 4600), cello=(.044, .2, .5, 2600), timp=(.052, .1, .5), glock=(.018, .3, .5), marimba=(.046, .3, .3), piano=(.050, -.15, .2, 7000), horn=(.040, .3, .6, 3600)), 'kit.8': (.092, 0, .10)}


# ---- 10 · Mandy picks, you check. Original, in F. The list is a machine of short notes; the pick is the first tune; the good parts are in major, the bad ones in minor; and then the community builds the band: every person who speaks brings one instrument, and it takes off when all of them are there
def v10():
    o = Band('v10'); H = dict(F=('F2', 'E3 A3 C4 D4'), Dm=('D2', 'F3 A3 C4 E4'), Bb=('Bb1', 'F3 A3 C4 D4'), C=('C2', 'E3 G3 Bb3 D4'), Gm=('G1', 'F3 Bb3 D4 A4'), Am=('A1', 'E3 G3 C4 E4'), Fm=('F2', 'Eb3 Ab3 C4 G4'), Db=('Db2', 'F3 Ab3 C4 Eb4'), Bbm=('Bb1', 'F3 Ab3 Db4 C5'), C7=('C2', 'E3 Bb3 Db4 G4'))
    riff, beat, ch, stab, tune, snap, fill, hit = rhythm(o, H); out = []
    A1 = [('C5', 0, .5), ('F5', .5, .5), ('A5', 1, .75), ('G5', 1.75, .25), ('F5', 2, .5), ('D5', 2.5, .5), ('F5', 3, 1)]; A2 = [('A5', 0, .5), ('Bb5', .5, .5), ('C6', 1, .75), ('A5', 1.75, .25), ('G5', 2, 1), ('F5', 3, .5), ('G5', 3.5, .5)]; A3 = [('D6', 0, .5), ('C6', .5, .5), ('A5', 1, .75), ('F5', 1.75, .25), ('G5', 2, .5), ('A5', 2.5, .5), ('G5', 3, 1)]; A4 = [('A5', 0, .5), ('G5', .5, .5), ('D5', 1, .75), ('E5', 1.75, .25), ('F5', 2, 1.8)]
    # 0 the cover
    o.sfx(0, 'swell', .7); riff(0, 'F'); riff(4, 'Bb', n=2.6); beat(0, 6.5); ch(0, 'F'); ch(4, 'Bb', at=((0, .5), (1.5, .4))); stab(0, 'F'); stab(2, 'F', 100); o.sfx(2, 'swoosh', .8); tune(0, 'vibes flute', 84, A1); tune(4, 'vibes flute', 82, A2[:4]); o.sfx(4, 'tick', .8); o.sfx(3.1, 'blip', .7); o.sfx(6.4, 'rise', .8); [o.n('harp', 6.6 + .1 * i, p, .8, 48 + 2 * i) for i, p in enumerate(ms('F3 A3 C4 D4 F4 A4 C5 D5 F5 A5 C6 D6 F6'))]
    # 8 the list: short notes that never stop · 12, 15, 17.5, 19.8 the falls
    hit(8, 92); o.voice(8.7, "Back already? Let's find something interesting.", cut=(.88, 2.60)); PAT = {'F': 'F4 C5 A4 D5', 'Dm': 'D4 A4 F4 C5', 'Bb': 'D4 Bb4 F4 C5', 'C': 'E4 Bb4 G4 D5', 'Gm': 'D4 Bb4 G4 A4'}
    seq = [(8, 'F', 4), (12, 'Gm', 3), (15, 'Dm', 2.5), (17.5, 'Bb', 2.3), (19.8, 'C', 2.2)]
    for k, (b, c, n) in enumerate(seq):
        p = ms(PAT[c]); [o.n('marimba', b + .25 * i, p[i % 4], .2, (66 if i % 4 == 0 else 50) - (0 if k else 6)) for i in range(int(n * 4))]; o.n('bass', b, m(H[c][0]) + (12 if m(H[c][0]) < 28 else 0), min(1.4, n), 84); [o.n('kit.8', b + .5 * i, 42, .1, 40 + 10 * (i % 2 == 0)) for i in range(int(n * 2))]; o.n('pizz', b + 1, ms(H[c][1])[:3], .3, 56)
        if k: hit(b, 108); o.n('kit.8', b, 38, .3, 98); stab(b, c, 90, .25); o.sfx(b, 'tick', 1.); [o.n('vibes', b + .5 + .055 * i, q, .2, 58 - i) for i, q in enumerate(ms('F6 D6 C6 A5 G5 F5 D5 C5 A4 G4 F4 D4'))]; o.sfx(b + .55, 'rev', .45)
    hit(22, 108, 88); ch(22, 'F', 64, at=((0, 1.),)); o.n('glock', 22, ms('A5 C6 F6'), 1.2, 58); o.sfx(22, 'chime', .8); o.n('bass', 22, m('F2'), 1., 88); o.sfx(23, 'swoosh', .9); [o.n('kit.8', 23 + .125 * i, 38, .1, 34 + 7 * i) for i in range(8)]
    # 24 the pick: the tune, by itself, then with friends
    hit(24, 100, 80); o.sfx(25.6, 'token', .9); riff(24, 'F', 78, busy=0); ch(24, 'F', 52, at=((0, 1.8), (2, 1.6))); tune(24, 'vibes', 84, A1); snap(24, 12, 54); riff(28, 'Bb', 80); ch(28, 'Bb', 54); tune(28, 'vibes flute', 82, A2); o.sfx(28.6, 'swoosh', .7); riff(32, 'C', 82); ch(32, 'C', 54); tune(32, 'vibes flute', 82, A3); [o.n('kit.8', 28 + .5 * i, 42, .1, 36 + 8 * (i % 2 == 0)) for i in range(16)]; fill(35, 66)
    # 36 the file: the good parts, one bright note each · 40 her voice · 46 the bad parts, the same tune in minor
    hit(36, 104, 84); stab(36, 'F', 92); stab(36.6, 'Bb', 90); o.sfx(37, 'swoosh', .7); riff(36, 'F', 86); riff(40, 'Bb', 74); riff(44, 'C', 82, 2); beat(36, 10, 92, 80, 44); ch(36, 'F', 56); ch(40, 'Bb', 46); ch(44, 'C', 56, at=((0, .5), (1.5, .4))); o.voice(40, 'The dev never sold. Not one cent.', cut=(0, 1.15)); [(o.n('glock', b, m(p), .8, 62), o.n('vibes', b, ms(q), .8, 62), o.sfx(b, 'chime', .4)) for b, p, q in ((41.6, 'D6', 'Bb4 D5'), (43, 'F6', 'D5 F5'), (44.2, 'G6', 'E5 G5'))]
    hit(46, 112); o.n('kit.8', 46, 38, .4, 104); stab(46, 'Fm', 100, .5); o.n('timp', 46, m('F2'), 2, 84); o.sfx(46, 'pulse', 1.); MN = {'F5': 'F5', 'A5': 'Ab5', 'D5': 'Db5'}; mi = lambda t: [(MN.get(p, p), a, l) for p, a, l in t]
    for i, (c, n) in enumerate((('Fm', 4), ('Db', 4))): b = 46 + 4 * i; riff(b, c, 80, n, busy=0); ch(b, c, 52, at=((0, 1.6), (2, 1.4))); o.n('slow', b, ms(H[c][1])[:3], 3.8, 44)
    tune(46.5, 'clar', 66, mi(A1[:5])); [(o.n('kit.8', b, 38, .3, 88), o.n('brass', b, ms(q), .25, 84), o.sfx(b, 'tick', .9)) for b, q in ((47.2, 'F4 Ab4 C5'), (49.5, 'Ab4 C5 F5'), (51.9, 'Db4 F4 Bb4'))]; snap(46, 7, 50); o.n('trem', 50, ms('F3 Ab3 Db4'), 3.6, 46)
    for b, c in ((53.6, 'Bbm'), (54.3, 'C7')): stab(b, c, 94, .35); hit(b, 104); o.n('bass', b, m(H[c][0]) + 12, .5, 90)
    [o.n('kit.8', 55 + .125 * i, 38, .1, 36 + 7 * i) for i in range(8)]; o.sfx(55, 'rise', .6)
    # 56 the community: one instrument for each person who speaks. kick · clap · hats · bass · piano · vibes · brass
    hit(56, 100); stab(57, 'F', 92); o.sfx(57, 'swoosh', .8); o.sfx(58, 'wallet', .5); [o.sfx(58 + .22 * i, 'token', .4) for i in range(8)]; [o.n('kit.8', 57 + i, 36, .2, 84) for i in range(3)]
    P = lambda b: 'F Dm Bb C'.split()[int((b - 60) // 4) % 4]
    for i in range(48):
        b = 60 + .25 * i; z = i % 16
        if b >= 60.2 and z in (0, 4, 8, 12): o.n('kit.8', b, 36, .2, 96)
        if b >= 61.4 and z in (4, 12): o.n('kit.8', b, 39, .2, 88); o.n('kit.8', b, 38, .2, 62)
        if b >= 62.6: o.n('kit.8', b + (.035 if i % 2 else 0), 46 if z in (2, 10) else 42, .1, 50 if i % 2 == 0 else 36)
        if b >= 63.6 and z in (0, 3, 6, 8, 11, 14): r0 = m(H[P(b)][0]); o.n('bass', b, (r0 if r0 >= 28 else r0 + 12) + (12 if z in (6, 14) else 0), .3, 86)
        if b >= 64.6 and z in (2, 7, 10, 15): o.n('piano', b, ms(H[P(b)][1]), .25, 66)
    [(o.n('glock', b, m(p), .5, 54), o.sfx(b, 'blip', .7)) for b, p in ((60.2, 'C6'), (61.4, 'D6'), (62.6, 'F6'), (63.6, 'G6'), (64.6, 'A6'), (65.6, 'C7'), (66.6, 'D7'))]; tune(65.6, 'vibes', 84, A1[:4]); stab(66.6, 'Bb', 86, .2); stab(67.3, 'Bb', 90, .2)
    for b, c in ((68, 'Bb'), (68.6, 'C')): stab(b, c, 98, .35); hit(b, 104)
    tune(69.4, 'vibes flute', 82, A4[:4]); fill(71, 76)
    # 72 if you want in: a bossa for one page, three clicks
    BS = ((72, 'Bb'), (76, 'Am'), (80, 'Gm'))
    for b, c in BS: r0 = m(H[c][0]) + 12; [o.n('bass', b + a, r0 + k, l, 76) for a, k, l in ((0, 0, 1.2), (1.5, 7, .4), (2, 7, 1.2), (3.5, 0, .4))]; ch(b, c, 54, at=((0, .5), (.75, .3), (1.5, .5), (2.5, .5), (3.25, .3))); [o.n('kit.8', b + .5 * i, 42, .1, 44 if i % 2 else 34) for i in range(8)]; [o.n('kit.8', b + a, 37, .1, 62) for a in (0, .75, 1.5, 2.5, 3.25)]; [o.n('kit.8', b + a, 36, .2, 72) for a in (0, 1.5, 2, 3.5)]
    tune(72, 'flute', 76, A2); tune(76, 'flute vibes', 76, A3); [o.sfx(b, 'tick', 1.) for b in (74, 76, 78)]; [o.n('marimba', b, ms(q), .4, 72) for b, q in ((74, 'F5 A5'), (76, 'G5 C6'), (78, 'A5 E6'))]; stab(80, 'Gm', 80, .3); stab(80.8, 'C', 82, .3); fill(83, 66)
    # 84 what takes off? · 87 a red line · 88 three, two, one · 89.5 everybody
    hit(84, 96); o.n('slow', 84, ms('F3 A3 C4'), 3, 42); o.n('bass', 84, m('F2'), 2, 76); tune(84, 'clar', 66, A1[:5]); snap(84, 4, 50); o.sfx(85.4, 'tick', .7); o.sfx(87, 'swoosh', .6); o.n('kit.8', 87, 38, .3, 86); stab(87.6, 'C', 94, .3); o.sfx(87.6, 'chime', .8); [(o.n('timp', 88 + .5 * i, m('C3'), .4, 84 + 8 * i), o.n('glock', 88 + .5 * i, m('C6'), .4, 60), o.sfx(88 + .5 * i, 'blip', 1.)) for i in range(3)]; o.sfx(88, 'rise', .9); [o.n('kit.8', 88 + .125 * i, 38, .1, 30 + 6 * i) for i in range(12)]
    hit(89.5, 116, 108); o.n('timp', 89.5, m('F2'), 2, 96); o.sfx(89.5, 'swoosh', 1.)
    for i, (b, c, n) in enumerate(((89.5, 'F', 2.5), (92, 'Bb', 4))): riff(b, c, 92, n); ch(b, c, 62, at=((0, .5), (1.5, .4))); o.n('str', b, [p + 12 for p in ms(H[c][1])], n - .1, 62); o.n('piano', b, ms(H[c][1]), .5, 74)
    beat(89.5, 6.5, 104, 96, 54, ride=38); tune(89.5, 'vibes flute tenor', 92, A1[:4]); tune(92, 'vibes flute tenor', 92, A2); stab(91.4, 'F', 90, .25); stab(94.5, 'Bb', 92, .25); stab(95, 'C', 94, .25); [o.sfx(89.8 + .4 * i, 'token', .4) for i in range(9)]
    # 96 the next cover: the whole band
    for i, c in enumerate(('F', 'Dm')): b = 96 + 4 * i; riff(b, c, 92); ch(b, c, 62); o.n('str', b, [p + 12 for p in ms(H[c][1])], 3.9, 60); o.n('piano', b + 2, ms(H[c][1]), .4, 68)
    beat(96, 8, 104, 96, 54, ride=38); hit(96, 110, 104); stab(96, 'F', 98); stab(97.4, 'F', 90, .25); stab(98.4, 'F', 94, .25); tune(96, 'vibes flute tenor', 92, A1); tune(100, 'vibes flute tenor', 90, A3); [o.sfx(98.6 + .3 * i, 'token', .5) for i in range(4)]; stab(103.5, 'C', 90, .25)
    stab(104, 'F', 100, .5); hit(104, 112, 100); o.n('bass', 104, m('F2'), 3.4, 92); ch(104, 'F', 58, at=((0, 3.6),)); o.n('str', 104, ms('F4 A4 C5'), 3.6, 54); o.n('vibes', 104, ms('A5 C6 F6'), 3.4, 66); [o.n('harp', 104.1 + .1 * i, p, 2, 50) for i, p in enumerate(ms('F3 C4 F4 A4 C5 D5 G5 C6 F6'))]
    o.mix(LV, room=1.1, wet=.20, fade=1.8)


# ---- 11 · who bought before the signal? Original. Five notes are the call: in C major, light and clean, while the story goes well. The picture stops, and that sound is really played backwards. In her office a small jazz trio has the same five notes, slow, in C minor;
# then the story is played again over a clock, and the last part turns the call into the groove of NEXORA, in E flat
def v11():
    o = Band('v11'); H = dict(C=('C2', 'E3 G3 B3 D4'), Am=('A1', 'G3 C4 E4 B4'), F=('F2', 'E3 A3 C4 G4'), G=('G1', 'F3 B3 D4 A4'), Dm=('D2', 'F3 A3 C4 E4'), Ab=('Ab1', 'Eb3 G3 C4 F4'), Cm=('C2', 'Eb3 G3 Bb3 D4'), Fm=('F2', 'Eb3 Ab3 C4 G4'), Bb=('Bb1', 'D3 Ab3 C4 F4'), Eb=('Eb2', 'G3 Bb3 D4 F4'), G7=('G1', 'F3 B3 Eb4 Ab4'), Db=('Db2', 'F3 Ab3 C4 Eb4'))
    riff, beat, ch, stab, tune, snap, fill, hit = rhythm(o, H); W = 2 / 3
    CALL = [('G4', 0, .5), ('C5', .5, .5), ('E5', 1, .5), ('G5', 1.5, 1.), ('E5', 2.5, .5), ('G5', 3, 1.)]; LOW = [('G4', 0, .5), ('C5', .5, .5), ('Eb5', 1, .5), ('G5', 1.5, 1.), ('Eb5', 2.5, .5), ('D5', 3, 1.)]
    def pump(b, c, n=4, v=70): r = m(H[c][0]); r += 12 if r < 31 else 0; [o.n('bass', b + .5 * i, r + (12 if i % 4 == 3 else 0), .34, v + (6 if i % 2 == 0 else -6)) for i in range(int(n * 2))]
    def pat(b, c, n, ins='marimba', v=46, up=12): p = ms(H[c][1]); [o.n(ins, b + .25 * i, p[(0, 2, 1, 3, 2, 1, 3, 0)[i % 8]] + up, .22, v + (8 if i % 4 == 0 else 0)) for i in range(int(n * 4))]
    # 0 the man with the perfect signal: a wide chord, and a bell every time the signal goes out
    o.sfx(0, 'swell', .7); o.n('slow', 0, ms('C3 G3 D4 E4'), 5, 54); o.n('slow', 5, ms('A2 G3 C4 E4'), 4.2, 56); o.n('cello', 0, m('C2') + 12, 4.6, 50); o.n('cello', 5, m('A1') + 12, 4, 52); ch(.2, 'C', 46, at=((0, 3.6),)); ch(5, 'Am', 46, at=((0, 3.4),))
    for b, p in ((1.5, 'G5 C6'), (4, 'G5 E6'), (6, 'A5 E6'), (8, 'B5 G6')): o.n('glock', b, ms(p), 2.4, 62); o.n('vibes', b, ms(p.replace('6', '5')), 2.2, 58); o.sfx(b, 'pulse', .9); o.n('bass', b, m('C2') + 12 if b < 5 else m('A1') + 12, 1, 66); o.n('kit.8', b, 36, .3, 84)
    [o.n('kit.8', 4 + .5 * i, 42, .1, 24 + 2 * i) for i in range(10)]; tune(2, 'vibes', 42, [('G4', 0, .5), ('C5', .5, .5), ('E5', 1, 1.)]); tune(6.5, 'vibes', 44, [('G4', 0, .5), ('C5', .5, .5), ('E5', 1, .5)])
    # 9 five past nine: the phone, and three messages
    o.sfx(9, 'swoosh', 1.); hit(9, 92); [pump(9 + 4 * i, c, 4) for i, c in enumerate(('F', 'G'))]; ch(9, 'F', 48); ch(13, 'G', 50); [o.n('kit.8', 9 + i, 36, .2, 84) for i in range(8)]; [o.n('kit.8', 9.5 + i, 42, .1, 46) for i in range(8)]; snap(9, 8, 62)
    for b, v in ((11.4, 80), (13.4, 84), (14.9, 88)): o.sfx(b, 'chime', .75); o.n('glock', b, m('E6'), .4, v - 12); o.n('glock', b + .25, m('G6'), 1.2, v - 8); o.n('marimba', b, ms('E5 G5'), .3, v); o.n('kit.8', b, 37, .1, 70)
    tune(9.4, 'vibes', 60, [('A4', 0, .5), ('C5', .5, .5), ('G5', 1, .9)]); fill(16, 58)
    # 17 the crowd: everybody comes in, one small note each
    for i, c in enumerate(('Am', 'F')): b = 17 + 4 * i; riff(b, c, 86); ch(b, c, 56); pat(b, c, 4, v=44 + 6 * i); o.n('str', b, [p + 12 for p in ms(H[c][1])], 3.9, 44 + 8 * i)
    beat(17, 8, 98, 88, 48); hit(17, 104, 84); tune(17, 'vibes flute', 80, CALL); tune(21, 'vibes flute', 84, [('A4', 0, .5), ('C5', .5, .5), ('F5', 1, .5), ('A5', 1.5, 1.), ('G5', 2.5, .5), ('C6', 3, 1.)]); [o.sfx(17.6 + 5.9 * (i / 17) ** .8, 'token', .42) for i in range(18)]; [o.sfx(b, 'blip', .6) for b in (20.2, 21.2, 22.2)]
    # 25 it takes off
    pump(25, 'G', 4, 86); pump(29, 'C', 4.5, 92); ch(25, 'G', 58); ch(29, 'C', 62); beat(25, 8.5, 104, 94, 54, ride=30); hit(25, 110, 96); o.sfx(25, 'rise', 1.); [o.n('str', 25 + .5 * i, p, .52, 58 + 3 * i) for i, p in enumerate(ms('G4 A4 B4 C5 D5 E5 F5 G5 A5 B5 C6 D6 E6 F6 F#6 G6 G6'))]
    tune(25, 'brass flute', 80, [('G4', 0, .5), ('B4', .5, .5), ('D5', 1, .5), ('G5', 1.5, 1.), ('D5', 2.5, .5), ('A5', 3, 1.)]); tune(29.4, 'brass flute vibes', 90, CALL); pat(25, 'G', 4, v=52); pat(29, 'C', 4.5, v=56); [o.n('kit.8', 31.5 + .125 * i, 38, .1, 34 + 4 * i) for i in range(16)]; o.n('timp', 29.4, m('C2') + 12, 2, 84)
    # 33.5 stop · 35.2 the light goes out · 35.6 a lamp
    o.n('timp', 33.5, m('C2') + 12, 2, 84); o.sfx(33.5, 'tick', 1.1); o.sfx(35.0, 'rev', .5); [o.sfx(b, 'tick', g) for b, g in ((35.6, 1.), (35.8, .7), (36.02, .5))]
    # 36 her office: upright bass, brushes, vibraphone and a trumpet with a mute
    up = lambda b, p, d=.95, v=70: o.n('upright', b, m(p), d, v); br = lambda b0, b1, v=44: [(o.n('kit.40', k, 40 if k % 2 == 0 else 38, .9, v + (6 if k % 2 else -4)), o.n('kit.40', k, 51, .4, v - 6), k % 2 and o.n('kit.40', k + W, 51, .3, v - 14)) for k in range(int(b0), int(b1))]
    [up(36 + i, p, v=72) for i, p in enumerate(('C2', 'G2', 'Eb2', 'D2'))]; br(36, 40, 42); o.n('vibes', 36, ms('Eb4 Bb4 D5'), 3.6, 56); [o.n('mute', b, m(p), d, 78) for b, p, d in ((37, 'G4', .6), (37 + W, 'C5', .5), (38.4, 'Eb5', .5), (39, 'D5', 1.1))]
    [o.sfx(43.15 + .17 * i, 'tick', .9) for i in range(5)]
    # 44.4 nine o'clock
    LN = [('C2', 'C'), ('Eb2', ''), ('F2', ''), ('G2', ''), ('Ab2', 'A'), ('G2', ''), ('F2', ''), ('Eb2', ''), ('D2', 'D'), ('F2', ''), ('Ab2', ''), ('G2', ''), ('C2', 'C'), ('D2', ''), ('Eb2', ''), ('E2', '')]; VO = dict(C='Eb4 G4 Bb4 D5', A='C4 Eb4 G4 Bb4', D='F4 Ab4 C5 E5')
    o.sfx(44.4, 'pulse', 1.); o.n('piano', 44.4, ms('C2 G2'), 4, 70); [up(44 + (i or .4), p, v=70 if i < 8 else 62) for i, (p, _) in enumerate(LN[:8])]; [o.n('vibes', 44.4 + 4 * i, ms(VO[c]), 3.4, 48) for i, c in enumerate('CA')]; br(45, 52, 38); [o.n('mute', b, m(p), d, 66) for b, p, d in ((45 + W, 'G4', .5), (46.2, 'C5', .9))]; o.voice(47.4, "Here's what I found. The details are on the screen.", cut=(0, 1.30))
    o.sfx(49, 'wallet', .9); o.n('glock', 49, m('G6'), 1.4, 60); o.n('piano', 50.7, ms('Ab4 C5 G5'), 1.6, 54); o.sfx(50.7, 'swoosh', .6); [o.n('mute', b, m(p), d, 74) for b, p, d in ((51, 'Eb5', .5), (51.5, 'G5', .8))]
    # 52.6 it tells nobody: almost nothing · 56.7 remember it
    up(52.6, 'D2', 1.6, 74); up(54.6, 'Ab2', .9, 58); up(55.6, 'G2', .9, 60); o.n('vibes', 52.6, ms('F4 C5 E5'), 3.2, 42); [o.n('kit.40', 52.6 + i, 51, .3, 30) for i in range(4)]; o.n('mute', 54, m('G4'), 1.8, 54)
    up(56.7, 'C2', .9, 80); up(57.7, 'D2', .9, 74); up(58.7, 'Eb2', .9, 76); up(59.6, 'G2', .8, 80); br(57, 60, 44); o.n('piano', 56.7, ms('Eb3 G3 Bb3 D4 G4'), 2, 62); [o.n('mute', b, m(p), d, 84) for b, p, d in ((56.9, 'G4', .45), (57.4, 'C5', .45), (57.9, 'Eb5', .45), (58.4, 'G5', 1.4))]; o.sfx(59.8, 'rev', .5)
    # 60.6 it is played again, over a clock: one wallet, the signal, the crowd
    [o.sfx(61 + .5 * i, 'tick', .45) for i in range(14)]; o.n('slow', 60.7, ms('C3 G3 Eb4'), 3.6, 74); o.sfx(61.5, 'wallet', 1.); o.n('glock', 61.5, m('C6'), 1.2, 60); o.n('bass', 61, m('C2') + 12, 1.6, 84); pump(63.1, 'Ab', 1, 70); hit(61, 90); [o.n('kit.8', 61 + .5 * i, 42, .1, 34 + (8 if i % 2 == 0 else 0)) for i in range(7)]
    for i in range(3): o.sfx(63.2 + .5 * i, 'pulse', .8); o.n('vibes', 63.2 + .5 * i, m(('G5', 'C6', 'Eb6')[i]), .5, 70)
    riff(64.4, 'Fm', 84, 3.6); ch(64.4, 'Fm', 52); beat(64.4, 3.6, 96, 84, 48); hit(64.4, 100, 70); [o.sfx(64.9 + 2.7 * i / 13, 'token', .5) for i in range(14)]; [o.n('marimba', 64.9 + 2.7 * i / 13, p, .2, 56 + i) for i, p in enumerate(ms('F4 Ab4 C5 Ab4 C5 Eb5 C5 Eb5 F5 Eb5 F5 Ab5 F5 Ab5'))]; o.n('trem', 66.4, ms('B3 D4 Ab4'), 1.9, 56); o.sfx(66.6, 'rise', .8); [o.n('kit.8', 67.2 + .125 * i, 38, .1, 40 + 6 * i) for i in range(8)]
    # 68.3 it sells · 70.3 to whom? · 71.8 to the crowd
    hit(68.3, 116, 96); stab(68.3, 'G7', 96, .5); o.n('timp', 68.3, m('G2'), 2, 98); o.n('bass', 68.3, m('G1') + 12, 1.4, 96); o.sfx(68.3, 'pulse', 1.2); o.n('mute', 70.3, m('G4'), .4, 78); o.n('mute', 70.8, m('B4'), .7, 82); up(70.3, 'G2', .5, 74); up(70.8, 'F2', .7, 72)
    hit(71.8, 112, 84); o.n('bass', 71.8, m('C2') + 12, 1.2, 94); ch(71.8, 'Cm', 60, at=((0, 1.4),)); [o.n('piano', 72 + .19 * i, [p, p - 12], .4, 80 - 2 * i) for i, p in enumerate(ms('C6 B5 Bb5 A5 Ab5 G5 F#5 F5 E5 Eb5 D5 Db5 C5 B4 Bb4 A4'))]; o.n('slow', 72, ms('C3 Eb3 G3'), 3.2, 56); o.n('cello', 72.4, m('C2') + 12, 2.8, 60)
    for b, c in ((75.4, 'Ab'), (76.4, 'G7')): stab(b, c, 88, .45); hit(b, 106); o.n('bass', b, m(H[c][0]) + 12, .8, 90); o.n('timp', b, m(H[c][0]) + 12, 1, 80)
    # 78 the white page: a piano alone, in major · 81.4 the price
    tune(78.1, 'piano', 92, [('G4', 0, .25), ('C5', .25, .3), ('E5', .5, .7), ('G5', 1.2, 1.9)]); o.n('piano', 78.1, ms('C3 G3 E4'), 3.2, 76); o.n('slow', 78.1, ms('C3 G3 C4 E4'), 3.2, 74); o.n('harp', 79.3, ms('C5 E5 G5 C6'), 2, 60); o.n('glock', 79.3, m('G6'), 1.6, 66); hit(81.4, 108); o.n('piano', 81.4, ms('Ab2 Eb3 C4 G4'), 3.3, 90); o.n('bass', 81.4, m('Ab1') + 12, 2.4, 92); o.n('slow', 81.4, ms('Ab3 C4 Eb4 G4'), 3.5, 78); o.sfx(81.7, 'token', .9); o.n('kit.8', 84.5, 38, .1, 50); fill(84, 60)
    # 85 the question: the groove of NEXORA, and the call with a new end
    NEW = [('G4', 0, .5), ('Bb4', .5, .5), ('Eb5', 1, .5), ('G5', 1.5, 1.), ('F5', 2.5, .5), ('Eb5', 3, 1.)]; TWO = [('C5', 0, .5), ('Eb5', .5, .5), ('G5', 1, .5), ('Bb5', 1.5, 1.), ('G5', 2.5, .5), ('F5', 3, 1.)]
    for i, (c, n) in enumerate((('Eb', 4), ('Cm', 4), ('Ab', 4), ('Bb', 4), ('Cm', 2))): b = 85 + 4 * i; riff(b, c, 88, n); ch(b, c, 56, at=((0, .5), (1.5, .4)) if n == 2 else ((0, .5), (1.5, .4), (2.5, .9))); o.n('str', b, [p + 12 for p in ms(H[c][1])], n - .2, 46)
    beat(85, 18, 98, 88, 48, ride=30); hit(85, 106, 88); o.sfx(85, 'swell', .5); tune(85, 'vibes flute', 82, NEW); tune(89, 'vibes flute', 82, TWO); o.sfx(88.6, 'swoosh', .9); o.sfx(92, 'chime', .7); tune(93, 'vibes', 72, NEW[:3]); pat(85, 'Eb', 4, v=38); pat(89, 'Cm', 4, v=38)
    # 95 a hundred and eighty, counted · 99.4 the four that are left · 100.1 her last words, while she is not on the picture
    [o.n('marimba', 95.1 + .08 * i, p, .15, 50) for i, p in enumerate([x for x in ms('Eb5 F5 G5 Bb5 C6') for _ in range(4)])]; [o.sfx(97.2 + .19 * i, 'tick', .42) for i in range(11)]; [o.n('glock', 99.3 + .25 * i, m(p), 1.2, 60) for i, p in enumerate(('Eb6', 'G6', 'Bb6', 'Eb7'))]; o.sfx(99.4, 'wallet', .8); o.voice(100.1, 'Happy hunting, detective.')
    # 103 the end
    for i, c in enumerate(('Eb', 'Ab')): b = 103 + 4 * i; riff(b, c, 90); ch(b, c, 60); o.n('str', b, [p + 12 for p in ms(H[c][1])], 3.9, 58)
    beat(103, 8, 102, 92, 50, ride=36); hit(103, 112, 100); o.sfx(103, 'swell', .7); tune(103, 'vibes flute', 90, NEW); tune(103, 'mute', 74, NEW); tune(107, 'vibes flute', 84, TWO[:4]); stab(103, 'Eb', 88, .4); stab(110.5, 'Bb', 82, .25)
    hit(111, 108, 96); o.n('bass', 111, m('Eb2'), 3, 90); ch(111, 'Eb', 58, at=((0, 2.9),)); o.n('str', 111, ms('Eb4 G4 Bb4'), 2.9, 54); o.n('vibes', 111, ms('G5 Bb5 Eb6'), 2.8, 66); [o.n('harp', 111.1 + .1 * i, p, 2, 50) for i, p in enumerate(ms('Eb3 Bb3 Eb4 G4 Bb4 C5 F5 Bb5 Eb6'))]
    def back(z):                                                                    # what was heard from 9.1 to 33.2, backwards, in the three beats of the picture; the speed follows the eye (slow, fast, slow)
        a, e = int(40.2 * .5 * SR), int(43.2 * .5 * SR); n = e - a; u = np.arange(n) / n; t = (33.2 + (9.1 - 33.2) * u * u * (3 - 2 * u)) * .5 * SR; w = np.stack([np.interp(t, np.arange(len(z)), z[:, c]) for c in (0, 1)], 1); w = filt(w, 'high', 180); g = np.minimum(1, np.minimum(np.arange(n), np.arange(n)[::-1]) / (.03 * SR)); z[a:e] = z[a:e] * .4 + w * g[:, None] * .8
        s, r = int(33.52 * .5 * SR), int(.09 * SR); q = int(35.5 * .5 * SR); z[s:s + r] *= np.linspace(1, .22, r)[:, None]; z[s + r:q] *= .22; return z     # the picture stops: the sound is cut there too
    o.post = back; o.mix({**LV, 'upright': (.080, 0, .12), 'mute': (.050, -.15, .45, 6000), 'kit.40': (.030, .1, .3)}, room=1.2, wet=.22, fade=1.8)


if __name__ == '__main__':
    for a in sys.argv[1:]: globals()[a]()

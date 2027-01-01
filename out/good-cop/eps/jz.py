"""The jazz of the bad cop and of the black cards, for every episode: 240 to the minute (four beats a second), cut dead with the picture. Real instruments, all free recordings (CC0), played by ../../the-house/band.py in the room of ../../the-house/stage.py; the way of writing is the one of ../jazz.py. An episode's jazz.py begins with  from jz import *  and ends with  done(FOLDER, seconds)."""
import os, sys, numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../../the-house'); import band; from band import Part, K, V, C, SR; import stage
band.SRC['honk'] = (C + 'Aerophones/Reed Aerophones/Tenor Saxophone/Staccato', r'_([A-G]#?)(\d)_vl(\d)'); band.SRC['saxv'] = (C + 'Aerophones/Reed Aerophones/Tenor Saxophone/Vibrato', r'_([A-G]#?)(\d)()_var'); band.IX = band.index()
D = 46.; q = .25; sw = q * 2 / 3; DR = K + 'karoryfer.swirly-drums/Samples/'; P = {}; part = lambda n: P.setdefault(n, Part(n, D)); band.rnd.seed(11); T2, T1 = '2/3', '1/3'
def N(s): return {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}[s[0]] + (s[1] == '#') - (s[1] == 'b') + 12 * (int(s[-1]) + 1)
def drum(t, p, v, g=.8, **o): part('drums').hit(t, DR + p, v, g, **o)
KICK, SN, TM, TF, CR, RD, HF, ED, SP = 'marching_kick/marching_kick_vl*_beater.wav', 'snare_main/snare_hit_vl*_top.wav', 'tom_mhi/tom_mhi_vl*.wav', 'tom_floor/tom_floor_vl*.wav', 'crash/crash_vl*.wav', 'ride/ride_vl*.wav', 'hat_foot/hh_foot_vl*.wav', 'snare_edge/snare_edge_vl*_top.wav', 'splash/splash_vl*.wav'
def kit(t, n, v=1., crash=True, fill=False):
    if crash: drum(t, CR, .5 * v, .5, d=.8, rel=.4); drum(t, KICK, .6 * v, .9)
    for i in range(n):
        a = t + i * q; drum(a, RD, (.42 if i % 2 else .34) * v, .62, d=.8, rel=.3)
        if i % 2: drum(a + sw, RD, .24 * v, .45, d=.5, rel=.2); drum(a, HF, .5 * v, .7); drum(a, SN, .20 * v, .5)
        elif i and v > .7: drum(a + sw, SN, .32 * v, .6)
    if fill: [drum(t + (n - 1) * q + j * q / 3, p, .5 + .12 * j) for j, p in enumerate((SN, TM, TF))]
def walk(t, L, v=.62): b = part('bass'); [b.note(t + i * q, N(n), q * .96, v * (1.08 if i % 2 == 0 else .95), rel=.05) for i, n in enumerate(L.split()) if n != '-']
def lick(who, t, L, v=.8, **o):
    a = t; p = part(who)
    for x in L.split():
        n, d = x.split('/', 1); hard, short = '!' in d, '*' in d; d = eval(d.strip('!*')) * q
        if n != '-': p.note(a, N(n), d * (.45 if short else .97), min(1, v * (1.15 if hard else 1)), rel=.05, at=.006, **o)
        a += d
def hit(t, notes, v=.9, d=.14, fall=0): [part(w).note(t, N(n), d, v, rel=.07, fall=fall) for w, n in notes]
def keys(t, L, d=.10, v=.55): part('piano').chord(t, [N(x) for x in L.split()], d, v)
def stop(t, n='D2', v=.8): drum(t, KICK, .7 * v); drum(t, ED, .6 * v, .7); part('bass').note(t, N(n), .12, .8 * v, rel=.05)                     # everybody stops
def good_night(t):
    """the four notes under the last card"""
    hit(t, (('stab', 'D5'), ('sax', 'F4'), ('bonest', 'A3')), .95, .10); hit(t + sw, (('stab', 'C#5'), ('sax', 'E4'), ('bonest', 'G3')), .8, .08); hit(t + .25, (('stab', 'C5'), ('sax', 'Eb4'), ('bonest', 'F#3')), .85, .08); part('bass').note(t, N('D2'), .16, .8); part('bass').note(t + .25, N('Ab2'), .16, .7); drum(t, KICK, .6); drum(t + .25, SN, .6)
def last(t): hit(t, (('open', 'A5'), ('stab', 'E5'), ('sax', 'B4'), ('bonest', 'F3'), ('bonest', 'D3')), 1., .24); part('bass').note(t, N('D2'), .6, .9); keys(t, 'F3 C4 E4 A4', .5, .9); drum(t, KICK, .8); drum(t, CR, .8, .8, d=.7, rel=.3)
LV = dict(bass=-17.5, drums=-20., piano=-24., stab=-19.5, open=-20.5, sax=-20.5, saxv=-17.5, honk=-18.5, bonest=-22.); WHO = dict(saxv='sax', honk='sax', stab='trumpet', open='trumpet')
def done(folder, dur):
    dry = np.zeros((int(D * SR), 2)); far = dry * 0
    for n, p in P.items(): x = p.y.astype(np.float64); e = np.sqrt(np.convolve(x.mean(1) ** 2, np.ones(2400) / 2400, 'same')); on = x[e > e.max() * .12]; x *= 10 ** (LV[n] / 20) / np.sqrt((on ** 2).mean()); a, b, f = stage.place(x, WHO.get(n, n)); dry += a + .6 * b; far += f
    y = dry + .42 * stage.tail(far, (.9, .7, .4), seed=5); y = np.tanh(y * 1.9) / 1.9; sf.write(folder + '/jazz.wav', y[:int((dur + .5) * SR)], SR, subtype='FLOAT'); print('jazz', round(float(np.abs(y).max()), 2))

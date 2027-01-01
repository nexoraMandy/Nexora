"""The jazz of the bad cop and of the black cards: 240 to the minute (four beats a second), cut dead with the picture. Real instruments, all free recordings (CC0), played by ../the-house/band.py in the room of ../the-house/stage.py; the way of writing is the one of ../mandy-bumper/jazz.py (branch claude/brave-wozniak-lb3za0). Original, in D minor.
    NXV_BAND=… python3 jazz.py FOLDER → FOLDER/jazz.wav (36 s, silent wherever there is no jazz)"""
import os, sys, numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../the-house'); import band; from band import Part, K, V, C, SR; import stage
band.SRC['honk'] = (C + 'Aerophones/Reed Aerophones/Tenor Saxophone/Staccato', r'_([A-G]#?)(\d)_vl(\d)'); band.SRC['saxv'] = (C + 'Aerophones/Reed Aerophones/Tenor Saxophone/Vibrato', r'_([A-G]#?)(\d)()_var'); band.IX = band.index()
D = 37.; q = .25; sw = q * 2 / 3; DR = K + 'karoryfer.swirly-drums/Samples/'; P = {}; part = lambda n: P.setdefault(n, Part(n, D)); band.rnd.seed(11)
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


def walk(t, L, v=.62): b = part('bass'); [b.note(t + i * q, N(n), q * .96, v * (1.08 if i % 2 == 0 else .95), rel=.05) for i, n in enumerate(L.split())]
def lick(who, t, L, v=.8, **o):
    a = t; p = part(who)
    for x in L.split():
        n, d = x.split('/', 1); hard, short = '!' in d, '*' in d; d = eval(d.strip('!*')) * q
        if n != '-': p.note(a, N(n), d * (.45 if short else .97), min(1, v * (1.15 if hard else 1)), rel=.05, at=.006, **o)
        a += d
def hit(t, notes, v=.9, d=.14, fall=0): [part(w).note(t, N(n), d, v, rel=.07, fall=fall) for w, n in notes]
def keys(t, L, d=.10, v=.55): part('piano').chord(t, [N(x) for x in L.split()], d, v)
T2, T1 = '2/3', '1/3'
# 2 · bad cop: two punches, and the bass walks round the chair
kit(2., 6); walk(2., 'D2 F2 A2 C3 B2 G#2'); hit(2., (('stab', 'D5'), ('stab', 'A5'), ('bonest', 'D3'), ('sax', 'F4')), 1., .12); hit(2. + q + sw, (('stab', 'G#5'), ('bonest', 'B2'), ('sax', 'F4')), .9, .09); keys(2., 'F3 A3 B3 E4', .12, .8); keys(3.25, 'F3 A3 C#4 E4', .09, .4)
# 5 · the question. At seven everybody stops, and listens to the squeak
kit(5., 8); walk(5., 'D2 C2 Bb1 A1 D2 E2 F2 A2'); hit(5., (('stab', 'C#5'), ('stab', 'G5'), ('bonest', 'Bb3'), ('sax', 'E4')), 1., .10); hit(5. + q + sw, (('open', 'Bb5'), ('sax', 'C#5'), ('bonest', 'G3')), .9, .30, fall=5); keys(5., 'G3 C#4 F4 Bb4', .10, .8); drum(7., KICK, .7); drum(7., ED, .6, .7); part('bass').note(7., N('D2'), .12, .8, rel=.05)
# 7.5 · the card: he says he was swimming. Something that goes up and down like a wave
kit(7.5, 6, 1.05, fill=True); walk(7.5, 'D2 E2 F2 F#2 G2 A2'); R = f'D5/{T2} F5/{T1} A5/{T2}! F5/{T1} G5/{T2} Bb5/{T1}! A5/{T2} F5/{T1} E5/{T2} C#5/{T1} D5/1*!'; lick('stab', 7.5, R, .9); lick('sax', 7.5, R.replace('5/', '4/'), .85); keys(7.5, 'F3 A3 C4 E4', .12, .8); keys(8.25 + sw, 'F3 Bb3 D4 G4', .10, .6)
# 9 · doesn't add up
kit(9., 6, .9); walk(9., 'A1 C#2 E2 G2 Bb2 A2'); hit(9., (('bonest', 'A2'), ('bonest', 'G3'), ('stab', 'C#5'), ('sax', 'E4')), .95, .10); keys(9., 'G3 C#4 E4 Bb4', .10, .7); drum(10.5, KICK, .6); part('bass').note(10.5, N('D2'), .5, .7); drum(10.5, RD, .4, .6, d=1., rel=.3)
# 13.5 · hour three: tired; and then the lawyer, on his toes
walk(13.5, 'D2 A1 D2 A1', .7); [drum(13.5 + i * q, RD, .34, .6, d=.6, rel=.2) for i in range(4)]; drum(13.5, KICK, .5); part('saxv').line([(13.5, N('A4'), .30, 0), (13.80, N('G#4'), .22, .4), (14.02, N('F4'), .40, .8)], .9, vib=45, vr=6, scoop=1.2, fall=3., breath=0, rel=.08); drum(14.25 + sw, SN, .4, .6)
kit(14.5, 4, 1., fill=True); walk(14.5, 'G2 Bb2 B2 A2'); R = f'D4/{T2} D5/{T1}* G4/{T2} G5/{T1}* A4/{T2} A5/{T1}* C#5/{T2} E5/{T1}*'; lick('stab', 14.5, R, .9); lick('honk', 14.5, 'D3/1* G3/1* A3/1* A2/1*', .8); keys(14.5, 'F3 Bb3 D4 G4', .10, .7)
# 15.5 · the two of them. Every look has its note; the last one is for you
kit(15.5, 8, .85); walk(15.5, 'D2 F2 G2 G#2 A2 G2 F2 E2'); hit(15.5, (('stab', 'F5'), ('bonest', 'D3'), ('sax', 'A4')), .95, .10); part('honk').note(16.08, N('D3'), .10, .8); part('honk').note(16.52, N('A3'), .09, .7); hit(17.5, (('stab', 'G#4'), ('stab', 'D5'), ('bonest', 'B3'), ('bonest', 'F3'), ('honk', 'D3')), 1., .10); drum(17.5, ED, .8, .8); drum(17.5, KICK, .6); part('bass').note(17.5, N('D2'), .40, .8)
# 20.5 to 24.5 · he flies: a chase. The room cuts in between 21 and 22
for t in (20.5, 22., 23.): kit(t, 4 if t > 21 else 2, 1.1)
walk(20.5, 'D2 F2'); lick('sax', 20.5, f'A4/{T1} Bb4/{T1} B4/{T1} C5/{T1} C#5/{T1} D5/{T1}', .95); walk(22., 'D2 F2 A2 B2 C3 B2 A2 G#2'); R = f'A4/{T2} D5/{T1} F5/{T2} G#5/{T1}! A5/{T2} F5/{T1} D5/{T2} F5/{T1}'; lick('stab', 22., R, .95); lick('sax', 22., R.replace('5/', '4/').replace('A4/' + T2 + ' D4', 'A3/' + T2 + ' D4'), .9); R = f'Bb4/{T2} D5/{T1} G5/{T2} Bb5/{T1}! A5/{T2} G5/{T1} E5/{T2} C#5/{T1}'; lick('stab', 23., R, .95); lick('sax', 23., R.replace('5/', '4/').replace('Bb4/' + T2, 'Bb3/' + T2, 1), .9)
[drum(24. + i * .0417, SN, .18 + .5 * (i / 12) ** 1.4, .6) for i in range(12)]; part('bass').note(24., N('A2'), .5, .5); drum(24.5, CR, .9, .7, d=.16, rel=.05); drum(24.5, KICK, .9, 1.); drum(24.5, TF, .9, .9); hit(24.5, (('bonest', 'D2'), ('bonest', 'G#2'), ('honk', 'D3')), 1., .20, fall=4)
# 26.5 · the two worlds in one picture: bass, brush and a little piano
kit(26.5, 13, .55, crash=False); walk(26.5, 'D2 F2 A2 B2 C3 A2 F2 E2 D2 A1 C2 C#2 D2', .5); [keys(t, L, .09, .34) for t, L in ((26.75 + sw, 'F3 A3 C4 E4'), (27.75 + sw, 'F3 Bb3 D4 G4'), (28.75, 'E3 G3 C#4 F4'), (29.25 + sw, 'F3 A3 C4 E4'))]
part('bass').note(31., N('A1'), .44, .55)                                         # she looks at you
# 34 · good night
hit(34., (('stab', 'D5'), ('sax', 'F4'), ('bonest', 'A3')), .95, .10); hit(34. + sw, (('stab', 'C#5'), ('sax', 'E4'), ('bonest', 'G3')), .8, .08); hit(34.25, (('stab', 'C5'), ('sax', 'Eb4'), ('bonest', 'F#3')), .85, .08); hit(34.5, (('open', 'A5'), ('stab', 'E5'), ('sax', 'B4'), ('bonest', 'F3'), ('bonest', 'D3')), 1., .24)
part('bass').note(34., N('D2'), .16, .8); part('bass').note(34.25, N('Ab2'), .16, .7); part('bass').note(34.5, N('D2'), .6, .9); keys(34.5, 'F3 C4 E4 A4', .5, .9); drum(34., KICK, .6); drum(34.25, SN, .6); drum(34.5, KICK, .8); drum(34.5, CR, .8, .8, d=.7, rel=.3)

LV = dict(bass=-17.5, drums=-20., piano=-24., stab=-19.5, open=-20.5, sax=-20.5, saxv=-17.5, honk=-18.5, bonest=-22.); WHO = dict(saxv='sax', honk='sax', stab='trumpet', open='trumpet')
dry = np.zeros((int(D * SR), 2)); far = dry * 0
for n, p in P.items(): x = p.y.astype(np.float64); e = np.sqrt(np.convolve(x.mean(1) ** 2, np.ones(2400) / 2400, 'same')); on = x[e > e.max() * .12]; x *= 10 ** (LV[n] / 20) / np.sqrt((on ** 2).mean()); a, b, f = stage.place(x, WHO.get(n, n)); dry += a + .6 * b; far += f; print(n, 'peak %.2f' % np.abs(x).max())
y = dry + .42 * stage.tail(far, (.9, .7, .4), seed=5); y = np.tanh(y * 1.9) / 1.9; sf.write(sys.argv[1] + '/jazz.wav', y[:36 * SR], SR, subtype='FLOAT'); print('jazz', round(float(np.abs(y).max()), 2))

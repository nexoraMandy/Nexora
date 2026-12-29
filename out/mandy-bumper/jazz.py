"""The jazz of the cuts: very fast (240 to the minute: four beats a second), one second at a time, cut dead with the picture. Real instruments, all free recordings (CC0): bass and drums by Karoryfer, trumpet and trombone from VSCO 2 CE, tenor sax and piano from VCSL,
played by band.py in the club of stage.py (both in out/mandy-kit of the branch claude/stoic-ramanujan-l9nbma; NXV_KIT = where they are, NXV_BAND = where the instruments are).
    python jazz.py FOLDER       → FOLDER/jazz.wav  (20 s, silent wherever there is no jazz) and FOLDER/far.wav (what she hears in her room, before she knows what it is)
Original, written here. D minor. Every sting is another one: a riff, a chord that falls, a whole little tune for the card, two beats, and a saxophone alone."""
import os, sys, numpy as np, soundfile as sf
sys.path.insert(0, os.environ['NXV_KIT']); import band; from band import Part, K, V, C, SR; import stage
band.SRC['honk'] = (C + 'Aerophones/Reed Aerophones/Tenor Saxophone/Staccato', r'_([A-G]#?)(\d)_vl(\d)'); band.SRC['saxv'] = (C + 'Aerophones/Reed Aerophones/Tenor Saxophone/Vibrato', r'_([A-G]#?)(\d)()_var'); band.IX = band.index()
D = 21.; q = .25; sw = q * 2 / 3; DR = K + 'karoryfer.swirly-drums/Samples/'; P = {}; part = lambda n: P.setdefault(n, Part(n, D)); band.rnd.seed(7)
def N(s): return {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}[s[0]] + (s[1] == '#') - (s[1] == 'b') + 12 * (int(s[-1]) + 1)


def kit(t, n, fill=False, v=1.):
    """the drummer: ride and hat, n beats from t; the last one is a push if fill"""
    d = part('drums'); d.hit(t, DR + 'crash/crash_vl*.wav', .55 * v, .55, d=.9, rel=.5); d.hit(t, DR + 'marching_kick/marching_kick_vl*_beater.wav', .6 * v, .9)
    for i in range(n):
        a = t + i * q; d.hit(a, DR + 'ride/ride_vl*.wav', (.42 if i % 2 else .34) * v, .62, d=.8, rel=.3)
        if i % 2: d.hit(a + sw, DR + 'ride/ride_vl*.wav', .24 * v, .45, d=.5, rel=.2); d.hit(a, DR + 'hat_foot/hh_foot_vl*.wav', .5, .7); d.hit(a, DR + 'snare_main/snare_hit_vl*_top.wav', .22 * v, .5)
        elif i: d.hit(a + sw, DR + 'snare_main/snare_hit_vl*_top.wav', .34 * v, .6)
    if fill: [d.hit(t + (n - 1) * q + j * q / 3, DR + p, .5 + .12 * j, .8) for j, p in enumerate(('snare_main/snare_hit_vl*_top.wav', 'tom_mhi/tom_mhi_vl*.wav', 'tom_floor/tom_floor_vl*.wav'))]


def walk(t, L, v=.62): b = part('bass'); [b.note(t + i * q, N(n), q * .96, v * (1.08 if i % 2 == 0 else .95), rel=.05) for i, n in enumerate(L.split())]


def lick(who, t, L, v=.8, **o):
    """note/beats …, swung by hand; ! leaned on, * short"""
    a = t; p = part(who)
    for x in L.split():
        n, d = x.split('/', 1); hard, short = '!' in d, '*' in d; d = eval(d.strip('!*')) * q
        if n != '-': p.note(a, N(n), d * (.45 if short else .97), min(1, v * (1.15 if hard else 1)), rel=.05, at=.006, **o)
        a += d


def hit(t, notes, v=.9, d=.16, fall=0): [part(w).note(t, N(n), d, v, rel=.07, fall=fall) for w, n in notes]


T2, T1 = '2/3', '1/3'
# 1 · 1.5: Back already?      the riff, both horns, and the bass runs off
kit(1.5, 6); walk(1.5, 'D2 F2 A2 C3 B2 G#2'); R = f'D5/{T2} F5/{T1} G#5/{T2}! A5/{T1} F5/{T2} D5/{T1} C5/1*!'
lick('stab', 1.5, R, .9); lick('sax', 1.5, R.replace('5', '4').replace('G#4', 'G#4'), .85); part('piano').chord(1.5, [N(x) for x in ('F3', 'A3', 'B3', 'E4')], .12, .8); part('piano').chord(2.5 + sw, [N(x) for x in ('F3', 'A3', 'C#4', 'E4')], .10, .5)
# 2 · 5.5: Nineteen seconds.      a chord that slips on a banana skin
kit(5.5, 6); walk(5.5, 'A1 C#2 E2 G2 F2 E2'); hit(5.5, (('stab', 'C#5'), ('stab', 'G5'), ('bonest', 'Bb3'), ('sax', 'E4'), ('bonest', 'F3')), 1., .10); hit(5.5 + q + sw, (('open', 'Bb5'), ('sax', 'C#5'), ('bonest', 'G3')), .95, .32, fall=5); part('piano').chord(5.5, [N(x) for x in ('G3', 'C#4', 'F4', 'Bb4')], .10, .9)
[part('piano').note(6.5 + i * q / 3, N(n), .08, .5) for i, n in enumerate(('A5', 'G#5', 'F5', 'D5', 'C#5', 'A4'))]
# 3 · 9.0 to 11.5: the card      a whole tune in ten beats: four, stop, four, and the end
kit(9., 4); walk(9., 'D2 E2 F2 F#2'); R = f'A4/{T2} D5/{T1} F5/{T2} A5/{T1}! G5/{T2} E5/{T1} F5/1*'
lick('stab', 9., R, .85); lick('sax', 9., R.replace('5', '3').replace('4', '3').replace('A3/' + T2, 'A3/' + T2, 1), .75)
kit(10., 4, True, 1.05); walk(10., 'G2 Bb2 B2 A2'); R = f'Bb4/{T2} D5/{T1} G5/{T2} Bb5/{T1}! A5/{T2} F5/{T1} E5/{T2} C#5/{T1}'
lick('stab', 10., R, .9); lick('honk', 10., 'G3/1* D4/1* A3/1* E3/1*', .8); part('piano').chord(10., [N(x) for x in ('F3', 'Bb3', 'D4', 'G4')], .10, .8)
hit(11., (('open', 'D5'), ('stab', 'A5'), ('sax', 'F4'), ('bonest', 'D3'), ('bonest', 'B3')), 1., .14); part('bass').note(11., N('D2'), .3, .8); part('drums').hit(11., DR + 'crash/crash_vl*.wav', .8, .7, d=.22, rel=.06); part('drums').hit(11., DR + 'marching_kick/marching_kick_vl*_beater.wav', .8, 1.)
part('honk').note(11.25, N('D3'), .10, .7)
# 4 · 14.0: No.      two beats of bass and ride; and the horns agree with her
part('drums').hit(14., DR + 'marching_kick/marching_kick_vl*_beater.wav', .6, .9); walk(14., 'D2 A2 G#2 G2', .7); [part('drums').hit(14. + i * q, DR + 'ride/ride_vl*.wav', .36, .6, d=.6, rel=.2) for i in range(3)]; hit(14.75, (('stab', 'G#4'), ('stab', 'D5'), ('bonest', 'B3'), ('bonest', 'F3'), ('honk', 'D3')), 1., .10); part('drums').hit(14.75, DR + 'snare_edge/snare_edge_vl*_top.wav', .8, .8)
# 5 · 15.78 and 16.09: it plays only in the pictures that are gold (mix.py opens and shuts it)
kit(15.5, 4); walk(15.5, 'D2 F2 A2 Bb2'); R = f'D5/{T2} E5/{T1} F5/{T2}! D5/{T1} G#5/{T2}! A5/{T1} F5/{T2} D5/{T1}'; lick('stab', 15.5, R, .9); lick('sax', 15.5, R.replace('5/', '4/'), .8)
# 6 · 16.5: the saxophone, alone, very pleased with itself
s = part('saxv'); s.line([(16.5, N('A3'), .15, 0), (16.64, N('D4'), .13, 0), (16.76, N('F4'), .26, 1)], .85, vib=0, breath=1.); s.line([(17.0, N('E4'), .13, 0), (17.12, N('G4'), .13, 0), (17.24, N('Bb4'), .25, 1)], .9, vib=0, breath=0); s.line([(17.5, N('A4'), .52, 1.2)], 1., vib=55, vr=6.4, scoop=2.4, fall=3., breath=0, rel=.10)
for t, b in ((16.5, 'D2'), (17., 'C2'), (17.5, 'B1')): part('bass').note(t, N(b), .46, .8, rel=.06); part('drums').hit(t, DR + 'marching_kick/marching_kick_vl*_beater.wav', .5, .8); part('drums').hit(t, DR + 'splash/splash_vl*.wav', .4, .4, d=.4, rel=.2)
[part('drums').hit(16.5 + i * q, DR + 'hat_foot/hh_foot_vl*.wav', .5, .7) for i in (1, 3, 5)]
# 7 · 18.6: it answers her look
part('honk').note(18.56, N('D3'), .11, .9); part('honk').note(18.70, N('G#3'), .13, 1.)
# 8 · 19.0: good night.  shave and a haircut, for people in a hurry
hit(19., (('stab', 'D5'), ('sax', 'F4'), ('bonest', 'A3')), .95, .10); hit(19. + sw, (('stab', 'C#5'), ('sax', 'E4'), ('bonest', 'G3')), .8, .08); hit(19.25, (('stab', 'C5'), ('sax', 'Eb4'), ('bonest', 'F#3')), .85, .08); hit(19.5, (('open', 'A5'), ('stab', 'E5'), ('sax', 'B4'), ('bonest', 'F3'), ('bonest', 'D3')), 1., .22)
part('bass').note(19., N('D2'), .16, .8); part('bass').note(19.25, N('Ab2'), .16, .7); part('bass').note(19.5, N('D2'), .40, .9); part('piano').chord(19.5, [N(x) for x in ('F3', 'C4', 'E4', 'A4')], .3, .9)
for t, p, v in ((19., 'marching_kick/marching_kick_vl*_beater.wav', .6), (19.25, 'snare_main/snare_hit_vl*_top.wav', .6), (19.5, 'marching_kick/marching_kick_vl*_beater.wav', .8), (19.5, 'crash/crash_vl*.wav', .8)): part('drums').hit(t, DR + p, v, .8, **(dict(d=.4, rel=.12) if 'crash' in p else {}))

LV = dict(bass=-17.5, drums=-20., piano=-24., stab=-19.5, open=-20.5, sax=-20.5, saxv=-16.5, honk=-18., bonest=-22.); WHO = dict(saxv='sax', honk='sax', stab='trumpet', open='trumpet')
dry = np.zeros((int(D * SR), 2)); far = dry * 0
for n, p in P.items():
    x = p.y.astype(np.float64); e = np.sqrt(np.convolve(x.mean(1) ** 2, np.ones(2400) / 2400, 'same')); on = x[e > e.max() * .12]; x *= 10 ** (LV[n] / 20) / np.sqrt((on ** 2).mean()); a, b, f = stage.place(x, WHO.get(n, n)); dry += a + .6 * b; far += f; print(n, 'peak %.2f' % np.abs(x).max())
y = dry + .42 * stage.tail(far, (.9, .7, .4), seed=5); y = np.tanh(y * 1.9) / 1.9; print('all %.1f dB peak %.2f' % (20 * np.log10(np.sqrt((y[int(1.5 * SR):int(2.5 * SR)] ** 2).mean())), np.abs(y).max())); O = sys.argv[1]; sf.write(O + '/jazz.wav', y[:20 * SR], SR, subtype='FLOAT')
# far away, behind a wall: the first riff, for the silence before "jazz?"
P.clear(); R = f'D4/{T2} F4/{T1} G#4/{T2}! A4/{T1} F4/{T2} D4/{T1} C4/1*!'; lick('sax', 0, R, .85); walk(0, 'D2 F2 A2 C3 B2 G#2'); x = P['sax'].y / np.abs(P['sax'].y).max() * .5 + P['bass'].y / np.abs(P['bass'].y).max() * .4; sf.write(O + '/far.wav', x[:2 * SR], SR, subtype='FLOAT')

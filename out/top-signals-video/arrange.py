# The score, beat by beat (the beats of film.js; from 66 on everything waits for the 14 beats of $PRISM, which are at the end of this file). Original, D major, 120 BPM. No riser and no whoosh: what swells are the strings; the only effect is the chime of the site.
CH.clear(); CH.update({'D': (38, (62, 66, 69, 74, 78)), 'Bm': (35, (62, 66, 71, 74, 78)), 'G': (31, (62, 67, 71, 74, 79)), 'A': (33, (61, 64, 69, 73, 76)), 'Em': (40, (59, 64, 67, 71, 79)), 'F#m': (30, (61, 66, 69, 73, 78)), 'Asus': (33, (62, 64, 69, 74, 76))})
GAP = [66 * B, 14 * B]; put0, K0 = put, K
def mv(t): return t + (GAP[1] if t >= GAP[0] - 1e-6 else 0)
def put(b_, t, x, g=1., pan=0.): put0(b_, mv(t), x, g, pan)
def K(b, g=1.): put0(dr, mv(b * B), kick(), .66 * g); i = int(mv(b * B) * SR); n = int(.24 * SR); e = 1 - .62 * g * (1 - np.linspace(0, 1, n) ** .7); j = min(N, i + n); duck[i:j] = np.minimum(duck[i:j], e[:j - i])
def sfx(n, b, g): x = np.fromfile(f'{HERE}/../scan-day-video/audio/sfx/{n}.f32', '<f4').reshape(-1, 2); put(fx, b * B, x, g)
strs = []; NOTE = {k: v[1] for k, v in CH.items()}
def st(b, name, d, v=52, o=0): [strs.append((b * B + .015 * i, m + o, d * B + .35, v)) for i, m in enumerate(NOTE[name][:4])]; strs.append((b * B, CH[name][0] + 12, d * B + .35, v))
def low(b, name, d, g=.34): put(bs, b * B, bass(CH[name][0] + (12 if CH[name][0] < 33 else 0), d * B), g)
def up(b0, b1, name, n=12, g=.13):          # the notes of the line of the price: they climb with it
    ms = [m + o for o in (0, 12) for m in NOTE[name]]
    for i in range(n): b = b0 + (b1 - b0) * i / n; x = pluck(ms[min(len(ms) - 1, int(i * len(ms) / n))], .42, .7 + .5 * i / n); put(mu, b * B, x, g * (.55 + .6 * i / n), -.6 + 1.2 * i / n); put(wet, b * B, x, .08)
def bell(b, m, g=.17, p=0): x = pluck(m, .9, 1.1); put(mu, b * B, x, g, p); put(wet, b * B, x, g * .9)
NX = (69, 74, 76, 78, 81)
def motif(b, step=1., o=0, v=70, last=4): [piano.append(((b + i * step) * B, m + o, (last if i == 4 else step * 1.8) * B, min(120, v + 3 * i))) for i, m in enumerate(NX)]
def pno(b, name, d=4, v=62): r = CH[name][0]; piano.extend([(b * B, r + 12, d * B, v + 6), (b * B, r + 24 if r < 36 else r + 12, d * B, v - 4)] + [(b * B + .01 * i, m, d * B, v + i) for i, m in enumerate(NOTE[name][:4])])
# 0 · 10 · 18 the three signals: a chord like a door; the line climbs; when it arrives the band is in
for b0, tz, b1, a, c, d in ((0, 3.1, 10, 'D', 'G', 'A'), (10, 12.5, 18, 'Bm', 'G', 'D'), (18, 20.5, 26, 'G', 'Em', 'A')):
    put(fx, b0 * B, boom(41, 2.4), .62); pno(b0, a, tz - b0 + .6, 78); st(b0, a, tz - b0 + 1.2, 58); low(b0, a, 2.4, .40); bell(b0, 86, .12, .3); bell(b0 + .5, 90, .08, -.3)
    for b in np.arange(b0 + 1, tz, .5): put(dr, b * B, shaker(), .22, .3)
    for i, m in enumerate((78, 81) if b0 != 10 else (78, 83)): piano.append(((b0 + 1 + i * .5) * B, m, 1.4 * B, 66))
    ta = tz + 3; up(tz + .25, ta, c); K(tz + .25, .7); st(tz + .4, c, ta - tz, 50); low(tz + .4, c, 2.4, .34)
    for b in np.arange(np.ceil(tz + .25), ta - .1, 1.): K(b, .62); put(dr, (b + .5) * B, snap(), .20)
    K(ta, .9); put(dr, ta * B, clap(), .30); put(wet, ta * B, clap(), .28); sfx('chime', ta, .22); pno(ta, d, b1 - ta, 74); st(ta, d, b1 - ta, 60, 12); low(ta, d, 1.4, .42)
    groove(np.ceil(ta), b1, 2, [d])
# 26 three balls, three notes · 30 the map fills up, a note for every ball
pno(26, 'D', 3.4, 58); st(26, 'D', 3.6, 46)
for i, m in enumerate((74, 78, 81)): bell(26.15 + i * .28, m, .22, -.4 + .4 * i)
piano += [(28 * B, 81, 1.6 * B, 62), (28.5 * B, 78, 1.4 * B, 58)]
st(29.4, 'G', 2.3, 48); st(31.6, 'A', 2.2, 58); low(29.4, 'G', 2.2, .3); low(31.6, 'A', 2., .34)
S_ = json.load(open(HERE + '/data/site.json')); f_ = S_['fig']; Q_ = 1080 / f_[3] * .985; ds = sorted(((n['x'] - f_[0] - f_[2] / 2) ** 2 + (n['y'] - f_[1] - f_[3] / 2) ** 2) ** .5 * Q_ / 620 for n in S_['nodes'])
sc = (62, 66, 69, 71, 74, 76, 78, 81, 83, 86, 88, 90)
for i, d in enumerate(ds): b = 30.2 + d * 1.3; x = pluck(sc[int(i * 11.9 / len(ds))], .32, .8); put(mu, b * B, x, .075, .8 * (-1) ** i * (i % 5) / 4); put(wet, b * B, x, .06)
for b in (30, 31, 32): K(b, .55)
for b in np.arange(30, 33.4, .25): put(dr, b * B, shaker(), .10 + .05 * (b - 30), .3)
# 33.6 the whole site · 36 The Top Tokens
hit(33.7, .5); groove(34, 41, 3, ['D', 'G'], 0); hit(36, .55, True); pno(36, 'D', 4, 76); motif(36, .5, 0, 84, 2.5); st(33.7, 'D', 2.2, 56); st(36, 'D', 4, 60, 12); st(40, 'A', 1.2, 56)
# 41 the ten: every card is a step up
groove(42, 58, 3, ['Bm', 'G', 'D', 'A']); st(42, 'Bm', 4, 46); st(46, 'G', 4, 48); st(50, 'D', 4, 52); st(54, 'A', 3, 58)
for b, m in zip((42, 43.5, 45, 46.5, 48, 49.5, 51, 53, 55), (69, 71, 74, 76, 78, 79, 81, 83, 85)): bell(b, m, .20); piano.append((b * B, m, 1.2 * B, 72)); piano.append((b * B, m - 12, 1.2 * B, 58)); put(dr, b * B, tom(74, .5), .22)
hit(57, .85, True); pno(57, 'D', 2.6, 84); bell(57, 86, .24); bell(57.25, 90, .16, .4); bell(57.5, 93, .12, -.4); st(57, 'D', 2.6, 64, 12)
# 59.2 the ten together, their PnL · 66.4 ten devs, ten checks
st(59.4, 'Em', 2.4, 54); low(59.4, 'Em', 1.4, .36); piano += [((59.4 + i * .5) * B, m, 1.2 * B, 58 + 4 * i) for i, m in enumerate((71, 74, 76, 79))]
for b in np.arange(59, 61, .5): put(dr, b * B, shaker(), .24, .3)
K(61, .6); groove(61, 66, 2, ['G', 'A']); st(61.8, 'G', 3.4, 48); pno(61, 'G', 3.6, 58); st(65, 'A', 1.6, 56); pno(65, 'A', 1.4, 58)
hit(66.5, .5); groove(67, 72, 3, ['D', 'A']); st(66.5, 'D', 4.4, 56); st(71, 'A', 1.1, 60); pno(66.5, 'D', 2.6, 66)
for i in range(10): bell(67.2 + i * .25, (67, 71, 74, 76, 79, 81, 83, 86, 88, 91)[i], .15 + .008 * i, -.8 + .4 * (i % 5)); put(dr, (67.2 + i * .25) * B, snap(), .16)
sfx('chime', 69.7, .24)
# 72 on the phone: half of the band · 78.6 a tap · 79 the thesis, one chord for each card · 87 a tap, the map
put(fx, 72 * B, boom(41, 2.2), .45); pno(72, 'Bm', 3.2, 66); st(72, 'Bm', 3.2, 48); pno(75.2, 'G', 1.7, 62); st(75.2, 'G', 1.8, 48); pno(76.8, 'Em', 2., 66); st(76.8, 'Em', 2.1, 52)
put(fx, 79.2 * B, boom(44, 2.), .34); pno(79.2, 'D', 2.6, 70); st(79.2, 'D', 2.8, 54); pno(81.9, 'G', 2., 66); st(81.9, 'G', 2.1, 52); pno(84, 'A', 2.8, 68); st(84, 'A', 3., 56); st(84, 'A', 3., 40, 12)
AR = lambda b: 'Bm' if b < 75.2 else 'G' if b < 76.8 else 'Em' if b < 79.2 else 'D' if b < 81.9 else 'G' if b < 84 else 'A'
for b, n in ((72, 'Bm'), (74, 'Bm'), (75.2, 'G'), (76.8, 'Em'), (79.2, 'D'), (81.9, 'G'), (84, 'A'), (86, 'A')): low(b, n, 1.5, .34)
for b in np.arange(73, 87, 2.): K(b - 1, .6); put(dr, b * B, snap(), .34); put(wet, b * B, snap(), .16)
for b in np.arange(72.5, 86.8, .5): put(dr, b * B, shaker(), .22 if b % 1 else .13, .3)
for i, b in enumerate(np.arange(72.6, 86.6, .5)): x = pluck(NOTE[AR(b)][(0, 2, 4, 1, 3)[i % 5]] + 12, .4, .6); put(mu, b * B, x, .085, .6 * (-1) ** i); put(wet, b * B, x, .07)
for b, m in ((72.6, 78), (74, 81), (75.4, 83), (76.8, 79), (80.6, 81), (82.6, 83), (84.6, 85)): bell(b, m, .16)
sfx('tick', 78.6, .55); sfx('tick', 87.05, .55)
# 88.9 the map leaves the phone, a note for every ball · 92 one is still in · 94.3 into it
hit(88.9, .55, True); st(87.2, 'Em', 1.8, 48); st(88.9, 'Bm', 3, 56); pno(88.9, 'Bm', 2.8, 66); low(88.9, 'Bm', 2.6, .38)
for i in range(22): x = pluck((62, 66, 69, 71, 74, 78, 81, 83, 86, 88, 90)[i // 2], .34, .8); put(mu, (89 + i * .1) * B, x, .085, .8 * (-1) ** i * (i % 5) / 4); put(wet, (89 + i * .1) * B, x, .06)
for b in (90, 91, 92, 93, 94): K(b, .5)
for b in np.arange(89.5, 94.5, .5): put(dr, b * B, shaker(), .20, .3)
bell(92, 86, .24); bell(92.25, 90, .14, .3); st(92, 'G', 2.4, 54); pno(92, 'G', 2.2, 64); low(92, 'G', 1.8, .34)
st(94.3, 'Asus', 2.9, 60); st(94.3, 'A', 2.8, 52, 12); low(94.3, 'A', 2.4, .32)
for i, b in enumerate(np.arange(94.5, 96.8, .25)): x = pluck((69, 73, 76, 81, 85, 88, 85, 88, 93, 97)[i], .3, .6); put(mu, b * B, x, .10 - .006 * i, -.5 + .11 * i); put(wet, b * B, x, .10)
# 97 the neuron: one low note, and what grows are small high notes · 98 every other trade is a note of the chord, up when it bought, down when it sold
put(fx, 97 * B, boom(37, 3.4), .72); pno(97, 'D', 4, 60); st(97, 'D', 4.6, 50); low(97, 'D', 3.4, .40)
for i in range(16): b = 97.1 + 2.2 * (i / 16) ** 1.3; x = pluck((86, 90, 93, 98, 95, 102)[i * 5 % 6], .3, .5); put(mu, b * B, x, .05, .9 * np.sin(i * 2.4)); put(wet, b * B, x, .09)
NE = lambda b: 'D' if b < 100 else 'G' if b < 102 else 'D' if b < 106 else 'A' if b < 108 else 'D' if b < 111 else 'G' if b < 113 else 'D'
V_ = json.load(open(HERE + '/data/neurons.json'))['ev']
for i in range(0, 122, 2): b = 98 + i * .125; v = V_[i % len(V_)]; m = NOTE[NE(b)][(0, 2, 1, 3, 2, 4, 3, 1)[(i // 2) % 8]] + (12 if v['buy'] else 0); x = pluck(m, .34, .7); g = .070 * min(1, .35 + (b - 98) * .2) * (1 if b < 108 else max(.25, 1 - (b - 108) * .14)); put(mu, b * B, x, g, .7 * np.sin(i * 1.7)); put(wet, b * B, x, g * .9)
st(100, 'G', 2.2, 56); st(102, 'D', 2.2, 62); st(104, 'D', 2.2, 58); st(106, 'A', 2.2, 62); st(102, 'D', 2, 44, 12)
for b in np.arange(100, 102, .5): put(dr, b * B, shaker(), .12 + .08 * (b - 100), .3)
for b in (100, 101): K(b, .55)
hit(102, .75, True); pno(102, 'D', 2, 78); groove(102, 108, 3, ['D', 'A']); pno(104, 'D', 2, 66); pno(106, 'A', 2, 68); bell(102, 86, .2); bell(102.5, 90, .14, .3); bell(103.6, 81, .14, -.3)
# 108.2 NEXORA: the five notes, and the room empties
hit(108.2, .65, True); pno(108.2, 'D', 6, 74); st(108.2, 'D', 3, 60); st(111, 'G', 2.2, 50); st(113, 'D', 2, 44); low(108.2, 'D', 2.6, .40); low(111, 'G', 1.9, .30); low(113, 'D', 2., .26); motif(108.2, .7, 0, 82, 4); pno(111, 'G', 2.2, 56); pno(113, 'D', 2., 52)
for b in np.arange(109, 113, 1.): K(b, .42 - .06 * (b - 109))
for b in np.arange(108.5, 113, .5): put(dr, b * B, shaker(), .13, .3)
# ---- 66 → 80, beats of their own · $PRISM: the card leaves the grid · 68.6 the light goes through the glass, seven notes for the colours · 73.2 the line climbs · 76.4 the band
strs[:] = [(mv(n[0]), *n[1:]) for n in strs]; piano[:] = [(mv(n[0]), *n[1:]) for n in piano]; GAP[0] = 1e9
put(fx, 66 * B, boom(41, 2.2), .42); st(66, 'Bm', 2.5, 46); pno(66, 'Bm', 2.3, 56); low(66, 'Bm', 2.2, .30)
for i, b in enumerate(np.arange(67, 68.5, .25)): x = pluck((74, 78, 81, 83, 86, 90)[i], .3, .6); put(mu, b * B, x, .06 + .012 * i, -.6 + .1 * i); put(wet, b * B, x, .08)
hit(68.6, .95, True); st(68.6, 'D', 4.4, 62); st(68.6, 'D', 4.4, 44, 12); pno(68.6, 'D', 4.2, 84); low(68.6, 'D', 3.6, .44); sfx('chime', 68.65, .24)
for i, m in enumerate((74, 78, 81, 86, 90, 93, 98)): bell(68.6 + i * .125, m, .22 - .012 * i, -.75 + .25 * i)
for i, b in enumerate(np.arange(70, 73, .5)): x = pluck(NOTE['D'][(0, 2, 4, 1, 3, 2)[i]] + 12, .45, .7); put(mu, b * B, x, .11, .6 * (-1) ** i); put(wet, b * B, x, .09)
for b in (70.6, 71.6, 72.6): K(b, .5)
for b in np.arange(70.1, 73.1, .5): put(dr, b * B, shaker(), .16, .3)
up(73.45, 76.4, 'G', 14, .14); st(73.3, 'G', 3.2, 52); low(73.3, 'G', 2.6, .36); K(73.45, .7)
for b in np.arange(74, 76.3, 1.): K(b, .62); put(dr, (b + .5) * B, snap(), .20)
K(76.4, .9); put(dr, 76.4 * B, clap(), .30); put(wet, 76.4 * B, clap(), .28); sfx('chime', 76.4, .20); pno(76.4, 'D', 2.2, 76); st(76.4, 'D', 2.2, 60, 12); groove(77, 80, 3, ['D']); st(78.7, 'A', 1.6, 58); pno(78.7, 'A', 1.3, 62)
SX = play(strs, 48, .8); SX = filt(SX, 'low', 4200); mu += SX * (.30 / max(1e-9, np.sqrt((SX ** 2).mean()) * 8)); wet += SX * (.10 / max(1e-9, np.sqrt((SX ** 2).mean()) * 8))

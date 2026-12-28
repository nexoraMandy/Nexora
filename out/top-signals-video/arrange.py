# The score, beat by beat (the beats of film.js). Original, D major, 120 BPM. No riser and no whoosh: what swells are the strings; the only effect is the chime of the site.
CH.clear(); CH.update({'D': (38, (62, 66, 69, 74, 78)), 'Bm': (35, (62, 66, 71, 74, 78)), 'G': (31, (62, 67, 71, 74, 79)), 'A': (33, (61, 64, 69, 73, 76)), 'Em': (40, (59, 64, 67, 71, 79)), 'F#m': (30, (61, 66, 69, 73, 78)), 'Asus': (33, (62, 64, 69, 74, 76))})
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
# 59.2 the ten together · 62 ten checks
st(59.4, 'Em', 2.4, 54); low(59.4, 'Em', 1.4, .36); piano += [((59.4 + i * .5) * B, m, 1.2 * B, 58 + 4 * i) for i, m in enumerate((71, 74, 76, 79))]
for b in np.arange(59, 62, .5): put(dr, b * B, shaker(), .24, .3)
K(61, .6); groove(62, 68, 3, ['G', 'A']); st(62, 'G', 4, 54); st(66, 'A', 1.7, 60)
for i in range(10): bell(62 + i * .25, (67, 71, 74, 76, 79, 81, 83, 86, 88, 91)[i], .15 + .008 * i, -.8 + .4 * (i % 5)); put(dr, (62 + i * .25) * B, snap(), .16)
sfx('chime', 64.5, .24)
# 68 on the phone: half of the band · 74.4 the last line, lower · 77 it opens
put(fx, 68 * B, boom(41, 2.2), .45); pno(68, 'Bm', 3.8, 66); st(68, 'Bm', 4, 48); pno(72, 'G', 2.4, 62); st(72, 'G', 2.6, 48); pno(74.4, 'Em', 2.6, 66); st(74.4, 'Em', 2.7, 52); pno(77, 'Asus', 2, 64); st(77, 'Asus', 2.1, 60, 12); st(77, 'A', 2.1, 54)
for b, n in ((68, 'Bm'), (70, 'Bm'), (72, 'G'), (74.4, 'Em'), (77, 'A')): low(b, n, 1.6, .34)
for b in np.arange(69, 78, 2.): K(b - 1, .6); put(dr, b * B, snap(), .34); put(wet, b * B, snap(), .16)
for b in np.arange(68.5, 78.5, .5): put(dr, b * B, shaker(), .22 if b % 1 else .13, .3)
for i, b in enumerate(np.arange(68.6, 78, .5)): x = pluck(NOTE['Bm' if b < 72 else 'G' if b < 74.4 else 'Em' if b < 77 else 'A'][(0, 2, 4, 1, 3)[i % 5]] + 12, .4, .6); put(mu, b * B, x, .085, .6 * (-1) ** i); put(wet, b * B, x, .07)
for b, m in ((68.6, 78), (70.6, 81), (72.4, 83)): bell(b, m, .16)
# 79 NEXORA: the five notes, and the room empties
hit(79, .7, True); pno(79, 'D', 7, 74); st(79, 'D', 4.5, 60); st(83, 'G', 4, 52); st(87, 'D', 4, 46); st(79, 'D', 4, 40, 12); low(79, 'D', 3.4, .40); low(83, 'G', 3.4, .32); low(87, 'D', 3., .28); motif(80, 1., 0, 82, 5); pno(83, 'G', 4, 56); pno(87, 'D', 4, 54); piano += [(88 * B, 86, 3 * B, 50), (88.5 * B, 90, 2.5 * B, 46)]
for b in np.arange(80, 86, 1.): K(b, .42 - .04 * (b - 80))
for b in np.arange(79.5, 86, .5): put(dr, b * B, shaker(), .15, .3)
SX = play(strs, 48, .8); SX = filt(SX, 'low', 4200); mu += SX * (.30 / max(1e-9, np.sqrt((SX ** 2).mean()) * 8)); wet += SX * (.10 / max(1e-9, np.sqrt((SX ** 2).mean()) * 8))

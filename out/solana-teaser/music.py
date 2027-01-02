"""The music of YOU DIDN'T SEE THAT: twenty seconds of D minor that never say where they are going. A bass that beats like a heart, low strings that shake, rubbed glasses; a vibraphone plays one note for every key she strikes, and one of them is wrong.
When the hand comes down everything stops. After it a single low piano, and, when the lid is shut and its light is not blue any more, the only major chord of the film.
120 to the minute: a beat is .5 s. Original; real instruments (CC0), played by ../last-show/band.py in the room of ../last-show/stage.py.   NXV_WORK=… NXV_BAND=… python3 music.py → $NXV_WORK/music.wav"""
import os, sys
import numpy as np, soundfile as sf
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/../last-show'); from band import Part, SR, K, V, rnd; import stage
LEN = 20.5; HIT, SHUT = 766 / 60, 17.5; rnd.seed(11); X = {}; N = int(LEN * SR); db = lambda x: 10 ** (x / 20)
P = lambda n: X.setdefault(n, Part(n, LEN + 4)); LV = dict(bass=-18, ctrem=-29, glass=-29, bowed=-29, vibes=-25, harp=-27, cello=-27, piano=-23, vtrem=-33, cpizz=-26)
stop = HIT - .02
# the bass: a heart. Two beats and a rest, and nearer and nearer to each other
for t, n, v in [(.5, 38, .46), (1.0, 38, .40), (2.0, 38, .44), (2.5, 38, .62), (3.5, 38, .38), (4.0, 41, .46), (4.5, 38, .54), (5.25, 37, .42), (5.5, 38, .66), (6.5, 38, .42), (7.0, 41, .50), (7.5, 44, .56), (8.0, 43, .48), (8.25, 43, .46), (8.5, 38, .72), (9.5, 38, .42),
                (10.25, 34, .64), (11.0, 34, .46), (11.5, 34, .50), (11.875, 33, .52), (12.125, 33, .56), (12.375, 33, .60), (12.5625, 33, .64)]: P('bass').note(t - .004, n, min(.9, stop - t), v, rel=.06, hum=.001)
for t, n in ((3.0, 50), (3.25, 53), (5.0, 50), (9.0, 50), (9.25, 51), (11.25, 46), (11.75, 45)): P('cpizz').note(t, n, .4, .42, rel=.15, hum=.002)
# the floor: cellos that shake
for a, d, C, v in ((0., 5.6, (38, 45), .28), (5.5, 3.1, (38, 44), .34), (8.5, 1.85, (37, 43), .32), (10.25, stop - 10.25, (34, 41, 46), .44)): [P('ctrem').note(a, n, d, v, at=.7 if a else .3, rel=.05 if a > 10 else .5, swell=[(0, .3), (.6, .8), (1, 1.3 if a > 10 else .9)]) for n in C]
P('vtrem').note(10.5, 81, stop - 10.5, .30, at=1.2, rel=.03, swell=[(0, .05), (.6, .5), (1, 1.5)]); P('vtrem').note(11.2, 82, stop - 11.2, .28, at=.9, rel=.03, swell=[(0, .05), (.6, .5), (1, 1.5)])
# glasses, high and far
for a, n, d in ((.1, 86, 2.2), (2.5, 74, 3.0), (3.9, 77, 2.2), (5.6, 80, 2.6), (7.1, 73, 1.6), (8.6, 85, 1.8), (8.8, 78, 1.7)): P('glass').note(a, n, d, .40, at=.4, rel=.6, swell=[(0, .4), (.5, 1), (1, .5)])
# what is typed, in notes: one for every key she strikes, and one of them is wrong
for t, n in zip((1.0, 1.5, 6.0, 6.25, 6.5, 6.75, 7.0), (74, 77, 74, 77, 81, 80, 86)): P('vibes').note(t, n, 1.1, .38, rel=.6, hum=.001)
for i, n in enumerate((62, 69, 74, 78)): P('harp').note(7.25 + .03 * i, n, 1.2, .30, rel=.5, hum=.002)
# her eyes: a harp that runs up and is left in the air
P('cello').line([(7.5, 50, .5, 0), (8.0, 51, .55, 1)], v=.46, breath=0, vib=18)
for i, n in enumerate((62, 65, 69, 73, 74, 77, 81, 85, 86, 89)): P('harp').note(8.74 + .05 * i, n, 1.1, .30 + .02 * i, rel=.5, hum=.002)
# after the blow: nothing, and then one low note under what she says; a bar drawn with a bow while the eye shuts
P('piano').note(14.0, 26, 2.4, .40, rel=.8, hum=.001); P('piano').note(14.0, 38, 2.2, .30, rel=.8, hum=.001); P('bowed').note(15.3, 69, 1.3, .30, at=.5, rel=.5)
P('bass').note(16.5, 38, .5, .52, rel=.1, hum=.001); P('bass').note(17.0, 37, .45, .46, rel=.05, hum=.001)
# the lid is shut, and what is left is green and violet: F becomes F sharp
P('piano').note(SHUT, 26, 2.6, .50, rel=1.2, hum=.001); P('piano').note(SHUT, 38, 2.4, .36, rel=1.2, hum=.001)
for a, n, v in ((17.50, 62, .48), (17.54, 69, .46), (17.60, 78, .46), (17.72, 81, .40), (18.0, 88, .36)): P('glass').note(a, n, 1.9, v, at=.18, rel=1.0, swell=[(0, .7), (.3, 1), (1, .5)])
for i, n in enumerate((62, 66, 69, 74, 78, 86)): P('harp').note(19.0 + i / 12, n, 1.2, .32 + .02 * i, rel=.6, hum=.002)                     # the letters of the name
P('vibes').note(19.5, 90, .9, .34, rel=.5, hum=.001)
dry, far = np.zeros((N, 2)), np.zeros((N, 2))
for n, p in X.items():
    x = p.y.astype(np.float64)[:N]; e = np.sqrt((x[:N // 2400 * 2400] ** 2).mean(1).reshape(-1, 2400).mean(1)); on = e[e > e.max() * .16]; x = x * db(LV[n]) / np.sqrt((on ** 2).mean()); a, b_, f = stage.place(x, n); dry += a + .55 * b_; far += f
wet = stage.tail(far, (1.9, 1.5, .7), seed=5); i = int(HIT * SR); g = np.ones(N); g[i:i + int(.9 * SR)] *= np.linspace(1, .0, int(.9 * SR)) ** 2; j = i + int(.9 * SR); k = int(13.95 * SR); g[j:k] = 0         # the room dies with the blow: what rings on is let go
y = dry + .48 * wet * g[:, None]; y = np.tanh(y * .8) / .8; t = np.arange(N) / SR; y *= np.clip((LEN - .05 - t) / .6, 0, 1)[:, None] ** 1.3
if __name__ == '__main__': sf.write(os.environ['NXV_WORK'] + '/music.wav', y, SR, subtype='FLOAT'); print(sorted(X), 'peak', round(float(np.abs(y).max()), 2), 'by second', ' '.join(f'{s}:{20 * np.log10(np.sqrt((y[int(s * SR):int((s + 1) * SR)] ** 2).mean()) + 1e-9):.0f}' for s in range(int(LEN))))

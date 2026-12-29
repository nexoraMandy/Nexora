"""GOING, GOING: the music of THE HOUSE. D minor, 120 to the minute, no swing worth the name: a beat is .5 s = 15 pictures. An upright bass that walks on its toes, two fingers that snap on two and four, short strings,
one more note of the vibraphone for every hand that goes up, and nothing at all when she says what matters. Original; real instruments (CC0), played by band.py in the room of stage.py (both from the branch of the band, out/mandy-kit).
    NXV_WORK=… NXV_BAND=… python3 music.py → $NXV_WORK/music.wav"""
import os, sys
import numpy as np, soundfile as sf
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); from band import Part, SR, K, V, rnd; import stage
B, LEN, PRE = .5, 11.6, 0.; DR = K + 'karoryfer.swirly-drums/Samples/'; rnd.seed(7); r = np.random.default_rng(7); X = {}; T = 1e-3
HANDS = [.5, 1, 1.5, 2, 2.25, 2.5, 3, 3.25, 3.5, 4]                                   # seconds: a hand goes up (film.js reads the same list)
UP = [62, 65, 68, 69, 72, 73, 74, 77, 80, 81]                                         # and the vibraphone goes up with it
LV = dict(bass=-17.0, snap=-27, hats=-33, brush=-31, pizz=-27, cpizz=-26, vibes=-26, vtrem=-33, ctrem=-31, harp=-26, trumpet=-25, bone=-27, orch=-24, bsst=-26)
P = lambda n: X.setdefault(n, Part(n, LEN)); sw = lambda b: (lambda q, f: q + (f * 1.10 if f <= .5 else .55 + (f - .5) * .90))(*divmod(b, 1.0)); at = lambda b, late=0: sw(b) * B + late * T


def bass(b0, N, v=.62):
    for q, n, d, k in N: P('bass').note(at(b0 + q, -4), n, d * B * .96, v * k, rel=.07, hum=.001)
RIFF = [(0, 38, .9, 1), (.75, 38, .2, .45), (1.5, 41, .45, .8), (2.5, 38, .3, .5), (3, 43, .45, .95), (3.5, 44, .45, .9)]; BACK = [(0, 43, .9, 1), (.75, 43, .2, .45), (1.5, 41, .45, .8), (2.5, 38, .45, .7), (3, 36, .45, .85), (3.5, 37, .45, .9)]
bass(0, RIFF); bass(4, BACK); bass(8, [(0, 38, .45, 1.05), (.5, 38, .2, .5)])                      # it stops with "token"
# two fingers and the smallest cymbals
def snap(b, k=1.):
    from scipy.signal import butter, sosfilt; n = int(.10 * SR); u = np.arange(n) / SR; x = r.standard_normal(n); f = lambda a, b_: sosfilt(butter(2, [a, b_], 'band', fs=SR, output='sos'), x); y = f(1500, 2900) * np.exp(-u / .008) + .5 * f(900, 1500) * np.exp(-u / .022); P('snap').add(at(b, 2), (np.stack([y, y], 1) * .5 * k).astype(np.float32))
for b in (1, 3, 5, 7): snap(b)
for i in range(18):
    b = i / 2; b < 8.5 and P('hats').hit(at(b, 1), DR + ('hat_tight/*_vl*.wav' if __import__('glob').glob(DR + 'hat_tight/*_vl*.wav') else 'hat_tight/*.wav'), .30 if i % 2 else .18, .5 if i % 2 else .34, cut=8200, hum=.001)
for q in range(4, 8): P('brush').hit(at(q, 3), DR + f'snare_stir/stir_dl{1 + q % 4}_rr*.wav', .9, .34, d=B * 1.05, off=.8 + .5 * (q % 3), at=.05, rel=.12); q % 2 and P('brush').hit(at(q, 2), DR + 'snare_main/snare_hit_vl*_top.wav', .22, .46, cut=5600, hum=.001)
P('brush').hit(at(8), DR + 'snare_main/snare_hit_vl*_top.wav', .34, .6, cut=6000, hum=.001)
# short strings between the beats
for b, C in ((4.5, (57, 60, 65)), (5.5, (57, 60, 65)), (6.5, (58, 62, 65)), (7.5, (56, 62, 65)), (8, (57, 61, 65, 69))):
    for j, n in enumerate(C): (P('cpizz') if n < 60 else P('pizz')).note(at(b, 3 + 2 * j), n, .22, .52 if b < 8 else .74, rel=.12, hum=.001)
# a hand, a note
for t, n in zip(HANDS, UP): P('vibes').note(t - .003, n, .9, .40 + .03 * HANDS.index(t), rel=.5, hum=.001)
for n in (62, 65, 69): P('trumpet').note(at(8), n - (0 if n > 62 else 0), .20, .62, k='trumpet', rel=.07, at=.006, hum=.001)
# the eyes go down the sleeve, and the harp with them; under it a floor of strings that hardly moves
S0, S1 = 5.16, 6.50; RUN = [86, 85, 82, 81, 79, 77, 76, 74, 73, 70, 69, 67, 65, 64, 62, 61, 58, 57, 55, 53]
for i, n in enumerate(RUN): P('harp').note(S0 + (S1 - S0) * (i / len(RUN)) ** 1.12, n, .9, .34 + .10 * i / len(RUN), rel=.5, hum=.002)
P('bass').note(6.5 - .004, 38, .95, .66, rel=.2, hum=.001); P('bsst').note(6.5, 38, .25, .6, rel=.08, hum=.001)
for a, d, C, v in ((5.0, 2.2, (50, 57), .30), (7.0, 2.5, (50, 56), .34)): [P('ctrem').note(a, n, d, v, at=.5, rel=.05 if a == 7 else .4, swell=[(0, .4), (.7, .8), (1, 1.25)]) for n in C]
for a, d, C, v in ((7.4, 2.1, (73, 77), .30),): [P('vtrem').note(a, n, d, v, at=.8, rel=.04, swell=[(0, .1), (.5, .5), (1, 1.5)]) for n in C]
for i in range(4): P('hats').hit(at(10 + i), DR + 'hat_foot/hh_foot_*.wav', .3, .5, cut=6000, hum=.001)
# "house"
tm = lambda t, v, g: P('orch').hit(t, V + 'Percussion/Timpani/*.wav', v, g, d=1.0, rel=.4, cut=1800, hum=.0005)
tm(7.5, .5, .75); P('bass').note(7.5 - .004, 38, 1.4, .60, rel=.3, hum=.001); [P('bone').note(7.5, n, .9, .28, at=.05, rel=.3, swell=[(0, 1), (1, .35)]) for n in (50, 56)]
for i in range(14): tm(8.52 + i * .07, .2, .10 + .030 * i)
# the hammer: everybody at once, and it rings
H = 9.5; tm(H, .9, 1.1); P('orch').hit(H, DR + 'crash/crash_vl*.wav', .22, .34, d=1.8, rel=.8, cut=6000, hum=.0005); P('bass').note(H - .004, 38, 1.9, .74, rel=.5, hum=.001); [P('trumpet').note(H, n, 1.5, .52, at=.006, rel=.4, swell=[(0, 1.1), (.12, .55), (1, .25)], vib=14, hum=.001) for n in (65, 69, 73)]
[P('vibes').note(H + .012 * j, n, 1.9, .5, rel=.8, hum=.001) for j, n in enumerate((74, 77, 81, 85, 88))]; [P('bone').note(H, n, 1.3, .44, rel=.4, swell=[(0, 1.1), (.15, .5), (1, .2)], hum=.001) for n in (50, 57)]; [(P('cpizz') if n < 60 else P('pizz')).note(H, n, .3, .8, rel=.2, hum=.001) for n in (50, 57, 65, 69, 73)]
WHO = dict(snap='brush', hats='drums', bsst='bsn'); N = int(LEN * SR); dry, far = np.zeros((N, 2)), np.zeros((N, 2)); db = lambda x: 10 ** (x / 20)
for n, p in X.items():
    x = p.y.astype(np.float64)[:N]; e = np.sqrt((x[:N // 2400 * 2400] ** 2).mean(1).reshape(-1, 2400).mean(1)); on = e[e > e.max() * .16]; x = x * db(LV[n]) / np.sqrt((on ** 2).mean()); a, b_, f = stage.place(x, WHO.get(n, n)); dry += a + .55 * b_; far += f
y = dry + .42 * stage.tail(far, (1.6, 1.3, .6), seed=5); y = np.tanh(y * .8) / .8; t = np.arange(N) / SR; y *= np.clip((LEN - .02 - t) / .8, 0, 1)[:, None] ** 1.4
if __name__ == '__main__': sf.write(os.environ['NXV_WORK'] + '/music.wav', y, SR, subtype='FLOAT'); print(sorted(X), 'peak', round(float(np.abs(y).max()), 2), 'by second', ' '.join(f'{20 * np.log10(np.sqrt((y[int(s * SR):int((s + .5) * SR)] ** 2).mean()) + 1e-9):.0f}' for s in np.arange(0, 11, .5)))

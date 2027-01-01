"""The good cop in TOO EARLY: Mandy in her blue hoodie (the engine of the series, ../mandy-series, branch claude/brave-wozniak-lb3za0). 120 to the minute. She is sweet all the time, and she has not had breakfast.
Where things are, in degrees from the lens (to the right of the picture, up): the toaster WH, the toast BR, the butter BU, the lawyer CO.
degrees: head (t, down, to the left of the picture, tilt) · look (t, to the right of the picture, up) · chew (from, to): her jaw goes round with the lips shut"""
import os, sys, numpy as np; sys.path.insert(0, os.environ.get('SERIES', os.path.dirname(os.path.abspath(__file__)) + '/../mandy-series')); from base import *
DUR = 34.; WH, BR, BU, CO = (10, -16), (9, -10), (-16, -18), (-24, -15); BACK = "Back already? Let's find something interesting."
# name: (recording, its words, second of the film − second of the recording, the piece that is used)
VO = dict(find=('9b9db65d', BACK, -.77, (.95, 2.34)), some=('some1', 'Do you want some butter?', 2.69, (.0, .60)), butter=('butter1', 'Butter?', 3.69, (.0, .56)), lawyer=('lawyer1', 'Do you want a lawyer?', 15.2, (.0, .98)), fast=('fast1', "Oh! He's fast too.", 16.6, (.06, 1.14)), needed=('needed1', 'It needed butter.', 30.05, (.0, .88)))
B7 = lambda a, b, **k: dict(pic='b07', a=a, b=b, **k)
SHOTS = dict(
    # she has hardly begun
    t1=B7(0., 4.5, seed=51, still=.1, say=[('find', HP, 1, 1.05), ('some', HP, 0, 1.05), ('butter', HP, 1, 1.1)], head=[(-1, 0, 2, -3), (.1, 0, 2, -3), (.55, -2, -1, 2), (1.0, 1, -2, 3), (1.26, 1, -2, 3), (1.40, -4, -1, 2), (1.95, 3, -4, 5), (2.5, 1, 0, -2), (3.0, 2, -2, 2), (3.24, 2, -2, 2), (3.38, -3, -2, 3), (3.72, 2, -3, 6), (4.15, 0, 2, 7), (4.5, 0, 2, 7)], nod=[(.60, 1.6), (2.86, 1.8), (3.84, 2.2)],
          look=[(-1, 0, 0), (1.30, 0, 0), (1.38, *BR), (2.30, *BR), (2.42, 0, 0), (3.30, 0, 0), (3.38, *BR), (4.02, *BR), (4.12, 0, 0)], feel=[(-1, dict(smile=.66, brow=2.), .1), (1.27, dict(smile=.18, brow=6.), .07), (1.9, dict(smile=.55, brow=3.), .3), (2.5, dict(smile=.85, brow=2.6, open=.3), .25), (3.27, dict(smile=.20, brow=6.2, open=.2), .07), (3.70, dict(smile=.30, brow=5.2, open=0.), .2), (4.2, dict(smile=.80, brow=3.2), .2)], blink=[1.34, 2.36, 3.34, 4.08]),
    # he is there already; she is the last to see it
    t2=B7(15., 18., seed=57, still=.1, say=[('lawyer', HP, 0, 1.05), ('fast', HP, 1, 1.1)], head=[(14, 1, -3, 3), (15.1, 1, -3, 3), (15.6, -1, -1, -1), (16.1, 2, -2, 3), (16.46, 2, -2, 3), (16.70, -3, 4, -2), (17.1, 1, 5, -4), (17.5, 2, 3, -5), (18., 1, 1, -5)], nod=[(15.72, 1.8), (17.18, 2.0), (17.50, 1.8)],
          look=[(14, *WH), (15.14, *WH), (15.24, 0, 0), (15.62, *WH), (16.48, *WH), (16.58, *CO), (17.56, *CO), (17.66, 0, 0)], feel=[(14, dict(smile=.55, brow=2.2), .1), (16.0, dict(smile=.75, brow=3.4), .2), (16.56, dict(smile=.25, brow=6.4, open=.3), .07), (17.0, dict(smile=.90, brow=4., open=.3), .2), (17.6, dict(smile=1., brow=2.4, open=.4), .2)], blink=[15.18, 16.53, 17.62]),
    # crunch
    t3=B7(25.5, 27.5, seed=63, still=.2, say=[], head=[(24, 2, -3, 4), (25.5, 2, -3, 4), (25.66, 4, -3, 5), (26.1, -2, -1, 2), (26.7, 0, 1, -2), (27.5, -1, 0, -3)], nod=[(25.72, 1.2), (26.04, 1.1), (26.36, 1.2), (26.68, 1.1), (27.0, 1.2), (27.32, 1.)], look=[(24, 0, 0), (26.9, 0, 0), (27.0, 8, 12)], feel=[(24, dict(smile=.35, brow=3.4), .1), (26.2, dict(smile=.55, brow=4.4), .3)], eyes=[(25.74, 26.84, 'lr')], chew=(25.5, 27.5), blink=[]),
    # she thinks about it
    t4=B7(29.5, 31.5, seed=69, still=.15, say=[('needed', HP, 1, 1.05)], head=[(28, 0, 0, -3), (29.6, 0, 0, -3), (30.0, 3, 1, -1), (30.5, 0, -1, 2), (30.9, 2, 3, 3), (31.5, 1, 3, 5)], nod=[(29.95, 2.4), (30.30, 1.6), (30.68, 2.2)], look=[(28, 4, 10), (29.62, 4, 10), (29.74, 0, 0), (30.56, 0, 0), (30.66, *BU), (31.06, *BU), (31.16, 0, 0)],
          feel=[(28, dict(smile=.40, brow=3.6), .1), (30.0, dict(smile=.45, brow=1.), .2), (30.9, dict(smile=.95, brow=3.6, open=.4), .25)], chew=(29.5, 29.88), blink=[29.68, 30.60, 31.10]))
_c = {k: SHOTS[k].pop('chew', None) for k in SHOTS}; play_, first, count = cast(SHOTS, VO)
def play(k):
    S = play_(k)
    if not _c[k]: return S
    a, z = _c[k]; t = SHOTS[k]['a'] + np.arange(len(S['kl'])) / FPS; on = np.clip((t - a + .2) / .12, 0, 1) * (1 - np.clip((t - z) / .16, 0, 1)); w = 2 * np.pi * 3.1 * (t - a); d, s = (.5 - .5 * np.cos(w)) * on, np.sin(w + .9) * on; E = S['E'] = np.asarray(S['E']).copy()
    E[:, 19, 1] += -.007 * on + .030 * d; E[:, 20, 1] += .007 * on + .040 * d; E[:, 17, 1] += .007 * d; E[:, 17, 2] -= .006 * on; E[:, 20, 0] += .012 * s; E[:, 19, 0] += .011 * s; E[:, 17, 0] += .008 * s; E[:, 14, 0] += .006 * s; E[:, 12, 1] -= .003 * d; return S
# the camera: (second, px of the photo across the film, where her face is on the screen of 1080 × 1920)
CAM = dict(t1=[(0., 1100, 520, 625), (4.5, 1040, 520, 620)], t2=[(15., 1060, 520, 625), (18., 1010, 525, 620)], t3=[(25.5, 960, 515, 630), (27.5, 930, 515, 628)], t4=[(29.5, 1040, 520, 625), (31.5, 1000, 520, 622)])
if __name__ == '__main__': report(SHOTS, play, count, first)

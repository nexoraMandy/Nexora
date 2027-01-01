"""FLIP THE CARD (01/01/2027): how a token is scanned, and its card turned over. 120 beats a minute, 35 seconds. Every line is a recording that already existed; the pieces are cut in their own silences.
degrees: head (t, down, to the left of the picture, tilt) · look (t, to the right of the picture, up)"""
import os, sys; sys.path.insert(0, os.environ.get('SERIES', os.path.dirname(os.path.abspath(__file__)) + '/../../mandy-series')); from base import *
DUR = 35.
IN, PA, SC, NE, FO, LO, MA, OP = ("Back already? Let's find something interesting.", "Paste any wallet address here in the chat and I'll give it a score. For a token, paste its contract address.", "Scanning the dev's moves.", 'The dev never sold. Not one cent.', "Here's what I found. The details are on the screen.", "Take a look at this token's numbers on the screen.",
    'The wallets and trades are real and public. The scores are estimates, so use them as a map, not as a promise.', 'Hear that? That was the lock. Go on, open any of them.')
# name: (recording, its words, second of the film − second of the recording, the piece that is used)
VO = dict(interest=('interest', IN, -.62, (1.05, 2.30)), paste=('paste', PA, -.42, (3.44, 5.80)), scan=('scan', SC, 6.65, (.06, 1.02)), never=('never', NE, 9.35, (.06, 1.99)), found=('found', FO, 14.62, (.04, .88)), look=('look', LO, 17.97, (.04, 2.21)), map=('map', MA, 24.52, (4.70, 6.85)), open=('open', OP, 30.40, (1.52, 2.78)))
B7 = lambda **k: dict(pic='b07', **k)
SHOTS = dict(
    a=B7(a=0., b=3., seed=6, still=.2, say=[('interest', HP, 0, 1.05)], head=[(-1, 3, 2, 2), (0., 3, 2, 2), (.45, 0, -1, 1), (.95, 1.5, 1, 3), (1.35, 6, 1, 2), (1.80, 1, 0, 3), (2.20, -1, -1, 4), (2.60, 5, 0, 2), (3., 6, 0, 1)], nod=[(.62, 2.), (1.36, 2.4)], look=[(-1, 0, 0), (1.14, 0, -15), (1.72, 0, 0), (2.46, 0, -15)],
         feel=[(-1, dict(smile=.10, brow=2.2), .1), (.45, dict(smile=.25, brow=3.2), .2), (1.16, dict(smile=.10, brow=1.4, squint=.10), .22), (1.74, dict(smile=.45, smirk=.55, arch=.6, brow=2.6, squint=0.), .25), (2.5, dict(smile=.30, brow=3.2, open=.3), .2)], blink=[1.12, 1.70, 2.44]),
    e=B7(a=13.4, b=17.1, seed=29, still=.18, say=[('found', HP, 1, 1.05)], head=[(12.4, 6, 0, 1), (13.4, 6, 0, 1), (14.1, 7, 1, 2), (14.55, 0, -1, 2), (15.15, 1, 1, 3), (15.55, 6, 0, 1), (16.3, 8, -1, 0), (16.75, 5, 0, 2), (17.1, -2, 0, 2)], nod=[(14.80, 2.)], look=[(12.4, 0, -15), (14.50, 0, 0), (15.50, 0, -15), (16.86, 0, 0)],
         feel=[(12.4, dict(smile=-.05, brow=2.8, open=.25), .1), (14.55, dict(smile=.20, smirk=.45, arch=.5, brow=1.8, open=0.), .25), (15.5, dict(smile=-.05, brow=1.2, squint=.12), .25), (16.45, dict(smile=.25, brow=3.8, open=.45, squint=0.), .25)], blink=[14.48, 15.48]),
    h=B7(a=28.4, b=35., seed=61, still=.14, say=[('map', HARD, 1, 1.05), ('open', HP, 1, 1.05)], breath=[28.95, 31.75], head=[(27.4, 2, -2, -1), (28.4, 2, -2, -1), (28.90, 1, 1, 1), (29.45, 2, -2, -1), (29.95, 0, 2, 2), (30.55, 2.5, -1, -1), (31.05, 3, 0, 0), (31.55, 6, 0, 1), (31.95, 1, 0, 2), (32.50, 5, 1, 2), (32.95, 0, -1, 3), (33.30, 3.6, 0, 4.4), (33.80, .8, .6, 3.), (35., .6, .6, 2.8)],
         nod=[(29.30, 2.), (29.82, 2.2), (30.58, 2.2), (31.02, 2.), (32.0, 2.), (32.58, 2.2)], look=[(27.4, 0, 0), (28.60, 0, -15), (29.12, 0, 0), (31.50, 0, -15), (31.90, 0, 0), (32.42, 0, -14), (32.86, 0, 0)],
         feel=[(27.4, dict(smile=-.05, brow=1.8), .1), (29.1, dict(smile=-.35, brow=1.6), .25), (30.5, dict(smile=-.45, brow=.6, squint=.10), .25), (31.4, dict(smile=.20, brow=2.6, squint=0.), .25), (32.0, dict(smile=.45, brow=2.4), .25), (32.9, dict(smile=.35, smirk=.70, brow=1.0), .3), (33.7, dict(smile=.90, smirk=.1, open=.3, brow=2.), .35)], blink=[28.58, 29.10, 31.48, 32.40, 32.84], wink=(33.18, .16)))
play, first, count = cast(SHOTS, VO)
# (second, how much of the place fits in the width: less = nearer, where her face is)
CAM = dict(a=[(0., 1080, 540, 748), (3., 1010, 540, 748)], e=[(13.4, 1010, 540, 738), (17.1, 900, 540, 730)], h=[(28.4, 1090, 540, 748), (31.499, 1050, 540, 748), (31.5, 1020, 540, 740), (35., 970, 540, 740)])
if __name__ == '__main__': report(SHOTS, play, count, first)

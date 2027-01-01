"""HOW I SCORE A WALLET (01/01/2027): what she says and when, and what she does when she is seen. 120 beats a minute, 77.5 seconds.
degrees: head (t, down, to the left of the picture, tilt) · look (t, to the right of the picture, up)"""
import os, sys; D_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.environ.get('SERIES', D_ + '/../mandy-series'), D_]
DUR = 77.5
import say; L = say.SAID
# name: (recording, its words, second of the film − second of the recording, the piece that is used)
VO = {k: (k, L[k], sh, z) for k, sh, z in (('ten', .22, (.03, 4.10)), ('none', 4.55, (.05, 2.45)), ('ask', 7.75, (.02, 1.80)), ('read', 9.90, (.03, 3.05)), ('open', 15.90, (.05, 2.78)), ('loss', 20.25, (.03, 2.92)), ('five', 23.95, (.03, 3.32)), ('q1', 27.85, (.03, .90)), ('q2', 29.35, (.02, .88)), ('q3', 30.85, (.02, .88)), ('q4', 32.35, (.03, .98)),
      ('q5', 33.90, (.03, 2.64)), ('score', 37.60, (.03, 2.10)), ('mine', 40.40, (.05, 2.92)), ('now', 44.60, (.03, 3.34)), ('second', 48.20, (.02, 1.74)), ('same', 50.40, (.02, 2.02)), ('one', 53.10, (.02, 1.92)), ('left', 57.20, (.05, 1.94)), ('map', 60.90, (.03, 2.00)), ('chair', 65.60, (.03, 1.40)), ('quiet', 67.40, (.03, 1.32)), ('prove', 69.40, (.02, 1.18)), ('record', 72.40, (.02, 1.96)))}
VO['found'] = ('found', "Here's what I found. The details are on the screen.", 18.95, (.03, 1.05)); VO['find'] = ('find', "Back already? Let's find something interesting.", 12.20, (1.02, 2.45))
if 'KIT3' in os.environ:
    from base import *
    B7 = lambda **k: dict(pic='b07', **k)
    SHOTS = dict(
        a=B7(a=7.5, b=15., seed=6, still=.1, say=[('ask', HP, 1, 1.05), ('read', HP, 0, 1.05), ('find', HP, 0, 1.05)], head=[(6.5, 1, 2, 2), (7.5, 1, 2, 2), (7.95, -1.5, 0, 1), (8.45, 1, -2, -2), (9.0, 3, 1, 1), (9.5, 0, 2, 3), (9.95, 1, 1, 1), (10.40, -3, -3, -3), (10.95, -2, 2, 1), (11.45, 1.5, 0, 0), (11.95, -1, -2, -1), (12.55, 2.5, 1, 1), (13.0, 0, 1, 2), (13.45, -3, 3, 2), (13.95, -5, 5, 4), (14.45, -5, 5, 4), (15., -4, 4, 3)],
             nod=[(8.20, 2.), (9.14, 2.4), (10.62, 1.8), (11.24, 2.), (12.10, 1.8)], look=[(6.5, 0, 0), (10.26, -8, 15), (10.98, 0, 0), (13.20, 6, 17), (14.9, 6, 18)],
             feel=[(6.5, dict(smile=.35, brow=1.6), .1), (8.3, dict(smile=.20, smirk=.35, arch=.4, brow=1.8), .25), (9.5, dict(smile=.45, smirk=.1, arch=0., brow=2.2), .3), (10.3, dict(smile=.25, brow=3.2, open=.2), .25), (11.5, dict(smile=.35, brow=2.4, open=0.), .25), (13.15, dict(smile=.50, smirk=.35, brow=2.8), .3)], blink=[7.72, 9.62, 10.24, 10.96, 13.16]),
        b=B7(a=40., b=44.5, seed=29, still=.1, say=[('mine', HP, 1, 1.05)], head=[(39, 0, 1, 1), (40., 0, 1, 1), (40.62, -1, -2, -2), (41.10, 1, 2, 1), (41.45, 2, 1, 3), (41.80, -2, -2, 2), (42.10, -3, -3, -1), (42.50, 2, 0, 1), (43.00, 2.5, 1, 2), (43.28, -.5, 1, 2), (43.58, 3.8, 0, 4.4), (44.05, .8, .6, 3.), (44.5, .6, .6, 2.8)],
             nod=[(40.72, 2.), (41.42, 1.8), (42.36, 2.2), (42.90, 2.2)], look=[(39, 0, 0), (41.86, -9, 14), (42.22, 0, 0)], feel=[(39, dict(smile=.15, brow=1.8), .1), (40.9, dict(smile=.10, arch=.6, brow=1.8), .25), (41.84, dict(smile=.35, brow=3.2, arch=0., open=.2), .2), (42.4, dict(smile=.40, smirk=.55, brow=1.4, open=0.), .25), (43.9, dict(smile=.80, smirk=.25, brow=2.), .3)], blink=[41.82, 42.20], wink=(43.46, .16)),
        c=B7(a=72., b=77.5, seed=43, still=.1, say=[('record', HP, 1, 1.05)], head=[(71, 0, -1, -1), (72., 0, -1, -1), (72.60, 1.5, 1, 1), (73.10, 2.5, 0, 0), (73.45, 0, -2, -2), (73.85, 1, 2, 2), (74.25, 3, 0, 1), (74.75, 0, 1, 2), (75.3, .5, 0, 1), (75.9, 0, 1, 2), (76.6, .8, .3, 2.4), (77.5, .5, .8, 2.8)], nod=[(72.66, 2.), (73.08, 2.2), (73.64, 2.4), (74.10, 2.4)], look=[(71, 0, 0)],
             feel=[(71, dict(smile=.10, brow=1.4), .1), (72.5, dict(smile=0., brow=1.2), .25), (73.5, dict(smile=-.15, brow=2.2), .25), (74.3, dict(smile=.35, brow=1.6), .35), (75.2, dict(smile=.75, brow=2.2), .4)], blink=[72.20, 74.46, 76.1]))
    play, first, count = cast(SHOTS, VO)
    # (second, how much of the photo fits in the width: less = nearer, where her face is on the screen)
    CAM = dict(a=[(7.5, 1180, 540, 1240), (15., 1090, 540, 1240)], b=[(40., 1110, 540, 1220), (44.5, 1040, 540, 1220)], c=[(72., 1120, 540, 1130), (77.5, 1020, 540, 1120)])
    if __name__ == '__main__': report(SHOTS, play, count, first)

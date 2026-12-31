"""The last scene: she watches the year being written in the sky, turns to you, wishes you a happy new year, and winks. 13.5 seconds; second 0 = the first beat of the scene.
degrees: head (t, down, to the left of the picture, tilt) · look (t, to the right of the picture, up)      engine: ../../mandy-presents (branch claude/brave-wozniak-lb3za0)"""
import os, sys; sys.path.insert(0, os.environ.get('SERIES', os.path.dirname(os.path.abspath(__file__)) + '/../../mandy-series')); from base import *
OW, OH, DUR = 1920, 1080, 13.5
VO = dict(hny=('hny', 'Happy New Year!', 5.02, (.05, .98)), cal=('cal', 'New calendar, same wallets.', 7.42, (.05, 1.92)))
SKY = (-20, 16)
SHOTS = dict(a=dict(pic='b07', a=0., b=DUR, seed=77, still=.15, stare=1, say=[('hny', HP, 1, 1.05), ('cal', HP, 2, 1.)], breath=[.55, 4.45, 6.9],
    head=[(-1, -9, 12, 5), (0., -9, 12, 5), (.55, -10, 13, 4), (1.05, -10.5, 10, 4), (1.55, -10, 7, 3), (2.05, -11, 4, 2), (3.0, -9.5, 9, 5), (3.85, -9, 10, 5), (4.12, -11.5, 8, 3), (4.55, -8, 8, 3), (4.98, 0, 0, 0), (5.22, 2.5, .5, 2), (5.6, -1.8, 1, 3), (6.3, -.5, -1, 4), (7.35, 0, 0, 1), (7.75, 2, 2, 2), (8.3, .5, -1.5, -1), (8.85, 2, 1, 2), (9.25, 1.5, 1, 3),
          (9.72, -2.2, 1.4, 2), (10.02, 3.6, 0, 4.6), (10.5, .2, .6, 3), (11.6, -1.6, -1.2, -1), (12.5, -1.4, .8, 2), (13.5, -1.2, 1, 2)],
    nod=[(5.20, 2.2), (5.62, 1.6), (7.72, 1.8), (8.72, 2.2)],
    look=[(-1, *SKY), (.52, -23, 11), (1.02, -17, 12), (1.52, -11, 12), (2.02, -5, 12), (2.7, -19, 11), (3.3, -9, 13), (4.02, -4, 13), (4.80, 0, 0)],
    feel=[(-1, dict(smile=.28, brow=2.6, open=.0), .1), (.5, dict(smile=.42, brow=3.2), .4), (2.05, dict(smile=.70, open=.30, brow=3.4), .5), (3.4, dict(smile=.55, open=.10, brow=2.2), .6), (4.02, dict(smile=.95, open=.55, brow=3.8, squint=.12), .25), (4.85, dict(smile=.60, open=0, brow=2.4, squint=.05), .3), (6.05, dict(smile=.92, open=.50, squint=.30, brow=1.8), .4),
          (7.0, dict(smile=.45, open=0, squint=.05, brow=1.2), .3), (9.15, dict(smile=.28, smirk=.80, brow=.8, arch=.3), .35), (10.35, dict(smirk=.15, smile=.92, open=.58, squint=.32, brow=1.6, arch=0), .6)],
    blink=[.52, 2.72, 4.83, 7.30, 11.9], wink=(9.92, .17)))
play, first, count = cast(SHOTS, VO)
#           second, width of the window in points of the photo, where her face is on the screen
CAM = dict(a=[(0., 2560, 1405, 452), (4.0, 2440, 1400, 462), (4.98, 2400, 1396, 466), (10.6, 2240, 1384, 478), (13.5, 2200, 1380, 480)]); EASE = lambda k, i: False
if __name__ == '__main__': report(SHOTS, play, count, first)

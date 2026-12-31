"""OOZE, the end of the film: the studio goes purple for Ink, and Happy New Year. 120 beats a minute; the seconds are those of the film (27 to 36).
degrees: head (t, down, to the left of the picture, tilt) · look (t, to the right of the picture, up)"""
import os, sys; sys.path.insert(0, os.environ.get('SERIES', os.path.dirname(os.path.abspath(__file__)) + '/../../mandy-series')); from base import *
DUR = 36.
NE, YE = 'Purple for Ink. Blue for Base. Green for Robinhood.', 'Happy new year, detective. New calendar, same wallets.'
VO = dict(ink=('nets1', NE, 27.45, (.03, .90)), happy=('happy', 'Happy New Year!', 30.02, (.03, 1.26)), cal=('year', YE, 30.17, (1.56, 3.36)))
SHOTS = dict(
    a=dict(pic='b07', a=27., b=30., seed=23, still=.2, say=[('ink', HP, 1, 1.05)], head=[(26, 4, -4, -1), (27., 4, -4, -1), (27.52, -1.5, 3, 2), (28.10, 1.5, 3, 4), (28.70, 0, 0, 1), (29.30, -1, -2, 3), (30., 0, 0, 2)], nod=[(27.60, 2.0), (28.12, 2.0)],
           look=[(26, 0, -6), (27.26, 0, 0)], feel=[(26, dict(smile=.30, brow=1.0), .1), (27.4, dict(smile=.50, brow=2.6), .25), (28.3, dict(smile=.55, smirk=.45, arch=.5, brow=1.2), .3), (29.3, dict(smile=.75, brow=2.2, arch=0), .3)], blink=[27.22, 28.72]),
    b=dict(pic='b07', a=30., b=36., seed=42, still=.12, say=[('happy', HP, 0, 1.12), ('cal', HP, 1, 1.)], breath=[31.42], head=[(29, 0, 0, 2), (30., 0, 0, 2), (30.45, -2.5, 0, 0), (30.95, 2, 1, 4), (31.55, 0, -1, 1), (31.98, 1.5, 3, -1), (32.55, 0, 0, 1), (32.98, 2, -3, 3), (33.55, -.5, 0, 0), (34.0, -2.2, 1.2, 1), (34.30, 3.8, 0, 4.6), (34.80, .6, .6, 3.0), (36., 0, .4, 2.6)],
           nod=[(30.52, 2.4), (31.90, 1.8), (32.92, 2.0)], look=[(29, 0, 0)], feel=[(29, dict(smile=.80, brow=2.2), .1), (30.3, dict(smile=.90, brow=3.2), .2), (31.4, dict(smile=.55, brow=2.0), .3), (32.6, dict(smile=.42, smirk=.55, arch=.55, brow=1.4), .3), (33.9, dict(smile=.30, smirk=.75, brow=.8, arch=0), .35), (34.65, dict(smile=.92, open=.35, brow=2.0, squint=.15, smirk=.1), .5)], blink=[31.40, 33.52], wink=(34.18, .17)))
play, first, count = cast(SHOTS, VO)
CAM = dict(a=[(27., 1400, 540, 812), (30., 1290, 540, 806)], b=[(30., 1180, 540, 770), (36., 1290, 540, 772)])
if __name__ == '__main__': report(SHOTS, play, count, first)

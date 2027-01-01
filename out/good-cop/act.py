"""The good cop: Mandy in her blue hoodie, in GOOD COP, BAD COP. The engine of the series (../mandy-series, branch claude/brave-wozniak-lb3za0). 120 to the minute: a beat is half a second. She is sweet all the time, and that is what should worry you.
The suspect is where it is in acting.py: in front of her, low, a little to the right of the picture (WH).
degrees: head (t, down, to the left of the picture, tilt) · look (t, to the right of the picture, up)"""
import os, sys; sys.path.insert(0, os.environ.get('SERIES', os.path.dirname(os.path.abspath(__file__)) + '/../mandy-series')); from base import *
DUR = 35.5; HI = "Hi, I'm Mandy. Click me and I'll take you to the terminal."; WH, UP, CO = (13, -16), (0, 15), (30, -9)
# name: (recording, its words, second of the film − second of the recording, the piece that is used)
VO = dict(hi=('9e2bb91d', HI, .12, (.03, 1.00)), juice=('juice1', 'Juice?', 3.88, (.0, .76)), breath=('6ab71b75', 'Deep Ambient. Long chords, no drums. Breathe with me.', 9.23, (2.18, 3.10)), show=('68026558', 'Let me show you.', 18.32, (.02, .96)),
          oops=('oops1', 'Oops!', 21.14, (.0, .68)), found=('9af218b9', "Here's what I found. The details are on the screen.", 26.94, (.02, 1.02)), hi2=('9e2bb91d', HI, 32.42, (.03, 1.00)))
B7 = lambda a, b, **k: dict(pic='b07', a=a, b=b, **k)
SHOTS = dict(
    # hello! And this is my friend
    r1=B7(0., 2., seed=4, still=.1, say=[('hi', HP, 1, 1.08)], head=[(-1, 1, 3, -3), (.06, 1, 3, -3), (.44, -2, -1, 2), (.78, 2, -2, 4), (1.25, 0, 1, 3), (1.58, 4, -4, 5), (2., 3, -4, 5)], nod=[(.34, 1.8), (.74, 2.4)], look=[(-1, 0, 0), (1.22, 0, 0), (1.32, *WH), (1.74, *WH), (1.82, 0, 0)],
          feel=[(-1, dict(smile=.62, brow=2.2), .1), (.9, dict(smile=.85, brow=3.2, open=.4), .25)], blink=[1.28, 1.80]),
    # she really did bring juice
    r2=B7(3.5, 5., seed=9, still=.1, say=[('juice', HP, 0, 1.1)], head=[(2, 3, -3, 3), (3.56, 3, -3, 3), (3.95, -1, 0, -3), (4.35, 2, -2, -6), (5., 1, -2, -6)], nod=[(4.02, 2.6)], look=[(2, *WH), (4.42, *WH), (4.50, 0, 0)],
          feel=[(2, dict(smile=.55, brow=1.6), .1), (3.82, dict(smile=.72, brow=5.0), .14), (4.4, dict(smile=.95, brow=3.6, open=.4), .2)], blink=[3.60, 4.46, 4.72]),
    # in … and he takes more than she does
    r3=B7(11., 13.5, seed=14, still=.3, say=[('breath', HP, 1, 1.05)], head=[(10, 2, -2, 2), (11.15, 2, -2, 2), (11.55, 0, 1, 0), (12.05, 2, 0, 1), (12.75, -6, 0, 0), (13.05, -5, 0, 0), (13.30, 1, -3, 4), (13.5, 1, -3, 4)], nod=[(11.56, 2.0), (11.95, 1.6)], breath=[12.12], look=[(10, 0, 0), (11.14, 0, 0), (11.22, *WH), (12.0, *WH), (12.1, 0, 0), (13.12, *WH)],
          feel=[(10, dict(smile=.50, brow=1.8), .1), (12.05, dict(smile=.35, brow=3.4), .3), (13.15, dict(smile=.90, brow=3.0), .2)], eyes=[(12.16, 12.98, 'lr')], blink=[11.18]),
    # like this
    r4=B7(18., 20.5, seed=21, still=.2, say=[('show', HP, 0, 1.05)], head=[(17, 0, 2, 2), (18.05, 0, 2, 2), (18.5, 2, -1, -1), (19.0, 5, -4, 2), (19.42, 6, -5, 4), (19.56, 2, -4, 4), (20.0, 1, -1, 5), (20.5, 1, -1, 5)], nod=[(18.44, 1.8), (18.98, 2.2)], look=[(17, 0, 0), (18.20, 0, 0), (18.28, *WH), (19.62, *WH), (19.70, 0, 0)],
          feel=[(17, dict(smile=.55, brow=2.), .1), (18.9, dict(smile=.75, brow=1.2, squint=.10), .25), (19.50, dict(smile=.70, brow=5.5, squint=0., open=.3), .07), (19.95, dict(smile=1.0, brow=3.2, open=.5), .3)], blink=[18.24, 19.50, 19.90]),
    x2=B7(21., 22., seed=27, still=0., say=[('oops', HP, 0, 1.15)], head=[(20, 0, 4, -3), (21.05, 0, 4, -3), (21.35, 2, 0, 5), (21.7, -1, -3, 7), (22., -1, -3, 7)], nod=[(21.30, 2.6)], look=[(20, -26, 8), (21.06, -26, 8), (21.16, 0, 0), (21.62, 0, 0), (21.72, 26, 10)], feel=[(20, dict(smile=.6, brow=4.5), .1), (21.4, dict(smile=1.0, brow=3.6, open=.5), .15)], blink=[21.12]),
    # the lower half of the picture. So proud
    s2=B7(26.5, 31.5, seed=33, still=.15, say=[('found', HP, 1, 1.05)], head=[(25, 0, 2, 2), (26.9, 0, 2, 2), (27.2, -1, -1, -1), (27.7, 2, -2, 3), (28.1, -2, 0, 3), (28.9, -3, 1, 5), (29.6, 0, -1, -2), (30.3, -2, 0, -4), (30.9, 1, 0, -3), (31.5, 3, 0, -3)], nod=[(27.04, 1.8), (27.50, 2.6), (29.10, 2.4)],
          look=[(25, 0, 0), (26.60, 14, -10), (26.84, 0, 0), (28.02, 0, 0), (28.10, *UP), (30.92, *UP), (31.02, 0, 0)], feel=[(25, dict(smile=.65, brow=2.6), .1), (27.9, dict(smile=.90, brow=3.0, open=.4), .25), (29.4, dict(smile=1.0, brow=2.0, open=.6), .25), (30.6, dict(smile=.95, brow=3.6, open=0.), .3), (31.0, dict(smile=.80, smirk=.45, brow=.4, squint=.12), .3)], blink=[26.62, 28.06, 29.62, 30.96]),
    # and who are you?
    r5=B7(31.5, 34., seed=39, still=.15, say=[('hi2', HP, 2, 1.08)], head=[(30, 0, -2, 0), (31.7, 0, -2, 0), (32.3, 1, -9, 1), (32.74, 0, -8, 3), (33.08, 2, -9, 5), (33.6, 3, -10, 6), (34., 3, -10, 6)], nod=[(32.66, 1.8), (33.04, 2.4)], look=[(30, 0, 0), (31.80, 0, 0), (31.90, *CO)],
          feel=[(30, dict(smile=.80, brow=.8, squint=.10), .1), (32.0, dict(smile=.55, brow=4.0, squint=0.), .2), (33.2, dict(smile=1.0, brow=2.4, open=.5), .3)], blink=[31.84, 33.50]))
play, first, count = cast(SHOTS, VO)
# the camera: (second, px of the photo across the film, where her face is on the screen of 1080 × 1920)
CAM = dict(r1=[(0., 1090, 520, 640), (2., 1055, 520, 636)], r2=[(3.5, 1000, 520, 640), (5., 980, 520, 640)], r3=[(11., 1060, 500, 640), (13.5, 1000, 500, 636)], r4=[(18., 1040, 505, 640), (20.5, 930, 505, 640)], x2=[(21., 1100, 540, 660), (22., 1080, 540, 660)], s2=[(26.5, 1330, 540, 1400), (31.5, 1270, 540, 1400)], r5=[(31.5, 1060, 470, 690), (34., 1020, 470, 690)])
if __name__ == '__main__': report(SHOTS, play, count, first)

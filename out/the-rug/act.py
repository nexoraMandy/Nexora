"""The good cop in THE RUG: Mandy in her blue hoodie (../too-early/act.py says how this is read). She only wants it to be straight.
Where things are, in degrees from the lens (to the right of the picture, up): the rug WH (and when he lies, LY), the sock SO, the floor FL, where nobody else looks."""
import os, sys; sys.path.insert(0, os.environ.get('SERIES', os.path.dirname(os.path.abspath(__file__)) + '/../mandy-series')); from base import *
DUR = 38.; WH, LY, UPS, SO, FL = (12, -14), (-3, -18), (7, -11), (-13, -17), (4, -27)
VO = dict(soft=('soft1', 'Look at you! So soft.', .20, (.0, 2.34)), money=('money1', "So where's the money?", 13.7, (.0, 1.0)), sock=('sock1', 'I found a sock!', 16.3, (.0, .90)), crooked=('crooked1', "Hmm. It's crooked.", 23.15, (.04, 1.36)), there=('there1', 'There! Perfect.', 30.55, (.04, 1.26)))
B7 = lambda a, b, **k: dict(pic='b07', a=a, b=b, **k)
SHOTS = dict(
    # he falls asleep while she talks to him
    u1=B7(0., 3., seed=81, still=.1, say=[('soft', HP, 1, 1.05)], head=[(-1, 1, -3, 4), (.15, 1, -3, 4), (.6, -2, -2, 2), (1.0, 2, -3, 5), (1.24, 2, -2, 4), (1.34, -2, 0, 1), (1.9, 3, 2, -4), (2.4, 2, 2, -6), (3., 2, 2, -6)], nod=[(.58, 1.8), (1.98, 2.0), (2.16, 1.6)], look=[(-1, 0, 0), (.20, 0, 0), (.28, *WH), (1.20, *WH), (1.36, *LY), (2.36, *LY), (2.46, 0, 0)],
          feel=[(-1, dict(smile=.62, brow=2.4), .1), (.5, dict(smile=.80, brow=4.2), .15), (1.26, dict(smile=.35, brow=6.2, open=.3), .06), (1.55, dict(smile=.80, brow=4., open=0.), .25), (2.4, dict(smile=1., brow=2.6, open=.4), .2)], blink=[.24, 1.28, 2.41]),
    # she turns him round, and something does come out
    u2=B7(13.5, 17.5, seed=87, still=.1, say=[('money', HP, 0, 1.05), ('sock', HP, 1, 1.1)], head=[(12, 0, 2, -2), (13.6, 0, 2, -2), (14.1, 2, -2, 2), (14.72, 2, -3, 3), (14.95, 0, -1, 1), (15.3, 1, -3, 3), (15.6, 1, 0, -1), (15.9, 2, -2, 2), (16.08, 2, 1, -2), (16.5, -3, 2, -4), (16.95, 1, 1, -5), (17.5, -1, 1, -5)], nod=[(13.98, 1.6), (14.40, 2.0), (16.62, 1.8), (16.96, 2.8)],
          look=[(12, 0, 0), (14.28, 0, 0), (14.36, *WH), (14.80, *WH), (14.95, *UPS), (15.26, *UPS), (15.50, *LY), (15.76, *UPS), (15.80, *UPS), (16.05, *SO), (16.74, *SO), (16.84, 0, 0)], feel=[(12, dict(smile=.60, brow=2.2), .1), (14.6, dict(smile=.72, brow=1.2, squint=.12), .2), (15.5, dict(smile=.45, brow=3.4, squint=.05), .15), (16.06, dict(smile=.30, brow=6.2, open=.3, squint=0.), .06), (16.35, dict(smile=.95, brow=4.4, open=.4), .15), (17.1, dict(smile=1., brow=3., open=.5), .2)], blink=[13.62, 14.84, 16.08, 16.79]),
    # she sees something nobody else would
    u3=B7(23., 25., seed=93, still=.15, say=[('crooked', HP, 1, 1.05)], head=[(22, 0, 1, 2), (23.1, 0, 1, 2), (23.5, 6, 0, 5), (23.9, 7, -1, 10), (24.4, 6, 1, 7), (24.8, 2, 0, 3), (25., 2, 0, 3)], nod=[(23.40, 1.4), (24.18, 1.8)], look=[(22, 0, 0), (23.16, 0, 0), (23.28, *FL), (24.52, *FL), (24.64, 0, 0)], feel=[(22, dict(smile=.55, brow=1.6), .1), (23.3, dict(smile=.22, brow=.4, squint=.16), .15), (24.5, dict(smile=.78, brow=2.6, squint=0.), .2)], blink=[23.22, 24.58]),
    # much better
    u4=B7(30.5, 32., seed=99, still=.15, say=[('there', HP, 1, 1.1)], head=[(29, 7, 0, -4), (30.52, 7, 0, -4), (30.85, -1, 0, 2), (31.3, 2, -1, 4), (31.6, 0, 0, 6), (32., 0, 0, 6)], nod=[(30.72, 2.0), (31.36, 2.4)], look=[(29, *FL), (30.96, *FL), (31.06, 0, 0)], feel=[(29, dict(smile=.55, brow=2.4), .1), (30.9, dict(smile=.95, brow=3.6, open=.4), .2), (31.5, dict(smile=1., brow=2.6, open=.5), .2)], blink=[31.01, 31.72]))
play, first, count = cast(SHOTS, VO)
CAM = dict(u1=[(0., 1100, 520, 625), (3., 1050, 520, 620)], u2=[(13.5, 1060, 515, 600), (17.5, 1010, 520, 600)], u3=[(23., 1040, 530, 640), (25., 980, 530, 650)], u4=[(30.5, 1080, 520, 640), (32., 1040, 520, 635)])
if __name__ == '__main__': report(SHOTS, play, count, first)

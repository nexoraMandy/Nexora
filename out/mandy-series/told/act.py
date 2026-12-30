"""DID ANYBODY TELL YOU?: the dev sells and nobody says a word. 19 seconds.
degrees: head (t, down, to the left of the picture, tilt) · look (t, to the right of the picture, up)"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..'); from base import *
DUR = 19.
VO = dict(sold=('sold', 'Red flag: the dev sold.', .05, (.03, 1.62)), three=('uthree', 'Three minutes ago. Did anybody tell you?', 1.72, (.04, 2.45)), would=('uwould', 'I would have.', 5.06, (.02, .95)), night=('night', "It's late. Good. That's when the wallets move.", 6.42, (.03, 2.95)), sleep=('usleep', "And I don't sleep.", 14.66, (.04, 1.20)))
SHOTS = dict(
    a=dict(pic='b05', a=0., b=4., seed=101, still=.5, say=[('sold', HARD, 1, 1.05), ('three', HARD, 1, 1.05)], head=[(-1, 3, 2, -2), (0., 3, 2, -2), (.36, 4, 0, 0), (.78, 1, 1, 0), (1.24, 5, -1, 1), (1.75, 2, 1, 0), (2.08, 1, -2, -2), (2.42, 4, 0, 0), (2.95, 1, 2, 2), (3.34, 2, -3, -4), (3.78, 3, -1, -4), (4., 3, -1, -4)], nod=[(.32, 1.8), (1.26, 2.6), (2.36, 2.2), (3.30, 1.8), (3.80, 2.)],
           feel=[(-1, dict(brow=2., frown=-.3), .1), (.95, dict(squint=.24, frown=.2, brow=1.), .2), (1.70, dict(squint=.10, brow=1.6), .2), (2.72, dict(arch=.75, brow=2.6, squint=.06, frown=-.2), .22), (3.84, dict(arch=.85, squint=.22, brow=1.6), .15)], blink=[.70, 1.72, 2.68]),
    b=dict(pic='b04', a=5., b=6.25, seed=103, still=.35, say=[('would', HARD, 0, 1.05)], head=[(4, 1, 2, 2), (5., 1, 2, 2), (5.30, 0, -1, -1), (5.66, 4, 0, 0), (6.00, 2, -2, -3), (6.25, 2, -2, -3)], nod=[(5.62, 2.6)], feel=[(4, dict(brow=1.2, squint=.10), .1), (5.74, dict(smile=.25, smirk=.85, arch=.6, squint=.18), .2)], blink=[5.14]),
    c=dict(pic='b07', a=14.5, b=16.5, seed=107, still=.12, say=[('sleep', HP, 0, 1.)], head=[(13, 0, 0, 0), (14.5, 0, 0, 0), (14.92, -2, 1, 1), (15.32, 3, 0, 0), (15.75, 0, 0, 0), (16.12, 2.5, .4, 3.2), (16.5, .8, .4, 3.)], nod=[(15.30, 2.4)],
           feel=[(13, dict(brow=4.2, frown=-.3, squint=-.1), .1), (15.60, dict(brow=4.6, frown=-.35, squint=-.12), .15), (15.98, dict(smile=.45, smirk=.75, brow=1.4), .16)], blink=[], wink=(16.02, .15)))
play, first, count = cast(SHOTS, VO); REUSE = {}
CAM = dict(a=[(0., 1290, 604, 742), (1.749, 1230, 602, 744), (1.75, 1440, 610, 716), (4., 1370, 606, 720)], b=[(5., 1400, 540, 742), (6.25, 1340, 540, 744)], c=[(14.5, 1330, 540, 752), (15.499, 1400, 540, 750), (15.5, 1400, 540, 750), (16.5, 1440, 540, 748)])
if __name__ == '__main__': report(SHOTS, play, count, first)

"""GOOD MORNING (2/1/2027): ten seconds of Mandy's vlog. She wakes up in her room, raises the first coffee, the phone goes up to the roof at sunrise, and she leaves the rule of the day. 96 beats a minute (a beat = .625 s), 16 beats.
Four lines recorded for it (lines.py). degrees: head (t, down, to the left of the picture, tilt) · look (t, to the right of the picture, up)"""
import os, sys; sys.path.insert(0, os.environ.get('SERIES', os.path.dirname(os.path.abspath(__file__)) + '/../mandy-series')); from base import *
b_ = .625; DUR = 16 * b_; OW, OH, PAD = 1240, 2080, 80; T = lambda n: round(n * b_, 4)          # her pictures are larger than the film: the hand that holds the phone moves
# name: (recording, its words, second of the film − second of the recording, the piece that is used)
VO = dict(
    morn=('gm1', 'Good morning!', .47, (.03, .95)),
    block=('gblock2', "I've been up since the first block.", 2.62, (.03, 1.90)),
    rule=('grule2', 'Rule of the day: check the dev first.', 5.42, (.03, 2.50)),
    one=('gone1', 'Have a good one!', 8.40, (.03, 1.02)))
S_ = lambda a, b, **k: dict(pic='b07', a=T(a), b=T(b), **k)
SHOTS = dict(
    # 6:58 in the morning: she is not all awake yet
    a1=S_(0, 3, seed=4, still=.1, say=[('morn', HP, 0, 1.05)], head=[(-1, 5, 3, 4), (.30, 5, 3, 4), (.64, 0, -1, 2), (1.05, -2, 1, 0), (1.50, 1, -2, -2), (1.875, 0, -2, -2)], nod=[(.72, 2.4)], look=[(-1, 0, 0)],
          feel=[(-1, dict(smile=.25, lid=.38, brow=1.), .1), (.52, dict(smile=.78, lid=.10, brow=3.2), .25), (1.30, dict(smile=.55, lid=.14, brow=2.0, smirk=.3), .3)], blink=[.36, 1.44]),
    # the first coffee, raised to you
    a2=S_(3, 8, seed=9, still=.1, say=[('block', HP, 1, 1.05)], head=[(1, 0, 3, 2), (1.875, 0, 3, 2), (2.36, 2.5, 1, 3), (2.80, -1, -2, -2), (3.28, 2, 2, 2), (3.78, 0, -3, -2), (4.30, -1, 0, 1), (4.66, -5, 1, 0), (5.0, -6, 1, 0)], look=[(1, 0, 0), (4.46, 0, 0), (4.72, 2, 15), (5.0, 2, 17)], nod=[(2.92, 2.2), (3.80, 2.6)],
          feel=[(1, dict(smile=.55, brow=2.2, lid=.10), .1), (2.42, dict(smile=.88, brow=3.0, lid=.04), .2), (3.52, dict(smile=.50, smirk=.45, arch=.4, brow=2.0), .25), (4.44, dict(smile=.70, brow=3.6), .2)], blink=[2.60, 4.40]),
    # the roof, and the sun coming up: the rule of the day
    b1=S_(8, 13, seed=17, still=.1, say=[('rule', HP, 0, 1.05)], head=[(4, 1, -2, -2), (5.0, 1, -2, -2), (5.50, 0, 0, 0), (5.96, 2, 3, 2), (6.36, -1, 2, 3), (6.72, 3, -1, 0), (7.12, 0, -3, -2), (7.60, 3, 0, 1), (8.125, 1, 1, 2)], look=[(4, 0, 0), (6.24, *READ), (6.56, 0, 0)], nod=[(6.74, 2.6), (7.26, 2.2), (7.62, 2.8)],
          feel=[(4, dict(smile=.60, brow=2.4), .1), (5.60, dict(smile=.48, brow=3.2, arch=.4), .2), (6.68, dict(smile=.18, brow=1.4, squint=.08, arch=0.), .2), (7.72, dict(smile=.70, smirk=.4, brow=2.2, squint=0.), .25)], blink=[5.30, 6.22, 7.84]),
    b2=S_(13, 16, seed=23, still=.15, say=[('one', HP, 2, 1.05)], head=[(7, 0, 2, 2), (8.125, 0, 2, 2), (8.50, 2, -1, 0), (8.90, -1, -3, -3), (9.26, 0, 0, 1), (9.44, 3.5, .5, 4.5), (9.74, 1, .5, 4), (10.0, 0, 1, 3)], nod=[(8.50, 2.2), (8.88, 2.4)],
          feel=[(7, dict(smile=.70, brow=2.4), .1), (8.50, dict(smile=.95, brow=3.0), .2), (9.22, dict(smile=.90, smirk=.45, brow=1.6), .2)], blink=[8.30], wink=(9.34, .14)))
play, first, count = cast(SHOTS, VO)
# the phone: (second, px of the photo across the film, where her face is on the screen)
CAM = dict(a1=[(T(0), 1270, 540, 800), (T(3), 1225, 540, 800)], a2=[(T(3), 1070, 520, 800), (T(8), 1030, 520, 800)], b1=[(T(8), 1250, 540, 796), (T(13), 1200, 540, 796)], b2=[(T(13), 1060, 540, 800), (T(16), 1025, 540, 802)])
if __name__ == '__main__': report(SHOTS, play, count, first)

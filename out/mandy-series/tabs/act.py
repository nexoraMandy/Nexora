"""CLOSE THE TABS: seventeen windows for one token, or one message. 19 seconds.
degrees: head (t, down, to the left of the picture, tilt) · look (t, to the right of the picture, up)"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..'); from base import *
DUR = 19.
VO = dict(tabs=('utabs', 'How many tabs do you open for one token?', .10, (.04, 2.02)), close=('uclose', 'Close them.', 3.15, (.04, .85)), send=('tturn', 'Your turn. Send me any address.', 4.79, (.66, 1.60)), scan=('tscan', "If I didn't, I scan it right there.", 5.10, (.98, 2.28)),
          most=('tread', 'I read token after token. Most of them never make it.', 8.42, (1.80, 3.00)), name=('tname', "And if it's good, the signal goes out with your name on it.", 12.00, (.05, 2.72)))
SHOTS = dict(
    a=dict(pic='b07', a=0., b=4.75, seed=111, still=.12, say=[('tabs', HP, 1, 1.05), ('close', HP, 0, 1.05)], head=[(-1, 0, 0, 2), (0., 0, 0, 2), (.40, 2, 1, 0), (.86, -1, -2, -2), (1.30, 1, 2, 1), (1.74, 3, 0, 0), (2.14, 0, 1, 3), (2.55, 0, -2, 2), (2.92, 1, 0, 0), (3.32, 5, 0, 0), (3.70, 1, 1, 1), (4.15, -1, -1, 2), (4.75, 0, 0, 2)], nod=[(.52, 2.2), (1.70, 2.2), (3.36, 2.8)],
           look=[(-1, 0, 0), (2.10, 0, 0), (2.24, -17, 6), (2.44, 17, 2), (2.66, 15, -9), (2.86, 0, 0)],
           feel=[(-1, dict(smile=.35, brow=2.6), .1), (.70, dict(smile=.15, arch=.5, brow=2.2), .2), (2.16, dict(brow=3.8, frown=-.2, smile=.05), .16), (2.90, dict(squint=.20, brow=.4, frown=.15), .16), (3.74, dict(smile=.75, brow=2.4), .25)], blink=[.94, 2.88, 3.98]))
play, first, count = cast(SHOTS, VO)
# her in the film before this one (../bot), with the same words, somewhere else: name: (from, to, from there, photo)
REUSE = dict(ag=(4.75, 6., 46.70, 'b07'), ah=(12., 16., 56.50, 'b07'))
CAM = dict(a=[(0., 1250, 540, 744), (2.999, 1190, 540, 746), (3., 1090, 540, 752), (4.75, 1130, 540, 750)])
if __name__ == '__main__': report(SHOTS, play, count, first)

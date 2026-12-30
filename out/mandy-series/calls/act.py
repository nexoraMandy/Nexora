"""NOBODY CALLS BACK: everybody calls the top, and then the silence. 20 seconds.
degrees: head (t, down, to the left of the picture, tilt) · look (t, to the right of the picture, up)"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..'); from base import *
DUR = 20.
VO = dict(calls=('ucalls', 'Everybody calls the top. Nobody calls back.', .12, (.03, 2.20)), do=('uido', 'I do.', 6.20, (.18, .70)), sure=('tsure', 'It says how sure I am.', 7.55, (.03, 1.20)), dbl=('tdouble', 'If it doubles, I tell you.', 9.02, (.05, 1.25)),
          brk=('tbreak', 'And if something breaks, I tell you that too.', 11.52, (.05, 2.42)), see=('tsee', 'See you in the group.', 15.54, (.05, .90)))
SHOTS = dict(
    a=dict(pic='b04', a=0., b=3.25, seed=121, still=.35, say=[('calls', HARD, 1, 1.05)], head=[(-1, 1, -2, -1), (0., 1, -2, -1), (.36, -1, 2, 1), (.72, 2, 2, 2), (1.10, 3, -1, 0), (1.42, 0, -3, -2), (1.84, 4, 0, 0), (2.20, 2, 1, 1), (2.62, 1, 3, 3), (3.25, 2, 2, 3)], nod=[(.34, 2.), (1.04, 2.4), (1.40, 1.8), (1.92, 2.6)],
           look=[(-1, 0, 0), (2.26, 0, 0), (2.42, 13, 8), (2.98, 0, 0)], feel=[(-1, dict(brow=1.4, arch=.4), .1), (1.22, dict(squint=.18, arch=.7, brow=.8), .2), (2.24, dict(arch=.6, smirk=.4, squint=.10, brow=1.6), .25)], blink=[1.24, 2.40]),
    b=dict(pic='b05', a=6.25, b=7.5, seed=127, still=.5, say=[('do', HP, 0, 1.1)], head=[(5, 1, 0, 0), (6.25, 1, 0, 0), (6.44, -1, 0, 0), (6.74, 5, 0, 0), (7.06, 1, -1, -3), (7.5, 1, -1, -3)], nod=[(6.72, 2.8)], feel=[(5, dict(brow=2., smile=.15), .1), (6.84, dict(smile=.45, smirk=.7, brow=1.8), .2)], blink=[7.10]))
play, first, count = cast(SHOTS, VO)
REUSE = dict(ae=(11.5, 14., 35.50, 'b04'), aj=(15.5, 17.5, 65., 'b07'))
CAM = dict(a=[(0., 1300, 540, 742), (1.249, 1250, 540, 744), (1.25, 1120, 540, 750), (3.25, 1080, 540, 752)], b=[(6.25, 1310, 602, 752), (7.5, 1250, 600, 756)])
if __name__ == '__main__': report(SHOTS, play, count, first)

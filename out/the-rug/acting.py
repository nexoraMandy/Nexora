"""The bad cop in THE RUG: the detective of the MANDY FILES (../good-cop/eps/badcop.py). She has seen everything, except what she is standing on.
The rug stands where the whale was (WH) or lies in the middle (LY); his lawyer is at the left (CO); the floor is FL."""
import os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/../good-cop/eps'); import badcop; HARD, ODD = badcop.HARD, badcop.ODD; WH, LY, CO, FL = (8, -12), (-2, -17), (-14, -13), (2, -27)
VO = {'low': ('6a3a9466', 'Low lights, slow bass, nothing to worry about.', 3.50, (.0, 2.72)), 'never': ('d54c0ecc', 'The dev never sold. Not one cent.', 9.30, (.0, 1.10)), 'had': ('hadyou1', "He didn't have to. He had you.", 10.90, (.0, 2.33)), 'no': ('no1', 'No.', 20.50, (.0, .32)), 'nobody': ('nobody1', 'Nobody leaves this room.', 21.20, (.0, 1.30)), 'dont': ('dont1', "Don't.", 26.95, (.0, .45)), 'stood': ('standing1', 'I was standing on that.', 33.80, (.0, 1.34))}
SHOTS = {
    # he may sleep. She is in no hurry
    'un1': dict(a=3., b=6.5, seed=321, still=.64, say=[('low', HARD, 1, .95)], head=[(2, 4, 1, 0), (3.3, 4, 1, 0), (3.8, 2, 2, -2), (4.5, 3, -1, 1), (5.2, 4, 1, 0), (5.9, 3, -2, 2), (6.8, 3, -2, 2)], nod=[(3.82, 1.6), (4.66, 1.8), (5.72, 2.2)], look=[(2, *LY), (5.92, *LY), (6.00, 0, 0)], feel=[(2, dict(squint=.25), .2), (4.4, dict(squint=.35, smirk=.12), .3), (5.9, dict(squint=.48, smirk=.25), .25)], blink=[3.22, 4.92, 5.96]),
    # she knows how it was done
    'un2': dict(a=9., b=13.5, seed=322, still=.60, say=[('never', HARD, 0, .95), ('had', HARD, 2, .95)], head=[(8, 3, 0, 1), (9.2, 3, 0, 1), (9.7, 1, 1, -1), (10.3, 3, -1, 1), (11.0, 2, 2, -2), (11.7, 2, 0, 0), (12.5, 1, -1, 2), (13.0, 4, -2, 2), (13.8, 4, -2, 2)], nod=[(9.70, 1.6), (10.20, 2.0), (11.36, 1.6), (12.66, 1.8), (13.02, 2.6)], look=[(8, 0, 0), (10.42, 0, 0), (10.50, *WH)], feel=[(8, dict(squint=.22, arch=.15), .2), (10.4, dict(squint=.35, arch=0), .25), (11.8, dict(squint=.20, arch=.35), .25), (12.9, dict(squint=.52, smirk=.30, arch=0), .2)], blink=[9.12, 10.46, 12.2]),
    # his lawyer. No
    'un3': dict(a=19., b=23., seed=323, still=.66, say=[('no', HARD, 1, .9), ('nobody', HARD, 2, .95)], head=[(18, 3, -1, 1), (19.3, 3, -1, 1), (19.75, 3, 5, -2), (20.5, 3, 5, -2), (20.9, 2, 3, -1), (21.3, 2, -1, 1), (21.9, 3, -3, 2), (22.5, 2, 0, 1), (23.3, 2, 0, 1)], nod=[(20.56, 2.0), (21.50, 1.8), (22.26, 2.2)], look=[(18, *WH), (19.24, *WH), (19.34, *CO), (20.86, *CO), (20.94, 0, 0), (21.16, 0, 0), (21.24, *WH), (22.00, *WH), (22.08, *CO), (22.46, *CO), (22.54, 0, 0)],
                feel=[(18, dict(squint=.30), .2), (19.4, dict(squint=.02, arch=.55), .15), (20.2, dict(squint=.30, arch=.30, press=.35), .2), (20.9, dict(squint=.35, press=.1, arch=.1), .2), (21.9, dict(squint=.50, press=0, arch=0), .25)], blink=[19.29, 20.10, 20.90, 22.50]),
    # she looks down. She has understood
    'un4': dict(a=26.5, b=28., seed=324, still=.74, say=[('dont', HARD, 0, .95)], head=[(25, 2, 0, 1), (26.56, 2, 0, 1), (26.80, 7, 0, 1), (26.98, 6, 0, 1), (27.15, 1, 0, 0), (27.6, 2, 0, 1), (28.3, 2, 0, 1)], look=[(25, 0, 0), (26.56, 0, 0), (26.66, *FL), (26.94, *FL), (27.02, 0, 0)], feel=[(25, dict(squint=.25), .1), (26.7, dict(squint=.02, arch=.5), .1), (27.05, dict(squint=.50, press=.1, arch=0), .12), (27.4, dict(squint=.30, press=.35, arch=.2), .2)], blink=[26.98]),
    # and not one muscle
    'un5': dict(a=28.5, b=29.5, seed=325, still=.95, say=[], mum=1, head=[(28, 2, 0, 1), (30, 2, 0, 1)], look=[(28, 0, 0)], feel=[(28, dict(squint=.28, press=.35, arch=.25), .1)], blink=[])}
badcop.dress(SHOTS)
if __name__ == '__main__': badcop.main(sys.modules['__main__'], sys.argv[1:])

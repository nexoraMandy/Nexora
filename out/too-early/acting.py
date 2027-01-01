"""The bad cop in TOO EARLY: the detective of the MANDY FILES; the score that ../mandy-3d/perform.py plays (../good-cop/eps/badcop.py). 120 to the minute. Nobody has ever answered her so fast, and she does not care for it.
The toaster is where the whale was (WH); the toast comes up to her chin (BR); the lawyer is at the left (CO)."""
import os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/../good-cop/eps'); import badcop; HARD, ODD = badcop.HARD, badcop.ODD; WH, BR, CO = (6, -15), (5, -9), (-16, -15)
VO = {'where': ('where1', 'Where were you last night?', 5.08, (.05, .42)), 'done': ('notdone1', "I wasn't finished.", 6.22, (.0, .93)), 'flag': ('c2b78348', 'Red flag: the dev sold.', 10.22, (.0, 1.55)), 'earlier': ('earlier1', 'You sold one second earlier.', 12.2, (.0, 1.74)), 'ask': ('ask1', "I didn't ask anything.", 24.3, (.0, 1.05)), 'confess': ('confess1', 'That was the confession.', 27.85, (.0, 1.12))}
SHOTS = {
    # she gets two words out
    'tn1': dict(a=4.5, b=8., seed=301, still=.60, say=[('where', HARD, 1, .95), ('done', HARD, 0, .95)], head=[(3, 3, 2, -2), (4.6, 3, 2, -2), (5.1, 1, 1, 0), (5.5, 2, -1, 1), (5.62, 0, -1, 1), (6.1, 2, -2, 2), (6.7, 2, 0, 0), (7.26, 2, -1, 1), (7.40, 0, -1, 2), (8.3, 1, -2, 3)], nod=[(5.28, 1.6), (6.70, 2.2)], look=[(3, *WH), (5.52, *WH), (5.58, *BR), (6.12, *BR), (6.20, *WH), (7.27, *WH), (7.33, *BR), (7.70, *BR), (7.77, 0, 0)],
                feel=[(3, dict(squint=.25), .2), (5.52, dict(squint=.02, arch=.45), .08), (6.15, dict(squint=.48, press=.15, arch=0), .2), (7.27, dict(squint=.02, arch=.55), .08), (7.7, dict(squint=.35, press=.35, arch=.3), .2)], blink=[4.72, 5.56, 7.31]),
    # the case
    'tn2': dict(a=10., b=15., seed=302, still=.60, say=[('flag', HARD, 1, .95), ('earlier', HARD, 2, .95)], head=[(9, 3, -2, 1), (10.2, 3, -2, 1), (10.7, 1, 1, -1), (11.4, 3, 0, 1), (12.2, 2, 2, -2), (12.9, 1, 0, 0), (13.6, 3, -2, 2), (14.0, 3, -2, 2), (14.14, 1, -2, 2), (15.3, 2, -3, 3)], nod=[(10.60, 1.8), (11.44, 2.2), (12.60, 1.6), (13.70, 2.0)], look=[(9, 0, 0), (11.70, 0, 0), (11.78, *WH), (14.01, *WH), (14.07, *BR), (14.62, *BR), (14.70, 0, 0)],
                feel=[(9, dict(squint=.22), .2), (11.3, dict(squint=.40, smirk=.10), .25), (12.8, dict(squint=.28, arch=.25), .25), (13.7, dict(squint=.45, smirk=.25, arch=0), .2), (14.02, dict(squint=.02, arch=.5, smirk=0), .08), (14.66, dict(squint=.45, press=.45), .2)], blink=[10.12, 11.74, 14.05, 14.66]),
    # not a word. She does not even blink
    'tn3': dict(a=19.5, b=21.5, seed=303, still=.80, say=[], mum=1, head=[(18, 2, -1, 1), (19.7, 2, -1, 1), (21.5, 4, 0, 1), (22, 4, 0, 1)], look=[(18, *WH)], feel=[(18, dict(squint=.20), .2), (20.0, dict(squint=.50, press=.2), .8)], blink=[]),
    # and it comes up by itself
    'tn4': dict(a=22.5, b=25.5, seed=304, still=.70, say=[('ask', HARD, 2, .95)], head=[(21, 4, 0, 1), (22.9, 4, 0, 1), (24.05, 1, 0, 1), (24.5, 2, 2, -2), (25.0, 2, 0, 1), (25.8, 2, -1, 3)], nod=[(24.72, 2.0), (25.02, 1.6)], look=[(21, *WH), (22.90, *WH), (23.1, 6, -13), (23.5, 5, -11), (23.9, *BR), (25.12, *BR), (25.20, 0, 0)],
                feel=[(21, dict(squint=.50, press=.2), .1), (23.2, dict(squint=.30, arch=.25, press=.1), .5), (24.1, dict(squint=.12, arch=.45, press=0), .25), (25.1, dict(squint=.30, smirk=.35, arch=.35), .25)], blink=[24.08, 25.16]),
    # the evidence has a bite in it
    'tn5': dict(a=27.5, b=29.5, seed=305, still=.66, say=[('confess', HARD, 1, .95)], head=[(26, 2, -1, 0), (27.7, 2, -1, 0), (28.1, 1, 1, -1), (28.7, 3, -1, 2), (29.0, 2, -2, 3), (29.8, 2, -2, 3)], nod=[(28.12, 1.6), (28.62, 2.2)], look=[(26, *BR), (28.92, *BR), (29.00, 0, 0)], feel=[(26, dict(squint=.05, arch=.4), .1), (28.0, dict(squint=.35, press=.1, arch=.1), .25), (28.98, dict(squint=.15, arch=.8, press=.4), .2)], blink=[27.66, 28.96])}
badcop.dress(SHOTS)
if __name__ == '__main__': badcop.main(sys.modules['__main__'], sys.argv[1:])

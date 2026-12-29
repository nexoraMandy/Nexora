"""MY ROOM: what she looks at, what she feels, what she says. 120 to the minute: a beat is half a second = 30 pictures; every cut, every lamp and every colour falls on one.
Four official pictures of her: b07 (hands in the pockets), b12 (the open hand), b05 (the finger up), b04 (the arms crossed). The engine is ../mandy-presents (ACT = this folder).
degrees: head (t, down, to the left of the picture, tilt) · look (t, to the right of the picture, up)"""
import os, sys, numpy as np
sys.path.insert(0, os.environ['KIT3']); import perform as P
FPS, B, DUR, OH = 60, .5, 20., 1920; SATIN = LEAN = 1; HP = 'happy:.5,neutral:.5'; HARD = 'neutral:.6,contempt:.4'
SH, LI, NE, BA = 'Projects. Wallets. Everything I find, I show you here.', 'And when something matters... the lights change.', 'Purple for Ink. Blue for Base. Green for Robinhood.', "Come back anytime. I'll leave the light on."
# line: recording, its words, second of the video − second of the recording, the part that is used (one recording is cut where she breathes, so that each part falls on its beat)
VO = {'room': ('room1', 'Welcome to my room.', .35, (.04, 1.08)), 'proj': ('show1', SH, 2.40, (.05, .72)), 'wall': ('show1', SH, 2.58, (.86, 1.48)), 'every': ('show1', SH, 2.55, (1.58, 3.72)),
      'when': ('lights1', LI, 6.60, (.02, 1.40)), 'change': ('lights1', LI, 6.30, (1.95, 3.16)), 'ink': ('nets1', NE, 9.40, (.03, .90)), 'base': ('nets1', NE, 9.49, (.94, 1.79)), 'rh': ('nets1', NE, 9.63, (1.80, 2.98)),
      'sold': ('sold', 'Red flag: the dev sold.', 12.45, (.03, 1.66)), 'money': ('money', 'Open one and follow the money.', 14.45, (.775, 1.72)), 'back': ('back1', BA, 17.08, (.03, .96)), 'light': ('back1', BA, 17.05, (1.08, 2.12))}
HANDY = (-18, -7)                                                               # what floats over her palm, seen from her eyes
SHOTS = {
    # the lamps go on: she lifts her head, and there you are
    'ra': dict(pic='b07', a=0., b=2., seed=4, still=.25, say=[('room', HP, 1, 1.)], breath=[], head=[(-1, 7, -3, -1), (.10, 7, -3, -1), (.55, -1.5, 1, 1), (1.20, 1.5, 3, 4), (2., 0, 1, 3)], nod=[(1.10, 2.0)], look=[(-1, 0, -6), (.30, 0, 0)],
               feel=[(-1, dict(smile=.20, brow=.6), .1), (.45, dict(smile=.40, brow=2.4), .3), (1.25, dict(smile=.62, smirk=.2, brow=1.2), .4)], blink=[.22]),
    # a project, a wallet, both on the shelf
    'rb': dict(pic='b12', a=2., b=6.5, seed=11, still=.15, say=[('proj', HP, 0, 1.), ('wall', HP, 1, 1.), ('every', HP, 2, 1.)], breath=[4.08],
               head=[(1, 3, 6, -2), (2.1, 3, 6, -2), (2.50, 4, 9, -2), (3.12, 0, 3, 1), (3.52, 4, 9, -2), (4.15, -1, 1, 1), (4.85, 1, -3, 4), (5.45, 3, 8, -2), (5.95, -1, 1, 3), (6.5, 0, 0, 3)], nod=[(2.62, 2.0), (3.62, 2.0), (4.62, 1.6), (5.92, 2.2)],
               look=[(1, *HANDY), (3.02, 0, 0), (3.44, *HANDY), (4.10, 0, 0), (5.40, *HANDY), (5.84, 0, 0)],
               feel=[(1, dict(smile=.40, brow=1.4), .1), (3.05, dict(smile=.45, brow=2.6), .3), (3.5, dict(smile=.35, brow=1.2, arch=.4), .3), (4.2, dict(smile=.40, brow=2.0, arch=0), .3), (5.9, dict(smile=.65, brow=1.6, smirk=.2), .3)], blink=[3.03, 4.11, 5.41]),
    # the lamps go off; the ring; three colours
    'rc': dict(pic='b07', a=6.5, b=12.5, seed=23, still=.2, say=[('when', HP, 1, .9), ('change', HP, 0, 1.), ('ink', HP, 1, 1.), ('base', HP, 2, 1.), ('rh', HP, 0, 1.)], breath=[8.18],
               head=[(5, 1, -3, 2), (6.55, 1, -3, 2), (7.35, 3, 1, -1), (7.95, 1, 2, 0), (8.45, 3, 0, 0), (9.02, -2, 0, 0), (9.50, 0, 5, 2), (10.0, 1, 4, 3), (10.50, 0, -5, -2), (11.0, 1, -4, -3), (11.50, -1.5, 0, 0), (12.5, .5, 1, 3)], nod=[(7.42, 1.8), (9.02, 2.2), (10.08, 1.8), (10.95, 1.8), (11.95, 2.0)],
               look=[(5, 0, 0)], feel=[(5, dict(smile=.30, brow=1.2), .1), (7.3, dict(smile=.12, squint=.22, arch=.5, brow=.6), .3), (8.05, dict(smile=.18, smirk=.45, arch=.6, squint=.15), .3), (9.0, dict(smile=.45, brow=2.8, arch=0, squint=0), .25), (9.6, dict(smile=.50, brow=1.6), .3), (11.5, dict(smile=.70, brow=2.2, smirk=.15), .3)], blink=[8.02, 9.52, 10.52]),
    # one finger up, and no smile
    'rd': dict(pic='b05', a=12.5, b=14.5, seed=31, still=.5, stare=True, say=[('sold', HARD, 1, 1.)], breath=[], head=[(11, 2, 2, -2), (12.5, 2, 2, -2), (12.86, 4, 0, 0), (13.25, 1, 1, 0), (13.72, 5, -1, 1), (14.5, 3, 1, 0)], nod=[(12.80, 1.8), (13.72, 2.4)], look=[(11, 0, 0)],
               feel=[(11, dict(brow=2.0, frown=-.30), .1), (13.2, dict(squint=.20, frown=-.15, brow=1.4), .25), (13.95, dict(arch=.55, frown=-.2, brow=1.8, squint=.24), .3)], blink=[13.16]),
    # the room of the files: cold (the owner, 27/12/2026: "quero manter o aspecto mais frio e ameaçador da Mandy files")
    're': dict(pic='b04', a=14.5, b=17., seed=17, still=.55, stare=True, cold=1., say=[('money', HARD, 2, .8)], breath=[], head=[(13, 4, 7, -2), (14.5, 4, 7, -2), (15.20, 3.5, 1, 0), (15.85, 5, -1, 2), (16.5, 5, -3, 3), (17., 5, -3, 3)], nod=[(15.82, 1.4)], look=[(13, 12, -2), (15.02, 0, 0)],
               feel=[(13, dict(squint=.20), .1), (15.1, dict(squint=.30, arch=.35), .3), (16.1, dict(squint=.30, smirk=.55, arch=.55), .4)], blink=[15.03]),
    # home again; the last lamp is the sign
    'rf': dict(pic='b07', a=17., b=20., seed=42, still=.2, stare=1, say=[('back', HP, 2, 1.), ('light', HP, 1, 1.)], breath=[18.10], head=[(16, 1, -4, 0), (17.02, 1, -4, 0), (17.55, -1, 1, 2), (18.0, 1, 0, 3), (18.45, 0, -2, -2), (18.90, -2.2, 1.2, 1), (19.20, 3.6, 0, 4.4), (19.62, .6, .6, 3.2), (20., .4, .4, 3.)],
               nod=[(17.62, 1.8), (18.42, 1.8)], look=[(16, 0, 0)], feel=[(16, dict(smile=.45, brow=1.8), .1), (18.0, dict(smile=.40, brow=2.4), .3), (18.85, dict(smile=.24, smirk=.75, brow=.8), .35), (19.55, dict(smile=.72, smirk=.2, brow=1.4), .5)], blink=[17.12], wink=(19.10, .17))}
for S in SHOTS.values(): S.update(rig='N', mum=1, seal=float(os.environ.get('SEAL', 1)), cold=S.get('cold', 0.), idle=('neutral', S['seed'] % 4))
KEYS = ('dp', 'dy', 'dr', 'ax', 'ay', 'smile', 'brow', 'kl', 'kr', 'sq', 'arch')
frame = lambda S, f: {**{k: float(S[k][f]) for k in KEYS}, 'E': S['E'][f]}
play = lambda k: P.play({x: v for x, v in SHOTS[k].items() if x != 'pic'}, VO)
first = lambda k: int(round(SHOTS[k]['a'] * FPS)); count = lambda k: int(round((SHOTS[k]['b'] - SHOTS[k]['a']) * FPS))
# the camera: (second, px of the photo to one of the screen × 1080, where her face is on the screen)
CAM = dict(ra=[(0., 1660, 540, 772), (2., 1540, 540, 776)], rb=[(2., 1440, 742, 772), (6.5, 1370, 748, 770)], rc=[(6.5, 1500, 540, 778), (8.0, 1400, 540, 786), (8.96, 1390, 540, 788), (9.7, 1600, 540, 790), (12.5, 1520, 540, 790)],
           rd=[(12.5, 1600, 640, 772), (14.5, 1500, 646, 776)], re=[(14.5, 1680, 540, 740), (17., 1560, 540, 746)], rf=[(17., 1540, 540, 774), (20., 1620, 540, 772)])                      # close, always (the owner, 29/12/2026): her face, little body
EASE = lambda k, i: k == 'rc' and i == 2
HAND = dict(rb=[(2., 2), (2.34, 2), (2.52, -6), (2.90, 3), (3.36, 2), (3.52, -6), (3.90, 3), (4.7, 0), (5.36, 1), (5.56, -7), (5.95, 7), (6.5, 1)], rd=[(12.5, 0), (12.60, 1), (12.80, -6), (12.98, 1), (13.4, 0), (13.72, -6), (14.0, 0), (14.5, 0)])
FORE = dict(rb=[(2., .4), (2.52, -1.4), (2.95, .8), (3.52, -1.4), (3.95, .8), (4.7, 0), (5.56, -1.8), (6.0, 2.0), (6.5, .4)], rd=[(12.5, 0), (12.80, -1.1), (13.0, .2), (13.72, -1.1), (14.05, 0), (14.5, 0)])
if __name__ == '__main__':
    for k in sys.argv[1:] or SHOTS:
        S = play(k); print(k, SHOTS[k]['pic'], first(k), count(k), 'jaw %.3f' % max(S['E'][f, 19, 1] - S['E'][f, 20, 1] for f in range(count(k))), 'talk', round(float(np.max(S['talk'])), 2))

"""DOES ANYBODY ELSE HEAR JAZZ? Twenty seconds with bumpers: she talks, the picture cuts dead to somewhere else, one second of fast jazz, a line in another tone, and back as if nothing had happened.
120 to the minute: a beat is half a second = 30 pictures; every cut falls on one. Two pictures of her: b07 (the room) and b04 (the MANDY FILES). The engine is ../mandy-presents (ACT = this folder).
degrees: head (t, down, to the left of the picture, tilt) · look (t, to the right of the picture, up)
THE RULE OF THE OWNER (29/12/2026): "a Mandy sempre tenha que ficar mais pra frente… um close bem fechado", because in the pictures the body does not move. So CAM never goes above 1700 here, and LEAN moves the whole of her with her head."""
import os, sys, numpy as np
sys.path.insert(0, os.environ['KIT3']); import perform as P
FPS, B, DUR, OH = 60, .5, 20., 1920; SATIN = LEAN = 1; HP = 'happy:.5,neutral:.5'; ODD = 'neutral:.6,surprise:.4'; HARD = 'neutral:.6,contempt:.4'; BK = "Back already? Let's find something interesting."
# line: recording, its words, second of the video − second of the recording, the part that is used
VO = {'room': ('room1', 'Welcome to my room.', .12, (.04, 1.08)), 'back': ('backal', BK, 1.92, (.03, .74)), 'long': ('long1', 'This dev is in it for the long term!', 3.10, (.05, 1.75)), 'sec': ('sec1', 'Nineteen seconds.', 5.83, (.05, 1.14)),
      'group': ('group1', 'Great community, though!', 7.77, (.03, 1.24)), 'jazz': ('jazz2', 'Does anybody else hear... jazz?', 11.79, (.02, 2.05)), 'no': ('no2', 'No.', 14.30, (.04, .62)), 'found': ('found', "Here's what I found. The details are on the screen.", 15.52, (.02, 1.)) }
SIDE = (36, 4)                                                                  # where the music seems to come from, and where the saxophone stands
SHOTS = {
    # hello
    'ra': dict(pic='b07', a=0., b=1.5, seed=4, still=.1, say=[('room', HP, 1, 1.)], breath=[], head=[(-1, 2, -3, -2), (.05, 2, -3, -2), (.42, -2, 1, 2), (.95, 1.5, 3, 5), (1.5, 0, 2, 4)], nod=[(.86, 2.2)], look=[(-1, 0, 0)],
               feel=[(-1, dict(smile=.55, brow=2.0), .1), (1.0, dict(smile=.72, smirk=.15, brow=1.4), .3)], blink=[.12]),
    # the other one: arms crossed, not pleased to see you
    'fa': dict(pic='b04', a=1.5, b=3., seed=17, still=.5, stare=True, cold=1., say=[('back', HARD, 2, .8)], breath=[], head=[(0, 5, 5, -2), (1.5, 5, 5, -2), (1.98, 4, 1, 1), (2.42, 5, -1, 3), (3., 5, -2, 4)], nod=[(2.30, 1.2)], look=[(0, 0, 0)],
               feel=[(0, dict(squint=.25, arch=.2), .1), (2.0, dict(squint=.28, arch=.75), .25), (2.5, dict(squint=.32, arch=.6, smirk=.35), .3)], blink=[1.95]),
    # so happy for this dev; and the smile stays on
    'rb': dict(pic='b07', a=3., b=5.5, seed=11, still=0., say=[('long', HP, 1, 1.05)], breath=[], head=[(2, 1, -4, 0), (3.05, 1, -4, 0), (3.45, -2.5, 2, 3), (3.98, 0, -3, -2), (4.30, -3, 1, 2), (4.75, 1.5, 3, 5), (5.5, 1.0, 2.6, 5)], nod=[(3.48, 2.4), (4.22, 2.6), (4.52, 2.8)], look=[(2, 0, 0)],
               feel=[(2, dict(smile=.60, brow=2.2), .1), (4.1, dict(smile=.70, brow=3.4), .25), (4.75, dict(smile=.95, brow=3.0), .25)], blink=[3.02, 4.86]),
    'fb': dict(pic='b04', a=5.5, b=7., seed=23, still=.7, stare=True, cold=1., say=[('sec', HARD, 1, .85)], breath=[], head=[(4, 5, 0, 0), (5.5, 5, 0, 0), (6.1, 4, 0, -1), (6.6, 6, 0, -1), (7., 6, 0, -1)], nod=[(6.46, 1.6)], look=[(4, 0, 0)],
               feel=[(4, dict(squint=.25), .1), (6.4, dict(squint=.34, arch=.35), .3)], blink=[5.72]),
    # exactly the same smile. A blink. Another. Anyway!
    'rc': dict(pic='b07', a=7., b=9., seed=11, still=.3, stare=True, say=[('group', HP, 0, 1.05)], breath=[7.42], head=[(6, 1.0, 2.6, 5), (7.45, 1.0, 2.6, 5), (7.80, -1, 0, 0), (8.05, -3, -3, -3), (8.45, 0, 1, 2), (8.80, -2, 3, 5), (9., -1, 3, 5)], nod=[(7.92, 2.4), (8.30, 2.2), (8.70, 2.0)],
               look=[(6, 0, 0), (7.34, -13, 2), (7.66, 0, 0)], feel=[(6, dict(smile=.95, brow=3.0), .1), (7.5, dict(smile=.55, brow=1.6), .2), (7.85, dict(smile=.72, brow=3.4), .2), (8.75, dict(smile=.90, brow=2.4), .2)], blink=[7.12, 7.36]),
    # wait. She heard it too
    'rd': dict(pic='b07', a=11.5, b=14., seed=31, still=.25, stare=True, say=[('jazz', ODD, 0, 1.)], breath=[], head=[(10, 1, 3, 4), (11.55, 1, 3, 4), (11.98, 2, -2, -1), (12.45, 1, -3, -3), (12.85, 2, -6, -6), (13.22, 1, -5, -6), (13.55, -1, -1, -2), (14., 0, 0, -3)], nod=[(12.02, 1.4), (12.62, 1.6)],
               look=[(10, 0, 0), (11.60, *SIDE), (12.02, 0, 0), (12.72, *SIDE), (13.20, 0, 0)], feel=[(10, dict(smile=.60, brow=1.6), .1), (11.62, dict(smile=.10, brow=.4, squint=.12, arch=.4), .22), (12.75, dict(smile=0., squint=.20, arch=.7, brow=.2), .25), (13.25, dict(squint=0., arch=.2, brow=3.2, smile=.04), .22)], blink=[11.58, 13.18]),
    'fc': dict(pic='b04', a=14., b=15., seed=41, still=.8, stare=True, cold=1., say=[('no', HARD, 1, .9)], breath=[], head=[(13, 5, 0, 0), (14.05, 5, 0, 0), (14.40, 5, -2.2, 0), (14.60, 5, 2.0, 0), (14.82, 5, 0, 0), (15., 5, 0, 0)], nod=[], look=[(13, 0, 0)],
               feel=[(13, dict(squint=.34), .1), (14.35, dict(squint=.40, arch=.2), .2)], blink=[]),
    # she does not believe her; and the world changes at every word
    're': dict(pic='b07', a=15., b=16.5, seed=53, still=.4, stare=True, say=[('found', HP, 1, 1.)], breath=[], head=[(14, 1, 0, -3), (15.10, 1, 0, -3), (15.45, 3, 0, 0), (15.70, -1, 2, 2), (16.12, -1, -2, 1), (16.5, 1, -1, 3)], nod=[(15.66, 1.8), (16.12, 2.2)], look=[(14, 0, 0)],
               feel=[(14, dict(brow=1.8, smile=.05), .1), (15.18, dict(squint=.26, arch=.8, smile=.05, brow=.4), .2), (15.55, dict(squint=0., arch=.2, smile=.50, brow=2.4), .2)], blink=[15.12]),
    # they look at each other
    'rf': dict(pic='b07', a=18., b=19., seed=61, still=.2, stare=True, say=[], breath=[], head=[(17, 1, -9, -3), (18.0, 1, -9, -3), (18.34, 2, -9, -4), (18.62, 1, 1, 2), (19., 1, 1.5, 3)], nod=[], look=[(17, 40, 3), (18.42, 0, 0)],
               feel=[(17, dict(arch=.7, squint=.1, smile=.05), .1), (18.44, dict(arch=.3, squint=0., smile=.30, smirk=.55, brow=1.6), .3)], blink=[18.43])}
for S in SHOTS.values(): S.update(rig='N', mum=1, seal=float(os.environ.get('SEAL', 1)), cold=S.get('cold', 0.), idle=('neutral', S['seed'] % 4))
KEYS = ('dp', 'dy', 'dr', 'ax', 'ay', 'smile', 'brow', 'kl', 'kr', 'sq', 'arch')
frame = lambda S, f: {**{k: float(S[k][f]) for k in KEYS}, 'E': S['E'][f]}
play = lambda k: P.play({x: v for x, v in SHOTS[k].items() if x != 'pic'}, VO)
first = lambda k: int(round(SHOTS[k]['a'] * FPS)); count = lambda k: int(round((SHOTS[k]['b'] - SHOTS[k]['a']) * FPS))
# the camera: (second, px of the photo to one of the screen × 1080, where her face is on the screen)
CAM = dict(ra=[(0., 1520, 540, 770), (1.5, 1440, 540, 776)], fa=[(1.5, 1700, 540, 720), (3., 1640, 540, 726)], rb=[(3., 1400, 540, 780), (5.5, 1330, 540, 786)], fb=[(5.5, 1220, 540, 770), (7., 1190, 540, 772)], rc=[(7., 1330, 540, 786), (9., 1330, 540, 786)],
           rd=[(11.5, 1300, 540, 780), (14., 1090, 540, 800)], fc=[(14., 800, 540, 830), (15., 790, 540, 830)], re=[(15., 1200, 540, 790), (16.5, 1200, 540, 790)], rf=[(18., 1520, 338, 800), (19., 1480, 336, 804)])
EASE = lambda k, i: False
HAND = FORE = {}
CARDS = dict(c1=(9., 11.5), sax=(16.5, 18.), end=(19., 20.))                    # what is between the shots, in stage.py
FLIP = [15.78, 15.94, 16.09]                                                     # Here's | what | I | found
if __name__ == '__main__':
    for k in sys.argv[1:] or SHOTS:
        S = play(k); print(k, SHOTS[k]['pic'], first(k), count(k), 'jaw %.3f' % max(S['E'][f, 19, 1] - S['E'][f, 20, 1] for f in range(count(k))), 'talk', round(float(np.max(S['talk'])), 2))

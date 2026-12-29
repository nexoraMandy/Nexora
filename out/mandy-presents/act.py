"""Mandy presents THE STORY OF EVERY TOKEN: what she looks at, what she feels, what she says. City Pop of the radio of the site at 109 to the minute: a beat is .55 s = 33 pictures, and every cut and every card falls on one.
Three official pictures of her take turns, one per kind of shot: b07 (hands in the pockets), b12 (the open hand), b05 (the finger up).
    python3 act.py                 the table of the shots
degrees: head (t, down, to the left of the picture, tilt) · look (t, to the right of the picture, up)"""
import os, sys, numpy as np
sys.path.insert(0, os.environ['KIT3']); import perform as P
FPS, B, DUR = 60, .55, 27.5; HP = 'happy:.5,neutral:.5'; HARD = 'neutral:.6,contempt:.4'
# line: recording, its words, second of the video − second of the recording, the part that is used
VO = {'story': ('story2', 'Every token on the map has a story.', .20, (.05, 1.86)), 'tap': ('tap2', "Tap one, and I'll tell it to you.", 2.30, (.04, 2.08)), 'found': ('found', "Here's what I found. The details are on the screen.", 4.52, (.05, .92)),
      'what': ('what2', "What it is. What it's betting on. And what's still missing.", 5.95, (.05, 4.06)), 'check': ('check', "Let me check this dev's wallet.", 10.02, (.04, 1.62)), 'dev': ('dev2', 'When it launched. What it bought. And if it ever sold.', 11.85, (.04, 3.36)),
      'calls': ('calls2', "Who's shilling it... and who already sold.", 15.75, (.04, 2.32)), 'flag': ('flag1', "And if there's a red flag, it's right here.", 18.85, (.05, 1.88)), 'end': ('end1', 'Every token. Always up to date.', 21.70, (.06, 1.66))}
CARD = (-17, -12)                                                               # where the cards are, seen from her eyes
SHOTS = {
    # the bubbles of the map float round her; she takes them in, and talks to you
    'a': dict(pic='b07', a=0., b=2.2, seed=4, still=.25, say=[('story', HP, 1, 1.)], breath=[], head=[(-1, 1, -9, -3), (.05, 1, -9, -3), (.62, -1.5, 1, 1), (1.45, 1.5, 3, 4), (2.2, 0, 1, 3)], nod=[(1.62, 1.8)], look=[(-1, 17, 3), (.16, 0, 0)],
              feel=[(-1, dict(smile=.30, brow=1.5), .1), (.55, dict(smile=.35, brow=2.4), .3), (1.45, dict(smile=.55, smirk=.25, brow=1.2), .4)], blink=[.17]),
    # the map in the palm of her hand: tap, and the story comes out of it
    'b': dict(pic='b12', a=2.2, b=9.9, seed=11, still=.15, say=[('tap', HP, 0, 1.), ('found', HP, 1, 1.), ('what', HP, 2, 1.)], breath=[3.05, 4.34, 5.66],
              head=[(1, 4, 9, -2), (2.35, 4, 9, -2), (2.95, 4, 8, -1), (3.42, -1.5, 0, 2), (4.1, 1, -3, 4), (4.62, 0, 2, 0), (5.30, 1.5, 6, -1), (5.75, 2.5, 9, -2), (6.55, 1, 5, 0), (7.05, -1, -1, 2), (7.75, 1, 2, 3), (8.55, 0, 3, 0), (9.05, 2, -2, 5), (9.9, 1.5, -2, 6)],
              nod=[(2.62, 2.2), (4.92, 1.8), (6.20, 1.8), (7.62, 1.8), (9.42, 2.2)],
              look=[(1, *CARD), (3.18, 0, 0), (5.42, *CARD), (6.74, 0, 0), (7.98, *CARD), (8.50, 0, 0)],
              feel=[(1, dict(smile=.25, brow=.5), .1), (3.10, dict(smile=.50, brow=2.6), .3), (4.45, dict(smile=.35, brow=1.4, smirk=.25), .3), (5.60, dict(smile=.30, brow=.4), .3), (6.80, dict(brow=2.6, smile=.40), .3), (8.50, dict(brow=1.0, arch=.55, smile=.18, squint=.12), .35), (9.45, dict(arch=.7, smirk=.45), .3)], blink=[3.19, 5.43, 6.75, 8.51]),
    # closer: now it is work. She reads it, and comes back with the answer
    'c': dict(pic='b12', a=9.9, b=18.7, seed=23, still=.2, say=[('check', HP, 1, 1.), ('dev', HP, 0, 1.), ('calls', HP, 2, 1.05)], breath=[11.60, 13.82, 15.46],
              head=[(8, 0, -4, 3), (10.0, 0, -4, 3), (10.65, 4, 1, 1), (11.25, 3, 4, 0), (11.62, 4, 10, -3), (12.75, 4, 9, -2), (13.05, 0, 2, 1), (13.85, 1, 3, 0), (14.35, 2, -1, 3), (14.95, 4, 0, 4), (15.62, 0, 4, 0), (16.15, 2, 1, -4), (16.9, 1, 3, -4), (17.40, 5, -3, 4), (18.7, 4, -4, 5)],
              nod=[(10.50, 2.0), (12.42, 1.6), (13.42, 1.8), (14.92, 2.6), (16.12, 1.8), (17.68, 2.8)],
              look=[(8, 0, 0), (11.46, *CARD), (12.86, 0, 0), (13.62, *CARD), (14.16, 0, 0), (15.44, *CARD), (15.98, 0, 0)],
              feel=[(8, dict(smirk=.40, squint=.15, smile=.15), .1), (10.6, dict(squint=.30, smirk=.30, arch=.35), .3), (11.7, dict(squint=.20, arch=0, smirk=.1), .3), (13.0, dict(squint=0, brow=1.8, smile=.25), .3), (14.2, dict(brow=.6, arch=.6), .3), (15.05, dict(arch=.1, smile=.55, brow=1.6), .3), (15.85, dict(smile=.20, smirk=.55, squint=.20, brow=.5), .3), (17.0, dict(arch=.75, smirk=.70), .3), (17.9, dict(arch=.6, smirk=1.0, smile=.25), .3)], blink=[11.47, 12.87, 14.17, 15.99, 18.25]),
    # one finger up, and no smile
    'd': dict(pic='b05', a=18.7, b=21.45, seed=31, still=.5, stare=True, say=[('flag', HARD, 1, 1.)], breath=[], head=[(17, 2, 3, -2), (18.75, 2, 3, -2), (19.25, 0, 0, 0), (19.78, 4, -1, 1), (20.3, 3, 2, 0), (21.4, 4, 2, -1)], nod=[(19.62, 1.6), (19.90, 1.6), (20.42, 1.8)],
              look=[(17, 0, 0), (20.72, 4, -12)], feel=[(17, dict(brow=2.4, frown=-.35), .1), (19.5, dict(squint=.22, frown=-.15, brow=1.6), .25), (20.3, dict(arch=.65, frown=-.30, brow=2.4, smirk=.25), .3)], blink=[20.73]),
    # and she smiles again
    'e': dict(pic='b07', a=21.45, b=27.5, seed=42, still=.2, say=[('end', HP, 2, 1.)], breath=[24.75], stare=1, head=[(20, 2, -4, 0), (21.5, 2, -4, 0), (22.05, -1, 1, 1), (22.75, 1, -2, 3), (23.3, 0, 0, 2), (23.72, -2.4, 1.6, 2), (24.06, 3.4, 0, 4.4), (24.55, .2, .6, 3.2), (25.6, -1.6, -1.6, -2.4), (27.5, -1.2, -1.4, -2.6)],
              nod=[(22.12, 2.0), (23.0, 1.8)], look=[(20, 0, 0)], feel=[(20, dict(smile=.35, brow=1.5), .1), (22.4, dict(smile=.45, brow=2.6), .3), (23.25, dict(smile=.24, smirk=.75, brow=.8), .4), (24.36, dict(smirk=.15, smile=.88, open=.55, squint=.30, brow=1.6), .6)], blink=[21.62, 25.9], wink=(23.94, .16))}
for S in SHOTS.values(): S.update(rig='N', mum=1, seal=float(os.environ.get('SEAL', 1)), cold=S.get('cold', 0.), idle=('neutral', S['seed'] % 4))
KEYS = ('dp', 'dy', 'dr', 'ax', 'ay', 'smile', 'brow', 'kl', 'kr', 'sq', 'arch')
frame = lambda S, f: {**{k: float(S[k][f]) for k in KEYS}, 'E': S['E'][f]}
play = lambda k: P.play({x: v for x, v in SHOTS[k].items() if x != 'pic'}, VO)
first = lambda k: int(round(SHOTS[k]['a'] * FPS)); count = lambda k: int(round((SHOTS[k]['b'] - SHOTS[k]['a']) * FPS))
if __name__ == '__main__':
    np.set_printoptions(precision=1, suppress=True, linewidth=190)
    for k in sys.argv[1:] or SHOTS:
        S = play(k); print(k, SHOTS[k]['pic'], first(k), count(k))
        for f in range(0, count(k), 30): print('  %5.2f' % (SHOTS[k]['a'] + f / 60), 'head', S['dp'][f].round(1), S['dy'][f].round(1), S['dr'][f].round(1), 'eyes', S['ax'][f].round(1), S['ay'][f].round(1), 'smile', S['smile'][f].round(2), 'lids', S['kl'][f].round(2), 'talk', S['talk'][f].round(2), 'jaw', (S['E'][f, 19, 1] - S['E'][f, 20, 1]).round(3))

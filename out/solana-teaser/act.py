"""YOU DIDN'T SEE THAT: what Mandy does in it (the blue hoodie, photo b07). The engine is the one of her series (branch claude/brave-wozniak-lb3za0: out/mandy-series, out/mandy-presents; see README.md).
120 to the minute: a beat is half a second = 30 pictures of the sixty. degrees: head (t, down, to the left of the picture, tilt) · look (t, to the right of the picture, up)"""
import os, sys; sys.path.insert(0, os.environ['SERIES']); from base import *
DUR = 20.5
# line: recording, its words, second of the video − second of the recording, the part that is used. 'found' is said over the picture of the screen: no lips
VO = dict(find=('find', "Back already? Let's find something interesting.", 2.42, (.90, 2.62)), see=('see', "You didn't see that.", 14.0, (.04, 1.08)), found=('found', "Here's what I found. The details are on the screen.", 7.0, (.02, 1.30)))
SCAN = [(2.3, -9, -15), (2.72, 1, -15), (2.98, 11, -15), (3.20, -9, -18), (3.62, 2, -18), (3.90, 10, -18), (4.16, -2, -20), (4.70, 3, -19), (5.10, -6, -17)]      # she reads: along a line in two steps, and back to the next one
SHOTS = dict(
    # her face in the light of the screen
    b=dict(pic='b07', a=2.5, b=5.5, seed=7, still=.45, say=[('find', HP, 0, 1.)], head=[(1.5, 5, 3, 2), (2.5, 5, 3, 2), (3.3, 4, 1, 1), (3.95, 5, -2, 0), (4.45, 3, -1, -2), (5.05, 6, 1, -3), (5.5, 6.5, 1, -3)], nod=[(3.52, 1.4), (4.40, 1.8)], look=SCAN,
           feel=[(1.5, dict(squint=.18, brow=.6), .1), (3.25, dict(squint=.06, brow=1.8, smile=.10), .25), (4.42, dict(squint=.14, arch=.55, smile=.22, smirk=.45), .25), (5.05, dict(squint=.10, brow=2.6, arch=.2, smile=.08), .2)], blink=[3.18, 4.98]),
    # only her eyes: what is on the glass is in them
    d=dict(pic='b07', a=8.5, b=10.25, seed=13, still=.9, head=[(7, 2, 0, 0), (8.5, 2, 0, 0), (10.25, 1.5, 0, 0)], look=[(7, 0, -11), (8.9, 0, -9)], feel=[(7, dict(squint=.10), .1), (9.0, dict(squint=-.16, brow=3.4), .35)], blink=[8.62]),
    # and then she sees us
    f=dict(pic='b07', a=13.25, b=16.5, seed=21, still=.25, say=[('see', HP, 0, 1.05)], head=[(12, 9, -3, -2), (13.30, 9, -3, -2), (13.62, 1, 0, 1), (14.0, 0, 1, 1), (14.34, 2.5, -2, -1), (14.62, -1, 1, 0), (14.84, 3, 0, 1), (15.20, 1, 1, 1), (15.50, 5.5, -1, 5), (15.95, 2, -.5, 4), (16.5, 1.5, -.5, 4)], nod=[(14.28, 1.8), (14.80, 2.0)],
           look=[(12, 4, -22), (13.48, 0, 0)], feel=[(12, dict(squint=.12), .1), (13.50, dict(squint=-.14, brow=4.2, smile=0.), .14), (14.02, dict(squint=.04, brow=1.6, arch=.4), .25), (14.95, dict(smile=.15, smirk=.30, arch=.5, squint=.08), .25), (15.40, dict(smile=.45, smirk=.85, brow=1.4), .18)], blink=[13.44], wink=(15.44, .17)))
# the film has thirty pictures a second and a quarter of a beat is not a whole number of them: the last shot begins one sixtieth later, all of it
def later(S, d):
    S.update(a=S['a'] + d, **{k: [(x[0] + d, *x[1:]) if isinstance(x, tuple) else x + d for x in S[k]] for k in ('head', 'look', 'feel', 'nod', 'blink') if k in S}, wink=(S['wink'][0] + d, S['wink'][1]))
later(SHOTS['f'], 1 / 60); VO['see'] = (*VO['see'][:2], VO['see'][2] + 1 / 60, VO['see'][3]); SHOTS['d']['b'] = 616 / 60
play, first, count = cast(SHOTS, VO); REUSE = {}
CAM = dict(b=[(2.5, 1110, 540, 836), (5.5, 950, 540, 846)], d=[(8.5, 440, 540, 800), (10.27, 372, 540, 786)], f=[(13.26, 1060, 540, 838), (13.49, 1050, 540, 838), (13.75, 960, 540, 846), (16.5, 880, 540, 850)])
if __name__ == '__main__': report(SHOTS, play, count, first)

"""MOVING DAY (1/1/2027): Mandy calls people to Altcoinist. She packs, she rides, and she turns a light on in a new room. 100 beats a minute (a beat = .6 s = 18 pictures), 22.8 seconds. Every line is a recording that already existed; the pieces are cut in their own silences.
degrees: head (t, down, to the left of the picture, tilt) · look (t, to the right of the picture, up)"""
import os, sys; sys.path.insert(0, os.environ.get('SERIES', os.path.dirname(os.path.abspath(__file__)) + '/../../mandy-series')); from base import *
b_ = .6; DUR = 38 * b_; OW, OH, PAD = 1240, 2080, 80; T = lambda n: round(n * b_, 4)
# name: (recording, its words, second of the film − second of the recording, the piece that is used)
VO = dict(
    move=('tmove', "I'm moving into your Telegram.", .45, (.03, 1.22)),
    open=('e68adb10', 'Open a token and tap Trade. I copy the contract and open Altcoinist on Telegram, then you paste it there to buy. Always do your own research.', .30, (3.58, 5.24)),
    room=('room1', 'Welcome to my room.', 7.42, (.03, 1.00)),
    get=('tget', 'And then... you get the signal.', 9.05, (.04, 2.14)),
    sure=('tsure', 'It says how sure I am.', 11.55, (.03, 1.22)),
    calls=('ucalls', 'Everybody calls the top. Nobody calls back.', 13.30, (.03, 2.14)),
    do=('uido', 'I do.', 15.82, (.0, .50)),
    flag=('c2b78348', 'Red flag: the dev sold.', 16.50, (.03, .62)),
    sold=('c2b78348', 'Red flag: the dev sold.', 16.37, (.80, 1.56)),
    back=('back1', "Come back anytime. I'll leave the light on.", 18.25, (.03, 2.06)),
    again=('9b9db65d', "Back already? Let's find something interesting.", 21.94, (.03, .72)))           # off the picture: the video starts again
S_ = lambda a, b, **k: dict(pic='b07', a=T(a), b=T(b), **k)
SHOTS = dict(
    # the morning of the move
    a1=S_(0, 4, seed=4, still=.1, say=[('move', HP, 0, 1.08)], head=[(-1, 0, 2, 2), (0., 0, 2, 2), (.40, -2, 0, 0), (.82, 2, -3, -3), (1.25, -1, 2, 3), (1.62, 1, 3, 4), (2.05, 0, -4, -2), (2.4, -1, -5, -2)], nod=[(.66, 2.2), (1.18, 2.4)],
          look=[(-1, 0, 0), (1.78, -18, 3), (2.16, 0, 0)], feel=[(-1, dict(smile=.55, brow=2.4), .1), (1.0, dict(smile=.72, brow=3.0), .2), (1.60, dict(smile=.95, smirk=.25, brow=2.0), .25)], blink=[.36, 1.76]),
    # in the van: the question, and the address
    b1=S_(4, 6, seed=11, still=0., look=[(1, 0, 0), (2.72, *READ), (3.18, 0, 0)], head=[(1, 0, 3, 2), (2.4, 0, 3, 2), (2.74, 4.5, 0, 1), (3.20, -2, -2, -2), (3.6, -1, -3, -3)], feel=[(1, dict(smile=.50, brow=1.8), .1), (3.14, dict(smile=.80, brow=4.0, open=.25), .15)], blink=[2.70, 3.16]),
    b2=S_(6, 10, seed=17, still=0., say=[('open', HP, 1, 1.08)], head=[(2.6, -1, -2, -2), (3.6, -1, -2, -2), (3.95, 1, 0, 0), (4.35, 3, 3, 3), (4.80, -1, 1, 1), (5.10, 1, -3, -2), (5.55, 0, 2, 3), (6.0, 0, 5, 3)], look=[(2.6, 0, 0), (5.52, 17, 3), (5.84, 0, 0)], nod=[(4.02, 2.), (4.46, 3.0), (5.20, 2.2)],
          feel=[(2.6, dict(smile=.55, brow=2.6), .1), (4.2, dict(smile=.62, brow=3.4), .2), (5.4, dict(smile=.95, brow=2.0, smirk=.3), .25)], blink=[3.80, 5.50]),
    # the new room: she finds the switch
    c1=S_(10, 15, seed=23, still=.15, say=[('room', HP, 0, 1.05)], head=[(5, 2, 6, 2), (6.0, 2, 6, 2), (6.42, 1, 7, 1), (6.68, 2, 5, 1), (7.04, -5, 2, 0), (7.38, -1, 0, 0), (7.72, 2, -2, -3), (8.16, -1, 1, 2), (8.6, 0, 3, 4), (9.0, 1, 2, 4)], look=[(5, 20, -4), (6.72, 2, 15), (7.34, 0, 0)], nod=[(7.64, 2.2), (8.16, 2.6)],
          feel=[(5, dict(smile=.20, brow=1.4), .1), (6.74, dict(smile=.55, brow=4.6, open=.5), .18), (7.4, dict(smile=.80, brow=2.6, open=0.), .25), (8.4, dict(smile=1.0, brow=2.0), .25)], blink=[6.70, 7.36, 8.62]),
    c2=S_(15, 19, seed=31, still=.1, say=[('get', HP, 1, 1.05)], head=[(8, 0, -2, -2), (9.0, 0, -2, -2), (9.36, 2, -3, -3), (9.70, 0, 2, 2), (10.20, 1, 3, 3), (10.36, 5, 0, 1), (10.66, 1, 0, 0), (11.02, 2, -2, -2), (11.4, -1, -2, -3)], look=[(8, 0, 0), (9.72, 13, 9), (10.14, 0, 0), (10.24, *READ), (10.56, 0, 0)], nod=[(9.36, 2.0), (10.92, 2.6)],
          feel=[(8, dict(smile=.50, brow=1.8), .1), (9.7, dict(smile=.45, smirk=.4, brow=3.0, arch=.3), .2), (10.24, dict(smile=.70, brow=4.0, arch=0.), .15), (11.1, dict(smile=.90, brow=2.4), .2)], blink=[9.70, 10.22, 11.14]),
    c3=S_(19, 22, seed=37, still=.1, say=[('sure', HP, 0, 1.05)], head=[(10.5, 0, 3, 2), (11.4, 0, 3, 2), (11.84, 2, -1, -1), (12.28, -1, -3, -3), (12.66, 4, 0, 1), (13.2, 1, 1, 2)], nod=[(11.80, 2.2), (12.22, 2.2), (12.60, 2.8)], feel=[(10.5, dict(smile=.55, brow=2.0), .1), (12.3, dict(smile=.45, smirk=.55, arch=.6, brow=1.8), .25)], blink=[11.52, 12.86]),
    # what everybody does, and what she does
    d1=S_(22, 24, seed=44, still=.2, say=[('calls', HARD, 1, 1.05)], head=[(12, 1, -2, -1), (13.2, 1, -2, -1), (13.52, -2, 3, 2), (13.94, 1, -3, -2), (14.26, 4, 1, 1), (14.4, 3, 1, 1)], look=[(12, 0, 0), (13.58, 15, 8), (13.96, 0, 0)], nod=[(13.50, 2.), (14.20, 2.6)], feel=[(12, dict(smile=.20, brow=1.4), .1), (13.5, dict(smile=.10, arch=.5, brow=1.6), .2)], blink=[13.94]),
    d2=S_(24, 26, seed=50, still=.35, say=[('calls', HARD, 1, 1.05)], head=[(13, 1, 2, 2), (14.4, 1, 2, 2), (14.72, 3, -2, -2), (15.10, 2, 2, 1), (15.6, 2, 2, 3)], nod=[(14.62, 2.4), (15.16, 2.4)], feel=[(13, dict(smile=-.10, brow=.8, squint=.10), .1), (15.1, dict(smile=-.15, arch=.5, brow=1.2, squint=.10), .25)], blink=[15.36]),
    d3=S_(26, 30, seed=57, still=.25, say=[('do', HP, 0, 1.08), ('flag', HARD, 1, 1.05), ('sold', HARD, 1, 1.05)], head=[(14, 1, 0, 0), (15.6, 1, 0, 0), (15.82, -1, 0, 0), (16.10, 4, 0, 1), (16.48, 1, -2, -2), (16.86, 3, 2, 1), (17.16, 0, 2, 2), (17.62, 4, 0, 1), (18.0, 2, 0, 2)], look=[(14, 0, 0)], nod=[(16.10, 2.8), (16.84, 2.6), (17.60, 2.8)], feel=[(14, dict(smile=.20, brow=1.6), .1), (16.2, dict(smile=.55, smirk=.5, brow=2.2), .2), (16.52, dict(smile=-.05, smirk=0., brow=1.0, squint=.10), .14), (17.66, dict(smile=-.05, arch=.5, brow=1.6, squint=.08), .2)], blink=[16.50, 17.14]),
    # the light stays on
    e1=S_(30, 34, seed=63, still=.15, say=[('back', HP, 1, 1.05)], head=[(17, 0, -3, -2), (18.0, 0, -3, -2), (18.42, 2, 0, 0), (18.92, -1, 2, 3), (19.36, 0, 1, 1), (19.74, 2, -2, -2), (20.14, 0, 1, 2), (20.4, 0, 2, 3)], look=[(17, 0, 0), (19.92, -6, 14), (20.26, 0, 0)], nod=[(18.44, 2.2), (18.86, 2.2), (19.82, 2.4)], feel=[(17, dict(smile=.60, brow=2.2), .1), (18.9, dict(smile=.90, brow=2.0), .2), (20.0, dict(smile=.80, brow=3.0), .2)], blink=[18.16, 19.90]),
    e2=S_(34, 38, seed=70, still=.2, head=[(19, 0, 0, 1), (20.4, 0, 0, 1), (20.66, 3.5, .5, 4.5), (20.96, 1, .5, 4), (21.22, 0, 6, 2), (21.6, 0, 9, 2), (22.8, 0, 9, 2)], look=[(19, 0, 0), (21.14, 18, 2)], feel=[(19, dict(smile=.85, brow=2.0), .1), (20.5, dict(smile=.90, smirk=.45, brow=1.6), .2)], blink=[], wink=(20.56, .14)))
play, first, count = cast(SHOTS, VO)
# the phone: (second, px of the photo across the film, where her face is on the screen)
CAM = dict(a1=[(T(0), 1270, 540, 790), (T(4), 1210, 540, 790)], b1=[(T(4), 1060, 540, 796), (T(6), 1030, 540, 796)], b2=[(T(6), 1260, 536, 776), (T(10), 1190, 536, 778)], c1=[(T(10), 1300, 540, 830), (T(15), 1230, 540, 826)], c2=[(T(15), 1080, 540, 800), (T(19), 1030, 540, 800)], c3=[(T(19), 1240, 540, 796), (T(22), 1200, 540, 796)],
           d1=[(T(22), 1120, 548, 800), (T(24), 1090, 548, 800)], d2=[(T(24), 960, 536, 806), (T(26), 935, 536, 808)], d3=[(T(26), 1230, 540, 780), (T(30), 1180, 540, 782)], e1=[(T(30), 1060, 540, 786), (T(34), 1020, 540, 788)], e2=[(T(34), 1290, 540, 800), (21.12, 1280, 540, 800), (21.88, 1310, -960, 840), (T(38), 1310, -960, 840)])
EASE = lambda k, i: k == 'e2' and i == 1                                                   # she walks out of the picture
if __name__ == '__main__': report(SHOTS, play, count, first)

"""DON'T MISS IT (1/1/2027): Mandy calls people to fomo. On a roof at night a rocket goes up behind her; the phone turns too late. The next time it does not. 120 beats a minute, 24 seconds. Every line is a recording the site already had; the pieces are cut in their own silences.
degrees: head (t, down, to the left of the picture, tilt) · look (t, to the right of the picture, up)"""
import os, sys; sys.path.insert(0, os.environ.get('SERIES', os.path.dirname(os.path.abspath(__file__)) + '/../../mandy-series')); from base import *
b_ = .5; DUR = 48 * b_; OW, OH, PAD = 1240, 2080, 80; T = lambda n: round(n * b_, 4); SOFT = 'neutral:.7,happy:.3'; ODD = 'neutral:.6,surprise:.4'
FOL = "Hey you, don't miss the next one! Follow me on FOMO and see every result."; WANT = "Want to see how my calls did? Wins and losses, it's all on FOMO. Hit the button and take a look."
VO = dict(
    hey=('8bdee6d6', FOL, .12, (.03, 1.52)),
    late=('d05df718', 'Too late. He was already gone.', 2.70, (.02, .60)),
    gone=('d05df718', 'Too late. He was already gone.', 2.78, (.78, 1.78)),
    out=('78f22134', 'My signals go out on FOMO. Come in, follow me, and see how each one played out.', 5.80, (.03, 1.45)),
    want=('3ffa5e79', WANT, 7.62, (.03, 1.30)),
    wins=('3ffa5e79', WANT, 8.02, (1.62, 3.56)),
    sleep=('823dad71', 'Everybody is asleep. Everybody but me, you, and a few wallets.', 12.32, (.0, 3.72)),
    follow=('8bdee6d6', FOL, 15.78, (1.70, 2.72)),
    see=('8bdee6d6', FOL, 17.05, (2.74, 3.80)),
    found=('9af218b9', "Here's what I found. The details are on the screen.", 16.10, (.03, .95)),
    find=('9b9db65d', "Back already? Let's find something interesting.", 21.34, (1.02, 2.40)))
S_ = lambda a, b, **k: dict(pic='b07', a=T(a), b=T(b), **k)
SHOTS = dict(
    a1=S_(0, 4, seed=6, still=.1, say=[('hey', HP, 0, 1.08)], head=[(-1, 1, -2, -2), (0., 1, -2, -2), (.30, -2, 1, 1), (.72, 2, 3, 3), (1.10, -1, -1, -2), (1.46, 1, -2, -3), (1.66, 0, -5, -2), (2.0, -7, -9, -1)], look=[(-1, 0, 0), (1.52, 14, 12), (1.95, 18, 18)], nod=[(.28, 2.2), (.70, 2.4), (1.20, 2.6)],
          feel=[(-1, dict(smile=.55, brow=2.6), .1), (.5, dict(smile=.62, brow=3.2), .2), (1.50, dict(smile=.55, brow=5.2, open=.9), .14)], blink=[1.50]),
    a2=S_(7, 10, seed=13, still=.3, say=[('gone', ODD, 0, 1.0)], head=[(2, -5, -6, -2), (3.5, -5, -6, -2), (3.80, 1, 0, 0), (4.14, 2, 0, 1), (4.44, 1, 0, 4), (5.0, 1, 0, 5)], look=[(2, 15, 14), (3.66, 0, 0)], nod=[(4.20, 1.8)], feel=[(2, dict(smile=.05, brow=3.0), .1), (3.9, dict(smile=-.20, brow=1.0, lid=.10), .2), (4.5, dict(smile=-.10, smirk=.50, arch=.7, brow=1.2, lid=.06), .2)], blink=[3.64, 4.62]),
    b1=S_(10, 15, seed=20, still=.1, say=[('out', HP, 1, 1.05)], look=[(4, 0, 0), (5.16, *READ), (5.58, 0, 0), (6.64, 15, 5), (6.94, 0, 0)], head=[(4, 0, 2, 2), (5.0, 0, 2, 2), (5.20, 4.5, 0, 1), (5.62, -2, -2, -2), (6.04, 1, 1, 1), (6.50, -1, 3, 3), (6.92, 2, -2, -2), (7.5, 0, -2, -3)], nod=[(6.00, 2.2), (6.36, 1.8), (6.94, 2.8)],
          feel=[(4, dict(smile=.40, brow=1.6), .1), (5.54, dict(smile=.75, brow=4.2, open=.3), .15), (6.3, dict(smile=.62, brow=2.0, open=0.), .2), (7.1, dict(smile=.95, brow=2.2), .2)], blink=[5.14, 5.56, 7.12]),
    b2=S_(15, 19, seed=27, still=.1, say=[('want', HP, 2, 1.05)], head=[(6.5, 0, 3, 3), (7.5, 0, 3, 3), (7.92, -2, 0, 0), (8.36, 2, -3, -3), (8.82, -2, 1, 3), (9.5, -1, 2, 5)], nod=[(7.84, 2.), (8.40, 2.6)], feel=[(6.5, dict(smile=.55, brow=2.0), .1), (8.3, dict(smile=.60, arch=.5, brow=3.4), .2), (8.9, dict(smile=.70, smirk=.5, arch=.7, brow=2.6), .2)], blink=[7.62, 9.10]),
    b3=S_(19, 24, seed=34, still=.1, say=[('wins', HP, 1, 1.05)], head=[(8.5, 0, 0, 0), (9.5, 0, 0, 0), (9.74, -1, 6, 3), (10.02, 2, -1, 0), (10.24, 1, -6, -3), (10.64, 0, -1, 0), (11.02, 1, 2, 2), (11.36, -1, -1, -2), (12.0, 0, 1, 3)], look=[(8.5, 0, 0), (9.62, -15, -8), (10.0, 15, -8), (10.56, 0, 0)], nod=[(9.78, 2.2), (10.30, 2.0), (11.32, 2.8)],
          feel=[(8.5, dict(smile=.55, brow=2.0), .1), (9.66, dict(smile=.90, brow=3.2), .14), (10.06, dict(smile=.10, brow=1.0), .16), (10.66, dict(smile=.62, brow=2.0), .2), (11.4, dict(smile=.90, smirk=.25, brow=2.2), .2)], blink=[10.54, 11.66]),
    # the town goes to bed; she speaks low
    c1=S_(24, 27, seed=41, still=.3, say=[('sleep', SOFT, 0, 1.0)], head=[(11, 1, -4, -2), (12.0, 1, -4, -2), (12.5, 0, 4, 2), (13.0, 2, 1, 1), (13.5, 2, 0, 1)], look=[(11, 0, 0), (12.24, -16, 4), (12.96, 0, 0)], feel=[(11, dict(smile=.25, brow=2.2, lid=.05), .1), (13.0, dict(smile=.35, smirk=.3, brow=1.2), .25)], blink=[12.22, 12.94]),
    c2=S_(27, 34, seed=48, still=.3, say=[('sleep', SOFT, 1, 1.0), ('found', HP, 1, 1.05)], head=[(12.5, 3, 1, 3), (13.5, 3, 1, 3), (14.02, 1, -2, -1), (14.52, 2, 0, 1), (14.90, 4, 0, 1), (15.34, 1, -3, -2), (15.8, 1, 2, 3), (16.14, -1, 1, 2), (16.40, 2, -2, -2), (16.72, 0, -1, -1), (17.0, 1, -2, -3)], look=[(12.5, 0, 0), (15.16, 17, 2), (15.72, 0, 0)], nod=[(14.42, 2.0), (14.86, 2.6), (16.70, 2.6)], feel=[(12.5, dict(smile=.30, brow=1.4, lid=.06), .1), (14.7, dict(smile=.52, brow=2.6, lid=0.), .2), (15.5, dict(smile=.65, smirk=.45, brow=1.8), .25), (16.12, dict(smile=.80, smirk=.20, brow=3.6), .18)], blink=[13.98, 15.14, 16.10]),
    # the whistle again: and this time she knows
    d1=S_(34, 38, seed=55, still=.1, say=[('follow', HP, 1, 1.08)], head=[(16, 0, 1, 1), (17, 0, 1, 1), (17.24, -1, -3, -2), (17.56, 1, 0, 0), (18.02, 2, 2, 3), (18.4, -2, -4, -2), (18.72, -4, -8, -2), (19, -9, -11, -1)], look=[(16, 0, 0), (17.08, 16, 10), (17.44, 0, 0), (18.44, 17, 15)], nod=[(17.62, 2.4), (18.22, 2.6)],
          feel=[(16, dict(smile=.40, brow=1.8), .1), (17.12, dict(smile=.75, brow=5.0, open=.5), .14), (17.5, dict(smile=.72, brow=3.0, open=0.), .2), (18.44, dict(smile=1.0, brow=4.6, open=.8), .18)], blink=[17.06, 17.42]),
    d2=S_(44, 48, seed=62, still=.2, say=[('find', HP, 0, 1.05)], head=[(21, -5, -5, -2), (22, -5, -5, -2), (22.34, 0, 0, 1), (22.74, 2, 2, 2), (23.10, -1, -1, 0), (23.42, 2, .5, 3), (23.62, 4, .5, 4.5), (24, 1, 1, 5)], nod=[(22.72, 2.2), (23.24, 2.4)], look=[(21, 15, 14), (22.22, 0, 0)], feel=[(21, dict(smile=.90, brow=4.0, open=.6), .1), (22.3, dict(smile=.95, brow=2.4, open=0.), .25), (23.5, dict(smile=.92, smirk=.45, brow=1.6), .16)], blink=[22.2], wink=(23.56, .16)))
play, first, count = cast(SHOTS, VO)
CAM = dict(a1=[(T(0), 1200, 530, 790), (T(4), 1150, 524, 790)], a2=[(T(7), 1230, 540, 792), (4.999, 1180, 540, 792)], b1=[(T(10), 1240, 536, 776), (T(15), 1180, 536, 778)], b2=[(T(15), 1050, 544, 800), (T(19), 1010, 544, 802)], b3=[(T(19), 1250, 540, 772), (T(24), 1190, 540, 774)], c1=[(T(24), 1190, 540, 800), (T(27), 1160, 540, 800)], c2=[(T(27), 1010, 546, 806), (T(34), 945, 546, 808)],
           d1=[(T(34), 1180, 528, 796), (T(38), 1120, 520, 798)], d2=[(T(44), 1230, 540, 786), (T(48), 1150, 540, 788)])
EASE = lambda k, i: False
if __name__ == '__main__': report(SHOTS, play, count, first)

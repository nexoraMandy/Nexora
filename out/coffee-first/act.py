"""COFFEE FIRST (1/1/2027): one day of Mandy with the phone in her hand, and the doubts people send her. 90 beats a minute (a beat = 2/3 s = 20 pictures), 51 seconds. Every line is a recording the site already had; the pieces are cut in their own silences.
degrees: head (t, down, to the left of the picture, tilt) · look (t, to the right of the picture, up)"""
import os, sys; sys.path.insert(0, os.environ.get('SERIES', os.path.dirname(os.path.abspath(__file__)) + '/../mandy-series')); from base import *
b_ = 2 / 3; DUR = 77 * b_; OW, OH, PAD = 1240, 2080, 80                                   # her pictures are larger than the film: the hand that holds the phone moves
SOFT = 'neutral:.7,happy:.3'
# name: (recording, its words, second of the film − second of the recording, the piece that is used)
VO = dict(
    morn=('8bf0c74b', 'Good morning. I never left. Coffee first, then the files.', 2.72, (.03, 3.60)),
    mandy=('557215b0', "I'm Mandy. By day I read wallets and tokens on NEXORA. In here, I'm your radio host.", 7.16, (.05, 2.92)),
    free=('c0776d08', 'Yes, NEXORA is free to explore. Just ask me anything, or tap a sphere.', 10.62, (.01, 2.05)),
    trust=('3cb1a1ae', 'The wallets and trades are real and public. The scores are estimates, so use them as a map, not as a promise.', 13.24, (.05, 6.95)),
    vol=('fa3dc884', 'Volume is not people. Count the wallets, not the dollars.', 20.92, (.05, 3.00)),
    fav=('bba9f271', "I don't pick favorites, that would be financial advice. But I can show you the token the smart wallets are holding the most.", 24.62, (.03, 2.60)),
    top=('35fb4e2b', 'One of them was at the top of my own map. I was wrong, I learned, and I changed my filters.', 27.95, (.03, 5.25)),
    sleep=('823dad71', 'Everybody is asleep. Everybody but me, you, and a few wallets.', 33.50, (.0, 3.72)),
    house=('6b3499f3', 'I investigated my own house, with the same rules. Not a sale. A fire.', 37.92, (.05, 5.40)),
    never=('d54c0ecc', 'The dev never sold. Not one cent.', 43.62, (.04, 2.05)),
    day=('26835836', 'Long day? Mine is just beginning.', 46.16, (.02, 1.70)),
    find=('9b9db65d', "Back already? Let's find something interesting.", 47.05, (1.00, 2.40)))
T = lambda n: round(n * b_, 4)                                                              # the second of a beat
B7 = lambda a, b, **k: dict(pic='b07', a=T(a), b=T(b), **k)


def reads(t, mood, up, d=(4.5, 0, 1)):
    """she looks at you, her eyes go down to the question, and come back with a face: the first beat of every answer (and the opening of the film)"""
    return dict(look=[(t - 1, 0, 0), (t + .06, *READ), (t + .30, 0, 0)], head=[(t - 1, *mood), (t + .02, *mood), (t + .19, *d), (t + .44, *up)])


def shot(a, b, r=None, head=(), look=(), **k):
    r = r or dict(look=[(T(a) - 1, 0, 0)], head=[]); return B7(a, b, head=[*r['head'], *head], look=[*r['look'], *look], **k)


R1, R2, R3, R4, R5, R6, R7 = [reads(T(n), m, u) for n, m, u in ((10, (-1, 2, 3), (-2, -2, 2)), (15, (0, -2, -2), (-3, 2, 4)), (19, (0, 3, 2), (1, -1, -1)), (30.5, (0, -1, 1), (-3, 3, 3)), (36, (0, 2, 2), (-4, -2, -5)), (41, (0, 1, -1), (3, -2, 1)), (56, (0, -2, 1), (2, 2, 0)))]
SHOTS = dict(
    # 7 in the morning. She has not slept and does not hide it
    a1=shot(4, 7, head=[(1.6, 6, 3, 5), (2.67, 6, 3, 5), (3.05, 1, -1, 3), (3.55, -2, 1, 1), (4.05, 3, -3, -3), (4.67, 1, -1, -2)], look=[(4.18, -13, 4), (4.52, 0, 0)], seed=4, still=.1, say=[('morn', HP, 0, 1.05)], nod=[(3.05, 2.2), (4.0, 2.4)],
            feel=[(1.6, dict(smile=.30, lid=.42, brow=1.), .1), (2.95, dict(smile=.62, lid=.12, brow=3.0), .30), (3.75, dict(smile=.30, lid=.10, brow=1.0, smirk=.5), .25), (4.30, dict(smile=.55, smirk=.2, lid=0.), .25)], blink=[2.80, 3.34, 4.50]),
    a2=shot(7, 10, head=[(4.0, 0, 3, 2), (4.67, 0, 3, 2), (5.0, 2, 0, 0), (5.45, -1, -3, -3), (5.95, 2, 2, 3), (6.35, -2, 3, 5), (6.67, -1, 3, 5)], look=[(5.52, 16, 5), (5.90, 0, 0)], seed=9, still=.1, say=[('morn', HP, 1, 1.05)], nod=[(4.80, 2.4), (5.15, 1.6), (6.02, 2.0)],
            feel=[(4.0, dict(smile=.60, brow=2.6), .1), (5.4, dict(smile=.40, brow=1.4), .2), (6.1, dict(smile=.80, smirk=.25, brow=2.2), .25)], blink=[5.50, 6.40]),
    a3=shot(10, 15, R1, head=[(7.6, 1, 1, 1), (8.05, 0, -4, -3), (8.55, 1, 3, 3), (9.05, 0, -2, 0), (9.55, 2.5, 1, 2), (10., 0, 2, 4)], look=[(7.98, 14, 6), (8.38, -12, 4), (8.72, 0, 0)], seed=14, still=.1, say=[('mandy', HP, 1, 1.05)], nod=[(7.45, 2.8), (8.9, 1.8), (9.62, 2.4)],
            feel=[(5.6, dict(smile=.55, brow=1.8), .1), (6.95, dict(smile=.72, brow=3.0), .16), (8.1, dict(smile=.45, brow=1.6), .25), (9.5, dict(smile=.90, brow=2.2, open=.5), .25)], blink=[6.94, 8.36, 9.75]),
    a4=shot(15, 19, R2, head=[(10.95, 1, 0, 1), (11.45, -1, -3, -3), (11.95, 2, 2, 2), (12.3, -1, -2, -3), (12.67, 0, -4, -5)], seed=21, still=.1, say=[('free', HP, 0, 1.08)], nod=[(10.74, 3.0), (11.85, 2.4), (12.35, 1.8)],
            feel=[(8.6, dict(smile=.55, brow=2.0), .1), (10.28, dict(smile=.80, brow=4.4, open=.3), .15), (11.2, dict(smile=.60, brow=1.8, open=0.), .25), (12.2, dict(smile=.95, brow=2.2, open=.5), .25)], blink=[10.27, 11.60]),
    # one in the afternoon, in the street, walking
    b1=shot(19, 24, R3, head=[(13.7, 0, 2, 1), (14.2, 1, -3, -2), (14.75, -1, 2, 2), (15.25, 2, -1, 0), (15.7, 0, -3, -3), (16., 0, -2, -2)], look=[(14.12, 17, 3), (14.56, 0, 0), (15.60, -15, 4), (15.92, 0, 0)], seed=27, still=0., say=[('trust', HP, 1, 1.05)], nod=[(13.78, 2.), (14.62, 2.2), (15.35, 2.2)],
            feel=[(11.6, dict(smile=.45, brow=1.6), .1), (12.95, dict(smile=.40, brow=2.8), .16), (14.5, dict(smile=.55, brow=1.4), .25)], blink=[12.94, 14.54, 15.62]),
    b2=shot(24, 26.5, head=[(15, 1, 3, 2), (16., 1, 3, 2), (16.45, 0, 0, 0), (16.95, 3, -2, -2), (17.35, -1, 1, 3), (17.67, 0, 1, 2)], seed=33, still=0., say=[('trust', HP, 0, 1.05)], nod=[(16.40, 2.), (17.08, 2.6)], feel=[(15, dict(smile=.25, brow=1.2), .1), (16.9, dict(smile=.15, brow=3.2, arch=.3), .25)], blink=[16.72]),
    b3=shot(26.5, 30.5, head=[(16.6, -1, -2, -2), (17.67, -1, -2, -2), (18.1, 2, 2, 1), (18.6, -1, -3, -2), (19.05, 0, 0, 0), (19.4, 1, 4, 0), (19.7, 2, -4, 0), (20.0, 2, 1, 2), (20.33, 0, 1, 3)], look=[(18.86, -16, 2), (19.20, 0, 0)], seed=39, still=0., say=[('trust', HP, 2, 1.05)], nod=[(17.95, 2.), (18.62, 2.4), (19.85, 2.4)],
            feel=[(16.6, dict(smile=.35, brow=1.4), .1), (18.5, dict(smile=.60, brow=2.2), .25), (19.15, dict(smile=.10, brow=.6, squint=.10), .25), (19.95, dict(smile=.55, smirk=.3, brow=1.8, squint=0.), .25)], blink=[18.84, 20.10]),
    b4=shot(30.5, 36, R4, head=[(21.25, 1, 0, 0), (21.75, 3, -1, -1), (21.98, 2, 0, 0), (22.34, 0, 13, 4), (22.92, 0, 12, 4), (23.28, 1, 0, 0), (23.62, 3, -1, -2), (24., 0, -2, -4)], look=[(21.96, -26, 2), (23.02, 0, 0)], seed=45, still=0., say=[('vol', HARD, 1, 1.05)], nod=[(21.16, 2.4), (21.80, 2.4), (23.50, 2.4)],
            feel=[(19.2, dict(smile=.50, brow=1.8), .1), (20.62, dict(smile=.15, brow=4.8, open=.8), .15), (21.3, dict(smile=.05, brow=.8, open=0., squint=.12), .25), (22.0, dict(smile=.20, brow=2.4, squint=0.), .25), (23.2, dict(smile=.30, smirk=.65, arch=.7, brow=1.6), .3)], blink=[20.60, 22.00, 23.00]),
    # almost seven, on the roof. The wind is in her hair
    c1=shot(36, 38.5, R5, head=[(24.95, 0, 0, 0), (25.3, 2, -2, -1), (25.67, 0, 2, 2)], seed=52, still=.1, say=[('fav', HP, 2, 1.05)], nod=[(25.02, 2.), (25.34, 2.)], feel=[(23, dict(smile=.55, brow=1.8), .1), (24.28, dict(smile=.30, smirk=.65, arch=.9, brow=1.6), .15), (25.4, dict(smile=.55, smirk=.2, arch=.2, brow=2.4), .25)], blink=[24.27, 25.56]),
    c2=shot(38.5, 41, head=[(24.6, 1, -3, -3), (25.67, 1, -3, -3), (26.1, 0, 1, 1), (26.5, 2, 3, 3), (26.95, -1, 1, 1), (27.16, 4, .5, 4.5), (27.33, 2.5, .5, 4.5)], seed=58, still=.1, say=[('fav', HP, 1, 1.05)], nod=[(26.08, 1.8), (26.62, 2.4)], feel=[(24.6, dict(smile=.45, brow=3.0), .1), (26.3, dict(smile=.55, brow=1.6), .25), (26.9, dict(smile=.70, smirk=.5, brow=1.4), .25)], blink=[], wink=(26.96, .12)),
    c3=shot(41, 45, R6, head=[(28.4, 2, 1, 1), (28.95, 3, -3, -2), (29.45, 0, 2, 2), (30., 3, 1, 0)], look=[(28.52, 14, -6), (29.05, 0, 0), (29.66, 0, 15), (29.96, 0, 0)], seed=64, still=.15, say=[('top', HARD, 1, 1.05)], nod=[(28.72, 2.), (29.30, 2.2)], feel=[(26.3, dict(smile=.45, brow=1.6), .1), (27.62, dict(smile=-.15, brow=2.8, frown=.12), .16), (28.5, dict(smile=-.25, brow=1.2, frown=.15), .25), (29.6, dict(smile=-.15, brow=2.6), .25)], blink=[27.60, 29.04]),
    c4=shot(45, 50, head=[(29, 4, -1, 0), (30., 4, -1, 0), (30.5, 1, 0, 0), (30.95, 4, 0, 0), (31.45, 0, 2, 2), (31.95, 1, -1, 0), (32.45, -1, -3, -2), (32.9, 2, 1, 2), (33.33, 0, 2, 4)], look=[(29, 0, -12), (30.34, 0, 0)], seed=70, still=.15, say=[('top', HARD, 0, 1.05)], nod=[(30.85, 2.8), (31.52, 2.2), (32.30, 1.8), (32.78, 2.4)], breath=[30.02],
            feel=[(29, dict(smile=-.30, brow=1.8, frown=.12), .1), (31.2, dict(smile=.05, brow=2.2, frown=0.), .3), (32.2, dict(smile=.45, brow=1.6), .3), (32.95, dict(smile=.85, brow=2.2), .3)], blink=[30.32, 31.80]),
    # two minutes to midnight, only the sign and the screen are on. She speaks low
    d1=shot(50, 52, head=[(32.3, 1, -4, -2), (33.33, 1, -4, -2), (33.85, 0, 4, 2), (34.4, 2, 1, 1), (34.67, 2, 0, 1)], look=[(32.3, 15, 2), (33.62, -16, 2), (34.12, 0, 0)], seed=77, still=.3, say=[('sleep', SOFT, 0, 1.0)], feel=[(32.3, dict(smile=.20, brow=2.2, lid=.06), .1), (34.1, dict(smile=.30, smirk=.3, brow=1.2), .25)], blink=[33.60, 34.10]),
    d2=shot(52, 56, head=[(33.6, 3, 1, 3), (34.67, 3, 1, 3), (35.2, 2, -2, 0), (35.60, 0, -3, -3), (36.05, 4, 1, 1), (36.55, 1, -3, -2), (37.0, 2, 1, 3), (37.33, 1, 2, 4)], look=[(36.38, 17, 1), (36.84, 0, 0)], seed=83, still=.3, say=[('sleep', SOFT, 1, 1.0)], nod=[(35.58, 2.0), (36.04, 2.4)], feel=[(33.6, dict(smile=.25, brow=1.2, lid=.08), .1), (35.9, dict(smile=.50, smirk=.25, brow=2.2, lid=0.), .25), (36.9, dict(smile=.60, smirk=.45, brow=1.4), .25)], blink=[35.30, 36.82]),
    d3=shot(56, 61.5, R7, head=[(38.3, 2, 0, 0), (38.8, 1, -3, -2), (39.3, 4, 1, 1), (39.75, 1, 1, 0), (40.3, 3, -1, -1), (40.7, 5, 0, 0), (41., 3, 0, 0)], seed=89, still=.3, say=[('house', HARD, 0, 1.0)], nod=[(38.55, 2.), (39.12, 2.6), (40.28, 2.2), (40.55, 1.6)],
             feel=[(36.3, dict(smile=.35, brow=1.4), .1), (37.62, dict(smile=-.40, brow=4.0, squint=.06), .15), (38.5, dict(smile=-.30, brow=.4, squint=.16, frown=.12), .25), (40.2, dict(smile=-.20, brow=1.0, squint=.14), .25)], blink=[37.60, 39.52]),
    d4=shot(61.5, 65.5, head=[(40, 3, 2, 2), (41., 3, 2, 2), (41.45, 2, 4, 1), (41.75, 2, -4, -1), (42.1, 2, 0, 0), (42.55, 4, 0, 1), (42.85, 1, 0, 0), (43.3, 3, 1, 3), (43.67, 2, 1, 3)], look=[(42.84, 0, -15), (43.36, 0, 0)], seed=95, still=.4, say=[('house', HARD, 1, 1.0)], nod=[(42.86, 3.0)], feel=[(40, dict(smile=-.20, brow=.6, squint=.12), .1), (42.4, dict(smile=-.10, brow=.8, squint=.18, arch=.4), .25), (43.1, dict(smile=.20, smirk=.60, arch=.6, brow=1.4, squint=.08), .3)], blink=[42.20, 43.34]),
    d5=shot(65.5, 69, head=[(42.6, 1, -2, -1), (43.67, 1, -2, -1), (44.0, 3, 1, 1), (44.45, 1, -1, 0), (44.95, 0, 4, 1), (45.25, 1, -4, 0), (45.6, 2, 1, 2), (46., 1, 1, 3)], seed=101, still=.3, say=[('never', HP, 1, 1.05)], nod=[(43.95, 2.), (44.46, 2.6), (45.42, 2.)], feel=[(42.6, dict(smile=.10, brow=1.4), .1), (44.5, dict(smile=.30, brow=2.6), .25), (45.4, dict(smile=.65, brow=1.8), .25)], blink=[44.72]),
    # midnight: the lamp of the other office
    e1=dict(pic='b04', a=T(69), b=T(75), seed=17, still=.5, cold=.8, say=[('day', HARD, 1, .95), ('find', HARD, 0, .95)], head=[(45, 6, 5, -2), (46., 6, 5, -2), (46.5, 3, 1, 0), (47.2, 5, -1, 2), (47.8, 4, 1, 1), (48.4, 4, -2, 1), (49.0, 5, -1, 3), (49.36, 7, 0, 4.5), (49.75, 5, 0, 4), (50., 5, 0, 4)], nod=[(46.55, 1.8), (47.35, 1.4), (48.38, 1.2)],
            look=[(45, 10, -2), (46.20, 0, 0)], feel=[(45, dict(squint=.22), .1), (47.5, dict(squint=.24, smirk=.35, arch=.35), .3), (49.2, dict(squint=.26, smirk=.75, arch=.3), .25)], blink=[46.18, 47.86], wink=(49.28, .16)))
play, first, count = cast(SHOTS, VO)
# the phone: (second, px of the photo across the film, where her face is on the screen). Two keys a hair apart would be a jump; here every jump is a shot of its own
CAM = dict(a1=[(T(4), 1290, 540, 800), (T(7), 1250, 540, 796)], a2=[(T(7), 1040, 560, 800), (T(10), 1010, 560, 800)], a3=[(T(10), 1230, 530, 770), (T(15), 1180, 530, 772)], a4=[(T(15), 1130, 552, 768), (T(19), 1090, 552, 770)],
           b1=[(T(19), 1260, 520, 776), (T(24), 1210, 524, 776)], b2=[(T(24), 980, 556, 800), (T(26.5), 960, 556, 800)], b3=[(T(26.5), 1200, 530, 774), (T(30.5), 1160, 530, 776)], b4=[(T(30.5), 1230, 548, 776), (21.96, 1210, 548, 776), (22.36, 1260, 300, 800), (23.16, 1250, 290, 800), (23.50, 1080, 548, 786), (T(36), 1060, 548, 788)],
           c1=[(T(36), 1220, 548, 772), (T(38.5), 1190, 548, 772)], c2=[(T(38.5), 1000, 528, 800), (T(41), 970, 528, 800)], c3=[(T(41), 1210, 540, 772), (T(45), 1170, 540, 774)], c4=[(T(45), 1040, 552, 796), (T(50), 1000, 550, 800)],
           d1=[(T(50), 1220, 540, 790), (T(52), 1200, 540, 790)], d2=[(T(52), 1020, 552, 804), (T(56), 980, 552, 806)], d3=[(T(56), 1190, 536, 770), (T(61.5), 1140, 536, 772)], d4=[(T(61.5), 1010, 540, 786), (T(65.5), 960, 540, 790)], d5=[(T(65.5), 1210, 540, 756), (T(69), 1180, 540, 758)], e1=[(T(69), 1180, 540, 770), (T(75), 1060, 540, 780)])
EASE = lambda k, i: k == 'b4' and i in (1, 3)                                              # she moves aside, and comes back
if __name__ == '__main__': report(SHOTS, play, count, first)

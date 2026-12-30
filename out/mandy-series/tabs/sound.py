"""fast jazz while the windows pile up; "Close them." and it stops; the rest is the HOUSE of the radio"""
MUSIC = 'house'; LOW = ()
OTHER = [(0., 3.12, 'jazz.wav', 0., 1.15)]
UNDER = [(4.75, 5.98, 500, 1.), (9.5, 11., 420, 1.)]
STOP = [(3.12, 4.25), (11., 11.25)]; HUSH = []
_ = lambda t, *n: [(t, *q) if isinstance(q, tuple) else (t, q, 1.) for q in n]; S, K, T, P, C, W = 'swoosh', 'token', 'tick', 'pulse', 'chime', 'wallet'
TA = [.25, .5, .75, 1, 1.125, 1.25, 1.375, 1.5, 1.625, 1.75, 1.875, 2, 2.125, 2.25, 2.375, 2.5, 2.75]
SFX = [q for L in (*[_(a, (K, .45 + .03 * i), ('blip', .6 + .04 * i)) for i, a in enumerate(TA)], _(3.25, S, ('rev', .8)), _(3.40, S), *[_(3.62 + i * .06, (T, 1.8 - .12 * i)) for i in range(9)], _(3.62, (P, 1.)), _(4.27, (C, .55)), _(4.73, S), *[_(5.27 + i * .07, (T, 1.2)) for i in range(8)], _(5.88, (K, .5)), _(5.98, (S, .35)), _(6.75, ('blip', 1.4)), *[_(7. + i * .21, (T, 1.8)) for i in range(9)],
    _(9., (C, .8), (W, .9)), _(9.5, (K, .8)), _(9.75, ('blip', 1.4)), _(10., (T, 1.8)), _(10.25, (T, 1.8)), _(10.5, (P, .8)), _(10.75, (P, .9)), _(11., (P, 1.2), ('rev', .6)), _(11.98, S), _(13.88, (K, .9), (W, .7)), _(14., (C, .75)), _(15.98, S), *[_(16.875 + i * .125, (T, 1.4)) for i in range(3)], _(17.25, (P, .6)))for q in L]

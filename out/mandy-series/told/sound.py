"""the TECHNO of the radio, and nothing at all when nobody told you; under water on Christmas night, until the clock stops"""
MUSIC = 'techno'; LOW = (); OTHER = []
UNDER = [(0., 1.70, 420, .8), (6.25, 9.72, 380, 1.25), (14.5, 16.46, 420, 1.)]
STOP = [(3.72, 5.0), (9.72, 9.98)]; HUSH = [(3.80, 4.98)]
_ = lambda t, *n: [(t, *q) if isinstance(q, tuple) else (t, q, 1.) for q in n]; S, K, T, P, C, W = 'swoosh', 'token', 'tick', 'pulse', 'chime', 'wallet'
SFX = [q for L in (_(.02, (P, .6)), _(1.50, (P, 1.), ('rev', .4)), _(1.71, (S, .5), (K, .5)), *[_(2.75 + i, (T, 2.)) for i in range(2)], _(4.98, (S, .5)), _(6.23, S), *[_(6.5 + i * .5, (T, 1.6)) for i in range(4)], _(7.25, (P, 1.), ('rev', .4)), *[_(8.5 + i * .0625, (T, .7 + .04 * i)) for i in range(20)], _(9.74, (C, .8), (W, .9)),
    _(9.98, S), _(10.03, (P, 1.2), ('rev', .6)), _(10.20, (P, .9)), _(11.02, (K, .9)), _(11.98, S), _(12.74, (K, .8)), _(12.98, ('rev', .7)), _(13.70, (P, .9)), _(13.98, (P, 1.1)), _(14.48, S), _(15.62, ('blip', 1.4)), _(16.04, (C, .55)), _(16.48, S), *[_(17.375 + i * .125, (T, 1.4)) for i in range(3)], _(17.75, (P, .6)))for q in L]

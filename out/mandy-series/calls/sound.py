"""the loud AKU AKU of the callers; when nobody calls back it goes out; she comes with the CITY POP and stays"""
MUSIC = 'city'; LOW = ()
OTHER = [(0., 1.31, 'aku.wav', 4.05, 1.1), (3.25, 4.0, 'aku.wav', 8.05, 1.1)]
UNDER = [(4.0, 5.5, 330, .9), (11.5, 12.70, 420, 1.)]
STOP = [(1.31, 3.25), (5.5, 6.25), (12.70, 12.98)]; HUSH = []
_ = lambda t, *n: [(t, *q) if isinstance(q, tuple) else (t, q, 1.) for q in n]; S, K, T, P, C, W = 'swoosh', 'token', 'tick', 'pulse', 'chime', 'wallet'
SFX = [q for L in (*[_(.25 + i * .125, (K, .7), ('blip', .9)) for i in range(7)], _(1.44, ('rev', .7)), *[_(1.60 + i * .085, (T, 1.9 - .14 * i)) for i in range(7)], _(2.375, (P, .8)), _(3.23, S), _(3.90, (K, 1.), (W, .6)), _(4.0, ('rev', .8)), _(4.25, S), _(4.75, ('blip', 1.3)), _(5.0, ('blip', 1.3)), _(5.25, ('blip', 1.3)), _(5.625, (P, 1.)), _(6.23, (S, .45)), _(6.86, (K, .6)),
    _(7.48, S), _(7.57, (P, .9), (K, .7)), _(8.2, (C, .55)), _(9., S), _(9.62, (C, .7), (W, .9)), _(11.48, S), _(12.70, (P, 1.2), ('rev', .5)), _(12.88, (P, .9)), *[_(14. + i * .25, (K, .9), (T, 1.6)) for i in range(3)], _(14.64, (C, .6)), _(15.48, S), _(15.72, (K, .7)), _(16.3, ('blip', 1.4)), _(16.78, (C, .55)), _(17.48, S), *[_(18.375 + i * .125, (T, 1.4)) for i in range(3)], _(18.75, (P, .6)))for q in L]

"""THE RUG, second by second: where every thing is, in the two rooms (things.py made them), and the floor they share. 120 to the minute: a beat is half a second.
    python3 plan.py day OUT.json · python3 plan.py night OUT.json          (../too-early/plan.py says what they give)"""
import json, math, os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../good-cop/eps'); from put import M, ss, mix, spring, out, save_day, save_night
DUR = 38.; TY = -8.15; RX, RZ, RR, RH = 1.42, 7.2, .875, 3.5
TIP, FLOP = 1.02, 1.25; GRAB, DROP = 14.75, 16.5; BUT, BUT1 = 15.25, 15.52; SOCK, SOCK1 = 15.74, 16.06; TUG = (25.5, 26.0); YANK = 28.06; SLIP, THUD, HATU, HATL = 28.84, 29.30, 29.62, 30.0
DAY = [(0, 3), (13.5, 17.5), (23, 25), (30.5, 32)]; NIGHT = [(3, 6.5), (9, 13.5), (19, 23), (26.5, 28), (856 / 30, 30.5), (33.5, 35.5)]; FLOOR = [(25, 26.5), (28, 856 / 30)]; VIEW = dict(p=[0, -9.5, 13.5], to=[0, .42, 0], fov=36)


def look(t):
    if any(a <= t < a + .10 for a in (4.9, 10.6, 12.3, 20.9)): return 'shut'
    for a, b, l in ((0, .62, 'sleep'), (.62, 3, 'shut'), (3, 3.75, 'sleep'), (3.75, 5.9, 'open'), (5.9, 6.5, 'fear'), (9, 12.95, 'open'), (12.95, 13.5, 'fear'), (13.5, GRAB, 'sleep'), (GRAB, DROP - .1, 'fear'), (DROP - .1, 17.5, 'dizzy'), (19, 21.2, 'open'), (21.2, 23, 'fear')):
        if a <= t < b: return l
    return 'sleep'


def rug(t):
    L = np.linalg.inv(M(-RR, 0, 0))
    if t < 6.5:                                                                       # he is so tired that he falls over
        if t < .62: return M(RX, TY, RZ, 0, 0, .012 * math.sin(t * 3))
        k = .5 - .5 * math.cos(min(1, max(0, (t - .62) / (TIP - .62))) * math.pi) if t < TIP else 1.; a = -.07 * k                       # first a little the other way
        if t >= TIP: u = min(1, (t - TIP) / (FLOP - TIP)); a = mix(-.07, math.pi / 2, u ** 2.2); v = t - FLOP; a -= .10 * math.exp(-v * 7) * abs(math.sin(v * 15)) if v > 0 else 0
        sl = .95 * ss(t, TIP, FLOP + .12); p = M(RX - RR + sl, TY, RZ) @ M(0, 0, 0, 0, 0, a) @ M(RR, 0, 0) if a > 0 else M(RX + RR, TY, RZ) @ M(0, 0, 0, 0, 0, a) @ M(-RR, 0, 0); return p @ M(0, 0, 0, q=.5 * spring([(FLOP, 1.)], t))
    if GRAB <= t < 17.5:
        u = ss(t, GRAB, GRAB + .30); d = ss(t, DROP - .20, DROP); up = u * (1 - d); a = math.pi * (ss(t, GRAB + .02, GRAB + .30) + ss(t, DROP - .36, DROP - .02)); sh = ss(t, 15.05, 15.15) * (1 - ss(t, 16.10, 16.2)); x = mix(RX, .75, up) + .20 * sh * math.sin(t * 52); y = TY + 1.55 * up + .22 * sh * abs(math.sin(t * 52 + .6)); q = 1.1 * spring([(DROP, 1.)], t); return M(x, y + RH / 2, RZ, 0, 0, a + .10 * sh * math.sin(t * 52 + 1.)) @ M(0, -RH / 2, 0, q=q)
    w = .5 * spring([(13., .8), (21.3, .5)], t) + .018 * math.sin(t * 61) * (ss(t, 12.95, 13.0) + (ss(t, 21.3, 21.5) if t < 23 else 0)); return M(RX + .03 * math.sin(t * 57) * (ss(t, 21.3, 21.5) if 19 <= t < 23 else ss(t, 12.95, 13.) if t < 13.5 else 0), TY, RZ, 0, 0, .0, q=w)


def falls(t, a, z, p0, p1, turn, rest):
    """something drops out of him at a, and is on the table at z"""
    if t < a: return None
    if t < z: u = (t - a) / (z - a); return M(mix(p0[0], p1[0], u), mix(p0[1], p1[1], u * u), mix(p0[2], p1[2], u), rest[0], rest[1] + turn[0] * (1 - u), rest[2] + turn[1] * (1 - u))
    v = t - z; h = .34 * abs(math.sin(v * 15)) * math.exp(-v * 9); return M(p1[0], p1[1] + h, p1[2], *rest, q=1.6 * spring([(z, 1.)], t))


def mat(t):
    l = 'open'
    if 19 <= t < 23: l = 'left' if 20.0 <= t < 20.35 else 'shut' if 19.55 <= t < 19.65 or 20.35 <= t < 20.45 else 'fear' if t >= 21.4 else 'open'
    if 26.5 <= t < 30.5: l = 'fear' if t >= SLIP + .1 else 'shut' if 26.9 <= t < 27. else 'open'
    if 23 <= t < 25: l = 'shut' if 23.5 <= t < 23.6 else 'open'
    if 30.5 <= t < 32: l = 'shut' if 31.2 <= t < 31.3 else 'fear'
    if t >= 33.5: l = 'left' if 34.1 <= t < 34.9 else 'shut' if 34. <= t < 34.1 or 34.9 <= t < 35. else 'fear'
    bow = .16 * ss(t, 19.72, 19.86) * (1 - ss(t, 20.02, 20.16)) if t < 21 else 0.; return [l, M(-1.92, TY, 7.9, .20, bow, 0, .95, 1.1 * spring([(19.3, .6), (20.56, 1.), (HATL, .5)], t))]


def flat(t):
    """on the floor: crooked; a tug, another one, each with a wave that runs up the rug; and then it is gone. → how it is turned, how far it has come, its waves (bl.py, bend)"""
    a, y, B = -.17, 0., []
    for s, k in zip(TUG, (.8, 1.)):
        u = t - s; a += .035 * ss(u, 0, .12); y += -.24 * ss(u, 0, .09) + .07 * (math.exp(-u * 9) * math.sin(u * 40) if u > 0 else 0)
        if 0 < u < .42: B.append([-4.2 + 8.6 * u / .40, .85 * k * ss(u, 0, .06) * (1 - .55 * u / .42), .42])
    u = t - YANK
    if u > 0: a *= 1 - ss(u, 0, .22); y -= 25 * u * u + .25 * ss(u, 0, .05); B += [[-3.4 + 15 * u, .80 * ss(u, 0, .05) * (1 - ss(u, .30, .50)), .55], [3.9 - 3.4 * u, 1.1 * ss(u, .12, .30), .9]]
    return a, y, [[round(q, 3) for q in b] for b in B if b[1] > .01]
def boots(t):
    """her feet: the waves go under them; then the rug takes them along, over the line into the morning, and up they go"""
    u = t - YANK; z0, hip = -2.35, 9.
    if u <= 0: r = sum(.17 * k * math.exp(-v * 7) * math.sin(v * 26) for s, k in zip(TUG, (.8, 1.)) for v in [t - s - .07] if v > 0); return M(0, .10 + .25 * abs(r), z0 - .06 * ss(t, TUG[0], TUG[0] + .1), .05 * r, -.55 * r, 0)
    f = 1.75 * (min(u, .6) / .46) ** 1.9; go = 25 * min(u, .16) ** 2 + 8 * max(0, u - .16); d = 20 * max(0, u - .10) ** 2; return M(0, .10 + hip - d, z0 + .55 * go, 0, -f, .10 * ss(u, .1, .5)) @ M(0, -hip, 0)


def legs(t):
    """behind the table: her soles, after the fall. Her hat comes down on them"""
    if t < THUD - .10: return None
    u = t - THUD + .10; up = 1 - math.exp(-u * 9) * math.cos(u * 11); v = t - HATL; dip = .9 * math.exp(-v * 6) * math.sin(min(1, v / .05) * math.pi / 2) * math.cos(v * 17) if v > 0 else 0; w = .05 * math.exp(-max(0, t - 30.22) * 9) * math.sin((t - 30.22) * 40) if t > 30.22 else 0
    return M(1.9, -19 + 14.1 * up - dip, -7.2, -.06 + w, -math.pi / 2 - .10 + .35 * math.exp(-u * 6) * math.cos(u * 14), 0, 2.2)


def world(t):
    o = {}
    if t < 23 and not 6.5 <= t < 9: o['rug'] = [look(t), rug(t)]
    b = falls(t, BUT, BUT1, (.75, TY + 1.7, RZ + .2), (-.10, TY, 10.6), (7., 2.), (0., 0, 0)); s = falls(t, SOCK, SOCK1, (.75, TY + 1.6, RZ + .3), (-1.35, TY, 9.4), (1.2, -5.5), (-.25, 0, 0))
    if b is not None: o['button'] = ['', b]
    if s is not None: o['sock'] = ['', s if t < 19 else M(-.55, TY, 9.9, -.5) if 23 <= t < 26 or 30.5 <= t < 32 else M(-.35, TY, 10.9, -.5)]
    if 19 <= t < 25 or 26.5 <= t < 32 or t >= 33.5: o['mat'] = mat(t); o['case'] = ['', M(-3.05, TY, 9.1, .45, s=.72)]
    if 28.5 <= t < 30.5:
        q = legs(t); v = t - THUD
        if q is not None: o['boots'] = ['', q]
        if v > 0: j = math.exp(-v * 6.5) * abs(math.sin(v * 13)); [o.__setitem__(k, [o[k][0], M(0, h * j, 0) @ o[k][1]]) for k, h in (('mat', .62), ('sock', .95), ('button', 1.2), ('case', .5)) if k in o]      # the table jumps
    return o


if __name__ == '__main__':
    if sys.argv[1] == 'day':
        X = {}; base = lambda w, do, **k: dict(do=do, floor=w, view=VIEW, crop=[0, .54] if w == 'day' else [.46, 1], **k); put3 = lambda t: (lambda a, y, B: M(0, 0, -y) @ M(0, 0, 0, a))(*flat(t)); L = lambda m: [round(float(x), 4) for x in m.ravel()]
        for a, b in FLOOR:
            for n in range(round(a * 30), round(b * 30)):
                t = n / 30; B = flat(t)[2]; l = 'up' if t < 25.5 else 'fear'; go = t > YANK; D_ = dict(flat=[l, put3(t)]); N = dict(flat=[l + '-n', put3(t)], boots=['', boots(t)])
                if go: D_['boots'] = N['boots']
                k = dict(bend=dict(flat=B)) if B else {}; mv = lambda O: dict(move={q: [L(f(t - 1 / 30)), L(f(t + 1 / 30))] for q, f in (('flat', put3), ('boots', boots)) if q in O}) if go else {}
                X[f'f{n}'] = base('day', D_, **k, **mv(D_)); X[f'n{n}'] = base('night', N, **k, **mv(N))
        save_day(sys.argv[2], world, DAY, extra=X, crop=[0, .62])
    else: save_night(sys.argv[2], world, NIGHT)

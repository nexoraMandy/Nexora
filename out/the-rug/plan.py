"""THE RUG, second by second: where every thing is, in the two rooms (things.py made them), and the floor they share. 120 to the minute: a beat is half a second.
    python3 plan.py day OUT.json · python3 plan.py night OUT.json          (../too-early/plan.py says what they give)"""
import json, math, os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../good-cop/eps'); from put import M, ss, mix, spring, out, save_day, save_night
DUR = 38.; TY = -8.15; RX, RZ, RR, RH = 1.42, 7.2, .875, 3.5
TIP, FLOP = 1.02, 1.25; GRAB, DROP = 14.75, 16.5; BUT, BUT1 = 15.25, 15.52; SOCK, SOCK1 = 15.74, 16.06; TUG = (25.5, 26.0); YANK = 28.0; FALL, HATF, HATL = 28.75, 29.5, 29.86
DAY = [(0, 3), (13.5, 17.5), (23, 25), (30.5, 32)]; NIGHT = [(3, 6.5), (9, 13.5), (19, 23), (26.5, 28), (28.5, 30.5), (33.5, 35.5)]; FLOOR = [(25, 26.5), (28, 28.5)]; VIEW = dict(p=[0, -9.5, 13.5], to=[0, .42, 0], fov=36)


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
    if 26.5 <= t < 30.5: l = 'fear' if t >= FALL + .1 else 'shut' if 26.9 <= t < 27. else 'open'
    if 23 <= t < 25: l = 'shut' if 23.5 <= t < 23.6 else 'open'
    if 30.5 <= t < 32: l = 'shut' if 31.2 <= t < 31.3 else 'fear'
    if t >= 33.5: l = 'left' if 34.1 <= t < 34.9 else 'shut' if 34. <= t < 34.1 or 34.9 <= t < 35. else 'fear'
    bow = .16 * ss(t, 19.72, 19.86) * (1 - ss(t, 20.02, 20.16)) if t < 21 else 0.; return [l, M(-1.92, TY, 7.9, .20, bow, 0, .95, 1.1 * spring([(19.3, .6), (20.56, 1.), (29.1, .8), (HATL, 1.)], t))]


def flat(t):
    """on the floor: crooked; a tug, another one; and then it is gone"""
    a, y = -.17, 0.
    for s in TUG: u = t - s; a += .035 * ss(u, 0, .12); y += -.16 * ss(u, 0, .10) + .05 * (math.exp(-u * 9) * math.sin(u * 40) if u > 0 else 0)
    if t >= YANK: u = t - YANK; a *= 1 - ss(u, 0, .1); y -= 62 * u * u
    return a, y
def boots(t):
    """her feet go out from under her: toes up, and away with the rug"""
    k = max(0., t - YANK - .05); return M(0, .10 + 9 * k * k, -2.35 + 26 * k * k, 0, -5.5 * k ** 1.3, 0)


def world(t):
    o = {}
    if t < 23 and not 6.5 <= t < 9: o['rug'] = [look(t), rug(t)]
    b = falls(t, BUT, BUT1, (.75, TY + 1.7, RZ + .2), (-.10, TY, 10.6), (7., 2.), (0., 0, 0)); s = falls(t, SOCK, SOCK1, (.75, TY + 1.6, RZ + .3), (-1.35, TY, 9.4), (1.2, -5.5), (-.25, 0, 0))
    if b is not None: o['button'] = ['', b]
    if s is not None: o['sock'] = ['', s if t < 19 else M(-.55, TY, 9.9, -.5) if 23 <= t < 26 or 30.5 <= t < 32 else M(-.35, TY, 10.9, -.5)]
    if 19 <= t < 25 or 26.5 <= t < 32 or t >= 33.5: o['mat'] = mat(t); o['case'] = ['', M(-3.05, TY, 9.1, .45, s=.72)]
    return o
def fall(t): return 0. if t < FALL else 30 * (t - FALL) ** 2


if __name__ == '__main__':
    if sys.argv[1] == 'day':
        X = {}; base = lambda w, do, **k: dict(do=do, floor=w, view=VIEW, crop=[0, .54] if w == 'day' else [.46, 1], **k)
        for n in range(round(FLOOR[0][0] * 30), round(FLOOR[0][1] * 30)):             # the two tugs
            t = n / 30; A, y = flat(t); l = 'up' if t < 25.5 else 'fear'; F = M(0, 0, -y) @ M(0, 0, 0, A); wob = .02 * sum(math.exp(-(t - s) * 8) * math.sin((t - s) * 38) for s in TUG if t > s); X[f'f{n}'] = base('day', dict(flat=[l, F])); X[f'n{n}'] = base('night', dict(flat=[l + '-n', F], boots=['', M(0, .10, -2.35, wob * 1.5)]))
        for w in ('day', 'night'): X['e' + w] = base(w, {})                          # and the big one, in layers: the floor, the rug, the boots, so that what is fast can be smeared (scene.py)
        for n in range(round(FLOOR[1][0] * 30), round(FLOOR[1][1] * 30)):
            t = n / 30; A, y = flat(t); F = M(0, 0, -y) @ M(0, 0, 0, A)
            if y > -13: X[f'f{n}'] = base('day', dict(flat=['fear', F]), ghost=1); X[f'n{n}'] = base('night', dict(flat=['fear-n', F]), ghost=1)
            X[f'b{n}'] = base('night', dict(boots=['', boots(t)]), ghost=1)
        save_day(sys.argv[2], world, DAY, extra=X, crop=[0, .62])
    else: save_night(sys.argv[2], world, NIGHT)

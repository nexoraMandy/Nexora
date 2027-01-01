"""What the things do in the room of the good cop, and when: read by scene.py (pictures), states.py (Blender) and sound.py. Seconds of the film. The noir pictures have the same lists in cop.js."""
import math
CAM = [15, .1, -3.5, 0, -.02]; WX, WZ, WS = 1.15, 7.2, 1.62
SQ = [(1.50, 1.1), (4.50, .9), (18.92, .7), (19.55, 1.2)]                     # the whale squeaks: when, how hard
SQC = [(19.60, 1.6), (33.50, 1.2), (33.72, .8)]                                 # and his lawyer
POP, UP = 19.5, 20.0                                                            # the cap; and the whale
ss = lambda x, a, b: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, (x - a) / (b - a)))); mix = lambda a, b, k: a + (b - a) * k


def press(L, t):
    """squeezed, and back, like rubber"""
    return sum(k * math.exp(-(t - s) * 7.5) * math.sin(min(1, (t - s) / .05) * math.pi / 2) * math.cos((t - s) * 21) for s, k in L if 0 <= t - s <= .7)


def air(t):
    if t < 11: return 1.
    if t < 15: u = ss(t, 12.10, 13.05); return 1 + .44 * u + .05 * math.sin((t - 13.05) * 26) * math.exp(-(t - 13.05) * 6) * (t > 13.05) + .018 * math.sin(t * 40) * u * (1 - u) * 4
    return 1.36 - .12 * ss(t, POP, UP)


def state(t):
    """what stands on the table at t (None: nothing of it is seen)"""
    r = lambda *v: [round(x, 3) for x in v]; c = dict(cam=CAM, crop=[0, .60])
    if t < 2: return dict(c, w=r(WX, WZ, WS, -.20, 1., press(SQ, t), 0, 0))
    if 3.5 <= t < 5: u = ss(t, 3.94, 4.16); v = t - 4.16; x = mix(-7., -1.9, u) + (.16 * math.exp(-v * 12) * math.sin(v * 40) if v > 0 else 0); return dict(c, w=r(WX, WZ, WS, -.20, 1., press(SQ, t), 0, 0), box=r(x, 9.4, .30 - .25 * (1 - u)))
    if 11 <= t < 13.5: a = air(t); return dict(c, w=r(WX + .12 * (a - 1), WZ, WS, -.20, a, .5 * press([(13.06, 1.)], t), 0, 0), box=[-1.9, 9.4, .3])
    L = dict(c=r(-2.05, WZ + 1.3, .74, .30, 1., press(SQC, t), 0, 0), case=[-2.9, 9.6, .5, .72])
    if 18 <= t < 20.5:
        sh = ss(t, POP, POP + .12) * (.5 + .5 * ss(t, POP, UP)); k = max(0., t - UP); lift = 26 * k ** 1.7; s = dict(c, **L, w=r(1.45 - 4.2 * k + .05 * sh * math.sin(t * 97), WZ - .6, WS, -.26 + .05 * sh * math.sin(t * 83) + k * 5, air(t), press(SQ, t) + .35 * sh * math.sin(t * 61), .06 * sh * math.sin(t * 71) + k * 1.6, lift), crop=[0, .60] if t < POP else [0, 1]); p = t - POP; s['plug'] = None if p > .30 else round(max(0, p) * 34, 3); s['w'] = s['w'] if lift < 13 else None; return {a: b for a, b in s.items() if a != 'w' or b}
    if 21 <= t < 22: return dict(c, **L)
    if 31.5 <= t < 34: q = ss(t, 33.1, 33.5) * .10; return dict(c, c=r(2.0 + .03 * q * 10 * math.sin(t * 90), 8.0, 1.12, -.34, 1., press(SQC, t) + q * math.sin(t * 74), 0, 0), case=[.25, 9.4, .25, 1.0])
    return None


def flight(t):
    """the whale in the air, by itself: [x, y, z, turns, size, air], and if it is in front of her"""
    f = lambda a, z, p0, p1, k, ar, sd: (lambda u: [round(v, 3) for v in (mix(p0[0], p1[0], u), mix(p0[1], p1[1], u) + 2. * math.sin(u * 2 * math.pi + sd), mix(p0[2], p1[2], u), u * k * 4.3 + sd, u * k * 5.9 + 2 * sd, u * k * 3.1, WS, ar)])((t - a) / (z - a))
    if 21. <= t < 21.34: return f(20.94, 21.34, (7., .5, -5), (-9., 2., -6), 1.3, .9, 2), 0
    if 21.58 <= t < 21.98: return f(21.56, 21.98, (-9., -6, 9.), (9., -2., 10), 1.4, .8, 5), 1
    if 22.24 <= t < 22.94: return f(22.22, 22.94, (-7.5, -3.2, 4.), (7.5, -3.2, 4.), 1.9, .7, 4), 1
    return None

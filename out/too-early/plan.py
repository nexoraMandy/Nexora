"""TOO EARLY, second by second: where every thing on the table is, in the two rooms (things.py made them). 120 to the minute: a beat is half a second.
    python3 plan.py day OUT.json      every different picture Blender has to draw, once; and which one shows when (30 a second)
    python3 plan.py night OUT.json    the same things 60 times a second, for cop.js"""
import json, math, sys, numpy as np
DUR = 34.; TY = -8.15; TX, TZ, TS = .84, 7.0, .94
# when the toast comes out, and what is on it; when it goes in again
POP = [(1.25, 'no'), (3.25, 'yes'), (5.5, 'home'), (7.25, 'know'), (14., 'lucky')]; SINK = [2.42, 4.9, 6.52, 18.6]; RISE = (22.75, 24.0); CROC = 25.58; BYE = 33.25; SQC = [(16.5, 1.3), (16.72, .8)]; BUT = 3.62
DAY = [(0, 4.5), (15, 18), (25.5, 27.5), (29.5, 31.5)]; NIGHT = [(4.5, 8), (10, 15), (19.5, 25.5), (27.5, 29.5)]
ss = lambda x, a, b: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, (x - a) / (b - a)))); mix = lambda a, b, k: a + (b - a) * k
spring = lambda L, t, f=21, d=7.5: sum(k * math.exp(-(t - s) * d) * math.sin(min(1, (t - s) / .05) * math.pi / 2) * math.cos((t - s) * f) for s, k in L if 0 <= t - s <= .8)


def M(x, y, z, yaw=0., pitch=0., roll=0., s=1., q=0.):
    """place, turned, and pressed (q) on its own foot"""
    a, b, c = yaw, pitch, roll; Ry = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]); Rx = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]]); Rz = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]]); R = Ry @ Rx @ Rz @ np.diag([1 + .05 * q, 1 - .10 * q, 1 + .05 * q]) * s; m = np.eye(4); m[:3, :3] = R; m[:3, 3] = (x, y, z); return m
shake = lambda t: ss(t, 20.5, 21.6) * (1 - ss(t, 23.9, 24.05)) * (.35 + .65 * ss(t, 21.2, 22.4))


def toast(t):
    """→ which word, how high, leaning; None when it is inside"""
    lo, up = .12, 2.28
    if t >= 24.5 - 1e-6 and t < CROC - .05: return 'me', up + .50, 0.
    if t >= CROC - .05: return 'bit', up, .03 * spring([(CROC - .05, 1.)], t)
    if t >= RISE[0]: u = (t - RISE[0]) / (RISE[1] - RISE[0]); k = min(1, max(0, u)); k = .55 * k + .45 * ss(k, 0, 1); return 'me', mix(lo, up + .50, k) + .018 * math.sin(t * 71) * (k < 1), .012 * math.sin(t * 57) * (k < 1)
    p = [q for q in POP if t >= q[0] - 1e-6]
    if not p: return None
    a, w = p[-1]; u = t - a; s = [q for q in SINK if q > a]; s = s[0] if s else 99.
    if t >= s + .14: return None
    if t >= s: return w, mix(up, lo, ((t - s) / .14) ** 1.6), 0.
    if u < .07: return w, mix(lo, up + .35, (u / .07) ** .8), 0.
    if u < .46: k = (u - .07) / .39; return w, up + .35 * (1 - k) + 3.1 * k * (1 - k), .10 * math.sin(k * math.pi) * (1 if w in ('no', 'home', 'lucky') else -1)
    if u < .60: k = (u - .46) / .14; return w, up + .45 * k * (1 - k), 0.
    return w, up, 0.


def look(t):
    """the face of the toaster"""
    if any(a <= t < a + .10 for a in (.62, 2.30, 4.15, 6.3, 11.2, 12.7, 15.9, 17.6, 20.1, 28.9, 30.9)): return 'shut'
    for a, b, l in ((3.75, 4.5, 'left'), (7.25, 8, 'smug'), (10, 13.9, 'up'), (14., 15, 'smug'), (16.45, 18, 'left'), (20.5, 24., 'fear'), (24., 25.5, 'down'), (25.5, 27.5, 'fear'), (27.5, 29.5, 'down'), (29.5, 30.6, 'left')):
        if a <= t < b: return l
    return 'up'


def world(t):
    o = {}; k = shake(t); jx, jr = .035 * k * math.sin(t * 83), .012 * k * math.sin(t * 67 + 1); rec = [(a, .9) for a, _ in POP] + [(s + .12, .6) for s in SINK] + [(24., .35), (CROC, .5)]; q = spring(rec, t)
    if t >= 31.5:                                                                     # on the black card
        if t < BYE: return {}
        u = t - BYE; h = mix(-10.6, -5.8, min(1, u / .09)) if u < .09 else -5.8 + 3.0 * (lambda k: k * (1 - k))(min(1, (u - .09) / .36)); return dict(toast=['bye', M(0, h - 2.4, 9., 0, 0, .05 * math.sin(min(1, u / .45) * math.pi), 1.25)])
    B = M(TX + jx, TY, TZ, -.10 + .0, 0, jr, TS, q); o['toaster'] = [look(t), B]; w = toast(t); low = 1. if w is None else 0.
    if w and t >= RISE[0] and t < RISE[1]: low = 1 - ss(t, *RISE)
    for s in SINK: low = max(low, ss(t, s - .02, s + .10) if t >= s - .02 and w else 0.)
    for a, _ in POP:
        if 0 <= t - a < .06: low = 1 - (t - a) / .06
    o['lever'] = ['', B @ M(0, -1.02 * low, 0)]
    if w: o['toast'] = [w[0], B @ M(0, w[1], .40, 0, 0, w[2])]
    for a, _ in POP + [(CROC, '')]:                                                   # crumbs jump with it
        u = t - a
        if 0 < u < .62:
            for i in range(6): r = np.random.default_rng(int(a * 8) * 10 + i); vx, vy, vz, x0 = r.uniform(-4, 4), r.uniform(5, 10.5), r.uniform(.5, 4), r.uniform(-1., 1.); y = 2.7 + vy * u - 24 * u * u; y > .05 and o.__setitem__(f'bits{i}', [str(i), B @ M(x0 + vx * u, y, .5 + vz * u, u * 9 * i, u * 13, u * 7)])
    if BUT <= t < 4.5 or t >= 25.5: u = 1 - (1 - min(1, max(0, (t - BUT) / .20))) ** 3; v = t - BUT - .2; x = mix(-7., -1.66, u) + (.13 * math.exp(-v * 11) * math.sin(v * 38) if v > 0 else 0); o['butter'] = ['', M(x, TY, 9.9, .18, s=.94)]
    if t >= 15: o['lawyer'] = ['', M(-2.15, TY, 8.1, .30, s=.76, q=1.5 * spring(SQC, t))]; o['case'] = ['', M(-3.02, TY, 9.2, .5, s=.72)]
    if t >= CROC: o['crumbs'] = ['', M(TX, TY, TZ)]
    return o


def out(W): return {k: [v, [round(float(x), 4) for x in m.ravel()]] for k, (v, m) in W.items()}
if __name__ == '__main__':
    if sys.argv[1] == 'day':
        S, A, seen = {}, {}, {}
        for n in range(int(DUR * 30)):
            t = n / 30
            if not (any(a - 1e-6 <= t < b - 1e-6 for a, b in DAY) or t >= BYE - 1e-6): continue
            w = dict(do=out(world(t)), crop=[0, .62], table=int(t < 31.5)); k = json.dumps(w, sort_keys=True); seen.setdefault(k, f't{len(seen):03d}'); S[seen[k]] = w; A[str(n)] = seen[k]
        json.dump(dict(states=S, at=A), open(sys.argv[2], 'w')); print(len(S), 'pictures to make,', len(A), 'shown')
    else:
        o = {str(n): out(world(n / 60)) for a, b in NIGHT for n in range(int(a * 60), int(b * 60) + 2)}; json.dump(o, open(sys.argv[2], 'w'), separators=(',', ':')); json.dump([[a, b, '1008x1792'] for a, b in NIGHT], open(sys.argv[2].replace('night.json', 'cuts.json'), 'w')); print(len(o), 'moments of the night')

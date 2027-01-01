"""WHO PAID YOU?, second by second: where every thing is, in the two rooms (things.py made them). 120 to the minute: a beat is half a second. He repeats what he hears (bird.py), his beak moves with it, and there is one sentence he does not repeat.
    python3 plan.py day OUT.json · python3 plan.py night OUT.json          (../too-early/plan.py says what they give)"""
import json, math, os, sys, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/../good-cop/eps'); from put import M, ss, mix, spring, out, save_day, save_night
DUR = 40.; TY = -8.15; BX, BZ, BS = 1.48, 7.0, 1.02; HINGE = (0, .14, .50); BEAK = json.load(open(D + '/beak.json'))
DAY = [(0, 5), (19, 25), (28, 33.5)]; NIGHT = [(5, 13.5), (15.5, 19), (25, 28), (33.5, 36.5)]; BLACK = (38., 40.); POP = 38.25
GIVE, AT1, B1, B2 = 29.50, 29.90, 29.95, 30.30                                     # the cracker comes; the first bite, and the last


def track(P, t):
    """from one number to the next, softly: [(second, value)]"""
    if t <= P[0][0]: return P[0][1]
    for (a, x), (b, y) in zip(P, P[1:]):
        if t < b: return mix(x, y, ss(t, a, b))
    return P[-1][1]


def beak(t):
    for b in BEAK.values():
        i = (t - b['t']) * 60
        if 0 <= i < len(b['e']) - 1: k = int(i); return .46 * mix(b['e'][k], b['e'][k + 1], i - k)
    if 7.84 <= t < 8.24: return .30 * ss(t, 7.84, 7.94) * (1 - ss(t, 8.12, 8.24))                     # he was going to say it, too
    for s, d in ((B1, .30), (B2, .34)):
        if s - .08 <= t < s: return .55 * ss(t, s - .08, s - .02)
        if s <= t < s + d: return .12 * abs(math.sin((t - s) * 22))
    return 0.


# his head: to the side (+: to the right of the picture), down, and on one side; seconds
HY = [(0, -.10), (1.3, -.10), (1.5, -.55), (2.5, -.55), (2.66, -.12), (3.4, -.15), (3.6, -.60), (4.9, -.60), (5, -.62), (7.84, -.62), (8.26, -.50), (8.42, .55), (9.0, .55), (9.1, -.62), (9.9, -.62), (10.0, -.18), (10.6, -.18), (10.8, -.62), (12.2, -.62), (12.3, -.15), (13.5, -.15),
      (15.5, -.72), (16.9, -.72), (19, -.72), (19.01, -.5), (20.2, -.5), (21.95, -.5), (22.05, -.05), (22.6, -.05), (22.8, -.5), (25, -.5), (25.01, -.62), (26.5, -.62), (26.62, -.12), (28, -.12), (28.01, -.5), (29.5, -.55), (29.9, -.62), (30.65, -.5), (30.85, -.5), (30.95, -.08), (31.9, -.10), (32.1, -.5), (33.5, -.5), (33.51, -.10), (35.15, -.10), (35.35, .62), (36.5, .62), (38, 0.), (40, 0.)]
HP = [(0, -.12), (1.3, -.12), (1.5, .0), (2.6, .0), (2.7, -.10), (3.4, 0), (7.84, 0), (8.4, -.12), (9., -.12), (9.1, .05), (15.5, .12), (19, .12), (19.01, 0), (22., 0), (22.1, -.12), (22.7, 0), (29.5, 0), (29.88, .20), (30.1, .0), (30.28, .20), (30.5, -.05), (30.95, -.14), (31.9, -.05), (33.5, 0), (38, -.14), (40, -.14)]
HR = [(0, 0), (1.5, 0), (1.9, .28), (2.5, .28), (2.66, 0), (3.5, 0), (3.9, -.26), (5, -.2), (5.01, 0), (6.3, 0), (6.6, .24), (7.7, .24), (7.9, 0), (9.2, 0), (9.5, .22), (9.9, .22), (10., 0), (11.2, 0), (11.6, -.24), (12.2, -.24), (12.3, 0), (15.5, 0), (17., 0), (17.4, .18), (19, .18), (19.01, 0), (19.8, .25), (21.9, .25), (22., 0), (22.9, 0), (23.3, -.22), (25, -.22), (25.01, 0), (25.8, .26), (26.5, .26), (26.6, 0), (28.1, 0), (28.5, -.25), (29.5, -.1), (30., 0), (32.1, 0), (32.5, .25), (33.5, .25), (33.51, 0), (38, 0), (40, 0)]
def flaps(t):
    """both wings: when he is pleased with himself"""
    o = .0
    for a, d, k in ((.08, 1.25, 1.25), (2.62, .75, .7), (10.0, .5, .35), (12.28, .9, .75), (22.02, .6, 1.1), (26.6, .9, .6), (30.92, 1., 1.25), (38.40, .9, 1.35)):
        if a <= t < a + d: u = t - a; o = max(o, k * ss(u, 0, .09) * (1 - ss(u, d - .22, d)) * (.80 + .20 * math.sin(u * 26)))
    return o


def look(t):
    if t < 5: return 'shut' if 1.36 <= t < 1.46 or 3.40 <= t < 3.50 else 'wide' if t < 1.3 or 2.6 <= t < 3.4 else 'open'
    if t < 13.5: return 'shut' if 8.28 <= t < 8.36 or 9.0 <= t < 9.08 or 11.6 <= t < 11.7 else 'left' if 8.36 <= t < 9.0 else 'wide' if 9.94 <= t < 10.6 or 12.24 <= t < 13.3 else 'open'
    if t < 19: return 'shut' if 17.3 <= t < 17.38 else 'half'
    if t < 25: return 'shut' if 21.9 <= t < 22. or 23.2 <= t < 23.3 else 'wide' if 22 <= t < 22.7 else 'open'
    if t < 28: return 'shut' if 25.5 <= t < 25.6 else 'wide' if 26.5 <= t < 27.7 else 'open'
    if t < 33.5: return 'shut' if 28.6 <= t < 28.7 or B1 <= t < B1 + .22 or B2 <= t < B2 + .46 or 32.3 <= t < 32.4 else 'wide' if GIVE + .08 <= t < B1 or 30.9 <= t < 31.9 else 'open'
    if t < 38: return 'shut' if 34.0 <= t < 34.1 or 35.2 <= t < 35.3 else 'left' if t >= 35.3 else 'open'
    return 'wide'


def bird(t, x=BX, y=TY, z=BZ, s=BS, perch=True, hat=False):
    talk = beak(t); hop = .05 * sum(abs(math.sin((t - b['t']) * 11)) for b in BEAK.values() if b['t'] <= t < b['end']); q = spring([(1.3, .3), (3.35, .3), (8.3, .4), (22.65, .3), (B1, .5), (B2, .6), (31.9, .3), (POP, 1.3)], t)
    by = -.10; P = M(x, y, z, by, s=s); F = P @ M(0, 1.66 + hop, 0, 0, 0, .03 * math.sin(t * 2.1), q=.7 * q); N = F @ M(0, 1.93 + .04 * talk, -.08) @ M(0, 0, 0, track(HY, t), track(HP, t) - .10 * talk, track(HR, t)); l = look(t); w = flaps(t) + .025 * math.sin(t * 2.1)
    o = dict(body=['', F], head=[l, N], jaw=['', N @ M(*HINGE) @ M(0, 0, 0, 0, talk) @ np.linalg.inv(M(*HINGE))], wingr=['', F @ M(.76, 1.60, .04, 0, 0, w)], wingl=['', F @ M(-.76, 1.60, .04, 0, 0, -w)])
    if perch: o['perch'] = ['', P]
    o['hat' if hat else 'crest'] = ['', N @ M(.02, 1.10, -.05, 0, -.12, .12, s=.76)] if hat else ['up' if l == 'wide' else '', N]; return o


def world(t):
    if t >= BLACK[0] - .5: return {} if t < POP else bird(t, 0., TY + .95 - 6.2 * (1 - ss(t, POP, POP + .16)), 7., 1.28)
    o = bird(t, hat=15.5 <= t < 19)
    if 28 <= t < 33.5:                                                             # his opinion is for sale
        m = np.array(o['head'][1]); at = (m @ np.array([0, .02, 1.30, 1]))[:3]                                                                          # in front of his beak
        if GIVE <= t < B2: u = ss(t, GIVE, AT1); o['cracker'] = ['bit' if t >= B1 else '', M(mix(-1.2, at[0] - .28, u), mix(TY - 2.6, at[1] - .12, u) - .10 * ss(t, B1, B1 + .1) * (1 - ss(t, B1 + .12, B2 - .04)), mix(9.6, at[2] + .15, u), .25, -.15, mix(.6, .12, u), .92)]
        for i in range(8):
            a = (B1 if i < 4 else B2) + .02; r = np.random.default_rng(40 + i); vx, vy, vz = r.uniform(-2.2, 1.6), r.uniform(.6, 2.6), r.uniform(.6, 2.2); g = 26.; h = at[1] - .1 - (TY + .04); tl = (vy + math.sqrt(vy * vy + 2 * g * h)) / g
            if t >= a: u = min(t - a, tl); o[f'bit{i}'] = ['', M(BX - .6 + vx * u, TY + .04 + h + vy * u - g * u * u / 2, 8.1 + vz * u, 5 * u, 7 * u, 0, s=1.5)]
    if t >= 33.5: o['trail'] = ['', M(1.10, TY, 8.15)]; o['box'] = ['', M(-2.25, TY, 8.3, .30, s=.88)]
    return o


def calm(t):
    """while he only breathes, a picture stands for two"""
    busy = any(b['t'] - .15 <= t < b['end'] + .35 for b in BEAK.values()) or GIVE - .1 <= t < B2 + 1. or POP <= t < POP + .6 or any(abs(t - a) < .45 for a in (1.4, 3.5, 22.9, 32.1)); return t if busy else math.floor(t * 15 + 1e-6) / 15


if __name__ == '__main__':
    if sys.argv[1] == 'day': save_day(sys.argv[2], lambda t: world(calm(t)), DAY, crop=[0, .74], more=[BLACK])
    else: save_night(sys.argv[2], world, NIGHT)

"""What the plan.py of every episode shares: to place a thing, to let it swing, and to write down the pictures Blender has to draw (day) and the moments cop.js goes through (night)."""
import json, math, numpy as np
ss = lambda x, a, b: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, (x - a) / (b - a)))); mix = lambda a, b, k: a + (b - a) * k
spring = lambda L, t, f=21, d=7.5: sum(k * math.exp(-(t - s) * d) * math.sin(min(1, (t - s) / .05) * math.pi / 2) * math.cos((t - s) * f) for s, k in L if 0 <= t - s <= .8)


def M(x, y, z, yaw=0., pitch=0., roll=0., s=1., q=0.):
    """place, turned, and pressed (q) on its own foot"""
    a, b, c = yaw, pitch, roll; Ry = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]); Rx = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]]); Rz = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]]); m = np.eye(4); m[:3, :3] = Ry @ Rx @ Rz @ np.diag([1 + .05 * q, 1 - .10 * q, 1 + .05 * q]) * s; m[:3, 3] = (x, y, z); return m


def out(W): return {k: [v, [round(float(x), 4) for x in m.ravel()]] for k, (v, m) in W.items()}


def save_day(path, world, DAY, extra={}, crop=(0, 1), more=()):
    """every different picture once, and which one shows when (30 a second). extra: pictures with their own camera; more: seconds of the black cards on which a thing is seen"""
    S, A, seen = {}, {}, {}
    def add(key, w): w['do'] = out(w['do']); k = json.dumps(w, sort_keys=True); seen.setdefault(k, f't{len(seen):03d}'); S[seen[k]] = w; A[str(key)] = seen[k]
    for a, b in DAY: [add(n, dict(do=world(n / 30), crop=list(crop))) for n in range(round(a * 30), round(b * 30))]
    for a, b in more: [add(n, dict(do=world(n / 30), crop=list(crop), table=0)) for n in range(round(a * 30), round(b * 30))]
    [add(k, dict(w)) for k, w in extra.items()]; json.dump(dict(states=S, at=A), open(path, 'w')); print(len(S), 'pictures to make,', len(A), 'shown')


def save_night(path, world, NIGHT, size='1008x1792'):
    o = {str(n): out(world(n / 60)) for a, b, *_ in NIGHT for n in range(round(a * 60), round(b * 60) + 2)}; json.dump(o, open(path, 'w'), separators=(',', ':')); json.dump([[q[0], q[1], q[2] if len(q) > 2 else size] for q in NIGHT], open(path.replace('night.json', 'cuts.json'), 'w')); print(len(o), 'moments of the night')

"""data/brain.json: the real trades that the first film plays, and where each cell lives inside the model.
python3 brain_data.py WEEK.json   (WEEK: the trades of radar/activity.json on the state branch, one reading a day, without repeats)"""
import json, sys, time, collections, numpy as np
import importlib.util, io, contextlib
E = json.load(open(sys.argv[1])); K = 16.0; rng = np.random.default_rng(21)
SORI = '0x04ca86f283ee548a43468da5cf72aad6088383f4'
buys = [e for e in E if e['side'] == 'buy' and e['token'] == SORI]; best = (0,)
for i, e in enumerate(buys):
    w = {}
    for x in buys[i:]:
        if x['at'] - e['at'] < 6 * 3600: w.setdefault(x['wallet'], x['at'])
    if len(w) > best[0]: best = (len(w), e['at'], w)
n, t0, meet = best; order = sorted(meet, key=meet.get); print('the meeting:', n, 'wallets', time.strftime('%d/%m %H:%M:%S', time.gmtime(t0)), 'in', round((max(meet.values()) - t0) / 60, 1), 'minutes')
# the inside of the model (the same shape as brain.py), a little smaller
src = open('brain.py').read().split('def surf')[0]; ns = {}; exec(src, ns); half = ns['half']
inside = lambda p, m=.13: half((np.array([abs(p[0])]), np.array([p[1]]), np.array([p[2]])))[0] < -m and abs(p[0]) > .07
cnt = collections.Counter(e['wallet'] for e in E); W = [w for w, _ in cnt.most_common()]; T = []
H = np.array([.44, .24, .30]); OUTD = np.array([.66, .26, .80]); OUTD /= np.linalg.norm(OUTD)               # the meeting, and the side where the camera leaves
P = {}; hero = max(order[:4], key=lambda w: cnt[w]); right = np.cross([0, 1, 0], OUTD); right /= np.linalg.norm(right); up = np.cross(OUTD, right)
ring = [w for w in order if w != hero]; A = H - right * .40 + up * .10 - OUTD * .10; P[hero] = A
for i, w in enumerate(ring):                                                                            # the others around the token, on the far side of it and beside it
    for k in range(4000):
        a = (i + .5) / len(ring) * 2 * np.pi + rng.normal() * .22; r = .30 + .13 * rng.random(); z = -.34 * rng.random() - .02; q = H + right * np.cos(a) * r * 1.25 + up * np.sin(a) * r * .95 + OUTD * z
        if inside(q, .07) and all(np.linalg.norm(q - p) > .17 for p in P.values()): P[w] = q; break
    else: print('no place', i)
cam = [H + OUTD * s for s in np.linspace(.05, 1.2, 40)] + [A + (H - A) * s for s in np.linspace(0, 1, 20)]
for w in W:
    if w in P: continue
    for k in range(20000):
        q = np.array([rng.uniform(-1.2, 1.2), rng.uniform(-.6, 1.0), rng.uniform(-1.2, 1.2)])
        if inside(q) and all(np.linalg.norm(q - p) > .22 - k * 6e-6 for p in P.values()) and min(np.linalg.norm(q - c) for c in cam) > .22 and np.linalg.norm(q - A) > .30: P[w] = q; break
wi = {w: i for i, w in enumerate(W)}; tw = collections.defaultdict(set)
for e in E: tw[e['token']].add(e['wallet'])
TP = {SORI: H}
for t, ws in sorted(tw.items(), key=lambda x: -len(x[1])):
    if t in TP: continue
    m = np.mean([P[w] for w in ws], axis=0)
    for k in range(6000):
        q = m * (1 - .15 * rng.random()) + rng.normal(size=3) * (.16 + k * 6e-5)
        if inside(q, .08) and min(np.linalg.norm(q - p) for p in P.values()) > .075 and min(np.linalg.norm(q - c) for c in cam) > .09: TP[t] = q; break
T = list(TP); ti = {t: i for i, t in enumerate(T)}; r = lambda v: [round(float(x) * K, 3) for x in v]; miss = [t for t in tw if t not in TP]; print('without a place', len(miss))
ev = [[e['at'] - E[0]['at'], wi[e['wallet']], ti[e['token']], 1 if e['side'] == 'buy' else 0, round(e.get('usd') or 0)] for e in E if e['token'] in ti]
out = {'scale': K, 't0': E[0]['at'], 'wallets': [[w[:6] + '…' + w[-4:], cnt[w], r(P[w])] for w in W], 'tokens': [r(TP[t]) for t in T], 'ev': ev, 'hero': wi[hero], 'meet': [[wi[w], meet[w] - t0] for w in order], 'meetAt': t0, 'H': r(H), 'out': [round(float(x), 4) for x in OUTD], 'right': [round(float(x), 4) for x in right], 'up': [round(float(x), 4) for x in up]}
x = next(e for e in buys if e['wallet'] == hero and e['at'] == meet[hero]); out['heroBuy'] = [x['usd'], x['at']]; print('hero', W[wi[hero]], cnt[hero], 'trades; bought', x['usd'])
json.dump(out, open('data/brain.json', 'w'), separators=(',', ':')); print(len(W), 'wallets', len(T), 'tokens', len(ev), 'trades', time.strftime('%d/%m %H:%M', time.gmtime(E[0]['at'])), time.strftime('%d/%m %H:%M', time.gmtime(E[-1]['at'])))

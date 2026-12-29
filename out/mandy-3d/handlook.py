"""Judges her hands and arms, from drawings and numbers of the bench. Every hand has five fingers; a finger is leather with a sheen as wide as a finger, not a rod with a line of light; the arm goes from her
shoulder to the hand in every gesture, with bones that keep their length, a wrist that bends no more than a wrist can and an elbow that never leaps.
NXV_WORK=… BENCH=… python3 handlook.py FOLDER [draw]   (about 40 s; without `draw`, only judges)"""
import cv2, json, os, subprocess, sys, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); G = 'point_l point_r coin tie chin snap wag clap coffee watch photo whisper hat hush loupe salute'.split(); bad = 0


def main(O, draw):
    global bad; V = dict(k='cold', near=[9, 0, .8], l='flat', kind='tan', nude=1, gr=0, vg=0, sp=0); J = [dict(V, hand='wide', rot=[0, 0, 0], n='palm'), dict(V, hand='wide', n='back'), dict(V, hand='open', n='open')]
    if draw:
        P = [subprocess.Popen(['node', D + '/shots.js', O, *map(json.dumps, q)], env={**os.environ, 'SC': '.5', 'N': '4', 'WAIT': '90000'}, stdout=subprocess.DEVNULL) for q in (J, [dict(ask=G[:8], n='arms0')], [dict(ask=G[8:], n='arms1')])]
        if any([p.wait() for p in P]): sys.exit(1)
    say = lambda t, ok: (print(f'{t:118s}{"OK" if ok else "NO"}'), ok)[1]
    for j in J:
        im = cv2.imread(f'{O}/{j["n"]}.jpg').astype(np.float32).max(-1); im = cv2.GaussianBlur(im, (0, 0), 1.2); m = (im > max(10, np.percentile(im, 99) * .11)).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 7))); n, L, S, _ = cv2.connectedComponentsWithStats(m); m = (L == 1 + S[1:, 4].argmax()).astype(np.uint8)
        d = cv2.distanceTransform(m, cv2.DIST_L2, 5); h = m.shape[0]; cy, cx = np.unravel_index(d.argmax(), d.shape); r0 = d.max(); best = 0; W = []                                      # the palm is where the hand is widest: circles round it cross each finger once
        for k in np.arange(1.35, 2.6, .05):
            a = np.linspace(-np.pi * 1.08, np.pi * .08, 1400); x, y = (cx + r0 * k * np.cos(a)).astype(int), (cy + r0 * k * np.sin(a)).astype(int); ok = (x > 0) & (y > 0) & (x < m.shape[1]) & (y < h); q = np.where(ok, m[np.clip(y, 0, h - 1), np.clip(x, 0, m.shape[1] - 1)], 0); e = np.flatnonzero(np.diff(np.r_[0, q, 0])); runs = [(s, t) for s, t in zip(e[::2], e[1::2]) if t - s > 12]; best = max(best, len(runs))
            if len(runs) == 5: W += [np.mean((v := im[y[s:t], x[s:t]]) > .55 * v.max()) for s, t in runs]
        bad += not say(f'{j["n"]:5s} fingers {best}   the light covers {np.median(W) if W else 0:.2f} of the width of a finger', best == 5 and bool(W) and np.median(W) > .42)
    R = {}; [R.update(json.load(open(f'{O}/arms{i}.json'))['r']) for i in (0, 1)]; q = json.load(open(f'{O}/arms0.json')); U, F = q['UP'], q['FORE']
    for k, r in R.items(): a, b = r['up'][0] / U, r['up'][1] / U; c, d = r['fore'][0] / F, r['fore'][1] / F; bad += not say(f'{k:8s} upper arm {a:.2f} to {b:.2f} of its length   forearm {c:.2f} to {d:.2f}   wrist bent {r["off"]:3.0f} degrees at most   elbow {r["jump"]:.2f} in a thirtieth of a second', min(a, c) > .97 and max(b, d) < 1.06 and r['off'] < 62 and r['jump'] < 1.5)
    sys.exit(bad > 0)


main(sys.argv[1], 'draw' in sys.argv[2:])

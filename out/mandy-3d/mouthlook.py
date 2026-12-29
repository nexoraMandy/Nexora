"""Is her mouth a mouth?  NXV_WORK=… BENCH=<folder with poses.json> python3 mouthlook.py [take …]      (sync.py says whether it is in time with the voice)
What it asks of each take. In brackets, what the film THE FASTEST HAND had (f1), when the owner said that her mouth was "levemente bugado":
  open      mm    how far her lips part at most                                                                                limit 11     (13)
  travel    mm/s  how far they go, open and shut, in one second of speech: a puppet's mouth travels, hers leans                limit 40     (48)
  shut      mm    how far apart they still are on M, B and P, the worst one                                                    limit .6     (0)
  bare      mm    how much of her upper teeth is seen, at most: a word is not a snarl                                          limit 6      (6.5)
  wide            the widest she speaks, against her mouth at rest                                                             limit 1.28   (1.32)
  teeth     %     how much the picture of her upper teeth changes from one picture to the next, held still on her skull        limit 6      (15; in f14, 20)
  shine     %     the same for the light on her lower lip                                                                      limit 3      (7)
The last two are read in the skin itself (tex), the others in the lines of her lips (mouth.py)"""
import json, os, sys
import cv2, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); B = os.environ.get('BENCH', D); LIM = dict(open=11., travel=40., shut=.6, bare=6., wide=1.28, teeth=6., shine=3.); W = os.environ['NXV_WORK']; REST = 21.5
import mend, mouth as mo


def look(k, J, tex='tex'):
    from perform import spoken; from acting import SHOTS, VO; S = J['q'][k]; m = mend.Mend(k, S, J['rig'][S['rig']], ink=False); t = S['t0'] + np.array(m.fr) / 60; dt = np.median(np.diff(t)); say = np.zeros(len(t), bool); shut = 0.; SH = SHOTS.get(k) or next((SHOTS[q] for q in SHOTS if SHOTS[q].get('say') and q == {'f1': 'm1', 'f14': 'm2'}.get(k)), {}); off = S['t0'] - SH.get('a', 0)
    for v, *_ in SH.get('say', []):
        h, text, sh, (x, y) = VO[v]; sh += off; say |= (t > x + sh - .15) & (t < y + sh + .25)
        for p, q, c in spoken(h, text):
            if x - .05 < p < y + .05 and c in 'MBP': shut = max(shut, min(m.gap[np.abs(t - (p + q) / 2 - sh) < .06], default=0.))
    n = len(m.fr); way = float(np.abs(np.diff(m.gap))[say[1:]].sum() / max(.4, say.sum() * dt)); w = m.hw / m.mm / REST; T, LP, bare = [], [], np.zeros(n); xs, ys = np.meshgrid(np.linspace(-13, 13, 105), np.linspace(mend.EDGE + .4, mend.EDGE + 5, 20)); ks, us = np.meshgrid(np.linspace(.22, .78, 160), np.linspace(.25, .75, 24))
    for i, f in enumerate(m.fr):
        L = cv2.imread(f'{W}/{tex}/{k}/{f:04d}.jpg', 0)[:1536, :1536].astype(np.float32) / 255; at = lambda q: cv2.remap(L, (q[..., 0] * 1.5 + .25).astype(np.float32), (q[..., 1] * 1.5 + .25).astype(np.float32), cv2.INTER_LINEAR); R = m.R[i]; q = m.A[i] + np.stack([R[0, 0] * xs + R[0, 1] * ys + R[0, 2] * mend.arch(xs), R[1, 0] * xs + R[1, 1] * ys + R[1, 2] * mend.arch(xs)], -1) * m.mm
        c, s = np.cos(m.an[i]), np.sin(m.an[i]); d = (q - m.c[i]) / m.hw[i]; x, y = c * d[..., 0] + s * d[..., 1], -s * d[..., 0] + c * d[..., 1]; g = lambda j, x: np.interp(x, mo.ST, m.Y[i, j]); h = m.hw[i] / m.mm; see = ((g(1, x) - y) * h > 1.) & ((y - g(2, x)) * h > .7) & (np.abs(x) < .6); T.append((at(q * [1, -1]), see)); e = np.array([m.A[i] + (R[:2] @ [0, mend.EDGE, -mend.ARCH[2]]) * m.mm - m.c[i]])[0] / m.hw[i]; bare[i] = (g(1, 0) - (-s * e[0] + c * e[1])) * h
        x = 2 * ks - 1; y = (g(3, x) + (g(2, x) - g(3, x)) * us); p = m.c[i] + m.hw[i] * np.stack([c * x - s * y, s * x + c * y], -1); LP.append(at(p * [1, -1]))
    r = [];
    for (a, u), (b, v) in zip(T, T[1:]):
        o = u & v
        if o.sum() > 250: z = b[o] / b[o].mean() - a[o] / a[o].mean(); r.append(np.abs(z).mean())
    l = [np.abs(b / b.mean() - a / a.mean()).mean() for a, b in zip(LP, LP[1:])]
    return dict(open=float(m.gap.max()), travel=way, shut=float(shut), bare=float(bare.max()), wide=float(w[say].max() if say.any() else w.max()), teeth=100 * float(np.mean(r)) if r else 0., shine=100 * float(np.mean(l)))


if __name__ == '__main__':
    J = json.load(open(f'{B}/poses.json')); bad = 0
    for k in sys.argv[1:] or J['q']: r = look(k, J, os.environ.get('TEX', 'tex')); no = [n for n, v in r.items() if v > LIM[n]]; bad += len(no); print(f"{k:8s}" + '  '.join(f"{n} {v:.2f}{'!' if n in no else ''}" for n, v in r.items()), ' OK' if not no else ' LOOK AGAIN')
    sys.exit(bad > 0)

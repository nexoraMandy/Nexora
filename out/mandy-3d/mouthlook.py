"""Is her mouth a mouth?  BENCH=<folder> python3 mouthlook.py [take …]      (reads mouth3d.bin, which is what is drawn; sync.py says whether it is in time with the voice)
What it asks of each take, and what the film THE FASTEST HAND had (f1, before mouth.py and before the jaw of perform.py: flow), when the owner said that her mouth was "levemente bugado":
  shake     mm    how much the line of the lips trembles from one picture to the next while nothing is said      limit .25      it was .30 to .38, as each picture was read
  open      mm    how far her lips part at most                                                                 limit 11       13.4
  travel    mm/s  how far they go, open and shut, in one second of speech: a puppet's mouth travels, hers leans       limit 40       48
  shut      mm    how far apart they still are on M, B and P, the worst one                                     limit .6       0
  teeth     mm    how far the upper teeth wander from the foot of her nose                                      limit .35      a new set in every picture
  hidden    mm    how much of the lower teeth stands above the lower lip on vowels, at most                     limit 3        the whole row"""
import json, os, sys, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); B = os.environ.get('BENCH', D); LIM = dict(shake=.25, open=11., travel=40., shut=.6, teeth=.35, hidden=3.)


def look(k, J, A, raw=False):
    from acting import SHOTS, VO; from perform import spoken; N, K = J['n'], J['k']; a = A[J['q'][k][0]:sum(J['q'][k])][1::2]; P = json.load(open(f'{B}/poses.json'))['q'][k]; t = P['t0'] + (1 + 2 * np.arange(len(a))) / 60; b = 4 + 4 * N; mm = a[:, b + 2]; gap, jaw = a[:, b + 5].copy(), a[:, b + 3]; hw = a[:, 3] / mm; Y = a[:, 4:b].reshape(-1, 4, N) * hw[:, None, None]
    say = np.zeros(len(t), bool); shut = 0.; S = SHOTS.get(k, {}); vow = np.zeros(len(t), bool)
    for v, *_ in S.get('say', []) if not S.get('mime') else []:
        h, text, sh, (x, y) = VO[v]; say |= (t > x + sh - .15) & (t < y + sh + .25)
        for p, q, c in spoken(h, text):
            if not x - .05 < p < y + .05: continue
            m = (p + q) / 2 + sh
            if c in 'MBP': shut = max(shut, min(gap[np.abs(t - m) < .06], default=0.))
            if c in 'AEIOU': vow |= np.abs(t - m) < .03
    calm = ~say; calm[1:-1] &= calm[:-2] & calm[2:]; d2 = np.diff(np.c_[hw[:, None] * 2, Y[:, :, N // 2]], 2, axis=0) / np.sqrt(6); shake = float(np.sqrt((d2[calm[1:-1]] ** 2).mean())) if calm[1:-1].sum() > 6 else 0.
    way = float(np.abs(np.diff(gap))[say[1:]].sum() / max(.4, say.sum() / 30))
    fp = f"{os.environ['NXV_WORK']}/raw/{k}/"; nose = np.stack([np.load(fp + f'{2 * i + 1:04d}.npy')[188:197].mean(0) for i in range(len(a))]) / 1024; nose[:, 1] = 1 - nose[:, 1]; r = (a[:, b:b + 2] - nose) / mm[:, None]; f = np.array(P['f'])[1::2][:len(r), :3]; X = np.c_[np.ones(len(r)), f, f ** 2]; q = r - X @ np.linalg.lstsq(X, r, rcond=None)[0]                     # what the turn of the head does not explain
    low = -(Y[:, 2, N // 2]); seen = (-1.5 - jaw) - ((a[:, 1] + a[:, 3] * a[:, 4 + 2 * N + N // 2]) - a[:, b + 1]) / mm
    if raw:                                                                       # the same, as each picture was read on its own
        from mouth import lines, ST; Q = [lines(np.load(fp + f'{2 * i + 1:04d}.npy').astype(float)) for i in range(len(a))]; h_ = np.array([q[2] for q in Q]) / 1024 / mm; y_ = np.array([q[3] for q in Q]) * h_[:, None, None]; d2 = np.diff(np.c_[h_[:, None] * 2, y_[:, :, N // 2]], 2, axis=0) / np.sqrt(6); shake = float(np.sqrt((d2[calm[1:-1]] ** 2).mean()))
    return dict(shake=shake, open=float(gap.max()), travel=way, shut=float(shut), teeth=float(np.sqrt((q ** 2).sum(1).mean())), hidden=float(seen[vow].max()) if vow.any() else 0.)


if __name__ == '__main__':
    J = json.load(open(f'{B}/mouth3d.json')); A = np.fromfile(f'{B}/mouth3d.bin', np.float32).reshape(-1, J['k']); bad = 0
    for k in sys.argv[1:] or J['q']: r = look(k, J, A); no = [n for n, v in r.items() if v > LIM[n]]; bad += len(no); print(f"{k:8s}" + '  '.join(f"{n} {v:.2f}{'!' if n in no else ''}" for n, v in r.items()), ' OK' if not no else ' LOOK AGAIN')
    sys.exit(bad > 0)

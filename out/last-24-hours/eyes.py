"""Where her two irises are on the screen in every picture, how big, and how open the eye is → $NXV_OUT/eyes.json (for the sparks of her.py). PRES = …/mandy-presents, the rest as for film.py there."""
import json, os, sys, numpy as np
sys.path.insert(0, os.environ['PRES']); import film as F
act, W = F.act, os.environ['NXV_WORK']; o = {}
for k in act.SHOTS:
    s = F.Shot(k); S = act.play(k); N = act.count(k)
    P = lambda f: np.load(f'{W}/raw/{k}/{f:04d}.npy').astype(float) * F.RG[2] / 1024 + [F.RG[0] - F.RG[2] / 2, F.RG[1] - F.RG[2] / 2]      # the face is drawn in a square of 1024
    for f in range(N):
        a = P(f - f % 2); b = P(min(f - f % 2 + 2, (N - 1) // 2 * 2)); p = a if f % 2 == 0 else (a + b) / 2; sc = F.cam(k, s.T[f])[2]
        o[act.first(k) + f] = [[*F.where(s, f, (p[i][0] - F.OX, p[i][1] - F.OY)), round(22 / sc, 1), round(float(1 - np.clip(S[e][f] * 1.4, 0, 1)), 2)] for i, e in ((197, 'kl'), (198, 'kr'))]
json.dump(o, open(os.environ['NXV_OUT'] + '/eyes.json', 'w')); print(len(o), o[60], o[310])

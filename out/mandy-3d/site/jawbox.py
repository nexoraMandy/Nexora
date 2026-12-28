"""where the lower half of her face and her neck are in every picture of a clip (28/12/2026: her chin, jaw.py), in pixels of the render (960×920): [x0, y0, x1, y1] → $NXV_WORK/lips/jawbox.json, for `loop.js NAME jaw`, which draws only that part again, and jawfix.py, which lays it in"""
import json, os
import acting, lips; import numpy as np
from scipy.ndimage import uniform_filter1d as calm
o = {}
for k in acting.SHOTS:
    P = lips.points(k) / .75; b = np.c_[P[:, 114:140, 0].min(1) - 34, P[:, 48:108, 1].min(1) - 62, P[:, 114:140, 0].max(1) + 34, P[:, 120:132, 1].max(1) + 92]; o[k] = np.c_[calm(b[:, :2], 5, axis=0) - 6, calm(b[:, 2:], 5, axis=0) + 6].round().astype(int).tolist()
json.dump(o, open(os.environ['NXV_WORK'] + '/lips/jawbox.json', 'w')); a = np.concatenate([np.array(v) for v in o.values()]); print(len(o), 'clips', len(a), 'pictures; the window', (a[:, 2] - a[:, 0]).mean().round(), 'x', (a[:, 3] - a[:, 1]).mean().round(), a.min(0), a.max(0))

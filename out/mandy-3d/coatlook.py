#!/usr/bin/env python3
"""Can the coat be read in the dark, and is it still black? In the light of always, never with more light.
python3 coatlook.py FOLDER draw     (draws the eleven pictures it needs with shots.js, about a minute, and judges them; without `draw`, only judges)
black: how light the cloth is, 0 to 255 (its middle, and its brightest twentieth; low is a wider picture, where most of the cloth is outside the lamp) · outline: how much of its edge against the dark can be seen · inside: how much of its surface has something to see (an edge, a fold, a seam) · hole: points of the jersey seen from behind, where there should be only coat
Fails when the cloth is no longer black, when the outline or the inside get lost, or with a hole (more than 50 points of jersey in the seven views together; the coat of before showed from 35 to 81 thousand in each)."""
import glob, json, os, subprocess, sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
D = sys.argv[1]
if 'draw' in sys.argv:
    q, low = dict(k='cold', gr=0, vg=0), dict(eye=[0, .02, 1], to=[0, -6.6, 0], fov=17); J = [dict(q, v='bust', n='bust'), dict(q, v='bust', n='bust_m', only='coat'), dict(q, **low, n='low'), dict(q, **low, n='low_m', only='coat')]
    J += [dict(q, eye=e, to=[0, -5.8, -2.6], fov=11, n=f'hole{i + 1}', only='jersey') for i, e in enumerate([[1, .12, 0], [1, .12, -.5], [.6, .12, -1], [0, .12, -1], [-.6, .12, -1], [-1, .12, -.5], [-1, .12, 0]])]
    P = [subprocess.Popen(['node', os.path.dirname(os.path.abspath(__file__)) + '/shots.js', D, *map(json.dumps, J[i::4])], env={**os.environ, 'SC': os.environ.get('SC', '.75'), 'WAIT': '90000'}, stdout=subprocess.DEVNULL) for i in range(4)]; sys.exit(1) if any([p.wait() for p in P]) else None
bad = 0; L = lambda f: np.asarray(Image.open(f).convert('RGB')).astype(float) @ [.3, .59, .11]
for v in ('bust', 'low'):
    y, m = L(f'{D}/{v}.jpg'), L(f'{D}/{v}_m.jpg') > 128; k = y.shape[1] / 1920; m = nd.binary_opening(m, iterations=2); g = nd.gaussian_filter(y, 1.2 * k); e = nd.binary_erosion(m, iterations=round(5 * k)); o = nd.binary_dilation(m, iterations=round(7 * k)); q = y[e]
    ring = m & ~nd.binary_erosion(m, iterations=round(9 * k)); out = o & ~nd.binary_dilation(m, iterations=round(2 * k)); dark = nd.gaussian_filter(y, 6 * k); bg = np.median(y[out]); far = nd.maximum_filter(np.where(out, y, 0), round(17 * k)) < bg + 25                    # only where the coat stands against the dark, not against her neck or her hair
    peak = nd.maximum_filter(np.where(m, g, 0), round(9 * k)); see = 100 * (peak[ring & far] > bg + 9).mean(); w = nd.gaussian_filter(y, 9 * k) / np.maximum(nd.gaussian_filter(m.astype(float), 9 * k), .2); d = np.abs(g - nd.gaussian_filter(np.where(m, y, 0), 9 * k) / np.maximum(nd.gaussian_filter(m.astype(float), 9 * k), .05)); ins = 100 * (d[e] > 4).mean()
    ok = np.median(q) < 45 and np.percentile(q, 95) < 100 and see > 60 and ins > (25 if v == 'bust' else 14); bad += not ok; print(f"{v:5s} black: middle {np.median(q):4.0f}, brightest {np.percentile(q, 95):4.0f}   outline seen {see:4.0f}%   inside {ins:4.0f}%   {'OK' if ok else 'NO'}")
h = [int((L(f) > 128).sum()) for f in sorted(glob.glob(f'{D}/hole*.jpg'))]; bad += sum(h) > 50; print('hole ', h, 'OK' if sum(h) <= 50 else 'NO')
sys.exit(bad > 0)

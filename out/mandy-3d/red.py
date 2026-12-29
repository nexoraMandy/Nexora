#!/usr/bin/env python3
"""How much of the red light falls on her skin. For every pose: a flat picture says where the skin is, a picture with nothing but the red light says what it reaches.
python3 red.py FOLDER pose pose …   (FOLDER/<pose>_flat.jpg and FOLDER/<pose>_red.jpg, from shots.js: '{"k":POSE,"v":"face","l":"flat","sp":0,"n":"POSE_flat"}' and '{"k":POSE,"v":"face","l":"red","sp":0,"n":"POSE_red"}')
Fails when more than 1% of the skin is red, or when the outline (everything that is not skin) lost the light too."""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
D, P = sys.argv[1], sys.argv[2:]; bad = 0
for p in P:
    f = np.asarray(Image.open(f'{D}/{p}_flat.jpg').convert('RGB')).astype(float); r = np.asarray(Image.open(f'{D}/{p}_red.jpg').convert('RGB')).astype(float); h, w, _ = f.shape; y = f @ [.3, .59, .11]
    m = (y > 95) & (f[..., 0] - f[..., 1] < 45); m[: h // 5] = 0; m[int(h * .93):] = 0; m[:, : int(w * .25)] = 0; m[:, int(w * .72):] = 0; m = nd.binary_opening(m, iterations=2); l, n = nd.label(m); m = l == 1 + np.argmax(nd.sum(m, l, range(1, n + 1))); m = nd.binary_erosion(m, iterations=2)
    e = nd.gaussian_filter(r[..., 0] - r[..., 2], 1.5); on = m & (e > 24); out = ~nd.binary_dilation(m, iterations=6) & (e > 60); k = 100 * on.sum() / m.sum(); ok = k <= 1 and out.sum() > .002 * h * w; bad += not ok
    print(f"{p:9s} skin {100 * m.mean():4.1f}% of the picture   red on it {k:5.1f}%   strongest {np.percentile(e[m], 99.7):5.0f}   outline {100 * out.mean():4.1f}%   {'OK' if ok else 'NO'}")
sys.exit(bad > 0)

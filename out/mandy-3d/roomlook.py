#!/usr/bin/env python3
"""Is it the room that she mirrors? The spark on her lips and in her eyes, and the window in the glass of the watch, must go where the lamp goes and go out with it; and what is mirrored may not paint her skin.
NXV_WORK=… BENCH=… python3 roomlook.py FOLDER [draw]   (about 40 s; without `draw`, only judges)
lips: where the spark is, from her right corner (0) to her left one (1), with the lamp on one side and on the other, and how much of the lips it covers · dark: the same with the lamp out · watch: how much of the glass the window lights, and with the lamp on the other side"""
import json, os, subprocess, sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
O = sys.argv[1]; rm = int(os.environ.get('RM', '1')); q = dict(k='cold', gr=0, vg=0, rm=rm); K = dict(q, near=[2.2, .15, -2.05]); W = dict(q, near=[4.2, 3.4, -4.1], of='watch', u_=1.9)
J = [dict(K, n='lip_l'), dict(K, lp=[8, 6, 13], n='lip_r'), dict(K, lk=.02, lp=[-8, 6, 13], n='lip_0'), dict(W, n='wat_l'), dict(W, lp=[8, 6, 13], n='wat_r'), dict(W, rm=0, n='wat_0')]
if 'draw' in sys.argv:
    P = [subprocess.Popen(['node', os.path.dirname(os.path.abspath(__file__)) + '/shots.js', O, *map(json.dumps, J[i::3])], env={**os.environ, 'SC': '.5', 'WAIT': '90000'}, stdout=subprocess.DEVNULL) for i in range(3)]
    if any([p.wait() for p in P]): sys.exit(1)
im = lambda n: np.asarray(Image.open(f'{O}/{n}.jpg').convert('RGB')).astype(float)
def lips(n, ref):
    a, b = im(ref), im(n); m = (a[..., 0] - a[..., 1] > 60) & (a[..., 0] > 70); m[: m.shape[0] // 4] = 0; m = nd.binary_closing(m, iterations=6); l, k = nd.label(m); m = nd.binary_fill_holes(l == 1 + np.argmax(nd.sum(m, l, range(1, k + 1)))); y, x = np.where(m); m = nd.binary_erosion(m, iterations=5)
    g = nd.gaussian_filter(b[..., 1], 1.); base = nd.median_filter(g[::3, ::3], 25).repeat(3, 0).repeat(3, 1)[: g.shape[0], : g.shape[1]]; s = m & (g > base[: g.shape[0], : g.shape[1]] + 38); u = np.where(s)[1]; return ((u.mean() - x.min()) / (x.max() - x.min()) if len(u) > 20 else np.nan), 100 * s.sum() / m.sum()
bad = 0; (a, ka), (b, kb), (c, kc) = lips('lip_l', 'lip_l'), lips('lip_r', 'lip_l'), lips('lip_0', 'lip_l'); ok = b - a > .18 and ka > .4 and kc < .1; bad += not ok
print(f'lips    lamp at her right: spark at {a:.2f}, {ka:.1f}% of them   at her left: {b:.2f}, {kb:.1f}%   lamp out: {kc:.1f}%   {"OK" if ok else "NO"}')
z = im('wat_0') @ [.3, .59, .11]; d = [np.maximum(0, im(n) @ [.3, .59, .11] - z) for n in ('wat_l', 'wat_r')]; f = [100 * (e > 12).mean() for e in d]; same = 100 * ((d[0] > 12) & (d[1] > 12)).mean(); ok = f[0] > .25 and same < .6 * f[0]; bad += not ok
print(f'watch   the room lights {f[0]:.1f}% of the picture; with the lamp on the other side only {100 * same / max(f[0], 1e-3):.0f}% of that stays where it was   {"OK" if ok else "NO"}'); sys.exit(bad > 0)

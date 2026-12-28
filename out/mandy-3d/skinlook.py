"""What her skin looks like, in numbers, from drawings of the bench (skin.py makes it, this one judges it).
    python3 skinlook.py FOLDER pose …      FOLDER/<pose>_a.jpg and _b.jpg: the same still pose at two moments, without the grain of the film: '{"k":POSE,"v":"close","gr":0,"vg":0,"n":"POSE_a"}' and the same with "t":.05 (vg 0: dark corners change the scale of the colour by themselves)
detail: what is there in both drawings (pores, net) · noise: what is not (the dirt of the renderer) · colour: how far the skin strays from one and the same scale of light to dark, in levels of 255 · edge: how wide the light takes to
leave the cheek beside the hair, in thousandths of the height of the picture. Fails when the noise is over .6 or the colour over 4.5 (2.5 for the pale skin of before: the tone of the old Mandy, 28/12, has one and a half times as much colour from dark to light, and is warmest at the edges of the shadows)"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd


def skin(im):
    y = im @ [.3, .59, .11]; h, w = y.shape; s = nd.gaussian_filter(im, (2, 2, 0)); m = (nd.gaussian_filter(y, 3) > 70) & (s[..., 0] - s[..., 1] < 50); m[:, : int(w * .18)] = 0; m[:, int(w * .78):] = 0; m[: int(h * .13)] = 0; m = nd.binary_opening(m, iterations=4); l, n = nd.label(m); return nd.binary_erosion(l == 1 + np.argmax(nd.sum(m, l, range(1, n + 1))), iterations=int(h * .012)), y


def look(D, p):
    a, b = [np.asarray(Image.open(f'{D}/{p}_{q}.jpg').convert('RGB')).astype(np.float64) for q in 'ab']; m, y = skin((a + b) / 2); k = y.shape[0] / 1080; hp = lambda i: (lambda g: g - nd.gaussian_filter(g, 4 * k))(i @ [.3, .59, .11]); u, v = hp(a), hp(b); flat = m & (nd.gaussian_filter(np.abs(nd.gaussian_gradient_magnitude(y, 5 * k)), 4 * k) < 1.6); noise = (u - v)[flat].std() / 2 ** .5; detail = max(0, (u * v)[flat].mean()) ** .5
    c = nd.gaussian_filter((a + b) / 2, (2 * k, 2 * k, 0)); q = (c @ [.3, .59, .11])[m].astype(int); col = 0
    for i, j in ((0, 1), (1, 2)):
        d = (c[..., i] - c[..., j])[m]; med = np.array([np.median(d[np.abs(q - t) <= 2]) if (np.abs(q - t) <= 2).sum() > 50 else np.nan for t in range(256)]); e = np.abs(d - med[q]); col = max(col, np.nanpercentile(e, 95))
    r = []
    for f in (.52, .56, .60, .64):
        z = nd.gaussian_filter1d(y[int(f * len(y)) - 6: int(f * len(y)) + 7].mean(0), 2)[int(.17 * y.shape[1]): int(.36 * y.shape[1])]; lo, hi = z.min(), np.percentile(z, 92); g = np.where(z > lo + .85 * (hi - lo))[0][0]; d = np.where(z[:g] < lo + .15 * (hi - lo))[0]; r += [(g - d[-1]) / len(y) * 1000] if len(d) else []
    return detail, noise, col, np.median(r) if r else np.nan


if __name__ == '__main__':
    bad = 0
    for p in sys.argv[2:]: d, n, c, e = look(sys.argv[1], p); ok = n < .6 and c < 4.5; bad += not ok; print(f'{p:9s} detail {d:4.2f}   noise {n:4.2f}   colour {c:4.1f}   edge {e:4.0f}   {"OK" if ok else "NO"}')
    sys.exit(bad > 0)

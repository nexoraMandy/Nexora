"""the last step of a picture, as gfx.js does it (glow, tone, the two ramps, grain): what differs from the engine is the light, not the film. python3 poster/finish.py IN.npy OUT.png [exposure] [grain] [scale]"""
import sys; import cv2, numpy as np
mix = lambda a, b, k: a + (b - a) * k
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def ramp(x):
    x = x[..., None]; V = lambda *c: np.array(c, np.float32); c = mix(V(7, 5, 4), V(38, 27, 20), sm(0, .18, x)); c = mix(c, V(118, 90, 64), sm(.12, .45, x)); c = mix(c, V(205, 174, 130), sm(.40, .72, x)); return mix(c, V(253, 241, 214), sm(.66, 1., x)) / 255
def rramp(x):
    x = x[..., None]; V = lambda *c: np.array(c, np.float32); c = mix(V(.030, .008, .008), V(.27, .012, .018), sm(0, .30, x)); c = mix(c, V(.60, .026, .034), sm(.22, .62, x)); c = mix(c, V(.86, .058, .060), sm(.55, .88, x)); return mix(c, V(1., .42, .30), sm(.86, 1.10, x))
def finish(c, ex=1.1, gr=.8, bl=.5, sp=.92, vg=1., seed=3):
    c = np.maximum(c.astype(np.float32), 0); h, w = c.shape[:2]; s = h / 1080; g = 0; b = np.maximum(c - .75, 0) * (c.max(-1, keepdims=True) > .75)
    for k, f in zip((2, 5, 11, 23, 48), (.5, .6, .7, .8, .8)): g = g + cv2.GaussianBlur(b, (0, 0), k * s) * f
    c = (c + g * bl * .34) * ex; m = np.maximum(c[..., 1], c[..., 2]); red = sm(.20, .90, (c[..., 0] - m) / np.maximum(c[..., 0], .002)); x = c * .9; c = np.clip(x * (2.51 * x + .03) / (x * (2.43 * x + .59) + .14), 0, 1) ** (1 / 2.05); x = c @ np.array([.36, .5, .14], np.float32); x = mix(x, x * x * (3 - 2 * x), .55); red = red * (1 - .42 * sm(.70, 1.05, x))
    o = mix(ramp(x), rramp(np.clip(np.maximum(x * 1.15, c[..., 0] ** 1.45 * .96), 0, 1.08)), red[..., None]); o = mix(c * c * (3 - 2 * c), o, sp); y, x_ = np.mgrid[:h, :w]; r2 = ((x_ + .5) / w - .5) ** 2 * (w / h) ** 2 + ((y + .5) / h - .5) ** 2; o = o * mix(1, sm(1.25, .12, r2 * .92 if w >= h else r2 * .72), vg * .85)[..., None]
    q = np.random.default_rng(seed); n = q.random((h, w)) - .5; n2 = cv2.resize(q.random((int(h * .42 / s) + 1, int(w * .42 / s) + 1)), (w, h), interpolation=cv2.INTER_CUBIC) - .5; return np.clip(o + ((n * .040 + n2 * .05) * gr * (1 - .55 * x))[..., None], 0, 1)
if __name__ == '__main__':
    a = np.load(sys.argv[1]); o = finish(a, *(float(v) for v in sys.argv[3:5])); cv2.imwrite(sys.argv[2], (o[..., ::-1] * 255 + .5).astype(np.uint8))

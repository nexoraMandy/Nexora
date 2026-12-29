"""The picture her face is made from (27/12/2026): b16 of the terminal, calm and straight, in place of b05, the angriest of the eighteen. It is laid with her eyes exactly where the eyes of b05 were, so the hat, the hair
and the coat still fit; the lipstick ends where the lips end.   python3 base.py → $NXV_WORK/src.png, depth.npy + marks.json (lids, irises, the five points), which lids.py, eyes.py and face.py read"""
import glob, json, os, sys, cv2, numpy as np
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); import face18 as f
ROOT = os.environ.get('SITE', f.ROOT); PIC = os.environ.get('PIC', 'b16'); EYES = np.array([[599.3, 534.5], [812.7, 529.0]])          # the middle of her lids, where it was


def land(im, c, eye, it=4):
    """203 points of a face: c, a point between eyes and mouth; eye, about how far the eyes are from each other"""
    m, c = f.S('landmark'), np.array(c, float)
    for _ in range(it):
        k = 224 / (eye * 2.7); T = np.array([[k, 0, 112 - c[0] * k], [0, k, 112 - c[1] * k]], np.float32); q = (m.run(None, {'input': cv2.warpAffine(im.astype(np.float32), T, (224, 224), flags=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).transpose(2, 0, 1)[None].astype(np.float32)})[2].reshape(-1, 2) * 224 - T[:, 2]) / k
        a, b = q[:24].mean(0), q[24:48].mean(0); eye = np.linalg.norm(a - b); c = (a + b) / 2 * .6 + q[48:84].mean(0) * .4
    return q


def red(im, q):
    """the lipstick on the still: inside the line of the lips, thinner towards the corners, and never on the crease that runs on past them"""
    h, w = im.shape[:2]; z = 4; o = q[48:84].copy(); m = o.mean(0); l, r = o[:, 0].min(), o[:, 0].max(); k = np.clip((np.abs(o[:, 0] - (l + r) / 2) / ((r - l) / 2) - .86) / .14, 0, 1); o[:, 0] -= np.sign(o[:, 0] - m[0]) * k * 5.5
    M = np.zeros((h * 2, w * 2), np.uint8); cv2.fillPoly(M, [(o * 2 * 16).round().astype(np.int32)], 255, cv2.LINE_AA, 4); M = cv2.GaussianBlur(cv2.resize(M, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255, (0, 0), 1.6)[..., None]
    L = im.mean(-1, keepdims=True); dark = np.clip((.20 - L) / .10, 0, 1); lip = np.clip(np.concatenate([L * 1.05 + .02, L * .13, L * .16], -1), 0, 1); return im * (1 - M * (1 - dark)) + lip * M * (1 - dark)


def main():
    a = np.array(Image.open(glob.glob(f'{ROOT}/assets/mt/{PIC}.*.webp')[0]).convert('RGBA')).astype(np.float32) / 255; al = a[..., 3]; rgb = a[..., :3] * al[..., None] + .05 * (1 - al[..., None])
    ys = np.where(al.max(1) > .4)[0][0]; xs = np.where(al[ys:ys + 140].max(0) > .4)[0]; q = land(cv2.resize(rgb, None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC), ((xs[0] + xs[-1]) * 2, (ys + 145) * 4), 224) / 4; e = np.stack([q[:24].mean(0), q[24:48].mean(0)])
    x, y = int(e[:, 0].mean() - 180), max(0, int(e[:, 1].min() - 160)); c = f.up(f.S('real_esrgan_x4'), rgb[y:y + 330, x:x + 360]); A = cv2.resize(al[y:y + 330, x:x + 360], (1440, 1320), interpolation=cv2.INTER_CUBIC)
    p = (e - [x, y]) * 4 + 1.5; z = complex(*(EYES[1] - EYES[0])) / complex(*(p[1] - p[0])); M = np.array([[z.real, -z.imag, 0], [z.imag, z.real, 0]]); M[:, 2] = EYES.mean(0) - M[:, :2] @ p.mean(0); print('scale %.3f, turned %.2f degrees' % (abs(z), np.degrees(np.angle(z))))
    big = cv2.warpAffine(c, M, (1440, 1320), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).clip(0, 1); A = cv2.warpAffine(A, M, (1440, 1320), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); A = np.clip((cv2.GaussianBlur(A, (0, 0), 1.5) - .3) / .5, 0, 1)
    yy, xx = np.mgrid[0:1320, 0:1440].astype(np.float32); big = big.astype(np.float32)
    # the blue rim of the site on her hair and on the side of her neck is light of another room: it goes grey
    g = big.mean(-1, keepdims=True); blue = np.clip((big[..., 2:] - np.maximum(big[..., :1], big[..., 1:2]) - .02) / .06, 0, 1) * (yy < 850)[..., None]; big = big * (1 - blue) + np.minimum(g, np.minimum(big[..., :1], big[..., 1:2])) * blue
    q = land(big, (703, 600), 212); big = red(big, q); G = big * A[..., None] + np.array([0, .62, 0]) * (1 - A[..., None]); Image.fromarray((G * 255).clip(0, 255).astype(np.uint8)).save(f'{f.W}/src.png'); np.save(f'{f.W}/q.npy', q)
    n = big * A[..., None] + .25 * (1 - A[..., None]); i = cv2.resize(n.astype(np.float32), (518, 518), interpolation=cv2.INTER_AREA); d = f.S('depth').run(None, {'pixel_values': ((i - [.485, .456, .406]) / [.229, .224, .225]).transpose(2, 0, 1)[None].astype(np.float32)})[0][0]; np.save(f'{f.W}/depth.npy', cv2.resize(d, (1440, 1320), interpolation=cv2.INTER_CUBIC).astype(np.float32))
    def eye(o, brow, inn):                                                       # the lids, from the outer corner to the inner one and a little beyond, with the lower edge of the brow
        up = q[o:o + 13]; lo = np.r_[q[o:o + 1], q[o + 13:o + 24][::-1], q[o + 12:o + 13]]; up, lo, b = [v[np.argsort(v[:, 0])] for v in (up, lo, q[brow])]; X = np.r_[up[0, 0] - 6, np.linspace(up[0, 0], up[-1, 0], 9), up[-1, 0] + 7]; u, l = [np.interp(X, v[:, 0], v[:, 1]) for v in (up, lo)]; u[0] -= .5; l = np.maximum(l, u + .8)
        return [[round(float(v), 1) for v in r] for r in np.c_[X, u - .5, l, np.interp(X, b[:, 0], b[:, 1])]]
    I = lambda i, dx, dy, hx, hy: [round(float(q[i, 0] + dx), 1), round(float(q[i, 1] + dy), 1), 21.0, [round(float(q[i, 0] + hx), 1), round(float(q[i, 1] + hy), 1)]]; R = {'l': I(197, -2.2, 2.2, 2.8, -5.8), 'r': I(198, -2., -.5, 1., -7.)}     # the middle of the iris, its radius, where the light is; json.dump(dict(pic=PIC, eye=dict(l=eye(0, [145, *range(155, 165)], 1), r=eye(24, [165, *range(174, 185)], 0)), iris=R, pt=[R['l'][:2], R['r'][:2], q[201].tolist(), q[48].tolist(), q[66].tolist()]), open(f'{D}/marks.json', 'w')); print('marks', np.round(q[[201, 48, 66]], 1).tolist())


if __name__ == '__main__': main()

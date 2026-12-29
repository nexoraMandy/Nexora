"""Is her mouth the size of her own? The owner, 29/12/2026, of the first mouth of mouth.js: "O agora ficou pior e a boca tá muito grande tá ruim". It did not shake and it was in time with the voice, and nobody had measured how much of the face it took.
What counts is how wide it is against the face that is seen at its height: hat, hair and shadow hide a good part of it. The official pictures give .44 to .50; the film THE FASTEST HAND had .60 to .68; the limit here is .54.
    python3 mouthsize.py PICTURE.jpg …      (drawings of the film or of talk.html, v=bust, her face in the middle)      · without pictures: the official ones"""
import glob, os, sys, cv2, numpy as np
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); from base import land, ROOT; LIM = .54


def look(im, q):
    a, b = q[:24].mean(0), q[24:48].mean(0); d = np.linalg.norm(b - a); u = (b - a) / d; o = q[48:84]; c = (o[0] + o[18]) / 2; L = cv2.GaussianBlur(im.mean(-1), (0, 0), d * .02); y0 = int(c[1] - d * .62 * u[0]); top = np.percentile([L[y0, int(c[0] + k * d * .1)] for k in range(-4, 5)], 60); seen = 0
    for s in (-1, 1):                                                              # from the middle of the lips to each side, until the face is dark
        k = .5
        while k < 1.6:
            x, y = (c + u * s * k * d).astype(int)
            if not (0 <= x < L.shape[1] and 0 <= y < L.shape[0]) or L[y, x] < .32 * top: break
            k += .01
        seen += k
    w = np.ptp((o - c) @ u) / d; return dict(wide=w, thick=np.ptp((o - c) @ np.array([-u[1], u[0]])) / d, seen=seen, share=w / seen)


def official(p):
    a = np.array(Image.open(glob.glob(f'{ROOT}/assets/mt/{p}.*.webp')[0]).convert('RGBA')).astype(np.float32) / 255; al = a[..., 3]; ys = np.where(al.max(1) > .4)[0][0]; xs = np.where(al[ys:ys + 140].max(0) > .4)[0]
    im = cv2.resize(a[..., :3] * al[..., None] + .08 * (1 - al[..., None]), None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC); return look(im, land(im, ((xs[0] + xs[-1]) * 2, (ys + 145) * 4), 224))


if __name__ == '__main__':
    bad = 0; say = lambda k, m, e='': print(f'{k:22}', '  '.join(f'{a} {v:.2f}' for a, v in m.items()), e)
    if len(sys.argv) < 2: [say('official ' + p, official(p)) for p in ('b05', 'b16', 'b07', 'b08', 'b09')]
    for f in [os.path.abspath(f) for f in sys.argv[1:]]:
        im = cv2.imread(f)[..., ::-1].astype(np.float32) / 255; h, w = im.shape[:2]; m = look(im, land(im, (w * .5, h * .46), h * .22)); x = m['share'] > LIM; bad += x; say(os.path.basename(f), m, 'TOO LARGE' if x else 'OK')
    sys.exit(bad > 0)

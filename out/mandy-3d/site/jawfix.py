"""lays the lower half of her face, drawn again by `loop.js NAME jaw`, into the pictures of the clip. The window was drawn alone, so the glow of the rest of the picture is missing in it: how much is read wherever nothing else changed (her lips, her cheeks, the collar), and it changes slowly.
NXV_WORK=… python3 jawfix.py [NAME …] (each picture once: the first one is kept as 0000.oldjaw)"""
import json, os, sys; import cv2, numpy as np; from multiprocessing import Pool; from PIL import Image
W = os.environ['NXV_WORK']; B = json.load(open(W + '/lips/jawbox.json'))


def one(a):
    cv2.setNumThreads(1); k, i = a; f = f'{W}/clips/{k}/{i:04d}'
    if not os.path.exists(f + '.jaw.png'): return 9., 9.
    if not os.path.exists(f + '.oldjaw'): os.replace(f + '.webp', f + '.oldjaw')
    A = np.array(Image.open(f + '.oldjaw').convert('RGBA')).astype(np.float32); n = np.array(Image.open(f + '.jaw.png').convert('RGB')).astype(np.float32); x0, y0, x1, y1 = B[k][i]; x, y = x0 - 22, y0 - 22; h, w = n.shape[:2]; o = A[y:y + h, x:x + w, :3]
    M = np.zeros((h, w), np.float32); M[22:h - 22, 22:w - 22] = 1; m = cv2.GaussianBlur(cv2.erode(M, np.ones((13, 13))), (0, 0), 4.5); d = o - n; ok = np.ones((h, w), np.float32); ok[:4] = ok[-4:] = 0; ok[:, :4] = ok[:, -4:] = 0; D = np.zeros_like(d)
    for t in (30, 14, 8): ok = ok * (np.abs(d - D).max(-1) < t); wt = cv2.GaussianBlur(ok, (0, 0), 24) + 1e-4; D = np.stack([cv2.GaussianBlur(d[..., c] * ok, (0, 0), 24) / wt for c in range(3)], -1)
    ring = (m > .02) & (m < .98); e = float(np.abs(d - D)[ring].mean()); o += (n + D - o) * m[..., None]; Image.fromarray(np.clip(A + .5, 0, 255).astype(np.uint8), 'RGBA').save(f + '.webp', quality=96, method=4, exact=True); return e, float(np.abs(D).mean())


if __name__ == '__main__':
    with Pool(4) as p:
        for k in sys.argv[1:] or list(B):
            e = np.array(p.map(one, [(k, i) for i in range(len(B[k]))], 8)); ok = e[:, 0] != 9; print(k, ok.sum(), 'of', len(e), 'at the edge of the window: %.2f, worst %.2f of 255; the glow it lacked %.1f' % (e[ok, 0].mean(), e[ok, 0].max(), e[ok, 1].mean()) if ok.any() else 'nothing drawn')

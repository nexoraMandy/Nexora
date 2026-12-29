"""lays the lips drawn again by `loop.js NAME lips` into the pictures of the clip. The part was drawn alone, so the glow of the rest of her face is missing in it: how much is read from the skin round the lips, where nothing else changed. NXV_WORK=… python3 lipfix.py [NAME …] (each picture once: the first one is kept as 0000.old)"""
import glob, json, os, sys; import cv2, numpy as np; from multiprocessing import Pool; from PIL import Image
W = os.environ['NXV_WORK']; B = json.load(open(W + '/lips/box.json'))


def one(a):
    k, i = a; f = f'{W}/clips/{k}/{i:04d}'
    if not os.path.exists(f + '.lip.png'): return 9.
    if not os.path.exists(f + '.old'): os.replace(f + '.webp', f + '.old')
    A = np.array(Image.open(f + '.old').convert('RGBA')).astype(np.float32); n = np.array(Image.open(f + '.lip.png').convert('RGB')).astype(np.float32); x0, y0, x1, y1 = B[k][i]; x, y = x0 - 22, y0 - 22; h, w = n.shape[:2]; o = A[y:y + h, x:x + w, :3]
    M = np.zeros((h, w), np.float32); M[22:h - 22, 22:w - 22] = 1; m = cv2.GaussianBlur(cv2.erode(M, np.ones((7, 7))), (0, 0), 2.2); d = o - n; ok = (1 - cv2.dilate(M, np.ones((3, 3)))) * (np.abs(d - np.median(d[M == 0], 0)).max(-1) < 24); wt = cv2.GaussianBlur(ok, (0, 0), 14) + 1e-4
    D = np.stack([cv2.GaussianBlur(d[..., c] * ok, (0, 0), 14) / wt for c in range(3)], -1); e = float(np.abs(d - D)[ok > 0].mean()); o += (n + D - o) * m[..., None]; Image.fromarray(np.clip(A + .5, 0, 255).astype(np.uint8), 'RGBA').save(f + '.webp', quality=96, method=4, exact=True); return e


if __name__ == '__main__':
    with Pool(4) as p:
        for k in sys.argv[1:] or list(B): e = np.array(p.map(one, [(k, i) for i in range(len(B[k]))], 8)); print(k, len(e), 'round the lips: %.2f, worst %.2f of 255' % (e.mean(), e.max()))

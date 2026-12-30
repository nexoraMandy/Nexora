"""The mascot's own clips of the site (palm up), cut out and lit by the scene: key from the coin, a thin rim of the network's colour. Uso: python3 mandy.py → img/o_###.webp, img/e_###.webp, img/hand.json (where the palm is in each frame)."""
import glob, json, os, subprocess
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); W, H, S = 1152, 804, 1.6
TAKES = {'o': ('present-bust', 0, 96), 'e': ('invite-bust', 42, 100)}                    # name: clip, first frame, how many (30 per second)
HI, MID = [(np.array(v, np.float32) / 255) ** 2.2 for v in ((196, 255, 224), (61, 220, 138))]
blur = lambda a, r: np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255      # noqa: E731


def one(j):
    n, i, c, A = j
    s = (int(W * S), int(H * S)); im = Image.fromarray(c).resize(s, Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.8, 70, 2)); a = np.asarray(Image.fromarray(A).resize(s, Image.LANCZOS)).astype(np.float32) / 255
    a = np.clip((a - .12) / .80, 0, 1); c = (np.asarray(im).astype(np.float32) / 255) ** 2.2; h, w = a.shape; y, x = np.mgrid[0:h, 0:w].astype(np.float32); mx = (a * x).sum() / a.sum()
    c *= (np.clip(1.06 + .34 * np.clip((x - mx) / 520, -1, 1), .7, 1.45))[..., None]          # the light is the coin, on the right
    rim = lambda dx, dy, r, p: np.clip(a - np.roll(np.roll(blur(a, r), dx, 1), dy, 0), 0, 1) ** p      # noqa: E731
    l = c.mean(-1) ** .45
    c += (rim(-12, 8, 7, 1.3) * (.3 + l))[..., None] * (HI * .6 + MID * .5) * 1.25 + (rim(10, 6, 7, 1.4) * (.3 + l))[..., None] * MID * .7
    c = np.clip(c * (1 + c / 2.4) / (1 + c) * 1.12, 0, 1) ** (1 / 2.2)
    hard = np.clip(c, 0, 1); fill = blur3(hard * a[..., None]) / np.clip(blur(a, 3), .05, 1)[..., None]; c = np.where(a[..., None] > .5, hard, np.clip(fill, 0, 1))
    Image.fromarray(np.dstack([c * 255, a * 255]).astype('uint8'), 'RGBA').save(os.path.join(D, 'img', f'{n}_{i + 1:03d}.webp'), quality=88, method=2)
    m = A > 128; cols = np.where(m[:450].any(0))[0]; tip = cols.max(); hand = m[:450, tip - 74:tip - 8]; ys, xs = np.where(hand)                 # the open hand: the last part of the figure to the right
    top = [np.where(hand[:, k])[0].min() for k in range(hand.shape[1]) if hand[:, k].any()]
    return n, i, [float((tip - 74 + xs.mean()) * S), float(np.mean(top) * S)]


def blur3(v): return np.dstack([blur(v[..., k], 3) for k in range(3)])


if __name__ == '__main__':
    jobs = []
    for n, (clip, a, k) in TAKES.items():
        src = glob.glob(os.path.join(D, f'../../assets/mandy/{clip}.*.avc.mp4'))[0]
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout; v = np.frombuffer(raw, np.uint8).reshape(-1, 2 * H, W, 3)
        jobs += [(n, i, v[a + i, :H].copy(), v[a + i, H:, :, 1].copy()) for i in range(k)]
    with Pool(4) as p: R = p.map(one, jobs, 4)
    hand = {}
    for n, i, xy in sorted(R): hand.setdefault(n, []).append(xy)
    k = np.array([1, 2, 3, 2, 1.]) / 9
    for n, L in hand.items(): q = np.array(L); q = np.pad(q, ((2, 2), (0, 0)), 'edge'); hand[n] = np.stack([np.convolve(q[:, z], k, 'valid') for z in (0, 1)], 1).round(1).tolist()
    json.dump({'w': int(W * S), 'h': int(H * S), 'hand': hand}, open(os.path.join(D, 'img', 'hand.json'), 'w')); print({n: (len(L), L[0], L[len(L) // 2]) for n, L in hand.items()})

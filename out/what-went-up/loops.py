"""Mandy standing, from the clips of the site (colour above, transparency below), with the blue light of the page on her edge → $NXV_WORK/loops/.   python3 loops.py"""
import glob, os, pathlib, subprocess
from multiprocessing import Pool
import cv2, numpy as np
D = pathlib.Path(__file__).resolve().parent; O = pathlib.Path(os.environ['NXV_WORK']) / 'loops'; W, H = 732, 1100; TAKES = {'p': ('present-full', 0, 150), 'i': ('invite-full', 20, 130)}
def one(j):
    n, i, c, a = j; c = c[..., ::-1].astype(np.float32) / 255; a = a.astype(np.float32) / 255; b = cv2.GaussianBlur(a, (0, 0), 7); edge = np.clip((1 - b) * 2.1, 0, 1) * a; y = np.linspace(0, 1, H, dtype=np.float32)[:, None]; L = np.roll(b, 9, 1); side = np.clip((a - L) * 2.2, 0, 1) * a
    v = c * (1.03 - .26 * y[..., None]) + edge[..., None] * np.float32([1., .46, .30]) * .50 + side[..., None] * np.float32([.75, .86, 1.]) * .22; v = np.clip(v, 0, 1); cv2.imwrite(str(O / f'{n}_{i:03d}.webp'), (np.dstack([v, a]) * 255 + .5).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 92])
if __name__ == '__main__':
    O.mkdir(parents=True, exist_ok=True)
    for n, (clip, a, k) in TAKES.items():
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', glob.glob(str(D / f'../../assets/mandy/{clip}.*.avc.mp4'))[0], '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout; v = np.frombuffer(raw, np.uint8).reshape(-1, 2 * H, W, 3)
        with Pool(2) as p: p.map(one, [(n, i, v[(a + i) % len(v), :H], v[(a + i) % len(v), H:, :, 1]) for i in range(k)], 8)
        print(n, len(v))

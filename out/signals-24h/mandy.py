"""Mandy on her stage, from the clips of the site (color above, transparency below) -> img/m_<name>_###.webp.   python3 mandy.py"""
import glob, pathlib, subprocess
from multiprocessing import Pool
import numpy as np
from PIL import Image
D = pathlib.Path(__file__).resolve().parent; W, H = 732, 1100; TAKES = {'p': ('present-full', 0, 150), 'i': ('invite-full', 30, 130)}
def one(j): n, i, c, a = j; Image.fromarray(np.dstack([c, a]), 'RGBA').save(D / 'img' / f'm_{n}_{i:03d}.webp', quality=90, method=3)
if __name__ == '__main__':
    for n, (clip, a, k) in TAKES.items():
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', glob.glob(str(D / f'../../assets/mandy/{clip}.*.avc.mp4'))[0], '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout; v = np.frombuffer(raw, np.uint8).reshape(-1, 2 * H, W, 3)
        with Pool(4) as p: p.map(one, [(n, i, v[a + i, :H], v[a + i, H:, :, 1]) for i in range(k)], 8)
        print(n, len(v))

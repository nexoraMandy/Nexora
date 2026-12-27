"""The pictures the scenes need, from the masters of the opening (out/mandy-intro/masters), the last film and the cases of the site.  python3 prep.py  (~20 s)"""
import glob, os, shutil, subprocess
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
os.chdir(os.path.dirname(os.path.abspath(__file__)))
M = '../../mandy-intro/masters/'


def cut(a):      # one frame: the picture on top, its cut-out below
    name, i, out = a
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', M + name + '.mp4', '-vf', f'select=eq(n\\,{i}),scale=in_color_matrix=bt709:in_range=pc,format=rgb24', '-frames:v', '1', '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout
    a = np.frombuffer(b, np.uint8).reshape(2668, 1770, 3).astype(np.float32) / 255
    p, m = a[:1334], a[1334:, :, :1]
    Image.fromarray((np.clip(np.dstack([np.where(m > .01, p / np.maximum(m, .01), 0), m]), 0, 1) * 255).astype('uint8'), 'RGBA').save(out)


list(ThreadPoolExecutor(3).map(cut, [('open', 156, 'h156.png'), ('open', 196, 'face.png'), ('match', 68, 'matchA.png')]))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', M + 'match-flame.mp4', '-vf', 'select=eq(n\\,68)', '-frames:v', '1', 'fl68.png'], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '70.3', '-i', '../../strings-attached/Strings-Attached-en.mp4', '-frames:v', '1', 'neon70.3.png'], check=True)
for f in glob.glob(M + 'paper/*.webp'):
    shutil.copy(f, '.')
for c in ('001', '003', '009', '010', '012', '013'):
    shutil.copy(glob.glob(f'../../../assets/mfc/{c}.*.webp')[0], f'c{c}.webp')
subprocess.run(['python3', 'sign_light.py'], check=True)

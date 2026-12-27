"""The detective at her desk (clips of the MANDY FILES page of the site, colour over alpha, 720 × 690) → transparent pictures, 30 per second. python3 noir.py OUT clip clip …"""
import glob, os, subprocess, sys
import cv2, numpy as np
ROOT = os.path.abspath(os.path.dirname(os.path.abspath(__file__)) + '/../..'); out = sys.argv[1]
for c in sys.argv[2:]:
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', glob.glob(f'{ROOT}/assets/noir/c-{c}.avc.*.mp4')[0], '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    F = np.frombuffer(raw, np.uint8).reshape(-1, 1380, 720, 3); os.makedirs(f'{out}/noir-{c}', exist_ok=True)
    for i, f in enumerate(F):
        a = np.clip((f[690:, :, 0].astype(np.float32) / 255 - .02) / .96, 0, 1); col = np.clip(f[:690].astype(np.float32) / np.maximum(a, .02)[..., None], 0, 255) * (a[..., None] > .01)
        cv2.imwrite(f'{out}/noir-{c}/{i:03d}.webp', np.dstack([col, a * 255]).round().astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 94])
    print(c, len(F))

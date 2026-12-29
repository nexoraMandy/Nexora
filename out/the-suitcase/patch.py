#!/usr/bin/env python3
"""A lamp of the background that shows through a slit of her hair for a few pictures is painted over with what is around it.
   python3 patch.py PIECE.mp4 first last x y w h   (pictures of the piece, a box of the 1920x1080 picture; only what is red and bright inside the box changes)"""
import os
import subprocess
import sys

import cv2
import numpy as np

f, a, b, x, y, w, h = sys.argv[1], *map(int, sys.argv[2:9]); W, H = 1920, 1080
r = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', f, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-vf', 'scale=in_color_matrix=bt709:in_range=tv', '-'], stdout=subprocess.PIPE)
o = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '12',
                      '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-g', '30', f + '.fix.mp4'], stdin=subprocess.PIPE)
n = hit = 0
while len(d := r.stdout.read(W * H * 3)) == W * H * 3:
    p = np.frombuffer(d, np.uint8).reshape(H, W, 3).copy()
    if a <= n <= b:
        c = p[y:y + h, x:x + w].copy(); q = c.astype(int); m = (((q[..., 2] > 58) & (q[..., 1] < .50 * q[..., 2])) | (q[..., 2] > 130)).astype(np.uint8)
        if m.any():
            hit += 1; m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8)); m = cv2.dilate(m, np.ones((7, 7), np.uint8)); s = cv2.inpaint(c, m, 5, cv2.INPAINT_TELEA); g = np.random.default_rng(n).normal(0, 1.6, s.shape[:2])[..., None]
            p[y:y + h, x:x + w] = np.where(m[..., None] > 0, np.clip(s + g, 0, 255), c).astype(np.uint8)
    o.stdin.write(p.tobytes()); n += 1
o.stdin.close(); o.wait(); os.replace(f + '.fix.mp4', f); print(f, n, 'pictures,', hit, 'patched')

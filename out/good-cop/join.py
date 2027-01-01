"""All the pictures in a row, and the sound: python3 join.py GOOD BAD OUT.mp4 [sheet]      GOOD: the folder of scene.py (v/, mix.wav) · BAD: the folder of rec.js (cop/). 1008 × 1792, 30 pictures a second, what X takes.
The film is cut here and nowhere else: what is not of her belongs to the other one; between 26.5 and 31.5 the two of them share the picture."""
import os, subprocess, sys, cv2, numpy as np
A, B, OUT = sys.argv[1:4]; N, HALF = round(35.5 * 30), (795, 945); sheet = len(sys.argv) > 4
NOIR = [(60, 105), (150, 225), (270, 330), (465, 540), (615, 630), (690, 795), HALF]; noir = lambda n: any(a <= n < b for a, b in NOIR); read = lambda p: cv2.imread(p) if os.path.exists(p) else None
def picture(n):
    c = read(f'{B}/cop/{n:04d}.jpg') if noir(n) else None
    if noir(n) and not HALF[0] <= n < HALF[1]: return c
    v = read(f'{A}/v/{2 * n:04d}.jpg')
    if v is None: return None
    v = cv2.resize(v, (1008, 1792), interpolation=cv2.INTER_AREA)
    if not noir(n): return v
    if c is None: return None
    v[:896] = c; v[893:899] = (8, 8, 10); return v
if sheet:
    T = range(0, N, int(sys.argv[4])); I = [picture(n) for n in T]; z = np.zeros((1792, 1008, 3), np.uint8) + 60; I = [cv2.putText(cv2.resize(z if i is None else i, (202, 358), interpolation=cv2.INTER_AREA), '%.2f' % (n / 30), (6, 18), 0, .5, (0, 255, 255), 1) for n, i in zip(T, I)]; c = 10; I += [I[0] * 0] * (-len(I) % c); cv2.imwrite(OUT, np.vstack([np.hstack(I[k:k + c]) for k in range(0, len(I), c)]), [1, 92]); sys.exit()
miss = [n for n in range(N) if not (os.path.exists(f'{B}/cop/{n:04d}.jpg') if noir(n) else True) or ((not noir(n) or HALF[0] <= n < HALF[1]) and not os.path.exists(f'{A}/v/{2 * n:04d}.jpg'))]
if miss: sys.exit(f'{len(miss)} pictures are missing: {miss[:12]}')
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1008x1792', '-r', '30', '-i', '-', '-i', A + '/mix.wav', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:v', 'libx264', '-preset', 'medium', '-profile:v', 'high', '-level:v', '4.0', '-crf', '18', '-maxrate', '10M', '-bufsize', '16M', '-g', '60', '-bf', '2', '-color_range', 'tv', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-map_metadata', '-1', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for n in range(N): p.stdin.write(picture(n).tobytes())
p.stdin.close(); p.wait(); print(OUT, N, 'pictures', os.path.getsize(OUT) // 1024, 'KB')

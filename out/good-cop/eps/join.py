"""All the pictures of an episode in a row, and the sound: EPD=<episode> python3 join.py GOOD BAD OUT.mp4 [sheet]      GOOD: the folder of scene.py (v/, mix.wav) · BAD: the folder of rec.js (cop/). 1008 × 1792, 30 pictures a second, what X takes.
What belongs to the bad cop is said in plan.py (NIGHT); all the rest was made by scene.py."""
import os, subprocess, sys, cv2, numpy as np
sys.path.insert(0, os.environ['EPD']); import plan; A, B, OUT = sys.argv[1:4]; N = round(plan.DUR * 30); sheet = len(sys.argv) > 4; NOIR = [(round(a * 30), round(b * 30)) for a, b, *_ in plan.NIGHT]; noir = lambda n: any(a <= n < b for a, b in NOIR); path = lambda n: f'{B}/cop/{n:04d}.jpg' if noir(n) else f'{A}/v/{2 * n:04d}.jpg'
def picture(n): p = path(n); v = cv2.imread(p) if os.path.exists(p) else None; return v if v is None or v.shape[0] == 1792 else cv2.resize(v, (1008, 1792), interpolation=cv2.INTER_AREA)
if sheet:
    T = range(0, N, int(sys.argv[4])); I = [picture(n) for n in T]; z = np.zeros((1792, 1008, 3), np.uint8) + 60; I = [cv2.putText(cv2.resize(z if i is None else i, (202, 358), interpolation=cv2.INTER_AREA), '%.2f' % (n / 30), (6, 18), 0, .5, (0, 255, 255), 1) for n, i in zip(T, I)]; c = 10; I += [I[0] * 0] * (-len(I) % c); cv2.imwrite(OUT, np.vstack([np.hstack(I[k:k + c]) for k in range(0, len(I), c)]), [1, 92]); sys.exit()
miss = [n for n in range(N) if not os.path.exists(path(n))]
if miss: sys.exit(f'{len(miss)} pictures are missing: {miss[:12]}')
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1008x1792', '-r', '30', '-i', '-', '-i', A + '/mix.wav', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:v', 'libx264', '-preset', 'medium', '-profile:v', 'high', '-level:v', '4.0', '-crf', '18', '-maxrate', '10M', '-bufsize', '16M', '-g', '60', '-bf', '2', '-color_range', 'tv', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-map_metadata', '-1', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for n in range(N): p.stdin.write(picture(n).tobytes())
p.stdin.close(); p.wait(); print(OUT, N, 'pictures', os.path.getsize(OUT) // 1024, 'KB')

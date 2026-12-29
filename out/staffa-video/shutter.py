# reads from rec.js: for each frame, how many pictures, then the pictures (JPEG); writes the mean of them to the film
import sys, struct, subprocess
import numpy as np, cv2
f = sys.stdin.buffer; out = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1920x1080', '-r', '60', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', sys.argv[1]], stdin=subprocess.PIPE)
while True:
    h = f.read(4)
    if len(h) < 4: break
    n = struct.unpack('<I', h)[0]; s = None
    for _ in range(n):
        l = struct.unpack('<I', f.read(4))[0]; im = cv2.imdecode(np.frombuffer(f.read(l), np.uint8), cv2.IMREAD_COLOR); s = im.astype(np.uint16) if s is None else s + im
    out.stdin.write(((s + n // 2) // n).astype(np.uint8).tobytes())
out.stdin.close(); sys.exit(out.wait())

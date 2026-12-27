"""What the film needs, into $NXV_WORK: the QR code of the link of the site (scripts/trade.py, BOTS 'alt'), her face for the avatar, and
Mandy's `invite` loop of the site at 60 frames a second (scripts/mandy_studio.py, optical flow), with the light of the scene on her edge.
   NXV_WORK=FOLDER python3 prep.py"""
import json, multiprocessing as mp, os, re, subprocess, sys, glob
import cv2, numpy as np, segno
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.realpath(D + '/../..'); W = os.environ['NXV_WORK']; sys.path.insert(0, R + '/scripts')
import mandy_studio as ST
url = re.search(r"'id': 'alt'.*?'u': '([^']+)'", open(R + '/scripts/trade.py', encoding='utf8').read(), re.S).group(1); assert url.startswith('https://t.me/altcoinist'), url
q = segno.make(url, error='m', micro=False); M = [[int(x) for x in row] for row in q.matrix]; print(url, 'QR', len(M))
json.dump({'url': url, 'qr': M}, open(W + '/data.json', 'w'))
# ---- her: colour on top, alpha below (732 x 1100 each)
FROM, N = 14, 118                                                           # she looks at the code, then at us
src = glob.glob(R + '/assets/mandy/invite-full.*.avc.mp4')[0]; raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
A = np.frombuffer(raw, np.uint8).reshape(-1, 2200, 732, 3)[FROM:FROM + N]; fr = [np.dstack([a[:1100], a[1100:, :, 0]]) for a in A]
fr = ST.retime(fr, 30, 60); out = W + '/mandy'; os.makedirs(out, exist_ok=True); [os.remove(f) for f in glob.glob(out + '/*')]
def lit(f):
    p = f.astype(np.float32) / 255; c, a = p[..., :3], p[..., 3:4]
    def rim(dx, dy, s): sh = cv2.GaussianBlur(cv2.warpAffine(a, np.float32([[1, 0, dx], [0, 1, dy]]), (a.shape[1], a.shape[0])), (0, 0), s)[..., None]; return np.clip(a - sh, 0, 1) * a
    g, b = rim(-13, 5, 6), rim(12, 6, 7); lum = .35 + .65 * c.max(2, keepdims=True)
    c = c * np.array([.90, .92, .96]) + g * lum * np.array([.18, 1.0, .55]) * .40 + b * lum * np.array([.35, .5, 1.0]) * .45
    return np.dstack([np.clip(c, 0, 1), a])
def one(i):
    o = lit(fr[i]); a = np.maximum(o[..., 3:4], 1e-4); o[..., :3] = np.clip(o[..., :3] / a, 0, 1); Image.fromarray((o * 255 + .5).astype(np.uint8)).save(f'{out}/{i:03d}.png', compress_level=1)
cv2.setNumThreads(1)
with mp.get_context('fork').Pool(os.cpu_count()) as pool: pool.map(one, range(len(fr)))
print('mandy', len(fr), 'frames')

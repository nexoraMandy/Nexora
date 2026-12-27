"""How far her face is from the official one: the same 203 points on the picture of the site and on a drawing of the bench, in distances between the eyes.
    python3 measure.py OUT/flat.jpg [face|close]      (the drawing: node shots.js OUT '{"k":"rest","v":"face","l":"flat","sp":0,"n":"flat"}')"""
import glob, os, sys, cv2, numpy as np
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); from base import land, PIC, ROOT
VIEW = {'face': (6.4, -.2), 'close': (3.4, -.35), 'long': (6.4, -.2), 'closelong': (3.4, -.35)}                    # height of the picture and its middle, in units of the scene (bench.js)


def numbers(q):
    a, b = q[:24].mean(0), q[24:48].mean(0); d = b - a; n = (q - (a + b) / 2) @ (np.array([[d[0], d[1]], [-d[1], d[0]]]) / (d @ d)).T; w = lambda i, j: abs(n[i][0] - n[j][0]); bl, br = n[145:165], n[165:185]
    return {'nose, width': w(188, 193), 'nose, length': n[202][1], 'mouth, width': w(48, 66), 'mouth, height': n[48:84][:, 1].mean(), 'lips, thickness': np.ptp(n[48:84][:, 1]), 'eyes, width': (w(0, 12) + w(24, 36)) / 2, 'eyes, opening': (abs(n[6][1] - n[18][1]) + abs(n[30][1] - n[42][1])) / 2, 'brow to eye': -(bl[:, 1].mean() + br[:, 1].mean()) / 2, 'chin': n[108:145][:, 1].max()}


def official():
    a = np.array(Image.open(glob.glob(f'{ROOT}/assets/mt/{PIC}.*.webp')[0]).convert('RGBA')).astype(np.float32) / 255; al = a[..., 3]; ys = np.where(al.max(1) > .4)[0][0]; xs = np.where(al[ys:ys + 140].max(0) > .4)[0]
    return numbers(land(cv2.resize(a[..., :3] * al[..., None] + .08 * (1 - al[..., None]), None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC), ((xs[0] + xs[-1]) * 2, (ys + 145) * 4), 224))


if __name__ == '__main__':
    h, y = VIEW[sys.argv[2] if len(sys.argv) > 2 else 'face']; im = cv2.imread(sys.argv[1])[..., ::-1].astype(np.float32) / 255; s = im.shape[0] / h; o, n = official(), numbers(land(im, (im.shape[1] / 2, im.shape[0] / 2 + (y - .05) * s), 2.13 * s))
    for k in o: print(f'{k:16} official {o[k]:.3f}   3D {n[k]:.3f}   {(n[k] / o[k] - 1) * 100:+.1f}%')

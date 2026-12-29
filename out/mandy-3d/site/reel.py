"""Stage 10: today's Mandy of the page beside the new one, clip by clip, put together as the page does it (the clips one after the other with no cut between them, the mouth of the sheet laid on her face by the sound of the recording).
    NXV_WORK=… python3 site/reel.py OUT.mp4 brim coin … talk3:pt_059d77c8 …        a clip, or a clip with a recording said over it (the voice begins .34 s into it)      · one: only the new one"""
import json, os, subprocess, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
import lips, noir
R = lips.R; I0 = np.array([1, 0, 0, 0, 1, 0]); LEAD = .34; F = ImageFont.truetype(os.environ.get('FONT', 'DejaVuSans-Bold.ttf'), 44)


class Her:
    """a set of clips and its mouth: the list the page reads, and where its files are"""
    def __init__(s, root, man, mouth):
        s.root, s.c, s.l = root, json.load(open(man))['c'], json.load(open(mouth)); a = np.asarray(Image.open(s.file(s.l['u'])).convert('RGB')); b = s.l['b']; s.cell = [a[i // s.l['c'] * b[3]:][:b[3], i % s.l['c'] * b[2]:][:, :b[2]] for i in range(s.l['n'])]
    def file(s, u): return str(s.root / u)
    def clip(s, k):
        a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', s.file(s.c[k]['avc']), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout, np.uint8).reshape(-1, 1380, 720, 3); return np.concatenate([a[:, :690], a[:, 690:, :, :1]], 3)
    def play(s, k, h):
        A = s.clip(k)
        if not h: return [a.astype(np.float32) for a in A]
        q = s.l['s'][h.split('_')[-1]]; m = np.array(s.l['t'][k]['m'], float).reshape(-1, 11) * np.array(s.l['q']); st = s.l['k']; o = []
        for i, a in enumerate(A):
            j = int(round((i / 30 - LEAD) * 30)); z = min(i / st, len(m) - 1); r = m[int(z)] * (1 - z % 1) + m[min(int(z) + 1, len(m) - 1)] * (z % 1); a = a.astype(np.float32)
            n = ord(q[j]) - 35 - (ord(q[j]) > 92) if 0 <= j < len(q) else 0; k_ = float(np.clip(min(j + 6, len(q) + 6 - j) / 5, 0, 1)); o.append(lips.lay(a, s.cell[n], r[:6] + I0, r[6:], k_) if k_ > 0 else a)
        return o


def ground(w, h):
    """the office, out of focus: warm dark, the light of the blinds"""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); u, v = x / w, y / h; b = np.exp(-(((u - .42) / .40) ** 2 + ((v - .34) / .42) ** 2)); s = .5 + .5 * np.sin((v * 1.0 - u * .10) * 58); return np.stack([9 + b * (17 + 9 * s), 7 + b * (11 + 6 * s), 6 + b * (6 + 3 * s)], 2)


def main(out, *Q):
    one = 'one' in Q; Q = [q for q in Q if q != 'one']; new = Her(noir.N.ROOT, noir.N.MAN, f'{noir.N.OUT}/mandy_lips.json'); old = None if one else Her(noir.R, f'{noir.R}/data/mandy_noir.json', f'{noir.R}/data/mandy_lips.json'); S = 1.32; W, H = 1920, 1080; w, h = int(720 * S), int(690 * S); BG = ground(960, H); snd = []; t = 0
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', out + '.v.mp4'], stdin=subprocess.PIPE)
    tag = [None] * 3
    for j, n in enumerate(('HOJE', 'NOVA', 'GESTO NOVO')): im = Image.new('L', (960, 90)); ImageDraw.Draw(im).text((60, 24), n, font=F, fill=255); tag[j] = np.asarray(im).astype(np.float32)[..., None] / 255
    for q in Q:
        k, _, r = q.partition(':'); r and snd.append((t + LEAD, r)); A = [x.play(k, r) for x in (old, new) if x and k in x.c]; lone = len(A) < 2 and not one; n = min(map(len, A)); print(k, r, n, 'frames', flush=True)
        for i in range(n):
            o = []
            for j, a in enumerate(A):
                b = BG.copy(); z = cv2.resize(a[i], (w, h), interpolation=cv2.INTER_CUBIC); y0, x0 = H - h, (960 - w) // 2; z = z[:, max(0, -x0):][:, :960]; x0 = max(0, x0); c = b[y0:, x0:x0 + z.shape[1]]; c[:] = z[..., :3] + c * (1 - z[..., 3:] / 255); g = tag[2 if lone else 1 if one else j]; b[:90] = b[:90] * (1 - g) + g * np.array([232, 217, 176]); o.append(b)
            f = np.hstack(o) if len(o) > 1 else np.hstack([np.repeat(BG[:, :1], 480, 1), o[0], np.repeat(BG[:, -1:], 480, 1)]); f[:, 959:961] *= .35 if len(o) > 1 else 1; p.stdin.write(f.clip(0, 255).astype(np.uint8).tobytes())
        t += n / 30
    p.stdin.close(); p.wait(); from align import wav
    x = np.zeros(int(t * 48000) + 48000, np.float32)
    for a, r in snd: v = wav(r, 48000); i = int(a * 48000); x[i:i + len(v)] += v[:len(x) - i]
    x[:int(t * 48000)].tofile(out + '.f32'); print(f'{t:.2f} s')


if __name__ == '__main__': main(*sys.argv[1:])

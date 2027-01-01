"""HOW I SCORE A WALLET: Mandy in front of the place that film.js draws (the words come after, in the page). Her pictures come from the engine of the series (branch claude/brave-wozniak-lb3za0: out/mandy-series, mandy-room, mandy-presents), with ACT = this folder.
    SERIES=…/out/mandy-series python3 her.py WORK PLACE still OUT.jpg 9 42 …        python3 her.py WORK PLACE part i n FOLDER
WORK: out/f/*.png and out/track.b07.json (../mandy-presents/film.py); PLACE: 0000.jpg … (rec.js place)"""
import json, os, sys, cv2, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); AV = sys.argv[1:]; WORK, BG = os.path.abspath(AV[0]), os.path.abspath(AV[1]); sys.argv = ['common.py', D, WORK]; sys.path.insert(0, os.environ['SERIES']); import common as C
W, H, FPS, f32, B, BB, hx, ss, lerp = C.W, C.H, 30, np.float32, C.B, C.BB, C.hx, C.ss, C.lerp; C.WK = WORK + '/out'; C.R.WK = WORK
_light = C.fast.light; _E = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (91, 91))
def whole(a):
    """the hole between her hair and her shoulder is not an edge: a light from the side painted her jaw there, violet and green. For the light she has no such hole"""
    s = cv2.resize(a, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA); p = cv2.copyMakeBorder((s * 255 + .5).astype(np.uint8), 60, 60, 60, 60, cv2.BORDER_REPLICATE); q = cv2.erode(cv2.morphologyEx(p, cv2.MORPH_CLOSE, _E), np.ones((5, 5), np.uint8))[60:-60, 60:-60].astype(np.float32) / 255
    return np.ascontiguousarray(np.maximum(a, cv2.resize(q, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_LINEAR)).astype(np.float32))                     # the closed shape a little smaller than her, over her own: no seam where they meet
C.fast.light = lambda K, c, a, S: _light(K, c, whole(a), S)
SHOT = [(7.5, 14.95), (40., 44.5), (72., 77.5)]
# the light on her is the light of the place: blue, the purple of the wallet, the gold of the box, green where somebody proved it
L0 = dict(key=('fff3ea', .98, (-.55, -.5, .7)), l=('7f9cff', 1.5), r=('7f9cff', 1.5), amb=('2a45ff', .30), ev=1.); LIGHT = [(-1, '6f8cff', '8fb0ff'), (10.35, '6f8cff', '8fb0ff'), (11.2, '5fe3a1', 'b08cff'), (15., '5fe3a1', 'b08cff'), (40., 'ffc766', '8f9cff'), (42.5, 'ffc766', '8f9cff'), (42.66, 'ffe0a0', 'ffd27a'), (43.3, '9ab0ff', '8f9cff'), (72., '5fe3a1', 'b08cff'), (74.2, '7fa2ff', 'b08cff'), (99, '7fa2ff', 'b08cff')]
def light(t):
    i = max(j for j in range(len(LIGHT)) if LIGHT[j][0] <= t); a, b = LIGHT[i], LIGHT[min(i + 1, len(LIGHT) - 1)]; u = ss(t, a[0], b[0]) if b[0] > a[0] else 0; m = lambda p, q: ''.join('%02x' % int(round(lerp(int(p[k:k + 2], 16), int(q[k:k + 2], 16), u))) for k in (0, 2, 4)); return dict(L0, r=(m(a[1], b[1]), 1.55), l=(m(a[2], b[2]), 1.5))


class Set(C.R.Set):
    def __init__(s): s.y, s.x = np.mgrid[0:H, 0:W].astype(f32); s.y1 = s.y / H; s.tr = json.load(open(WORK + '/out/track.b07.json')); s.st = {}


def rise(t):
    """she comes up from under the picture on a beat, and leaves the same way: how many dots down"""
    for a, z in SHOT:
        if a - .01 <= t <= z + .01: up = (1 - C.out(t, a, a + .46)) * 1150; dn = 0 if z > 70 or 44 < z < 45 else ss(t, z - .42, z) ** 2 * 1300; return up + dn
    return None


def picture(st, t):
    n = int(round(t * FPS)); im = cv2.imread(f'{BG}/{n:04d}.jpg')[..., ::-1].astype(f32) / 255; d = rise(t); s = C.K.lin(im); a = C.K.her(f'{C.WK}/f/{int(round(t * C.FPS)):04d}.png')[..., 3]; v = C.film(st, C.her(st, t, s.copy(), light(t)), t); al = np.clip(cv2.GaussianBlur(a, (0, 0), 1.) * 1.15 - .05, 0, 1)
    if d > .5:                                                                 # the whole of her moves; her own blur is the speed
        M = f32([[1, 0, 0], [0, 1, d]]); v, al = [cv2.warpAffine(q, M, (W, H), borderMode=m) for q, m in ((v, cv2.BORDER_REPLICATE), (al, cv2.BORDER_CONSTANT))]; d2 = rise(min(max(t + .5 / FPS, t), 99)); d1 = rise(t - .25 / FPS); k = int(min(120, abs((d2 if d2 is not None else d) - (d1 if d1 is not None else d)))) | 1
        if k > 3: q = np.dstack([v * al[..., None], al]); q = cv2.blur(q, (1, k)); al = q[..., 3]; v = q[..., :3] / np.maximum(al[..., None], 1e-3)
    sh = cv2.GaussianBlur(al, (0, 0), 46)[..., None] * .55; g = np.clip((st.y[:, :1] - 1420) / 420, 0, 1); g = (g * g * (3 - 2 * g) * .80)[..., None]; v = v * (1 - g) + f32([.016, .024, .060]) * g              # the foot of her goes into the dark, where the words are
    o = im * (1 - sh); return np.clip(o * (1 - al[..., None]) + v * al[..., None], 0, 1)


if __name__ == '__main__':
    st = Set(); go = lambda t: (picture(st, t)[..., ::-1] * 255 + .5).astype(np.uint8)
    if AV[2] == 'still': L = [cv2.resize(go(float(t)), (540, 960), interpolation=cv2.INTER_AREA) for t in AV[4:]]; cv2.imwrite(AV[3], np.vstack([np.hstack((L[i:i + 5] + [np.zeros_like(L[0])] * 4)[:5]) for i in range(0, len(L), 5)]) if len(L) > 1 else go(float(AV[4])))
    else:
        i, n, o = int(AV[3]), int(AV[4]), AV[5]; os.makedirs(o, exist_ok=True); F = [f for f in range(2325) if any(a - .001 <= f / FPS < z - .001 for a, z in SHOT)]
        for f in F[i::n]:
            p = f'{o}/{f:04d}.jpg'
            if not os.path.exists(p): cv2.imwrite(p + '.tmp.jpg', go(f / FPS), [cv2.IMWRITE_JPEG_QUALITY, 98]); os.rename(p + '.tmp.jpg', p)

# the eyebrow that hung in the air beside his head, taken out of the pictures of the white table: trim.py IN OUT i n [name…]
import sys, os, json, math, numpy as np, cv2, OpenEXR
I, O, i, n, *only = sys.argv[1:]; i, n = int(i), int(n); S = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/day.json'))['states']; os.makedirs(O, exist_ok=True)
T = lambda x, y, z: np.array([[1, 0, 0, x], [0, 1, 0, y], [0, 0, 1, z], [0, 0, 0, 1.]])
def R(a, ax): c, s = math.cos(a), math.sin(a); m = np.eye(4); j, k = {'X': (1, 2), 'Z': (0, 1)}[ax]; m[j, j] = m[k, k] = c; m[j, k] = -s; m[k, j] = s; return m
B3 = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]])                          # Blender → x right, y up, z to you
a, b = np.meshgrid(np.linspace(0, 2 * math.pi, 48), np.linspace(0, math.pi, 24)); BALL = np.c_[(.80 * np.cos(a) * np.sin(b)).ravel(), (.768 * np.sin(a) * np.sin(b)).ravel(), (.46 + .744 * np.cos(b)).ravel(), np.ones(a.size)]
names = [k for k in S if not only or k in only][i::n]
for k in names:
    p = f'{O}/{k}.exr'
    if os.path.exists(p): continue
    s = S[k]; f = OpenEXR.File(f'{I}/{k}.exr'); ch = f.channels(); q = s['do'].get('head')
    if not q: os.link(f'{I}/{k}.exr', p); continue
    A = ch['RGBA'].pixels if 'RGBA' in ch else np.dstack([ch[c].pixels for c in 'RGBA']); H, W = A.shape[:2]; M = np.array(q[1]).reshape(4, 4) @ B3
    h, x, yy, dx, dy = s.get('cam') or [15, .1, -3.5, 0, -.02]; d = h * 2.352; P = np.array([x + dx * d, yy + dy * d, d * math.sqrt(1 - dx * dx - dy * dy)]); fw = np.array([x, yy, 0]) - P; fw /= np.linalg.norm(fw); r = np.cross(fw, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, fw); g = H / 2 / math.tan(math.radians(12))
    def pr(V): v = (V @ M.T)[:, :3] - P; z = v @ fw; return np.c_[W / 2 + g * (v @ r) / z, H / 2 - g * (v @ u) / z]
    SS = 4; hull = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(hull, cv2.convexHull((pr(BALL) * 16).astype(np.int32).reshape(-1, 1, 2)), 255, cv2.LINE_AA, 4); hull = cv2.dilate(hull, np.ones((3, 3), np.uint8)).astype(np.float32) / 255
    l = q[0]; by, tl = dict(half=(.275, -.10), wide=(.40, .09), left=(.34, .0), shut=(.30, .06)).get(l, (.335, .05)); Z = np.zeros((H, W), np.uint8)
    for e in (1, -1):
        m = T(e * .41, -.60, .56) @ R(e * .50, 'Z') @ R(-.08, 'X'); V = np.array([(-.19, -.07, by + tl * e, 1), (0, -.105, by + .055, 1), (.19, -.07, by - tl * e, 1)]) @ m.T; L = pr(V); c_ = pr(np.array([[0, 0, .46, 1], [.05, 0, .46, 1]])); px = np.linalg.norm(c_[1] - c_[0]) / .05; cv2.polylines(Z, [(L * 16).astype(np.int32).reshape(-1, 1, 2)], False, 255, max(3, round(px * .125)), cv2.LINE_AA, 4)
    C_ = pr(np.array([[0, 0, 1.34, 1]]))[0]; cv2.circle(Z, tuple(int(v) for v in C_), round(px * .31), 0, -1); al = np.clip(A[..., 3], 1e-4, 1); dark = np.clip((.42 - A[..., 0] / al) / .12, 0, 1) * (np.clip((.95 - A[..., 1] / al) / .1, 0, 1)); w = Z.astype(np.float32) / 255 * (1 - hull) * dark; w = np.where(w > .25, 1, w * 4).astype(np.float32); A = A * (1 - w[..., None]); OpenEXR.File(f.header(), {'RGBA': A.astype(np.float16)}).write(p + '.part'); os.rename(p + '.part', p)
print('trimmed', len(names))

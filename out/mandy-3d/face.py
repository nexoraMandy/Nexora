"""Mandy's living face, second generation (the first: ../eighteen-seconds/face.py, still used for the still, the relief and the motion model).
New here: the lids are drawn on the still for every frame (lids.py), so both eyes close, together and all the way; every frame is then
sharpened by a face model (GFPGAN 1.4: iris, lashes, lips, skin) laid back on the moving head; blinks and the wink have a real frame at
each of the 60 frames per second.
    python3 face.py lab OUT.jpg RIG 'dict(…)' …   trial sheet · python3 face.py gen SHOT [i n] · python3 face.py tex SHOT [i n]"""
import os, sys; D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D]; 0
import importlib.util
_s = importlib.util.spec_from_file_location('face18', os.path.join(D, 'face18.py')); f18 = importlib.util.module_from_spec(_s); _s.loader.exec_module(f18)
import cv2, glob, numpy as np; from PIL import Image; from lids import lid, EYE, P, sm; from eyes import ball
S, W, RIG, up = f18.S, f18.W, f18.RIG, f18.up


class OV:
    """The same models in OpenVINO: with the AMX units of the processor (bf16) a frame takes a quarter of the time. NXV_OV = the folder where openvino was installed; without it, onnxruntime."""
    def __init__(s, n, t=None):
        sys.path.append(os.environ['NXV_OV']); import openvino as ov; s.c = ov.Core().compile_model(f'{f18.M}/{n}.onnx', 'CPU', {'INFERENCE_PRECISION_HINT': 'bf16' if 'amx' in open('/proc/cpuinfo').read() and n in ('live_portrait_generator', 'gfpgan_1.4') else 'f32', 'INFERENCE_NUM_THREADS': t or int(os.environ.get('TH', 4)), 'ENABLE_CPU_PINNING': False}); s.r = s.c.create_infer_request(); s.i = [type('I', (), {'name': x.get_any_name(), 'shape': list(x.partial_shape)}) for x in s.c.inputs]
    def get_inputs(s): return s.i
    def run(s, _, d): r = s.r.infer(d); return [np.array(r[o]) for o in s.c.outputs]


if os.environ.get('NXV_OV'): S = f18.S = OV
FF = np.array([[192.98, 239.95], [318.90, 240.19], [256.63, 314.02], [201.26, 371.41], [313.09, 371.15]], np.float32)      # where the model wants eyes, nose and mouth
PT = np.array([[597, 519], [809, 517], [708, 652], [646, 757], [775, 757]], np.float32)                                    # where they are in the still
from lids import MARKS
if MARKS: PT = np.array(MARKS['pt'], np.float32)
KP = [1, 2, 10, 11, 12, 13, 14, 15, 16, 17, 19, 20]


def tuck(p, d=-2.):
    """the red ends where the lips end: the points of the corners, which sit on the crease that runs on past them, are drawn in and closed"""
    p = p.copy(); q = p[48:108]; l, r = q[:, 0].min(), q[:, 0].max(); cx, w = (l + r) / 2, (r - l) / 2; k = np.clip((np.abs(q[:, 0] - cx) / w - .80) / .20, 0, 1) ** 1.5; my = np.interp(q[:, 0], [l, r], [p[48, 1], p[66, 1]]); q[:, 0] -= np.sign(q[:, 0] - cx) * k * d * w / 145; q[:, 1] += (my - q[:, 1]) * k * .35; p[48:108] = q; return p


def arch(im, p, k):
    """one brow up, the one on the lit side, and the other a little down (k: 0…1). The model can only lift both, and then both go behind the fringe: here the skin over that eye is drawn up in the picture itself,
    most of it two thirds of the way to the temple, and the points go with it, so the hairs and the strands of mandy.js follow"""
    if abs(k) < .004: return im, p
    p = p.copy(); e = float(np.linalg.norm(p[0:24].mean(0) - p[24:48].mean(0))); H, W_ = im.shape[:2]; X, Y = np.meshgrid(np.arange(W_, dtype=np.float32), np.arange(H, dtype=np.float32)); D = np.zeros((H, W_), np.float32); new = p.copy()
    for (a, b), (c, d), h, side in (((145, 165), (0, 24), .100 * k * e, 0), ((165, 185), (24, 48), -.016 * k * e, 1)):
        q, lid_ = p[a:b], p[c:d]; x0, x1 = q[:, 0].min(), q[:, 0].max(); f = lambda x: (x1 - x if side == 0 else x - x0) / (x1 - x0)                                                       # 0 at the nose, 1 at the temple
        gx = lambda x: np.interp(f(x), [-.55, -.10, .15, .42, .60, .85, 1.05, 1.6], [0, .20, .52, .95, 1., .64, .38, 0]); g = gx(X[0]).astype(np.float32); g = np.convolve(np.pad(g, 12, 'edge'), np.hanning(25) / np.hanning(25).sum(), 'valid').astype(np.float32)
        mid = np.polyval(np.polyfit(q[:, 0], q[:, 1], 2), np.clip(X[0], x0, x1)); half = .035 * e; top, bot = mid - half - h * g, mid + half - h * g; eye = np.interp(X[0], [x0, x1], [lid_[:, 1].min()] * 2) - .012 * e; up = np.clip((Y - (top - .42 * e)) / (.42 * e), 0, 1); dn = np.clip((eye - Y) / np.maximum(eye - bot, 4), 0, 1); s_ = lambda u: u * u * (3 - 2 * u); D += h * g * np.where(Y < top, s_(up), np.where(Y > bot, dn ** 1.15, 1.)); new[a:b, 1] = q[:, 1] - h * gx(q[:, 0])
    return np.clip(cv2.remap(im.astype(np.float32), X, Y + D, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), 0, 1), new


class Face(f18.LP):
    def __init__(s, rig):
        super().__init__(rig); s.full = np.array(Image.open(f'{W}/src.png')).astype(np.float32) / 255; s.f0 = s.f; s.gf = S('gfpgan_1.4'); s.inp = s.gf.get_inputs()[0].name
        s.lm = S('landmark'); s.br = None
        y, x = np.mgrid[0:512, 0:512].astype(np.float32); r = np.hypot((x - 256) / 172, (y - 300) / 205); s.oval = np.clip((1.06 - r) / .22, 0, 1); s.brow = sum(np.clip((1.12 - np.hypot((x - a) / 62, (y - 203 + .10 * (x - a) * d) / 26)) / .30, 0, 1) for a, d in ((184, -1), (328, 1))); s.eyes = [np.exp(-(((x - a) / 46) ** 2 + ((y - 240) / 26) ** 2) ** 2) for a in (193, 319)]

    def kp(s, m):
        """E: what move.py heard, added to the handles"""
        E = m.get('E')
        if E is None: return super().kp(m)
        e0 = s.e; s.e = s.e + E[None]; o = super().kp({k: v for k, v in m.items() if k != 'E'}); s.e = e0; return o

    def lids(s, kl, kr, sq, ax=0., ay=0.):
        """ax, ay: where the eyes look, in degrees from straight ahead of the face (eyes.py); the lids go with them"""
        if max(kl, kr, sq) < .003 and max(abs(ax), abs(ay)) < .05: s.f = s.f0; return
        d = max(0, -ay) / 34; j = lambda k: 1 - (1 - k) * (1 - d); a = ball(ball(s.full, 'l', ax, ay), 'r', ax, ay)
        c = cv2.warpAffine(lid(lid(a, 'l', j(kl), sq), 'r', j(kr)), s.A, (512, 512), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
        s.f = s.fe.run(None, {'input': cv2.resize(c, (256, 256), interpolation=cv2.INTER_AREA).transpose(2, 0, 1)[None].astype(np.float32)})[0]

    def frame(s, m, k=.85):
        """m: the keys of f18.ex plus kl, kr (lids) and sq (the cheek that pushes the lid)"""
        m = dict(m); kl, kr, sq, ax, ay, up = [m.pop(q, 0) for q in ('kl', 'kr', 'sq', 'ax', 'ay', 'arch')]; s.lids(kl, kr, sq, ax, ay); m['gy'] = m.get('gy', 0) + .9 * max(0, ay); a = s.kp(m); kd = s.st.run(None, {'source': a, 'target': s.src})[0].reshape(1, 21, 3).astype(np.float32); s.off = (kd - a)[0].mean(0)
        r = np.clip(s.gen.run(None, {'feature_volume': s.f, 'source': kd, 'target': s.src})[0][0].transpose(1, 2, 0), 0, 1)
        P = np.c_[PT, np.ones(5)] @ s.A.T; A, _ = cv2.estimateAffinePartial2D(((s.src[0, KP, :2] + 1) * 256).astype(np.float32), ((kd[0, KP, :2] + 1) * 256).astype(np.float32), method=cv2.LMEDS); Q = np.c_[P, np.ones(5)] @ A.T
        M, _ = cv2.estimateAffinePartial2D(Q.astype(np.float32), FF, method=cv2.LMEDS); c = np.clip(cv2.warpAffine(r, M, (512, 512), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), 0, 1)
        o = np.clip(s.gf.run(None, {s.inp: ((c - .5) / .5).transpose(2, 0, 1)[None].astype(np.float32)})[0][0].transpose(1, 2, 0) * .5 + .5, 0, 1)
        o *= (cv2.GaussianBlur(c, (0, 0), 40) + .02) / (cv2.GaussianBlur(o, (0, 0), 40) + .02)                    # the light stays the one of the still
        w = s.oval * k * (1 - .72 * np.clip(s.brow, 0, 1)) * (1 - (.55 + .35 * sq) * kl * s.eyes[0]) * (1 - .55 * kr * s.eyes[1]); z = 2; Z = np.array([[z, 0, z / 2 - .5], [0, z, z / 2 - .5], [0, 0, 1]], np.float64)
        I = (Z @ np.vstack([cv2.invertAffineTransform(M), [0, 0, 1]]))[:2]; big = cv2.resize(r, (1024, 1024), interpolation=cv2.INTER_CUBIC); oo = cv2.warpAffine(o, I, (1024, 1024), flags=cv2.INTER_CUBIC); ww = cv2.warpAffine(w, I, (1024, 1024))[..., None]
        out = np.clip(big * (1 - ww) + oo * ww, 0, 1); s.pts = tuck(s.land(out, A)); out, s.pts = arch(out, s.pts, up); out = s.hairs(s.paint(out, s.pts), s.pts)                # 1024 px
        return s.lash(out, A, kl, sq) if sq > .2 and kl > .5 else out

    def hairs(s, im, p):
        """the hairs of her brows: taken once from the still, finer than any frame, and carried by the points of the brow. Drawn again for every frame they boiled; the face model (GFPGAN) made two stencils of them"""
        if s.br is None:
            A2 = s.A * 2; big = cv2.warpAffine(s.full, A2, (1024, 1024), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); q = s.land(big, np.array([[1., 0, 0], [0, 1, 0]])); g = big.mean(-1); h = np.clip(g - cv2.GaussianBlur(g, (0, 0), 3.2), -.30, .30); s.br = []
            for a, b in ((145, 165), (165, 185)): m = np.zeros((1024, 1024), np.float32); cv2.fillPoly(m, [q[a:b].round().astype(np.int32)], 1.); m = np.clip(cv2.GaussianBlur(cv2.dilate(m, np.ones((13, 13), np.uint8)), (0, 0), 6), 0, 1); s.br.append((a, b, q[a:b].astype(np.float32), (h * m).astype(np.float32)))
        o = im.copy()
        for a, b, q, h in s.br:
            M, _ = cv2.estimateAffine2D(q, p[a:b].astype(np.float32), method=cv2.LMEDS)
            if M is not None: o += 1.15 * cv2.warpAffine(h, M, (1024, 1024), flags=cv2.INTER_CUBIC)[..., None]
        return np.clip(o, 0, 1)

    def land(s, im, A):
        """203 points of the face in the 1024 px frame: 0-47 lids, 48-83 the lips outside, 84-107 inside, 197 and 198 the pupils"""
        P = np.c_[np.c_[PT, np.ones(5)] @ s.A.T, np.ones(5)] @ A.T * 2; c = P.mean(0) - [0, 10]; k = 224 / (np.linalg.norm(P[0] - P[1]) * 2.7); T = np.array([[k, 0, 112 - c[0] * k], [0, k, 112 - c[1] * k]], np.float32)
        return (s.lm.run(None, {'input': cv2.warpAffine(im, T, (224, 224), flags=cv2.INTER_AREA).transpose(2, 0, 1)[None].astype(np.float32)})[2].reshape(-1, 2) * 224 - T[:, 2]) / k

    def paint(s, im, p):
        """the lipstick: one and the same red in every frame, exactly inside the line of the lips (the face model turned the lower lip pale when the mouth was shut)"""
        q = p[48:108]; x0, y0 = np.floor(q.min(0)).astype(int) - [104, 44]; x1, y1 = np.ceil(q.max(0)).astype(int) + [104, 44]; x0, y0 = max(0, x0), max(0, y0); R = im[y0:y1, x0:x1]; h, w = R.shape[:2]; z = 4; o, i = [((q[a:b] - [x0, y0] + .5) * z).round().astype(np.int32) for a, b in ((0, 36), (36, 60))]
        O, I = np.zeros((h * z, w * z), np.uint8), np.zeros((h * z, w * z), np.uint8); cv2.fillPoly(O, [o], 255); cv2.fillPoly(I, [i], 255); f = lambda m, k: cv2.GaussianBlur(cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255, (0, 0), k)
        R = s.corner(R, q - [x0, y0], f(O, 1.7)); r, g, b = R[..., 0], R[..., 1], R[..., 2]; gap = np.percentile(np.abs(q[36:48, 1] - np.interp(q[36:48, 0], q[48:60, 0][::-1], q[48:60, 1][::-1])), 80); inn = f(I, 1.) * np.clip((gap - 3.5) / 4., 0, 1); dark = np.clip((.30 - r) / .12, 0, 1); teeth = np.clip((np.minimum(g, b) / (r + .02) - .52) / .16, 0, 1) * inn; m = np.clip(f(O, 1.7) * 1.25 - .06, 0, 1) * (1 - np.maximum(inn * dark, teeth)); m = m * (1 - np.clip(f(cv2.erode(I, np.ones((9, 9), np.uint8)), 1.) * 1.3, 0, 1)); L = cv2.GaussianBlur(r * (m > .5), (0, 0), 14) / (cv2.GaussianBlur((m > .5).astype(np.float32), (0, 0), 14) + .02)
        v = np.clip(r * (1 + .75 * (.66 / np.maximum(L, .30) - 1)), 0, 1); v = np.clip(v + .5 * (v - cv2.GaussianBlur(v, (0, 0), 2.2)), 0, 1); hot = np.clip((np.minimum(g, b) - .60) / .25, 0, 1); lip = np.stack([v, v * .115 + hot * .6, v * .145 + hot * .6], -1)
        ring = np.clip(f(cv2.dilate(O, np.ones((61, 61), np.uint8)), 5.) - f(O, 1.7), 0, 1)[..., None]; c = R.copy(); c[..., 1] = np.maximum(g, r * .66); c[..., 2] = np.maximum(b, r * .56); R = R * (1 - ring) + c * ring                    # no red on the skin round them
        im = im.copy(); im[y0:y1, x0:x1] = R * (1 - m[..., None]) + lip * m[..., None]; return np.clip(im, 0, 1)

    def corner(s, R, q, lips):
        """the crease at the ends of a shut mouth ran on over the cheek like a line of ink: past the red it goes back to skin"""
        h, w = R.shape[:2]; Y, X = np.mgrid[0:h, 0:w].astype(np.float32); W_ = np.ptp(q[:36, 0]) / 145; lum = R.mean(-1); m = np.zeros((h, w), np.float32)
        for i, d in ((q[:36, 0].argmin(), -1), (q[:36, 0].argmax(), 1)): x, y = q[i]; u = (X - x) * d / W_; m = np.maximum(m, np.exp(-((u - 8) / 13) ** 2 - ((Y - y + 4 * W_ * np.clip(u / 20, 0, 1)) / (11 * W_)) ** 2))
        m = np.clip(m * 1.25, 0, 1) * (1 - np.clip(lips * 1.6, 0, 1)); ok = ((lum > np.percentile(lum[m > .3], 55) if (m > .3).any() else lum > 0) & (lips < .05) & (R[..., 0] < R[..., 1] * 1.9)).astype(np.float32); skin = 0; k = 0
        for g, v in ((7, 1.), (22, .02)): k = k + v * cv2.GaussianBlur(ok, (0, 0), g); skin = skin + v * cv2.GaussianBlur(R.astype(np.float32) * ok[..., None], (0, 0), g)
        skin = skin / (k[..., None] + 1e-7); m = .94 * m[..., None]; return R * (1 - m) + skin * m

    def lash(s, im, A, k, sq):
        """the wink: the model pales the line of lashes, so it is inked again exactly where the lids meet (the points of land), with lashes that fan out towards the temple and turn up at the end"""
        c0, u, c1, l = s.pts[0], s.pts[1:12], s.pts[12], s.pts[13:24][::-1]; m = np.vstack([c0, u * .45 + l * .55, c1]); m = m[np.argsort(m[:, 0])]; t = np.linspace(-1, 1, len(m)); fx, fy = np.polyfit(t, m[:, 0], 3), np.polyfit(t, m[:, 1], 4); T = np.linspace(-1.16, .97, 90); q = np.c_[np.polyval(fx, T), np.polyval(fy, np.clip(T, -1, 1)) + np.minimum(0, T + 1) * -14.]
        f = float(sm(k, .5, .95)); S_ = 4; x0, y0 = np.floor(q.min(0)).astype(int) - [44, 34]; x1, y1 = np.ceil(q.max(0)).astype(int) + [30, 46]; w, h = x1 - x0, y1 - y0; c = np.zeros((h * S_, w * S_), np.float32); q = (q - [x0, y0]) * S_; rng = np.random.default_rng(5); n = len(q); o = lambda i: 1 - i / (n - 1)                              # o: 1 at the temple
        for i in range(n - 1): e = np.sin(np.pi * min(1, (i + 1) / 16) / 2) * (1 - .75 * i / n); cv2.line(c, tuple(q[i].astype(int)), tuple(q[i + 1].astype(int)), 1., max(2, int(S_ * (1.0 + 3.6 * e))), cv2.LINE_AA)
        for i in range(46):
            g = (i + .7 * rng.random()) / 46; j = int((1 - g) * (n - 8)); b = q[j]; cl_ = .10 * np.sin(i * 2.1); L_ = S_ * (6 + 21 * g ** 1.25) * (.78 + .36 * rng.random()) * f; an = np.radians(74 + 52 * g ** 1.2 + 9 * (rng.random() - .5)) + cl_; r0 = 1.25 * (.8 + .4 * rng.random()); p0 = b.copy()
            for v in np.linspace(0, 1, 22): d = an + .75 * v * (.35 + g) ; p1 = b + L_ * v * np.array([np.cos(an) * (1 - v * .15) - .22 * v * g, np.sin(an) * (1 - .46 * v * (.4 + g))]); cv2.line(c, tuple(p0.astype(int)), tuple(p1.astype(int)), .95, max(1, int(round(S_ * r0 * (1 - .88 * v)))), cv2.LINE_AA); p0 = p1
        c = cv2.resize(cv2.GaussianBlur(c, (0, 0), 2.2), (w, h), interpolation=cv2.INTER_AREA)[..., None] * f * .93; R = im[y0:y0 + h, x0:x0 + w]; im = im.copy(); im[y0:y0 + h, x0:x0 + w] = R * (1 - c) + np.array([.045, .03, .028]) * c; return im


def lab(out, rig, *P):
    L = Face(rig); P = [eval(x) for x in P]; n = min(4, len(P)); o = Image.new('RGB', (480 * n, 480 * -(-len(P) // n)))
    for i, m in enumerate(P): o.paste(Image.fromarray((L.frame(m) * 255).astype(np.uint8)).resize((480, 480), 3), (i % n * 480, i // n * 480))
    o.save(out, quality=93)


def gloss(im, p):
    """the volume of the lips, over the even red of paint: the upper lip faces the floor and is darker, both roll into the mouth, the lower one shines; the creases of the skin stay"""
    q = p[48:108]; x0, y0 = np.maximum(np.floor(q.min(0)).astype(int) - 30, 0); x1, y1 = np.ceil(q.max(0)).astype(int) + 30; R = im[y0:y1, x0:x1]; h, w = R.shape[:2]; z = 3; o, i = [((q[a:b] - [x0, y0] + .5) * z).astype(np.float32) for a, b in ((0, 36), (36, 60))]; O, I = np.zeros((h * z, w * z), np.uint8), np.zeros((h * z, w * z), np.uint8); cv2.fillPoly(O, [o.round().astype(np.int32)], 255); cv2.fillPoly(I, [i.round().astype(np.int32)], 255); cv2.polylines(I, [i.round().astype(np.int32)], True, 255, 2)
    dO, dI = cv2.distanceTransform(O, cv2.DIST_L2, 5), cv2.distanceTransform(255 - I, cv2.DIST_L2, 5); sm_ = lambda m, k=.8: cv2.GaussianBlur(cv2.resize(m.astype(np.float32), (w, h), interpolation=cv2.INTER_AREA), (0, 0), k); u = sm_(dO / (dO + dI + 1e-3), 1.6)
    c0, c1 = i[i[:, 0].argmin()], i[i[:, 0].argmax()]; X, Y = np.meshgrid((np.arange(w) + .5) * z, (np.arange(h) + .5) * z); k = (X - c0[0]) / (c1[0] - c0[0]); s_ = i[(i[:, 0]).argsort()]; mid = np.interp(X, s_[:, 0], np.convolve(np.pad(s_[:, 1], 6, 'edge'), np.ones(13) / 13, 'valid')); lo = np.clip((Y - mid) / 9 + .5, 0, 1)
    r, g, b = R[..., 0], R[..., 1], R[..., 2]; red = np.clip((r - np.maximum(g, b) * 1.6) / .16, 0, 1); m = red * sm_(O / 255., 1.2); L = cv2.GaussianBlur(r * m, (0, 0), 7) / (cv2.GaussianBlur(m, (0, 0), 7) + .02); d = np.clip(r / np.maximum(L, .1), .3, 1.8) ** 1.25; bell = lambda c, a: np.exp(-((u - c) / a) ** 2); side = np.clip(1 - np.abs(k - .5) * 1.25, 0, 1) ** .6
    P_ = (1 - lo) * (.27 + .19 * bell(.40, .32)) + lo * (.28 + .42 * bell(.50, .30)); P_ = P_ * (.58 + .42 * side) * (1 - .30 * np.clip((u - .8) / .2, 0, 1)); v = np.clip(P_ * d, 0, 1); hi = lo * bell(.46, .17) * (np.exp(-((k - .36) / .13) ** 2) + .55 * np.exp(-((k - .66) / .10) ** 2)) * np.clip((d - .80) / .30, 0, 1) * .54 + (1 - lo) * bell(.10, .10) * np.exp(-((k - .5) / .16) ** 2) * .07
    n_ = np.clip(sm_(cv2.erode(I, np.ones((5, 5), np.uint8)) / 255.) * 1.3, 0, 1) * np.clip((np.minimum(k, 1 - k) - .02) / .07, 0, 1); dark = np.clip((cv2.GaussianBlur(r, (0, 0), 4.) - .16) / .24, 0, 1); dark = dark * dark * (3 - 2 * dark); deep = np.clip(sm_(cv2.distanceTransform(I, cv2.DIST_L2, 5)) / 16, 0, 1); r = r * (1 - n_) + r * (.14 + .98 * dark) * (.80 + .20 * deep) * (1 - .18 * lo) * n_; R = R * (1 - n_[..., None]) + np.repeat(r[..., None], 3, 2) * n_[..., None];            # behind the teeth there is no light
    R = R * (1 - (n_ * red)[..., None]) + (r[..., None] * np.array([.80, .71, .66], np.float32)) * (n_ * red)[..., None]; R = R * (1 - n_[..., None]) + cv2.GaussianBlur(R, (0, 0), 1.6) * n_[..., None]; m = m * (1 - n_)                                                       # nothing red on the teeth
    c = np.stack([v + hi * .55, v * .115 + hi * .62, v * .165 + hi * .60], -1); im = im.copy(); im[y0:y1, x0:x1] = np.clip(R * (1 - m[..., None]) + c * m[..., None], 0, 1); return im


def tex(shot, rig, N, i=0, n=1, play=None, t0=0.):
    """the frames, 60 per second, as one grey atlas: light of the skin (1536²), matte and red (768²), relief nx ny z (384²). A frame that was
    not made is the two next to it, moved half way along the motion between them."""
    from mend import of; fix = of(shot, rig, play, t0) if play else None                                             # play: what perform.py worked out. With it her mouth is mended (mend.py); without it, as it was until THE FASTEST HAND
    cv2.setNumThreads(1); A = f18.S and np.array([[512 / RIG[rig][2], 0, -(RIG[rig][0] - RIG[rig][2] / 2) * 512 / RIG[rig][2]], [0, 512 / RIG[rig][2], -(RIG[rig][1] - RIG[rig][2] / 2) * 512 / RIG[rig][2]]], np.float32); warpA = lambda a: cv2.warpAffine(a, A, (512, 512), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
    d = cv2.GaussianBlur(np.load(f'{W}/depth.npy'), (0, 0), 5); face = d[420:700, 560:860]; z = np.clip((d - np.median(face)) * 260 / (np.percentile(d, 99.5) - np.percentile(d, 40)), -260, 260)
    gx, gy = cv2.Sobel(z, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(z, cv2.CV_32F, 0, 1, ksize=3) / 8; q = 1 / np.sqrt(gx ** 2 + gy ** 2 + 1); nm = warpA(np.dstack([-gx * q, gy * q, z / 260]).astype(np.float32)); g8 = lambda a: cv2.cvtColor(a, cv2.COLOR_RGB2GRAY); ref = g8(warpA(np.array(Image.open(f'{W}/src.png'))))
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); dis.setFinestScale(0); yy, xx = np.mgrid[0:512, 0:512].astype(np.float32); box = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1); memo = {}; Y = np.linspace(0, 1, 1024, dtype=np.float32)[:, None]; os.makedirs(f'{W}/tex/{shot}', exist_ok=True); has = lambda f: os.path.exists(f'{W}/raw/{shot}/{f:04d}.png')

    def big(f):
        if f in memo: return memo[f]
        a = np.array(Image.open(f'{W}/raw/{shot}/{f:04d}.png')); q = f'{W}/raw/{shot}/{f:04d}.npy'; a = ((fix(a.astype(np.float32) / 255, np.load(q), f) if fix else gloss(a.astype(np.float32) / 255, np.load(q))) * 255 + .5).astype(np.uint8) if os.path.exists(q) else a; s5 = cv2.resize(a, (512, 512), interpolation=cv2.INTER_AREA); u = a.astype(np.float32) / 255; r, g, b = u[..., 0], u[..., 1], u[..., 2]
        al = 1 - box(g - np.maximum(r, b), .05, .26); low = .70 if rig == 'W' else .86; al *= 1 - box(b - np.maximum(r, g), .05, .10) * box(Y, low, low + .03); al = np.clip((cv2.GaussianBlur(al, (0, 0), 1.4) - .25) / .65, 0, 1)
        m = box(r / (g + .02), 2.4, 3.6) * box(r, .10, .2) * box(Y, .5, .55); lum = .62 * r + .30 * g + .08 * b; lum = lum * (1 - m) + (r * .80 + .02) * m
        l = cv2.resize(lum, (1536, 1536), interpolation=cv2.INTER_CUBIC); l = np.clip(l + .7 * (l - cv2.GaussianBlur(l, (0, 0), 1.6)), 0, 1); F = dis.calc(g8(s5), ref, None); N_ = cv2.remap(nm, xx + F[..., 0], yy + F[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        for o in [o for o in memo if o < f - 3]: del memo[o]
        memo[f] = (l.astype(np.float32), cv2.resize(np.dstack([al, m]), (768, 768), interpolation=cv2.INTER_AREA), N_, g8(s5)); return memo[f]

    def warp(I, F, w): f = cv2.resize(F, (w, w)) * (w / 512); y, x = np.mgrid[0:w, 0:w].astype(np.float32); return cv2.remap(I, x + f[..., 0], y + f[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    for f in range(i * N // n, (i + 1) * N // n):
        p = f'{W}/tex/{shot}/{f:04d}.jpg'
        if os.path.exists(p): continue
        if has(f): l, am, nn = big(f)[:3]
        else:
            x = next(k for k in range(f, -1, -1) if has(k)); y = next(k for k in range(f, N) if has(k)); a, b = big(x), big(y); w = (f - x) / (y - x); F, G = dis.calc(a[3], b[3], None), dis.calc(b[3], a[3], None); l, am, nn = [warp(p_, -w * F, s_) * (1 - w) + warp(q_, -(1 - w) * G, s_) * w for p_, q_, s_ in zip(a[:3], b[:3], (1536, 768, 512))]
        o = np.zeros((1920, 2304), np.float32); o[:1536, :1536] = l; o[:768, 1536:] = am[..., 0]; o[768:1536, 1536:] = am[..., 1]
        for t in range(3): o[1536:, t * 384:(t + 1) * 384] = cv2.resize(nn[..., t], (384, 384), interpolation=cv2.INTER_AREA) * .5 + .5
        cv2.imwrite(p, (o * 255 + .5).clip(0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])


def poses(Q, D):
    """what the hat, the hair and the coat need from every frame: the rigid move of the head, the breath and the trunk (poses.json); and where the pupils are and how open the eyes (iris.json)"""
    import json; from perform import frame; J = f'{D}/poses.json'; out = json.load(open(J)) if os.path.exists(J) else {}; out = {'q': {k: v for k, v in out.get('q', {}).items() if k in Q}, 'rig': out.get('rig', {})}; K = f'{D}/iris.json'; ir = {}; g = np.exp(-.5 * (np.arange(-3, 4) / 1.1) ** 2); g /= g.sum(); soft = lambda v: np.convolve(np.pad(v, 3, 'edge'), g, 'valid')
    for r in sorted({q[0] for q in Q.values()}):
        L = Face(r); out['rig'][r] = dict(p=L.p, y=L.y, r=L.r, s=float(L.sc[0, 0]), t=L.t[0].tolist())
        for k, (rig, t0, o) in Q.items():
            if rig != r: continue
            F = []
            for f in range(len(o['dp'])): m = {a: b for a, b in frame(o, f).items() if a not in ('kl', 'kr', 'sq', 'ax', 'ay', 'arch')}; c = L.kp(m); u = (L.st.run(None, {'source': c, 'target': L.src})[0].reshape(1, 21, 3) - c)[0].mean(0); F.append([round(float(v), 5) for v in (m['dp'], m['dy'], m['dr'], u[0], u[1], o['br'][f], o['by'][f], o['bz'][f], o['bx'][f])])
            out['q'][k] = dict(rig=r, t0=t0, f=F); q = [f'{W}/raw/{k}/{f:04d}.npy' for f in range(len(F))]; R = .03672 * 560 / RIG[r][2]
            have = [i for i, p in enumerate(q) if os.path.exists(p)]
            if not have: print(k, 'no faces yet: no iris'); continue
            A = np.stack([np.load(q[i]) for i in have]); A = np.stack([np.interp(np.arange(len(q)), have, v) for v in A.reshape(len(have), -1).T], 1).reshape(len(q), *A.shape[1:])                    # a frame that was not made lies between its neighbours
            for e, (a, i) in {'': (0, 197), 'b': (24, 198)}.items():
                wd = np.linalg.norm(A[:, a] - A[:, a + 12], axis=1); op = np.linalg.norm(A[:, a + 6] - A[:, a + 18], axis=1) / wd; x, y = soft(A[:, i, 0]) / 1024, 1 - soft(A[:, i, 1]) / 1024; v = np.clip((op - .13) / .12, 0, 1); ir[k + e] = [[round(float(p), 5) for p in (x_, y_, R, v_, 0, 0)] for x_, y_, v_ in zip(x, y, v)]
    json.dump(out, open(J, 'w'), separators=(',', ':')); json.dump(ir, open(K, 'w'), separators=(',', ':')); import globe; globe.main([])          # the points of the face are only a first guess of the iris: globe.py finds it


if __name__ == '__main__': lab(*sys.argv[2:]) if sys.argv[1] == 'lab' else __import__('acting').main(sys.argv[1:])

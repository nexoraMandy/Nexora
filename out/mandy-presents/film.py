"""Puts her together, picture by picture, on nothing (RGBA): the living face on the official photo, the breath, the shoulders that turn late, the hair and the cords that come later, a hand that moves at the wrist. The studio, the cards and the light are stage.js.
    PIC=b12 python3 film.py one t t …            → $NXV_OUT/f/0000.png of those seconds       (first alone: it keeps what is worked out once)
    PIC=b12 python3 film.py part i n [step]      all the shots of this photo, one part in n
    PIC=b12 python3 film.py track                → track.<pic>.json: where the palm and the face are on the screen, for stage.js"""
import json, os, sys, numpy as np, cv2
W = os.environ['NXV_WORK']; OUT = os.environ['NXV_OUT']; PIC = os.environ['PIC']; cv2.setNumThreads(1); f32 = np.float32; sys.path.insert(0, os.environ.get('ACT', os.path.dirname(os.path.abspath(__file__)))); import act      # ACT = the folder of another film with these photos (../mandy-room)
FPS = 60; OW, OH = 1080, getattr(act, 'OH', 1350); OY = -20; CH = 3760
OX, CW = dict(b07=(-600, 2560), b12=(-1250, 3200), b05=(-600, 2560), b04=(-600, 2560))[PIC]; CX = 723 - OX; RG = (705, 600, 1060); PX, PY, PS = RG[0] - RG[2] // 2 - OX, RG[1] - RG[2] // 2 - OY, RG[2]
BG = np.array([.78, .80, .83], f32)
CORDS = dict(b07=((1187, 1232, 1822), (1450, 1455, 1802)), b12=((1826, 1842, 1750), (2088, 2036, 1750)), b05=((1216, 1262, 1690), (1466, 1486, 1680)), b04=((1203, 1238, 1585), (1438, 1432, 1575)))[PIC]      # the two cords: where they leave the hood, where they end
ARM = dict(b12=dict(wrist=(772, 1300), elbow=(960, 1980), hand=(0, 1030, 830, 1360), free=(1000, 1330), palm=(420, 1095)), b05=dict(wrist=(700, 1225), elbow=(480, 1980), hand=(540, 560, 1022, 1262), free=(860, 1040), palm=(735, 590))).get(PIC)
def sm(x, a, b): k = np.clip((x - a) / (b - a), 0, 1); return k * k * (3 - 2 * k)
def ss(x, a, b): k = np.clip((x - a) / (b - a), 0, 1); return k * k * k * (k * (6 * k - 15) + 10)
b = lambda a, s: cv2.GaussianBlur(a, (0, 0), s)


def spring(x, f, z):
    w = 2 * np.pi * f; p, v = x[0], 0.; o = []
    for u in np.repeat(x, 4): v += (w * w * (u - p) - 2 * z * w * v) / 240; p += v / 240; o.append(p)
    return np.array(o[3::4])


# ---- the camera: (second, width of the picture in px of the photo, where her face is on the screen); cuts between shots, soft inside them
CAM = dict(a=[(0., 2460, 540, 500), (2.2, 2080, 540, 520)], b=[(2.2, 2760, 772, 372), (4.6, 2700, 780, 360), (5.7, 2580, 806, 330), (9.9, 2470, 808, 328)],
           c=[(9.9, 1560, 548, 520), (11.549, 1440, 552, 530), (11.55, 2560, 806, 330), (18.7, 2400, 812, 326)], d=[(18.7, 1960, 604, 420), (21.45, 1800, 606, 428)],
           e=[(21.45, 1560, 540, 520), (24.3, 1430, 540, 528), (25.6, 2180, 540, 455), (27.5, 2120, 540, 452)])


LEAN = getattr(act, 'LEAN', 0); CAM = getattr(act, 'CAM', CAM); EASE = getattr(act, 'EASE', None)


def cam(k, t):
    K = CAM[k]; i = max(j for j in range(len(K)) if K[j][0] <= t + 1e-6); p, q = K[i], K[min(i + 1, len(K) - 1)]
    u = 0. if q is p else np.clip((t - p[0]) / (q[0] - p[0]), 0, 1); u = (ss(u, 0, 1) if EASE(k, i) else u) if EASE else u if (k in 'acd' or (k == 'b' and i in (0, 2)) or (k == 'e' and i in (0, 2))) else ss(u, 0, 1); w, x, y = [p[j] + (q[j] - p[j]) * u for j in (1, 2, 3)]; s = w / OW; return 703 - OX - x * s, 480 - OY - y * s, s


# ---- what the hands do: (second, degrees) at the wrist and at the elbow; + opens the hand upwards
HAND = dict(b=[(2.2, 3), (2.60, 3), (2.80, -4), (3.30, 2.5), (4.4, 1), (5.12, -7), (5.50, 9), (6.1, 1), (7.02, -1), (7.30, 4), (7.9, 0), (8.65, -1), (8.95, 4), (9.9, 0)], c=[(9.9, 0), (11.3, -5), (11.66, 7), (12.4, 0), (14.7, -1), (15.0, 3), (15.4, -4), (15.95, 7), (16.7, 0), (17.55, -3), (17.8, 4), (18.7, 0)],
            d=[(18.7, 0), (19.40, 1), (19.62, -7), (19.80, 2), (19.97, -6), (20.25, 0), (20.42, -5), (20.8, 0), (21.45, 0)])
FORE = dict(b=[(2.2, .4), (2.8, -1.2), (3.4, .5), (5.12, -1.8), (5.55, 2.2), (6.4, 0), (9.9, 0)], c=[(9.9, 0), (11.3, -1.4), (11.7, 1.8), (12.6, 0), (15.4, -1.2), (16., 1.8), (17., 0), (18.7, 0)], d=[(18.7, 0), (19.62, -1.1), (19.80, .2), (19.97, -1.0), (20.3, 0), (20.42, -.8), (20.8, 0), (21.45, 0)])
HAND, FORE = getattr(act, 'HAND', HAND), getattr(act, 'FORE', FORE)
def curve(t, K):
    o = np.full_like(t, K[0][1])
    for p, q in zip(K, K[1:]): o = np.where(t >= p[0], p[1] + (q[1] - p[1]) * sm(t, p[0], q[0]), o)
    return o


class Shot:
    def __init__(s, k):
        S = s.S = act.play(k); s.k = k; s.n = act.count(k) + 1; T = s.T = act.SHOTS[k]['a'] + np.arange(len(S['dp'])) / FPS
        yaw = S['dy'] + .6 * S['dr']; s.late = spring(yaw, 2.1, .30) - yaw; s.by = 1.25 * S['by']; s.bz = .55 * S['bz'] + .35 * np.sin(2 * np.pi * T / 6.5 + .4); tor = -s.by * 9 - s.bz * 26; s.cord = spring(tor, 1.15, .16) - tor
        yw = .20 * S['dy'] + .32 * S['dr']; s.sway = spring(yw, 1.05, .62) + .20 * np.sin(2 * np.pi * T / 5.3 + act.SHOTS[k].get('seed', 1)); s.fwd = spring(.0022 * S['dp'], 1.6, .55) + .0016 * S['br']
        z = np.zeros(len(T)); s.hand = spring(curve(T, HAND[k]) + .30 * S['dp'] + .8 * np.sin(2 * np.pi * T / 3.7), 3.2, .55) if k in HAND else z; s.fore = spring(curve(T, FORE[k]) + .10 * S['dp'] + .25 * np.sin(2 * np.pi * T / 4.9 + 1), 2.2, .6) if k in FORE else z


def skin(o, w=1.):
    """the blue of the cloth had crept onto her neck: skin is never more blue than green"""
    r, g, b_ = o[..., 0], o[..., 1], o[..., 2]; k = np.clip((r - b_) / .05, 0, 1) * np.clip((r - .10) / .10, 0, 1) * w; o = o.copy(); o[..., 2] = b_ * (1 - k) + np.minimum(b_, g * .94) * k; o[..., 0] = r * (1 - k) + np.minimum(r, g * 1.52 + .02) * k; return o


def fill(c, m, S=(2, 5, 12, 30, 80)):
    """c, known where m, carried outside of it"""
    o, have = c * m[..., None], m.copy()
    for s in S: d = b(m, s); w = (1 - have) * np.clip(d * 20, 0, 1); o += b(c * m[..., None], s) / (d[..., None] + 1e-6) * w[..., None]; have += w
    return o


# ---- the silver stripe (the owner, 29/12/2026: "tava com a iluminacao bugada"): in the pictures it is a foil full of clouds, and any light on it burns. With SATIN = 1 in act.py it is woven again, once, on the photo: a grey-blue satin,
# one wide soft shine, darker where the body turns away, no clouds. box: where it is; cords: the two cords in front of it (x, y at the top; x, y where the cloth ends; y of the metal tip); side: the piece of it on the sleeve
SATIN = getattr(act, 'SATIN', 0); BAND = dict(b07=dict(box=(780, 1420, 1880, 1990), mid=1345, half=505, cords=((1213, 1440, 1225.5, 1716, 1777), (1433, 1440, 1441, 1704, 1757)), side=849), b04=dict(box=(890, 1305, 1745, 1650), mid=1316, half=415, cords=((1221, 1325, 1235, 1522, 1590), (1428, 1325, 1431, 1522, 1590)), side=0, dark=1),
    b12=dict(box=(1385, 1400, 2490, 2020), mid=1940, half=512, cords=((1841, 1415, 1833, 1697, 1754), (2057, 1415, 2043, 1708, 1759)), side=1440), b05=dict(box=(800, 1290, 1885, 1910), mid=1340, half=508, cords=((1251, 1375, 1266, 1642, 1698), (1472, 1375, 1487, 1634, 1686)), side=0, close=51)).get(PIC)


def satin(rgb, foil):
    x0, y0, x1, y1 = BAND['box']; r = (slice(y0, y1), slice(x0, x1)); c = rgb[r].copy(); Y, X = np.mgrid[y0:y1, x0:x1].astype(f32); blue = c[..., 2] - np.maximum(c[..., 0], c[..., 1]); warm = c[..., 0] - c[..., 2]; g8_ = c.min(-1)
    m = foil[r] > .5
    if BAND.get('dark'): m |= (blue < .10) & (np.abs(X - BAND['mid']) < BAND['half'] - 2) & (g8_ > .03)                                                    # in this picture its corners are in the dark
    m &= (warm < .07) & (X >= BAND['side']); K_ = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n)); m = cv2.morphologyEx(cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, K_(31)), cv2.MORPH_CLOSE, K_(BAND.get('close', 19))); nl, lb, sz, _ = cv2.connectedComponentsWithStats(m); m = (lb == 1 + sz[1:, 4].argmax()).astype(np.uint8); m[cv2.dilate((warm > .09).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0] = 0
    m = (b(m.astype(f32), 5.) > .5).astype(np.uint8); d = cv2.distanceTransform(m, cv2.DIST_L2, 5); al = np.clip(b(m.astype(f32), 1.3) * 1.0, 0, 1); rest = ((foil[r] > .1) | ((blue < .07) & (g8_ > .14))) & (warm < .07) & (cv2.dilate(m, K_(71)) > 0) & (X >= BAND['side']); near = np.maximum(cv2.dilate(m, K_(15)), cv2.dilate(rest.astype(np.uint8), K_(11))).astype(f32); near[cv2.dilate((warm > .06).astype(np.uint8), K_(5)) > 0] = 0                                                                                          # one clean line all round
    # the cords, found row by row by the dark line on their left
    g = np.zeros_like(X); sh = np.zeros_like(X); lum_ = b(c.mean(-1), .8)
    for ax, ay, bx, by, ty in BAND['cords']:
        c0 = lambda y: ax + (bx - ax) * (y - ay) / (by - ay); R_ = np.arange(max(y0, int(ay)), int(by) - 6); L_ = []
        for y in R_: q = lum_[y - y0]; i0 = int(c0(y)) - 20 - x0; L_.append(i0 + int(np.argmax(np.diff(q[i0:i0 + 17]))) + 1 + x0)
        k = np.polyfit(R_, L_, 2); left = np.polyval(k, Y); left = np.where(np.abs(left + 11.5 - c0(Y)) < 9, left, c0(Y) - 11.5); mid_ = left + 11.5; w = np.where(Y > by, 8., 12.); on = 1 - sm(Y, ty - 3, ty + 1); g = np.maximum(g, (1 - sm(np.abs(X - mid_), w - 1, w + 1.2)) * on); sh = np.maximum(sh, np.exp(-((X - mid_ + 17) / 13) ** 2) * (1 - sm(Y, ty - 10, ty + 34)))
    # the cloth goes on under the edge: the white line of the enlarged picture goes away
    known = ((near < .5) & (blue > .10)).astype(f32); cloth = fill(c, known, (2, 5, 12, 25)); o_ = c * (1 - near[..., None]) + np.where(near[..., None] > 0, cloth, 0) * near[..., None]
    u = (X - BAND['mid']) / BAND['half']; v = np.clip((Y - y0) / 470, 0, 1); L = .30 + .34 * np.exp(-((u + .26 + .06 * v) / .42) ** 2) + .09 * np.exp(-((u - .54 - .05 * v) / .19) ** 2) + .012 * np.sin(7.3 * u + 1.1 * v) - .06 * v; L *= 1 - .52 * sm(np.abs(u), .68, 1.04)                      # the shine, and the body turning away
    n = np.random.default_rng(4).standard_normal(u.shape).astype(f32); L = L * (1 + .035 * cv2.GaussianBlur(n, (0, 0), sigmaX=7., sigmaY=.8) * 4.) * (1 - .30 * np.exp(-(d / 4.) ** 2) - .10 * np.exp(-(d / 26) ** 2))                                                                             # the weave; the seams
    e = sm(np.abs(u), .35, 1.05)[..., None]; q = L[..., None] * (f32([.94, .97, 1.08]) * (1 - e) + f32([.64, .72, 1.30]) * e) * (1 - .40 * sh[..., None])                                                                                                      # its edges take the blue of the hoodie
    o_ = o_ * (1 - al[..., None]) + q * al[..., None]; o_ = o_ * (1 - g[..., None]) + c * g[..., None]; past = (X < BAND['side'] - 1) & (foil[r] > .02); o_ = np.where(b(past.astype(f32), 6)[..., None] > .05, o_ * (1 - .72 * np.clip(b(past.astype(f32), 5)[..., None] * 1.4, 0, 1)), o_)
    o = rgb.copy(); o[r] = o_; f = np.zeros_like(foil); f[r] = al * (1 - g); return o, f


def canvas():
    p = W + f'/canvas{3 if SATIN and BAND else 2}.{PIC}.npz'
    if not os.path.exists(p):
        Z = np.load(W + '/body.npz'); M = np.load(W + '/M.npy').copy(); M[:, 2] -= [OX, OY]; rgb = cv2.warpAffine(Z['rgb'], M, (CW, CH), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(f32) / 255; a = cv2.warpAffine(Z['a'], M, (CW, CH), flags=cv2.INTER_LINEAR).astype(f32) / 255
        r = np.random.default_rng(3); n = r.standard_normal((CH, CW)).astype(f32); g = b(n, 1.5) * 5.2 + cv2.GaussianBlur(n, (0, 0), sigmaX=5., sigmaY=1.1) * 7.; n2 = r.standard_normal((CH // 3, CW // 3)).astype(f32); g += .35 * cv2.resize(b(n2, 2.) * 6, (CW, CH), interpolation=cv2.INTER_CUBIC)
        mx, mn = rgb.max(-1), rgb.min(-1); blue = np.clip((rgb[..., 2] - np.maximum(rgb[..., 0], rgb[..., 1]) - .12) / .15, 0, 1); blue = b(cv2.erode(blue, np.ones((5, 5))), 2); rgb = rgb * (1 + .055 * g * blue)[..., None]                                   # the wool of the inside of a sweatshirt: the enlarged picture had lost it
        foil = np.clip((.40 - (mx - mn) / (mx + .02)) / .12, 0, 1) * np.clip((mx - .25) / .15, 0, 1); foil[:1330] = 0; foil[2010:] = 0; foil = b(cv2.morphologyEx(foil, cv2.MORPH_OPEN, np.ones((9, 9))), 2.5)
        if SATIN and BAND: rgb, foil = satin(rgb, foil)
        o = dict(rgb=(rgb.clip(0, 1) * 255 + .5).astype(np.uint8), a=(a * 255 + .5).astype(np.uint8), foil=(foil * 255).astype(np.uint8))
        if ARM:                                                                   # the hand is a piece of its own, under the cuff, so that it can turn at the wrist
            x0, y0, x1, y1 = ARM['hand']; q = 90; X0, Y0, X1, Y1 = max(0, x0 - q), y0 - q, x1 + q, y1 + q; c, al = rgb[Y0:Y1, X0:X1], a[Y0:Y1, X0:X1]; c = skin(c); m = np.clip((c[..., 0] - c[..., 2] * 1.02) / .06, 0, 1) * np.clip((c[..., 0] - .22) / .10, 0, 1); box = np.zeros(m.shape, f32); box[max(0, y0 - Y0):y1 - Y0, max(0, x0 - X0):x1 - X0] = 1
            m = (m * box > .5).astype(np.uint8); nl, lb, st, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))); m = (lb == 1 + st[1:, 4].argmax()).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8)); core = cv2.erode(m, np.ones((9, 9), np.uint8)).astype(f32)
            blu = np.clip((c[..., 2] - np.maximum(c[..., 0], c[..., 1]) - .08) / .10, 0, 1); near = cv2.dilate(m, np.ones((21, 21), np.uint8)).astype(f32); dk = (c.max(-1) < .30) * (cv2.dilate(m, np.ones((5, 5), np.uint8)) == 0) * (np.hypot(*(np.mgrid[0:m.shape[0], 0:m.shape[1]] - np.array([ARM['wrist'][1] - Y0, ARM['wrist'][0] - X0])[:, None, None])) < 170); cloth = b(cv2.dilate((np.maximum(blu, dk) * (al > .5) > .5).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(f32), 1.2); air = near * (1 - np.clip(cloth, 0, 1)); hc = fill(c, core); k = np.clip(b(core, 1.5) * 1.15, 0, 1)[..., None]; hc = c * k + hc * (1 - k)
            wx, wy = ARM['wrist'][0] - X0, ARM['wrist'][1] - Y0; Y, X = np.mgrid[0:m.shape[0], 0:m.shape[1]].astype(f32); tuck = np.clip((86 - np.hypot(X - wx, Y - wy)) / 10, 0, 1); ha = np.maximum(al * air, tuck * np.clip(cloth, 0, 1))                               # under the cuff the wrist goes on
            o |= dict(hand=(hc.clip(0, 1) * 255 + .5).astype(np.uint8), ha=(ha.clip(0, 1) * 255 + .5).astype(np.uint8), at=np.array([X0, Y0])); a2 = a.copy(); a2[Y0:Y1, X0:X1] = al * (1 - air); o['a'] = (a2 * 255 + .5).astype(np.uint8); cc = fill(rgb[Y0:Y1, X0:X1], (((blu > .6) | (dk > 0)) & (al > .9)).astype(f32)); r2 = rgb.copy(); r2[Y0:Y1, X0:X1] = np.where((air > .01)[..., None], cc, rgb[Y0:Y1, X0:X1]); o['rgb'] = (r2.clip(0, 1) * 255 + .5).astype(np.uint8)
        np.savez(p, **o)
    return {k: v.astype(f32) / 255 if v.dtype == np.uint8 else v for k, v in np.load(p).items()}


# ---- the third round (the owner, 29/12/2026: "aprimore a boca dela e todo o resto"), with V3 = 1 in act.py: the shadow of her chin and hair on her neck, no light line where skin meets cloth, folds in the hoodie, a shorter neck, a few hairs out of place
V3 = getattr(act, 'V3', 0); NECK = 30 * V3
JAG = dict(b07=((1108, 1040), (17, 8), 30)).get(PIC)                                     # a scrap of skin over the collar, in the photo: it goes into the shade


def seamless(c, a):
    """where skin meets cloth the enlarged picture had a light line, like paper that was cut: there the darkest neighbour is taken, and the collar throws a soft shadow on her"""
    r, g, b_ = c[..., 0], c[..., 1], c[..., 2]; sk = np.clip((r - b_ - .02) / .06, 0, 1) * np.clip((r - .16) / .08, 0, 1); cl = np.clip((b_ - np.maximum(r, g) - .03) / .06, 0, 1); cl = np.maximum(cl, np.clip((.10 - c.max(-1)) / .05, 0, 1)); K_ = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n)); cl = cl * cv2.erode((a > .6).astype(f32), K_(7))
    sk = cv2.morphologyEx(sk.astype(f32), cv2.MORPH_OPEN, K_(9)); cl = cv2.morphologyEx(cl.astype(f32), cv2.MORPH_OPEN, K_(9)); e = b(cv2.dilate(sk, K_(13)) * cv2.dilate(cl, K_(13)), 1.6); e = np.clip(e * 1.5, 0, 1)[..., None]; o = c * (1 - e) + b(cv2.erode(c, K_(7)), 1.) * e
    n = b(sk, 9.)[..., None]; near = np.clip(b(cv2.dilate(cl, K_(27)), 2.) - b(cl, 1.) * 1.2, 0, 1)[..., None] * np.clip(n * 12 - .5, 0, 1); o = o * (1 - near) + np.minimum(o, b(c * sk[..., None], 9.) / (n + 1e-3) * 1.03) * near                       # and nothing there is paler than her skin
    d = cv2.distanceTransform((cl < .5).astype(np.uint8), cv2.DIST_L2, 5); return o * (1 - (sk * (.34 * np.exp(-d / 16) + .16 * np.exp(-d / 55)))[..., None] * f32([.80, 1., 1.05]))


def shade(c_, L):
    if not (V3 and JAG): return
    (x, y), (u, v), an = JAG; q = 60; r = slice((y - q) // L, (y + q) // L), slice((x - q) // L, (x + q) // L); Y, X = np.mgrid[r].astype(f32) * L; ca, sa = np.cos(np.radians(an)), np.sin(np.radians(an)); dx, dy = X - x, Y - y; g = np.exp(-(((dx * ca + dy * sa) / u) ** 2 + ((-dx * sa + dy * ca) / v) ** 2)); c_[r] *= 1 - .78 * g[..., None] * f32([1., 1., .82])


def folds(rgb, a):
    """cloth is never one blue: what light and shade the picture has in it is made deeper, and where the light falls it goes towards a paler blue"""
    L = rgb.mean(-1); m = b(np.clip((rgb[..., 2] - np.maximum(rgb[..., 0], rgb[..., 1]) - .10) / .12, 0, 1), 3.); w = lambda s: cv2.resize(b(cv2.resize(L, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA), s / 4), (L.shape[1], L.shape[0]), interpolation=cv2.INTER_LINEAR); k = np.clip(w(10.) / (w(120.) + .01), .3, 2.); n = np.random.default_rng(9).standard_normal((CH // 40, CW // 40)).astype(f32)
    n = cv2.resize(b(n, 2.2) * 4.4, (CW, CH), interpolation=cv2.INTER_CUBIC); q = np.clip(k ** .75 * (1 + .13 * n), .25, 1.55); o = rgb * q[..., None]; hi = np.clip(q - .85, 0, .7)[..., None]; g = o.max(-1, keepdims=True); o = o * .90 + g * f32([.16, .26, .84]) * .10 + hi * g * f32([.16, .24, .10]); return rgb * (1 - m[..., None]) + o * m[..., None]


def stray(a):
    """hairs that left the others: drawn once on the photo, they go where the head goes"""
    m = (a > .5).astype(np.uint8); m[int(PS * .69):] = 0; c, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(c, key=len)[:, 0].astype(float); c = c[(c[:, 1] < PS * .66) & (c[:, 1] > 8)]; r = np.random.default_rng(12); o = np.zeros((PS * 2, PS * 2), np.uint8); mid = PS * .5
    for i in range(74):
        p = c[r.integers(len(c))].copy(); s_ = np.sign(p[0] - mid) or 1; h = p[1] / PS; p[0] -= s_ * r.uniform(2, 14); p[1] += r.uniform(0, 8) * (h < .2); up_ = h < .16; an = np.radians(r.uniform(-24, 24) + (90 - s_ * (58 if up_ else 4))); n = int(r.uniform(16, 44) * (1. if h > .3 else .75)); bend = np.radians(s_ * r.uniform(.6, 2.2) if up_ else s_ * r.uniform(-.9, 1.1)); P = [p.copy()]
        for j in range(n): p += 3 * np.array([np.cos(an), np.sin(an)]); an += bend; P.append(p.copy())
        P = np.array(P); q = np.round(P * 2 * 8).astype(np.int32); cv2.polylines(o, [q], False, int(r.uniform(110, 230)), 1 if r.random() < .75 else 2, cv2.LINE_AA, 3)
    o = cv2.resize(b(o.astype(f32) / 255, .7), (PS, PS), interpolation=cv2.INTER_AREA); return o * (1 - np.clip(b(a, 1.) * 1.3, 0, 1))


def under(o, a, pts, fm):
    """what the lamp over her does not reach: her neck, under the chin and the hair. The shadow goes with the head"""
    S = 256; k = S / PS; g = lambda q: cv2.resize(q, (S, S), interpolation=cv2.INTER_AREA); hull = np.zeros((S, S), f32); cv2.fillPoly(hull, [np.round(cv2.convexHull(pts[:203].astype(f32)) * k).astype(np.int32)], 1.); jaw = pts[108:145]; low = jaw[jaw[:, 1].argmax()]; O = g(o); hair = np.clip((.24 - b(O.mean(-1), 1.)) / .06, 0, 1) * (O[..., 2] - O[..., :2].max(-1) < .07) * (np.mgrid[0:S, 0:S][0] < (low[1] - 36) * k) * (g(a) > .5); occ = np.maximum(hull, hair).astype(f32)
    M = lambda dx, dy: f32([[1, 0, dx], [0, 1, dy]]); sh = .62 * b(cv2.warpAffine(occ, M(1.5, 7), (S, S)), 3.0) + .55 * b(cv2.warpAffine(occ, M(3, 19), (S, S)), 8.); sh = np.clip(sh, 0, 1) * (1 - np.clip(b(cv2.erode(occ, np.ones((3, 3))), 1.1), 0, 1)); sh = cv2.resize(sh, (PS, PS), interpolation=cv2.INTER_CUBIC).clip(0, 1); r = o[..., 0] - o[..., 2]; sk = b(np.clip((r - .0) / .05, 0, 1), 2.) * sm(yy, low[1] - 90, low[1] - 40)
    return o * (1 - .58 * (sh * sk)[..., None] * f32([.84, 1., 1.03]))


def comb(c, a):
    """single hairs, drawn along the way the hair falls"""
    p = W + '/comb.npy'
    if os.path.exists(p): return np.load(p)
    g = c.mean(-1); hair = np.clip((.30 - b(g, 2)) / .08, 0, 1) * (c[..., 2] - c[..., :2].max(-1) < .08) * np.clip(a * 2 - 1, 0, 1); hair[760:] = 0; Y, X = np.mgrid[0:c.shape[0], 0:c.shape[1]].astype(f32); u = (X - 530) / 390; vx, vy = np.tanh(1.5 * u) * (1.5 * np.exp(-np.maximum(Y - 30, 0) / 150) + .22 * np.clip(1. - (Y - 60) / 520, -.7, 1)), np.ones_like(X)
    n = np.hypot(vx, vy); dx, dy = (vx / n).astype(f32), (vy / n).astype(f32); r = b(np.random.default_rng(8).standard_normal(g.shape).astype(f32), .75); o = r.copy()
    for d in (1, -1):
        px, py = X.copy(), Y.copy()
        for i in range(60): ax = cv2.remap(dx, px, py, 1, borderMode=1); ay = cv2.remap(dy, px, py, 1, borderMode=1); px += d * 1.6 * ax; py += d * 1.6 * ay; o += cv2.remap(r, px, py, 1, borderMode=1)
    o = o - b(o, 5); o /= o.std(); o = np.clip(o, -2.5, 2.5) * hair; np.save(p, o.astype(f32)); return o


def patch(k, f, late):
    """the head of this picture → colour, matte (PS × PS)"""
    R = rd(f'{k}/{f:04d}'); pts = np.load(f'{W}/raw/{k}/{f:04d}.npy') * PS / 1024; F = dis.calc(g8(R), G0, None); R5 = cv2.resize(R, (512, 512), interpolation=cv2.INTER_AREA); hm = (np.clip((.26 - R5.mean(-1)) / .06, 0, 1) * (R5[..., 2] - R5[..., :2].max(-1) < .07) * (np.mgrid[0:512, 0:512][0] < 400)).astype(f32); Fh = b(F * hm[..., None], 15) / (b(hm, 15)[..., None] + 1e-4); kh = np.clip(b(cv2.erode(hm, np.ones((3, 3))), 2.5) * 1.6, 0, 1)[..., None]
    F = up(b(F, 2.2) * (1 - kh) + Fh * kh) * (PS / 512) * (1 - FIX[..., None]); mx, my = xx + F[..., 0], yy + F[..., 1]; w = lambda a: cv2.remap(a, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); Rp = up(R); Ht, At, Rw = w(C0), np.clip(w(A0), 0, 1), w(R0p); conf = np.exp(-(np.abs(b(Rp, 4) - b(Rw, 4)).mean(-1) / .045) ** 2)
    fm = np.zeros((PS, PS), f32); cv2.fillPoly(fm, [cv2.convexHull(pts[:203].astype(f32)).astype(np.int32)], 1.); fm = b(cv2.dilate(fm, np.ones((25, 25))), 9); q = (conf * (1 - np.clip(fm, 0, 1)))[..., None]; o = Rp * (1 - q) + (b(Rp, 2.6) + (Ht - b(Ht, 2.6))) * q; cl = np.clip((b(Ht, 1.5)[..., 2] - b(Ht, 1.5)[..., :2].max(-1) - .06) / .10, 0, 1) * sm(yy, 660, 740) * conf; o = o * (1 - cl[..., None]) + Ht * cl[..., None]
    d = np.abs(b(Rp, .8) - BG).max(-1); key = np.clip((d - .17) / .24, 0, 1); up_ = 1 - sm(yy, 690, 760); near = np.clip(cv2.dilate(At, np.ones((25, 25))) * 1.5 - .2, 0, 1); low_ = np.maximum(At * np.clip((d - .13) / .20, 0, 1), cv2.erode(At, np.ones((33, 33)))); a = low_ * (1 - up_) + np.maximum(key * near, np.clip(cv2.erode(At, np.ones((21, 21))) * 1.2, 0, 1)) * up_
    o = np.clip((o - (1 - a[..., None]) * BG) / np.maximum(a[..., None], .25), 0, 1); o = skin(o, sm(yy, 640, 760)); core = (cv2.erode(a, np.ones((9, 9))) > .97).astype(f32); near_ = b(o * core[..., None], 5) / (b(core, 5)[..., None] + 1e-4); rim = (np.clip((b(core, 5) - .002) / .02, 0, 1) * (1 - b(core, 1.)))[..., None]; o = o * (1 - rim) + np.minimum(o, near_ * 1.06 + .01) * rim
    o = o * (1 - FIX[..., None]) + Ht * FIX[..., None]; a = a * (1 - FIX) + At * FIX; q = np.clip(a * 1.15 - .08, 0, 1)
    dark = np.clip((.30 - b(o.mean(-1), 3)) / .10, 0, 1) * (o[..., 2] - o[..., :2].max(-1) < .12) * sm(a, .3, .8); lo = sm(yy, 360, 760) * (1 - sm(yy, 800, 860)); m = np.maximum(b(dark.astype(f32), 16), b((1 - np.clip(cv2.dilate(a, np.ones((41, 41))), 0, 1)).astype(f32), 18)) * (1 - .75 * np.clip(b(fm, 14), 0, 1)); m = np.clip(m * 1.2, 0, 1) * lo * (1 - np.clip(fm * 1.4, 0, 1))
    if V3: o = under(o, a, pts, fm); jy = float(pts[108:145, 1].max()); r = slice(int(jy) - 90, PS); g = sm(yy[r], jy - 40, jy + 25)[..., None]; o[r] = o[r] * (1 - g) + seamless(o[r], a[r]) * g; h = w(STRAY) * (1 - a * .9); q = np.maximum(q, h); o = o * (1 - np.clip(h * 1.6, 0, 1)[..., None]) + f32([.055, .055, .075]) * np.clip(h * 1.6, 0, 1)[..., None]
    sx = (xx - 1.9 * late * m).astype(f32); return cv2.remap(o, sx, yy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), np.clip(cv2.remap(q, sx, yy, cv2.INTER_LINEAR), 0, 1)


def body(s, f, X, Y):
    """from a point of the picture to the point of the photo it comes from: the breath, the turn of the shoulders, the forearm"""
    br = float(s.S['br'][f]); ro = 1 - sm(Y, 1080, 2850); neck = (1 - sm(Y, 880, 1240)) * (1 - sm(np.abs(X - CX), 520, 800)); u = np.clip((X - CX) / 1050, -1, 1); Zd = 430 * np.sqrt(1 - u * u); Zd = Zd * (1 - neck) + 400 * neck; by, bz = np.radians(s.by[f]), np.radians(s.bz[f])
    U = X + by * Zd * ro * 1.2 + bz * np.maximum(0, 3000 - Y) * .62 - np.clip(X - CX, -760, 760) * .011 * br * np.exp(-((Y - 1560) / 430) ** 2); V = Y + 10 * br * (1 - sm(Y, 1150, 2500)) + bz * (X - CX) * .45 * ro
    V = V + NECK * sm(Y, 912, 1140)                                                      # the shoulders come up: a shorter neck
    if ARM:
        ex, ey = ARM['elbow']; wx, wy = ARM['wrist']; L = np.hypot(wx - ex, wy - ey); al = ((U - ex) * (wx - ex) + (V - ey) * (wy - ey)) / L / L; w = sm(al, .05, .75) * (1 - sm(U, *ARM['free'])); a = -np.radians(s.fore[f]) * w; dx, dy = U - ex, V - ey; U, V = ex + dx * np.cos(a) - dy * np.sin(a), ey + dx * np.sin(a) + dy * np.cos(a)
    return U, V


def frame(s, f):
    t = s.T[f]; x0, y0, sc = cam(s.k, t); L = 2 if sc > 1.45 else 1; c_, a_, fo_ = LV[L]; o, a = patch(s.k, f, s.late[f]); w = np.where(yy < 560, TOP, EDGE)[..., None]; o = C0 * (1 - w) + o * w; a = A0 * (1 - w[..., 0]) + a * w[..., 0]
    if L == 2: o, a = [cv2.resize(q, (PS // 2, PS // 2), interpolation=cv2.INTER_AREA) for q in (o * np.maximum(a, 1e-3)[..., None], a)]; o /= np.maximum(a, 1e-3)[..., None]
    r = (slice(PY // L, PY // L + PS // L), slice(PX // L, PX // L + PS // L)); c_[r] = o; a_[r] = a; shade(c_, L); Y, X = np.mgrid[0:OH, 0:OW].astype(f32); X = (X + .5) * sc + x0; Y = (Y + .5) * sc + y0; X, Y = lean(s, f, X, Y); U, V = body(s, f, X, Y); H = (U, V)
    for ex, tx, ty in CORDS: q = np.clip((V - 1115) / (ty - 1115), 0, 1.4); line = ex + (tx - ex) * q; g_ = np.exp(-(np.maximum(0, np.abs(U - line) - 22) / 46) ** 2) * q * (1 - sm(V, ty + 10, ty + 150)); U = U - s.cord[f] * .85 * g_
    at = lambda q, U, V, m: cv2.remap(q, ((U + .5) / L - .5).astype(f32), ((V + .5) / L - .5).astype(f32), m, borderMode=cv2.BORDER_CONSTANT); al = at(a_, U, V, cv2.INTER_LINEAR); c = cv2.remap(c_, ((U + .5) / L - .5).astype(f32), ((V + .5) / L - .5).astype(f32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); fo = at(fo_, U, V, cv2.INTER_LINEAR)
    gx = CX - 330 + 110 * (t % 11) - s.by[f] * 70; c = c * (1 + (.55 if SATIN else 1) * fo * (.30 * np.exp(-((U - gx + .25 * (V - 1650)) / 95) ** 2) + .10 * np.exp(-((U - gx - 420 + .25 * (V - 1650)) / 150) ** 2)))[..., None]; c = np.clip(c, 0, 1) * al[..., None]
    if ARM:
        hc, ha = HD[L]; wx, wy = ARM['wrist']; a = np.radians(s.hand[f]); dx, dy = H[0] - wx, H[1] - wy; hx, hy = wx + dx * np.cos(a) + dy * np.sin(a) - AT[0], wy - dx * np.sin(a) + dy * np.cos(a) - AT[1]; h = cv2.remap(ha, ((hx + .5) / L - .5).astype(f32), ((hy + .5) / L - .5).astype(f32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); q = np.clip(cv2.remap(hc, ((hx + .5) / L - .5).astype(f32), ((hy + .5) / L - .5).astype(f32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), 0, 1)
        c = c + q * (h * (1 - al))[..., None]; al = al + h * (1 - al)
    return np.dstack([c / np.maximum(al, 1e-3)[..., None], al]).clip(0, 1)


def lean(s, f, X, Y, back=False):
    """she is not nailed to the floor: with LEAN = 1 in act.py the whole of her goes with her head, late: from the waist, to the side she turns or tilts to, and towards the camera when she nods"""
    if not LEAN: return X, Y
    a, z = np.radians(s.sway[f]) * LEAN, 1 + s.fwd[f] * LEAN; dx, dy = X - CX, Y - 2700.; k = np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]]) / z; k = np.linalg.inv(k) if back else k; return CX + k[0, 0] * dx + k[0, 1] * dy, 2700. + k[1, 0] * dx + k[1, 1] * dy


def where(s, f, p):
    """a point of the photo → where it is on the screen"""
    x0, y0, sc = cam(s.k, s.T[f]); q = np.array(p, float)
    if ARM and p[0] < ARM['wrist'][0] + 40 and p[1] < ARM['wrist'][1] + 40: a = np.radians(s.hand[f]); d = q - ARM['wrist']; q = np.array(ARM['wrist']) + [d[0] * np.cos(a) - d[1] * np.sin(a), d[0] * np.sin(a) + d[1] * np.cos(a)]
    z = q.copy()
    for _ in range(4): u, v = body(s, f, np.float64(z[0]), np.float64(z[1])); z += q - [float(u), float(v)]
    z = lean(s, f, *z, back=True); return [round((z[0] - x0) / sc, 2), round((z[1] - y0) / sc, 2)]


if __name__ == '__main__':
    ks = [k for k in act.SHOTS if act.SHOTS[k]['pic'] == PIC]; cmd = sys.argv[1]
    if cmd == 'track':
        o = {}
        for k in ks:
            s = Shot(k)
            for f in range(act.count(k)): o[act.first(k) + f] = dict(face=where(s, f, (703 - OX, 560 - OY)), s=round(1 / cam(k, s.T[f])[2], 4), **(dict(palm=where(s, f, ARM['palm'])) if ARM else {}))
        json.dump(o, open(f'{OUT}/track.{PIC}.json', 'w')); sys.exit()
    Z = canvas(); C, A, FO = Z['rgb'], Z['a'], Z['foil']; Yc = np.arange(CH)[:, None]; C = skin(C, np.broadcast_to((Yc < 1330).astype(f32), (CH, CW))); C0 = C[PY:PY + PS, PX:PX + PS].copy(); A0 = A[PY:PY + PS, PX:PX + PS].copy()
    if V3: C = folds(C, A); q = slice(880, 1500); g = (sm(np.arange(620, dtype=f32), 30, 110) * (1 - sm(np.arange(620, dtype=f32), 480, 600)))[:, None, None]; C[q] = C[q] * (1 - g) + seamless(C[q], A[q]) * g; C0 = C[PY:PY + PS, PX:PX + PS].copy(); STRAY = stray(A0)
    COMB = comb(C0, A0); C0 = np.clip(C0 * (1 + .105 * COMB[..., None]) + .0025 * COMB[..., None], 0, 1); half = lambda q: cv2.resize(q, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA); hp = lambda c, a: (lambda d: half(c * np.maximum(a, 1e-3)[..., None]) / np.maximum(half(np.maximum(a, 1e-3)), 1e-3)[..., None])(0)
    LV = {1: (C, A, FO), 2: (hp(C, A), half(A), half(FO))}
    if ARM: AT = Z['at']; HD = {1: (Z['hand'], Z['ha']), 2: (half(Z['hand']), half(Z['ha']))}
    rd = lambda n: cv2.imread(next(q for q in (f'{W}/fix/{n}.png', f'{W}/raw/{n}.png') if os.path.exists(q)))[..., ::-1].astype(f32) / 255; g8 = lambda a: (cv2.cvtColor(cv2.resize(a, (512, 512), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY) * 255).astype(np.uint8); up = lambda a: cv2.resize(a, (PS, PS), interpolation=cv2.INTER_CUBIC)
    R0 = rd('rest'); G0 = g8(R0); dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); dis.setFinestScale(0); yy, xx = np.mgrid[0:PS, 0:PS].astype(f32); R0p = up(R0); e = np.minimum(np.minimum(xx, PS - 1 - xx) / 70, (PS - 1 - yy) / 130); EDGE = sm(e, .05, 1.); TOP = sm(yy, 2, 120) if A0[0].max() > .5 else np.ones_like(yy); FIX = (sm(np.abs(xx - 530), 205, 300) * sm(yy, 778, 822)).astype(f32)
    st = int(sys.argv[4]) if cmd == 'part' and len(sys.argv) > 4 else 1; os.makedirs(OUT + '/f', exist_ok=True)
    J = [(k, f) for k in ks for f in range(0, act.count(k), st) if not os.environ.get('EVEN') or (act.first(k) + f) % 2 == 0][int(sys.argv[2])::int(sys.argv[3])] if cmd == 'part' else [(k, int(round(float(t) * FPS)) - act.first(k)) for t in sys.argv[2:] for k in ks if 0 <= int(round(float(t) * FPS)) - act.first(k) < act.count(k)]; SH = {}
    for k, f in J:
        p = f'{OUT}/f/{act.first(k) + f:04d}.png'
        if cmd == 'part' and os.path.exists(p): continue
        s = SH.get(k) or SH.setdefault(k, Shot(k)); o = (frame(s, f) * 255 + .5).astype(np.uint8); cv2.imwrite(p + '.tmp.png', o[..., [2, 1, 0, 3]], [cv2.IMWRITE_PNG_COMPRESSION, 1]); os.rename(p + '.tmp.png', p)

"""Puts her in a set and gives the picture its look. She is a cut-out drawn in a flat, even light: that is what looks raw. Here: the light of the set falls on her (key, two edges, the colour of the room), the set shines round her outline, the skin gets its grain back, and the whole picture goes through a film: glow, a red halo round what is bright, a curve per colour (vivid, not grey), grain, a soft corner.
   python look.py SET.exr HER.png OUT.png [filter] [set]      filters: raw film phone pop"""
import os, sys
import cv2, numpy as np
W, H = 1080, 1350
lin = lambda c: np.where(c <= .04045, c / 12.92, ((np.maximum(c, 0) + .055) / 1.055) ** 2.4).astype(np.float32)
srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055).astype(np.float32)
hx = lambda h: lin(np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32))
B = lambda a, s: cv2.GaussianBlur(a, (0, 0), s, borderType=cv2.BORDER_REPLICATE)
def BB(a, s):                                                                            # a wide blur, made small: fast
    k = max(1, int(s / 6)); b = cv2.resize(a, (max(8, a.shape[1] // k), max(8, a.shape[0] // k)), interpolation=cv2.INTER_AREA); b = cv2.GaussianBlur(b, (0, 0), s / k, borderType=cv2.BORDER_REPLICATE); return cv2.resize(b, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_CUBIC)
lum = lambda c: c @ np.array([.2126, .7152, .0722], np.float32)
# the light of each set on her:   ev = how bright the set is taken;  key (colour, power, from where);  l, r = the lights at her edges;  amb = the colour of the air
SETS = {
    'room': dict(ev=1.25, key=('fff0e2', .98, (.55, -.35, .75)), l=('ff5fb0', 1.5), r=('ffa04d', 1.3), amb=('6a5be0', .34)),
    'shelf': dict(ev=.95, key=('fff6ee', 1.12, (-.6, -.5, .65)), l=('ffb07a', 1.0), r=('ff6fa0', 1.3), amb=('ff8a66', .30)),
    'roof': dict(ev=1.0, key=('ffe4d0', .96, (-.55, -.3, .78)), l=('ff9a66', 1.5), r=('ff8a4d', 2.0), amb=('9a6be8', .36)),
    'ink': dict(ev=1.0, key=('fff0ff', 1.1, (-.55, -.5, .7)), l=('a46bff', 1.4), r=('ff7ad0', 1.7), amb=('8a5bff', .34)),
    'base': dict(ev=1.0, key=('f2f8ff', 1.1, (-.55, -.5, .7)), l=('8fb8ff', 1.0), r=('7ff0ff', 1.5), amb=('3f7cff', .32)),
    'robinhood': dict(ev=1.0, key=('fffdf0', 1.1, (-.55, -.5, .7)), l=('b4ffb0', 1.0), r=('e6ff4a', 1.3), amb=('29d37a', .26)),
    'warm': dict(ev=1.0, key=('fff3e4', 1.1, (-.55, -.5, .7)), l=('ffc59a', 1.0), r=('ffd84a', 1.4), amb=('ff7a4a', .30))}


def skin(c):
    """where the skin is, 0…1 (c: sRGB)"""
    r, g, b = c[..., 0], c[..., 1], c[..., 2]; return B(np.clip((r - g - .045) * 14, 0, 1) * np.clip((g - b + .02) * 18, 0, 1) * np.clip((r - .22) * 6, 0, 1), 1.2)


def shape(a):
    """the normals of a figure of which only the outline and the light and shade are known: round at the edge, flat inside, plus the folds"""
    m = (a > .5).astype(np.uint8); d = cv2.distanceTransform(cv2.copyMakeBorder(m, 0, 80, 0, 0, cv2.BORDER_REPLICATE), cv2.DIST_L2, 5)[:H]; h = np.zeros_like(d)
    for r, k in ((14, .5), (46, 1.0), (120, .8)): q = np.clip(d / r, 0, 1); h += k * r * np.sqrt(np.maximum(1 - (1 - q) ** 2, 0))
    h = B(h, 3.5); gx, gy = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) / 8; return gx, gy, d


def light(rgb, a, S, power=1., room=None):
    """her, in the light of the set: linear"""
    c = lin(rgb); gx, gy, d = shape(a); L = lum(c); f = np.log2(np.maximum(B(L, 2.2), .004)) - np.log2(np.maximum(BB(L, 34), .004)); k = .35
    nx, ny = -gx + 0, -gy + 0; nz = 1 / np.sqrt(1 + nx * nx + ny * ny); nx, ny = nx * nz, ny * nz
    col, pw, (kx, ky, kz) = S['key']; n = np.sqrt(kx * kx + ky * ky + kz * kz); key = np.clip((nx * kx + ny * ky + nz * kz) / n, 0, 1); key = .30 + 1.02 * key ** 1.25
    x = np.linspace(-1, 1, W, dtype=np.float32)[None]; key = key * (1 + .16 * power * x * np.sign(kx))
    amb, ap = S['amb']; o = c * (key[..., None] * hx(col) * pw + hx(amb) * ap * (1.15 - key[..., None] * .55)) * 1.02
    mx, mn = rgb.max(-1), rgb.min(-1); hair = B(np.clip((.30 - mx) * 9, 0, 1) * np.clip((.085 - (mx - mn)) * 30, 0, 1), 2.) * a; sk = skin(rgb) * a; thin = np.clip(1 - d / 15, 0, 1) ** 1.5; wide = np.clip(1 - d / 60, 0, 1) ** 1.3        # hair takes a thin light, along its strands; cloth a wide, soft one; skin a small one
    fine = np.clip(1 + 1.7 * (np.log2(np.maximum(B(L, .9), .003)) - np.log2(np.maximum(B(L, 7), .003))), .1, 3.2); sheen = (.045 + 1.25 * c + .12 * np.clip(L, 0, 1)[..., None]) * (1 - hair[..., None]) + hair[..., None] * (.055 + .8 * c) * fine[..., None]; reach = wide * (1 - hair) * (1 - .72 * sk) + thin * 1.15 * hair + wide ** 2 * .22 * hair * np.clip(fine, 0, 2)
    if room is not None:                                                                    # the silver of the hoodie shows the colours of the place
        sv = B(np.clip((mx - .42) * 7, 0, 1) * np.clip((.17 - (mx - mn)) * 16, 0, 1), 1.) * a * np.clip((np.arange(H, dtype=np.float32)[:, None] - H * .5) / 60, 0, 1); q = BB(np.minimum(room[:, ::-1], 2.2), 46); q = q / max(float(lum(q).mean()), .05) * .42; o = o * (1 - .62 * sv[..., None]) + (c * 1.9 * q + c ** 2 * .35) * .62 * sv[..., None]
    BX = BB(nx, 9)
    for (h, p), sg in ((S['l'], -1), (S['r'], 1)):
        e = np.clip(BX * sg * 1.2 + .22 * -ny, 0, 1) ** 1.3 * reach; e = B(e, .8) * (1 + .5 * np.clip(f, -1, 1)); o += sheen * hx(h) * (e * p * 1.5 * power)[..., None]
    o *= (1 + .22 * sk)[..., None]; return o                                            # the face is what the light is for


def curve(c, sat=1.12, black=.004):
    """a film that keeps the colour: the light part rolls off slowly, colour by colour, and the blue stays blue"""
    c = np.maximum(c - black, 0); g = lum(c)[..., None]; c = np.maximum(g + (c - g) * sat, 0); x = c * 1.02; y = (x * (2.35 * x + .10)) / (x * (2.18 * x + .62) + .115); return np.clip(y, 0, 1)


def grain(shape_, seed, size=1.15):
    r = np.random.default_rng(seed); g = r.normal(0, 1, (*shape_, 3)).astype(np.float32); g = B(g, size * .62) * 1.9 * .8 + B(r.normal(0, 1, (*shape_, 1)).astype(np.float32), size)[..., None] * 1.6 * .8 if False else B(g, .62) * 1.5; m = B(r.normal(0, 1, shape_).astype(np.float32), .9)[..., None] * 2.2; return m * .75 + g * .35


def compose(bg, her, S, kind='film', n=0, dx=0, dy=0, z=1.):
    a = her[..., 3]; h, w = bg.shape[:2]; f = H / 1486 * 1486 / h * 1.0; k = 1188 / w; M = np.float32([[1 / (k * z), 0, (w - W / (k * z)) / 2 + dx / k], [0, 1 / (k * z), (h - H / (k * z)) / 2 + dy / k]]); s = cv2.warpAffine(bg, M, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE) * S['ev']
    if kind == 'raw': o = srgb(np.clip(s * .9, 0, 1)); return np.clip(o * (1 - a[..., None]) + her[..., :3] * a[..., None], 0, 1)
    c = her[..., :3]; sk = skin(c) * a; r = np.random.default_rng(5); pore = B(r.normal(0, 1, (H, W)).astype(np.float32), 1.1) * 2.6; p = light(c, a, S, 1., s); p *= (1 + .035 * pore * sk)[..., None]
    p *= (1 + np.stack([sk * .05, sk * -.012, sk * .02], -1))                                          # blood in the skin
    al = np.clip((B(a, .8) - .12) / .80, 0, 1)[..., None]; wrap = BB(np.minimum(s, 3) * (1 - a[..., None]), 26); o = p * al + s * (1 - al); o += wrap * al * np.clip(1 - B(a, 9), 0, 1)[..., None] * 1.5      # the set shines round her
    o *= (1 - .22 * BB(np.pad(a, ((0, 0), (0, 0))), 60) * (1 - al[..., 0]))[..., None]                   # the air behind her is a little darker
    hi = np.maximum(o - .75, 0); hi = hi / (1 + hi * .12); g1, g2, g3 = B(hi, 7), BB(hi, 26), BB(hi, 80)
    if kind == 'film': o = o + .20 * g1 + .16 * g2 + .10 * g3; hal = B(np.maximum(lum(o) - .62, 0), 10) + .5 * BB(np.maximum(lum(o) - .62, 0), 26); o += hal[..., None] * hx('ff4a20') * .42; o = curve(o * 1.12, 1.16)
    elif kind == 'phone': o = o + .30 * g1 + .26 * g2 + .16 * g3; o = o * .80 + BB(o, 11) * .20; o = curve(o * 1.38, 1.10, .001)
    elif kind == 'pop': o = curve((o + .15 * g2) * 1.25, 1.3)
    v = srgb(o); y, x = np.mgrid[0:H, 0:W].astype(np.float32); d = np.hypot((x - W / 2) / (W * .72), (y - H * .46) / (H * .66)); v *= (1 - {'film': .30, 'phone': .10, 'pop': 0}[kind] * np.clip(d - .55, 0, 1) ** 1.5)[..., None]
    if kind == 'film': L = lum(v)[..., None]; v = v + (1 - L) ** 3 * np.array([.004, .006, .030], np.float32) + L ** 2 * np.array([.012, .004, -.012], np.float32); v += grain((H, W), n) * .023 * (.45 + 1.1 * np.sqrt(np.clip(L * (1 - L), 0, 1))) ; soft = B(v, 2.2); e = np.clip((d - .78) * 2.2, 0, 1)[..., None]; v = v * (1 - e) + soft * e; v = v + .35 * (v - B(v, 1.3))
    if kind == 'phone': v += grain((H, W), n) * .012; v = v + .45 * (v - B(v, 1.6))
    if kind == 'pop': v = pop(v, a, sk)
    return np.clip(v, 0, 1)


def pop(v, a, sk):
    """a printed poster: few tones with clean borders, dots only in the shade and never on the face, a white line round her like a sticker"""
    u = (np.clip(v, 0, 1) * 255).astype(np.uint8)
    for _ in range(4): u = cv2.bilateralFilter(u, 9, 30, 9)
    q = u.astype(np.float32) / 255; L = lum(q); S = B(L, 1.4) * (1 - sk) + B(L, 3.2) * sk; T = np.array([.07, .17, .32, .50, .70, .92], np.float32); K = np.array([.30, .52, .70, .84], np.float32)
    near = lambda T, w: (lambda i: T[i] + (T[np.minimum(i + 1, len(T) - 1)] - T[i]) * (lambda z: z * z * (3 - 2 * z))(np.clip((np.clip((S - T[i]) / np.maximum(T[np.minimum(i + 1, len(T) - 1)] - T[i], .01), 0, 1) - .5) / w + .5, 0, 1)))(np.clip(np.searchsorted(T, S) - 1, 0, len(T) - 1))
    t = near(T, .16) * (1 - sk) + (near(K, .30) * .6 + L * .4) * sk; q = q * (np.clip(t / np.maximum(L, .03), .3, 2.4))[..., None]; g = lum(q)[..., None]; q = np.clip(g + (q - g) * 1.22, 0, 1)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); s = 10.; p, r = (x + y) / s * .7071, (x - y) / s * .7071; dot = np.hypot(p - np.round(p), r - np.round(r)); size = np.clip(.56 - B(L, 6) * 1.25, 0, .5) * (1 - B(sk, 3)); m = np.clip((size - dot) * s * .7, 0, 1)[..., None]; q = q * (1 - m) + (q * .45 + np.array([.05, .0, .12], np.float32)) * m
    out = cv2.distanceTransform((a < .5).astype(np.uint8), cv2.DIST_L2, 5); line = np.clip(8.5 - out, 0, 1) * np.clip(out, 0, 1); line = B(line.astype(np.float32), .7)[..., None]; return np.clip(q * (1 - line) + line, 0, 1)


def her(p): return cv2.cvtColor(cv2.imread(p, cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA).astype(np.float32) / 255
def plate(p): import OpenEXR; return np.ascontiguousarray(OpenEXR.File(p).channels()['RGB'].pixels[..., :3].astype(np.float32))
def save(p, v): cv2.imwrite(p, (np.clip(v, 0, 1)[..., ::-1] * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 94] if p.endswith('jpg') else [])


if __name__ == '__main__':
    bg, h, out = sys.argv[1:4]; kind = sys.argv[4] if len(sys.argv) > 4 else 'film'; S = SETS[sys.argv[5] if len(sys.argv) > 5 else os.path.basename(bg).split('.')[0]]; save(out, compose(plate(bg), her(h), S, kind))

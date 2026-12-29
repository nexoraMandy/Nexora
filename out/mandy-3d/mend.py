"""The mouth of THE FASTEST HAND, mended (29/12/2026). Two mouths drawn anew were sent back (the owner: "O agora ficou pior e a boca tá muito grande", "Ficou muito estranho essa, volta pra antiga e aprimora ela apenas"),
so the mouth stays the one of the picture model, its shape and its size, and only what was wrong in it is put right, in the picture, frame by frame, before it becomes the skin of her face (face.py, tex):
  - her teeth: the model invented them again in every frame. Now they are always the same ones, the best it ever made (f1, picture 133 of that film), kept in teeth.png as they stand on her skull, laid on the curve of the arch; the upper row never moves
    against the nose, the lower one goes down with the jaw and comes up behind the other on S, T, D, N. The dark behind them, and the shade of the lip on them, follow how open she is;
  - the line of her lips: it trembled, as each picture was read alone. The picture is moved by those fractions of a millimetre (lines read from all the frames together: mouth.py);
  - the light on her lips: the grain under it was other in every frame, so the shine crackled. Now the creases of the lips are one picture too, and it moves with them.
    NXV_WORK=… python3 mend.py teeth        cut teeth.png and lips.png out of f1 (once)
    from mend import Mend; m = Mend(take, S, r); image, points = m(image, points, f)      S, r: the take and its model in poses.json, or what perform.py worked out"""
import json, os, sys
import cv2, numpy as np
import mouth as mo
D = os.path.dirname(os.path.abspath(__file__)); Z = 8; TW, TT, TH = 56, 10, 30                    # teeth.png: 8 dots a millimetre, 56 mm wide, from 10 mm above the meeting of the lips to 20 under it: red = light, green = how much there is of the upper row, blue = of the lower (its light is in the second half)
ARCH = (28.5, 39., 4.2); EDGE = -.55                                                          # half width and depth of the arch, how far it stands behind the lips; where the upper teeth end (mm)
WIDE = {'W': 21.5}                                                                                     # half the width of her mouth at rest (mm), by model
sm = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
arch = lambda x: ARCH[1] * (np.sqrt(np.clip(1 - (x / ARCH[0]) ** 2, .02, 1)) - 1) - ARCH[2]
G = lambda m, k: cv2.GaussianBlur(m, (0, 0), k)


class Mend:
    def __init__(s, k, S, r, ink=True):
        s.fr, P = mo.read(k, len(S['f'])); z = mo.solve(k, S, r, s.fr, P); s.mm, s.c, s.an, s.hw, s.Y, s.R, s.A, s.jaw, s.gap = [z[q] for q in ('mm', 'c', 'an', 'hw', 'Y', 'R', 'A', 'jaw', 'gap')]; s.at = {f: i for i, f in enumerate(s.fr)}; s.wide = WIDE[S['rig']] if S['rig'] in WIDE else float(np.median(s.hw) / s.mm)
        if ink: t = cv2.imread(f'{D}/teeth.png').astype(np.float32) / 255; h = t.shape[0] // 2; s.up, s.ua, s.lo, s.la = [G(q, .9) for q in (t[:h, :, 2], t[:h, :, 1], t[h:, :, 2], t[h:, :, 0])]; s.crease = cv2.imread(f'{D}/lips.png', 0).astype(np.float32) / 128

    def curve(s, i, j, n=121):
        """line j of her lips (0 outside above, 1 inside above, 2 inside below, 3 outside below) in dots of the picture"""
        x = np.sin(np.linspace(-np.pi / 2, np.pi / 2, n)); y = np.interp(x, mo.ST, s.Y[i, j]); c, q = np.cos(s.an[i]), np.sin(s.an[i]); v = s.c[i] + s.hw[i] * np.stack([c * x - q * y, q * x + c * y], 1); return v * [1, -1]

    def still(s, a, p, i):
        """the picture, moved so that the line that was read lies on the line that does not tremble"""
        c, an, hw, _ = mo.lines(p.astype(float)); q = p[48:108] * [1, -1]; R = np.array([[np.cos(an), np.sin(an)], [-np.sin(an), np.cos(an)]]); z = (q - c) @ R.T / hw; x = np.clip(z[:, 0], -1, 1); new = np.empty_like(q); C, Q = np.cos(s.an[i]), np.sin(s.an[i])
        ln = np.array([0] * 19 + [3] * 17 + [1] * 13 + [2] * 11); y = np.array([np.interp(v, mo.ST, s.Y[i, l]) for v, l in zip(x, ln)]); new = (s.c[i] + s.hw[i] * np.stack([C * x - Q * y, Q * x + C * y], 1)) * [1, -1]; old = p[48:108].astype(float); d = old - new; d[np.abs(z[:, 0]) > 1.02] *= .5
        x0, y0 = np.maximum(np.floor(new.min(0)).astype(int) - 48, 0); x1, y1 = np.ceil(new.max(0)).astype(int) + 48; X, Y = np.meshgrid(np.arange(x0, x1, dtype=np.float32), np.arange(y0, y1, dtype=np.float32)); e2 = (X[..., None] - new[:, 0]) ** 2 + (Y[..., None] - new[:, 1]) ** 2; w = np.exp(-e2 / (2 * 7. ** 2)) + 1e-6
        u = np.exp(-np.maximum(0, np.sqrt(e2.min(-1)) - 6) ** 2 / (2 * 13. ** 2)); f = (w @ d) / w.sum(-1, keepdims=True) * u[..., None]; a = a.copy(); a[y0:y1, x0:x1] = cv2.remap(a, X + f[..., 0].astype(np.float32), Y + f[..., 1].astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); return np.clip(a, 0, 1), float(np.abs(d).max())

    def field(s, i, z=3, pad=30):
        """the window round the mouth, and in it: O the lips and what is between them, I what is between them, u from the outer line (0) to the inner (1), k from corner to corner, lo the lower lip, and millimetres under the upper lip and over the lower"""
        L = [s.curve(i, j) for j in range(4)]; al = np.vstack(L); x0, y0 = np.maximum(np.floor(al.min(0)).astype(int) - pad, 0); x1, y1 = np.ceil(al.max(0)).astype(int) + pad; w, h = x1 - x0, y1 - y0; T = lambda v: ((v - [x0, y0] + .5) * z * 16).round().astype(np.int32)
        O, I = np.zeros((h * z, w * z), np.uint8), np.zeros((h * z, w * z), np.uint8); cv2.fillPoly(O, [T(np.vstack([L[0], L[3][::-1]]))], 255, cv2.LINE_AA, 4); cv2.fillPoly(I, [T(np.vstack([L[1], L[2][::-1]]))], 255, cv2.LINE_AA, 4); J = I.copy(); cv2.polylines(J, [T(np.vstack([L[1], L[2][::-1]]))], True, 255, 2, cv2.LINE_AA, 4)
        lo_ = lambda m, k=.8: G(cv2.resize(m.astype(np.float32), (w, h), interpolation=cv2.INTER_AREA), k); dO, dI = cv2.distanceTransform((O > 127).astype(np.uint8), cv2.DIST_L2, 5), cv2.distanceTransform((J < 128).astype(np.uint8), cv2.DIST_L2, 5)
        X, Y = np.meshgrid(np.arange(w) + x0, np.arange(h) + y0); C, Q = np.cos(s.an[i]), np.sin(s.an[i]); dx, dy = (X - s.c[i, 0]) / s.hw[i], (-Y - s.c[i, 1]) / s.hw[i]; x, y = C * dx + Q * dy, -Q * dx + C * dy; g = lambda j: np.interp(x, mo.ST, s.Y[i, j]); m = s.hw[i] / s.mm
        return dict(box=(x0, y0, x1, y1), O=lo_(O / 255., 1.2), I=lo_(I / 255., .8), u=lo_(dO / (dO + dI + 1e-3), 1.6), rim=lo_(dI) / z / s.mm, deep=lo_(dO) / z / s.mm, k=(x + 1) / 2, lo=np.clip((g(1) + g(2)) / 2 * m - y * m + .5, 0, 1), under=(g(1) - y) * m, over=(y - g(2)) * m, X=X, Y=Y, w=m)

    def row(s, i, F):
        """where each dot of the window falls on the arch of her teeth (mm)"""
        R, q = s.R[i], np.stack([F['X'] - s.A[i, 0], -F['Y'] - s.A[i, 1]], -1) / s.mm; V = np.linalg.inv(R[:2, :2]); x = np.zeros(F['X'].shape); z = np.full(x.shape, -ARCH[2])
        for _ in range(5): h = (q - R[:2, 2] * z[..., None]) @ V.T; x = h[..., 0]; z = arch(x)
        return x, h[..., 1]

    def inside(s, i, F):
        """what is seen between her lips, in one light: 0 dark … 1"""
        x, y = s.row(i, F); at = lambda t, dy=0.: cv2.remap(t, ((x + TW / 2) * Z - .5).astype(np.float32), ((TT - (y + dy)) * Z - .5).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT); g = s.gap[i]; jaw = s.jaw[i]; c = np.abs(2 * F['k'] - 1)
        lit = .30 + .70 * sm(g, .6, 3.4); up = .42 + .58 * (1 - np.exp(-np.maximum(0, F['under']) / 1.25)); dn = .50 + .50 * (1 - np.exp(-np.maximum(0, F['over']) / 1.1)); side = 1 - .80 * sm(c, .50, .94); dy = jaw * (1 - .45 * sm(s.hw[i] / s.mm / s.wide, 1.02, 1.16)) - 1.1 - s.rest                       # dy: how far the lower row stands under where it was cut
        o = .030 + .11 * np.exp(-((x / 13) ** 2 + ((y + jaw + 5.5) / (2.6 + .25 * jaw)) ** 2)) * sm(g, 4, 9); a = np.clip(at(s.la, dy), 0, 1); o = o * (1 - a) + a * at(s.lo, dy) * lit * side * up * dn * .54; shade = 1 - .5 * np.exp(-np.maximum(0, EDGE - y) / 1.); a = np.clip(at(s.ua), 0, 1); o = o * shade * (1 - a) + a * at(s.up) * lit * side * up * (.66 + .26 * dn); return np.clip(o, 0, 1)
    rest = 1.72                                                                                # in teeth.png the lower row stands this far under the upper one, edge to edge (mm)

    def __call__(s, a, p, f):
        i = s.at[f]; a, _ = s.still(a, p, i); F = s.field(i); x0, y0, x1, y1 = F['box']; R = a[y0:y1, x0:x1].astype(np.float32); u, k, lo = F['u'], F['k'], F['lo']; h = s.crease.shape[0] // 2; bell = lambda c, w: np.exp(-((u - c) / w) ** 2); side = np.clip(1 - np.abs(k - .5) * 1.25, 0, 1) ** .6
        X = (np.clip(k, 0, 1) * (s.crease.shape[1] - 1)).astype(np.float32); V = np.clip(u, 0, 1) * (h - 1); d = cv2.remap(s.crease, X, V.astype(np.float32), cv2.INTER_LINEAR) * (1 - lo) + cv2.remap(s.crease, X, (V + h).astype(np.float32), cv2.INTER_LINEAR) * lo
        q = (1 - lo) * (.27 + .19 * bell(.40, .32)) + lo * (.28 + .42 * bell(.50, .30)); q = q * (.58 + .42 * side) * (1 - .30 * np.clip((u - .8) / .2, 0, 1)); v = np.clip(q * d, 0, 1) * (1 - (.80 - .52 * sm(F['under'] + F['over'], .5, 2.)) * np.exp(-(F['rim'] / .32) ** 2))
        # the shine itself is worked out by the room she sits in (mandy.js, mirror): a white spot painted here as well made a hole in the red, and the two together crackled
        hi = lo * bell(.46, .17) * (np.exp(-((k - .36) / .13) ** 2) + .55 * np.exp(-((k - .66) / .10) ** 2)) * np.clip((d - .55) / .55, 0, 1) * .07 + (1 - lo) * bell(.10, .10) * np.exp(-((k - .5) / .16) ** 2) * .07; lip = np.stack([v + hi * .55, v * .115 + hi * .62, v * .165 + hi * .60], -1)
        red = np.clip((R[..., 0] - np.maximum(R[..., 1], R[..., 2]) * 1.6) / .16, 0, 1); m = F['O'] * np.maximum(red, sm(F['deep'], .25, .9)); n = F['I'] * sm(F['under'] + F['over'], .10, .55); n = np.clip(n * 1.12 - .06, 0, 1)[..., None]; w = s.inside(i, F)[..., None]
        o = a.copy(); o[y0:y1, x0:x1] = np.clip((R * (1 - m[..., None]) + lip * m[..., None]) * (1 - n) + w * n, 0, 1); return o


def of(k, rig, play, t0):
    """for face.py, before there is a poses.json: the turn of her head from what perform.py worked out"""
    p = f'{mo.W}/turn.{rig}.json'
    if not os.path.exists(p): from face import Face; L = Face(rig); json.dump(dict(p=float(L.p), y=float(L.y), r=float(L.r)), open(p, 'w'))
    return Mend(k, dict(rig=rig, t0=t0, f=np.stack([play[q] for q in ('dp', 'dy', 'dr')], 1).tolist()), json.load(open(p)))


def cut(k='f1', f=133):
    """teeth.png and lips.png, out of one take"""
    W = mo.W; J = json.load(open(f"{os.environ['BENCH']}/poses.json")); S = J['q'][k]; m = Mend(k, S, J['rig'][S['rig']], ink=False); i = m.at[f]; R, A = m.R[i], m.A[i]; X, Y = np.meshgrid((np.arange(TW * Z) + .5) / Z - TW / 2, TT - (np.arange(TH * Z) + .5) / Z); q = A + np.stack([R[0, 0] * X + R[0, 1] * Y + R[0, 2] * arch(X), R[1, 0] * X + R[1, 1] * Y + R[1, 2] * arch(X)], -1) * m.mm
    im = cv2.imread(f'{W}/raw/{k}/{f:04d}.png').astype(np.float32) / 255; t = cv2.remap(im, q[..., 0].astype(np.float32), (-q[..., 1]).astype(np.float32), cv2.INTER_CUBIC); b, g, r = [t[..., j] for j in range(3)]; L = .3 * r + .6 * g + .1 * b; red = np.clip((r - np.maximum(g, b) * 1.5) / .12, 0, 1) * sm(r, .28, .42); L = np.clip(L + .25 * (L - G(L, 3.)), 0, 1); out = np.zeros((2 * TH * Z, TW * Z, 3), np.float32); row = lambda y: int(round((TT - y) * Z))
    col = lambda x: int(round((x + TW / 2) * Z)); mid = np.interp(np.arange(TW * Z), [col(-28), col(-23), col(-12), col(0), col(10), col(18), col(28)], [row(v) for v in (1.2, .6, -1.0, -1.65, -1.2, .4, 1.4)])                                    # the dark between the rows, read off the picture
    yy = np.arange(TH * Z)[:, None]; tooth = sm(L, .20, .40) * (1 - red)
    xs = (np.arange(TW * Z) + .5) / Z - TW / 2
    for up, (xa, xb) in ((1, (-23., 19.2)), (0, (-21.8, 18.6))):
        a = tooth * ((yy < mid) if up else (yy > mid)); l = L.copy(); good = np.zeros(TW * Z, bool); edge = np.zeros(TW * Z, int)
        for x in np.where((xs > xa) & (xs < xb))[0]:
            c = red[:, x]; st = int(mid[x])
            while 0 < st < TH * Z - 1 and c[st] < .15: st += -1 if up else 1                                    # the lip begins here: from a little before it the tooth goes on behind it, as it was there
            st += int(.9 * Z) * (1 if up else -1); good[x] = (st < mid[x] - 5 if up else st > mid[x] + 5) and a[st, x] > .75; edge[x] = st
        ok = np.where(good)[0]
        for x in np.where((xs > xa) & (xs < xb) & ~good)[0]: n = ok[np.argmin(np.abs(ok - x))]; edge[x] = edge[n]                 # between two teeth
        e = np.interp(np.arange(TW * Z), ok, G(edge[ok].astype(np.float32)[None], 6)[0]).round().astype(int)
        for x in np.where((xs > xa) & (xs < xb))[0]:
            st = e[x]
            if up: l[:st, x], a[:st, x] = l[st, x], 1.
            else: l[st:, x], a[st:, x] = l[st, x], 1.
        a = np.maximum(a, cv2.morphologyEx(a.astype(np.float32), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 13))) * ((yy < e[None] + 9) if up else (yy > e[None] - 9)))
        # the notches between one tooth and the next are half as deep as the model cut them: small and black, they looked like points
        yb = np.array([(np.where(a[:, x] > .5)[0].max() if up else np.where(a[:, x] > .5)[0].min()) if (a[:, x] > .5).any() else -1 for x in range(TW * Z)], np.float32); c_ = np.where(yb >= 0)[0]; y_ = yb[c_]; f_ = -1 if up else 1; r_ = np.array([(y_ * f_)[max(0, j - 34):j + 35].min() for j in range(len(y_))], np.float32) * f_; r_ = G(r_[None], 14)[0]; new_ = y_ + .55 * (r_ - y_); Mx, My = np.meshgrid(np.arange(TW * Z, dtype=np.float32), np.arange(TH * Z, dtype=np.float32)); rr = np.arange(TH * Z, dtype=np.float32)
        for x, p_, n_ in zip(c_, y_, new_):
            e_ = float(e[x]) - (8 if up else -8); k_ = (p_ - e_) / (n_ - e_); My[:, x] = np.where((rr > e_) if up else (rr < e_), np.where((rr > n_) if up else (rr < n_), rr - n_ + p_, e_ + (rr - e_) * k_), rr)
        a, l = [cv2.remap(q.astype(np.float32), Mx, My, cv2.INTER_LINEAR) for q in (a, l)]
        a = a * ((xs > xa) & (xs < xb)) * sm(xs, xa, xa + 1.) * (1 - sm(xs, xb - 1., xb)); w = G((a > .5).astype(np.float32), 2.) + 1e-4; l = np.where(a > .5, l, G((l * (a > .5)).astype(np.float32), 2.) / w); fl = G((l * a).astype(np.float32), 16) / (G(a.astype(np.float32), 16) + 1e-3); l = l * (.62 / np.maximum(fl, .2)) ** .55; b_ = sm(((e[None] + 10) - yy) if up else (yy - (e[None] - 10)), 0, 12); l = l * (1 - b_) + G(l.astype(np.float32), 2.2) * b_; l = l * (.80 + .20 * sm(G((a > .5).astype(np.float32), 2.6), .5, .95)); o = out[:TH * Z] if up else out[TH * Z:]; o[..., 2] = np.clip(l, 0, 1); o[..., 1 if up else 0] = np.clip(a, 0, 1)
    cv2.imwrite(f'{D}/teeth.png', (out * 255 + .5).astype(np.uint8)); e = lambda a, x: (np.where(a[:, col(x)] > .5)[0]); print('upper row ends at', TT - max(e(out[:TH * Z, :, 1], -5)) / Z, 'lower row begins at', TT - min(e(out[TH * Z:, :, 0], -6)) / Z)
    # ---- the creases of her lips, corner to corner and from the outer line to the inner one: of the upper lip from the same picture, of the lower one from one where it is at rest
    H, N_ = 64, 512; res = []; big = lambda q: cv2.resize(q.astype(np.float32), None, fx=6, fy=6, interpolation=cv2.INTER_CUBIC)
    for low, g_ in ((0, f), (1, 49)):
        j = m.at[g_]; a = cv2.imread(f'{W}/raw/{k}/{g_:04d}.png')[..., ::-1].astype(np.float32) / 255; a, _ = m.still(a, np.load(f'{W}/raw/{k}/{g_:04d}.npy'), j); F = m.field(j); x0, y0, x1, y1 = F['box']; ms = ((F['O'] > .9) & (F['I'] < .05)).astype(np.float32); acc, wt = np.zeros((H, N_), np.float32), np.zeros((H, N_), np.float32); r, K, U, Q, V = [big(q) for q in (a[y0:y1, x0:x1, 0], F['k'], F['u'], F['lo'], ms)]
        sel = (V > .9) & ((Q > .5) == bool(low)) & (K > .06) & (K < .94); X_, Y_ = (K[sel] * (N_ - 1)).round().astype(int), (np.clip(U[sel], 0, 1) * (H - 1)).round().astype(int); np.add.at(acc, (Y_, X_), r[sel]); np.add.at(wt, (Y_, X_), 1); has = (wt > 0).astype(np.float32); c = acc / np.maximum(wt, 1); n2 = lambda q, sx, sy: cv2.GaussianBlur(q * has, (0, 0), sigmaX=sx, sigmaY=sy) / (cv2.GaussianBlur(has, (0, 0), sigmaX=sx, sigmaY=sy) + 1e-4)
        c = np.where(cv2.GaussianBlur(has, (0, 0), sigmaX=2, sigmaY=5) > .2, .62 * n2(c, 1.3, 7.) + .38 * n2(c, 1.3, 1.6), 0); o = c > 0; has = o.astype(np.float32); c = np.where(o, c / np.maximum(n2(c, 9., 9.), .02), 1.); c = np.clip(1 + (c - 1) * (.030 / c[:, 150:360].std()), .84, 1.16); res.append(c); print('creases', 'below' if low else 'above', c[:, 60:450].std())
    cv2.imwrite(f'{D}/lips.png', np.clip(np.vstack(res) * 128, 0, 255).astype(np.uint8))


if __name__ == '__main__' and sys.argv[1:2] == ['teeth']: cut(*sys.argv[2:3], *map(int, sys.argv[3:4]))

"""MOVING DAY: what is seen at the second t. Three places (../places.py), one lamp in each plate: the new room is dark until she finds the switch. Run through ../../mandy-series/common.py (../README.md)."""
import math, os, sys, cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..'); import act, vlog as G; from vlog import C, W, H, DEG, ss, lerp, hx, pop, f32, B, BB, show, label, clock, plate, warp, wave
from PIL import Image, ImageDraw
T, DUR, HER = act.T, act.DUR, act.SHOTS; CUT = {k: s['a'] for k, s in HER.items()}; CUTS = sorted([*CUT.values(), DUR]); shot = lambda t: max((k for k in CUT if CUT[k] <= t + 1e-6), key=lambda k: CUT[k])
PLACE = dict(a='move', b='van', c='new', d='new', e='new'); WHIP = [(T(4), 40., 0.), (T(10), -40., 0.)]; AMP = dict(move=(1.15, .80, .85, 0.), van=(.95, .55, .80, 1.), new=(.95, .65, .75, 0.)); SEED = {k: i * 7 for i, k in enumerate(HER)}; NEAR = ('b1', 'c2', 'd2', 'e1')
LOGO = os.environ['LOGOS'] + '/altcoinist.png'; GREEN = '38ff93'

# ---- the switches of the new room: (second, how bright), straight lines in between
def line(t, K): return float(np.interp(t, [k[0] for k in K], [k[1] for k in K]))
ALT = [(0, 0), (6.66, 0), (6.67, .55), (6.72, .08), (6.84, .05), (6.85, .8), (6.90, .15), (7.05, .10), (7.18, .12), (7.20, 1.35), (7.45, 1.)]; NEX = [(0, 0), (7.79, 0), (7.80, 1.3), (8.0, 1.)]; LAMP = [(0, 0), (8.39, 0), (8.40, 1.15), (8.6, 1.), (20.98, 1.), (21.02, 0.)]
def lamps(t): return line(t, ALT) * (1 + .03 * wave(t, 88, 3, 11, 5) * (t > 7.2)), line(t, NEX), line(t, LAMP)


def light(pl, t):
    """what falls on her"""
    if pl == 'move': return dict(key=('ffe9c8', 1.10, (-.62, -.52, .62)), l=('ffd9a0', 1.25), r=('9fbcff', 1.05), amb=('b4c6ff', .44), ev=1.)
    if pl == 'van': g = .5 + .5 * math.tanh(2.6 * wave(t, 71, .6, 2.6, 6)); return dict(key=('fff1da', lerp(.80, 1.16, g), (.66, -.40, .62)), l=('bcd2ff', 1.25), r=('fff0cf', lerp(1.2, 2.3, g)), amb=('b9c9f6', .46), ev=1.)
    a, n, l = lamps(t); return dict(key=(hx('a9c4ff') * (1 - l) + hx('ffeedd') * l, .13 + .34 * a + .50 * l, (lerp(-.35, .55, l), -.42, .74)), l=(GREEN, .25 + 1.55 * a), r=(hx(GREEN) * .55 * a + hx('ffc98a') * .8 * l + hx('5a78ff') * .35, 1.5), amb=(hx('2b3f9a') * .35 + hx('1f9a62') * a * .55 + hx('c9a98a') * l * .45, .40), ev=1.)


soft = lambda a, k: a / (1 + a.max(-1, keepdims=True) / k)                                     # the wall beside a lit sign does not burn out
def place(pl, t, y, p, r, z):
    v = lambda a: warp(a, y, p, r, z)
    if pl == 'move': s = v(plate('move-day', 8.5)) * 1.16 * hx('fffaf4') + v(plate('move-sun', 7.)) * 1.15; m = np.clip(v(plate('move-neon', 4.5))[..., 1:2] * 1.5, 0, 1); return s * (1 - m) + m * hx('1230ff') * 1.35
    if pl == 'van':
        s = v(plate('van-in', 7.5)); m = np.clip(v(plate('van-win', 7.5)), 0, 1); m = np.where(m > .04, m, 0).sum(-1, keepdims=True).clip(0, 1); o = cv2.resize(cv2.GaussianBlur(G.outside(t, y, p), (0, 0), 2.1), (W, H), interpolation=cv2.INTER_CUBIC); return s * (1 - m) * 1.10 + m * o * 1.25
    a, n, l = lamps(t); s = v(plate('new-off', 9.)) * 2.4 + soft(v(plate('new-alt', 9.)), .30) * 1.5 * a + soft(v(plate('new-nex', 9.)), .35) * .85 * n + v(plate('new-lamp', 9.)) * 1.25 * l; m = np.clip(v(plate('new-mask', 3.4)) * 1.15, 0, 1); ma, mn = m[..., :1], m[..., 1:2]
    return s * (1 - np.clip(ma + mn, 0, 1)) + ma * (hx('b4ffd8') * 3.0 * a + hx('1c2b3a') * .25) + mn * (hx('cfdcff') * 3.4 * n + hx('1c2b3a') * .25)


def sure(st, t):
    """how sure she is: four marks that fill, and on the last one the word"""
    n = int(np.clip((t - 11.68) / .21 + 1, 0, 4)) if t >= 11.68 else 0; k = ('sure', n)
    if k not in st.st:
        q = 2; w = 880; top = 92 * q; h = top + 232 * q; im = Image.new('RGBA', (w * q, h), (255, 255, 255, 255)); im.paste(G.strip(w, top, G.LIME, 'MY THESIS ON $TOKEN', 'an example', q), (0, 0)); d = ImageDraw.Draw(im); d.text((44 * q, top + 72 * q), 'how sure I am', font=C.font('bc700', 84 * q), fill=G.rgb('0e1a5e'), anchor='lm')
        for i in range(4): x = (44 + i * 202) * q; d.rounded_rectangle([x, top + 140 * q, x + 186 * q, top + 192 * q], 26 * q, fill=G.rgb('14b36c') if i < n else (226, 231, 243))
        st.st[k] = G.finish(im, q)
    return st.st[k]


def papers(st, v, t, k, h):
    C.Y0 = G.WORDS; s = lambda *a, **q: C.sticker(st, *a, **q)
    if t < T(4): return clock(v, t, .10, '9:12 AM', z=2.0)
    if t < T(10):
        if t < 4.26: return show(st, v, t, s('ASK MANDY', 'wait, moving WHERE?', 860, G.BLUE, right='11:20 AM', size=92), T(4), -2.6, h, y0=1352)
        return show(st, v, t, label(st, 'NEW ADDRESS', LOGO, 'ALTCOINIST', 'the app inside Telegram'), 4.28, 2.4, h, y0=1300)
    if t < T(15): return clock(v, t, 7.46, '8:47 PM', z=1.50)
    if t < T(19): return show(st, v, t, s('NEW SIGNAL', '$TOKEN', 800, G.LIME, right='an example', size=128, foot='a Scan on Altcoinist saves the market cap of that moment'), 10.20, -2.2, h, y0=1330)
    if t < T(22): return show(st, v, t, sure(st, t), T(19), 2.2, h, y0=1292)
    if t < T(24): return show(st, v, t, s('SOME CALLER', 'BUY NOW!! 100X', 820, G.ROSE, size=112), T(22), -3., h, y0=1322)
    if t < T(26): return show(st, v, t, s('SOME CALLER', 'BUY NOW!! 100X', 820, G.GREY, size=112, foot='no reply since', ink='8a90a6'), T(24) - .6, -3., h, y0=1356)
    if t < T(30): return show(st, v, t, s('MANDY, THE NEXT DAY', 'RED FLAG', 820, G.ROSE, right='an example', size=128, foot='hits and misses stay on the record'), 16.50, 2.2, h, y0=1300)
    return show(st, v, t, label(st, 'JOIN WITH MY LINK', LOGO, 'ALTCOINIST', "the link is in this post", foot='open to everyone. it is a referral link. not financial advice'), T(30), -2.2, h, y0=1330)


def picture(st, t):
    k = shot(t); pl = PLACE[k[0]]; h = G.hand(t, AMP[pl], SEED[k]); w = G.whip(t, WHIP); z = 1.03 + .012 * math.sin(t * .5) + (.08 if k in NEAR else 0.); up = (2.0 if k in NEAR else 1.9) if pl == 'new' else 0.
    s = place(pl, t, h[0] + w[0], h[1] + w[1] - up, h[2], z); ev = 1.
    if t < T(4) or pl == 'van': ev = 1 + (.5 * math.exp(-(t - T(4)) / .16) if t >= T(4) else 0)
    S = light(pl, t); s = s * ev; S = dict(S, key=(S['key'][0], S['key'][1] * ev ** .8, S['key'][2])); v = C.film(st, G.put_her(st, t, s, S, h, w, WHIP), t, day=pl != 'new' or lamps(t)[2] > .5); v = G.speed(v, t, WHIP); v = papers(st, v, t, k, h); return C.words(st, v, t, CUTS)

"""Mandy in THE FASTEST HAND (case 010): the score that ../mandy-3d/perform.py plays. The music is the one of the page, 76 to the minute: a beat is .789 s, and every cut falls on one (g: the picture nearest to it, 30 a second).
    NXV_WORK=… BENCH=<folder of the poses of this film> NXV_VO=vo python3 acting.py takes · gen SHOT [i n] · tex SHOT [i n] · poses (then lashes, skin and jaw) · sync"""
import os, sys
D = os.path.dirname(os.path.abspath(__file__)); K = f'{D}/../mandy-3d'; sys.path[:0] = [D, K]; os.environ.setdefault('NXV_VO', D + '/vo'); OUT = os.environ.get('BENCH', D)
B = 60 / 76; g = lambda n: round(n * B * 30) / 30
LOSE = "It loses most of the time and keeps going, because it never gets tired. You don't have to run."
# line: recording, its text, second of the film − second of the recording, the part that is used
VO = {'low': ('6a3a9466', 'Low lights, slow bass, nothing to worry about.', .62, (.04, 2.68)),
      'buy': ('buy2', 'How many did you buy?', g(16) + .05, (.06, 1.10)), 'keep': ('keep1', 'And how many did you keep?', g(22) + .06, (.05, 1.06)), 'name': ('name2', 'Did you ever read a name?', g(28) + .04, (.05, 1.20)),
      'found': ('9af218b9', "Here's what I found. The details are on the screen.", g(42) + .14, (.05, .90)), 'run': ('7639922e', LOSE, 37.80, (2.62, 5.32)),
      'owner': ('owner2', 'Who owns you?', g(56) + .10, (.05, .80)), 'closed': ('closed1', 'Case closed.', g(66) + .34, (.06, .78))}
COLDER = dict(smirk=.10, browR=.0)
SHOTS = {
    # the lamp strikes at .39 and finds her with her head down; she lifts it with the first words, and at the end one eye shuts with the corner of the mouth already up, as she did on the site
    'f1': dict(a=0, b=g(5), seed=61, still=.50, say=[('low', 'neutral:.6,contempt:.4', 1, .95)], idle=('neutral', 0), breath=[.30],
               head=[(-.5, 14, -6, -4), (.42, 14, -6, -4), (1.05, 1, -2, 0), (1.9, 2, 3, -2), (2.5, -1, 4, -3), (3.1, 0, -3, 1), (3.34, -3, -3, 0), (3.62, 3.6, -2, 4), (4.2, 1, -2, 4)], nod=[(1.36, 1.8), (2.95, 2.4)],
               look=[(-.5, 0, -13), (.80, 0, 0)], feel=[(-1, dict(lid=.45, smirk=.2), .2), (.78, dict(lid=0, smirk=.30), .28), (2.35, dict(smirk=.60, arch=.55), .35), (3.10, dict(smirk=1.05, smile=.22, squint=.25, arch=.2), .30)], blink=[.80], wink=(3.40, .13)),
    # three questions. She does not move more than she has to
    'f4': dict(a=g(16), b=g(18), seed=62, still=.62, say=[('buy', 'neutral:.5,contempt:.5', 0, .95)], idle=('neutral', 1), breath=[], stare=True,
               head=[(12, 3, 3, -2), (12.75, 3, 3, -2), (13.3, 1, 0, 0), (13.75, 4, -2, 2), (14.5, 4, -2, 2)], nod=[(13.42, 2.4)], look=[(12, 0, 0)], feel=[(11, dict(squint=.20, smirk=.10), .2), (13.35, dict(arch=.55, squint=.10), .25)], blink=[]),
    'f6': dict(a=g(22), b=g(24), seed=63, still=.62, say=[('keep', 'neutral:.5,contempt:.5', 1, .95)], idle=('neutral', 2), breath=[], stare=True,
               head=[(16.8, 0, -4, 3), (17.5, 0, -4, 3), (18.1, 4, -1, 1), (18.5, 6, 1, 0), (19.2, 6, 1, 0)], nod=[(18.22, 2.6)], look=[(16.8, 0, 0)], feel=[(16, dict(squint=.28, arch=.15), .2), (18.05, dict(squint=.42, frown=.18, arch=0), .28)], blink=[]),
    'f8': dict(a=g(28), b=g(30), seed=64, still=.60, say=[('name', 'neutral:.5,contempt:.5', 2, .95)], idle=('neutral', 3), breath=[], stare=True,
               head=[(21.5, 4, 5, -4), (22.3, 4, 5, -4), (22.9, 1, 1, -1), (23.3, 5, -3, 3), (24, 5, -3, 3)], nod=[(23.05, 2.4)], look=[(21.5, 10, -7), (22.42, 0, 0)], feel=[(21, dict(squint=.2, smirk=.2), .2), (22.95, dict(squint=.40, sneer=.25, smirk=.1), .30)], blink=[22.44]),
    # "That one, too." She says nothing: one brow goes up, the chin comes down, and she does not blink
    'f12': dict(a=g(40), b=g(42), seed=65, still=.70, mum=1, stare=True, idle=('neutral', 2), breath=[32.9],
                head=[(31, 0, -2, 0), (31.75, 0, -2, 0), (32.35, -3, -4, 5), (33.0, 4, -3, 5), (33.6, 4, -3, 5)], look=[(31, 0, 0)], feel=[(30, dict(squint=.1), .2), (31.80, dict(arch=1.0, press=.25), .28), (32.45, dict(arch=.95, squint=.50, frown=.15, press=.45), .40)], blink=[]),
    # behind the loupe
    'f13': dict(a=g(42), b=g(45), seed=66, still=.55, say=[('found', 'neutral:.5,contempt:.5', 1, .95)], idle=('neutral', 0), breath=[], stare=True,
                head=[(32.5, 2, -3, -3), (33.4, 2, -3, -3), (34.0, 3, 1, 2), (34.6, 6, 4, 3), (35.6, 6, 4, 3)], look=[(32.5, 0, 0), (34.50, -8, -12)], feel=[(32, dict(squint=.1, smirk=.2), .2), (33.95, dict(smirk=.6, arch=.30), .3)], blink=[34.52]),
    # she tells you the part that matters. Not to him: to you
    'f14': dict(a=g(52), b=g(56), seed=67, still=.50, say=[('run', 'neutral:.6,contempt:.4', 2, .95)], idle=('neutral', 1), breath=[42.02],
                head=[(40.4, 2, 7, 2), (41.1, 2, 7, 2), (41.7, 4, 2, 1), (42.25, 0, -3, 2), (42.8, 3, -5, 4), (43.3, 4, -4, 5), (44.5, 3, -4, 5)], nod=[(41.62, 1.8), (42.86, 2.4)], look=[(40.4, -22, -2), (41.95, 0, 0)],
                feel=[(40, dict(squint=.35), .2), (41.98, dict(squint=.10, smirk=.35, arch=.35), .3), (43.15, dict(smirk=.75, arch=.45), .35)], blink=[41.97, 43.72]),
    # the only question she cannot answer for him
    'f15': dict(a=g(56), b=g(58), seed=68, still=.66, say=[('owner', 'neutral:.4,contempt:.6', 0, .95)], idle=('neutral', 2), breath=[], stare=True,
                head=[(43.6, 5, -2, 0), (44.3, 5, -2, 0), (44.9, 7, 0, -1), (46.4, 8, 1, -1)], nod=[(44.72, 2.0)], look=[(43.6, 0, 0)], feel=[(43, dict(squint=.35, frown=.22), .2), (45.05, dict(squint=.62, frown=.35, press=.35), .40)], blink=[]),
    # it is over: two words, two fingers to the brim, and the lamp goes out on her eyes
    'f18': dict(a=g(66), b=g(70), seed=69, still=.50, say=[('closed', 'neutral:.6,contempt:.4', 1, .95)], idle=('neutral', 3), breath=[53.35],
                head=[(51.4, 6, 4, -2), (52.2, 6, 4, -2), (52.65, 1, 0, 1), (53.2, 1, -2, 2), (53.75, 1, -3, 2), (54.25, 11, -3, -2), (55.6, 12, -3, -2)], nod=[(52.95, 2.6)], look=[(51.4, 4, -13), (52.28, 0, 0)],
                feel=[(51, dict(lid=.15), .2), (52.30, dict(lid=0, smirk=.2), .25), (53.25, dict(smirk=.75, arch=.35), .35), (54.20, dict(smirk=.95, squint=.30, arch=.2), .30)], blink=[52.30, 53.55])}
for S in SHOTS.values(): S.update(rig='W', mum=S.get('mum', 0), seal=float(os.environ.get('SEAL', 1)))


def main(a):
    import subprocess, numpy as np, face; from perform import play, frame, take; from face import Face, W, Image; cmd = a[0]; i, n = (int(a[-2]), int(a[-1])) if len(a) > 3 and a[-1].isdigit() else (0, 1); ks = [k for k in a[1:] if k in SHOTS] or list(SHOTS)
    P = lambda k: play(SHOTS[k], VO); N = lambda k: int(round((SHOTS[k]['b'] - SHOTS[k]['a']) * 60)) + 1
    if cmd == 'takes': [take(VO[q[0]][0], q[1], q[2]) for k in ks for q in SHOTS[k].get('say', [])]; [take('silence', *SHOTS[k].get('idle', ('neutral', 0))) for k in ks]
    if cmd == 'gen':                                                               # 30 pictures a second: only the odd ones of the 60 are made, the film asks for no other
        L = Face('W'); o = {}
        for k, f in [(k, f) for k in ks for f in range(1, N(k), 2)][i::n]:
            p = f'{W}/raw/{k}/{f:04d}.png'; os.makedirs(os.path.dirname(p), exist_ok=True)
            if not os.path.exists(p): o[k] = o.get(k) or P(k); im = L.frame(frame(o[k], f)); np.save(p[:-4] + '.npy', L.pts.astype(np.float32)); Image.fromarray((im * 255 + .5).astype(np.uint8)).save(p + '.tmp', 'PNG', compress_level=2); os.rename(p + '.tmp', p)
    if cmd == 'tex':
        for k in ks[i::n]: os.makedirs(f'{W}/tex/{k}', exist_ok=True); [open(f'{W}/tex/{k}/{f:04d}.jpg', 'ab').close() for f in range(0, N(k), 2)]; face.tex(k, 'W', N(k), play=P(k), t0=SHOTS[k]['a'])                   # the even ones are never shown
    if cmd == 'poses':
        os.makedirs(OUT, exist_ok=True); face.poses({k: ('W', SHOTS[k]['a'], P(k)) for k in ks}, OUT); [subprocess.run([sys.executable, f'{K}/{c[0]}', *c[1:]], check=True, env={**os.environ, 'BENCH': OUT, 'SITE_OV': OUT}) for c in (('lash.py',), ('skin.py', 'grid', *ks), ('jaw.py', *ks))]
    if cmd == 'sync': sys.modules['acting'] = sys.modules['__main__']; import sync; print('OK' if all([sync.check(k) for k in ks if SHOTS[k].get('say')]) else 'LOOK AGAIN')


if __name__ == '__main__': main(sys.argv[1:])

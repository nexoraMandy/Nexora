"""The bad cop: the detective of the MANDY FILES in GOOD COP, BAD COP. The score that ../mandy-3d/perform.py plays. 120 to the minute: a beat is half a second = 15 pictures; every cut, every squeak and the word that matters fall on one.
The suspect is in front of her, low, a little to the right of the picture: WH is where her eyes go to look at it. When nothing makes sense any more, she looks at you.
    NXV_WORK=… BENCH=<folder of the poses of this film> NXV_VO=vo python3 acting.py takes · gen SHOT [i n] · tex SHOT [i n] · poses (then lashes, skin and jaw) · sync"""
import os, sys
D = os.path.dirname(os.path.abspath(__file__)); K = f'{D}/../mandy-3d'; sys.path[:0] = [D, K]; os.environ.setdefault('NXV_VO', D + '/vo'); OUT = os.environ.get('BENCH', D)
HARD, ODD = 'neutral:.6,contempt:.4', 'neutral:.5,contempt:.5'; WH, CO = (7, -15), (-16, -15)                      # the whale; and his lawyer
HANG = "You're getting the hang of this. Should I be worried?"
# line: recording, its text, second of the film − second of the recording, the part that is used
VO = {'talk': ('talk1', 'Talk.', 2.44, (.0, .74)), 'dump': ('dump1', 'Where were you during the dump?', 5.50, (.03, 1.45)), 'again': ('a3a98528', "Doesn't add up. Try again.", 9.45, (.0, 1.48)), 'copy': ('43a7180f', 'Same name, another address. A copy.', 15.31, (1.48, 2.30)),
      'back': ('9b9db65d', "Back already? Let's find something interesting.", 25.36, (.03, .76)), 'hang': ('f83ab376', HANG, 28.10, (.0, 2.95))}
SHOTS = {
    # one word
    'f1': dict(a=2., b=3.5, seed=201, still=.62, say=[('talk', HARD, 1, .95)], head=[(1, 3, 2, -2), (2.05, 3, 2, -2), (2.5, 1, -2, 1), (3.0, 3, -2, 2), (3.8, 3, -2, 2)], nod=[(2.54, 2.6)], look=[(1, *WH)],
               feel=[(1, dict(squint=.25), .2), (2.45, dict(squint=.45, press=.2), .2)], blink=[2.14]),
    # closer. It is a fair question
    'f2': dict(a=5., b=7.5, seed=202, still=.58, say=[('dump', HARD, 0, .95)], head=[(4, 3, 4, -3), (5.3, 3, 4, -3), (5.9, 1, 0, 0), (6.5, 3, -2, 2), (7.1, 2, -3, 3), (7.8, 2, -3, 3)], nod=[(5.68, 1.6), (6.50, 2.6)], look=[(4, *WH), (7.16, *WH), (7.24, 0, 0)],
               feel=[(4, dict(squint=.22, arch=.2), .2), (6.4, dict(squint=.42, smirk=.15), .25), (7.16, dict(squint=.10, arch=.75, press=.2), .2)], blink=[5.20, 7.20]),
    # swimming. Right
    'f3': dict(a=9., b=11., seed=203, still=.66, say=[('again', HARD, 2, .95)], head=[(8, 2, 0, 0), (9.3, 2, 0, 0), (9.85, 1, 3, -2), (10.5, 2, -2, 2), (11.3, 2, -2, 2)], nod=[(9.98, 2.0), (10.46, 2.0)], look=[(8, 0, 0), (9.30, 0, 0), (9.38, *WH)],
               feel=[(8, dict(squint=.40), .1), (9.9, dict(squint=.20, arch=.55), .25), (10.5, dict(squint=.45, smirk=.25), .25)], blink=[9.34]),
    # there are two of them now. The eyes go from one to the other, and then to you
    'f4': dict(a=15.5, b=18., seed=204, still=.62, say=[('copy', ODD, 1, .95)], head=[(14, 3, -2, 0), (15.9, 3, -2, 0), (16.45, 3, 4, -2), (16.9, 2, 2, 0), (17.5, 1, 0, 3), (18.3, 1, 0, 3)], nod=[(17.02, 2.0)], look=[(14, *WH), (15.98, *WH), (16.07, *CO), (16.44, *CO), (16.52, *WH), (16.74, *WH), (16.82, *CO), (17.42, *CO), (17.50, 0, 0)],
               feel=[(14, dict(squint=.30), .2), (16.1, dict(squint=.05, arch=.45), .2), (16.9, dict(squint=.35, smirk=.25, arch=.2), .25), (17.5, dict(squint=.10, arch=.85, press=.3, smirk=0), .25)], blink=[16.03, 17.45]),
    # something went past
    'x1': dict(a=20.5, b=21., seed=205, still=.7, say=[], mum=1, head=[(19, 2, 5, -2), (20.55, 2, 5, -2), (20.85, 2, -7, 1), (21.2, 2, -7, 1)], look=[(19, -28, 0), (20.56, -28, 0), (20.80, 28, 4)], feel=[(19, dict(squint=.05, arch=.3), .1), (20.7, dict(open=.5, arch=.6), .15)], blink=[]),
    # and again. And again
    'x4': dict(a=23., b=24., seed=206, still=.7, say=[], mum=1, head=[(22, 2, -6, 0), (23.02, 2, -6, 0), (23.32, 2, 6, -2), (23.50, 2, 6, -2), (23.78, 1, -6, 2), (24.2, 1, -6, 2)], look=[(22, 28, 4), (23.02, 28, 4), (23.24, -28, 8), (23.50, -28, 8), (23.72, 26, 12)], feel=[(22, dict(squint=.10, press=.2), .1), (23.4, dict(squint=.35, press=.4), .2)], blink=[23.46]),
    # it lands on her hat. She does not give it the pleasure
    'f5': dict(a=24., b=26.5, seed=207, still=.72, say=[('back', HARD, 2, .8)], head=[(23, 1, -1, 0), (24.46, 1, -1, 0), (24.56, 5, -1, 1), (24.95, 2, 0, 2), (25.4, 2, 0, 2), (25.9, 2, -1, 3), (26.8, 2, -1, 3)], nod=[(25.72, 1.8)], look=[(23, 10, 12), (24.20, 4, 15), (24.52, 0, 0), (24.90, 0, 0), (25.00, 0, 20), (25.30, 0, 20), (25.38, 0, 0)],
               feel=[(23, dict(squint=.05, arch=.35), .1), (24.50, dict(squint=.5, press=.5), .06), (24.9, dict(squint=.30, press=.35), .3), (25.4, dict(squint=.40, arch=.25, press=0), .25), (26.1, dict(squint=.50, smirk=.15), .25)], blink=[24.51, 24.72]),
    # both of them, one above the other: the line between them is where the world changes
    's1': dict(a=26.5, b=31.5, seed=208, still=.58, say=[('hang', ODD, 0, .95)], head=[(25, 4, 0, 1), (27.2, 4, 0, 1), (27.9, 3, 3, -1), (28.7, 3, 0, 1), (29.4, 2, -1, 2), (29.95, 3, 2, 0), (30.5, 2, -2, 3), (31.0, 2, -2, 3), (31.8, 2, -2, 3)], nod=[(28.68, 2.2), (30.50, 2.4)], look=[(25, 0, -13), (29.55, 0, -13), (29.66, 0, 0), (30.00, 0, 0), (30.10, 0, -13), (30.90, 0, -13), (31.00, 0, 0)],
               feel=[(25, dict(squint=.30, press=.1), .1), (28.2, dict(squint=.18, arch=.35, smirk=.35), .3), (29.5, dict(squint=.10, arch=.75, press=.25, smirk=0), .3), (30.0, dict(squint=.15, arch=.5), .3), (30.95, dict(squint=.02, arch=.9, press=.35), .3)], blink=[27.60, 29.60, 30.95])}
for S in SHOTS.values(): S.update(rig='W', mum=S.get('mum', 0), stare=True, breath=S.get('breath', []), idle=('neutral', S['seed'] % 4), nod=S.get('nod', []), seal=float(os.environ.get('SEAL', 1)))


def main(a):
    import subprocess, numpy as np, face; from perform import play, frame, take; from face import Face, W, Image; cmd = a[0]; i, n = (int(a[-2]), int(a[-1])) if len(a) > 3 and a[-1].isdigit() else (0, 1); ks = [k for k in a[1:] if k in SHOTS] or list(SHOTS)
    P = lambda k: play(SHOTS[k], VO); N = lambda k: int(round((SHOTS[k]['b'] - SHOTS[k]['a']) * 60)) + 1
    if cmd == 'takes': [take(VO[q[0]][0], q[1], q[2]) for k in ks for q in SHOTS[k]['say']]; [take('silence', *SHOTS[k]['idle']) for k in ks]
    if cmd == 'gen':                                                               # 30 pictures a second: only the odd ones of the 60 are made
        L = Face('W'); o = {}
        for k, f in [(k, f) for k in ks for f in range(1, N(k), 2)][i::n]:
            p = f'{W}/raw/{k}/{f:04d}.png'; os.makedirs(os.path.dirname(p), exist_ok=True)
            if not os.path.exists(p): o[k] = o.get(k) or P(k); im = L.frame(frame(o[k], f)); np.save(p[:-4] + '.npy', L.pts.astype(np.float32)); Image.fromarray((im * 255 + .5).astype(np.uint8)).save(p + '.tmp', 'PNG', compress_level=2); os.rename(p + '.tmp', p)
    if cmd == 'tex':
        for k in ks[i::n]: os.makedirs(f'{W}/tex/{k}', exist_ok=True); [open(f'{W}/tex/{k}/{f:04d}.jpg', 'ab').close() for f in range(0, N(k), 2)]; face.tex(k, 'W', N(k), play=P(k), t0=SHOTS[k]['a'])
    if cmd == 'poses':
        os.makedirs(OUT, exist_ok=True); face.poses({k: ('W', SHOTS[k]['a'], P(k)) for k in ks}, OUT); [subprocess.run([sys.executable, f'{K}/{c[0]}', *c[1:]], check=True, env={**os.environ, 'BENCH': OUT, 'SITE_OV': OUT}) for c in (('lash.py',), ('skin.py', 'grid', *ks), ('jaw.py', *ks))]
    if cmd == 'sync': sys.modules['acting'] = sys.modules['__main__']; import sync; print('OK' if all([sync.check(k) for k in ks if SHOTS[k]['say']]) else 'LOOK AGAIN')


if __name__ == '__main__': main(sys.argv[1:])

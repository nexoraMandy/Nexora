"""Mandy in THE HOUSE: the score that ../mandy-3d/perform.py plays. The music is ours, 120 to the minute: a beat is half a second, 15 pictures, so every cut, every hand that goes up and the word that matters fall on one.
    NXV_WORK=… BENCH=<folder of the poses of this film> NXV_VO=vo python3 acting.py takes · gen SHOT [i n] · tex SHOT [i n] · poses (then lashes, skin and jaw) · sync"""
import os, sys
D = os.path.dirname(os.path.abspath(__file__)); K = f'{D}/../mandy-3d'; sys.path[:0] = [D, K]; os.environ.setdefault('NXV_VO', D + '/vo'); OUT = os.environ.get('BENCH', D)
B = .5; g = lambda n: n * B
# the letters of a line, when the machine that listens heard one of them late (here the first of "Everybody", .16 s): the right ones are kept with the voice
if os.environ.get('NXV_WORK') and os.path.isdir(os.environ['NXV_WORK'] + '/move'): import glob, shutil; [shutil.copy(p, os.environ['NXV_WORK'] + '/move/') for p in glob.glob(D + '/vo/*.letters.json')]
OPEN = 'So many hands in the air. Everybody wants this token. Then I followed the sleeves. The house was bidding against itself.'
# line: recording, its text, second of the film − second of the recording, the part that is used. One recording for the four lines: "wants" 3.50, "token" 4.00, "sleeves" 6.50, "house" 7.50
VO = {'many': ('open1', OPEN, .76, (.03, 1.66)), 'every': ('open1', OPEN, .94, (1.86, 3.72)), 'sleeves': ('open1', OPEN, 1.17, (4.04, 5.98)), 'house': ('open1', OPEN, 1.15, (6.12, 8.40))}
SHOTS = {
    # she watches the room go up, hand by hand; on "everybody" her eyes find you and one brow does not believe it
    'h1': dict(a=g(0), b=g(10), seed=81, still=.52, say=[('many', 'neutral:.6,contempt:.4', 0, .95), ('every', 'neutral:.4,contempt:.6', 1, .95)], idle=('neutral', 1), breath=[.52],
               head=[(-1, 1, 10, -3), (.4, 1, 10, -3), (1.35, 0, 5, -2), (2.1, 0, -3, 1), (2.75, 0, 0, 2), (3.4, -1, -2, 3), (4.1, 1.5, -3, 3), (6, 1.5, -3, 3)], nod=[(1.52, 1.6), (3.52, 1.2), (4.02, 1.8)],
               look=[(-1, 26, 4), (.55, 26, 4), (.95, 12, 6), (1.75, -20, 5), (2.52, 0, 0)],
               feel=[(-1, dict(lid=.10, squint=.36, smirk=.10), .2), (2.55, dict(squint=.12, arch=.72, smirk=.35), .28), (4.15, dict(squint=.30, smirk=.62, arch=.30), .35)], blink=[2.50]),
    # the eyes go down along a sleeve, from the hand to where it ends, and come back with the answer
    'h2': dict(a=g(10), b=g(14), seed=82, still=.60, say=[('sleeves', 'neutral:.6,contempt:.4', 0, .95)], idle=('neutral', 2), breath=[5.08], stare=True,
               head=[(4, -2, 5, -2), (5.0, -2, 5, -2), (5.75, 1, 1, 0), (6.35, 2, -4, 2), (6.9, 0, -2, 2), (8, 0, -2, 2)], nod=[(6.52, 1.6)],
               look=[(4, 20, 10), (5.15, 20, 10), (5.70, 8, 0), (6.20, -12, -9), (6.56, 0, 0)],
               feel=[(4, dict(lid=.06, squint=.36, smirk=.10), .2), (6.60, dict(lid=.0, squint=.30, arch=.30, smirk=.35), .28)], blink=[6.54]),
    # close, and nothing moves but the words. The hammer falls on half past nine: one eye shuts with it, the corner of the mouth up, the head a little lower
    'h3': dict(a=g(14), b=g(21), seed=83, still=.64, say=[('house', 'neutral:.5,contempt:.5', 1, .95)], idle=('neutral', 3), breath=[7.06], stare=True,
               head=[(6, 1, 2, -1), (7.0, 1, 2, -1), (7.6, -1, 0, 0), (8.2, 0, -1, 1), (8.95, 1.5, -2, 2), (9.30, -1, -2, 2), (9.52, 3, -2, 4), (10.1, .5, -2, 4), (11, .5, -2, 4)], nod=[(7.52, 1.6), (8.78, 1.6)], look=[(6, 0, 0)],
               feel=[(6, dict(squint=.34, frown=.10), .2), (8.65, dict(squint=.42, smirk=.30), .3), (9.22, dict(smirk=.85, arch=.25, squint=.25), .24), (9.50, dict(smirk=1.05, smile=.22, squint=.25, arch=.2), .25), (10.1, dict(smirk=.72, arch=.25), .4)], blink=[7.02], wink=(9.44, .13))}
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

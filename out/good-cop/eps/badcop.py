"""What the acting.py of every episode shares: the faces of the detective (../acting.py of the first film says more).
    NXV_WORK=… BENCH=<folder of the poses of this film> NXV_VO=… python3 acting.py takes · gen SHOT [i n] · tex SHOT [i n] · poses (then lashes, skin and jaw) · sync"""
import os, sys
D = os.path.dirname(os.path.abspath(__file__)); K = f'{D}/../../mandy-3d'; sys.path[:0] = [K]; HARD, ODD = 'neutral:.6,contempt:.4', 'neutral:.5,contempt:.5'


def dress(SHOTS):
    for S in SHOTS.values(): S.update(rig='W', mum=S.get('mum', 0), stare=True, breath=S.get('breath', []), idle=('neutral', S['seed'] % 4), nod=S.get('nod', []), seal=float(os.environ.get('SEAL', 1)))


def main(A, a):
    import subprocess, numpy as np, face; from perform import play, frame, take; from face import Face, W, Image; SHOTS, VO, OUT = A.SHOTS, A.VO, os.environ.get('BENCH', '.'); cmd = a[0]; i, n = (int(a[-2]), int(a[-1])) if len(a) > 3 and a[-1].isdigit() else (0, 1); ks = [k for k in a[1:] if k in SHOTS] or list(SHOTS)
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
    if cmd == 'sync': sys.modules['acting'] = A; import sync; print('OK' if all([sync.check(k) for k in ks if SHOTS[k]['say']]) else 'LOOK AGAIN')

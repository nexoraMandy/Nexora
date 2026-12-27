"""The screen test of the new face (27/12/2026): six seconds, one line she already had on record. Faces: faces.sh; the picture: test.html"""
import os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
# line: recording, its text, shift (second of the test - second of the recording), the part that is used
VO = {'names': ('42301682', "Names can be faked. Addresses can't.", 1.70, (.04, 2.30))}
SHOTS = {
    # the brim comes up and the eyes are already there. She says it, and does not need to say more
    'x1': dict(rig='T', a=0, b=6, seed=5, still=.55, say=[('names', 'neutral:.5,contempt:.5', 2, .92)], idle=('neutral', 0), breath=[1.05, 4.5],
               head=[(-.5, 8, -4, -2), (.35, 8, -4, -2), (1.15, 0, 0, 0), (2.0, 1, -2, 1), (2.9, -1, 4, -3), (3.9, 0, 5, -3), (4.7, 2, -7, 2), (6.2, 2, -7, 2)], nod=[(2.30, 2.2), (3.55, 3.2)],
               look=[(-.5, 0, -6), (.40, 0, 0), (4.35, -12, 1), (5.15, 0, 0)], feel=[(-1, dict(lid=.25), .2), (.45, dict(lid=0), .3), (3.95, dict(smirk=.85, browR=.45), .40)], blink=[1.35, 4.36])}


def main(a):
    import numpy as np, face; from perform import play, frame, take; from face import Face, W, Image; cmd, s = a[0], (a + [''])[1]; i, n = (int(a[2]), int(a[3])) if len(a) > 3 else (0, 1); P = lambda k: play(SHOTS[k], VO); N = lambda k: int(round((SHOTS[k]['b'] - SHOTS[k]['a']) * 60)) + 1
    if cmd == 'takes': [take(VO[q[0]][0], q[1], q[2]) for S in SHOTS.values() for q in S.get('say', [])]; [take('silence', *S.get('idle', ('neutral', 0))) for S in SHOTS.values()]
    if cmd == 'gen':
        os.makedirs(f'{W}/raw/{s}', exist_ok=True); L = Face(SHOTS[s]['rig']); o = P(s)
        for f in sorted({*range(0, N(s), int(os.environ.get('STEP', 1))), N(s) - 1})[i::n]:                    # STEP=2: every other frame is made, face.py works out the ones between
            p = f'{W}/raw/{s}/{f:04d}.png'
            if not os.path.exists(p): im = L.frame(frame(o, f)); np.save(p[:-4] + '.npy', L.pts.astype(np.float32)); Image.fromarray((im * 255 + .5).astype(np.uint8)).save(p + '.tmp', 'PNG', compress_level=2); os.rename(p + '.tmp', p)
    if cmd == 'tex': face.tex(s, SHOTS[s]['rig'], N(s), i, n)
    if cmd == 'poses': face.poses({k: (SHOTS[k]['rig'], SHOTS[k]['a'], P(k)) for k in SHOTS if not s or k in s.split(',')}, D)


if __name__ == '__main__': main(sys.argv[1:])

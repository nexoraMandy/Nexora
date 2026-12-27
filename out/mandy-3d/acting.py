"""The screen test of the new face (27/12/2026): six seconds, one line she already had on record. Faces: faces.sh; the picture: test.html"""
import os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
# line: recording, its text, shift (second of the test - second of the recording), the part that is used
VO = {'names': ('42301682', "Names can be faked. Addresses can't.", 1.70, (.04, 2.30))}
SHOTS = {
    # the brim comes up and the eyes are already there. She says it, looks away, comes back, and winks as she did on the site: the head goes up a little, dips, and the eye shuts on the way back, with the corner of the mouth already up
    'x1': dict(rig='T', a=0, b=7, seed=5, still=.55, say=[('names', 'neutral:.5,contempt:.5', 2, .92)], idle=('neutral', 0), breath=[1.05, 4.5],
               head=[(-.5, 8, -4, -2), (.35, 8, -4, -2), (1.15, 0, 0, 0), (2.0, 1, -2, 1), (2.9, -1, 4, -3), (3.9, 0, 5, -3), (4.7, 2, -7, 2), (5.22, -3, -4, -1), (5.66, 2.2, -2, 4), (6.05, -1.5, -3, 4), (7.2, -1, -2, 2)], nod=[(2.30, 2.2), (3.55, 3.2), (5.70, 1.6)],
               look=[(-.5, 0, -6), (.40, 0, 0), (4.35, -12, 1), (5.15, 0, 0)], feel=[(-1, dict(lid=.25), .2), (.45, dict(lid=0), .3), (3.95, dict(smirk=.85, browR=.45), .40), (5.10, dict(smirk=.95, browR=.35, smile=.20), .3), (5.55, dict(smirk=1.15, smile=.36, squint=.2), .3), (6.45, dict(smirk=.70, smile=.12, squint=0, browR=.2), .5)], blink=[1.35, 4.36], wink=(5.90, .16)),
    # eyes half shut, and nothing in the room gets past them: the eyes go first, the head follows, late; one side, then the other, then you (look_l, look_r and idle2 of the site)
    'scan': dict(rig='T', a=0, b=5.4, seed=7, mum=1, still=.45, idle=('neutral', 1), breath=[.5, 4.2],
                 head=[(-.5, -1, -1, 0), (.42, -1, -1, 0), (.95, 0, 9, 3), (1.9, 1, 12, 4), (2.65, 0, -2, 0), (3.2, 1, -12, -4), (4.0, 1, -13, -4), (4.75, -2, 0, 1), (5.6, -2, 0, 1)],
                 look=[(0, 0, 0), (.38, -27, -2), (1.05, -37, -4), (1.62, -29, -5), (2.16, 6, -2), (2.66, 27, -3), (3.22, 38, -4), (3.78, 30, -3), (4.36, 0, 0)],
                 feel=[(.25, dict(squint=.50, lid=.16, press=.15), .35), (4.42, dict(arch=.55, lid=.02, squint=.15, press=0, smirk=.40), .32)], blink=[2.18, 4.38]),
    # one brow up: she weighs what she was told. The chin goes back, the eyes go over you and come back to yours
    'brow': dict(rig='T', a=0, b=4.4, seed=13, mum=1, still=.45, idle=('neutral', 2), breath=[.4],
                 head=[(-.5, 1, -1, 0), (.45, 1, -1, 0), (1.05, -4, -3, 5), (2.5, -3.5, -2, 6), (3.5, -1.5, 0, 2), (4.6, -1.5, 0, 2)],
                 look=[(0, 0, 0), (1.32, 5, -8), (1.86, -6, -7), (2.36, 0, 0)], feel=[(.62, dict(arch=.95, press=.15, squint=.10), .30), (2.75, dict(arch=1., smirk=.55, press=0), .3), (3.70, dict(arch=.30, smirk=.40), .5)], blink=[.48, 2.34])}


def main(a):
    import numpy as np, face; from perform import play, frame, take; from face import Face, W, Image; cmd, s = a[0], (a + [''])[1]; i, n = (int(a[2]), int(a[3])) if len(a) > 3 else (0, 1); P = lambda k: play(SHOTS[k], VO); N = lambda k: int(round((SHOTS[k]['b'] - SHOTS[k]['a']) * 60)) + 1
    if cmd == 'takes': [take(VO[q[0]][0], q[1], q[2]) for S in SHOTS.values() for q in S.get('say', [])]; [take('silence', *S.get('idle', ('neutral', 0))) for S in SHOTS.values()]
    if cmd == 'gen':
        os.makedirs(f'{W}/raw/{s}', exist_ok=True); L = Face(SHOTS[s]['rig']); o = P(s)
        for f in sorted({*range(0, N(s), int(os.environ.get('STEP', 1))), N(s) - 1})[i::n]:                    # STEP=2: every other frame is made, face.py works out the ones between
            p = f'{W}/raw/{s}/{f:04d}.png'
            if not os.path.exists(p): im = L.frame(frame(o, f)); np.save(p[:-4] + '.npy', L.pts.astype(np.float32)); Image.fromarray((im * 255 + .5).astype(np.uint8)).save(p + '.tmp', 'PNG', compress_level=2); os.rename(p + '.tmp', p)
    if cmd == 'tex': face.tex(s, SHOTS[s]['rig'], N(s), i, n)
    if cmd == 'poses': face.poses({k: (SHOTS[k]['rig'], SHOTS[k]['a'], P(k)) for k in SHOTS if not s or k in s.split(',')}, D); import subprocess, sys; subprocess.run([sys.executable, f'{D}/lash.py'], check=True); subprocess.run([sys.executable, f'{D}/skin.py', 'grid'], env={**__import__('os').environ, 'BENCH': D}, check=True)                    # the lashes and the skin belong to the poses: made apart, they were once forgotten and floated off her eyes


if __name__ == '__main__': main(sys.argv[1:])

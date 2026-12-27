"""Mandy in 3D at the two ends of OPEN THE FILE: the score that ../../strings-attached/perform.py plays. k1: the first picture of the film, she is already talking to whoever watches. k2: the goodbye, two
fingers on the brim. Each take has a clock of its own.    source ENV; python3 acting.py takes · gen SHOT [i n] · tex SHOT [i n] · poses   (faces.sh does all of it)"""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); K = os.path.abspath(D + '/../../strings-attached'); sys.path[:0] = [K]
VO = {'open': ('eb57328c', "Open one and follow the money.", .10, (.02, 1.72)), 'hunt': ('d6749a09', "Happy hunting, detective.", 50.95, (.02, 1.52))}
SHOTS = {
    'k1': dict(rig='T', a=0, b=2.5, seed=21, still=.25, say=[('open', 'neutral:.6,contempt:.4', 0, .98)], idle=('neutral', 1), breath=[-.2],
               head=[(-.5, 4, -5, -3), (.18, 1, -2, -1), (.62, 4, 2, 2), (1.05, 1, 1, 0), (1.5, 5, -2, 3), (2.0, 1, -1, 2), (2.6, 0, 0, 2)], nod=[(.24, 2.0), (1.40, 3.0)],
               look=[(-.5, -5, -4), (.06, 0, 0)], feel=[(-1, dict(lid=.20, smirk=.35), .2), (.20, dict(browR=.75, lid=.02, squint=.25), .22), (1.05, dict(browR=.30, squint=.60, smirk=.40), .30), (1.78, dict(smirk=1.0, squint=.50, smile=.22, browR=.5), .30)], blink=[1.90]),
    'k2': dict(rig='T', a=50, b=55.2, seed=33, still=.15, say=[('hunt', 'neutral:.6,contempt:.4', 1, .98)], idle=('neutral', 2), breath=[50.6, 53.4],
               head=[(49.5, 3, 9, 3), (50.45, 2, 7, 2), (50.95, 0, 0, 0), (51.5, 4, 2, 3), (52.2, 1, -1, 1), (52.75, 8, -2, 3), (53.2, 1, 0, -1), (54.2, 0, 2, 2), (56.5, 1, 3, 3)], nod=[(51.10, 2.2), (52.02, 2.6)],
               look=[(49.5, 8, -3), (50.62, 0, 0)], feel=[(49, dict(lid=.18, smirk=.30), .2), (50.75, dict(browR=.65, smirk=.50), .25), (51.75, dict(browR=.25, squint=.45, smirk=.80, smile=.15), .30), (52.70, dict(smirk=1.05, smile=.28, squint=.60), .30), (54.4, dict(smirk=.85, smile=.15, squint=.35, browR=.45), .40)], blink=[50.58, 53.02])}


def main(a):
    import numpy as np, face; from perform import play, frame, take; from face import Face, W, Image; cmd, s = a[0], (a + [''])[1]; i, n = (int(a[2]), int(a[3])) if len(a) > 3 else (0, 1); P = lambda k: play(SHOTS[k], VO); N = lambda k: int(round((SHOTS[k]['b'] - SHOTS[k]['a']) * 60)) + 1
    if cmd == 'takes': [take(VO[q[0]][0], q[1], q[2]) for S in SHOTS.values() for q in S.get('say', [])]; [take('silence', *S.get('idle', ('neutral', 0))) for S in SHOTS.values()]
    if cmd == 'gen':
        os.makedirs(f'{W}/raw/{s}', exist_ok=True); L = Face(SHOTS[s]['rig']); o = P(s)
        for f in range(N(s))[i::n]:
            p = f'{W}/raw/{s}/{f:04d}.png'
            if not os.path.exists(p): im = L.frame(frame(o, f)); np.save(p[:-4] + '.npy', L.pts.astype(np.float32)); Image.fromarray((im * 255 + .5).astype(np.uint8)).save(p + '.tmp', 'PNG', compress_level=2); os.rename(p + '.tmp', p)
    if cmd == 'tex': face.tex(s, SHOTS[s]['rig'], N(s), i, n)
    if cmd == 'poses': face.poses({k: (SHOTS[k]['rig'], SHOTS[k]['a'], P(k)) for k in SHOTS if not s or k in s.split(',')}, D)


if __name__ == '__main__': main(sys.argv[1:])

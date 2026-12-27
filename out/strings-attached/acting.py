"""The performance in STRINGS ATTACHED (case 013): the score that perform.py plays. What she looks at, what she feels, what she says; the body does the rest.
120 to the minute: a beat is half a second, a bar is 2 s, and every cut falls on a bar or a beat.
    python3 acting.py takes · gen SHOT [i n] · tex SHOT [i n] · poses        (after gen: poses also writes where the pupils are, iris.json)"""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); BR = 2.0; b_ = lambda bar, beat=0: bar * BR + beat * BR / 4
# line: recording, its text, shift (second of the film − second of the recording), the part that is used
ROBOT = "Robot mode: small, sharp moves, exactly on the beat. Precision is the dance."
VO = {'robot': ('28005465', ROBOT, .95, (.02, .92)),
      'money': ('eb57328c', "Open one and follow the money.", 11.80, (.80, 1.70)),
      'names': ('42301682', "Names can be faked. Addresses can't.", 52.55, (.04, 2.30)),
      'there': ('d27fdb2e', "There you are.", 58.65, (.02, .78))}
# said while she is not in the picture
OFF = {'moves': ('28005465', ROBOT, .95, (1.00, 5.40))}
SHOTS = {
    # half asleep in the smoke. A string beside her face is plucked: the eyes find it, and climb it
    'm1': dict(rig='T', a=b_(0), b=b_(1), seed=3, say=[('robot', 'neutral:.5,contempt:.5', 1, .92)], idle=('neutral', 1), breath=[.62],
               head=[(-.5, 5, -7, -3), (.30, 4, -6, -3), (.75, -2, 6, 3), (1.35, -1, 4, 5), (2.0, 1, 1, 3), (2.6, 1, 0, 2)], nod=[(1.18, 2.4)],
               look=[(-.5, 0, -2), (.26, -20, 4), (.62, -17, 13), (1.02, 0, 0)], feel=[(-1, dict(lid=.32, smirk=.25), .2), (.24, dict(lid=0, browR=.9, browL=.35, open=.35), .16), (.98, dict(browR=.45, browL=0, open=0, smirk=.95, squint=.55, smile=.16), .40)], blink=[.95]),
    # across the table from the robot
    'm2': dict(rig='T', a=b_(6), b=b_(7), seed=8, still=.35, say=[('money', 'neutral:.6,contempt:.4', 0, .95)], idle=('neutral', 2), breath=[12.05],
               head=[(11.5, 6, 6, 3), (12.3, 2, 2, 1), (13.0, 4, -1, 2), (13.55, -3, 5, -2), (14.0, -6, 8, -3), (14.6, -6, 8, -3)], nod=[(13.10, 2.8)],
               look=[(11.5, 3, -3), (12.28, 0, 0), (13.46, -9, 14)], feel=[(11, dict(lid=.18, frown=.35, squint=.35), .2), (12.55, dict(browR=.65, squint=.55, smirk=.35), .3), (13.44, dict(browR=1.0, browL=.45, squint=.1, frown=.1, lid=0), .22)], blink=[12.22]),
    # ninety-seven of them bought it. She does not say anything
    'm3': dict(rig='T', a=b_(18), b=b_(19), seed=14, still=.5, mum=1, idle=('sad:.5,neutral:.5', 1), breath=[36.35],
               head=[(35.5, 1, -4, -1), (36.45, 6, -8, -4), (36.9, 7, -8, -4), (37.5, 1, 1, 1), (38.2, 0, 2, 1)], look=[(35.5, 0, 0), (36.40, 6, -14), (37.22, 0, 0)],
               feel=[(35, dict(frown=.35, lid=.05), .2), (36.38, dict(lid=.32, frown=.65, press=.55, browL=.3), .40), (37.20, dict(lid=.10, squint=.95, frown=.85, press=.35, browL=0), .30)], blink=[36.98]),
    # the thread between two gloved fingers
    'm4': dict(rig='T', a=b_(26), b=b_(28), seed=5, say=[('names', 'neutral:.6,contempt:.4', 2, .92)], idle=('neutral', 3), breath=[52.15, 55.05],
               head=[(51.5, 3, -6, -3), (52.7, 0, -2, 2), (53.4, 2, 3, -3), (54.0, -1, 4, 2), (54.45, 4, 1, 4), (55.1, 3, 0, 4), (55.55, -5, 6, -1), (56.0, -8, 9, -3), (56.5, -8, 9, -3)], nod=[(53.30, 2.4), (54.40, 3.6)],
               look=[(51.5, -8, -7), (52.42, 0, 0), (55.42, -11, 14)], feel=[(51, dict(lid=.15, smirk=.3), .2), (53.05, dict(browR=.9, squint=.25), .25), (53.75, dict(browR=.25, squint=.75, smirk=.45, frown=.30), .30), (54.75, dict(smirk=1.05, squint=.5, smile=.18), .35), (55.40, dict(smirk=.1, smile=0, squint=0, browR=.9, browL=.6, open=.45, frown=0), .22)], blink=[52.40, 54.95]),
    # she has found the balcony
    'm5': dict(rig='T', a=b_(29), b=b_(30), seed=17, still=.6, say=[('there', 'neutral:.4,contempt:.6', 0, .95)], idle=('neutral', 0), breath=[58.12], stare=1,
               head=[(57.5, -4, 5, -2), (58.3, -9, 5, -2), (59.0, -7, 3, 1), (59.4, -8, 2, 3), (60.2, -9, 2, 3)], nod=[(59.12, 1.6)], look=[(57.5, -6, 9), (58.22, 0, 14)],
               feel=[(57, dict(open=.4, browR=.8, browL=.5), .2), (58.35, dict(open=.05, browR=.5, browL=.1, squint=.55, smirk=.30), .35), (59.35, dict(smirk=1.0, squint=.8, browR=.4), .35)], blink=[58.05])}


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

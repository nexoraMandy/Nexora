"""The new Mandy in the two shots of the opening of MANDY FILES (28/12/2026). The scores are the ones of ../../mandy-intro/faces.py, so the acting is the one the owner chose; ../site/acting.py's colder() is all that changes.
    NXV_WORK=… SITE_OV=<folder of poses of its own> python3 acting.py takes · gen open match [i n] · tex open match [i n] · poses
Seconds of the clip = seconds of the music (76 to the minute). Both end in the pose of her desk on the page (HEAD, BASE of ../site/acting.py)."""
import os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [f'{D}/../site', f'{D}/..']
import numpy as np, acting as A
from acting import BASE, N3, colder
def feel(F, d): return [(-5, {**BASE, **colder(F[0][1])}, .1), *[(t, {**BASE, **colder(q)}, s) for t, q, s in F[1:]], (d - 1.0, {**{k: 0 for x in F for k in x[1]}, **BASE}, .45)]
head = lambda H, d: [*[(t, x - 2.5, *r) for t, x, *r in H], N3(d - .60), N3(d)]
SHOTS = {
    # in the dark with her head down, the hat over her eyes; she lifts it as the last letters come, and at 4.74 the lamp finds her looking at you; a wink at 5.62
    'open': dict(rig='W', mum=1, a=0., b=7.4, seed=301, still=.45, idle=('neutral', 1), stare=True, breath=[.35, 3.55],
                 head=head([(0, 15, -5, -5), (1.5, 14, -2, -3), (2.9, 15.5, -5, -5), (3.75, 15, -4, -4), (4.70, -1.0, -3.5, -1.0), (5.3, 2.5, -2, 3), (6.1, 1.5, -3.5, 1)], 7.4),
                 look=[(0, 0, -12), (3.9, 0, -9), (4.52, 0, 0)],
                 feel=feel([(0, dict(lid=.75, smirk=.35, browR=.1)), (3.8, dict(lid=.95, smirk=.4, browR=.1), .3), (4.50, dict(lid=.0, squint=.30, smirk=.55, browR=.45), .22), (5.25, dict(smirk=1.05, smile=.14, squint=.38, browR=.9), .35)], 7.4), wink=(5.62, .15)),
    # a match lights her mouth; her eyes come up over the flame, she blows it out (3.10); the lamp at 6.32
    'match': dict(rig='W', mum=1, a=0., b=8.0, seed=307, still=.40, idle=('neutral', 2), stare=True, breath=[2.35, 5.2],
                  head=head([(0, 9, -3, -3), (.9, 9.5, 1, -2), (1.7, 8, 0, -4), (2.35, 3, -1, -3), (2.95, 3, 2, -4), (3.15, 5.5, 3, -4), (3.6, 7, 0, -3), (5.2, 9, -4, -2), (6.25, 0, -3, 0), (6.9, 2.5, -2, 2)], 8.0),
                  look=[(0, -9, -14), (1.72, 0, 0), (2.80, -8, -13), (3.8, 0, -6), (6.10, 0, 0)],
                  feel=feel([(0, dict(lid=.50, smirk=.25, browR=.15)), (1.70, dict(lid=.10, squint=.34, smirk=.75, browR=.6), .25), (2.72, dict(lid=.28, smirk=.0, press=-1.1, open=.50, browR=.35), .22), (3.45, dict(lid=.35, smirk=.8, open=0, press=0), .3), (6.02, dict(lid=.0, squint=.30, smirk=.6, browR=.5), .25), (6.75, dict(smirk=1.0, smile=.12, squint=.36, browR=.85), .35)], 8.0), blink=[1.70, 6.02])}


def score(k):
    """tied at its end to the pose of the desk"""
    from perform import play, sm
    o = play(SHOTS[k], {}); n = play(dict(rig='W', a=0., b=1., seed=1, still=1., stare=True, head=[N3(-1)], look=[(0, 0, 0)], feel=[(-5, BASE, .1)], breath=[-9], idle=('neutral', 0)), {}); t = np.arange(len(o['dp'])) / 60; e = t[-1]; w = 1 - sm(t, e - .6, e - .08)
    for q, v in o.items(): z = {'br': 0, 'by': 0, 'bz': 0, 'bx': 0, 'talk': 0}.get(q, n[q][30]); o[q] = (z + (v - z) * w.reshape(-1, *[1] * (v.ndim - 1))).astype(v.dtype)
    return o


A.SHOTS, A.LEN, A.score = SHOTS, {k: s['b'] for k, s in SHOTS.items()}, score
if __name__ == '__main__': A.main(sys.argv[1:])

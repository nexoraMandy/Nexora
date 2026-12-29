"""Mandy in THE SUITCASE (case 009): the score that ../mandy-3d/perform.py plays. The music is the one of the page, 76 to the minute: a beat is .789 s, and every cut falls on one (g: the picture nearest to it, 30 a second).
    NXV_WORK=… BENCH=<folder of the poses of this film> NXV_VO=vo python3 acting.py takes · gen SHOT [i n] · tex SHOT [i n] · poses (then lashes, skin and jaw) · sync"""
import os, sys
D = os.path.dirname(os.path.abspath(__file__)); K = f'{D}/../mandy-3d'; sys.path[:0] = [D, K]; os.environ.setdefault('NXV_VO', D + '/vo'); OUT = os.environ.get('BENCH', D)
B = 60 / 76; g = lambda n: round(n * B * 30) / 30
SAME, KNOW, REAL, AUD = 'Always the same amount, down to the last decimal. That is how I recognized the suitcase.', "I know the suitcase and the rooms it visits. I don't know who carries it.", 'The money you see in the pool is real. Wait a few minutes and look again.', 'Look at the audience. The same faces, every single night.'
# line: recording, its text, second of the film − second of the recording, the part that is used
VO = {'real': ('7b0b182b', REAL, g(5) + .10, (.05, 2.06)), 'wait': ('7b0b182b', REAL, g(8) + .25 - 2.29, (2.22, 3.86)), 'same': ('9f4636ae', SAME, g(18) + .25, (.02, 4.45)),
      'follow': ('eb57328c', 'Open one and follow the money.', g(24) + .28 - .83, (.785, 1.80)), 'aud': ('aud1', AUD, g(29) + .12, (.03, 3.66)), 'door': ('door1', 'And every one of them was paid at the door.', g(34) + .20, (.05, 1.92)),
      'names': ('42301682', "Names can be faked. Addresses can't.", g(41) + .12, (.03, 2.22)), 'never': ('d54c0ecc', 'The dev never sold. Not one cent.', g(49) + .20, (.03, 1.15)), 'had': ('had2', 'He never had to.', g(52) + .16, (.03, 1.0)),
      'know': ('23c2ee24', KNOW, g(57) + .20 - 2.65, (.03, 3.95)), 'closed': ('closed1', 'Case closed.', g(64) + .34, (.06, .78))}
SHOTS = {
    # she watches the show from her box; "look" is the word on which her eyes leave the stage and find you
    'c1': dict(a=g(8), b=g(11), seed=71, still=.52, say=[('wait', 'neutral:.5,contempt:.5', 1, .95)], idle=('neutral', 1), breath=[6.36],
               head=[(5.6, 3, 9, -2), (6.5, 3, 9, -2), (7.2, 2, 5, -1), (7.62, 1, -2, 2), (8.1, 4, -3, 3), (9, 4, -3, 3)], nod=[(6.95, 1.6), (7.74, 2.2)], look=[(5.6, 24, -3), (7.40, 0, 0)],
               feel=[(5, dict(squint=.32, smirk=.15), .2), (7.42, dict(squint=.10, smirk=.45, arch=.50), .28), (8.15, dict(smirk=.70, arch=.40, squint=.2), .3)], blink=[7.41]),
    # the suitcase goes past her: the eyes half shut follow it from one side to the other, the head comes after, as she did on the site
    'c2': dict(a=g(24), b=g(26), seed=72, still=.60, say=[('follow', 'neutral:.5,contempt:.5', 0, .95)], idle=('neutral', 2), breath=[], stare=True,
               head=[(18, 4, -9, -2), (18.9, 4, -9, -2), (19.6, 3, -2, 0), (20.3, 3, 9, 3), (21, 3, 10, 3)], nod=[(19.68, 1.8)], look=[(18, -26, -2), (19.05, -26, -2), (19.55, -8, -2), (20.10, 14, -1), (20.6, 24, -1)],
               feel=[(18, dict(lid=.10, squint=.36, smirk=.2), .2), (19.75, dict(lid=.08, squint=.34, smirk=.55, arch=.2), .35)], blink=[]),
    'c3': dict(a=g(41), b=g(44), seed=73, still=.58, say=[('names', 'neutral:.5,contempt:.5', 1, .95)], idle=('neutral', 3), breath=[], stare=True,
               head=[(31.6, 1, 4, -4), (32.5, 1, 4, -4), (33.05, 0, 2, -3), (33.6, 4, -2, 2), (34.3, 6, -3, 3), (35.2, 6, -3, 3)], nod=[(33.86, 1.6), (34.22, 2.6)], look=[(31.6, 14, -9), (32.44, 0, 0)],
               feel=[(31, dict(smirk=.25, arch=.2), .2), (32.95, dict(arch=.75, smirk=.35), .28), (33.70, dict(arch=.10, squint=.35, smirk=.2), .30), (34.35, dict(squint=.45, smirk=.55), .35)], blink=[32.46]),
    'c4': dict(a=g(49), b=g(51), seed=74, still=.66, say=[('never', 'neutral:.4,contempt:.6', 2, .95)], idle=('neutral', 0), breath=[], stare=True,
               head=[(38, 4, -4, 3), (38.7, 4, -4, 3), (39.3, 2, -2, 1), (39.75, 5, -1, 0), (40.6, 5, -1, 0)], nod=[(39.60, 2.4)], look=[(38, 0, 0)], feel=[(38, dict(squint=.15, arch=.15), .2), (39.45, dict(squint=.10, arch=.70, press=.15), .30)], blink=[]),
    'c5': dict(a=g(52), b=g(54), seed=75, still=.68, say=[('had', 'neutral:.4,contempt:.6', 1, .95)], idle=('neutral', 1), breath=[], stare=True,
               head=[(40.4, 6, 1, 0), (41.1, 6, 1, 0), (41.7, 7, 0, 1), (42.3, 9, -2, 3), (43, 9, -2, 3)], nod=[(41.56, 1.8)], look=[(40.4, 0, 0)], feel=[(40, dict(squint=.30, frown=.12), .2), (41.95, dict(squint=.52, smirk=.75, frown=.10), .45)], blink=[]),
    'c6': dict(a=g(57), b=g(60), seed=76, still=.56, say=[('know', 'neutral:.7,contempt:.3', 0, .95)], idle=('neutral', 2), breath=[46.55],
               head=[(44.3, 3, -3, 1), (45.0, 3, -3, 1), (45.6, 1, 1, -1), (46.1, 4, 3, -2), (46.9, 6, 6, -3), (47.8, 7, 8, -3)], nod=[(45.66, 1.8)], look=[(44.3, 0, 0), (46.62, 16, -10)], feel=[(44, dict(squint=.18), .2), (45.55, dict(arch=.30, squint=.15), .30), (46.35, dict(press=.35, squint=.35), .35)], blink=[46.63]),
    # two words; then one eye shuts with the corner of the mouth already up and the head a little lower. The harp plays
    'c7': dict(a=g(64), b=g(68), seed=77, still=.50, say=[('closed', 'neutral:.6,contempt:.4', 1, .95)], idle=('neutral', 3), breath=[53.1],
               head=[(49.6, 6, 4, -2), (50.4, 6, 4, -2), (50.85, 1, 0, 1), (51.4, 1, -2, 2), (51.85, -1, -3, 1), (52.16, 4.2, -2, 4), (52.8, 1.5, -2, 4), (54, 1.5, -2, 4)], nod=[(51.15, 2.6)], look=[(49.6, 4, -13), (50.48, 0, 0)],
               feel=[(49, dict(lid=.15), .2), (50.50, dict(lid=0, smirk=.2), .25), (51.45, dict(smirk=.85, arch=.35), .30), (51.90, dict(smirk=1.05, smile=.22, squint=.25, arch=.2), .30), (52.9, dict(smirk=.70, arch=.25), .4)], blink=[50.50], wink=(52.02, .13))}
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

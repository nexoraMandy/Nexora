"""Mandy in THE LAST SHOW (case 013, closed): the score that ../mandy-3d/perform.py plays. A waltz, 90 to the minute: a beat is 2/3 s = 20 pictures, a bar is two seconds, and every cut falls on a bar (b).
    NXV_WORK=… BENCH=<folder of the poses of this film> NXV_VO=vo python3 acting.py takes · gen SHOT [i n] · tex SHOT [i n] · poses (then lashes, skin and jaw) · sync · mouth"""
import os, sys
D = os.path.dirname(os.path.abspath(__file__)); K = f'{D}/../mandy-3d'; sys.path[:0] = [D, K]; os.environ.setdefault('NXV_VO', D + '/vo'); OUT = os.environ.get('BENCH', D)
import say
b = lambda n: 2. * n; S_ = say.SAID
# line: recording, its text, second of the film − second of the recording, the part that is used
VO = {'again': ('45002cee', 'Good to see you again, detective.', b(3) + .16, (.0, 1.44)), 'over': ('over1', S_['over'], b(4) + .32, (.05, 3.10)), 'shows': ('shows2', S_['shows'], b(8) + .34, (.05, 1.08)), 'found': ('9af218b9', "Here's what I found. The details are on the screen.", b(10) + .22, (.0, 1.30)),
      'fooled': ('fooled1', S_['fooled'], b(13) + .30, (.03, 2.82)), 'ticket': ('ticket2', S_['ticket'], b(16) + .42, (.05, 1.16)), 'one': ('one2', S_['one'], b(20) + .42, (.02, 1.98)), 'till': ('till2', S_['till'], b(25) + .36, (.06, 2.76)), 'hand': ('hand2', S_['hand'], b(27) + .30, (.03, 3.58)), 'closed': ('closed1', 'Case closed.', b(32) + .38, (.06, .78))}
SHOTS = {
    # the eyes half shut go round the empty theatre, as she did on the site; on "detective" they find you
    'l1': dict(a=b(3), b=b(4), seed=91, still=.55, say=[('again', 'neutral:.5,contempt:.5', 1, .95)], idle=('neutral', 1), breath=[], stare=True,
               head=[(5.4, 2, 9, -3), (6.05, 2, 9, -3), (6.55, 1, 5, -1), (7.0, 0, -1, 1), (7.4, 1, -3, 3), (8.2, 1, -3, 3)], nod=[(7.04, 2.0)], look=[(5.4, 24, -2), (6.10, 24, -2), (6.50, 11, -2), (6.84, 0, 0)],
               feel=[(5, dict(lid=.10, squint=.38, smirk=.15), .2), (6.84, dict(lid=.0, squint=.16, smirk=.60, arch=.35), .28)], blink=[]),
    'l2': dict(a=b(4), b=b(6), seed=92, still=.52, say=[('over', 'neutral:.6,contempt:.4', 0, .95)], idle=('neutral', 2), breath=[9.62],
               head=[(7.6, 1, -3, 2), (8.3, 1, -3, 2), (9.1, 0, 0, 0), (9.8, 1, 2, -1), (10.55, 1, 5, -2), (11.2, 1, 7, -3), (12.2, 1, 7, -3)], nod=[(9.16, 2.0), (11.02, 1.8)], look=[(7.6, 0, 0), (10.72, 15, -3), (11.42, 0, 0)],
               feel=[(7, dict(smirk=.45, squint=.15), .2), (9.05, dict(smirk=.1, squint=.12, press=.1), .28), (10.7, dict(arch=.45, smirk=.55, squint=.12), .35)], blink=[9.66, 11.40]),
    # one eyebrow up: a question that already knows the answer
    'l3': dict(a=b(8), b=b(9), seed=93, still=.64, say=[('shows', 'neutral:.5,contempt:.5', 2, .95)], idle=('neutral', 0), breath=[], stare=True,
               head=[(15.6, 2, 5, 3), (16.3, 2, 5, 3), (16.85, 0, 3, 5), (17.4, 1, 2, 5), (18.4, 1, 2, 5)], nod=[(16.88, 1.8)], look=[(15.6, -8, -5)], feel=[(15, dict(squint=.18, arch=.2), .2), (16.65, dict(squint=.12, arch=.85, smirk=.30), .28)], blink=[]),
    # what she admits she says to the floor; what she did about it she says to you
    'l4': dict(a=b(13), b=b(15), seed=94, still=.54, say=[('fooled', 'neutral:.7,contempt:.3', 0, .95)], idle=('neutral', 3), breath=[27.55],
               head=[(25.6, 1, -6, 1), (26.3, 1, -6, 1), (27.0, 4, -4, -1), (27.5, 4, -3, -1), (28.0, 0, 0, 1), (28.7, 0, 1, 2), (30.3, 1, 1, 3)], nod=[(27.02, 1.4), (28.16, 2.4)], look=[(25.6, 0, 0), (26.52, -12, -13), (27.72, 0, 0)],
               feel=[(25, dict(press=.10, squint=.12), .2), (26.9, dict(press=.30, squint=.25, frown=.10), .30), (27.75, dict(squint=.30, frown=.05, arch=.1), .30), (28.95, dict(squint=.44, smirk=.65), .45)], blink=[26.55, 27.70]),
    'l5': dict(a=b(25), b=b(27), seed=95, still=.60, say=[('till', 'neutral:.5,contempt:.5', 1, .95)], idle=('neutral', 1), breath=[], stare=True,
               head=[(49.6, 3, 4, -3), (50.3, 3, 4, -3), (50.95, 0, 2, -1), (51.7, 1, -1, 0), (52.3, 1, -2, 1), (52.95, 2, -2, 2), (54.3, 3, -2, 2)], nod=[(50.88, 1.6), (51.55, 1.6), (52.72, 2.4)], look=[(49.6, 4, -16), (50.5, 0, 0)],
               feel=[(49, dict(squint=.2), .2), (50.9, dict(arch=.35, squint=.15), .28), (52.05, dict(squint=.35, arch=.05, press=.1), .30), (52.95, dict(squint=.48, smirk=.70), .40)], blink=[50.48]),
    # two words; one eye shuts with the corner of the mouth already up and the head a little lower. The harp plays, and the lamp goes out
    'l6': dict(a=b(32), b=b(34), seed=96, still=.50, say=[('closed', 'neutral:.6,contempt:.4', 1, .95)], idle=('neutral', 3), breath=[],
               head=[(63.5, 4, 4, -2), (64.3, 4, 4, -2), (64.8, 1, 0, 1), (65.4, 1, -2, 2), (65.86, -1, -3, 1), (66.16, 3.2, -2, 4), (66.8, 1.2, -2, 4), (68.2, 1.2, -2, 4)], nod=[(65.0, 2.4)], look=[(63.5, 4, -13), (64.46, 0, 0)],
               feel=[(63, dict(lid=.15), .2), (64.48, dict(lid=0, smirk=.2), .25), (65.45, dict(smirk=.85, arch=.35), .30), (65.90, dict(smirk=1.05, smile=.22, squint=.25, arch=.2), .30), (66.9, dict(smirk=.70, arch=.25), .4)], blink=[64.48], wink=(66.02, .13))}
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
    if cmd == 'mouth':                                                             # mouthlook.py with the lines of THIS film: on its own it reads the bench's, finds none and says OK
        sys.modules['acting'] = sys.modules['__main__']; import json, mouthlook as ml; J = json.load(open(f'{OUT}/poses.json')); bad = 0
        for k in ks: r = ml.look(k, J); no = [q for q, v in r.items() if v > ml.LIM[q]] + ['no line found'] * (r['travel'] == 0 and bool(SHOTS[k].get('say'))); bad += len(no); print(f'{k:4s}', '  '.join(f'{q} {v:.2f}' for q, v in r.items()), ' OK' if not no else f'  LOOK AGAIN: {no}')
        sys.exit(bad > 0)


if __name__ == '__main__': main(sys.argv[1:])

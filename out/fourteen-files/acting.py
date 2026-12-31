"""Mandy in FOURTEEN FILES (New Year's Eve, 2026): the score that ../mandy-3d/perform.py plays. A swing, 150 to the minute: a beat is .4 s = 12 pictures, a bar is 1.6 s.
Every line she says was recorded before for the page or for another film: this one cost nothing.
    NXV_WORK=… BENCH=<folder of the poses of this film> python3 acting.py takes · gen SHOT [i n] · tex SHOT [i n] · poses (then lashes, skin and jaw) · sync · mouth"""
import os, sys
D = os.path.dirname(os.path.abspath(__file__)); K = f'{D}/../mandy-3d'; sys.path[:0] = [D, K]; os.environ.setdefault('NXV_VO', D + '/../the-double/vo'); OUT = os.environ.get('BENCH', D)
# line: recording, its text, second of the film − second of the recording, the part that is used
VO = {'chair': ('cd19d397', 'I kept your chair. Look what happened while you were out.', 3.46, (.0, 2.95)), 'show': ('68026558', 'Let me show you.', 6.66, (.0, 1.05)),
      'strings': ('26a046cd', 'A full house, everybody buying. Then I looked up, and I saw the strings.', 51.36, (2.0, 4.65)),
      'closed': ('34e58a67', "Closed cases don't disappear. They wait for whoever wants to read.", 61.70, (.0, 4.05)),
      'year': ('0e37c441', 'Happy new year, detective. New calendar, same wallets.', 75.62, (.0, 3.5)),
      'yet': ('e8120a0e', 'Nothing under that name. Yet.', 81.92, (.0, 1.95))}
SHOTS = {
    # her eyes are on the little screen; they come up and find you; one glance back at it, and she shows it to you
    'g1': dict(a=3.2, b=8.0, seed=151, still=.52, say=[('chair', 'neutral:.5,contempt:.5', 1, .95), ('show', 'neutral:.5,contempt:.5', 0, .95)], idle=('neutral', 1), breath=[3.2], stare=True,
               head=[(2.6, 5, 7, -3), (3.5, 5, 7, -3), (4.15, 1, 2, 0), (4.9, 1, 0, 1), (5.6, 3, 4, -1), (6.2, 3, 4, -1), (6.85, 1, -1, 2), (7.5, 1, -2, 3), (8.3, 1, -2, 3)], nod=[(3.98, 2.2), (5.05, 1.8), (7.02, 2.0)],
               look=[(2.6, 12, -16), (3.62, 12, -16), (3.84, 0, 0), (5.02, 12, -14), (6.36, 12, -14), (6.60, 0, 0)],
               feel=[(2, dict(squint=.35, smirk=.10), .2), (3.8, dict(squint=.18, smirk=.55, arch=.25), .3), (5.1, dict(squint=.35, smirk=.30), .3), (6.6, dict(squint=.22, smirk=.75, arch=.45), .3)], blink=[3.70, 6.46]),
    # she looks up, along the strings
    'g2': dict(a=53.6, b=56.0, seed=152, still=.52, say=[('strings', 'neutral:.7,fear:.3', 0, .95)], idle=('neutral', 2), breath=[], stare=True,
               head=[(53.0, 3, 5, -1), (53.8, 3, 5, -1), (54.6, -7, 1, 1), (55.4, -8, -1, 2), (56.3, -8, -1, 2)], nod=[(55.02, 1.4)], look=[(53.0, 10, -14), (53.95, 10, -14), (54.35, -4, 17), (56.3, -4, 17)],
               feel=[(53, dict(squint=.35), .2), (54.3, dict(squint=.0, arch=.55, lid=0), .3), (55.3, dict(squint=.40, arch=.10, press=.25), .3)], blink=[54.10]),
    # behind the desk, with all of them in front of her
    'g3': dict(a=60.8, b=67.2, seed=153, still=.54, say=[('closed', 'neutral:.7,contempt:.3', 1, .95)], idle=('neutral', 1), breath=[61.2, 64.0],
               head=[(60.2, 6, 8, -2), (61.4, 6, 8, -2), (62.3, 5, -2, 0), (63.6, 5, -6, 1), (64.4, 2, 0, 1), (65.6, 1, 0, 2), (67.5, 1, 0, 2)], nod=[(62.42, 1.8), (64.62, 2.0), (65.50, 1.8)],
               look=[(60.2, 18, -17), (61.60, 6, -17), (62.30, -14, -17), (63.90, 0, 0)], feel=[(60, dict(squint=.15), .2), (63.9, dict(squint=.15, smirk=.35, arch=.2), .3), (65.8, dict(squint=.30, smirk=.55), .4)], blink=[61.55, 63.80]),
    # midnight has gone: two fingers to the brim (film.js), and the corner of the mouth
    'g4': dict(a=75.2, b=80.0, seed=154, still=.50, say=[('year', 'neutral:.5,contempt:.5', 0, .95)], idle=('neutral', 3), breath=[], stare=True,
               head=[(74.6, 1, 6, -2), (75.6, 1, 6, -2), (76.3, 0, 0, 1), (77.1, 1, 0, 2), (77.7, 2, 2, 0), (78.5, 1, -1, 2), (79.05, 3.0, -1, 3), (80.3, 2.0, -1, 3)], nod=[(76.38, 2.2), (77.42, 1.6), (78.50, 2.0)],
               look=[(74.6, 22, 7), (75.78, 22, 7), (76.00, 0, 0)], feel=[(74, dict(squint=.12, smirk=.2), .2), (76.1, dict(smirk=.50, arch=.35), .3), (78.2, dict(smirk=.70, squint=.28), .3), (79.2, dict(smirk=.95, smile=.12, squint=.30, arch=.2), .4)], blink=[75.88, 79.10]),
    # she reads the screen; "yet" is for you, and one eye shuts
    'g5': dict(a=81.6, b=84.8, seed=155, still=.50, say=[('yet', 'neutral:.5,contempt:.5', 1, .95)], idle=('neutral', 0), breath=[], stare=True,
               head=[(81.0, 5, 4, -1), (82.0, 5, 4, -1), (82.7, 4, 2, 0), (83.12, 1, 0, 1), (83.9, 1, 0, 1), (84.12, -.5, -1, 1), (84.40, 3.4, -1, 4), (85.1, 1.8, -1, 4)], nod=[(82.22, 1.6), (83.50, 2.0)],
               look=[(81.0, 8, -17), (83.02, 8, -17), (83.24, 0, 0)], feel=[(81, dict(squint=.35, press=.15), .2), (83.2, dict(squint=.20, smirk=.55, arch=.35), .25), (84.05, dict(smirk=.95, arch=.30), .2), (84.25, dict(smirk=1.05, smile=.25, squint=.25), .3)], blink=[83.12], wink=(84.26, .13)),
    # what is seen of her behind the desk while the cases go by: she watches them, and never says a word
    'g6': dict(a=100., b=104.8, seed=156, still=.45, say=[], idle=('neutral', 2), breath=[101.], stare=True, mum=1,
               head=[(99.4, 8, 5, -2), (101.0, 9, -3, 0), (102.4, 8, -6, 2), (103.6, 9, 2, 0), (105.1, 8, 5, -2)], look=[(99.4, 14, -18), (100.7, 2, -18), (101.8, -14, -18), (103.1, 0, -19), (104.2, 12, -18)],
               feel=[(99, dict(squint=.25, smirk=.15), .3), (102, dict(squint=.40, smirk=.45), .5), (104, dict(squint=.25, smirk=.20), .5)], blink=[100.68, 103.05])}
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
    if cmd == 'mouth':
        sys.modules['acting'] = sys.modules['__main__']; import json, mouthlook as ml; J = json.load(open(f'{OUT}/poses.json')); bad = 0
        for k in ks: r = ml.look(k, J); no = [q for q, v in r.items() if v > ml.LIM[q]] + ['no line found'] * (r['travel'] == 0 and bool(SHOTS[k].get('say'))); bad += len(no); print(f'{k:4s}', '  '.join(f'{q} {v:.2f}' for q, v in r.items()), ' OK' if not no else f'  LOOK AGAIN: {no}')
        sys.exit(bad > 0)


if __name__ == '__main__': main(sys.argv[1:])

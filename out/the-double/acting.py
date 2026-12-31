"""Mandy, and the one who looks like her, in THE DOUBLE (case 014): the score that ../mandy-3d/perform.py plays. A tango, 120 to the minute: a beat is half a second = 15 pictures, a bar is two seconds, and the film is the last seventy-two seconds of the year.
f… = Mandy; d… = the double, seen only in glass (doubles.js draws her, film.js hangs the picture in the mirrors, the other way round).
    NXV_WORK=… BENCH=<folder of the poses of this film> NXV_VO=vo python3 acting.py takes · gen SHOT [i n] · tex SHOT [i n] · poses (then lashes, skin and jaw) · sync · mouth"""
import os, sys
D = os.path.dirname(os.path.abspath(__file__)); K = f'{D}/../mandy-3d'; sys.path[:0] = [D, K]; os.environ.setdefault('NXV_VO', D + '/vo'); OUT = os.environ.get('BENCH', D)
import say
S_ = say.SAID
# line: recording, its text, second of the film − second of the recording, the part that is used
VO = {'late': ('2e7c17e4', "It's late. Good. That's when the wallets move.", 6.22, (.0, 2.75)), 'names': ('42301682', "Names can be faked. Addresses can't.", 14.30, (.0, 2.35)), 'there': ('d27fdb2e', 'There you are.', 18.72, (.0, .85)),
      'sent': ('sent1', S_['sent'], 36.40, (.03, 3.05)), 'told': ('told1', S_['told'], 50.20, (.0, 3.88)), 'middle': ('middle1', S_['middle'], 55.61, (.0, 1.0)),
      'swear': ('3c2b7846', "They all swear they are the real one. Don't look at the name, look at the address.", 58.22, (.0, 1.98)), 'hold': ('499b14f1', "I know the wallet. I don't know who holds it, and I won't pretend I do.", 78.58, (.0, 4.4)),
      'year': ('0e37c441', 'Happy new year, detective. New calendar, same wallets.', 84.28, (.0, 3.5)),
      'names_': ('42301682', "Names can be faked. Addresses can't.", 14.55, (.0, 2.35)),                                                 # the glass says it half a beat late
      'real1': ('3c2b7846', "They all swear they are the real one. Don't look at the name, look at the address.", 99.46, (1.0, 1.98)), 'real2': ('3c2b7846', "They all swear they are the real one. Don't look at the name, look at the address.", 101.46, (1.0, 1.98))}
SHOTS = {
    # she looks round the ball with her eyes half shut; on "that's when" they find you
    'f1': dict(a=6., b=10., seed=141, still=.52, say=[('late', 'neutral:.5,contempt:.5', 1, .95)], idle=('neutral', 1), breath=[], stare=True,
               head=[(5.4, 2, 8, -3), (6.3, 2, 8, -3), (6.95, 1, 5, -1), (7.55, 1, 1, 1), (8.1, 0, -2, 2), (10.2, 1, -2, 3)], nod=[(6.52, 1.8), (7.12, 2.2), (8.60, 1.6)], look=[(5.4, 24, -2), (6.35, 24, -2), (6.75, 13, -3), (7.40, 13, -3), (7.62, 0, 0)],
               feel=[(5, dict(lid=.12, squint=.40, smirk=.1), .2), (7.0, dict(lid=.05, squint=.25, smirk=.35, arch=.2), .3), (7.7, dict(lid=0, squint=.16, smirk=.62, arch=.35), .3), (9.0, dict(squint=.40, smirk=.45), .4)], blink=[7.50]),
    # to you, sure of herself. Behind her somebody says it half a beat late and winks. She has heard it: the eyes go first
    'f3': dict(a=14., b=20., seed=142, still=.50, say=[('names', 'neutral:.6,contempt:.4', 1, .95), ('there', 'neutral:.5,contempt:.5', 0, .95)], idle=('neutral', 2), breath=[14.1],
               head=[(13.4, 1, -3, -2), (14.3, 1, -3, -2), (15.0, 0, -1, 0), (15.6, 0, 0, 1), (16.2, 1, 1, 2), (17.9, 1, 1, 2), (18.55, 1, -5, 0), (19.2, 1, -8, -2), (20.2, 1, -8, -2)], nod=[(14.98, 2.0), (16.08, 2.2)], look=[(13.4, 0, 0), (18.18, 0, 0), (18.30, 25, -2), (20.2, 25, -2)],
               feel=[(13, dict(smirk=.25, squint=.15), .2), (15.6, dict(smirk=.62, arch=.35, squint=.12), .30), (18.2, dict(smirk=.05, squint=.35, press=.15), .15), (18.9, dict(smirk=.72, squint=.42, arch=.45), .3)], blink=[16.9]),
    # the one in the glass: the same lesson, learned by heart. She never looks away from you
    'd3': dict(a=14., b=20., seed=142, still=.50, say=[('names_', 'neutral:.6,contempt:.4', 1, .95)], idle=('neutral', 2), breath=[],
               head=[(13.4, 1, -3, -2), (14.55, 1, -3, -2), (15.25, 0, -1, 0), (15.85, 0, 0, 1), (16.45, 1, 1, 2), (17.7, 1, 0, 2), (18.04, -1, -1, 1), (18.34, 3.4, -1, 4), (18.95, 1.0, -1, 4), (20.2, 1.6, -1, 5)], nod=[(15.23, 2.0), (16.33, 2.2)], look=[(13.4, 0, 0)],
               feel=[(13, dict(smirk=.25, squint=.15), .2), (15.85, dict(smirk=.62, arch=.35, squint=.12), .30), (17.8, dict(smirk=.95, arch=.35), .25), (18.1, dict(smirk=1.05, smile=.30, squint=.25), .3), (19.2, dict(smirk=1.0, smile=.35, squint=.35), .4)], blink=[17.15], wink=(18.20, .14)),
    # nobody laughs at who paid the wrong one
    'f4': dict(a=36., b=40., seed=143, still=.58, say=[('sent', 'neutral:.8,sad:.2', 0, .95)], idle=('neutral', 3), breath=[36.2],
               head=[(35.4, 4, 5, -2), (36.4, 4, 5, -2), (37.0, 2, 3, -1), (37.8, 1, 0, 1), (38.7, 2, -2, 2), (39.3, 3, -2, 2), (40.3, 3, -2, 2)], nod=[(36.98, 1.6), (39.02, 2.4)], look=[(35.4, 6, -15), (36.62, 6, -15), (36.86, 0, 0)],
               feel=[(35, dict(squint=.10, press=.1), .2), (37.6, dict(squint=.22, frown=.12), .3), (39.1, dict(squint=.40, press=.35, frown=.10), .35)], blink=[36.74]),
    # what she got wrong she says straight; what she learned, closer and slower
    'f5': dict(a=50., b=58., seed=144, still=.54, say=[('told', 'neutral:.7,contempt:.3', 0, .95), ('middle', 'neutral:.5,contempt:.5', 1, .95)], idle=('neutral', 1), breath=[49.9, 52.30, 55.3],
               head=[(49.4, 1, -4, 1), (50.3, 1, -4, 1), (51.0, 2, -3, 0), (51.6, 4, -2, -1), (52.3, 4, -2, -1), (53.0, 2, 0, 1), (53.8, 1, 1, 2), (54.9, 2, 1, 2), (55.95, 0, 0, 0), (56.7, 1, 0, 0), (58.3, 1, 0, 0)], nod=[(50.42, 1.4), (51.02, 1.8), (53.02, 1.8), (53.74, 2.2), (56.04, 2.6)],
               look=[(49.4, 0, 0), (51.60, -10, -13), (52.40, 0, 0), (54.35, 12, -6), (55.40, 0, 0)],
               feel=[(49, dict(squint=.10, arch=.15), .2), (51.5, dict(press=.30, squint=.20, frown=.10), .3), (52.5, dict(squint=.32, arch=.1), .3), (53.8, dict(squint=.35, smirk=.40), .35), (54.5, dict(squint=.45, press=.25), .3), (55.5, dict(squint=.20), .2), (56.6, dict(squint=.45, smirk=.55), .5)], blink=[51.62, 54.40]),
    # so many of them. The eyes go from glass to glass
    'f6': dict(a=58., b=62., seed=145, still=.56, say=[('swear', 'neutral:.5,contempt:.5', 2, .95)], idle=('neutral', 0), breath=[], stare=True,
               head=[(57.4, 1, 4, 0), (58.3, 1, 4, 0), (59.0, 0, -3, 1), (59.7, 0, -4, 1), (60.3, 1, 5, -1), (61.0, 1, -6, 1), (61.6, 2, 0, 0), (62.3, 2, 0, 0)], nod=[(58.70, 1.6), (59.52, 2.0)], look=[(57.4, 12, 0), (58.42, -14, 2), (59.20, 0, 0), (59.98, 26, 0), (60.48, -26, 0), (60.98, 18, 3), (61.48, 0, 0)],
               feel=[(57, dict(squint=.25), .2), (59.4, dict(squint=.35, arch=.35, smirk=.2), .3), (60.4, dict(squint=.45, press=.2), .3), (61.4, dict(squint=.62, press=.35, frown=.15), .3)], blink=[]),
    # "the real one", twice in four seconds: the chorus of the mirrors is this take, begun at different moments
    'd4': dict(a=100., b=104., seed=146, still=.45, say=[('real1', 'neutral:.5,contempt:.5', 1, 1.), ('real2', 'neutral:.5,contempt:.5', 1, 1.)], idle=('neutral', 3), breath=[], stare=True,
               head=[(99.4, 1, 3, 2), (100.4, 1, 3, 2), (101.0, 0, 0, 0), (102.3, 0, -3, -2), (103.0, 0, 0, 0), (104.3, 1, 3, 2)], nod=[(100.74, 2.2), (102.74, 2.2)], look=[(99.4, 0, 0)], feel=[(99, dict(smirk=.7, squint=.2, smile=.1), .2), (101.5, dict(smirk=.9, squint=.35, smile=.2), .4)], blink=[101.9]),
    # the last glass, at midnight: she smiles, and then there is no face
    'd5': dict(a=70., b=76., seed=147, still=.35, say=[], idle=('neutral', 2), breath=[], stare=True, mum=1,
               head=[(69.4, 2, 0, 0), (71.9, 2, 0, 0), (72.7, 4, 0, 0), (76.4, 5, 0, 0)], look=[(69.4, 0, 0)], feel=[(69, dict(squint=.35, press=.2), .2), (71.0, dict(squint=.45, smirk=.75, smile=.1), .6), (72.4, dict(squint=.5, smirk=1.0, smile=.25), .5)], blink=[]),
    # an address is not a person
    'f7': dict(a=78., b=84., seed=148, still=.54, say=[('hold', 'neutral:.7,contempt:.3', 1, .95)], idle=('neutral', 1), breath=[78.3, 81.0],
               head=[(77.4, 2, 5, -2), (78.5, 2, 5, -2), (79.1, 1, 3, -1), (79.9, 1, 0, 1), (80.6, 2, -3, 2), (81.3, 1, -1, 0), (81.9, 0, 2, -1), (82.7, 1, 0, 1), (84.3, 1, 0, 1)], nod=[(79.02, 2.0), (80.52, 1.8), (81.88, 1.8), (82.66, 1.8)], look=[(77.4, 9, -8), (78.72, 0, 0), (80.98, -12, -4), (81.42, 0, 0)],
               feel=[(77, dict(squint=.2), .2), (79.8, dict(squint=.12, arch=.4), .3), (81.2, dict(squint=.35, press=.1), .3), (82.9, dict(squint=.42, smirk=.35), .4)], blink=[78.76, 81.02]),
    # the fireworks are on her face; one eye shuts with the corner of the mouth already up and the head a little lower
    'f8': dict(a=84., b=90., seed=149, still=.50, say=[('year', 'neutral:.5,contempt:.5', 1, .95)], idle=('neutral', 3), breath=[],
               head=[(83.4, 1, 7, -3), (84.3, 1, 7, -3), (85.0, 0, 1, 1), (85.7, 1, 0, 2), (86.4, 1, 2, 0), (87.2, 1, -1, 2), (88.1, 1, -2, 2), (88.52, -1, -3, 1), (88.84, 3.2, -2, 4), (89.4, 1.2, -2, 4), (90.3, 1.2, -2, 4)], nod=[(85.04, 2.2), (86.08, 1.6), (87.16, 2.0)], look=[(83.4, 24, 9), (84.50, 24, 9), (84.72, 0, 0)],
               feel=[(83, dict(squint=.12, smirk=.2), .2), (84.8, dict(smirk=.45, arch=.3), .3), (87.0, dict(smirk=.62, squint=.25), .3), (88.2, dict(smirk=.9, arch=.35), .3), (88.6, dict(smirk=1.05, smile=.22, squint=.25, arch=.2), .3), (89.5, dict(smirk=.72, arch=.25), .4)], blink=[84.60, 87.75], wink=(88.70, .13))}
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

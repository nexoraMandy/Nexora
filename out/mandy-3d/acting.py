"""The screen test of the new face (27/12/2026): six seconds, one line she already had on record. Faces: faces.sh; the picture: test.html"""
import os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
# line: recording, its text, shift (second of the test - second of the recording), the part that is used
VO = {'names': ('42301682', "Names can be faked. Addresses can't.", 1.70, (.04, 2.30)),
      'low': ('6a3a9466', 'Low lights, slow bass, nothing to worry about.', .62, (.04, 2.68)), 'run': ('7639922e', "It loses most of the time and keeps going, because it never gets tired. You don't have to run.", -3.2667, (4.38, 5.32))}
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
                 look=[(0, 0, 0), (1.32, 5, -8), (1.86, -6, -7), (2.36, 0, 0)], feel=[(.62, dict(arch=.95, press=.15, squint=.10), .30), (2.75, dict(arch=1., smirk=.55, press=0), .3), (3.70, dict(arch=.30, smirk=.40), .5)], blink=[.48, 2.34]),
    # ---- stage 9 (28/12/2026; the lengths are whole and half beats of the music of the page, 76 to the minute): what else her face can do, without a word. Each one starts from how the old Mandy of the site did it (../mandy-site/acting.py), colder
    # the brim comes down over her eyes and stays; from under it she looks up, and does not blink (hat of the site)
    'under': dict(rig='T', a=0, b=4.342, seed=31, mum=1, still=.6, stare=True, idle=('neutral', 0), breath=[.35, 3.6],
                  head=[(-.5, 1, -2, 0), (.35, 1, -2, 0), (1.05, 12, -3, -2), (1.75, 12.5, -2, -2), (2.6, 7, -1, 1), (3.4, 5.5, 0, 3), (4.6, 5.5, 0, 3)],
                  look=[(0, 0, 0), (.42, 0, -11), (1.86, 0, 0)], feel=[(.45, dict(lid=.62), .35), (1.80, dict(lid=.02, squint=.40, frown=.25), .34), (2.85, dict(smirk=.85, browR=.35, frown=0), .45)], blink=[]),
    # no: small, slow, sure. Her eyes do not leave yours while the head goes from side to side (no of the site)
    'no': dict(rig='T', a=0, b=3.553, seed=37, mum=1, still=.55, idle=('neutral', 2), breath=[.1, 2.7],
               head=[(-.5, 1, -2, 0), (.30, 1, -2, 0), (.78, 4, -10, -2), (1.24, 5, 8, 1), (1.68, 4, -8, -2), (2.10, 3, 2, 0), (2.7, 0, 0, 2), (3.6, 0, 0, 2)],
               look=[(0, 0, 0)], feel=[(.18, dict(squint=.42, frown=.45, press=.55, lid=.12), .3), (2.15, dict(arch=.80, press=.1, frown=0, smirk=.40, lid=0), .32)], blink=[.36, 2.14]),
    # one breath of a laugh, through the nose, at what she has just been told; her eyes do not laugh (laugh of the site)
    'hah': dict(rig='T', a=0, b=3.947, seed=41, mum=1, still=.45, idle=('neutral', 1), breath=[.15, 2.2],
                head=[(-.5, 0, -2, 0), (.35, 0, -2, 0), (.72, -3, -4, -2), (1.05, 4, -7, 1), (1.45, 2, -9, 2), (2.0, 3, -8, 2), (2.6, 1, 0, 3), (3.9, 1, 0, 3)], nod=[(.80, 2.6), (1.02, 2.0)],
                look=[(0, 0, 0), (.98, 16, -9), (1.42, 24, -5), (2.28, 0, 0)], feel=[(.45, dict(smirk=.75, smile=.18, squint=.2), .22), (.78, dict(smirk=1.15, smile=.42, squint=.45, open=.10), .16), (1.35, dict(open=0, smile=.22, squint=.3), .3), (2.25, dict(smile=.02, smirk=.70, arch=.45, squint=.1), .42)], blink=[.95, 2.27]),
    # something smells wrong: the nose wrinkles, one side of the lip goes up, her eyes go down over you and come back
    'sneer': dict(rig='T', a=0, b=3.947, seed=43, mum=1, still=.5, idle=('neutral', 3), breath=[.3, 2.9],
                  head=[(-.5, 1, 0, 0), (.38, 1, 0, 0), (.95, -4, 4, -3), (1.7, -3.5, 5, -4), (2.4, -4, 3, -3), (3.0, -1, 1, -1), (3.9, -1, 1, -1)],
                  look=[(0, 0, 0), (1.02, 2, -13), (1.52, -4, -15), (2.02, 0, 0)], feel=[(.42, dict(sneer=.85, press=.95, frown=.45, squint=.45, lid=.14), .30), (2.75, dict(sneer=.15, frown=.10, squint=.15, press=.25), .40)], blink=[2.0]),
    # got you: for an instant everything opens; then the lids come down and the corner of the mouth goes up (wow of the site)
    'caught': dict(rig='T', a=0, b=3.947, seed=47, mum=1, still=.45, idle=('neutral', 0), breath=[.36, 2.4],
                   head=[(-.5, 2, -3, 0), (.36, 2, -3, 0), (.62, -4, -3, -1), (1.15, -3, -4, 0), (1.9, 4, -2, 3), (2.6, 5, -1, 4), (3.9, 5, -1, 4)],
                   look=[(0, -12, -6), (.40, 0, 0)], feel=[(.40, dict(browR=.42, browL=.30, open=.34, squint=-.40, lid=-.12, frown=-.12, press=-.3), .16), (1.18, dict(open=0, press=0), .22), (1.42, dict(browR=0, browL=0, frown=.10, squint=.42, lid=.14, smirk=.85), .45)], blink=[1.36, 3.1]),
    # she puts two things together: the eyes go up and away, the lips close on it, and there it is (think of the site)
    'think': dict(rig='T', a=0, b=4.737, seed=53, mum=1, still=.45, idle=('neutral', 1), breath=[.3, 3.3],
                  head=[(-.5, 1, -1, 0), (.40, 1, -1, 0), (.98, -3, -8, -4), (1.8, -5, -11, -6), (2.7, -3, -7, -3), (3.25, 3, -1, 0), (4.7, 3, -1, 0)],
                  look=[(0, 0, 0), (.36, 22, 12), (1.20, 15, 15), (1.84, 26, 10), (2.40, 18, 13), (2.92, 0, 0)], feel=[(.42, dict(squint=.45, press=.45, frown=.25), .35), (1.5, dict(press=.7), .4), (2.86, dict(press=0, frown=0, arch=.75, smirk=.65, squint=.15), .30)], blink=[.38, 2.90]),
    # ---- 29/12/2026, the mouth (mend.py) and the jaw that flows (perform.py, flow): the same two lines, said as in THE FASTEST HAND (f1, f14), to be put beside them. Every line of a new film is judged against these. Rig W, thirty pictures a second (ODD=1)
    'm1': dict(rig='W', a=0, b=3.9333, seed=61, still=.50, seal=1, say=[('low', 'neutral:.6,contempt:.4', 1, .95)], idle=('neutral', 0), breath=[.30],
               head=[(-.5, 14, -6, -4), (.42, 14, -6, -4), (1.05, 1, -2, 0), (1.9, 2, 3, -2), (2.5, -1, 4, -3), (3.1, 0, -3, 1), (3.34, -3, -3, 0), (3.62, 3.6, -2, 4), (4.2, 1, -2, 4)], nod=[(1.36, 1.8), (2.95, 2.4)],
               look=[(-.5, 0, -13), (.80, 0, 0)], feel=[(-1, dict(lid=.45, smirk=.2), .2), (.78, dict(lid=0, smirk=.30), .28), (2.35, dict(smirk=.60, arch=.55), .35), (3.10, dict(smirk=1.05, smile=.22, squint=.25, arch=.2), .30)], blink=[.80], wink=(3.40, .13)),
    'm2': dict(rig='W', a=0, b=3.1333, seed=67, still=.50, seal=1, say=[('run', 'neutral:.6,contempt:.4', 2, .95)], idle=('neutral', 1), breath=[.95],
               head=[(-.67, 2, 7, 2), (.03, 2, 7, 2), (.63, 4, 2, 1), (1.18, 0, -3, 2), (1.73, 3, -5, 4), (2.23, 4, -4, 5), (3.43, 3, -4, 5)], nod=[(.55, 1.8), (1.79, 2.4)], look=[(-.67, -22, -2), (.88, 0, 0)],
               feel=[(-1, dict(squint=.35), .2), (.91, dict(squint=.10, smirk=.35, arch=.35), .3), (2.08, dict(smirk=.75, arch=.45), .35)], blink=[.90, 2.65])}


def main(a):
    import numpy as np, face; from perform import play, frame, take; from face import Face, W, Image; cmd, s = a[0], (a + [''])[1]; i, n = (int(a[2]), int(a[3])) if len(a) > 3 else (0, 1); P = lambda k: play(SHOTS[k], VO); N = lambda k: int(round((SHOTS[k]['b'] - SHOTS[k]['a']) * 60)) + 1
    if cmd == 'takes': [take(VO[q[0]][0], q[1], q[2]) for S in SHOTS.values() for q in S.get('say', [])]; [take('silence', *S.get('idle', ('neutral', 0))) for S in SHOTS.values()]
    if cmd == 'gen':
        os.makedirs(f'{W}/raw/{s}', exist_ok=True); L = Face(SHOTS[s]['rig']); o = P(s)
        for f in (range(1, N(s), 2) if os.environ.get('ODD') else sorted({*range(0, N(s), int(os.environ.get('STEP', 1))), N(s) - 1}))[i::n]:                    # STEP=2: every other frame is made, face.py works out the ones between
            p = f'{W}/raw/{s}/{f:04d}.png'
            if not os.path.exists(p): im = L.frame(frame(o, f)); np.save(p[:-4] + '.npy', L.pts.astype(np.float32)); Image.fromarray((im * 255 + .5).astype(np.uint8)).save(p + '.tmp', 'PNG', compress_level=2); os.rename(p + '.tmp', p)
    if cmd == 'tex' and os.environ.get('ODD'): os.makedirs(f'{W}/tex/{s}', exist_ok=True); [open(f'{W}/tex/{s}/{f:04d}.jpg', 'ab').close() for f in range(0, N(s), 2)]                    # ODD: a film of 30 pictures a second asks only for the odd ones
    if cmd == 'tex': face.tex(s, SHOTS[s]['rig'], N(s), i, n, P(s) if SHOTS[s].get('say') and not SHOTS[s].get('mime') else None, SHOTS[s]['a'])
    if cmd == 'poses' and os.environ.get('ODD'):                                  # for a film: into BENCH, only the takes named, with everything that hangs from a face
        import subprocess, sys; ks = s.split(',') if s else [k for k in SHOTS if SHOTS[k]['rig'] == 'W']; B = os.environ['BENCH']; os.makedirs(B, exist_ok=True); face.poses({k: (SHOTS[k]['rig'], SHOTS[k]['a'], P(k)) for k in ks}, B); [subprocess.run([sys.executable, f'{D}/{c[0]}', *c[1:]], check=True, env={**os.environ, 'SITE_OV': B}) for c in (('lash.py',), ('skin.py', 'grid', *ks), ('jaw.py', *ks))]; return
    if cmd == 'poses': face.poses({k: (SHOTS[k]['rig'], SHOTS[k]['a'], P(k)) for k in SHOTS if not s or k in s.split(',')}, D); import subprocess, sys; subprocess.run([sys.executable, f'{D}/lash.py'], check=True); subprocess.run([sys.executable, f'{D}/skin.py', 'grid'], env={**__import__('os').environ, 'BENCH': D}, check=True)                    # the lashes and the skin belong to the poses: made apart, they were once forgotten and floated off her eyes


if __name__ == '__main__': main(sys.argv[1:])
"""Her, in her room, in the light of the film: the pictures that film/stage.js lays on the pages.   SERIES=…/out/mandy-series python3 her.py WORK still OUT.jpg t t …       her.py WORK part i n [every]
WORK: full/room-day.exr room-sign.exr room-neon.exr (../mandy-room/room.py), out/f/*.png and out/track.b07.json (../mandy-presents/film.py) → WORK/h/0000.jpg (the engine of the series: branch claude/brave-wozniak-lb3za0)"""
import json, os, sys, cv2, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); AV = sys.argv[1:]; WORK = os.path.abspath(AV[0]); sys.argv = ['common.py', D, WORK]; sys.path.insert(0, os.environ['SERIES']); import common as C; from PIL import Image
W, H, f32, lerp, ss = C.W, C.H, np.float32, C.lerp, C.ss; C.WK = WORK + '/out'; C.R.WK = WORK; sys.path.insert(0, D); import act


class Set(C.R.Set):
    def __init__(s):
        up = lambda p: cv2.resize(C.K.plate(f'{WORK}/full/{p}.exr'), (1188, 2112), interpolation=cv2.INTER_CUBIC).clip(0, 60); s.day, s.sign = up('room-day'), up('room-sign'); s.neon = np.clip(up('room-neon')[..., 1], 0, 1); s.y, s.x = np.mgrid[0:H, 0:W].astype(f32); s.y1 = s.y / H; s.tr = json.load(open(WORK + '/out/track.b07.json')); s.st = {}


# how much of the lamps of the room is on: evening when she is caught, when she stares, and when there is somebody outside
LAMP = [(0, .30), (2.99, .30), (3., 1.), (48.99, 1.), (49., .34), (51.99, .34), (52., 1.), (57.49, 1.), (57.5, .62), (58.9, .42), (61., .34)]
shot = lambda t: max((k for k in act.SHOTS if act.SHOTS[k]['a'] <= t + 1e-6), key=lambda k: act.SHOTS[k]['a']); inside = lambda t: act.SHOTS[shot(t)]['b'] > t + 1e-6


def picture(st, t):
    u = float(np.interp(t, *zip(*LAMP))); q = st.tr[str(int(round(t * 60)))]; z = 1.10 + (q['s'] - .9) * .22; s = C.room(st, t, z, dx=(q['face'][0] - 540) * -.05, lamp=u); S = C.mix('sign', C.DAY, min(1., u * 1.25)) if u < 1 else C.DAY; return C.film(st, C.her(st, t, s, S), t, day=u > .5)


if __name__ == '__main__':
    st = Set(); N = [n for n in range(0, int(act.DUR * 60), 2) if inside(n / 60)]
    if AV[1] == 'still':
        I = []
        for t in AV[3:]:
            n = int(round(float(t) * 30)) * 2; c = [m for m in N if os.path.exists(f'{WORK}/out/f/{m:04d}.png')]; n = min(c, key=lambda m: abs(m - n)); I.append(Image.fromarray((picture(st, n / 60) * 255 + .5).astype(np.uint8)).resize((432, 768), 3))
        o = Image.new('RGB', (432 * min(6, len(I)), 768 * -(-len(I) // 6))); [o.paste(i, (k % 6 * 432, k // 6 * 768)) for k, i in enumerate(I)]; o.save(AV[2], quality=92)
    else:
        os.makedirs(WORK + '/h', exist_ok=True)
        for n in N[int(AV[2])::int(AV[3])]:
            p = f'{WORK}/h/{n:04d}.jpg'
            if os.path.exists(p) or not os.path.exists(f'{WORK}/out/f/{n:04d}.png'): continue
            Image.fromarray((picture(st, n / 60) * 255 + .5).astype(np.uint8)).save(p + '.tmp', 'JPEG', quality=95, subsampling=0); os.rename(p + '.tmp', p)

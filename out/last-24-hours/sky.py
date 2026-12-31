"""The fireworks of the last scene, second by second (0 = her first frame): the picture (film.js) and the light on her face (her.py) read the same list.   python3 sky.py → data/sky.json"""
import json, pathlib, random
D = pathlib.Path(__file__).resolve().parent; r = random.Random(2027); G, B, I, C, P = '#31ce81', '#4f6dff', '#9a6bff', '#ffd9a0', '#ff7ab8'
def s(t, x, y, R, q, q2, kind='peony', n=150, life=2.2, **k): return dict(t=round(t, 3), x=x, y=y, r=R, q=q, q2=q2, kind=kind, n=n, seed=r.randint(1, 900), life=life, **k)
L = [s(-.9, 640, 260, 420, I, C, n=170, life=2.6), s(-.25, 1210, 200, 300, B, '#b9c6ff')]                      # what is left of $KIT is still in the sky
for i, x in enumerate((188, 456, 724, 992)): L.append(s(.5 + i * .5, x, 380, 260, (B, G, I, C)[i], C, 'peony', 90, 1.5, al=.62))      # one behind each figure of the year
L += [s(2.5, 1700, 190, 330, G, C, n=170), s(2.75, 1130, 150, 250, P, C, 'peony', 110, 1.9), s(3.0, 330, 180, 340, B, '#ffffff', al=.6), s(3.5, 1640, 330, 300, I, P, 'palm', 150, 2.4),
      s(4.0, 990, 380, 600, C, '#ffffff', 'willow', 230, 3.2), s(4.02, 1560, 170, 420, C, P, n=200, life=2.8), s(4.25, 1130, 120, 260, '#ffffff', C, 'peony', 120, 1.9), s(4.5, 260, 210, 330, G, C, al=.6)]
t = 5.; k = 0
for t, x, y, R, q, q2, kind in ((5.0, 1740, 260, 280, B, '#ffffff', 'peony'), (5.5, 1150, 170, 270, P, C, 'peony'), (6.0, 1660, 140, 330, G, C, 'palm'), (6.5, 340, 160, 270, I, C, 'peony'), (7.0, 1180, 230, 260, C, '#ffffff', 'peony'), (7.5, 1760, 200, 260, I, P, 'peony'), (8.5, 1160, 160, 260, B, '#ffffff', 'peony'), (9.0, 1700, 230, 270, G, C, 'peony'),
      (10.0, 1580, 150, 440, C, '#ffffff', 'willow'), (10.0, 420, 190, 380, B, C, 'peony'), (10.5, 1150, 200, 280, P, C, 'peony'), (10.75, 1770, 260, 260, G, C, 'peony'), (11.0, 700, 150, 300, I, C, 'peony'), (11.5, 1640, 170, 330, B, '#ffffff', 'peony'), (11.75, 1140, 140, 250, G, C, 'palm'), (12.0, 250, 200, 320, P, C, 'peony'), (12.25, 1740, 220, 280, C, P, 'peony'), (12.5, 1180, 180, 260, I, C, 'peony')):
    L.append(s(t, x, y, R, q, q2, kind, 230 if kind == 'willow' else 80 if kind == 'ring' else 150, 3.2 if kind == 'willow' else 2.2, al=.55 if x < 1000 else 1.))
(D / 'data/sky.json').write_text(json.dumps(sorted(L, key=lambda s: s['t']))); print(len(L), 'shells')

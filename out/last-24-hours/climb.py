"""The road of the token of the highlight, from the find to its top, for the picture and for the music: one step every quarter of an hour (the last trade of it) and every new high.   python3 climb.py → data/climb.json = [[how far of the scene 0…1, second, ln(price / price when it was found)], …]
The clock runs faster when nothing moves: 30% of the way is time, 70% is how much the price changed."""
import json, math, pathlib
D = pathlib.Path(__file__).resolve().parent; K = json.loads((D / 'data/film.json').read_text())['hero']; top = K['ip'] * (1 + K['peak'] / 100); L = [p for p in K['line'] if p[1] <= top * 1.02]; i = max(range(len(L)), key=lambda i: L[i][1]); L = L[:i + 1]; o = [L[0]]
for a, b in zip(L[1:], L[2:] + [None]):
    if b is None or b[0] // 900 != a[0] // 900: o.append(a)
h = [math.log(p[1] / K['ip']) for p in o]; T = o[-1][0] - o[0][0]; V = sum(abs(b - a) for a, b in zip(h, h[1:])); s = [0.]
for j in range(1, len(o)): s.append(s[-1] + .30 * (o[j][0] - o[j - 1][0]) / T + .70 * abs(h[j] - h[j - 1]) / V)
h[-1] = math.log(1 + K['peak'] / 100); (D / 'data/climb.json').write_text(json.dumps([[round(a, 5), p[0], round(b, 4)] for a, p, b in zip(s, o, h)])); print(len(o), 'steps')

"""The clock of the video: 128 BPM, 22 bars. The prices of the three tokens are the melody: the coin jumps from one real price to the next, and each landing is a note, higher when the price is higher.
python3 score.py -> score.json (what film.js draws and music.py plays: one list for both, so picture and sound cannot drift)."""
import json, pathlib
D = pathlib.Path(__file__).resolve().parent; d = json.loads((D / 'data.json').read_text()); BEAT = 60 / 128; BAR = 4 * BEAT
PENTA = [0, 3, 5, 7, 10]                                                             # F minor pentatonic
pitch = lambda x, n=13: 53 + 12 * ((k := round(x * (n - 1))) // 5) + PENTA[k % 5]
RHY = [0, .5, 1, 1.5, 2, 2.5, 2.75, 3, 3.5, 4]                                         # the beats of the ten landings; the highest price falls on the beat 3
def hops(r):
    """[seconds since the launch, % over the launch price, market value]: the launch; seven highs it made on the way up, the last one being the top; one moment half way down; now.
    Minute by minute (fine.py, fine.cjs). The highs are chosen evenly by price, so the climb is heard as a scale; the time of each one is written under it."""
    p0 = r['px'] / (1 + r['c24'] / 100); C = [(max(0, c[0] + 60 - r['born']), c[1]) for c in r['m'] if c[1] > 0]; k = max(range(len(C)), key=lambda i: C[i][1]); hi = []
    for c in C[:k + 1]:
        if c[1] > p0 * 1.02 and (not hi or c[1] > hi[-1][1]): hi.append(c)
    pick, want = [], [hi[0][1] + (hi[-1][1] - hi[0][1]) * i / 6 for i in range(7)]
    for i, w in enumerate(want): L = hi[len(pick) and hi.index(pick[-1]) + 1:len(hi) - (6 - i)]; pick.append(min(L, key=lambda c: abs(c[1] - w)))
    now = d['at'] - r['born']; mid = min(C[k + 1:-1], key=lambda c: abs(c[0] - (C[k][0] + now) / 2)); L = pick + [mid, (now, r['px'])]
    return [[0, 0, r['fdv'] / r['px'] * p0]] + [[round(s), round((p / p0 - 1) * 100, 1), r['fdv'] / r['px'] * p] for s, p in L]
top = []
for i, r in enumerate(d['climb'][:3]):
    H = hops(r); m = max(h[1] for h in H); start = (6 - 2 * i) * 4                    # third place first
    for j, h in enumerate(H): h += [start + RHY[j], pitch(h[1] / m)]
    f = next(j for j in range(1, len(H)) if H[j][0] >= r['found'] - r['born'])
    top.append({'i': i, 'start': start, 'slam': start + 5, 'hops': H, 'peak': max(range(len(H)), key=lambda j: H[j][1]), 'found': f, 'foundFdv': r['fdv'] * r['ip'] / r['px'], 'pk': (max(r['mp'], r['px']) / r['ip'] - 1) * 100, 'now': (r['px'] / r['ip'] - 1) * 100})
rest = d['climb'][3:19]; mx = rest[0]['c24']
cards = [{'i': 3 + k, 'b': 32 + (k if k < 8 else 8 + (k - 8) / 2), 'n': pitch(.35 + .65 * (r['c24'] / mx) ** .4)} for k, r in enumerate(rest)]
S = lambda s: next(i for i, r in enumerate(d['out']) if r['sym'] == s)
rej = [{'o': S('BEAM'), 'b': 68, 'x': 70, 'z': 72, 'why': "A WALLET TIED TO THE DEV'S FUNDER SOLD"}, {'o': S('GOONS'), 'b': 72, 'x': 73, 'z': 74, 'why': 'THE DEV SOLD'}, {'o': S('JELLY'), 'b': 74, 'x': 75, 'z': 76, 'why': 'THE DEV SOLD'}, {'o': S('ROOMS'), 'b': 76, 'x': 77, 'z': 78, 'why': 'A SIDE WALLET OF THE DEV SOLD'}]
voice = [['checked', 48.6], ['fell', 56.45], ['left', 60.35], ['enough', 64.1], ['flag', 72.05]]
for t in top: assert abs(t['hops'][-1][1] - d['climb'][t['i']]['c24']) < 1
(D / 'score.json').write_text(json.dumps({'beat': BEAT, 'bars': 22, 'dur': 42.0, 'top': top, 'cards': cards, 'rej': rej, 'voice': voice}))
for t in top: print(d['climb'][t['i']]['sym'], 'found at hop', t['found'], 'peak', t['peak'], [(round(h[0] / 3600, 1), round(h[1]), round(h[2]), h[3] - t['start'], h[4]) for h in t['hops']], round(t['pk']), round(t['now']))

# the hour by hour value (US$) of the tokens whose line is drawn, from the chart of the site → data/charts.json: [hour, close, high]
import json, os, time, urllib.request
H = os.path.dirname(os.path.abspath(__file__)); D = {t['sym']: t for t in json.load(open(H + '/data/film.json'))['tokens']}; out = {}
for s in ('$ARC', '$STAX', '$QYRON', '$STAFFA'):
    t = D[s]; k = t['fdv'] / t['px']
    for q in range(5):
        try: d = json.load(urllib.request.urlopen(urllib.request.Request(f"https://nexorapons.app/api/chart?t={t['a']}&r=a", headers={'User-Agent': 'nexora-research/0.1'}), timeout=30)); break
        except Exception as e: print(s, e); time.sleep(5)
    out[s] = [[c[0], round(c[1] * k, 1), round(c[2] * k, 1)] for c in d['o']]; print(s, len(out[s]), out[s][0], out[s][-1], 'max since found', max(c[2] for c in out[s] if c[0] >= t['found'])); time.sleep(1)
json.dump(out, open(H + '/data/charts.json', 'w'))

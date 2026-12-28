# the cards of the tokens (both sides, as the site draws them), their coins and the hour by hour price: → img/ and data/
#   python3 cards.py      after data.py; asks nexorapons.app one at a time
import json, os, time, urllib.request, io
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/data/film.json')); by = {t['sym']: t for t in D['tokens']}
want = D['pick'][:10] + ['$STAFFA']; day = time.strftime('%Y%m%d%H', time.gmtime()); info = {}
def get(u):
    for k in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'nexora-research/0.1'}), timeout=40).read()
        except Exception as e: err = e; time.sleep(4)
    raise SystemExit(f'{u} {err}')
for s in want:
    t = by[s]; n = s[1:].lower()
    for side in ('front', 'back'):
        f = f'{H}/img/{n}-{side}.webp'
        if not os.path.exists(f): Image.open(io.BytesIO(get(f"https://nexorapons.app/api/card?k=t&a={t['a']}&s={side}&d={day}"))).convert('RGBA').save(f, quality=93); time.sleep(.5)
    info[s] = json.loads(get(f"https://nexorapons.app/api/card?k=t&a={t['a']}&s=info&d={day}")); time.sleep(.3)
    print(s, info[s].get('found'), info[s].get('v'), info[s].get('now'), '| film', round(t['atFound']), f"{t['peak']*100:+.1f}%", round(t['fdv']))
json.dump(info, open(H + '/data/cards.json', 'w'), indent=1)

#!/usr/bin/env python3
"""After shots.js map: the photo of every token of the map (img/logo/ADDRESS.png, from DEX Screener, the same the site shows) and the ten cards (data/ten.json):
order and names from the site, what each one is from data/nexora_theses.json (two written here from the project's own page), the PnL from data/pnl-*.json (shots.js pnl), the line since the entry from /api/chart (chart-ADDRESS-a.json, one curl for each of the ten: …/api/chart?t=ADDRESS&r=a).   python3 art.py"""
import glob, json, os, urllib.request, io
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); W = os.environ.get('NXV_WORK', '/tmp/work') + '/api'; UA = {'User-Agent': 'nexora-research/0.1'}
D = json.load(open(HERE + '/data/film.json')); by = {r['s']: r for r in D['rows']}; site = json.load(open(HERE + '/data/site.json')); TH = json.load(open(HERE + '/../../data/nexora_theses.json'))['tokens']
os.makedirs(HERE + '/img/logo', exist_ok=True); get = lambda u, t=30: urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t).read()
def logo(n):
    r = by[n['sym']]
    if not r['logo']: return n['sym'], None
    im = Image.open(io.BytesIO(get(f"https://cdn.dexscreener.com/cms/images/{r['logo']}?width=800&height=800&fit=crop&quality=95&format=png"))).convert('RGBA'); bg = Image.new('RGBA', im.size, (10, 12, 24, 255)); bg.alpha_composite(im); s = min(im.size); bg = bg.crop(((im.width - s) // 2, (im.height - s) // 2, (im.width + s) // 2, (im.height + s) // 2)).convert('RGB').resize((640, 640), Image.LANCZOS)
    bg.save(f"{HERE}/img/logo/{r['a']}.png"); p = list(bg.resize((24, 24)).getdata()); w = [max(q) - min(q) + 4 for q in p]; return n['sym'], [round(sum(q[i] * k for q, k in zip(p, w)) / sum(w)) for i in range(3)]
with ThreadPoolExecutor(8) as ex: C = dict(ex.map(logo, site['nodes']))
KIND = {'$OCTIO': 'AI agents', '$DAVE': 'Meme'}          # octio.xyz: "the API market for trading agents" · $DAVE is called "Dave the Degen Duck" and has no page
PNL = {k: v for f in glob.glob(HERE + '/data/pnl-*.json') for k, v in json.load(open(f)).items()}; pc = lambda s: float(s.replace('−', '-').replace('+', '').replace('%', '').replace(',', ''))          # what the site shows in PRICE: entered at, max PnL, now
def ten(q):          # the line goes from the moment it entered the list to now, with the value of its entry as the site counts it
    i, n = q; r = by[n['sym']]; o = json.load(open(f"{W}/chart-{r['a']}-a.json"))['o']; e, m, w = PNL[r['s']]; m, w = pc(m), pc(w)
    return {'n': i + 1, 's': r['s'], 'a': r['a'], 'net': 'Base' if r['net'] == 'base' else 'Robinhood Chain', 'kind': (TH.get(r['a']) or {}).get('kind', [KIND.get(r['s'], '')])[0], 'fdv': r['fdv'], 'chg': r['chg'], 'dev': r['dev'], 'in': e, 'max': m, 'pnl': w, 'line': [[round(r['ea']), r['px'] / (1 + w / 100)]] + [[p[0], p[1]] for p in o if p[0] > r['ea'] + 600] + [[round(D['now']), r['px']]]}
with ThreadPoolExecutor(4) as ex: T = list(ex.map(ten, enumerate(site['nodes'][:10])))
json.dump({'ten': T, 'col': C}, open(HERE + '/data/ten.json', 'w'))
for t in T: print(t['n'], t['s'], t['net'], '|', t['kind'], '|', t['fdv'], t['dev'], '| in', t['in'], 'max', t['max'], 'now', t['pnl'], '| robots say', round(100 * (by[t['s']]['x'] - 1)), len(t['line']), f"line's top {100 * (max(p[1] for p in t['line']) / t['line'][0][1] - 1):+.0f}%")
print('no photo:', [k for k, v in C.items() if not v])

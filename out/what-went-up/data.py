"""The numbers of the video, one reading of the live site → data/film.json and img/.   python3 data.py        python3 data.py check   reads again, touches nothing and says what changed.
UP IN 24 HOURS = tokens that are on the list now. A token NEXORA found less than 24 hours ago is counted from the find, not from its launch.
BEYOND 24 HOURS = the ones on the list that are worth more than when NEXORA found them, by how much more they are worth now. FOUND = the card of the site (api/card, s=info).
Nothing is typed by hand but FLAG, the red flags of the site in few words, and WHAT, its line in few words."""
import concurrent.futures as cf, io, json, pathlib, subprocess, sys, time
from PIL import Image
D = pathlib.Path(__file__).resolve().parent; ROOT = D.parents[1]; SITE = 'https://nexorapons.app'; NETS = {'robinhood': 'top', 'base': 'base', 'ink': 'ink'}
def get(p):
    for k in range(5):
        r = subprocess.run(['curl', '-s', '-f', '-m', '25', SITE + p if p[0] == '/' else p], capture_output=True).stdout
        if r: return r
        time.sleep(1 + k)
    return b''
act, mk = json.loads(get('/api/activity')), json.loads(get('/api/market'))['quotes']; now = int(time.time()); TH = json.loads((ROOT / 'data/nexora_theses.json').read_text())['tokens']; rows = []
for net, key in NETS.items():
    assert not act[key]['stale'], net
    for t in act[key]['list']:
        q = mk.get(f"{net}:{t['token']}") or {}; px = q.get('priceUsd') or t['px']; c24 = q['change24h'] if q.get('change24h') is not None else t.get('chg24'); new = (t.get('in') or 0) > now - 86400 and t.get('ip')
        rows.append(dict(t=t['token'], net=net, sym=t['sym'], pool=t['pool'], px=px, fdv=q.get('fdv') or t['fdv'], liq=q.get('liquidityUsd') or t.get('liq'), vol=q.get('volume24h') or t.get('vol24'), day=(px / t['ip'] - 1) * 100 if new else c24, c24=c24, new=bool(new), born=t['born'], found=t.get('in'), ip=t.get('ip'), mp=t.get('mp'), peakAt=t.get('ma'),
                         dev=t['g']['dev'], name=(t.get('nm') or {}).get('v'), hd=(t.get('hd') or {}).get('lv'), web=t.get('web'), x=t.get('xu')))
for r in rows: r['since'] = (r['px'] / r['ip'] - 1) * 100 if r['ip'] else None; r['peak'] = (max(r['mp'], r['px']) / r['ip'] - 1) * 100 if r['ip'] else None
on = [r for r in rows if r['day'] is not None]; up = sorted((r for r in on if r['day'] >= .5 and r['dev'] == 'CLEAN' and r['hd'] != 'alert'), key=lambda r: -r['day']); far = sorted((r for r in rows if r['since'] and r['since'] > 20 and r['dev'] == 'CLEAN' and r['hd'] != 'alert' and not r['new']), key=lambda r: -r['since'])
if sys.argv[1:] == ['check']:
    o = json.loads((D / 'data/film.json').read_text()); L = {r['t']: r for r in rows}
    for k in ('up', 'far'):
        for r in o[k]: n = L.get(r['t']); print(k, r['sym'], 'GONE FROM THE LIST' if not n else f"day {r['day']:+.0f}% → {n['day'] or 0:+.0f}%   since found {r['since']:+.0f}% → {n['since']:+.0f}%   {n['dev']} {n['hd'] or ''}")
    print('on the list', o['n'], '→', len(on), '| up', o['nUp'], '→', sum(r['day'] > 0 for r in on), '| the three now:', [(r['sym'], round(r['day'])) for r in up[:3]]); sys.exit()
def more(r):
    c = json.loads(get(f"/api/card?k=t&a={r['t']}&s=info") or b'{}'); r['card'] = {k: c.get(k) for k in ('found', 'on', 'ath', 'now', 'state')}; r['con'] = [[c['t'][0], c.get('al')] for c in (TH.get(r['t']) or {}).get('con') or []]; r['what'] = ((TH.get(r['t']) or {}).get('kind') or [None])[0]; r['stage'] = ((TH.get(r['t']) or {}).get('stage') or [None])[0]
    p = sorted(json.loads(get(f"https://api.dexscreener.com/tokens/v1/{r['net']}/{r['t']}") or b'[]'), key=lambda p: -((p.get('liquidity') or {}).get('usd') or 0)); r['quote'] = p and p[0]['quoteToken']; r['ds'] = p and (p[0].get('priceChange') or {}).get('h24'); b = get('/api/logo?t=' + r['t']); r['img'] = int(b[:2] == b'\xff\xd8' or b[:4] in (b'\x89PNG', b'RIFF') or b[:3] == b'GIF')
    if r['img']: (D / 'img' / (r['t'] + '.img')).write_bytes(b)
    b = get(f"/api/card?k=t&a={r['t']}&s=front"); Image.open(io.BytesIO(b)).convert('RGB').resize((864, 1080), Image.LANCZOS).save(D / 'img' / (r['t'] + '-front.webp'), quality=92)                  # the card of the site, as it is
keep = {id(r): r for r in up + far[:6]}
with cf.ThreadPoolExecutor(6) as ex: list(ex.map(more, keep.values()))
(D / 'data/film.json').write_text(json.dumps({'at': now, 'n': len(on), 'nUp': sum(r['day'] > 0 for r in on), 'nDown': sum(r['day'] < 0 for r in on), 'up': up, 'far': far[:6]}, indent=1))
print(time.strftime('%d %b %H:%M UTC', time.gmtime(now)), 'on the list', len(on), 'up', sum(r['day'] > 0 for r in on), 'down', sum(r['day'] < 0 for r in on))
for k, L in (('UP', up), ('FAR', far[:6])):
    for r in L: print(f"{k:4}{r['sym']:11}{r['net'][:4]} day {r['day']:+7.1f}% (DS {r['ds']}) {r['fdv']:>9,.0f}  found {r['card']['found']} {r['card']['on']}  peak {r['peak'] or 0:+.0f}% now {r['since'] or 0:+.0f}%  vol {r['vol'] or 0:,.0f} name {r['name']} hd {r['hd']} q {r['quote'] and r['quote']['symbol']} img {r['img']} {r['what']} | {r['stage']} | {[c[0] for c in r['con']]}")

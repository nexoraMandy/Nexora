"""The numbers of TOP SIGNALS BY NETWORK, one reading of the live site -> data.json and img/.   python3 data.py
A signal is counted from the moment NEXORA had it: 24 hours ago, or when NEXORA found the token if that is newer. A token launched today can be up 1,300% "in 24 hours" and down since it was found:
the launch does not count. Only tokens on the list now. Nothing is typed by hand but SHORT, the red flags in few words."""
import concurrent.futures as cf, json, pathlib, subprocess, time
D = pathlib.Path(__file__).resolve().parent; ROOT = D.parents[1]; SITE = 'https://nexorapons.app'; NETS = {'robinhood': 'top', 'base': 'base', 'ink': 'ink'}
def get(p):
    for k in range(5):
        r = subprocess.run(['curl', '-s', '-f', '-m', '25', SITE + p if p[0] == '/' else p], capture_output=True).stdout
        if r: return r
        time.sleep(1 + k)
    return b''
act, mk = json.loads(get('/api/activity')), json.loads(get('/api/market'))['quotes']; now = int(time.time()); TH = json.loads((ROOT / 'data/nexora_theses.json').read_text())['tokens']
rows = []
for net, key in NETS.items():
    assert not act[key]['stale'], net
    for t in act[key]['list']:
        q = mk.get(f"{net}:{t['token']}") or {}; px = q.get('priceUsd') or t['px']; c24 = q['change24h'] if q.get('change24h') is not None else t.get('chg24'); born, found = t['born'], t.get('in') or 0
        fresh = found > now - 86400 and t.get('ip'); g = (px / t['ip'] - 1) * 100 if fresh else c24
        if g is None: continue
        rows.append(dict(t=t['token'], net=net, sym=t['sym'], px=px, fdv=q.get('fdv') or t['fdv'], g=g, c24=c24, base=t['ip'] if fresh else px / (1 + c24 / 100), start=found if fresh else now - 86400, fresh=bool(fresh), born=born, found=found, ip=t.get('ip'), mp=t.get('mp'),
                         dev=t['g']['dev'], web=t.get('web'), x=t.get('xu'), hd=(t.get('hd') or {}).get('lv')))
SHORT = {'MetaMask marked its site as malicious.': 'METAMASK MARKED ITS SITE AS MALICIOUS', 'It is only a meme.': 'IT IS ONLY A MEME', 'The site says the price can fall to zero.': 'MEME, CAN FALL TO ZERO'}
def flag(r):   # the gravest one first: an alert, no audit, what the site admits, nobody to look at
    con = (TH.get(r['t']) or {}).get('con') or []; st = json.loads(get('/api/activity?st=' + r['t']) or b'{}'); f = [x[0] for x in (st.get('site') or {}).get('f') or []]
    if r['hd'] == 'alert': return 'ONE GROUP HOLDS A BIG PART OF IT'
    for c in con:
        if c.get('al'): return SHORT[c['t'][0]]
    if 'AUDIT' in f or any('audit' in c['t'][0].lower() or 'checked the code' in c['t'][0] for c in con): return 'NO OUTSIDE AUDIT'
    for c in con:
        if c['t'][0] in SHORT: return SHORT[c['t'][0]]
    if con: print('WRITE A SHORT ONE:', r['sym'], [c['t'][0] for c in con]); return con[0]['t'][0].rstrip('.').upper()
    if not r['web'] and not r['x']: return 'NO WEBSITE OR X LISTED'
    return None
def more(r):
    o = json.loads(get(f"/api/chart?t={r['t']}&r=d") or b'{}').get('o') or []; L = [[c[0], (c[1] / r['base'] - 1) * 100] for c in o if r['start'] < c[0] + 900 <= now - 300]
    r['line'] = [[0, 0]] + [[round((c[0] + 900 - (now - 86400)) / 3600, 3), round(c[1], 2)] for c in L] + [[24, round(r['g'], 2)]]; r['line'][0][0] = round((r['start'] - (now - 86400)) / 3600, 3); r['flag'] = flag(r)
    b = get('/api/logo?t=' + r['t']); r['img'] = int(b[:2] == b'\xff\xd8' or b[:4] in (b'\x89PNG', b'RIFF') or b[:3] == b'GIF')
    if r['img']: (D / 'img' / (r['t'] + '.img')).write_bytes(b)
top = {n: sorted((r for r in rows if r['net'] == n and r['dev'] == 'CLEAN'), key=lambda r: -r['g'])[:3] for n in NETS}
with cf.ThreadPoolExecutor(5) as ex: list(ex.map(more, [r for v in top.values() for r in v]))
order = sorted(NETS, key=lambda n: top[n][0]['g']); up = sum(r['g'] > 0 for r in rows); down = sum(r['g'] < 0 for r in rows)
(D / 'data.json').write_text(json.dumps({'at': now, 'order': order, 'top': top, 'all': [[r['net'], round(r['g'], 2), r['sym']] for r in sorted(rows, key=lambda r: -r['g'])], 'n': len(rows), 'up': up, 'down': down}))
print(time.strftime('%d %b %H:%M UTC', time.gmtime(now)), 'signals', len(rows), 'up', up, 'down', down, order)
for n in order:
    for r in top[n]: print(f"{n:10}{r['sym']:12} {r['g']:+8.1f}%  (24 h by DEX Screener {r['c24']:+.1f}%)  {'found %.1f h ago' % ((now - r['found']) / 3600)}  base mcap {r['fdv'] * r['base'] / r['px']:,.0f} -> {r['fdv']:,.0f}  max {max(p[1] for p in r['line']):.0f} pts {len(r['line'])} img {r['img']} | {r['flag']} | {r['dev']}")
print('launched today and up on DEX Screener, not since found:', [(r['sym'], r['c24'], round(r['g'])) for r in rows if r['fresh'] and (r['c24'] or 0) > 30 and r['g'] < 0])

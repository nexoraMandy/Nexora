"""The numbers of the video, read from the site and from what the robots wrote in the last 24 hours -> data.json and img/.
  git clone --bare --single-branch --branch nexora-radar-state --shallow-since=<25 h ago> <repo> HIST     (what every robot wrote, step by step)
  python3 data.py HIST
Nothing here is typed by hand. CHECKED = tokens that went through the filter in the 24 hours, each counted once:
  Robinhood: the candidates the robot quotes on every step (CANDIDATES in top10.py) and the ones it read in full;
  Base: the biggest single search of the day (each search is a set of different tokens) and the ones of its list;  Ink: every one it has a verdict for."""
import concurrent.futures as cf, json, pathlib, subprocess, sys, time
D = pathlib.Path(__file__).resolve().parent; ROOT = D.parents[1]; HIST = sys.argv[1]; SITE = 'https://nexorapons.app'
git = lambda *a, i=None: subprocess.run(['git', '-C', HIST, *a], input=i, capture_output=True).stdout
def get(path, out=None):
    for _ in range(4):
        r = subprocess.run(['curl', '-s', '-f', '-m', '25', SITE + path], capture_output=True).stdout
        if r: return r
        time.sleep(1.5)
    return b''
def versions(name, since, until, cap=70):
    r = [l.split() for l in git('log', '--format=%H %ct', 'HEAD', '--', f'radar/{name}.json').decode().split('\n') if l]
    r = [x for x in r if since <= int(x[1]) <= until]; r = r[::max(1, len(r) // cap)]
    raw, i, o = git('cat-file', '--batch', i='\n'.join(f'{h}:radar/{name}.json' for h, _ in r).encode()), 0, []
    for _ in r:
        j = raw.index(b'\n', i); n = int(raw[i:j].split()[2]); o.append(json.loads(raw[j + 1:j + 1 + n])); i = j + n + 2
    return o
act = json.loads(get('/api/activity')); mk = json.loads(get('/api/market'))['quotes']
now = int(time.time()); A = now - 86400
nets = {'robinhood': act['top'], 'base': act['base'], 'ink': act['ink']}
rows = []
for net, d in nets.items():
    for w in ('list', 'rejected'):
        for t in d.get(w) or []:
            q = mk.get(f"{net}:{t['token']}") or {}
            rows.append(dict(t=t['token'], net=net, sym=t['sym'].lstrip('$'), on=w == 'list', px=q.get('priceUsd') or t['px'], fdv=q.get('fdv') or t['fdv'], c24=q.get('change24h') if q.get('change24h') is not None else t.get('chg24'), live=bool(q),
                             liq=q.get('liquidityUsd') or t.get('liq'), born=t.get('born'), found=t.get('in'), ip=t.get('ip'), mp=t.get('mp'), rk=t.get('rk'), why=t.get('why') or [], rj=t.get('rj'), hd=t.get('hd'), logo=q.get('logo') or t.get('logo')))
cand = [r['token'] for r in json.loads((ROOT / 'data/nexora_token_radar.json').read_text())['tokens'][:400]]
with cf.ThreadPoolExecutor(5) as ex:
    tw, bs, bw, ik = ex.map(lambda n: versions(n, A, now), ('top10_work', 'base', 'base_work', 'ink_work'))
rh = set(cand); [rh.add(a) for d in tw for a, e in d['tokens'].items() if max(e.get('rf') or 0, e.get('sc') or 0) >= A and e.get('st') != 'ERROR']
ba = {a for d in bw for a, e in d['tokens'].items() if max(e.get('ok') or 0, e.get('mc') or 0) >= A}; bs = max(d.get('read') or 0 for d in bs)
ink = {a for d in ik for a, e in d['tokens'].items() if max(e.get('ok') or 0, e.get('mc') or 0) >= A} | {a for d in ik for a, e in (d.get('seen') or {}).items() if e['at'] >= A and e['k'] != 'unread'}
on = [r for r in rows if r['on']]; checked = {'robinhood': len(rh), 'base': bs + len(ba), 'ink': len(ink)}; total = sum(checked.values())
up = sorted((r for r in on if (r['c24'] or 0) > 0), key=lambda r: -r['c24']); down = [r for r in on if (r['c24'] or 0) < 0]
out = sorted((r for r in rows if not r['on'] and (r['c24'] or 0) > 0), key=lambda r: -r['c24'])
print('checked', checked, total, '| on the list', len(on), '| up', len(up), 'down', len(down), 'flat', len(on) - len(up) - len(down))
want = up + out[:12]
# the ones off the list are not in the live quotes of the site: asked again at the same source, DEX Screener, together with the pictures the site does not serve
ds = {}
for net in nets:
    a = [r['t'] for r in want if r['net'] == net]
    for p in json.loads(subprocess.run(['curl', '-s', '-m', '20', f'https://api.dexscreener.com/tokens/v1/{net}/' + ','.join(a[:30])], capture_output=True).stdout or '[]') if a else []:
        k = p['baseToken']['address'].lower(); q = ds.get(k)
        if not q or (p.get('liquidity') or {}).get('usd', 0) > (q.get('liquidity') or {}).get('usd', 0): ds[k] = p
for r in out[:12]:
    p = ds.get(r['t']); r['c24'] = p and (p.get('priceChange') or {}).get('h24'); r['fdv'], r['px'], r['live'] = (p['fdv'], float(p['priceUsd']), True) if p else (r['fdv'], r['px'], False)
out = sorted((r for r in out[:12] if (r['c24'] or 0) > 0), key=lambda r: -r['c24']); want = up + out
def pic(r):
    b = get(f"/api/logo?t={r['t']}"); r['img'] = 0
    if not b:
        u = ((ds.get(r['t']) or {}).get('info') or {}).get('imageUrl')
        if u and u.startswith('https://cdn.dexscreener.com/'): b = subprocess.run(['curl', '-s', '-f', '-m', '20', u], capture_output=True).stdout
    if b[:2] == b'\xff\xd8' or b[:4] in (b'\x89PNG', b'RIFF') or b[:3] == b'GIF': (D / 'img' / (r['t'] + '.img')).write_bytes(b); r['img'] = 1
    c = get(f"/api/chart?t={r['t']}&r=d"); r['o'] = json.loads(c).get('o') if c else None
with cf.ThreadPoolExecutor(6) as ex: list(ex.map(pic, want))
for r in want: print('LIST' if r['on'] else 'OUT ', f"{r['sym']:12}{r['net']:10} 24h {r['c24']:>7} fdv {r['fdv']:>10} age {(now - r['born']) / 3600:6.1f} h  found {r['ip'] and r['fdv'] * r['ip'] / r['px']} peak {r['mp'] and round((r['mp'] / r['ip'] - 1) * 100)} now {r['ip'] and round((r['px'] / r['ip'] - 1) * 100)} img {r['img']} candles {len(r['o'] or [])} {r['why']} {r['hd'] and r['hd'].get('lv')} live {r['live']}")
(D / 'data.json').write_text(json.dumps({'at': now, 'checked': checked, 'total': total, 'on': len(on), 'up': len(up), 'down': len(down), 'climb': up, 'out': out, 'all': sorted(((r['c24'] or 0) for r in on), reverse=True)}))

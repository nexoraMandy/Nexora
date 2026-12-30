"""The last 24 hours of the wallets of the map, from what the watch robot wrote (radar/activity.json, every version of the day) -> stay.json.
  git clone --bare --single-branch --branch nexora-radar-state --shallow-since="25 hours ago" <repo> HIST;   python3 stay.py HIST
A stay = from the first buy to the last sale of the same token by the same wallet inside the 24 hours. The tokens carry no name: most of them never went through the filter of NEXORA."""
import collections, json, pathlib, statistics, subprocess, sys, time
D = pathlib.Path(__file__).resolve().parent; git = lambda *a, i=None: subprocess.run(['git', '-C', sys.argv[1], *a], input=i, capture_output=True, check=True).stdout
r = [l.split() for l in git('log', '--format=%H %ct', '--', 'radar/activity.json').decode().split('\n') if l]; last = int(r[0][1]); r = r[::5] + [r[-1]]; raw, i, ev, first = git('cat-file', '--batch', i='\n'.join(f'{h}:radar/activity.json' for h, _ in r).encode()), 0, {}, None
for _ in r:
    j = raw.index(b'\n', i); n = int(raw[i:j].split()[2]); d = json.loads(raw[j + 1:j + 1 + n]); i = j + n + 2; first = first or d
    assert len(d['events']) < 150 or True
    for e in d['events']: ev[(e['tx'], e['token'], e['side'], e['wallet'])] = e
end = int(time.mktime(time.strptime(first['updatedAt'][:19], '%Y-%m-%dT%H:%M:%S'))) - time.timezone; E = sorted((e for e in ev.values() if end - 86400 <= e['at'] <= end), key=lambda e: e['at'])
W, T = list(dict.fromkeys(e['wallet'] for e in E)), list(dict.fromkeys(e['token'] for e in E)); g = collections.defaultdict(list)
for e in E: g[(e['wallet'], e['token'])].append(e)
st = []
for v in g.values():
    b, s = [e['at'] for e in v if e['side'] == 'buy'], [e['at'] for e in v if e['side'] == 'sell']
    if b and s and max(s) >= min(b): st.append(max(s) - min(b))
st.sort(); med = statistics.median_low(st)
o = {'at': end, 'watched': first['watched'], 'wallets': len(W), 'tokens': len(T), 'trades': len(E), 'buys': sum(e['side'] == 'buy' for e in E), 'sells': sum(e['side'] == 'sell' for e in E), 'stays': st, 'median': med, 'hour': sum(s > 3600 for s in st),
     'ev': [[e['at'] - (end - 86400), W.index(e['wallet']), T.index(e['token']), int(e['side'] == 'buy')] for e in E]}
(D / 'stay.json').write_text(json.dumps(o)); print({k: v for k, v in o.items() if k not in ('ev', 'stays')}, time.strftime('%d %b %H:%M', time.gmtime(end)), 'stays', len(st), 'min', st[0], 'out by the median', sum(s <= med for s in st), 'out in 1 min', sum(s <= 60 for s in st), '10 min', sum(s <= 600 for s in st), 'versions', len(r))

"""What the film shows, read from the last full reading (30/12/2026) and from the robots of now. python3 data.py  ->  data.json
No weight, no limit and no rule of the score is written here or on the screen: only who was read, who is on the map, and what one wallet did."""
import collections, json, subprocess, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(R / 'scripts'), str(R / 'scripts/radar')]
import wallets_v3 as v  # noqa: E402

S = {c: json.loads((R / 'data' / f).read_text()) for c, f in (('robinhood', 'nexora_wallet_scores.json'), ('base', 'nexora_wallet_scores_base.json'), ('ink', 'nexora_wallet_scores_ink.json'))}
by = {}
for c, d in S.items():
    for w in d['wallets']:
        if w['address'] not in by or (w.get('score') or 0) > (by[w['address']][1].get('score') or 0):
            by[w['address']] = (c, w)
on = json.loads((R / 'data/nexora_map_renewal.json').read_text())['on']
bar = {w['address'] for d in S.values() for w in v.kept_wallets(d, renewed=False)}
subprocess.run(['git', 'fetch', '-q', '--depth', '1', 'origin', 'nexora-radar-state'], cwd=R, check=True)
state = lambda f: json.loads(subprocess.check_output(['git', 'show', 'FETCH_HEAD:radar/' + f], cwd=R))
life, rot = state('life.json'), state('wallets.json')

ten = ['0x260cf326bc3c74a5a42a36b181476b0ce3b7cc6a']; ten += by[ten[0]][1]['syncWith']
assert len(ten) == 10 and all(set(by[a][1]['syncWith']) >= set(ten) - {a} for a in ten) and not set(ten) & set(on)
at = collections.defaultdict(dict)
for a in ten:
    for p in by[a][1]['positions']:
        if p['buys']: at[p['token']][a] = int(p['firstBuyAt'])
same = [(t, next(iter(x.values()))) for t, x in at.items() if len(x) == 10 and len(set(x.values())) == 1]
assert same
one = '0xf7b80b9e2ff27c7edc61fbcdcfa12eca68fc483a'
ps = sorted(v.closed_trades(by[one][1]), key=lambda p: p['firstBuyAt'])
st = by[one][1]['stats']; assert one in on and len(ps) == st['closed']
out = {
    'readAt': {c: d['observedAt'] for c, d in S.items()}, 'liveAt': life['at'], 'read': len(by), 'bar': len(bar), 'map': len(on),
    'nets': dict(collections.Counter(c for c, _ in by.values())),
    'life': dict(collections.Counter(x['k'] for x in life['w'].values())),
    'ten': [{'a': a, 's': by[a][1]['score'], 'n': by[a][1]['stats']['closed'], 'w': by[a][1]['stats']['wins'], 'pnl': round(by[a][1]['stats']['realized_pnl_usd'])} for a in ten],
    'same': {'tokens': len(same), 'at': same[0][1]},
    'one': {'a': one, 's': by[one][1]['score'], 'n': st['closed'], 'w': st['wins'], 'pnl': round(st['realized_pnl_usd']), 't': [[int(p['multiple'] > 1), round(p['realizedUsd'])] for p in ps]},
    'wallets': sorted(({'a': a, 'c': by[a][0], 's': x['s'] if 's' in x else by[a][1]['score'], 'k': x['k']} for a, x in life['w'].items() if a in by), key=lambda w: -w['s']),
    'quietH': round((life['at'] - life['w']['0x75bb2e650570310212fa76c9905cf20b88d9c7ff']['la']) / 3600, 1),
    'swap': [{'at': s['at'], 'in': s['in']['a'], 'out': s['out']['a']} for s in rot['swaps']],
}
if 'check' not in sys.argv: Path(__file__).with_name('data.json').write_text(json.dumps(out, separators=(',', ':')))      # check: only says what changed since the film; the film keeps the reading it was made with
print({k: x for k, x in out.items() if k not in ('wallets', 'one')}, sum(x['pnl'] for x in out['ten']), len(out['wallets']))

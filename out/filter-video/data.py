"""Everything the film says with a number, read from the site's own robots → data/film.json. python3 data.py STATE_HISTORY.pkl FUNNEL.json LOGOS_DIR
The history is every step the robots wrote in the branch nexora-radar-state in the 24 hours (hist.py reads it from git); the funnel is the market of now over the tokens of the radar
(the same rules of scripts/radar/top10.py) plus the last whole search of the Base robot (its count, base.json 'read')."""
import base64, io, json, os, pickle, sys, time
from collections import Counter
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); H = pickle.load(open(sys.argv[1], 'rb')); FN = json.load(open(sys.argv[2])); LG = sys.argv[3]
T1 = H['base.json'][-1][1]['at'] if len(sys.argv) < 5 else int(sys.argv[4]); T0 = T1 - 86400
tr = {}
for net, f in (('rh', 'top10.json'), ('base', 'base.json')):
    for ct, j in H[f]:
        if j['at'] > T1 + 60: continue
        for k, L in (('L', j['list']), ('R', j['rejected'])):
            for x in L: tr.setdefault(x['token'], dict(sym=x['sym'], net=net, s=[]))['s'].append((j['at'], k, x.get('px'), x.get('why'), x.get('fdv')))
site = []
for t, r in tr.items():
    w = [x for x in r['s'] if T0 <= x[0]]; L = [x for x in w if x[1] == 'L' and x[2]]
    if not L: continue
    e, mx, last = L[0], max(L, key=lambda x: x[2]), w[-1]
    site.append(dict(t=t, sym=r['sym'], net=r['net'], on=last[1] == 'L', peak=mx[2] / e[2] - 1, now=(last[2] / e[2] - 1) if last[2] else None, why=last[3] or [], fdv=[e[4], mx[4], last[4]], at=[e[0], mx[0], last[0]],
                     s=[[round((x[0] - T0) / 86400, 5), round(x[2] / e[2], 5)] for x in w if x[2]]))
site.sort(key=lambda x: -x['peak'])
onn = [x for x in site if x['on']]; out = [x for x in site if not x['on']]; up = [x for x in onn if x['now'] > 0.0005]
rh = [x for x in FN['res'].values() if x['k'] != 'WAIT']                      # not one that is still being read
bw = H['base_work.json'][-1][1]['tokens']; perm = sum(1 for w in bw.values() if w.get('rk') == 'perm' or set(w.get('why') or []) & {'DEEP_CHECK_TOO_WIDE', 'MINTABLE_BY_OWNER'})
base = H['base.json'][-1][1]['read'] - perm                                   # the search leaves out what is on the list; the ones out for good are not counted twice
door = len(rh) + base
def gate(w):
    w = set((w['mk'] or []) + (w['w'] or []) + (w['r'] or []))
    return 0 if w & {'NO_QUOTE', 'VOLUME_24H_LOW', 'LOW_ACTIVITY_6H', 'NO_BUYS_LAST_60_MIN', 'VALUATION_BELOW_MIN', 'VALUATION_ABOVE_MAX', 'WASH_TRADING', 'DRAWDOWN_ABOVE_MAX', 'PRICE_COLLAPSE', 'NO_VALUATION'} else 1 if w & {'POOL_MONEY_LOW', 'LIQUIDITY_BELOW_MIN', 'LIQUIDITY_TO_VALUATION_LOW'} else 3 if w & {'DEV_SOLD', 'DEV_SHARED_DEPLOYER', 'DEV_CLUSTER_TOO_WIDE'} else 2
def logo(t):
    p = f'{LG}/{t}'
    if t in SKIP or not os.path.exists(p): return None
    im = Image.open(p).convert('RGB').resize((200, 200), Image.LANCZOS); b = io.BytesIO(); im.save(b, 'WEBP', quality=88); return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
SKIP = {'0xbc1dc156865167912cf9ea322e7e093928456ae5'}                          # the picture of $YB is a person's face: letters instead
ev = {(e['at'], e['k'], e['sym']): e for f in ('base.json', 'top10.json') for _, j in H[f] for e in j['events']}
life = {}
for s in ('BQC', 'NEWEDEN', 'AGTC'):
    a = max(e['at'] for e in ev.values() if e['sym'] == s and e['k'] == 'in'); z = min(e['at'] for e in ev.values() if e['sym'] == s and e['k'] == 'out' and e['at'] > a)
    r = next(x for x in site if x['sym'] == '$' + s); q = [x for x in tr[r['t']]['s'] if x[1] == 'R' and x[2]]; life[s] = dict(sec=z - a, min=round((z - a) / 60), after=round(100 * (q[-1][2] / q[0][2] - 1), 1), why=next(e['why'] for e in ev.values() if e['sym'] == s and e['k'] == 'out' and e['at'] == z))
D = dict(cut=T1, et=time.strftime('%b %d, %I:%M %p', time.gmtime(T1 - 5 * 3600)), read=door + len(site), door=door, site=len(site), out=len(out), on=len(onn), up=len(up), rh=len(rh), base=base,
         gates=dict(Counter(gate(x) for x in rh)), whys=dict(Counter(w for x in out for w in x['why'])), life=life,
         tokens=[dict(sym=x['sym'], net=x['net'], on=x['on'], up=x in up, peak=round(100 * x['peak'], 1), now=None if x['now'] is None else round(100 * x['now'], 1), why=x['why'][:2], fdv=x['fdv'], at=x['at'], img=logo(x['t']), s=x['s'] if i < 5 else None) for i, x in enumerate(site)])
json.dump(D, open(HERE + '/data/film.json', 'w'), separators=(',', ':'))
print({k: v for k, v in D.items() if k != 'tokens'}); print([(x['sym'], x['peak'], x['now'], x['fdv'], len(x['s'])) for x in D['tokens'][:5]]); print('out', [(x['sym'], x['why']) for x in D['tokens'] if not x['on']]); print('up', [(x['sym'], x['now']) for x in D['tokens'] if x['up']])
assert D['site'] == D['on'] + D['out'] and D['read'] == D['door'] + D['site']

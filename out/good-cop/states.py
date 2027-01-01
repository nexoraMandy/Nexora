"""python states.py OUT.json: every different thing table.py has to draw (30 pictures a second), once; and which picture shows which"""
import json, sys, plan
S, M, seen = {}, {}, {}
def put(s, pre, n): k = json.dumps(s, sort_keys=True); seen.setdefault(k, f'{pre}{len(seen):03d}'); S[seen[k]] = s; M[f'{pre}{n}'] = seen[k]
for n in range(int(35.5 * 30)):
    t = n / 30; s = plan.state(t); f = plan.flight(t)
    if s: put(s, 't', n)
    if f: put(dict(cam=plan.CAM, fly=f[0], table=0), 'f', n)
for i in range(20): a = i / 20 * 6.2832; S[f'coin{i:02d}'] = dict(coin=[round(a, 4), round(.5 + a * .5, 4)], table=0)
json.dump(dict(states=S, at=M), open(sys.argv[1], 'w')); print(len(S), 'pictures to make,', len(M), 'shown')

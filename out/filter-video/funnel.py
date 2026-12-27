"""The tokens the robot reads and never put on the site, with the reason of each one, at the hour it runs → $NXV_WORK/funnel.json (after hist.py)"""
import json,os,sys,time,pickle
from collections import Counter
R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..')); sys.path.insert(0,R+'/scripts/radar'); sys.path.insert(0,R+'/scripts')
import top10,token_gate
S=os.environ['NXV_WORK']
import subprocess
work=json.loads(subprocess.run(['git','-C',R,'show','origin/nexora-radar-state:radar/top10_work.json'],capture_output=True).stdout)
t10=json.loads(subprocess.run(['git','-C',R,'show','origin/nexora-radar-state:radar/top10.json'],capture_output=True).stdout)
policy=json.load(open(R+'/risk-intelligence/policy.json'))
radar,rows=top10.base_radar(); base={r['token']:r for r in rows}
c400=[r['token'] for r in rows[:400]]
want=c400+[t for t,w in work['tokens'].items() if w.get('st')=='CLEAN' or w.get('was') or w.get('cm')]
want=list(dict.fromkeys(want))
m=top10.market_rows(want,base); top10.mark_on(m,work); token_gate.use_standard(t10['std']); token_gate.mark_market(m.values(),policy)
H=pickle.load(open(S+'/hist.pkl','rb'))
shown=set()
for f in('top10.json',):
    for ct,j in H[f]:
        for x in j['list']+j['rejected']: shown.add(x['token'])
shown|={t for t,w in work['tokens'].items() if w.get('was') or w.get('in')}
K=lambda why: 'dev' if set(why)&(top10.SALE|{'DEV_SHARED_DEPLOYER','DEV_CLUSTER_TOO_WIDE','DEEP_TOO_WIDE','DEV_CONTROLS_LIQUIDITY','DEV_UNKNOWN'}) else 'contract' if set(why)&top10.CONTRACT else 'gone' if set(why)&top10.GONE else 'market'
res={}
for t in want:
    if t in shown: continue
    w=work['tokens'].get(t) or {}
    mr=token_gate.market_reasons(m[t],policy) if t in m else ['NO_QUOTE']
    wr=w.get('why') if w.get('st')=='REJECTED' else []
    rr=[x for x in (base.get(t) or {}).get('gateReasons') or [] if x in top10.PERMANENT]
    why=list(mr)+list(wr or [])+list(rr)
    res[t]=dict(sym=(m.get(t) or base.get(t) or {}).get('symbol'),mk=mr,w=wr,r=rr,st=w.get('st'),k=('market' if mr else K((wr or [])+rr)) if why else 'WAIT')
print(len(want),len(shown&set(want)),len(res),Counter(x['k'] for x in res.values()))
print(Counter(z for x in res.values() for z in x['mk']).most_common())
print(Counter(z for x in res.values() for z in (x['w'] or [])).most_common())
print([ (x['sym'],x['st'],x['w'],x['r']) for x in res.values() if x['k']!='market'])
json.dump(dict(at=time.time(),n=len(want),res=res,shown=sorted(shown&set(want))),open(S+'/funnel.json','w'))

"""Every step the robots of the site wrote (branch nexora-radar-state) → $NXV_WORK/hist.pkl. Needs: git fetch origin nexora-radar-state (with its history)"""
import os,subprocess,json,pickle,sys
R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..')); S=os.environ['NXV_WORK']
def git(*a): return subprocess.run(['git','-C',R,*a],capture_output=True,check=True).stdout
out={}
for f in ('top10.json','base.json','top10_work.json','base_work.json','wallets.json'):
    rows=[l.split() for l in git('log','--reverse','--format=%H %ct','origin/nexora-radar-state','--','radar/'+f).decode().splitlines()]
    p=subprocess.Popen(['git','-C',R,'cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    L=[]
    for h,ct in rows:
        p.stdin.write(f'{h}:radar/{f}\n'.encode()); p.stdin.flush()
        hd=p.stdout.readline().split()
        if hd[-1]==b'missing': continue
        d=p.stdout.read(int(hd[2])); p.stdout.read(1)
        j=json.loads(d)
        if f.endswith('_work.json'):
            keep={}
            for t,w in j['tokens'].items():
                keep[t]={k:w.get(k) for k in ('sym','st','why','sc','rf','was','in','rj','rk','ob','cm','ok','tm','ip','mp','ma') if w.get(k) is not None}
                if w.get('row'): keep[t]['sym']=w['row'].get('symbol')
            j={k:j.get(k) for k in ('updatedAt','full','read','events')}; j['tokens']=keep
        L.append((int(ct),j))
    p.stdin.close()
    out[f]=L; print(f,len(L),L[0][0],L[-1][0],flush=True)
pickle.dump(out,open(S+'/hist.pkl','wb'))

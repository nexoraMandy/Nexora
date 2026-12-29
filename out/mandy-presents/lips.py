"""Is the mouth where the letters want it?  M, B, P: the lips together (about .6 mm between the inner points is a mouth at rest); A, O: apart. From the 203 points of each face made.   PIC=b12 python3 lips.py"""
import os,sys,numpy as np; sys.path[:0]=[os.environ.get('ACT',os.path.dirname(os.path.abspath(__file__))),os.environ['KIT3']]; import act
W=os.environ['NXV_WORK']; pic=os.environ['PIC']; bad=[];C=[];O=[]
def gap(k,f):
    p=f'{W}/raw/{k}/{f:04d}.npy'
    if not os.path.exists(p): return None
    q=np.load(p); eye=np.hypot(*(q[197]-q[198])); I=q[84:108]; x0,x1=I[:,0].min(),I[:,0].max(); m=(I[:,0]>x0+.3*(x1-x0))&(I[:,0]<x1-.3*(x1-x0)); c=I[m]; mid=np.median(c[:,1]); return (c[c[:,1]>mid,1].mean()-c[c[:,1]<=mid,1].mean())/eye*62
for k in act.SHOTS:
    if act.SHOTS[k]['pic']!=pic: continue
    for n,*_ in act.SHOTS[k]['say']:
        h,tx,sh,(a,z)=act.VO[n]; L=act.P.spoken(h,tx)
        for p,q,c in L:
            if not a-.02<p<z: continue
            t=(p+q)/2+sh+(.025 if c=='M' else -.02 if c in 'BP' else 0); f=int(round((t-act.SHOTS[k]['a'])*60)); g=[gap(k,x) for x in range(f-4,f+5)]; g=[x for x in g if x is not None]
            if not g: continue
            if c in 'MBP': C.append(min(g)); (min(g)>1.3) and bad.append((n,c,round(t,2),round(min(g),1)))
            if c in 'AO': O.append(max(g)); (max(g)<2.) and bad.append((n,c,round(t,2),round(max(g),1)))
print(pic,'shut (mm)',np.round(C,1),'open',np.round(O,1)); print('look at',bad)

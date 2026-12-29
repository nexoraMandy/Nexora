"""Five seconds of her: she is looking aside, notices you, turns, half a smile, the wink with the small dip of the head, and the smile opens."""
import os,sys,numpy as np
sys.path.insert(0,os.environ['KIT3']); import perform as P
P.take=lambda h,m,n:(np.zeros((120,21,3)),np.zeros((120,3)))          # nobody speaks: only what she does and the slow drift of a person who stands
FPS,DUR=60,5.0
SHOT=dict(rig='N',a=0.,b=DUR,seed=4,cold=0.,still=.15,stare=1,mum=1,
  head=[(0,2.5,-15.,-2.6),(.42,2.5,-15.4,-2.8),(1.22,-1.4,2.2,1.2),(2.10,-1.8,2.6,1.8),(2.52,-2.6,2.2,2.2),(2.92,3.4,.6,4.4),(3.42,.2,1.2,3.4),(4.15,-2.2,-1.6,-2.6),(5.2,-1.8,-1.8,-2.9)],
  look=[(0,21,-5),(.30,24,-4),(.60,0,0)],
  blink=[.62,2.02], wink=(2.80,.17), breath=[.35,3.55],
  feel=[(.0,{'smile':-.05,'browL':.0},.1),(.72,{'brow':3.2},.30),(1.25,{'brow':.6},.5),(1.35,{'smile':.12,'smirk':.35},.6),(2.36,{'smile':.20,'smirk':.80},.45),(3.22,{'smirk':.15},.6),(3.28,{'smile':.88,'open':.62,'squint':.35,'brow':1.6},.75)])
S=P.play(SHOT,{}); N=len(S['dp'])
KEYS=('dp','dy','dr','ax','ay','smile','brow','kl','kr','sq','arch')
frame=lambda f:{**{k:float(S[k][f]) for k in KEYS},'E':S['E'][f]}
if __name__=='__main__':
    print(N); np.set_printoptions(precision=2,suppress=True,linewidth=170)
    for f in range(0,N,12): print(f/60,[round(float(S[k][f]),2) for k in KEYS],[round(float(S[k][f]),2) for k in ('br','by','bz','bx')])

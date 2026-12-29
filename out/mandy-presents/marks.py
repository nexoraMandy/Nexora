import os,json,numpy as np,cv2
from PIL import Image
W=os.environ['NXV_WORK']; q=np.load(W+'/q.npy'); im=np.array(Image.open(W+'/src.png')).astype(np.float32)/255; g=im.mean(-1)
def eye(o,brow):
    up=q[o:o+13]; lo=np.r_[q[o:o+1],q[o+13:o+24][::-1],q[o+12:o+13]]; up,lo,b=[v[np.argsort(v[:,0])] for v in (up,lo,q[brow])]; X=np.r_[up[0,0]-6,np.linspace(up[0,0],up[-1,0],9),up[-1,0]+7]; u,l=[np.interp(X,v[:,0],v[:,1]) for v in (up,lo)]; u[0]-=.5; l=np.maximum(l,u+.8)
    return [[round(float(v),1) for v in r] for r in np.c_[X,u-.5,l,np.interp(X,b[:,0],b[:,1])]]
E=dict(l=eye(0,[145,*range(155,165)]),r=eye(24,[165,*range(174,185)]))
def iris(e,i):                                        # the circle whose edge steps most from dark to light, where the lids let it be seen
    T=np.array(E[e]); best=(-9,)
    s=cv2.GaussianBlur(g,(0,0),1.)
    for R in np.arange(17,25,.5):
        for dx in np.arange(-6,6.1,1):
            for dy in np.arange(-6,6.1,1):
                cx,cy=q[i]+[dx,dy]; th=np.linspace(0,2*np.pi,72,endpoint=False); x,y=cx+R*np.cos(th),cy+R*np.sin(th); ok=(y>np.interp(x,T[:,0],T[:,1])+4)&(y<np.interp(x,T[:,0],T[:,2])-2)
                if ok.sum()<14: continue
                at=lambda r:cv2.remap(s,(cx+r*np.cos(th)).astype(np.float32),(cy+r*np.sin(th)).astype(np.float32),cv2.INTER_LINEAR).ravel()
                v=(at(R+2.5)-at(R-2.5))[ok].mean()
                if v>best[0]: best=(v,cx,cy,R)
    v,cx,cy,R=best; Y,X=np.mgrid[0:g.shape[0],0:g.shape[1]]; m=(np.hypot(X-cx,Y-cy)<R*.75)&(Y>np.interp(X,T[:,0],T[:,1])+4); k=np.where(m,cv2.GaussianBlur(g,(0,0),1.5),0); y,x=np.unravel_index(k.argmax(),k.shape); print(e,best,'light',x,y,k.max())
    return [round(float(cx),1),round(float(cy),1),float(R),[float(x),float(y)]]
R=dict(l=iris('l',197),r=iris('r',198)); json.dump(dict(pic=os.environ.get('PIC','b07'),eye=E,iris=R,pt=[R['l'][:2],R['r'][:2],q[201].tolist(),q[48].tolist(),q[66].tolist()]),open(os.environ['KIT3']+'/marks.json','w'))
v=(im*255).astype(np.uint8).copy(); z=4; v=cv2.resize(v[440:600,500:920],None,fx=z,fy=z,interpolation=cv2.INTER_CUBIC); o=v.copy()
for e in 'lr':
    T=np.array(E[e]); 
    for j,c in ((1,(0,255,0)),(2,(255,255,0)),(3,(0,200,255))): cv2.polylines(v,[((T[:,[0,j]]-[500,440])*z).astype(int)],False,c,1,cv2.LINE_AA)
    x,y,r,_=R[e]; cv2.circle(v,(int((x-500)*z),int((y-440)*z)),int(r*z),(255,0,0),1,cv2.LINE_AA)
Image.fromarray(np.vstack([o,v])).save(W+'/look3.jpg',quality=92)

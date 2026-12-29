"""The official picture b07 (hands in the pockets), as it is: made four times larger, no lipstick, no grey.   prep.py up i n | prep.py join | prep.py src"""
import os,sys,glob,json,numpy as np,cv2
from PIL import Image
sys.path.insert(0,os.environ['KIT3']); W=os.environ['NXV_WORK']; PIC=os.environ.get('PIC','b07'); X0,X1=int(os.environ.get('X0',330)),int(os.environ.get('X1',950))
import face18 as f
a=np.array(Image.open(glob.glob(os.environ['SITE']+'/assets/mt/'+PIC+'.*.webp')[0]).convert('RGBA')).astype(np.float32)/255
al=a[...,3]
if sys.argv[1]=='up':
    i,n=int(sys.argv[2]),int(sys.argv[3]); rgb=a[...,:3].copy()
    # colour carried outside the figure, so the edge does not pick up black
    m=(al>.6).astype(np.uint8); q=rgb.copy()
    k=m[...,None].astype(np.float32); num,den=rgb*k,k[...,0].copy(); o=rgb*k; have=k[...,0].copy()
    for s in (1.5,3,6,12,30,80):
        A,B=cv2.GaussianBlur(num,(0,0),s),cv2.GaussianBlur(den,(0,0),s); w=(1-have)*np.clip(B*20,0,1); o+=A/(B[...,None]+1e-6)*w[...,None]; have+=w
    rgb=o[:,X0:X1].astype(np.float32); H=rgb.shape[0]; T=112; s=f.S('real_esrgan_x4',1)
    for y in list(range(0,H,T))[i::n]:
        y0,y1=max(0,y-12),min(H,y+T+12); r=f.up(s,rgb[y0:y1],tile=155); np.save(f'{W}/up{y}.npy',r[(y-y0)*4:(min(H,y+T)-y0)*4].astype(np.float16)); print(y,flush=True)
if sys.argv[1]=='join':
    ys=sorted(int(os.path.basename(p)[2:-4]) for p in glob.glob(W+'/up*.npy')); A=np.concatenate([np.load(f'{W}/up{k}.npy') for k in ys]).astype(np.float32)
    m=cv2.resize(al[:,X0:X1],(A.shape[1],A.shape[0]),interpolation=cv2.INTER_CUBIC); m=np.clip((cv2.GaussianBlur(m,(0,0),2.)-.30)/.45,0,1)
    np.savez(W+'/body.npz',rgb=(A.clip(0,1)*255+.5).astype(np.uint8),a=(m*255+.5).astype(np.uint8)); g=A*m[...,None]+.82*(1-m[...,None]); Image.fromarray((g.clip(0,1)*255).astype(np.uint8)).save(W+'/body.png'); print(A.shape)
if sys.argv[1]=='src':
    import base; Z=np.load(W+'/body.npz'); A,m=Z['rgb'].astype(np.float32)/255,Z['a'].astype(np.float32)/255
    q=base.land(A,((640-X0)*4-20,500),224); e=np.stack([q[:24].mean(0),q[24:48].mean(0)]); print('eyes',e)
    E=base.EYES; z=complex(*(E[1]-E[0]))/complex(*(e[1]-e[0])); M=np.array([[z.real,-z.imag,0],[z.imag,z.real,0]]); M[:,2]=E.mean(0)-M[:,:2]@e.mean(0); np.save(W+'/M.npy',M); print('scale %.3f turned %.2f'%(abs(z),np.degrees(np.angle(z))))
    # some of the pictures were lit with a blue lamp from behind: on a plain studio it reads as dyed hair. Above the hood, what is more blue than the rest becomes the grey it would be
    Y,X=np.mgrid[0:A.shape[0],0:A.shape[1]].astype(np.float32); sy=M[1,0]*X+M[1,1]*Y+M[1,2]; up_=np.clip((float(os.environ.get('HOOD',850))-sy)/24,0,1); bl=np.clip((A[...,2]-np.maximum(A[...,0],A[...,1])*1.10-.004)/.03,0,1); bl=cv2.GaussianBlur(bl,(0,0),1.5)*up_
    gy=np.clip(A[...,0]*.45+A[...,1]*.50+A[...,2]*.05,0,1); A=A*(1-bl[...,None])+(np.minimum(gy,.05+.35*gy)[...,None]*np.array([1.,1.,1.07],np.float32))*bl[...,None]; np.savez(W+'/body.npz',rgb=(A.clip(0,1)*255+.5).astype(np.uint8),a=Z['a'])
    big=cv2.warpAffine(A,M,(1440,1320),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).clip(0,1); mm=cv2.warpAffine(m,M,(1440,1320),flags=cv2.INTER_LINEAR)
    q=base.land(big,(703,600),212); G=big*mm[...,None]+np.array([.78,.80,.83])*(1-mm[...,None]); Image.fromarray((G*255).clip(0,255).astype(np.uint8)).save(W+'/src.png'); np.save(W+'/q.npy',q); np.save(W+'/srca.npy',mm.astype(np.float16))
    src=open(os.environ['KIT3']+'/base.py').read(); s=src.index('    def eye(o'); code=src[s:src.index("if __name__")]; import textwrap; ns=dict(np=np,json=json,q=q,PIC=PIC,D=os.environ['KIT3']); exec(textwrap.dedent(code),ns)

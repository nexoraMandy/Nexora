import numpy as np,glob
from PIL import Image,ImageFilter
from multiprocessing import Pool
import os;os.chdir(os.path.dirname(os.path.abspath(__file__)));R='../../assets/mt/'
def one(a):
    k,side=a
    im=Image.open(glob.glob(R+k+'.*.webp')[0]).convert('RGBA');im=im.resize((im.width*2,im.height*2),Image.LANCZOS)
    rgb=im.convert('RGB').filter(ImageFilter.UnsharpMask(2.2,70,2));A=np.asarray(im)[...,3].astype(np.float32)/255
    c=(np.asarray(rgb).astype(np.float32)/255)**2.2;h,w=A.shape
    y,x=np.mgrid[0:h,0:w].astype(np.float32);cx=(A*x).sum()/A.sum()
    # key from up and left, shadow growing to the other side and to the feet
    k1=np.clip(1.12-.42*np.clip((x-cx)/520*side,-1,1),.55,1.5)*np.clip(1.12-.62*np.clip((y-h*.42)/(h*.6),0,1),.3,1.2)
    c=c*k1[...,None]
    bl=lambda a,r:np.asarray(Image.fromarray((np.clip(a,0,1)*255).astype('uint8')).filter(ImageFilter.GaussianBlur(r))).astype(np.float32)/255
    def rim(dx,dy,r,p):
        s=np.roll(np.roll(bl(A,r),dx,1),dy,0);return np.clip(A-s,0,1)**p
    luma=(c.mean(-1)**.45)
    c=c+(rim(16,10,9,1.25)*(.35+luma))[...,None]*np.array([.45,.62,1.6])*.85     # cold, from the left and above
    c=c+(rim(-13,7,8,1.35)*(.35+luma))[...,None]*np.array([.20,1.15,.72])*.62       # green, from the right
    c=np.clip(c,0,None);c=(c*(1+c/2.2))/(1+c)
    o=np.dstack([np.clip(c,0,1)**(1/2.2)*1.0,A]);Image.fromarray((np.clip(o,0,1)*255).astype('uint8'),'RGBA').save(k+'.png')
Pool(3).map(one,[('b04',1),('b12',1)])

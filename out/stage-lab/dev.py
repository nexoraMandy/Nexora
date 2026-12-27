import OpenEXR
import cv2,numpy as np,sys
def exr(p): q=OpenEXR.File(p).channels(); q=q.get('RGBA') or q.get('RGB'); return q.pixels[...,2::-1].astype(np.float32)
# python dev.py in.exr out.png x0 y0 scale pose [exposure]   -> tone + her over it
def tone(x,ex=1.):
    x=np.maximum(x,0)*ex; l=x.max(-1,keepdims=True); y=1-np.exp(-x*1.0); y=y*.6+ (x/(1+l))*.4; return np.where(y<.0031308,y*12.92,1.055*np.maximum(y,1e-6)**(1/2.4)-.055)
def grade(rgb,a,shade=.62):
    h=a.shape[0]; yy=np.linspace(0,1,h)[:,None,None]; t=np.clip((yy-.30)/.70,0,1); k=1.04*(1-t)+shade*t; g=rgb.copy(); lum=g@np.array([.114,.587,.299]); g=lum[...,None]+(g-lum[...,None])*.93
    warm=np.array([.93,1.0,1.05]); cold=np.array([1.10,.98,.90]); return np.clip(g*k*(warm*(1-t)+cold*t),0,1)
def contact(im,a,x0,y0,s,k=.72):                       # the dark line where each sole meets the floor
    h,w=a.shape; m=(a>.5).astype(np.float32); m[1086:]=0; b=np.where(m.any(0),h-1-np.argmax(m[::-1]>0,0),0); band=np.zeros((h+60,w),np.float32)
    for x in range(w):
        if b[x]>1025: band[b[x]-9:b[x]+5,x]=1
    band=np.clip(cv2.GaussianBlur(band,(0,0),7,sigmaY=3.2)*1.5,0,1)*k+np.clip(cv2.GaussianBlur(band,(0,0),26,sigmaY=9)*1.6,0,1)*.38; A=cv2.warpAffine(np.clip(band,0,.9),np.float32([[s,0,-x0*s],[0,s,-y0*s]]),(im.shape[1],im.shape[0]),flags=cv2.INTER_AREA)
    return im*(1-A[...,None])
if __name__=='__main__':
    i,o,x0,y0,s,pose=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5]),sys.argv[6]; ex=float(sys.argv[7]) if len(sys.argv)>7 else 1.
    im=tone(exr(i),ex)
    if pose!='-':
        f=cv2.imread(f'f/{pose}_rgba.png',cv2.IMREAD_UNCHANGED).astype(np.float32)/255; a=f[...,3]; im=contact(im,a,x0,y0,s); g=grade(f[...,:3],a); p=np.dstack([g*a[...,None],a]); p=cv2.warpAffine(cv2.GaussianBlur(p,(0,0),max(.01,.45/s-.4)) if s<.8 else p,np.float32([[s,0,-x0*s],[0,s,-y0*s]]),(im.shape[1],im.shape[0]),flags=cv2.INTER_LINEAR)
        im=im*(1-p[...,3:])+p[...,:3]
    cv2.imwrite(o,(np.clip(im,0,1)*255+.5).astype(np.uint8))

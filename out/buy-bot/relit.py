"""Mandy of the site in the light of a scene.  relit(path, scale, left rim, right rim, …) → RGBA float, colour in linear light, straight alpha"""
import numpy as np
from PIL import Image, ImageFilter
bl=lambda a,r:np.asarray(Image.fromarray(np.clip(a,0,1).astype(np.float32),'F').filter(ImageFilter.GaussianBlur(r)) if 0 else Image.fromarray((np.clip(a,0,1)*255).astype('uint8')).filter(ImageFilter.GaussianBlur(r))).astype(np.float32)/255
def relit(im,h,L=(.45,.62,1.6),R=(.2,1.15,.72),l=.85,r=.62,side=1,low=.62,key=1.1,cut=None,tint=None):
    """h: height in pixels; L, R: colour of the light on her left and right edge; side: where the key comes from (1: left)"""
    if isinstance(im,str):im=Image.open(im).convert('RGBA')
    if cut:im=im.crop((0,0,im.width,int(im.height*cut)))
    w=round(im.width*h/im.height);im=im.resize((w,h),Image.LANCZOS);A=np.asarray(im)[...,3].astype(np.float32)/255;A=np.clip((A-.06)/.9,0,1)
    c=(np.asarray(im.convert('RGB')).astype(np.float32)/255)**2.2;y,x=np.mgrid[0:h,0:w].astype(np.float32);cx=(A*x).sum()/A.sum();u=h/900
    c=c*(np.clip(key-.40*np.clip((x-cx)/(430*u)*side,-1,1),.5,1.5)*np.clip(1.12-low*np.clip((y/h-.36)/.6,0,1),.2,1.2))[...,None]
    if tint is not None:c=c*np.array(tint,np.float32)
    rim=lambda dx,dy,q:np.clip(A-np.roll(np.roll(bl(A,q*u),round(dx*u),1),round(dy*u),0),0,1)
    lu=c.mean(-1)**.45;g=(.30+lu)*(1-.62*np.clip(lu,0,1))*1.5        # a thin bright line and a faint wide one; bright skin takes less of it
    c=c+((rim(5,4,2.6)**1.1+rim(13,8,8)**1.5*.24)*g)[...,None]*np.array(L)*l+((rim(-5,3,2.6)**1.1+rim(-12,7,8)**1.5*.24)*g)[...,None]*np.array(R)*r
    c=np.clip(c,0,None);return np.dstack([c,A]).astype(np.float32)
def save(a,p):Image.fromarray((np.clip(np.dstack([np.clip(a[...,:3],0,1)**(1/2.2),a[...,3]]),0,1)*255).astype('uint8'),'RGBA').save(p)

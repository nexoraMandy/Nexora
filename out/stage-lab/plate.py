# plate.py SCENE POSE -> r/SCENE-POSE.webp : the wide view with the detailed part laid in (soft edge), window -450..4100 x -1000..1750 cut to two files: d (detail) and w (wide)
import sys,cv2,numpy as np; sys.path.insert(0,'.'); from dev import *
s,p=sys.argv[1:3]; d=tone(exr(f'r/{s}-{p}-d.exr')); w=tone(exr(f'r/{s}-w.exr')); k=.5; F=tone(exr(f'r/{s}-{p}-f.exr')); yf=round((820+900)*.7); t=np.clip((np.arange(len(F))/ (90*.7)),0,1)[:,None,None]; F=F[:len(d)-yf]; t=t[:len(F)]; d[yf:yf+len(F)]=d[yf:yf+len(F)]*(1-t)+F*t      # the floor with her shadow, over the first picture
im=cv2.imread(f'f/{p}_rgba.png',-1).astype(np.float32)/255; d=contact(d,im[...,3],-450,-900,.7)
W,H=round(4550*k),round(2750*k); o=cv2.resize(w,(W,H),interpolation=cv2.INTER_CUBIC); D=cv2.resize(d,(round(1700*k),round(2600*k)),interpolation=cv2.INTER_AREA); h,x=D.shape[:2]; y0=round(100*k)
a=np.ones((h,x),np.float32); n=round(160*k); a[:, -n:]*=np.linspace(1,0,n)[None]; a[:n]*=np.linspace(0,1,n)[:,None]; o[y0:y0+h,:x]=o[y0:y0+h,:x]*(1-a[...,None])+D*a[...,None]
rng=np.random.default_rng(1); f=lambda i:(np.clip(i+rng.normal(0,.0035,i.shape[:2])[...,None],0,1)*255+.5).astype(np.uint8)     # a breath of grain: no bands in the dark
cv2.imwrite(f'r/{s}-{p}.webp',f(o),[cv2.IMWRITE_WEBP_QUALITY,96]); cv2.imwrite(f'r/{s}-{p}-d.webp',f(d),[cv2.IMWRITE_WEBP_QUALITY,96]); import os; print(s,p,[os.path.getsize(f'r/{s}-{p}{e}.webp')//1024 for e in ('','-d')],'KB')

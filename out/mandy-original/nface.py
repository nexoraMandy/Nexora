"""Her own face: the engine of the films (mandy-3d/face.py) without the lipstick, the greys and the cold.   nface.py lab OUT 'dict(…)' …   |   nface.py gen i n"""
import os,sys,json,numpy as np,cv2
from PIL import Image
sys.path.insert(0,os.environ['KIT3']); W=os.environ['NXV_WORK']; av=sys.argv; sys.argv=av[:1]
import importlib.util
_s=importlib.util.spec_from_file_location('kitface',os.environ['KIT3']+'/face.py'); K=importlib.util.module_from_spec(_s); _s.loader.exec_module(K); sys.argv=av
RG=(705,600,1060); K.f18.RIG['N']=RG; K.RIG['N']=RG
class N(K.Face):
    def paint(s,im,p): return im
    def hairs(s,im,p): return im
if __name__=='__main__':
    if av[1]=='lab':
        import time; L=N('N'); P=[eval(x) for x in av[3:]]; c=(200,170,824,794); n=min(4,len(P)); o=Image.new('RGB',(560*n,560*-(-len(P)//n)))
        for i,m in enumerate(P):
            t=time.time(); im=L.frame(m); print(m,round(time.time()-t,2)); o.paste(Image.fromarray((im*255).astype(np.uint8)).crop(c).resize((560,560),3),(i%n*560,i//n*560))
        o.save(av[2],quality=93)
    if av[1]=='gen':
        import act; i,n=int(av[2]),int(av[3]); k=int(av[4]) if len(av)>4 else 1; L=N('N'); d=W+'/raw'; os.makedirs(d,exist_ok=True)
        J=(['rest'] if i==0 else [])+list(range(0,act.N,k))[i::n]
        for j in J:
            p=f'{d}/{j if j=="rest" else format(j,"04d")}'
            if os.path.exists(p+'.npy'): continue
            im=L.frame({} if j=='rest' else act.frame(j)); cv2.imwrite(p+'.png',(im[...,::-1]*255+.5).clip(0,255).astype(np.uint8)); np.save(p+'.npy',L.pts)

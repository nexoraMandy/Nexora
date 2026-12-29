"""Puts her together: the living face on the official picture, the breath, the turn of the shoulders, the hair and the cords that come late, a plain light studio. No grade, no grain, no lipstick.
film.py still OUT t t t …   |   film.py part i n   |   film.py join OUT"""
import os,sys,json,subprocess,numpy as np,cv2
from PIL import Image
W=os.environ['NXV_WORK']; cv2.setNumThreads(1); f32=np.float32
import act; S=act.S; N=act.N; FPS=60; OW,OH=1080,1350
OX,OY,CW,CH=-600,-20,2560,3760                                              # the canvas, in the px of src.png
RG=(705,600,1060); PX,PY,PS=RG[0]-RG[2]//2-OX,RG[1]-RG[2]//2-OY,RG[2]
BG=np.array([.78,.80,.83],f32); CX=723-OX
def sm(x,a,b): k=np.clip((x-a)/(b-a),0,1); return k*k*(3-2*k)
def ss(x,a,b): k=np.clip((x-a)/(b-a),0,1); return k*k*k*(k*(6*k-15)+10)
def spring(x,f,z):
    w=2*np.pi*f; p,v=x[0],0.; o=[]
    for u in np.repeat(x,4): v+=(w*w*(u-p)-2*z*w*v)/240; p+=v/240; o.append(p)
    return np.array(o[3::4])
T=np.arange(N)/FPS
yaw=S['dy']; late=spring(yaw+.6*S['dr'],2.1,.30)-(yaw+.6*S['dr'])               # the ends of the hair
by=1.25*S['by']; bz=.55*S['bz']+.35*np.sin(2*np.pi*T/6.5+.4); torso=-by*9-bz*26; cord=spring(torso,1.15,.16)-torso
def canvas():
    p=W+'/canvas.npz'
    if not os.path.exists(p):
        Z=np.load(W+'/body.npz'); M=np.load(W+'/M.npy').copy(); M[:,2]-=[OX,OY]; rgb=cv2.warpAffine(Z['rgb'],M,(CW,CH),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(f32)/255; a=cv2.warpAffine(Z['a'],M,(CW,CH),flags=cv2.INTER_LINEAR).astype(f32)/255
        r=np.random.default_rng(3); n=r.standard_normal((CH,CW)).astype(f32); g=cv2.GaussianBlur(n,(0,0),1.5)*5.2+cv2.GaussianBlur(n,(0,0),sigmaX=5.,sigmaY=1.1)*7.; n2=r.standard_normal((CH//3,CW//3)).astype(f32); g+=1.0*cv2.resize(cv2.GaussianBlur(n2,(0,0),2.)*6,(CW,CH),interpolation=cv2.INTER_CUBIC)*.35
        mx,mn=rgb.max(-1),rgb.min(-1); blue=np.clip((rgb[...,2]-np.maximum(rgb[...,0],rgb[...,1])-.12)/.15,0,1); blue=cv2.GaussianBlur(cv2.erode(blue,np.ones((5,5))),(0,0),2)
        rgb=rgb*(1+.055*g*blue)[...,None]                                    # the wool of the inside of a sweatshirt: the enlarged picture had lost it
        foil=np.clip((.40-(mx-mn)/(mx+.02))/.12,0,1)*np.clip((mx-.25)/.15,0,1); foil[:1330]=0; foil[1980:]=0; foil=cv2.GaussianBlur(cv2.morphologyEx(foil,cv2.MORPH_OPEN,np.ones((9,9))),(0,0),2.5)
        np.savez(p,rgb=(rgb.clip(0,1)*255+.5).astype(np.uint8),a=(a*255+.5).astype(np.uint8),foil=(foil*255).astype(np.uint8))
    Z=np.load(p); return Z['rgb'].astype(f32)/255,Z['a'].astype(f32)/255,Z['foil'].astype(f32)/255
C,A,FO=canvas(); C0=C[PY:PY+PS,PX:PX+PS].copy(); A0=A[PY:PY+PS,PX:PX+PS].copy()
rd=lambda n:cv2.imread(f'{W}/raw/{n}.png')[...,::-1].astype(f32)/255; g8=lambda a:(cv2.cvtColor(cv2.resize(a,(512,512),interpolation=cv2.INTER_AREA),cv2.COLOR_RGB2GRAY)*255).astype(np.uint8)
def skin(o,w=1.):
    """the blue of the cloth had crept onto her neck: skin is never more blue than green"""
    r,g,b_=o[...,0],o[...,1],o[...,2]; k=np.clip((r-b_)/.05,0,1)*np.clip((r-.10)/.10,0,1)*w; o=o.copy(); o[...,2]=b_*(1-k)+np.minimum(b_,g*.94)*k; o[...,0]=r*(1-k)+np.minimum(r,g*1.52+.02)*k; return o
def comb(c,a):
    """single hairs, drawn along the way the hair falls: noise smeared along the direction read in the picture itself"""
    p=W+'/comb.npy'
    if os.path.exists(p): return np.load(p)
    g=c.mean(-1); hair=np.clip((.30-cv2.GaussianBlur(g,(0,0),2))/.08,0,1)*(c[...,2]-c[...,:2].max(-1)<.08)*np.clip(a*2-1,0,1); hair[760:]=0; s_=cv2.GaussianBlur(np.log(g+.03),(0,0),2.); gx,gy=cv2.Sobel(s_,cv2.CV_32F,1,0),cv2.Sobel(s_,cv2.CV_32F,0,1); q=lambda v:cv2.GaussianBlur((v*hair).astype(f32),(0,0),13); xx_,yy_,xy=q(gx*gx),q(gy*gy),q(gx*gy)
    Y,X=np.mgrid[0:c.shape[0],0:c.shape[1]].astype(f32); u=(X-530)/390; vx,vy=np.tanh(1.5*u)*(1.5*np.exp(-np.maximum(Y-30,0)/150)+.22*np.clip(1.-(Y-60)/520,-.7,1)),np.ones_like(X)      # where the picture says nothing: from the crown down and out, and in again at the tips
    th=.5*np.arctan2(2*xy,xx_-yy_)+np.pi/2; tx,ty=np.cos(th),np.sin(th); f_=np.sign(tx*vx+ty*vy); coh=np.hypot(xx_-yy_,2*xy)/(xx_+yy_+1e-6); k=0.*coh; dx_,dy_=vx*(1-k)+tx*f_*k,vy*(1-k)+ty*f_*k; dx_,dy_=cv2.GaussianBlur(dx_,(0,0),5),cv2.GaussianBlur(dy_,(0,0),5); n=np.hypot(dx_,dy_)+1e-6; dx_,dy_=dx_/n,dy_/n
    r=np.random.default_rng(8).standard_normal(g.shape).astype(f32); r=cv2.GaussianBlur(r,(0,0),.75); o=r.copy()
    for d in (1,-1):
        px,py=X.copy(),Y.copy()
        for i in range(60): ax=cv2.remap(dx_,px,py,1,borderMode=1); ay=cv2.remap(dy_,px,py,1,borderMode=1); px+=d*1.6*ax; py+=d*1.6*ay; o+=cv2.remap(r,px,py,1,borderMode=1)
    o=o-cv2.GaussianBlur(o,(0,0),5); o/=o.std(); o=np.clip(o,-2.5,2.5)*hair; np.save(p,o.astype(f32)); return o
C=skin(C,(np.mgrid[0:CH,0:CW][0]<1330).astype(f32)); C0=C[PY:PY+PS,PX:PX+PS].copy(); COMB=comb(C0,A0); C0=np.clip(C0*(1+.105*COMB[...,None])+.0025*COMB[...,None],0,1)
R0=rd('rest'); G0=g8(R0); dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); dis.setFinestScale(0); yy,xx=np.mgrid[0:PS,0:PS].astype(f32); up=lambda a:cv2.resize(a,(PS,PS),interpolation=cv2.INTER_CUBIC); b=lambda a,s:cv2.GaussianBlur(a,(0,0),s); R0p=up(R0)
e=np.minimum(np.minimum(xx,PS-1-xx)/70,(PS-1-yy)/130); EDGE=sm(e,.05,1.); FIX=(sm(np.abs(xx-530),205,300)*sm(yy,778,822)).astype(f32)
def patch(f):
    """the head of this frame → colour, matte (PS × PS)"""
    n=f'{f:04d}'; R=rd(n); pts=np.load(f'{W}/raw/{n}.npy')*PS/1024; F=dis.calc(g8(R),G0,None); R5=cv2.resize(R,(512,512),interpolation=cv2.INTER_AREA); hm=(np.clip((.26-R5.mean(-1))/.06,0,1)*(R5[...,2]-R5[...,:2].max(-1)<.07)*(np.mgrid[0:512,0:512][0]<400)).astype(f32); Fh=b(F*hm[...,None],15)/(b(hm,15)[...,None]+1e-4); kh=np.clip(b(cv2.erode(hm,np.ones((3,3))),2.5)*1.6,0,1)[...,None]; F=up(b(F,2.2)*(1-kh)+Fh*kh)*(PS/512)*(1-FIX[...,None]); mx,my=xx+F[...,0],yy+F[...,1]; w=lambda a:cv2.remap(a,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    Rp=up(R); Ht,At,Rw=w(C0),np.clip(w(A0),0,1),w(R0p); conf=np.exp(-(np.abs(b(Rp,4)-b(Rw,4)).mean(-1)/.045)**2)
    fm=np.zeros((PS,PS),f32); hull=cv2.convexHull(pts[:203].astype(f32)).astype(np.int32); cv2.fillPoly(fm,[hull],1.); fm=b(cv2.dilate(fm,np.ones((25,25))),9)
    k=(conf*(1-np.clip(fm,0,1)))[...,None]; o=Rp*(1-k)+(b(Rp,2.6)+(Ht-b(Ht,2.6)))*k
    cl=np.clip((b(Ht,1.5)[...,2]-b(Ht,1.5)[...,:2].max(-1)-.06)/.10,0,1)*sm(yy,660,740)*conf; o=o*(1-cl[...,None])+Ht*cl[...,None]                 # the sweatshirt hardly moves: it stays the one of the picture
    d=np.abs(b(Rp,.8)-BG).max(-1); key=np.clip((d-.17)/.24,0,1); up_=1-sm(yy,690,760); near=np.clip(cv2.dilate(At,np.ones((25,25)))*1.5-.2,0,1); low_=np.maximum(At*np.clip((d-.13)/.20,0,1),cv2.erode(At,np.ones((33,33)))); a=low_*(1-up_)+np.maximum(key*near,np.clip(cv2.erode(At,np.ones((21,21)))*1.2,0,1))*up_
    o=np.clip((o-(1-a[...,None])*BG)/np.maximum(a[...,None],.25),0,1); o=skin(o,sm(yy,640,760)); core=(cv2.erode(a,np.ones((9,9)))>.97).astype(f32); near_=b(o*core[...,None],5)/(b(core,5)[...,None]+1e-4); rim=(np.clip((b(core,5)-.002)/.02,0,1)*(1-b(core,1.)))[...,None]; o=o*(1-rim)+np.minimum(o,near_*1.06+.01)*rim; o=o*(1-FIX[...,None])+Ht*FIX[...,None]; a=a*(1-FIX)+At*FIX; q=np.clip(a*1.15-.08,0,1)
          # the outer part of the hood is the one of the picture: the living face moves it a few points, and the edge came out double
    dark=np.clip((.30-b(o.mean(-1),3))/.10,0,1)*(o[...,2]-o[...,:2].max(-1)<.12)*sm(a,.3,.8); lo=sm(yy,360,760)*(1-sm(yy,800,860)); m=np.maximum(b(dark.astype(f32),16),b((1-np.clip(cv2.dilate(a,np.ones((41,41))),0,1)).astype(f32),18))*(1-.75*np.clip(b(fm,14),0,1)); m=np.clip(m*1.2,0,1)*lo*(1-np.clip(fm*1.4,0,1))
    dx=1.9*late[f]*m; sx=(xx-dx).astype(f32); return cv2.remap(o,sx,yy,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),np.clip(cv2.remap(q,sx,yy,cv2.INTER_LINEAR),0,1)
def cam(t):
    k=ss(t,.10,2.75); w=np.exp(np.log(2300)*(1-k)+np.log(1290)*k)*(1-.05*ss(t,2.4,5.6)); ey=.268*(1-k)+.405*k; h=w*OH/OW; return CX+4*k-w/2,(530-OY)-ey*h,w/OW
def bg(t):
    k=ss(t,.10,2.75); Y,X=np.mgrid[0:OH//4,0:OW//4].astype(f32); X=(X/(OW//4)-.5)*.8; Y=Y/(OH//4)-(.30+.08*k); r=np.hypot(X,Y*.92)/(1+.18*k); v=1-sm(r,.02,.98); c=np.array([.655,.672,.700],f32)*(1-v[...,None])+np.array([.925,.928,.935],f32)*v[...,None]; return cv2.resize(c,(OW,OH),interpolation=cv2.INTER_CUBIC)
rngd=np.random.default_rng(1); DITH=(rngd.random((OH,OW,1))-.5).astype(f32)/255
def frame(f):
    t=f/FPS; o,a=patch(f); r=(slice(PY,PY+PS),slice(PX,PX+PS)); top=(yy<700)[...,None]; w=np.where(yy<560,1,EDGE)[...,None]; C[r]=C0*(1-w)+o*w; A[r]=A0*(1-w[...,0])+a*w[...,0]
    x0,y0,s=cam(t); z=2 if s>.8 else 1; Y,X=np.mgrid[0:OH*z,0:OW*z].astype(f32); X=(X+.5)*s/z+x0; Y=(Y+.5)*s/z+y0; br=float(S['br'][f])
    ro=1-sm(Y,1080,2850); neck=1-sm(Y,880,1240); u=np.clip((X-CX)/1050,-1,1); Zd=430*np.sqrt(1-u*u); Zd=Zd*(1-neck)+400*neck
    D=-np.radians(by[f])*Zd*ro*1.2-np.radians(bz[f])*np.maximum(0,3000-Y)*.62+(X-CX)*.011*br*np.exp(-((Y-1560)/430)**2); E_=-10*br*(1-sm(Y,1150,2500))-np.radians(bz[f])*(X-CX)*.45*ro
    U,V=X-D,Y-E_
    for ex,tx,ty in ((1137,1172,1720),(1396,1392,1700)):                      # the two cords: where they leave the hood, where they end
        ex_,tx_,ty_=ex*1.0132-583-OX+18,tx*1.0132-583-OX+28,ty*1.0131+60-OY; top_=1022*1.0131+60-OY; q=np.clip((V-top_)/(ty_-top_),0,1.4); line=ex_+(tx_-ex_)*q; g_=np.exp(-(np.maximum(0,np.abs(U-line)-22)/46)**2)*q*(1-sm(V,ty_+10,ty_+150)); U=U-cord[f]*.85*g_
    U,V=U.astype(f32),V.astype(f32); c=cv2.remap(C,U,V,cv2.INTER_CUBIC if z==1 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); al=cv2.remap(A,U,V,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT); fo=cv2.remap(FO,U,V,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    gx=CX-330+150*t-by[f]*70; c=c*(1+fo*(.30*np.exp(-((U-gx+.25*(V-1650))/95)**2)+.10*np.exp(-((U-gx-420+.25*(V-1650))/150)**2)))[...,None]          # the band is foil: a light runs over it as she moves
    if z>1: c,al=[cv2.resize(q*k,(OW,OH),interpolation=cv2.INTER_AREA) for q,k in ((c,al[...,None]),(al,1))]
    else: c=c*al[...,None]
    c=np.clip(c,0,None); B=bg(t); q=1080/(s*OW)*1.; sh=cv2.resize(b(cv2.resize(al,(OW//6,OH//6),interpolation=cv2.INTER_AREA),13*q),(OW,OH),interpolation=cv2.INTER_CUBIC); m=np.float32([[1,0,64*q],[0,1,44*q]]); sh=cv2.warpAffine(sh,m,(OW,OH),borderMode=cv2.BORDER_REPLICATE); B=B*(1-.20*np.clip(sh,0,1))[...,None]
    return np.clip(c+B*(1-al[...,None])+DITH,0,1)
if __name__=='__main__':
    if sys.argv[1]=='still':
        L=[Image.fromarray((frame(min(N-1,int(round(float(t)*FPS))))*255+.5).astype(np.uint8)) for t in sys.argv[3:]]; h=int(os.environ.get('H',1350)); w=h*OW//OH; o=Image.new('RGB',(w*len(L),h)); [o.paste(i.resize((w,h),Image.LANCZOS),(k*w,0)) for k,i in enumerate(L)]; o.save(sys.argv[2],quality=93)
    if sys.argv[1]=='part':
        i,n=int(sys.argv[2]),int(sys.argv[3]); a,z=i*(N-1)//n,(i+1)*(N-1)//n; p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{OW}x{OH}','-r','60','-i','-','-c:v','libx264','-preset','veryfast','-crf','6','-pix_fmt','yuv444p',f'{W}/part{i}.mkv'],stdin=subprocess.PIPE)
        for f in range(a,z): p.stdin.write((frame(f)*255+.5).astype(np.uint8).tobytes())
        p.stdin.close(); p.wait()
    if sys.argv[1]=='join':
        n=int(sys.argv[3]); open(W+'/l.txt','w').write(''.join(f"file '{W}/part{i}.mkv'\n" for i in range(n))); subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',W+'/l.txt','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','slow','-crf','15','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',sys.argv[2]],check=True)

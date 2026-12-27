import numpy as np
from PIL import Image
import os;os.chdir(os.path.dirname(os.path.abspath(__file__)));N=1000
def ball(name,base,deep,glow):
    y,x=np.mgrid[0:N,0:N].astype(np.float32);R=N/2-6
    X=(x-N/2+.5)/R;Y=(y-N/2+.5)/R;r2=X*X+Y*Y
    Z=np.sqrt(np.clip(1-r2,0,1));base,deep,glow=[np.array(c,float)/255 for c in(base,deep,glow)]
    base,deep,glow=base**2.2,deep**2.2,glow**2.2
    L=np.array([-.52,-.66,.55]);L/=np.linalg.norm(L)
    d=X*L[0]+Y*L[1]+Z*L[2];w=np.clip((d+.22)/1.22,0,1)**1.9
    c=deep[None,None]*(1-w[...,None])+base[None,None]*w[...,None]
    # light gathered inside, on the side away from the lamp
    g=np.exp(-(((X-.36)**2+(Y-.46)**2)/.17));c=c+glow*(g*.42)[...,None]
    rx,ry,rz=2*Z*X,2*Z*Y,2*Z*Z-1
    sm=lambda v,a,b:np.clip((v-a)/(b-a),0,1)**2*(3-2*np.clip((v-a)/(b-a),0,1))
    # a soft window up and left, a strip on the right, a horizon
    u=rx*.80-ry*.12;v=ry
    bow=u+.22*ry*ry;u=bow;win=sm(u,-.80,-.66)*(1-sm(u,-.30,-.16))*sm(v,-.90,-.80)*(1-sm(v,-.44,-.30))*sm(rz,-.3,.1)
    ph=np.arctan2(Y,X);strip=np.exp(-((np.sqrt(r2)-.90)/.035)**2)*np.exp(-((ph-.35)/.42)**2)*1.2
    fl=sm(ry,.55,.95)*.10
    F=.045+.955*(1-Z)**5
    env=win*7.5+strip*2.6+fl
    c=c+env[...,None]*np.array([.93,.97,1.0])*F[...,None]*(1.0)
    c=c+(win*.13)[...,None]
    rim=(1-Z)**3.2;c=c*(1-.45*rim[...,None])+rim[...,None]*np.array([.20,.30,.95])*.34*np.clip(.5+.5*X-.2*Y,0,1)[...,None]
    hot=np.exp(-((X+.40)**2+(Y+.50)**2)/.0035)*.75;c=c+hot[...,None]
    c=np.clip(1-np.exp(-1.45*c),0,1)**(1/2.2)
    a=np.clip((1-np.sqrt(r2))*R+.5,0,1)
    Image.fromarray((np.dstack([c,a])*255).astype('uint8'),'RGBA').save(name)
ball('b_g.png',(44,214,136),(3,40,30),(70,255,170))
ball('b_b.png',(74,96,255),(6,8,62),(90,140,255))

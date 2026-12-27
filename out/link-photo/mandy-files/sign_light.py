# her, by the light of the sign: red from the left, the lamp of the room on the face
import numpy as np
from PIL import Image,ImageFilter
im=Image.open('face.png');a=np.asarray(im).astype(np.float32)/255;A=a[...,3];c=a[...,:3]**2.2;h,w=A.shape;y,x=np.mgrid[0:h,0:w].astype(np.float32)
bl=lambda v,r:np.asarray(Image.fromarray((np.clip(v,0,1)*255).astype('uint8')).filter(ImageFilter.GaussianBlur(r))).astype(np.float32)/255
k=np.clip(1-(x-760)/200,0,1);k=k*k*(3-2*k)      # 1 on the side of the sign, 0 from the middle of the face on
tint=1+(np.array([1.25,.30,.27])-1)*(k*.86)[...,None];c=c*tint*1.12
def rim(dx,r,p):return np.clip(A-np.roll(bl(A,r),dx,1),0,1)**p
c+=(rim(11,6,1.5)*1.25)[...,None]*np.array([1.6,.07,.09])+(rim(-7,5,1.7)*.35)[...,None]*np.array([1.0,.55,.25])
c=np.clip(c,0,None);c=c*(1+c/6)/(1+c*.35);Image.fromarray((np.clip(np.dstack([np.clip(c,0,1)**(1/2.2),A]),0,1)*255).astype('uint8'),'RGBA').save('face_red.png')

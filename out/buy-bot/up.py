# 4x a pose cut-out, tile by tile; the alpha goes by Lanczos. python up.py POSE MODEL
import sys,glob,numpy as np,onnxruntime as ort,time
from PIL import Image,ImageFilter
import os;R=os.environ.get('NEXORA','../..')+'/assets/mt/';p,m=sys.argv[1:3];t=time.time()
im=Image.open(glob.glob(R+p+'.*.webp')[0]).convert('RGBA');b=im.getchannel('A').getbbox();im=im.crop((max(0,b[0]-16),max(0,b[1]-16),min(im.width,b[2]+16),min(im.height,780)))
a=np.asarray(im).astype(np.float32)/255;A=a[...,3];c=a[...,:3]
# colour carried past the edge so the upscaler does not see a hard black border
bl=lambda v,r:np.asarray(Image.fromarray((np.clip(v,0,1)*255).astype('uint8')).filter(ImageFilter.GaussianBlur(r))).astype(np.float32)/255
w=(A>.9).astype(np.float32);f=c*w[...,None]
for r in(2,4,8,16,32):
    n=bl(c*w[...,None],r);d=bl(w,r);f=np.where((w[...,None]>0),f,np.where((d[...,None]>.02)&(f.sum(-1,keepdims=True)==0),n/np.maximum(d[...,None],.02),f))
so=ort.SessionOptions();so.intra_op_num_threads=1;s=ort.InferenceSession(f'models/{m}.onnx',so,providers=['CPUExecutionProvider']);i=s.get_inputs()[0].name
h,W=A.shape;T,P=128,12;o=np.zeros((h*4,W*4,3),np.float32);q=np.pad(f,((P,P+T),(P,P+T),(0,0)),'edge')
for y in range(0,h,T):
    for x in range(0,W,T):
        if A[y:y+T,x:x+T].max()==0:continue
        k=q[y:y+T+2*P,x:x+T+2*P].transpose(2,0,1)[None];r=s.run(None,{i:k})[0][0].transpose(1,2,0)[P*4:(P+T)*4,P*4:(P+T)*4];e=o[y*4:(y+T)*4,x*4:(x+T)*4];e[:]=r[:e.shape[0],:e.shape[1]]
al=np.asarray(im.getchannel('A').resize((W*4,h*4),Image.LANCZOS)).astype(np.float32)/255
Image.fromarray((np.clip(np.dstack([o,al]),0,1)*255).astype('uint8'),'RGBA').save(f'up/{p}-{m}.png');print(p,m,W*4,h*4,round(time.time()-t,1),'s')

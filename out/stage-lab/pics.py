import cv2,glob,os,numpy as np
P=os.environ.get('OUT','page/img/'); os.makedirs(P,exist_ok=True); w=lambda n,i,q=86:(cv2.imwrite(P+n,i,[cv2.IMWRITE_WEBP_QUALITY,q]),print(n,i.shape,os.path.getsize(P+n)//1024,'KB'))
for n in '0123':
    for a,b in (('F','full'),('C','close')):
        f=f'a/{a}{n}.png'
        if os.path.exists(f): w(f'{b}-{n}.webp',cv2.imread(f))
c=cv2.imread('a/C0.png'); w('feet-old.webp',c[1000:1360,480:1080]); 
if os.path.exists('a/C1.png'): c=cv2.imread('a/C1.png'); w('feet-1.webp',c[930:1290,470:1070])

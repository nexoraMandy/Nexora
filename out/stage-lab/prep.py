import cv2,numpy as np,sys
P=['idle','listening','point','count','invite','present','wave','finger_up']
rows=[]
for p in P:
    im=cv2.imread(f'f/{p}.png'); h=im.shape[0]//2
    c=im[:h].astype(np.float32)/255; a=np.clip((im[h:,:,2].astype(np.float32)/255-.016)/.968,0,1)
    rgb=np.clip(c/np.maximum(a,.02)[...,None],0,1); out=np.dstack([rgb,a]); cv2.imwrite(f'f/{p}_rgba.png',(out*255).astype(np.uint8))
    m=a>.5; ys=np.where(m.any(0),h-1-np.argmax(m[::-1],0),-1)
    # foot blobs in the last 60 px
    low=(m[1000:1100]).any(0); n,lab=cv2.connectedComponents(m[1020:].astype(np.uint8))[:2]
    info=[]
    for k in range(1,n):
        q=np.where(lab==k); 
        if len(q[0])<400: continue
        info.append((int(q[1].min()),int(q[1].max()),int(q[0].max()+1020)))
    print(p,im.shape,info)
    bg=np.full((*a.shape,3),.35,np.float32); v=rgb*a[...,None]+bg*(1-a[...,None]); rows.append(cv2.resize((v*255).astype(np.uint8),None,fx=.45,fy=.45,interpolation=cv2.INTER_AREA))
cv2.imwrite('f/sheet.png',np.vstack([np.hstack(rows[:4]),np.hstack(rows[4:])]))

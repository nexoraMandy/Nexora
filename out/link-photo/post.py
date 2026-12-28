import numpy as np,sys
import os;os.chdir(os.path.dirname(os.path.abspath(__file__)))
from PIL import Image,ImageDraw,ImageFont
for s in sys.argv[1:]:
    im=Image.open(f'r_{s}.png').convert('RGB');a=np.asarray(im).astype(np.float32);rg=np.random.default_rng(3)
    a+=rg.normal(0,1.2,a.shape[:2])[...,None]   # film grain: no bands in the dark blues
    big=Image.fromarray(np.clip(a,0,255).astype('uint8'));big.save(f'big_{s}.jpg',quality=91,subsampling=0,optimize=True)
    sm=im.resize((1200,630),Image.LANCZOS);b=np.asarray(sm).astype(np.float32)+rg.normal(0,.7,(630,1200))[...,None]
    Image.fromarray(np.clip(b,0,255).astype('uint8')).save(f'og_{s}.jpg',quality=90,subsampling=0,optimize=True,progressive=True)
# how it looks as a card of X on a phone
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',22)
W=Image.new('RGB',(2*790+30,2*460+10),(0,0,0))
for i,s in enumerate(sys.argv[1:]):
    c=Image.open(f'og_{s}.jpg').resize((757,397),Image.LANCZOS);x,y=20+i%2*790,20+i//2*460;m=Image.new('L',(757,397),0);ImageDraw.Draw(m).rounded_rectangle((0,0,756,396),28,fill=255)
    W.paste(c,(x,y),m);d=ImageDraw.Draw(W,'RGBA');d.rounded_rectangle((x+18,y+334,x+466,y+378),9,fill=(0,0,0,170));d.text((x+28,y+343),'NEXORA — AI Wallet Intelligence',font=F,fill='white')
W.save('cards.jpg',quality=90)

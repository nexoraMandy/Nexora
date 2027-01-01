# pieces of the ad: the glass balls of the site and Mandy cut out (from the site's own poses)
import glob, os, re
from PIL import Image, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); os.makedirs(H + '/w', exist_ok=True)
src = open(H + '/../link-photo/ball.py').read()
src = re.sub(r'import os;os\.chdir\([^\n]*?\);N=1000', 'N=400', src)
src = src[:src.index("ball('b_g.png'")]
os.chdir(H + '/w'); exec(src)
ball('g.png', (44, 214, 136), (3, 60, 44), (70, 255, 170))
ball('b.png', (74, 96, 255), (10, 14, 110), (90, 140, 255))
ball('r.png', (255, 58, 84), (96, 4, 24), (255, 120, 130))
ball('y.png', (255, 190, 84), (110, 60, 6), (255, 226, 150))
for pose, x0 in (('b04', 400), ('b08', 436)):
    im = Image.open(glob.glob(f'{H}/../../assets/mt/{pose}.*.webp')[0]).convert('RGBA').crop((x0, 0, x0 + 500, 640))
    im = im.resize((1500, 1920), Image.LANCZOS); a = im.getchannel('A')
    rgb = im.convert('RGB').filter(ImageFilter.UnsharpMask(3, 60, 2)); rgb.putalpha(a); rgb.save(pose + '.png')
Image.open(H + '/../mandy-3d/poster/pronto/mandy-files-1-persiana-limpo.jpg').save('noir.png')

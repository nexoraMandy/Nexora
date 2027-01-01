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
im = Image.open(glob.glob(H + '/../../assets/mt/b04.*.webp')[0]).convert('RGBA').crop((400, 0, 900, 640))
im = im.resize((1500, 1920), Image.LANCZOS); a = im.getchannel('A')
rgb = im.convert('RGB').filter(ImageFilter.UnsharpMask(3, 60, 2)); rgb.putalpha(a); rgb.save('mandy.png')

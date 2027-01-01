# the two files of the form, under 1 MB, and how they look on the page (a check on the user's own screenshot)
import os, sys
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)) + '/'
F = H + '../base-video/fonts/'
for s, n in (('square', 'NEXORA-Square-1x1.jpg'), ('banner', 'NEXORA-Banner-14x1.jpg')):
    im = Image.open(H + f'w/{s}.png').convert('RGB'); im.save(H + n, quality=95, subsampling=0, optimize=True)
    k = os.path.getsize(H + n); print(n, im.size, im.width / im.height, k // 1024, 'KB'); assert k < 1_000_000
if len(sys.argv) > 1:
    p = Image.open(sys.argv[1]).convert('RGB'); d = ImageDraw.Draw(p); bg = p.getpixel((600, 300)); ink = (240, 234, 224)
    tag = p.crop((1172, 187, 1265, 205))
    d.rectangle((0, 152, 1280, 331), fill=bg); d.rectangle((628, 332, 890, 380), fill=bg); d.rectangle((886, 320, 1280, 857), fill=bg); d.line((885, 331, 885, 857), fill=(52, 50, 46))
    for y in (177, 181, 273, 277): d.line((7, y, 1269, y), fill=ink, width=1)
    p.paste(Image.open(H + 'NEXORA-Banner-14x1.jpg').resize((1262, 90), Image.LANCZOS), (7, 183)); p.paste(tag, (1172, 188))
    d.rectangle((922, 331, 1269, 817), outline=(52, 50, 46)); p.paste(Image.open(H + 'NEXORA-Square-1x1.jpg').resize((347, 347), Image.LANCZOS), (922, 331)); p.paste(tag, (1171, 337))
    f = lambda n, z: ImageFont.truetype(n, z); S = '/usr/share/fonts/truetype/dejavu/DejaVu'
    d.text((941, 698), 'N E X O R A', font=f(S + 'Sans-Bold.ttf', 12), fill=ink)
    d.text((941, 724), sys.argv[2], font=f(S + 'Serif.ttf', 15), fill=(165, 158, 148))
    d.rectangle((941, 762, 1090, 797), fill=ink); d.text((955, 773), 'V I S I T  W E B S I T E', font=f(S + 'Sans.ttf', 11), fill=(20, 18, 16))
    p.crop((0, 97, 1280, 857)).save(H + 'How-It-Looks.png')
    b = Image.open(H + 'NEXORA-Banner-14x1.jpg'); c = b.crop((750, 0, 2050, 200)).resize((780, 120), Image.LANCZOS); c.save(H + 'w/phone.png')

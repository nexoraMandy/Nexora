# the files of the form (each under 1 MB), one sheet to choose from, the texts and the zip
import os, zipfile
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)) + '/'
OPT = [('A', 'Alpha-Hunter'), ('B', 'Leave-Tracks'), ('C', 'Detective')]
HEAD = 'Hunt alpha with smart wallets. Check the dev before you buy.'   # the phone shows only the first sentence
MORE = ['Hunt alpha with smart wallets on Robinhood Chain, Base & Ink', 'Hunt alpha with smart wallets.', 'See where smart wallets go.', 'Your smart wallet detective.']
h = HEAD[:HEAD.index('.')] + '...'
NAME, SITE, SEEN = 'NEXORA', 'https://nexorapons.app', 'Check if any Robinhood Chain to'   # SEEN = what the phone showed of another ad's headline
serif = lambda z: ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf', z)
sans = lambda z: ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf', z)
files, form = [], [f'PAPARAZZI.FUN - AD FORM\n\nSame in every option\nProject name ({len(NAME)}/40): {NAME}\nHeadline ({len(HEAD)}/60): {HEAD}\nWebsite: {SITE}\n']
W = Image.new('RGB', (2460, 1500), (246, 244, 238)); d = ImageDraw.Draw(W)
assert all(len(x) <= 60 for x in [HEAD] + MORE) and serif(140).getlength(h[:-3]) <= serif(140).getlength(SEEN)
for i, (k, n) in enumerate(OPT):
    os.makedirs(H + f'Option-{k}', exist_ok=True); pair = []
    for s, t in ((1, 'Square-1x1'), (2, 'Banner-14x1')):
        f = f'Option-{k}/NEXORA-{k}-{n}-{t}.jpg'; im = Image.open(H + f'w/{k}{s}.png').convert('RGB'); im.save(H + f, quality=94, subsampling=0, optimize=True)
        b = os.path.getsize(H + f); assert b < 1_000_000 and im.width / im.height == (1 if s == 1 else 14); print(f, im.size, b // 1024, 'KB'); files.append(f); pair.append(im)
    form.append(f'OPTION {k}\nSquare creative 1:1: NEXORA-{k}-{n}-Square-1x1.jpg\nWide banner 14:1: NEXORA-{k}-{n}-Banner-14x1.jpg\n')
    x = 20 + i * 814; d.text((x, 20), f'OPTION {k}', font=sans(34), fill=(20, 18, 17)); W.paste(pair[0].resize((792, 792), Image.LANCZOS), (x, 70))
    d.rectangle((x, 884, x + 791, 1020), outline=(20, 18, 17), width=3); W.paste(pair[0].resize((124, 124), Image.LANCZOS), (x + 6, 890))
    d.text((x + 156, 908), 'N E X O R A', font=sans(24), fill=(20, 18, 17)); d.text((x + 156, 944), h, font=serif(34), fill=(90, 86, 80))
    d.rectangle((x + 690, 926, x + 776, 976), outline=(20, 18, 17), width=3); d.text((x + 704, 940), 'VISIT', font=sans(22), fill=(20, 18, 17))
    W.paste(pair[1].resize((2000, 143), Image.LANCZOS), (440, 1040 + i * 152)); d.text((20, 1092 + i * 152), f'{k} - computer banner', font=sans(30), fill=(20, 18, 17))
form.append('Other headlines that fit\n' + '\n'.join(f'({len(x)}/60) {x}' for x in MORE) + '\n')
W.save(H + 'PREVIEW.jpg', quality=90); open(H + 'FORM.txt', 'w').write('\n'.join(form))
with zipfile.ZipFile(H + 'NEXORA-Paparazzi-Ad.zip', 'w', zipfile.ZIP_DEFLATED) as z:
    for f in files + ['PREVIEW.jpg', 'FORM.txt']: z.write(H + f, 'NEXORA-Paparazzi-Ad/' + f)
print(os.path.getsize(H + 'NEXORA-Paparazzi-Ad.zip') // 1024, 'KB')

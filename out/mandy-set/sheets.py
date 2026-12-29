"""The sheets the owner chooses from.   python sheets.py WORK      WORK/full/*.exr (sets.py), WORK/her/*.png (out/mandy-presents/film.py), WORK/bub.png (bubble.py)   → pronto/"""
import os, subprocess, sys, cv2, numpy as np
import look as K
from PIL import Image, ImageDraw, ImageFont
W = os.path.abspath(sys.argv[1]); D = os.path.dirname(os.path.abspath(__file__)); O = D + '/pronto/'; os.makedirs(O, exist_ok=True); P = lambda k: K.plate(f'{W}/full/{k}.exr'); her = lambda f: K.her(f'{W}/her/{f:04d}.png')
F = lambda w, s: ImageFont.truetype(f'{W}/bc{w}.ttf', s); im = lambda v: Image.fromarray((np.clip(v, 0, 1) * 255 + .5).astype(np.uint8))


def tag(i, title, sub, h=150):
    w = i.width; o = Image.new('RGB', (w, i.height + h), (11, 9, 32)); o.paste(i, (0, 0)); d = ImageDraw.Draw(o); d.text((26, i.height + 20), title, font=F(600, 50), fill='white'); d.text((26, i.height + 84), sub, font=F(400, 32), fill=(186, 180, 230)); return o


def grid(I, n, g=18):
    w, h = I[0].size; r = -(-len(I) // n); o = Image.new('RGB', (n * w + (n + 1) * g, r * h + (r + 1) * g), (11, 9, 32)); [o.paste(i, (g + k % n * (w + g), g + k // n * (h + g))) for k, i in enumerate(I)]; return o


if __name__ == '__main__':
    small = lambda v: im(v).resize((864, 1080), Image.LANCZOS)
    I = [('room', 60, '1 · O QUARTO', 'Neon, estante de projetos e o mapa na tela'), ('shelf', 60, '2 · A VITRINE', 'Parede coral, cada projeto num nicho aceso'), ('roof', 60, '3 · O TERRAÇO', 'Pôr do sol, cidade e tokens como balões'), ('ink', 60, '4 · O ESTÚDIO DE COR', 'Anel de luz; a cor muda com a rede')]
    grid([tag(small(K.compose(P(k), her(f), K.SETS[k], 'film', 3)), a, b) for k, f, a, b in I], 2).save(O + '1-cenarios.jpg', quality=92)
    b, h = P('room'), her(60); crop = lambda v: im(v[270:870, 270:810]).resize((720, 800), Image.LANCZOS)
    grid([tag(crop(K.compose(b, h, K.SETS['room'], k, 3)), a, s) for k, a, s in (('raw', 'SEM FILTRO', 'Como sai do 3D hoje'), ('film', 'A · FILME VIVO', 'Luz do lugar, brilho e grão de filme'), ('phone', 'B · CELULAR', 'Suave e claro, como um story'), ('pop', 'C · PÔSTER', 'Desenho impresso, com contorno'))], 2).save(O + '2-filtros.jpg', quality=92)
    grid([tag(small(K.compose(P(k), her(f), K.SETS[k], 'film', 3)).resize((640, 800), Image.LANCZOS), a, s, 130) for k, f, a, s in (('robinhood', 480, 'ROBINHOOD', 'verde'), ('base', 480, 'BASE', 'azul'), ('ink', 480, 'INK', 'roxo'))], 3).save(O + '3-cor-por-rede.jpg', quality=92)
    for q, f, dx in (('p', 480, 150), ('w', 900, 158)): K.save(f'{W}/bg_{q}.png', K.compose(b, her(f), K.SETS['room'], 'film', f, dx, -6, 1.02))
    js = "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:1080,height:1350}});for(const k of ['p','w']){await p.goto('file://%s/episode.html?k='+k+'&d=file://%s');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(600);await p.screenshot({path:'%s/ep_'+k+'.png'})}await b.close()})()" % (D, W, W)
    subprocess.run(['node', '-e', js], check=True, env={**os.environ, 'NODE_PATH': subprocess.run(['npm', 'root', '-g'], capture_output=True, text=True).stdout.strip()}); grid([Image.open(f'{W}/ep_{q}.png').convert('RGB') for q in 'pw'], 2).save(O + '4-episodio.jpg', quality=92)

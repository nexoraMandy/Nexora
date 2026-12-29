"""The sets in motion: one performance of hers (the last six seconds of out/mandy-presents), the set changes on the beat.   python motion.py WORK i n      WORK/track.json = her place in every picture (film.py track b07)   → WORK/mt/0000.jpg …
   then:  ffmpeg -framerate 60 -i WORK/mt/%04d.jpg -i SOUND.wav -c:v libx264 -crf 16 -pix_fmt yuv420p -c:a aac -b:a 256k OUT.mp4"""
import json, os, sys, cv2, numpy as np
import look as K
from PIL import Image, ImageDraw, ImageFont
cv2.setNumThreads(1); A = 1287; N = 363
SEG = [(0, 66, 'room', '1 · O QUARTO'), (66, 132, 'shelf', '2 · A VITRINE'), (132, 198, 'roof', '3 · O TERRAÇO'), (198, 231, 'ink', '4 · O ESTÚDIO DE COR'), (231, 264, 'base', '4 · O ESTÚDIO DE COR'), (264, 297, 'robinhood', '4 · O ESTÚDIO DE COR'), (297, 363, 'room', '1 · O QUARTO')]


def label(v, t, W):
    im = Image.fromarray((v * 255 + .5).astype(np.uint8)); d = ImageDraw.Draw(im, 'RGBA'); f = ImageFont.truetype(W + '/bc600.ttf', 44); w = d.textlength(t, font=f); x = (1080 - w) / 2; d.rounded_rectangle([x - 28, 1246, x + w + 28, 1312], 33, fill=(8, 8, 28, 205)); d.text((x, 1279), t, font=f, fill='white', anchor='lm'); return im


if __name__ == '__main__':
    W, i, n = os.path.abspath(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]); T = json.load(open(W + '/track.json')); P = {k: K.plate(f'{W}/full/{k}.exr') for k in {s[2] for s in SEG}}; os.makedirs(W + '/mt', exist_ok=True)
    for f in range(i, N, n):
        a, b, k, t = next(s for s in SEG if s[0] <= f < s[1]); u = T[str(A + f)]; g = f - a; z = 1 + .45 * (u['s'] / .50 - 1) + .035 * g / 66; dx = -(u['face'][0] - 540) * .25 + 9 * np.sin(f / 60 * .9)      # the set moves less than she does, as what is far
        v = K.compose(P[k], K.her(f'{W}/her/{A + f:04d}.png'), K.SETS[k], 'film', f, dx, 0, z * 1.02)
        if g < 5 and a: v = np.clip(v + (1 - v) * .5 * (1 - g / 5) ** 2, 0, 1)
        label(v, t, W).save(f'{W}/mt/{f:04d}.jpg', quality=96, subsampling=0)

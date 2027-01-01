#!/bin/bash
# Refaz as imagens do robô de compras.  bash out/buy-bot/make.sh PASTA   (pasta de trabalho, fora do repositório; ~1 GB com o Blender)
set -e; R=$(cd "$(dirname "$0")/../.." && pwd); mkdir -p "$1/up" "$1/models"; cd "$1"; cp "$R"/out/buy-bot/*.py .; export NEXORA=$R
[ -d ve ] || { python3 -m venv ve; ve/bin/pip -q install bpy numpy scipy pillow fonttools brotli onnxruntime; }
[ -s models/clear.onnx ] || curl -fsSL -o models/clear.onnx https://github.com/facefusion/facefusion-assets/releases/download/models-3.0.0/clear_reality_x4.onnx
ve/bin/python - <<'P'
import glob, os, shutil; from fontTools.ttLib import TTFont; from PIL import Image
R = os.environ['NEXORA'] + '/'; B = R + 'out/base-video/fonts/'
for s, d in [(B + f + '.woff2', f) for f in ('bc300', 'bc400', 'bc700', 'bc800', 'bc800i')] + [(R + 'out/link-photo/mandy-files/' + f + '.woff2', f) for f in ('lime', 'elite')]: f = TTFont(s); f.flavor = None; f.save(d + '.ttf')
shutil.copy(R + 'out/nexora-opening/bc600.ttf', '.'); shutil.copy(R + 'out/mandy-3d/poster/pronto/mandy-files-2-silencio-limpo.jpg', 'psst.jpg')
im = Image.open(glob.glob(R + 'assets/p4.*.webp')[0]).convert('RGBA'); im.crop(im.getchannel('A').getbbox()).save('up/p4-src.png')
from relit import relit, save; save(relit(Image.open('up/p4-src.png'), 1100, L=(.35, .5, 1.7), R=(.12, 1.5, .7), l=.6, r=1.3, side=-1, low=.25), 'up/p4-relit.png')
P
printf '%s\n' b04 b12 b13 b14 | xargs -P4 -I{} ve/bin/python up.py {} clear
printf '%s\n' "node wd" "node sq" "neon sq" "neon wd" "hype sq" "hype wd" "candle sq" "candle wd" "hand sq" "hand wd" "moon sq" "moon wd" | xargs -P4 -L1 bash -c 'TH=1 ve/bin/python scenes.py $0 $1 1 40 > /dev/null 2>&1; ve/bin/python post.py $0 $1'
for s in psst pop; do for f in sq wd; do ve/bin/python post.py $s $f; done; done; ls out

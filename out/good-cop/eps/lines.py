"""lines.json: the second of every word she says in the office of the MANDY FILES (the typewriter of cop.js follows them).   NXV_MODELS=… NXV_VO=… EPD=<episode> python3 lines.py OUT.json"""
import json, os, sys; sys.path[:0] = [os.environ['EPD'], os.path.dirname(os.path.abspath(__file__)) + '/../../mandy-3d']; import acting as A
from align import align, words
o = {}
for k, (h, text, shift, _) in A.VO.items(): W = words(align(h, text)[0]); o[k] = dict(t=text, shift=shift, w=[round(float(p[0]), 3) for p in W], end=round(float(W[-1][1]), 3)); print(k, [round(shift + x, 2) for x in o[k]['w']], 'ends', round(shift + o[k]['end'], 2))
json.dump(o, open(sys.argv[1], 'w'), separators=(',', ':'))

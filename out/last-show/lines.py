"""lines.json: what Mandy says in the film, the second it starts and the second of every word (the captions follow them). NXV_MODELS=… python3 lines.py"""
import json, os, acting as A
from align import align, words
heard = lambda h, text: [tuple(q) for q in json.load(open(f'{A.D}/vo/{h}.letters.json'))] if os.path.exists(f'{A.D}/vo/{h}.letters.json') else align(h, text)[0]
o = {}
for k, (h, text, shift, (a, b)) in A.VO.items():
    n = 4 if k == 'found' else 99; L = [round(p, 3) for p, *_ in words(heard(h, text))][:n]; o[k] = dict(h=h, t=' '.join(text.split()[:n]), shift=round(shift, 3), w=L, use=[a, b]); print(k, o[k])
json.dump(o, open(A.D + '/lines.json', 'w'), separators=(',', ':'))

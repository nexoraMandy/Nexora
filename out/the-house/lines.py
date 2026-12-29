"""lines.json: what Mandy says in the film, the second it starts and the second of every word (the captions follow them). NXV_MODELS=… python3 lines.py"""
import json, os, acting as A
from align import align, words
heard = lambda h, text: [tuple(q) for q in json.load(open(f'{A.D}/vo/{h}.letters.json'))] if os.path.exists(f'{A.D}/vo/{h}.letters.json') else align(h, text)[0]
o, S = {}, [0, 6, 10, 15, 21]                       # one recording, four sentences: from which word each one goes
for j, (k, (h, text, shift, (a, b))) in enumerate(A.VO.items()): L = [p for p, *_ in words(heard(h, text))][S[j]:S[j + 1]]; o[k] = dict(h=h, t=' '.join(text.split()[S[j]:S[j + 1]]), shift=round(shift, 3), w=L, use=[a, b]); print(k, o[k])
json.dump(o, open(A.D + '/lines.json', 'w'), separators=(',', ':'))

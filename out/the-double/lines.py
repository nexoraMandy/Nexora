"""lines.json: what is said in the film, the second each recording starts and the second of every word (the captions follow them). NXV_MODELS=… NXV_VO=vo python3 lines.py"""
import json, acting as A
from align import align, words
S = A.S_
# what the score of her face does not have, because she is not seen while she says it: recording, all of its text, second of the film − second of the recording, the words that are used
OFF = {'find': ('9b9db65d', "Back already? Let's find something interesting.", 10.70, (2, 6)), 'same': ('same1', S['same'], 20.70, (0, 4)), 'copy': ('43a7180f', 'Same name, another address. A copy.', 24.33, (4, 6)),
       'now': ('0a54aee1', 'Now watch it happen again, and again, and again.', 29.09, (0, 9)), 'always': ('9f4636ae', 'Always the same amount, down to the last decimal. That is how I recognized the suitcase.', 32.20, (0, 9)),
       'still': ('still1', S['still'], 42.19, (0, 6)), 'follow': ('eb57328c', 'Open one and follow the money.', 43.20, (3, 6)), 'open': ('77150421', 'This one stays open. They are still moving, and so am I.', 90.30, (0, 12))}
o = {}
for k, (h, text, shift, use) in {**{k: (*v[:3], None) for k, v in A.VO.items() if k not in ('names_', 'real1', 'real2')}, **OFF}.items():
    W = words(align(h, text)[0]); T = text.split(); a, z = (0, 8 if k == 'swear' else len(T)) if use is None else use
    end = W[z][0] if z < len(W) else W[-1][1]; o[k] = dict(h=h, t=' '.join(T[a:z]), shift=round(shift, 3), w=[round(p[0], 3) for p in W[a:z]], end=round(float(W[z - 1][1]), 3), next=round(float(end), 3)); print(k, [round(shift + x, 2) for x in o[k]['w']], 'ends', round(shift + o[k]['end'], 2))
o['follow']['t'] = 'Follow the money.'                                                                                  # as it is written
json.dump(o, open(A.D + '/lines.json', 'w'), separators=(',', ':'))

"""lines.json: what is said in the film, the second each recording starts and the second of every word (the captions follow them). NXV_MODELS=… python3 lines.py. All of it was recorded before: the page, the map of the dev, THE DOUBLE"""
import json, sys, acting as A
sys.path.insert(0, A.D + '/../the-double'); from align import align, words; import say
# what the score of her face does not have, because she is not seen while she says it: recording, all of its text, second of the film − second of the recording, the words that are used
OFF = {'c1': ('8b659791', "He doesn't sell. He hands the whole bag over.", 9.88, None), 'c2': ('d05df718', 'Too late. He was already gone.', 13.75, None), 'c3': ('c2b78348', 'Red flag: the dev sold.', 16.72, None),
       'c4': ('68fbb173', 'He spread tokens to other wallets, and they sold.', 19.42, None), 'c5': ('b1d81096', 'To the last cent. The boss and his partner.', 22.78, None), 'c6': ('fa3dc884', 'Volume is not people. Count the wallets, not the dollars.', 26.35, None),
       'c7': ('9e722b90', 'He burned everything he kept.', 30.62, None), 'c7b': ('930f3cda', 'Cleared. The same rules for everyone, even for us.', 32.62, None), 'c8': ('77150421', 'This one stays open. They are still moving, and so am I.', 36.55, (0, 4)),
       'c9': ('bd6ca25b', 'Empty. The suitcase already left this one.', 39.10, None), 'c10': ('8c809a83', 'It bought before you read the name.', 42.55, None), 'c11': ('43a7180f', 'Same name, another address. A copy.', 45.30, None),
       'c12': ('c9add081', 'No coin. The baker took it out before opening the door.', 48.12, None), 'same': ('same1', say.SAID['same'], 57.85, None), 'middle': ('middle1', say.SAID['middle'], 59.62, None), 'hunt': ('d6749a09', 'Happy hunting, detective.', 86.10, None)}
o = {}
for k, (h, text, shift, use) in {**{k: (*v[:3], None) for k, v in A.VO.items()}, **OFF}.items():
    W = words(align(h, text)[0]); T = text.split(); a, z = use or (0, len(T)); end = W[z][0] if z < len(W) else W[-1][1]
    o[k] = dict(h=h, t=' '.join(T[a:z]), shift=round(shift, 3), w=[round(p[0], 3) for p in W[a:z]], end=round(float(W[z - 1][1]), 3), next=round(float(end), 3)); print(k, [round(shift + x, 2) for x in o[k]['w']], 'ends', round(shift + o[k]['end'], 2), h)
json.dump(o, open(A.D + '/lines.json', 'w'), separators=(',', ':'))

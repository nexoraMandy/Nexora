"""Her words, with the second at which each one is heard → caps.json for stage.js.   NXV_WORK=… python3 caps.py      *word* = in red"""
import json, os
D = os.path.dirname(os.path.abspath(__file__)); import sys; sys.path.insert(0, D); import act
VO = act.VO
SAY = [('hook', ['Okay. So...'], 1.35), ('hook', ['I got caught by', 'the *paparazzi.*'], 2.86), ('hi', ["Hi, I'm *Mandy,*"], 4.02), ('hi', ['and this is my', '*very first* vlog.'], 5.9), ('not_', ['Not the ones', '*with the cameras.*'], 7.5), ('para', None, 9), ('how', ['You catch a story first,'], 12.5), ('how', ['you *send it in.*'], 13.75), ('how', ['If it checks out,'], 14.92),
       ('how', ['it runs with', '*your name* on it,'], 16.2), ('how', ['and you earn', '*stock tokens.*'], 18.), ('find', ["Let's find something", '*interesting.*'], 20.), ('me', ['*Wait.*'], 20.86), ('me', ['Scroll back up.'], 21.5), ('me', ["That's *me!*"], 22.5), ('found', ["Here's what I *found.*"], 23.5), ('top', ['Top of the page,', '*me.*'], 25.25), ('side', ['Side of the page,', '*me again.*'], 27.25),
       ('phone', ['On your phone?'], 28.42), ('also', ['*Also me.*'], 29.5), ('post', ['And they', '*posted about it.*'], 31.25), ('post', 6, 0), ('post', ['They made me', '*a card!*'], 35.5), ('ad', ['Yes, it says', '*sponsored.*'], 37.25), ('ad', ['Let me have', '*this moment.*'], 39.), ('city', ["And there's a *game*", 'inside the site.'], 41.25), ('city', ['A *whole city...*'], 43.), ('city', ["and I'm on", '*the billboards.*'], 45.),
       ('snap', ['The players', '*get missions...*'], 46.45), ('snap', ['to go and take', '*my picture.*'], 49.), ('so', ['So now there really', 'are *paparazzi.*'], 52.), ('job', ['If you came from there,', '*welcome.*'], 53.75), ('job', ['I follow the', '*smart wallets,*'], 55.25), ('job', ['and I check *the dev*', 'before you do.'], 57.5), ('bye', ['Okay, I have to go.'], 59.25), ('bye', ["I think there's somebody", '*at the window.*'], 61.)]
CL = lambda s: ''.join(c for c in s.upper() if c.isalnum() or c == "'")


def heard(k):
    h, _, sh, (a0, b0) = VO[k]; o, c = [], []
    for a, b, x in [*json.load(open(f"{os.environ['NXV_WORK']}/move/{h}.letters.json")), (0, 0, '|')]:
        if x == '|': c and o.append((''.join(q[2] for q in c), c[0][0], c[-1][1])); c = []
        else: c.append((a, b, x))
    return [(w, round(a + sh, 3), round(b + sh, 3)) for w, a, b in o if a0 - .04 <= a <= b0]


used, out = {}, []
for k, L, z in SAY:
    if L is None: continue
    i = used.get(k, 0); h = heard(k)
    if isinstance(L, int): used[k] = i + L; continue                                           # words that the page itself shows
    P = []
    for l in L:
        R, red = [], False
        for w in l.split(' '):
            red = red or w[0] == '*'; c = w.replace('*', ''); assert CL(c) == CL(h[i][0]), (k, c, h[i]); R.append([c, h[i][1], int(red)]); red = red and w[-1] != '*'; i += 1
        P.append(R)
    used[k] = i; out.append([round(P[0][0][1] - .07, 3), z, P])
json.dump(out, open(D + '/caps.json', 'w')); print(len(out), 'captions'); [print(a, z, ' / '.join(' '.join(w[0] for w in r) for r in P)) for a, z, P in out]

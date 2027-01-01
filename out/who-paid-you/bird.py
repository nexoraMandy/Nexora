"""The voice of the parrot is Mandy's own, an octave of cheek higher: he can only say what somebody has said.  bird.py → beak.json: how far his beak is open, sixty times a second (plan.py opens it, mix.py plays the voice).   NXV_VO=… python3 bird.py"""
import json, math, os, subprocess, sys, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); SR = 48000; PITCH = 1.40
# the recording, the second of the film when its piece begins, the piece, how fast, what is written
SAYS = dict(moon=('moon1', .10, (.04, 1.30), 1.06, 'To the moon! To the moon!'), hi=('9e2bb91d', 2.60, (.10, .92), 1.06, "Hi, I'm Mandy!"), paid=('paid1', 9.95, (.05, .74), 1.04, 'Who paid you?'), askq=('askq1', 12.25, (.06, 1.14), 1.06, 'I ask the questions!'), dump=('dump1', 15.85, (.08, 1.24), .98, 'Where were you during the dump?'),
            did=('did1', 22.0, (.05, .78), 1.04, 'I did it!'), notc=('notconf1', 26.55, (.02, 1.22), 1.06, "That's not a confession!"), best=('best1', 30.90, (.06, 1.20), 1.04, 'Mandy is the best!'), moon2=('moon1', 38.40, (.74, 1.34), 1.0, 'To the moon!'))


def voice(k, sr=SR):
    h, t, (a, z), v, _ = SAYS[k]; x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-t', str(z - a), '-i', f"{os.environ['NXV_VO']}/{h}.mp3", '-af', f'aresample=44100,asetrate={int(44100 * PITCH)},aresample=44100,atempo={v / PITCH:.5f},highpass=f=260,aresample={sr}', '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(np.float64); f = int(.006 * sr); x = x.copy(); x[:f] *= np.linspace(0, 1, f); x[-4 * f:] *= np.linspace(1, 0, 4 * f); return t, x
def words(k, T): h, t, (a, z), v, s = SAYS[k]; L = [w for w in T[h][1] if w[1] >= a - .02 and w[2] <= z + .06]; W = s.split(); assert len(L) == len(W), (k, L, W); return [[w, round(t + (p - a) / v, 3), round(t + (q - a) / v, 3)] for w, (_, p, q) in zip(W, L)]


if __name__ == '__main__':
    o = {}; T = json.load(open(os.environ['NXV_VO'] + '/times.json'))
    for k in SAYS: t, x = voice(k); n = SR // 60; e = np.sqrt((np.pad(x, (0, n * 2))[:(len(x) // n + 1) * n].reshape(-1, n) ** 2).mean(1)); e = np.clip(e / np.percentile(e, 92), 0, 1) ** .7; e = np.convolve(np.pad(e, 1), [.25, .5, .25], 'same'); o[k] = dict(t=t, end=round(t + len(x) / SR, 3), e=[round(float(v), 3) for v in e], w=words(k, T)); print(k, t, o[k]['end'], [w[1] for w in o[k]['w']])
    json.dump(o, open(D + '/beak.json', 'w'), separators=(',', ':'))
    if len(sys.argv) > 1:                                                          # … and what he says joins the captions of the good cop (words.json), between quotes: it is not his
        L = [p for p in json.load(open(D + '/words.json')) if '“' not in p[0][0]]
        for k in ('moon', 'hi', 'did', 'best', 'moon2'):
            w = [list(x) for x in o[k]['w']]; cuts = [3] if k == 'moon' else [1] if k == 'hi' else []; w[0][0] = '“' + w[0][0]; w[-1][0] += '”'; L += [w[a:b] for a, b in zip([0] + cuts, cuts + [len(w)])]
        json.dump(sorted(L, key=lambda p: p[0][1]), open(D + '/words.json', 'w'))

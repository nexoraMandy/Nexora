"""Still takes for the bench: one face per key, four equal frames of each.  BENCH=<folder of data> NXV_WORK=… python3 bench.py [name …]"""
import json, os, sys, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
def feel(**k):
    """the same handles as perform.py"""
    from perform import FACE; E = np.zeros((21, 3)); [E.__setitem__((i, j), E[i, j] + a * x) for n, x in k.items() for i, j, a in FACE[n]]; return E.astype(np.float32)
KEYS = {'rest': {}, 'turnl': dict(dy=9, dp=2), 'turnr': dict(dy=-9, dp=-2, dr=3), 'smirk': dict(smile=.45, brow=2, sq=.18), 'stern': dict(brow=-9, sq=.35), 'talk': dict(a=26, e=6), 'half': dict(kl=.45, kr=.45), 'shut': dict(kl=1, kr=1), 'side': dict(gx=11, gy=2), 'oh': dict(a=34, w=12, brow=8), 'down': dict(dp=-11), 'up': dict(dp=9)}
COLD = {
 'c1': lambda: dict(dp=3, ay=3, kl=.10, kr=.10, brow=-3, E=feel(frown=.45, squint=.45, press=.25)),
 'cold': lambda: dict(dp=2.5, ay=2.5, kl=.15, kr=.15, brow=-4, smile=-.05, E=feel(frown=.72, squint=.68, press=.42)),
 'c2': lambda: dict(dp=5, ay=5, kl=.16, kr=.16, brow=-4, E=feel(frown=.70, squint=.70, press=.40)),
 'c3': lambda: dict(dp=6, ay=6, kl=.20, kr=.20, brow=-6, smile=-.12, E=feel(frown=.95, squint=.80, press=.55)),
 'c4': lambda: dict(dp=5, ay=5, kl=.18, kr=.18, brow=-5, smile=-.10, E=feel(frown=.65, squint=.75, press=.35, browR=.35))}
def cold(E=None, **k):
    """her resting face with something added"""
    m = COLD['cold'](); m['E'] = m['E'] + (0 if E is None else E); [m.__setitem__(a, m.get(a, 0) + v) for a, v in k.items()]; return m
COLD.update({'k_half': lambda: cold(kl=.35, kr=.35), 'k_shut': lambda: cold(kl=.85, kr=.85), 'k_talk': lambda: cold(a=26, e=5, E=-feel(press=.42)), 'k_oh': lambda: cold(a=32, w=12, E=-feel(press=.42)), 'k_left': lambda: cold(dy=11, ax=0, dp=1), 'k_right': lambda: cold(dy=-11, ax=0, dr=3), 'k_side': lambda: cold(ax=17, ay=2), 'k_smirk': lambda: cold(E=feel(smirk=.9, browR=.6)), 'k_up': lambda: cold(dp=-10, ay=-9), 'k_down': lambda: cold(dp=8, ay=7)})
# her mannerisms, from the clips of the site: the wink (dip of the head, corner of the mouth), eyes half shut looking round, one brow up
COLD.update({'m_wink': lambda: cold(dp=0, dr=-3, kl=.02, kr=.85, smile=.30, sq=.35, E=feel(smirk=1.15, browR=.4)), 'm_scan': lambda: cold(ax=-20, ay=1, dy=5, kl=.22, kr=.22, E=feel(squint=.55, press=.1)),
             'm_brow': lambda: cold(dp=-3, dr=5, kl=-.13, kr=.06, arch=1., E=feel(frown=-.25, squint=-.1, press=.1)), 'm_brow2': lambda: cold(dp=-3, dr=5, kl=-.13, kr=.06, arch=1.5, E=feel(frown=-.45, squint=-.1, smirk=.35))})
KEYS.update({k: v for k, v in COLD.items()})
# an instant of a take of acting.py, stopped: 's_no' is the take 'no' at that second (stage 9)
STOP = {'s_under': ('under', 2.5), 's_no': ('no', 1.10), 's_hah': ('hah', 1.70), 's_sneer': ('sneer', 2.35), 's_caught': ('caught', .85), 's_got': ('caught', 2.4), 's_think': ('think', 1.65), 's_wink': ('x1', 5.6)}
def stop(k, t):
    from acting import SHOTS, VO; from perform import play, frame; return frame(play(SHOTS[k], VO), int(round(t * 60)))
KEYS.update({n: (lambda k=k, t=t: stop(k, t)) for n, (k, t) in STOP.items()})
key = lambda k: KEYS[k]() if callable(KEYS[k]) else dict(KEYS[k])
def main(names, rig='T', n=4):
    import face as F; from face import Face, W, Image, RIG; B = os.environ.get('BENCH', D); os.makedirs(B, exist_ok=True); L = Face(rig); q = {}
    for k in names:
        os.makedirs(f'{W}/raw/{k}', exist_ok=True); p = f'{W}/raw/{k}/0000.png'; m = key(k)
        im = L.frame(m); np.save(p[:-4] + '.npy', L.pts.astype(np.float32)); Image.fromarray((im * 255 + .5).astype(np.uint8)).save(p, 'PNG', compress_level=2); t = f'{W}/tex/{k}/0000.jpg'
        if os.path.exists(t): os.remove(t)
        F.tex(k, rig, 1)
        for i in range(1, n):
            for a, b in ((f'raw/{k}', 'npy'), (f'tex/{k}', 'jpg')):
                o = f'{W}/{a}/{i:04d}.{b}'; os.path.lexists(o) and os.remove(o); os.symlink(f'0000.{b}', o)
        q[k] = m; print(k, flush=True)
    J = f'{B}/poses.json'; out = json.load(open(J)) if os.path.exists(J) else {'q': {}, 'rig': {}}; K = f'{B}/iris.json'; ir = json.load(open(K)) if os.path.exists(K) else {}; out['rig'][rig] = dict(p=L.p, y=L.y, r=L.r, s=float(L.sc[0, 0]), t=L.t[0].tolist())
    for k, m in q.items():
        m = key(k); c = L.kp({a: b for a, b in m.items() if a not in ('kl', 'kr', 'sq', 'ax', 'ay')}); u = (L.st.run(None, {'source': c, 'target': L.src})[0].reshape(1, 21, 3) - c)[0].mean(0); out['q'][k] = dict(rig=rig, t0=0, f=[[m.get('dp', 0), m.get('dy', 0), m.get('dr', 0), round(float(u[0]), 5), round(float(u[1]), 5), .5, 0, 0, 0]] * n); R = .03672 * 560 / RIG[rig][2]; A = np.load(f'{W}/raw/{k}/0000.npy')
        for e, (a, i) in {'': (0, 197), 'b': (24, 198)}.items():
            wd = np.linalg.norm(A[a] - A[a + 12]); op = np.linalg.norm(A[a + 6] - A[a + 18]) / wd; ir[k + e] = [[round(float(p), 5) for p in (A[i, 0] / 1024, 1 - A[i, 1] / 1024, R, np.clip((op - .13) / .12, 0, 1), 0, 0)]] * n
    json.dump(out, open(J, 'w')); json.dump(ir, open(K, 'w')); import subprocess; subprocess.run([sys.executable, D + '/lash.py'], env={**os.environ, 'SITE_OV': B}, check=True); subprocess.run([sys.executable, D + '/globe.py', *q], env={**os.environ, 'BENCH': B}, check=True); os.path.exists(f'{W}/raw/rest/0000.npy') and subprocess.run([sys.executable, D + '/skin.py', 'grid', *q], env={**os.environ, 'BENCH': B}, check=True)          # and where the pores are on each (skin.py)
if __name__ == '__main__': main(sys.argv[1:] or list(KEYS))

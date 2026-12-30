"""The light on her and the film look, the same sums as in ../mandy-set/look.py and common.py, colour by colour with numexpr: a third of the time. compare(): the largest difference from the slow ones."""
import cv2, numexpr as ne, numpy as np
ne.set_num_threads(1); f32 = np.float32; F = np.float32; ev = lambda s_, /, **k: ne.evaluate(s_, local_dict={n: (F(v) if isinstance(v, float) else v) for n, v in k.items()}, global_dict={})
clip = lambda s, a='0', b='1': f'where(({s})<{a},{a},where(({s})>{b},{b},({s})))'


def light(K, rgb, a, S):
    """→ her in the light of the place, three planes, and where her skin is"""
    B, BB, hx = K.B, K.BB, K.hx; c = K.lin(rgb); K.H = len(a); gx, gy, d = K.shape(a); c = cv2.split(c); r, g, b = cv2.split(rgb); W = a.shape[1]; L = ev('.2126*x+.7152*y+.0722*z', x=c[0], y=c[1], z=c[2])
    l1, l2, l3, l4 = B(L, 2.2), BB(L, 34), B(L, .9), B(L, 7); f = ev('.5*' + clip('log(where(p>.004,p,.004)/where(q>.004,q,.004))/.693147', '-1'), p=l1, q=l2); fine = ev(clip('1+1.7*log(where(p>.003,p,.003)/where(q>.003,q,.003))/.693147', '.1', '3.2'), p=l3, q=l4)
    nz = ev('1/sqrt(1+gx*gx+gy*gy)', gx=gx, gy=gy); nx, ny = ev('-g*z', g=gx, z=nz), ev('-g*z', g=gy, z=nz); col, pw, (kx, ky, kz) = S['key']; n = float(np.sqrt(kx * kx + ky * ky + kz * kz)); x = np.linspace(-1, 1, W, dtype=f32)[None] * F(.16 * np.sign(kx))
    key = ev(clip('nx*kx+ny*ky+nz*kz'), nx=nx, ny=ny, nz=nz, kx=float(kx / n), ky=float(ky / n), kz=float(kz / n)); key = ev('(.30+1.02*k**1.25)*(1+x)', k=key, x=x)
    mx, mn = cv2.max(cv2.max(r, g), b), cv2.min(cv2.min(r, g), b); hair = B(ev(clip('(.30-mx)*9') + '*' + clip('(.085-(mx-mn))*30'), mx=mx, mn=mn), 2.) * a; sk = K.skin(rgb) * a
    reach = ev('w*(1-h)*(1-.72*s)+t*1.15*h+w*w*.22*h*where(f>2,2,f)', w=ev('(' + clip('1-d/60') + ')**1.3', d=d), t=ev('(' + clip('1-d/15') + ')**1.5', d=d), h=hair, s=sk, f=fine); BX = BB(nx, 9); E = []
    for (h, p), sg in ((S['l'], -1), (S['r'], 1)): e = B(ev('(' + clip('b*s-.22*ny') + ')**1.3*q', b=BX, s=float(1.2 * sg), ny=ny, q=reach), .8); E.append((ev('e*(1+f)', e=e, f=f), hx(h) * p * 1.5))
    (e1, h1), (e2, h2) = E; ck, ca = hx(col) * pw, hx(S['amb'][0]) * S['amb'][1]
    o = [ev('(c*(k*q+a*(1.15-k*.55))*1.02+((.045+1.25*c+.12*L)*(1-h)+h*(.055+.8*c)*fi)*(e1*u+e2*v))*(1+.22*s)', c=c[i], k=key, q=ck[i], a=ca[i], L=L, h=hair, fi=fine, e1=e1, e2=e2, u=h1[i], v=h2[i], s=sk) for i in range(3)]; return o, sk


def finish(K, o, v0, seed, day, H, W, grain):
    """from light to picture"""
    c = cv2.split(o); hi = cv2.merge([ev('where(x>.75,(x-.75)/(1+(x-.75)*.12),0)', x=q) for q in c]); g1, g2, g3 = [cv2.split(q) for q in (K.B(hi, 7), K.BB(hi, 26), K.BB(hi, 80))]; hal = None
    if not day: L = ev('.2126*x+.7152*y+.0722*z', x=c[0], y=c[1], z=c[2]); h = ev('where(x>.62,x-.62,0)', x=L); hal = K.B(h, 10) + .5 * K.BB(h, 26); hc = K.hx('ff4a20') * .25
    c = [ev('(x+.20*p+.16*q+.10*r)*1.12-.004', x=c[i], p=g1[i], q=g2[i], r=g3[i]) if day else ev('(x+.20*p+.16*q+.10*r+h*k)*1.12-.004', x=c[i], p=g1[i], q=g2[i], r=g3[i], h=hal, k=hc[i]) for i in range(3)]; c = [cv2.max(q, 0) for q in c]; g = ev('.2126*x+.7152*y+.0722*z', x=c[0], y=c[1], z=c[2])
    v = []
    for q in c: x = ev('where(g+(q-g)*1.14>0,g+(q-g)*1.14,0)*1.02', g=g, q=q); v.append(K.srgb(ev('(x*(2.35*x+.10))/(x*(2.18*x+.62)+.115)', x=x)))
    v = [ev('q*m', q=q, m=v0) for q in v]; L = ev('.2126*x+.7152*y+.0722*z', x=v[0], y=v[1], z=v[2]); w = ev('k*(.45+1.1*sqrt(' + clip('L*(1-L)') + '))', L=L, k=.014 if day else .022); gr = cv2.split(np.ascontiguousarray(grain))
    v = [ev('q+(1-L)**3*t+g*w', q=v[i], L=L, t=(.002, .005, .030)[i], g=gr[i], w=w) if day else ev('q+L*L*t+g*w', q=v[i], L=L, t=(.012, .004, -.012)[i], g=gr[i], w=w) for i in range(3)]; v = cv2.merge(v); return np.clip(cv2.addWeighted(v, 1.32, K.B(v, 1.3), -.32, 0), 0, 1)

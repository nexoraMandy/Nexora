"""The places of the two vlogs, out of the kit of ../coffee-first/places.py (Blender, Cycles). One lamp in each picture, because light adds up: scene.py turns them on and off.
    V/bin/python places.py PART OUT.exr [scale] [samples]
PART: move-day move-sun move-neon (her room on the day she moves)   van-in van-win (the back of the van; the holes of its windows)   new-off new-alt new-nex new-lamp new-mask (the new room)   top-base top-wina top-winb top-flash top-bulb (the roof at night)
SETS, SCREEN, FONTS and TH in the environment, as there."""
import importlib.util, math, os, sys
D = os.path.dirname(os.path.abspath(__file__)); _s = importlib.util.spec_from_file_location('coffee', D + '/../coffee-first/places.py'); C = importlib.util.module_from_spec(_s); _s.loader.exec_module(C)
import bpy; M = C.M; R = C.R; mat, box, ball, ring, cyl, light, neon, screen, world, tube, hexc = (getattr(C, k) for k in 'mat box ball ring cyl light neon screen world tube hexc'.split()); ramp, plant, quick, camera = C.ramp, C.plant, C.quick, C.camera; Vector = C.Vector
BLUE, NAVY, WHITE, GREEN = C.BLUE, C.NAVY, C.WHITE, '38ff93'; FT = os.environ['FONTS']


def text(s, x, y, z, h, m, font='bc700', rot=(math.pi / 2, 0, 0), ex=.002, align='CENTER'):
    c = bpy.data.curves.new('tx', 'FONT'); c.body = s; c.size = h; c.align_x = align; c.align_y = 'CENTER'; c.extrude = ex; c.font = bpy.data.fonts.load(f'{FT}/{font}.ttf', check_existing=True); o = bpy.data.objects.new('tx', c); bpy.context.collection.objects.link(o); o.location = (x, y, z); o.rotation_euler = rot; c.materials.append(m); return o


_card = {}
def carton(x, y, z, w, d, h, rz=0., word='', open_=False, tape=True):
    """a box of a move: cardboard, tape, a word written on it with a marker. z: what it stands on"""
    if not _card: _card.update(c=mat('card', 'c99a63', .85, noise=.06, scale=40), i=mat('cardin', '9a7144', .9), t=mat('tape', 'e9d7b0', .35, coat=.3), k=mat('ink', '1b2a7a', .7))
    e = bpy.data.objects.new('carton', None); bpy.context.collection.objects.link(e); P = [box(0, 0, h / 2, w, d, h, _card['c'], .004)]
    if tape: P += [box(0, -d / 2 - .001, h * .86, .06, .002, h * .28, _card['t'], 0), box(0, 0, h + .001, .06, d, .002, _card['t'], 0)]
    if open_:
        P.append(box(0, 0, h + .001, w - .02, d - .02, .004, _card['i'], 0))
        for sx in (-1, 1): f = box(0, 0, 0, w * .46, d, .005, _card['c'], 0); f.location = (sx * (w / 2 + w * .20 * .9), 0, h + .05); f.rotation_euler = (0, sx * math.radians(28), 0); P.append(f)
    if word: P.append(text(word, 0, -d / 2 - .002, h * .46, h * .36, _card['k'], 'bc800'))
    for o in P: o.parent = e
    e.location = (x, y, z); e.rotation_euler = (0, 0, math.radians(rz)); return e


# ------------------------------------------------------------------ the day she moves: the shelf is almost empty, the boxes are full
def move(s, part):
    C.room(s, {'day': 'day', 'sun': 'sun', 'neon': 'neon'}[part]); bpy.context.view_layer.update()
    for o in list(bpy.data.objects):                                                      # what stood on the shelf is in the boxes now; one bubble is left
        x, y, z = o.matrix_world.translation; w = max(o.dimensions)
        if o.type in ('MESH', 'CURVE') and y > 2.3 and -1.55 < x < -.40 and .95 < z < 2.62 and w < .62 and not (abs(z - 1.11) < .06 and x > -.8): bpy.data.objects.remove(o)
    carton(-.66, 1.78, 0, .72, .56, .54, 7); carton(-.62, 1.76, .54, .66, .52, .50, -5); carton(-.50, 1.72, 1.04, .42, .42, .38, 4, 'SIGNALS'); carton(-.52, 1.76, 1.42, .36, .38, .32, -7, 'FRAGILE')
    carton(.70, 1.60, 0, .70, .56, .56, -8); carton(.66, 1.60, .56, .62, .52, .48, 5); carton(.50, 1.54, 1.04, .40, .42, .36, -4, 'MANDY', open_=True); bl, wh = mat('bub', BLUE, .14, coat=1), mat('rim', 'e8edff', .25, .7)
    ball(.42, 1.46, 1.50, .115, bl); ring(.42, 1.45, 1.50, .121, .005, wh); plant(.59, 1.54, 1.32, .40, mat('pot2', 'f7f9ff', .5), mat('leaf3', '2f8f66', .5), 24, .20, 9)
    if part == 'neon': [(o.data.materials.clear(), o.data.materials.append(mat('off2', '000000', 1))) for o in bpy.data.objects if o.type in ('MESH', 'CURVE', 'FONT') and o.name.split('.')[0] not in ('t',) and not (o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith(('neon', 'off')))]


# ------------------------------------------------------------------ the back of the van
def van(s, part):
    win = part == 'win'; world(s, 'dfe9ff', .0 if win else .55); K = mat('k', '000000', 1); m = lambda n, c, r=.6, **k: K if win else mat(n, c, r, **k)
    skin, seat, seam, dark = m('lin', 'e6eaf6', .9, noise=.05, scale=70), m('seat', '2338b8', .75, noise=.08, scale=90), m('seam', 'eef2ff', .6), m('dark', '141c46', .5)
    W_ = .66; z0, z1, y0, y1 = 1.40, 1.96, 1.20, 2.74                                         # the windows on both sides, and the one of the back door
    for sx in (-1, 1):
        x = sx * (W_ + .03); box(x, 1.2, z0 / 2, .06, 4.2, z0, skin, 0); box(x, 1.2, (z1 + 2.14) / 2, .06, 4.2, 2.14 - z1, skin, 0); box(x, (y0 - 1.0) / 2, 1.68, .07, y0 + 1.0, z1 - z0, skin, 0); box(x, (y1 + 3.3) / 2, 1.68, .06, 3.3 - y1, z1 - z0, skin, 0); [box(x - sx * .035, (y0 + y1) / 2, z, .05, y1 - y0 + .06, .035, dark) for z in (z0, z1)]; [box(x - sx * .03, y, 1.68, .05, .05, z1 - z0, dark, 0) for y in (y0, 1.98, y1)]
        if win: box(x + sx * .06, 1.2, 1.68, .02, 4.2, .9, mat('out%d' % sx, 'ff0000' if sx < 0 else '00ff00', emit=1), 0)
    box(0, 1.2, 2.14, 1.5, 4.2, .05, skin, 0); box(0, 1.2, .30, 1.5, 4.2, .05, dark, 0); box(0, 3.25, .72, 1.5, .06, 1.44, skin, 0); box(0, 3.25, 2.05, 1.5, .06, .18, skin, 0); [box(sx * .64, 3.25, 1.7, .10, .06, .52, skin, 0) for sx in (-1, 1)]; box(0, 3.24, 1.7, .05, .05, .52, dark, 0); [box(0, y, 2.10, 1.34, .05, .05, seam, .01) for y in (.55, 1.25, 1.95, 2.65)]
    if win: box(0, 3.34, 1.7, 1.5, .02, .7, mat('out0', '0000ff', emit=1), 0)
    if not win:
        carton(-.40, 2.05, .32, .46, .5, .56, 3); carton(.10, 2.15, .32, .46, .5, .60, -4); carton(.44, 2.0, .32, .42, .5, .54, 3); carton(-.42, 2.05, .88, .42, .44, .42, -5, 'SIGNALS'); carton(.08, 2.2, .92, .44, .44, .40, 5); carton(.42, 1.98, .86, .42, .44, .42, 5, 'MANDY', open_=True); plant(.42, 1.98, 1.24, .40, mat('pot3', 'f7f9ff', .5), mat('lf3', '2f8f66', .5), 26, .20, 4); carton(-.44, 2.05, 1.30, .32, .34, .28, 9, 'FRAGILE')
        light('AREA', W_ - .04, 1.9, 1.72, (-.2, 1.6, .9), 'fff0d4', 20, 1.3, .5); light('AREA', -W_ + .04, 1.9, 1.72, (.2, 1.6, .9), 'bcd2ff', 9, 1.3, .5); light('AREA', 0, -1.1, 1.9, (0, 2.0, 1.1), 'ffffff', 22, 1.2)
    else: box(0, 2.0, .80, 1.2, .6, 1.06, K, 0); box(-.44, 2.05, 1.44, .34, .34, .28, K, 0)


# ------------------------------------------------------------------ the new room: nothing on the wall but two signs
A_LOGO = [[(.415, .864), (.692, .120)], [(.440, .830), (.184, .120)], [(.166, .610), (.585, .385)], [(.140, .500), (.640, .225)]]


def new(s, part):
    off, alt, nex, lamp, mask = [part == k for k in ('off', 'alt', 'nex', 'lamp', 'mask')]; world(s, '8ea6ff', .05 if off else 0.); Y = 2.7; K = mat('k', '000000', 1)
    wall, wh, blue, steel = mat('wall', 'eef1f8', .82, noise=.03, scale=70), mat('wh', 'fbfcff', .42, coat=.25), mat('blue', BLUE, .4, coat=.4), mat('st', 'd5dbea', .28, .9); wood = mat('wood', 'cdb595', .5, noise=.05, scale=30)
    X0, X1, Z0, Z1 = -1.34, -.46, 1.02, 2.36
    for a, b, c, d in ((-3.2, X0, 0, 3.6), (X1, 3.2, 0, 3.6), (X0, X1, 0, Z0), (X0, X1, Z1, 3.6)): box((a + b) / 2, Y + .05, (c + d) / 2, b - a, .1, d - c, wall, 0)
    box(-2.7, 0, 1.8, .1, 6, 3.6, wall, 0); box(2.7, 0, 1.8, .1, 6, 3.6, wall, 0); box(0, 0, 3.62, 6, 6, .04, mat('ceil', 'ffffff', .9), 0); box(0, 0, 0, 6, 6, .02, wood, 0)
    for z in (Z0, Z1): box((X0 + X1) / 2, Y - .03, z, X1 - X0 + .07, .08, .04, wh)
    for x in (X0, (X0 + X1) / 2, X1): box(x, Y - .03, (Z0 + Z1) / 2, .035, .08, Z1 - Z0, wh)
    if off:                                                                                # the town outside, at night
        sky = ramp('sky', ((.34, '2f3fb0'), (.70, '060a26'), (.48, '141f66')), .8); box(-10, 60, 10, 120, .1, 60, sky, 0); R.seed(8); far = mat('far', '0a1030', .9); win = [mat('w%d' % i, c, emit=p) for i, (c, p) in enumerate((('ffd9a0', 12), ('dfe8ff', 9), ('7fa2ff', 10)))]
        for i in range(36):
            x = R.uniform(-34, -2); y = R.uniform(28, 50); h = R.uniform(4, 17); w = R.uniform(2, 4.4); box(x, y, h / 2 - 9, w, w, h + 4, far, 0); [box(x + R.uniform(-.42, .42) * w, y - w / 2 - .03, h / 2 - 9 + R.uniform(-.45, .5) * (h + 4), .24, .02, .32, R.choice(win), 0) for _ in range(int(h * 1.6))]
        light('AREA', -1.1, Y + .5, 2.2, (.2, 0, .6), '7f9dff', 26, 1.0, 1.3)
    # on the right: a low shelf, what came out of the boxes, and the boxes that are still shut
    for z in (.50, .98, 1.46): box(1.02, Y - .17, z, 1.06, .30, .030, wh)
    for x in (.50, 1.54): box(x, Y - .17, .76, .024, .28, 1.46, wh)
    def bub(x, z, r, c, c2): ball(x, Y - .19, z + .015 + r, r, mat('g' + c, c, .14, coat=1)); ring(x, Y - .20, z + .015 + r, r * 1.05, r * .035, mat('r' + c, c2, .25, .7))
    bub(.66, 1.46, .125, BLUE, 'e8edff'); bub(.82, .98, .12, 'eef2ff', '9fb2ff'); plant(.86, Y - .17, 1.475, .46, wh, mat('leaf', '2f8f66', .5), 26, .22)
    for i, (c, h) in enumerate((('f7f9ff', .25), (BLUE, .28), ('8fa6ff', .22))): box(.56 + i * .050, Y - .17, .98 + .015 + h / 2, .042, .18, h, mat('b%d' % i, c, .55))
    carton(-.74, 1.95, 0, .72, .56, .60, -6); carton(-.70, 1.95, .60, .60, .48, .46, 6); carton(-.53, 1.90, 1.06, .40, .40, .36, -4, 'SIGNALS', open_=True); carton(.74, 1.75, 0, .62, .52, .50, 9); carton(.68, 1.72, .50, .50, .46, .44, -5, 'FRAGILE')
    gp, lpm = mat('globe', 'fff3df', .4, emit=3.6 if lamp else 0), mat('stand', NAVY, .4); cyl(1.30, 2.3, .9, .014, 1.8, lpm, bev=0); ball(1.30, 2.3, 1.90, .17, gp)
    # the signs: the A and its name in green, hers under it
    gm, bm = [mat(n, c, emit=p) for n, c, p in (('sa', GREEN if not mask else 'ff0000', 1 if mask else 9 * alt), ('sn', '5a7bff' if not mask else '00ff00', 1 if mask else 9 * nex))]
    if mask or alt: tube([[(a, b) for a, b in L] for L in A_LOGO], .016, gm, (-.83, Y - .06, 2.70), .44); text('ALTCOINIST', .20, Y - .06, 2.915, .315, gm, 'bc600', ex=.004)
    if mask or nex: neon('NEXORA', .20, Y - .06, 2.60, .115, '5a7bff', 1 if mask else 9, gap=.75, r=.0085)
    if mask:
        for o in bpy.data.objects:
            if o.type in ('MESH', 'CURVE', 'FONT') and o.data.materials and not o.data.materials[0].name.startswith(('sa', 'neon')): o.data.materials.clear(); o.data.materials.append(K)
            elif o.type == 'CURVE' and o.data.materials[0].name.startswith('neon'): o.data.materials.clear(); o.data.materials.append(bm)
    if alt: light('AREA', 0, Y - .28, 2.90, (0, Y + .3, 2.86), GREEN, 7.5, 1.7, .25); light('AREA', 0, Y - .30, 2.95, (0, 0, .9), GREEN, 15, 1.7, .25)
    if nex: light('AREA', .16, Y - .22, 2.62, (.16, Y + .3, 2.58), '3d5cff', 2.6, 1.2, .14); light('AREA', .16, Y - .26, 2.62, (0, 0, .9), '3d5cff', 5.5, 1.2, .2)
    if lamp: light('POINT', 1.30, 2.3, 1.90, (0, 0, 0), 'ffd9a8', 30, .17); light('AREA', -1.5, -1.6, 3.2, (0, 2.6, 1.4), 'ffe6c6', 16, 1.6)


# ------------------------------------------------------------------ the roof, long after midnight
def top(s, part):
    base, wa, wb, flash, bulbs = [part == k for k in ('base', 'wina', 'winb', 'flash', 'bulb')]; only = wa or wb; qb, ql, qc = quick(); K = mat('k', '000000', 1); m = lambda n, c, r=.6, **k: K if only else mat(n, c, r, **k); world(s, '4a5ec8', .16 if base else 0.)
    if base: box(0, 90, 12, 200, .1, 80, ramp('sky', ((.30, '5a3f9e'), (.80, '04071f'), (.345, '43379a'), (.42, '232a78'), (.52, '121a54'), (.64, '090e34')), .62), 0)
    if flash: box(0, 90, 12, 200, .1, 80, ramp('sky', ((.30, 'ffffff'), (.80, '303030'), (.45, 'b0b0b0')), .10), 0)
    R.seed(11); body = [m('bd%d' % i, c, .85) for i, c in enumerate(('1c2160', '232a70', '181c52', '2b2f7c'))]; A, B_ = [[mat('%s%d' % (n, i), c, emit=p * on) if on else K for i, (c, p) in enumerate((('ffd9a0', 7), ('ffb46a', 6), ('dfe8ff', 6)))] for n, on in (('wa', wa), ('wb', wb))]
    for i in range(78):
        x = R.uniform(-32, 32); y = R.uniform(26, 62); h = R.uniform(3, 15) * (1 + (y - 26) / 60); w = R.uniform(2.2, 5); z = -12; qb(x, y, z + h / 2, w, w, h, body[i % 4], 0)
        if R.random() < .4: qc(x, y, z + h + .7, .06, 1.6, body[0], bev=0)
        for _ in range(int(h * 2.4)):
            u, v, few, k = R.uniform(-.43, .43), R.uniform(.05, .97), R.random() < .055, R.randrange(3); qb(x + u * w, y - w / 2 - .03, z + v * h, .30, .02, .40, (B_ if few else A)[k], 0)
    bar = m('bar', 'eef2ff', .35); [qb(i * .15, 2.9, .60, .016, .016, .86, bar, 0) for i in range(-24, 25)]; box(0, 2.9, 1.04, 8, .05, .035, bar); box(0, 2.9, .16, 8, .03, .025, bar); qb(0, 1.5, 0, 10, 5, .02, m('deck', 'b58a86', .6), 0)
    bulb = mat('bulb', 'ffd28a', emit=40) if bulbs else (K if only else mat('boff', '6a5a50', .3)); wire = m('wire', '1a1640', .6)
    for (x0, z0, y0), (x1, z1, y1), sag in (((-3, 2.95, 1.2), (3, 2.55, 2.9), .30), ((-3, 2.5, 2.9), (3, 3.05, 1.5), .26)):
        P = [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t - sag * 4 * t * (1 - t)) for t in [i / 30 for i in range(31)]]; tube([[(a, d) for a, _, d in P]], .004, wire, (0, y0, 0)) if 0 else None; c = bpy.data.curves.new('w', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = .004; p = c.splines.new('POLY'); p.points.add(30); [setattr(a, 'co', (*b, 1)) for a, b in zip(p.points, P)]; u = bpy.data.objects.new('w', c); bpy.context.collection.objects.link(u); c.materials.append(wire); [ql(a, b, d - .05, .030, bulb, 24) for a, b, d in P[1::3]]
    box(-1.75, 2.35, .30, 1.1, .45, .6, m('planter', BLUE, .5)); [plant(-2.15 + i * .28, 2.35, .45, .75, m('pt', BLUE, .5), m('lf', '3c8a62', .5), 20, .24, i + 4) for i in range(4)]; box(1.7, 2.3, .42, .9, .5, .05, m('wd', 'e8d8c8', .6))
    if base: light('SUN', 0, 0, 0, (.5, .8, -.6), '8fa6ff', .35).data.angle = .05
    if flash: light('SUN', 0, 0, 0, (.15, .75, -.62), 'ffffff', 1.5).data.angle = .2; light('SUN', 0, 0, 0, (-.2, -.9, -.35), 'ffffff', 1.1).data.angle = .2


if __name__ == '__main__':
    k, out = sys.argv[1:3]; scale = float(sys.argv[3]) if len(sys.argv) > 3 else .5; n = int(sys.argv[4]) if len(sys.argv) > 4 else 40; s = M.clear(); a, p = k.split('-'); dict(move=move, van=van, new=new, top=top)[a](s, p); camera(s, scale, n); s.render.filepath = os.path.abspath(out); bpy.ops.render.render(write_still=True)

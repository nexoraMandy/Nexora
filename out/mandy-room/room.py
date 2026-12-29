"""The room of Mandy in white and blue, and the studio where the light changes (Blender, Cycles; the pieces are ../mandy-set/sets.py).   python room.py NAME OUT.exr [scale] [samples]
Light adds up, so each lamp is its own picture and the film turns them up, down and into another colour (stage.py):
    room-day   the white room, all its lamps but the sign          room-sign   what the sign and the blue strips throw on it     room-neon   the letters alone, white on black (a mask, out of focus like the rest)
    room-dayb, room-neonb   the same from 21 cm to the right: a plain wall behind her open hand
    st-key     the empty studio in white, lit from above           st-ring     the ring of light and what it throws on the wall
OUT.blend instead of OUT.exr keeps the set itself, to open in Blender (modelo/).
Upright, 1188 × 2112 (a story and 10% more, for the camera to move)."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../mandy-set'); import bpy, sets as M
from sets import mat, box, ball, ring, cyl, light, token, neon, screen, world
M.LET['N'] = [[(0, 0), (0, 1)], [(0, 1), (.62, 0)], [(.62, 0), (.62, 1)]]                                     # three straight tubes: bent, they went thin at the corners
D = os.path.dirname(os.path.abspath(__file__)); BLUE, NAVY = '2b4bff', '0a1560'; WHITE = 'f3f5fa'


def cam(s, scale, n, fstop=1.6, x=0.): M.camera(s, scale, n, lens=62, fstop=fstop, x=x, z=1.50, y=-3.2, at=(x, 0, 1.42), focus=3.2); s.render.resolution_x, s.render.resolution_y = 1188, 2112


def room(s, part):
    day, sg = part == 'day', part == 'sign'; world(s, 'c3d0ff', .25 if day else 0); wall = mat('wall', WHITE, .8, noise=.03, scale=70); wh = mat('wh', 'fbfcff', .42, coat=.25); blue = mat('blue', BLUE, .4, coat=.4); steel = mat('st', 'd5dbea', .28, .9)
    # the wall and the tall window on the right: the blue hour outside
    X0, X1, Z0, Z1 = .36, 1.02, 1.02, 2.08; box(-1.8 + X0 / 2, 2.35, 1.6, 3.6 + X0, .1, 4.2, wall, 0); box(X1 + 1, 2.35, 1.6, 2, .1, 4.2, wall, 0); box((X0 + X1) / 2, 2.35, Z1 + 1, X1 - X0, .1, 2, wall, 0); box((X0 + X1) / 2, 2.35, Z0 - 1, X1 - X0, .1, 2, wall, 0)
    for z in (Z0, Z1): box((X0 + X1) / 2, 2.29, z, X1 - X0 + .05, .07, .03, wh)
    for x in (X0, X1): box(x, 2.29, (Z0 + Z1) / 2, .03, .07, Z1 - Z0, wh)
    box((X0 + X1) / 2, 2.30, 1.70, X1 - X0, .03, .014, wh)
    if day:
        m = bpy.data.materials.new('sky'); m.use_nodes = True; n = m.node_tree.nodes; L = m.node_tree.links; n.clear(); g = n.new('ShaderNodeTexCoord'); q = n.new('ShaderNodeSeparateXYZ'); r = n.new('ShaderNodeValToRGB'); e = n.new('ShaderNodeEmission'); o = n.new('ShaderNodeOutputMaterial'); L.new(g.outputs['Generated'], q.inputs[0]); L.new(q.outputs['Z'], r.inputs[0]); L.new(r.outputs[0], e.inputs[0]); L.new(e.outputs[0], o.inputs[0]); e.inputs[1].default_value = .85
        C = r.color_ramp; C.elements[0].position = .40; C.elements[0].color = M.hexc('b9ccff'); C.elements[1].position = .62; C.elements[1].color = M.hexc('1a2fd0'); z = C.elements.new(.49); z.color = M.hexc('5b7dff'); box(8, 60, 8, 90, .1, 50, m, 0); lamp = mat('far', 'ffffff', emit=5); M.R.seed(5); [ball(M.R.uniform(3, 14), 40, M.R.uniform(-3.4, 1.2), .10, lamp, 16) for _ in range(22)]
    # the shelf on the left: white, two blue lines of light, few things
    for z in (.95, 1.30, 1.65): box(-.63, 2.17, z, .64, .26, .026, wh)
    if sg: st = mat('strip', BLUE, emit=16); [box(-.63, 2.285, z - .02, .60, .01, .008, st, 0) for z in (1.30, 1.65)]
    # bubbles of plain glass: a token only comes here in its own video, and the ones on the list today may be rejected tomorrow
    def bub(x, z, r, c, c2): ball(x, 2.14, z + .013 + r, r, mat('g' + c, c, .16, coat=1)); ring(x, 2.13, z + .013 + r, r * 1.05, r * .035, mat('r' + c, c2, .25, .7))
    bub(-.78, .95, .100, BLUE, 'e8edff'); bub(-.50, .95, .100, 'eef2ff', '9fb2ff'); bub(-.78, 1.30, .080, 'dfe6ff', '9fb2ff'); bub(-.50, 1.30, .100, '14248f', 'e8edff')
    cyl(-.80, 2.16, 1.65 + .013 + .075, .045, .15, wh); [box(-.60 + i * .042, 2.17, 1.65 + .013 + h / 2, .034, .17, h, mat('b%d' % i, c, .55)) for i, (c, h) in enumerate((('f7f9ff', .19), (BLUE, .21), ('f7f9ff', .18), (NAVY, .20)))]
    # the desk with the map
    box(.74, 1.95, .80, .86, .5, .035, wh); cyl(.62, 2.0, .83, .08, .015, steel); box(.62, 2.03, .92, .03, .02, .18, steel)
    if day: screen(.62, 1.98, 1.17, .44, .33, D + '/img/screen.png', 1.15)
    else: box(.62, 2.0, 1.17, .47, .03, .36, mat('scoff', '05070f', .3))
    box(0, 1, 0, 8, 8, .02, mat('floor', 'e6eaf4', .35, coat=.4), 0)
    if part == 'neon': [o.data.materials.clear() or o.data.materials.append(mat('off', '000000', 1)) for o in list(bpy.data.objects) if o.type == 'MESH']; neon('NEXORA', 0, 2.24, 2.30, .165, 'ffffff', 1, gap=.55, r=.0105)
    if sg: light('AREA', 0, 2.05, 2.39, (0, 2.6, 2.39), '3d5cff', 1.6, 1.15, .16)
    if day: light('AREA', -1.7, -.6, 3.4, (-.1, 2.3, 1.5), 'ffffff', 40, 1.4); light('AREA', 1.9, .6, 2.6, (.4, 2.3, 1.2), '7f9bff', 20, 1.2); light('SPOT', 0, .9, 4.1, (0, 2.3, 1.5), 'ffffff', 150, .35)


def studio(s, part):
    """a seamless wall, round at the foot, everything white: the colour is given in the film"""
    world(s, 'ffffff', .10 if part == 'key' else 0); m = mat('cyc', 'e8e8e8', .62); me = bpy.data.meshes.new('c'); P = [(y, 0) for y in (-4, 0, 1.2)] + [(1.2 + math.sin(math.radians(a)) * 1.1, 1.1 - math.cos(math.radians(a)) * 1.1) for a in range(5, 91, 5)] + [(2.3, 6)]; V = [(x, y, z) for x in (-6, 6) for y, z in P]; N = len(P); me.from_pydata(V, [], [(i, i + 1, N + i + 1, N + i) for i in range(N - 1)]); o = bpy.data.objects.new('c', me); bpy.context.collection.objects.link(o); me.materials.append(m); [setattr(f, 'use_smooth', True) for f in me.polygons]
    if part == 'ring': ring(0, 1.95, 1.62, .60, .0135, mat('halo', 'ffffff', emit=14))
    else: ring(0, 1.95, 1.62, .60, .0135, mat('halo', 'e0e0e0', .4)); light('AREA', -1.4, -.2, 3.9, (0, 2.3, 1.7), 'ffffff', 92, 1.0); light('SPOT', 0, .7, 4.2, (0, 2.1, 1.3), 'ffffff', 160, .4)


if __name__ == '__main__':
    k, out = sys.argv[1:3]; scale = float(sys.argv[3]) if len(sys.argv) > 3 else 1; n = int(sys.argv[4]) if len(sys.argv) > 4 else 96; s = M.clear(); a, p = k.split('-'); b = p[-1] == 'b'; p = p.rstrip('b') if b else p; (room if a == 'room' else studio)(s, p); cam(s, scale, n, 2.0 if a == 'room' else 2.2, .21 if b else 0.); o = os.path.abspath(out)
    if out.endswith('.blend'): bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=o, compress=True)                # the set itself, to open in Blender
    else: s.render.filepath = o; bpy.ops.render.render(write_still=True)

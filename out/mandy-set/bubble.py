"""One bubble on her hand, cut out, in the light of the set.   python bubble.py LOGO.webp OUT.png"""
import sys, bpy; sys.argv, A = [sys.argv[0]], sys.argv[1:]
import sets as M
s = M.clear(); M.world(s, '5a48b8', .5); M.token(0, 0, 1.32, .2, A[0], .45); M.light('AREA', -1.2, -1.4, 2.5, (0, 0, 1.32), 'ffd9ee', 60, .8); M.light('AREA', -1.2, .5, 1.3, (0, 0, 1.32), 'ff5fb0', 60, .5, 1.4); M.light('AREA', 1.2, .5, 1.3, (0, 0, 1.32), 'ffa04d', 45, .4, 1.2)
M.camera(s, 1, 96, lens=140, fstop=22); s.render.resolution_x = s.render.resolution_y = 700; s.render.film_transparent = True; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; s.view_settings.view_transform = 'Standard'; s.render.filepath = A[1]; bpy.ops.render.render(write_still=True)

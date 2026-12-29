"""where her lips are in every picture of a clip, in pixels of the render (960×920): [x0, y0, x1, y1] → $NXV_WORK/lips/box.json, for loop.js NAME lips, which draws only that part again"""
import json, os, sys; import numpy as np; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import acting, lips; json.dump({k: [[int(v) for v in (*(p[48:108].min(0) / .75 - 12), *(p[48:108].max(0) / .75 + 13))] for p in lips.points(k)] for k in acting.SHOTS}, open(os.environ['NXV_WORK'] + '/lips/box.json', 'w'))

"""The room of the series at night, out of focus, for what stands behind the notebook: three pictures of room.py (day, sign, letters) added up with the day almost out.
    SERIES=… python3 night.py WORK OUT.jpg        (WORK/full/room-day.exr, room-sign.exr, room-neon.exr)"""
import os, sys, numpy as np, cv2
W, OUT = sys.argv[1:3]; sys.argv = ['x', W]; sys.path.insert(0, os.environ['SERIES'] + '/../mandy-room'); import stage as R; K, hx, B = R.K, R.hx, R.B
up = lambda p: cv2.resize(K.plate(f'{W}/full/{p}.exr'), (1188, 2112), interpolation=cv2.INTER_CUBIC).clip(0, 60); m = np.clip(np.clip(up('room-neon')[..., 1], 0, 1)[..., None] * 1.5, 0, 1)
o = (up('room-day') * hx('6f8bff') * .03 + up('room-sign') * 2.4) * (1 - m) + m * hx('dbe4ff') * 4.5; h = np.maximum(o - .6, 0); o = B(o + .25 * B(h, 12) + .2 * R.BB(h, 40), 5.)
cv2.imwrite(OUT, (np.clip(o / 4, 0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8)[..., ::-1], [1, 95])                   # four times darker than it is: film.js gives it back

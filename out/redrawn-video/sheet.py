# python3 sheet.py 1,4.5,… → $NXV_WORK/prev/_s.jpg: the pictures of rec.js preview, side by side (3 in a row)
import cv2, numpy as np, os, sys
D = os.environ['NXV_WORK'] + '/prev/'; L = sys.argv[1].split(','); w, h = (640, 360) if len(L) > 6 else (960, 540); c = 1920 // w; I = [cv2.resize(cv2.imread(D + n + '.jpg'), (w, h), interpolation=cv2.INTER_AREA) for n in L]
for im, n in zip(I, L): cv2.putText(im, n, (8, h - 10), 0, .5, (120, 200, 255), 1)
I += [np.zeros((h, w, 3), np.uint8)] * (-len(I) % c); cv2.imwrite(D + '_s.jpg', np.vstack([np.hstack(I[i:i + c]) for i in range(0, len(I), c)]), [1, 86])

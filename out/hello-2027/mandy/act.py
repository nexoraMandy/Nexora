"""The same acting as in ../../last-24-hours/mandy/act.py (she watches the sky, wishes a happy new year, winks), seen from the front: her face in the middle, both shoulders in the picture."""
import os, sys, importlib.util
_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../last-24-hours/mandy/act.py'); _s = importlib.util.spec_from_file_location('act24', _p); _m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m)
globals().update({k: v for k, v in vars(_m).items() if not k.startswith('__')})
#           second, width of the window in points of the photo, where her face is on the screen
CAM = dict(a=[(0., 2150, 960, 452), (4.9, 2060, 960, 462), (5.3, 1960, 960, 470), (7.4, 1910, 960, 474), (9.5, 2060, 960, 462), (13.5, 1960, 960, 470)]); EASE = lambda k, i: i == 1
if __name__ == '__main__': report(SHOTS, play, count, first)

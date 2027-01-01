"""What scene.py has to know of places.py without opening Blender: the size of the pictures, where the men walk, where the files are ($PLACES)."""
import os, re, math
_s = open(os.path.dirname(os.path.abspath(__file__)) + '/places.py').read(); FOV, MX, MY = eval(re.search(r'FOV, MX, MY = ([\d., ]+)', _s)[1]); MEN = eval(re.search(r'MEN = (\[.*?\])  ', _s)[1]); DIR = os.environ['PLACES']
_f = lambda sh: sh[0] / (2 * math.tan(math.radians(FOV / 2)) * MY)
px = lambda x, sh: sh[1] / 2 + x * _f(sh)
py = lambda y, sh: sh[0] / 2 + y * _f(sh)

"""Stage 10: from the pictures of loop.js to the small clips of the page, OUTSIDE THE SITE: everything goes to a folder of its own (NOIR, by default $NXV_WORK/noir) until the owner says it may go to the page.
    NXV_WORK=… python3 site/noir.py [idle1 no …]      the same finish as scripts/mandy_noir.py (same size, same three kinds of file, every clip tied to one and the same picture), without the two repairs the old model needed:
the middle tones are not lifted (her eyes can be read now, and it turned the coat brown), and the corner of the collar is not painted over (it is black by itself)"""
import json, os, sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / 'scripts'), str(R / 'out/mandy-3d/site')]
import mandy_noir as N
N.OUT = Path(os.environ.get('NOIR') or os.environ['NXV_WORK'] + '/noir'); N.OUT.mkdir(parents=True, exist_ok=True); N.MAN = N.OUT / 'mandy_noir.json'; N.SITE = R / 'out/mandy-3d/site'
N.lift = lambda c: 1.; N.wool = lambda c: c


class Root(type(R)):
    """mandy_noir.clip() reads the size of what it has just written from the site: here it is in the folder"""
    def __truediv__(s, o): return N.OUT / o[len('assets/noir/'):] if str(o).startswith('assets/noir/') else R / o


N.ROOT = Root(R)
if __name__ == '__main__': N.main()

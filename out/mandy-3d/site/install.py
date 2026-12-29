"""The new Mandy goes to the page MANDY FILES (28/12/2026, the owner: "Pode colocar no site de testes"): site/pronto → assets/noir + data/mandy_noir.json + data/mandy_lips.json. Then the build of the site.
    python3 out/mandy-3d/site/install.py [FOLDER]      FOLDER: what noir.py and lips.py wrote ($NXV_WORK/noir); it is put in site/pronto first. Without it: what is in site/pronto
Only her own files change there (c-*, m*, lips.*, wink.*): the films of the opening (o-*), the fonts and the rest stay as they are."""
import glob, hashlib, json, os, re, shutil, sys
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(f'{D}/../../..'); P = f'{D}/pronto'; OURS = re.compile(r'(c-[\w]+|m\d+|lips|wink)\.')
names = lambda man, lips: {u.split('/')[-1] for u in re.findall(r'assets/noir/[\w.\-]+', json.dumps(man) + json.dumps(lips))}


def main(src=None):
    if src:
        man, lips = (json.load(open(f'{src}/{f}')) for f in ('mandy_noir.json', 'mandy_lips.json')); w = glob.glob(f'{P}/wink.*.mp3') + glob.glob(f'{src}/wink.*.mp3'); assert w, 'the harp of the wink (wink.py): wink.<hash>.mp3'; man['wink'] = 'assets/noir/' + os.path.basename(w[-1]); lips['by'] = 'out/mandy-3d/site/lips.py'
        keep = names(man, lips); [os.remove(f'{P}/{f}') for f in os.listdir(P) if OURS.match(f) and f not in keep]; [shutil.copy(f'{src}/{f}', f'{P}/{f}') for f in keep if os.path.exists(f'{src}/{f}')]
        json.dump(man, open(f'{P}/mandy_noir.json', 'w'), indent=1); json.dump(lips, open(f'{P}/mandy_lips.json', 'w'), separators=(',', ':'))
    man, lips = (json.load(open(f'{P}/{f}')) for f in ('mandy_noir.json', 'mandy_lips.json')); need = names(man, lips); gone = [f for f in need if not os.path.exists(f'{P}/{f}')]; assert not gone, gone
    N = f'{R}/assets/noir'; old = [f for f in os.listdir(N) if OURS.match(f) and f not in need]; [os.remove(f'{N}/{f}') for f in old]; [shutil.copy(f'{P}/{f}', f'{N}/{f}') for f in need]
    open(f'{R}/data/mandy_noir.json', 'w').write(json.dumps(man, indent=1) + '\n'); json.dump(lips, open(f'{R}/data/mandy_lips.json', 'w'), separators=(',', ':'))
    print(len(need), 'files in the page,', len(old), 'old ones out;', len(man['c']), 'clips,', len(lips['s']), 'recordings with a mouth')


if __name__ == '__main__': main(*sys.argv[1:2])

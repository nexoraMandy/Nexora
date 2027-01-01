"""The noises of the episodes, made by ElevenLabs from a description (one take is enough; they are kept in fx/).   python3 fx.py [name …]"""
import json, os, sys, urllib.request
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/../../../scripts'); import mandy_tts as T
FX = {'pop': ('Toaster pops: a loud sharp metallic spring clack as the lever jumps up, bright, one hit, close microphone', .8, .7), 'pop2': ('Loud toaster ejecting toast, ka-ching spring mechanism snap, comic, single hit, studio foley', .8, .5), 'down': ('Pushing down the lever of a vintage toaster, one short mechanical click clack, close, dry', .6, .6), 'crunch': ('One big crunchy bite into very crispy dry toast, close microphone, dry', .9, .6), 'chew': ('A person chewing crispy toast with the mouth closed, close microphone, dry, no voice', 2., .6),
      'dish': ('A small porcelain plate sliding on a smooth table and stopping, short, close, dry', .7, .6), 'rattle': ('A metal toaster trembling and rattling nervously on a table, getting stronger, with a little steam hiss', 2.6, .5), 'ding': ('Loud hotel desk bell, one single bright ding, close', 1.5, .6),
      # THE RUG
      'flop': ('A heavy rolled up carpet falls over on a wooden table, one soft deep thud, close, dry', .9, .6), 'shake': ('Somebody shakes a heavy rolled carpet very fast, cloth flapping, close, dry, comic', 1.4, .6), 'button': ('A plastic button drops on a hard table, bounces and spins to a stop, close, dry', .9, .7), 'sock': ('A small soft cloth plop, a wool sock falling on a table, short, close, dry', .6, .6), 'tug': ('A short hard tug on a heavy carpet on a wooden floor, cloth dragging, one pull, close', .6, .6), 'yank': ('A carpet is yanked away very fast, loud cloth whoosh swish, comic, short', .7, .6), 'fall': ('A person falls flat on a wooden floor in a quiet office, one heavy thud, a desk lamp and glasses rattle after it', 1.8, .6), 'hat': ('A felt hat lands on a wooden desk, one very soft tap, close, dry', .6, .6),
      # WHO PAID YOU?
      'squawk': ('One short funny parrot squawk, close, dry', .7, .6), 'flap': ('A small parrot flaps its wings quickly, a few flutters, close, dry', .9, .6), 'crack': ('A parrot bites a crisp cracker, crumbs, two quick crunches, close, dry', .9, .6), 'perch': ('A small bell on a bird perch jingles once, tiny, close, dry', .9, .6), 'wood': ('A wooden bird perch creaks and swings a little, close, dry', .9, .5)}
if __name__ == '__main__':
    key = os.environ.get('ELEVENLABS_API_KEY', 'proxy'); os.makedirs(D + '/fx', exist_ok=True); print('credits before', T.credits_left(key))
    for k in sys.argv[1:] or FX:
        p = f'{D}/fx/{k}.mp3'; text, sec, inf = FX[k]
        if os.path.exists(p): continue
        r = urllib.request.Request('https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128', data=json.dumps(dict(text=text, duration_seconds=max(.5, sec), prompt_influence=inf)).encode(), headers={'xi-api-key': key, 'Content-Type': 'application/json'}); open(p, 'wb').write(T._post(r, k)); print(k, os.path.getsize(p))
    print('credits after', T.credits_left(key))

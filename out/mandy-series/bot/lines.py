"""The new lines of Mandy for this video (English only: the owner, 28/12/2026).   python3 lines.py [name …]   records what is missing in vo/. It spends credits: never run it only to read the balance."""
import os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/../../../scripts'); import mandy_tts as T
SAID = dict(
    tmove="I'm moving into your Telegram.",
    tfirst='But first, see what happens before a signal.',
    tread='I read token after token. Most of them never make it.',
    tnine='Nine filters. No dev dumping. No snipers holding the supply. No group of wallets faking a crowd.',
    tstay='If it passes, it stays under analysis. It can fall. It can come back.',
    twait="Good token, wrong moment? I wait.",
    tget='And then... you get the signal.',
    tsure='It says how sure I am.',
    tdouble='If it doubles, I tell you.',
    tbreak='And if something breaks, I tell you that too.',
    tturn='Your turn. Send me any address.',
    tfound='If I already found it, you see where.',
    tscan="If I didn't, I scan it right there.",
    tname="And if it's good, the signal goes out with your name on it.",
    tkey='The key is two hundred fifty thousand NEXORA. Here, and on the site.',
    tsee='See you in the group.')
if __name__ == '__main__':
    V = T.VOICES['en']; key = os.environ.get('ELEVENLABS_API_KEY', 'proxy'); left = T.credits_left(key); print('credits', left, 'letters', sum(len(s) for k, s in SAID.items() if not os.path.exists(f'{D}/vo/{k}.mp3')))
    for k, s in SAID.items():
        p = f'{D}/vo/{k}.mp3'
        if (sys.argv[1:] and k not in sys.argv[1:]) or os.path.exists(p): continue
        open(p, 'wb').write(T.tts(key, V['id'], V['model'], None, V['settings'], s)); print(k, round(os.path.getsize(p) / 1e3), 'kB')

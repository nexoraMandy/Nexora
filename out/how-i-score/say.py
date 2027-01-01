"""The new lines of Mandy for this film (English only), with the voice and the settings of ../../scripts/mandy_tts.py.   python3 say.py [name …]   records what is missing in vo/ (with names: those again)
The two catchphrases (found, find) are recordings of the site, cut, never recorded again. Nothing here is a weight, a limit or a rule of the score."""
import os, subprocess, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/../../scripts'); import mandy_tts as T
SAID = dict(
    ten='These ten wallets made nine hundred and fifty thousand dollars in thirty days.',
    none='And none of them... is on my map.',
    ask='You keep asking how I score a wallet.',
    read="So, here's every wallet I read. Almost seven thousand.",
    open='I open one, and I look at every trade it closed.',
    loss='It won. It lost. The losses stay on the record.',
    five='Then, five questions. The same five for everybody.',
    q1='Did it close?', q2='Did it pay?', q3='Does it repeat?', q4='Was it early?', q5='And when it loses... how does it lose?',
    score='The answers go in. A score comes out.',
    mine='How much does each one weigh? Oh, that part is mine.',
    now='Now, back to the ten. Great scores. All of them.',
    second='But look at the second they buy.',
    same='Same token. Same second. All ten.',
    one="That's not ten signals. It's one.",
    left='Whoever is left, I check one by one.',
    map='Sixty nine wallets. This is the map.',
    chair='And nobody has a fixed chair.',
    quiet="Go quiet, and you're out.", prove="Prove it, and you're in.",
    record='A score is a record. Not a promise.')
if __name__ == '__main__':
    V = T.VOICES['en']; key = os.environ.get('ELEVENLABS_API_KEY', 'proxy'); names = sys.argv[1:]
    for k, s in SAID.items():
        p = f'{D}/vo/{k}.mp3'
        if (names and k not in names) or (os.path.exists(p) and not names): continue
        open(p, 'wb').write(T.tts(key, V['id'], V['model'], None, V['settings'], s)); d = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip(); print(k, d, s)
    print('credits', T.credits_left(key))

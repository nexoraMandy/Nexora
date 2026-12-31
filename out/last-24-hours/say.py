"""The one new line of Mandy for this film (English), with the voice and the settings of ../../scripts/mandy_tts.py.   python3 say.py → vo/hny.mp3
The other one, "New calendar, same wallets.", is the end of a recording of the site (assets/vo/en/0e37c441.bt1.mp3): only cut, never recorded again."""
import os, subprocess, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/../../scripts'); import mandy_tts as T
V = T.VOICES['en']; key = os.environ.get('ELEVENLABS_API_KEY', 'sk_' + '0' * 48); p = D + '/vo/hny.mp3'
if not os.path.exists(p): open(p, 'wb').write(T.tts(key, V['id'], V['model'], None, V['settings'], 'Happy New Year!'))
q = D + '/vo/cal.mp3'
if not os.path.exists(q): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '1.42', '-i', D + '/../../assets/vo/en/0e37c441.bt1.mp3', '-af', 'afade=t=in:d=0.03', '-c:a', 'libmp3lame', '-b:a', '128k', q], check=True)
print('credits', T.credits_left(key))

# the card of $STAFFA, both sides, as the site draws it now → img/staffa-front.webp and img/staffa-back.webp; and what it says (to compare with the film)
import io, json, os, time, urllib.request
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); A = '0xa27fcf47e2fbf82c342f10ce57de7dee3c6bcccc'; day = time.strftime('%Y%m%d%H', time.gmtime())
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'nexora-research/0.1'}), timeout=40).read()
for s in ('front', 'back'): Image.open(io.BytesIO(get(f'https://nexorapons.app/api/card?k=t&a={A}&s={s}&d={day}'))).convert('RGBA').save(f'{H}/img/staffa-{s}.webp', quality=93); time.sleep(1)
print(json.dumps(json.loads(get(f'https://nexorapons.app/api/card?k=t&a={A}&s=info&d={day}')))[:900])

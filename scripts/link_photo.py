"""The picture of the link of the site on X, Telegram and WhatsApp (27/12/2026; owner: "O site da Nexora tá sem foto").
The page said og:image = "og.jpg", without the address of the site: X only takes a whole address and showed a grey box.
The ?v= comes from the picture itself: a new og.jpg gets a new address, and nobody keeps showing the old one.
The pictures are made in out/link-photo (four of them; og.jpg is the one in use)."""
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OLD = '<meta property="og:image" content="og.jpg">'


def apply(s):
    if s.count(OLD) != 1:
        raise SystemExit('link_photo: og:image não encontrado ou repetido')
    v = hashlib.sha256((ROOT / 'og.jpg').read_bytes()).hexdigest()[:8]
    return s.replace(OLD, f'<meta property="og:site_name" content="NEXORA"><meta property="og:image" content="https://nexorapons.app/og.jpg?v={v}">'
                          '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">')

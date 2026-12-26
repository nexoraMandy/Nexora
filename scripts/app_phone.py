"""O celular como aplicativo (26/12/2026, ideia 6 escolhida pelo dono), até 860 px: barra embaixo com os lugares do site e a Mandy no meio, topo enxuto
(nome, carteira, menu) e o mapa inteiro, num quadro alto, na primeira tela. O cabeçalho antigo virou o menu; o painel da Mandy que cobria a tela saiu
(ela abre pelo botão do meio).

    python3 scripts/app_phone.py --art     # refaz o retrato do botão (assets/ui/mandy.<hash>.webp), a partir do busto do terminal

Chave `celular_app` (precisa da `mapa_podio`, que arruma o mapa em qualquer formato de quadro, e da `visual_novo`). Desligada, volta o celular de antes.
"""
import glob, hashlib, os, re, sys
from token_logo import js_source, css_source

MARK = '/*nx-ap*/'
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
IC = {
    'w': '<circle cx="8" cy="9" r="4"/><circle cx="17" cy="7" r="2.4"/><circle cx="16" cy="16" r="3.4"/>',
    't': '<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="3.4"/>',
    'f': '<path d="M3 7h6l2 2h10v10H3z"/>',
    'r': '<path d="M5 9v6M9 6v12M13 10v4M17 7v10M21 10v4"/>',
}


def art():
    import io
    from PIL import Image
    src = sorted(glob.glob(os.path.join(ROOT, 'assets/mt/b00.*.webp')))[0]
    im = Image.open(src).convert('RGBA').crop((492, 0, 782, 290)).resize((192, 192), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'WEBP', quality=88, method=6); b = b.getvalue()
    os.makedirs(os.path.join(ROOT, 'assets/ui'), exist_ok=True)
    for old in glob.glob(os.path.join(ROOT, 'assets/ui/mandy.*.webp')): os.remove(old)
    out = f'assets/ui/mandy.{hashlib.sha256(b).hexdigest()[:8]}.webp'
    open(os.path.join(ROOT, out), 'wb').write(b); print(out, len(b))


def apply(html: str) -> str:
    if MARK in html:
        return html

    def once(old, new, count=1):
        nonlocal html
        n = html.count(old)
        if n != count:
            raise SystemExit(f'app_phone: ponto de inserção inválido ({n}x): {old[:90]}')
        html = html.replace(old, new)

    pic = glob.glob(os.path.join(ROOT, 'assets/ui/mandy.*.webp'))
    if len(pic) != 1:
        raise SystemExit('app_phone: falta o retrato do botão (python3 scripts/app_phone.py --art)')
    svg = lambda k: f'<svg viewBox="0 0 24 24" aria-hidden="true">{IC[k]}</svg>'
    # o botão da carteira do celular muda de lugar (era ao lado do contrato)
    m = re.search(r'<button type="button" class="tbtn nx-wallet-icon nx-wallet-icon--row".*?</button>', html, re.S)
    wallet = m.group(0) if m else ''
    if m: html = html[:m.start()] + html[m.end():]
    files = 'nxmfm' in html
    top = ('<div id="nxat"><button type="button" class="nm" aria-label="NEXORA">NEXORA</button>' +
           # o idioma à vista, ao lado da carteira (o dono, 26/12/2026: "para a pessoa saber que tem mudança de língua, coloca um atalho na parte de cima do telefone")
           '<button type="button" class="lg" data-noi18n aria-label="Language: English / Português" title="English / Português"><b>EN</b><b>PT</b></button>' + wallet +
           '<button type="button" class="mn" aria-expanded="false" aria-label="Open the menu"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16"/><path d="M4 12h16"/><path d="M4 17h16"/></svg></button></div>')
    tab = ('<nav id="nxab" aria-label="NEXORA">'
           f'<button type="button" data-ap="wallets">{svg("w")}<span>WALLETS</span></button><button type="button" data-ap="tokens">{svg("t")}<span>TOKENS</span></button>'
           f'<button type="button" class="m" data-ap="mandy" title="Talk to Mandy"><i><img src="/assets/ui/{os.path.basename(pic[0])}" alt="" width="64" height="64" decoding="async"></i><b>MANDY</b></button>'
           f'<button type="button" data-ap="files">{svg("f")}<span>{"FILES" if files else "ROADMAP"}</span></button><button type="button" data-ap="radio">{svg("r")}<span>RADIO</span></button></nav>')
    once('<header id="hud">', top + tab + '<header id="hud">')
    once('</head>', '<style id="nxap-css">' + css_source('app_phone.css') + '</style></head>')
    at = 'function R(){const e=ut.view,t=ut.id,n=500,a=280;'
    once(at, js_source('app_phone.js') + '\n' + at)
    once('nxLnBoot(),new IntersectionObserver', 'nxLnBoot(),nxApBoot(),new IntersectionObserver')
    # o nome do que está aberto no alto do mapa; e a barra de baixo acompanha a página
    once('n+" / "+e.toUpperCase()+" / "+("wallet"===e?ae[ut.id].a:se[ut.id].sym)}', 'n+" / "+e.toUpperCase()+" / "+("wallet"===e?ae[ut.id].a:se[ut.id].sym),nxApSync()}')
    # o globo da troca de idioma sai do botão que a pessoa tocou
    if 'const b=X("#nxlang"),r=b&&b.getBoundingClientRect();return r&&r.width?r:' in html:
        once('const b=X("#nxlang"),r=b&&b.getBoundingClientRect();return r&&r.width?r:', 'const b=X("#nxlang"),r=[X("#nxat .lg"),b].map(e=>e&&e.getBoundingClientRect()).find(r=>r&&r.width);return r?r:')
    # calada fora do terminal: no telefone não há mais o painel com o que ela diz
    once('function m(e,t=!0){if(Oe.hush)return void nxHush(e);', 'function m(e,t=!0){if(Oe.hush||nxApOn()&&!Ht.open)return void nxHush(e);')
    once('if (Oe.hush && ("lite" === Ie.tier || innerWidth <= 860)) return;', 'if (Oe.hush && "lite" === Ie.tier || nxApOn()) return;')
    # uma carteira ou um token aberto: o mesmo quadro alto, e a faixa dos botões embaixo
    once('const H = Math.round(.56 * f.clientWidth) + h;', 'const H = innerWidth + h;')
    once('f.style.height = H + "px"; f.classList.add("nxgs");', 'f.style.height = "calc(var(--nxaph) + " + h + "px)"; f.classList.add("nxgs");')
    if 'function nxrtQ(sel) {' in html:
        once('function nxrtQ(sel) {', 'function nxrtQ(sel) {\nconst ap = nxApFor(sel); if (ap) return ap;')
    # o toque na aba RÁDIO abre as estações; o toque "fora" que fecha o menu não pode ser esse mesmo toque
    once('!m.hidden&&!ev.target.closest("#nxrm,#nxradio .nxr-n")&&nxRMenu(!1)', '!m.hidden&&!ev.target.closest("#nxrm,#nxradio .nxr-n,#nxab")&&nxRMenu(!1)')
    return html


if __name__ == '__main__':
    if '--art' in sys.argv: art()

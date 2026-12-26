"""O visual novo (26/12/2026, ideia 4 escolhida pelo dono): a Mandy acesa desde a chegada, em silêncio até a pessoa mexer com ela; a luz do palco
branca quente no lugar do amarelo-esverdeado; a barra do topo sólida; quatro cores com significado; o resultado grande nas TVs laterais.

Chave `visual_novo`. Desligada, ela volta a esperar desligada (silhueta) e o resto fica como era. A luz do palco é trocada no `bgstage.py` (`LIGHT`).
"""
from token_logo import js_source, css_source

MARK = '/*nx-ln*/'
LIGHT = '#ffdcae'


def apply(html: str) -> str:
    if MARK in html:
        return html

    def once(old, new, count=1):
        nonlocal html
        n = html.count(old)
        if n != count:
            raise SystemExit(f'look_new: ponto de inserção inválido ({n}x): {old[:90]}')
        html = html.replace(old, new)

    once('</head>', '<style id="nxln-css">' + css_source('look_new.css') + '</style></head>')
    # acesa e calada
    once('function T(e,t){Oe.on=e;', js_source('look_new.js') + '\nfunction T(e,t){Oe.on=e;')
    once('e?($(),async function(){if(!Be.checked', 'e?(Oe.hush||$(),async function(){if(!Oe.hush&&!Be.checked')
    once('T(!1,!0),new IntersectionObserver', 'nxLnBoot(),new IntersectionObserver')
    once('function m(e,t=!0){', 'function m(e,t=!0){if(Oe.hush)return void nxHush(e);')
    once('b(),t||m("Hi, I\'m Mandy. Click me', 'b(),Oe.hush?nxHush("Hi, I\'m Mandy. Click me and I\'ll take you to the terminal."):t||m("Hi, I\'m Mandy. Click me')
    once('Oe.on&&m(U()),d(),setTimeout(w,900)', 'Oe.on&&!Oe.hush&&m(U()),d(),setTimeout(w,900)')      # a saudação fica escrita
    # o primeiro toque nela: o terminal, uma pergunta, o botão da voz
    once('E.open?t&&E.send(t):Tt||(n(),Oe.on||T(!0,!0),', 'E.open?t&&E.send(t):Tt||(n(),nxWake()||Oe.on||T(!0,!0),')
    once('async function I(e){if(!(e=String(e||"").trim().slice(0,160))||!Oe.on||Be.busy)return;', 'async function I(e){if(!(e=String(e||"").trim().slice(0,160))||!Oe.on||Be.busy)return;nxWake();')
    once('X("#mvoice").addEventListener("click",()=>{n(),i("metal"),y(!Oe.voice)})', 'X("#mvoice").addEventListener("click",()=>{n(),i("metal"),nxWake(1)||y(!Oe.voice)})')
    once('X("#mtog").addEventListener("click",()=>{n(),i("metal"),T(!Oe.on)})', 'X("#mtog").addEventListener("click",()=>{n(),i("metal"),Oe.hush&&(Oe.hush=0,self.nxMvHold=0,document.documentElement.classList.remove("nxln-hush"),y(Oe.voice,!0)),T(!Oe.on)})')
    if 'function main(){if(dead)return;const n=N[pose]' in html:
        once('function main(){if(dead)return;const n=N[pose]', 'function main(){if(dead||self.nxMvHold)return;const n=N[pose]')
    return html

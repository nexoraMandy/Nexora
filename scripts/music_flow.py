"""A música não para (27/12/2026).

O dono: "o app no telefone e no pc talvez tá com bug na música e som, às vezes a música trava, a música tem que tocar o tempo todo e todos os sons também".
O que falhava e o que mudou está no começo do music_flow.js. Chave 'musica_firme' (precisa da 'audio_volta'). Aplicado logo depois do audio_wake.
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
MARK = '/*nx-music-flow*/'
ANCHOR = 'function P(e,t,n=!0,a){'


def apply(html: str) -> str:
    if MARK in html:
        raise SystemExit('music_flow: o módulo já foi aplicado nesta página')

    def swap(old, new, n=1):
        nonlocal html
        if html.count(old) != n:
            raise SystemExit(f'music_flow: trecho não encontrado ou repetido ({html.count(old)}): {old[:80]}')
        html = html.replace(old, new)

    js = (HERE / 'music_flow.js').read_text(encoding='utf-8')
    if '</script>' in js:
        raise SystemExit('music_flow: fonte com fechamento de tag')
    swap('we.ctx=new e;', 'we.ctx=nxSfCtx(e);')
    # the notes: asked for early, one bad note does not stop the music, another station is heard at once
    swap('for(;xe.t<e.currentTime+.3;)(S.f?S.f(xe.step,xe.t):r(xe.step,xe.t)),xe.step++,xe.t+=T*(xe.step%2?W:2-W)}', 'nxSfRun(e,S,T,W)}')
    # it begins where it was left, and comes up sooner the second time
    swap('xe.t=we.ctx.currentTime+.2,xe.step=0,', 'xe.t=we.ctx.currentTime+.2,xe.step=nxSfFrom(),')
    swap('xe.g.gain.setTargetAtTime(.55,we.ctx.currentTime,1.8)', 'xe.g.gain.setTargetAtTime(Ht.spk?.2:.55,we.ctx.currentTime,nxSfRise())')
    swap('{document.hidden?u():Tt||d()}', '{document.hidden?nxSfLeave():Tt||d()}')
    # another station (the radio), another music (MANDY FILES)
    swap('xe.g.gain.cancelScheduledValues(c.currentTime);xe.g.gain.setTargetAtTime(1e-4,c.currentTime,.12);setTimeout(()=>{xe.step=0;xe.t=c.currentTime+.08;'
         'xe.g.gain.setTargetAtTime(Ht.spk?.2:.55,c.currentTime,.6)},380)', 'nxSfSwap(.6)')
    tune = ('  xe.g.gain.cancelScheduledValues(c.currentTime);\n  xe.g.gain.setTargetAtTime(1e-4, c.currentTime, .12);\n'
            '  setTimeout(() => { if (!xe.run) return; xe.step = 0; xe.t = c.currentTime + .08; xe.g.gain.setTargetAtTime(Ht.spk ? .2 : .55, c.currentTime, .7); }, 380);\n')
    if 'function nxMfTune(' in html:
        swap(tune, '  nxSfSwap(.7);\n')
    # a short note leaves the engine when it ends (it stayed .6 s more, silent, and that was most of the work of the busy stations)
    swap('x.start(t);x.stop(t+dur+.6)}', 'x.start(t);x.stop(t+dur+(o.sus?.6:.05))}')
    # the microphone, and the kind of sound of the iPhone
    swap('h(1);try{e.start()}', 'h(1);nxSfMic(1);try{e.start()}', 2)
    swap('function h(e){Ht.spk=!!e;', 'function h(e){Ht.spk=!!e;e||nxSfMic(0);')
    swap('function o(e){we.on=e,', 'function o(e){we.on=e,nxSfSession(),')
    # inside the site's main block, like the rest of the engine
    swap(ANCHOR, MARK + js + '\n' + ANCHOR)
    return html

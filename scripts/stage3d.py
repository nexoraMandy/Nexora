"""O PALCO EM 3D (27/12/2026, o dono: "a mandy esta sem sombra e parece estar flutuando" e, entre três cenários, "Quero o 1, Palco").

O cenário é uma imagem feita no Blender (out/stage-lab/), presa à figura da Mandy, com a sombra dela no chão, uma por pose. Saem as quatro coisas que a tiravam do chão: a sombra oval entre os pés,
a respiração que levantava o corpo inteiro, o pulinho de 9 px a cada troca de pose e o fundo que ia para o lado contrário do dela com o mouse. Sai também o contorno cinza, e a luz passa a vir de cima.

- Só no computador. No celular a Mandy não está na página, e o fundo desenhado de antes (bgstage.py) continua; é ele também que volta com a chave desligada.
- Dados: data/stage3d.json e assets/stage/ (feitos por out/stage-lab/pack.py). Código: stage3d.js e stage3d.css. Chave `palco_3d` (precisa da `fundo_palco`). Testes na página: nxS3.dbg().
"""
import json
import os

from token_logo import js_source, css_source

MARK = '/*nx-s3*/'
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'stage3d.json')


def apply(html: str) -> str:
    if MARK in html:
        return html
    cfg = json.load(open(DATA, encoding='utf-8'))
    root = os.path.join(os.path.dirname(DATA), '..')
    for o in [cfg['w'], cfg['d'], *cfg['p'].values()]:
        for f in (o['av'], o['webp']):
            if not os.path.exists(root + f):
                raise SystemExit(f'stage3d: falta {f} (rodar out/stage-lab/pack.py)')

    def once(old, new):
        nonlocal html
        n = html.count(old)
        if n != 1:
            raise SystemExit(f'stage3d: ponto de inserção inválido ({n}x): {old[:90]}')
        html = html.replace(old, new)

    once('</head>', '<style id="nxs3-css">' + MARK + css_source('stage3d.css') + '</style></head>')
    # o script do fundo desenhado passa a vez; o nosso vem antes dele
    once('<script>/*nx-bgstage*/', '<script id="nxs3-js">\n' + js_source('stage3d.js').replace('__CFG__', json.dumps(cfg, separators=(',', ':'))) + '\n</script><script>/*nx-bgstage*/')
    once('function render(){const W=innerWidth,H=innerHeight,M=60,', 'function render(){if(self.nxS3&&nxS3.fit()){L1.innerHTML=LS.innerHTML="";return}const W=innerWidth,H=innerHeight,M=60,')
    # o painel dela mudou de altura, a janela mudou
    once('t.style.setProperty("--ms",o.toFixed(3)),t.style.setProperty("--mt",-i+"px")}', 't.style.setProperty("--ms",o.toFixed(3)),t.style.setProperty("--mt",-i+"px"),self.nxS3&&nxS3.fit()}')
    # o mouse: a figura e o palco juntos
    once('Et.style.transform=`translate3d(${(10*gt).toFixed(2)}px,${(4*wt).toFixed(2)}px,0)`', 'Et.style.transform=`translate3d(${(10*gt).toFixed(2)}px,${(4*wt).toFixed(2)}px,0)`,self.nxS3P&&nxS3P(10*gt,4*wt)')
    if '/*nx-mv*/' in html:                                                # os vídeos dela: a mesma luz, sem o contorno, e o palco avisado da pose
        once('uniform vec4 rc;uniform vec4 rw;', 'uniform vec4 rc;uniform vec4 rw;uniform float fs;')
        once('s=clamp(s+rc.rgb*kc*.45+rw.rgb*kw*.4,0.,1.);', 's*=1.-.4*fs*clamp((u.y-.32)/.68,0.,1.);s=clamp(s+(rc.rgb*kc*.45+rw.rgb*kw*.4)*(1.-.85*fs),0.,1.);')
        once('rc:U("rc"),rw:U("rw")}}', 'rc:U("rc"),rw:U("rw"),fs:U("fs")}}')
        once('if(!g)return cv.remove(),dead=!0,!1;', 'if(!g)return cv.remove(),dead=!0,!1;g.gl.uniform1f(g.fs,kind==="full"?1:0);')
        once('LOOK={base:[.86,1.1,.9,', 'LOOK={base:[.98,1.06,.96,')
        once('l.cv.classList.add("on");mark.classList.add("mv-on");', 'l.cv.classList.add("on");mark.classList.add("mv-on");kind==="full"&&self.nxS3&&nxS3.vid(l.nm,du);')
        once('P.hide=function(){P.cur=null;P.tok++;mark.classList.remove("mv-on");', 'P.hide=function(){P.cur=null;P.tok++;mark.classList.remove("mv-on");kind==="full"&&self.nxS3&&nxS3.vid("",.3);')
    return html

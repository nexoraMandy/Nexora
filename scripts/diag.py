"""Diagnóstico do aparelho (26/12/2026). Só aparece com ?diag no endereço.

O dono, depois do mapa de bolhas no canvas: "Ainda trava". O ambiente de testes não tem placa de vídeo nem iPhone, então
o que trava no aparelho dele não dá para ver daqui. Com ?diag no endereço, um painel pequeno no alto da página mede, no
aparelho de quem abre: os quadros por segundo da tela e os desenhos por segundo do mapa em cada situação (abrindo o site,
parado, rolando a página, mouse no mapa, arrastando, pinça, trocando de vista), cada travada com o que veio antes e a função
que demorou, o custo de desenhar o mapa,
a placa de vídeo, o modo de efeitos e os erros da página. COPIAR RELATÓRIO monta um texto para colar no chat. Nada é enviado
para lugar nenhum e, sem o ?diag, nada disto roda (só ~6 KB comprimidos de código parado).

Chave `diagnostico` em features.py.
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
MARK = '/*nx-dgw*/'
# funções do site cujo tempo o relatório mostra (só as que existem na página, uma vez, e não são async). Nenhuma função
# pequena chamada milhares de vezes por segundo (nxV3Quote: 2.900 chamadas por segundo com os dados ao vivo): medir custa mais
# que a função.
NAMES = ['R', 'P', 'G', 'T', 'nxRelax', 'nxRelax0', 'nxCtl', 'nxIV', 'nxSetVB', 'nxLbPlace', 'nxResearchSections', 'nxResearchSidebar', 'nxV3Sections',
         'nxV3OnMarket', 'nxV3ApplyTop', 'nxV3ApplyWallets', 'nxV3MapDraw', 'nxV3RenderFeed', 'nxV3RadarList', 'nxV3Inject',
         'nxCvDraw', 'nxCvLayout', 'nxCvFit', 'nxCvInit', 'nxCvStrip', 'nxCvNavSize', 'nxV3P2Draw', 'nxV3RejMap', 'nxV3AccSync', 'nxV3Swap',
         'nxTMdraw', 'nxTMstep']


def apply(html: str) -> str:
    if MARK in html:
        return html
    js = open(os.path.join(HERE, 'diag.js'), encoding='utf-8').read()
    if '</script' in js.lower():
        raise SystemExit('diag: o JS não pode conter </script>')
    if html.count('</head>') != 1:
        raise SystemExit('diag: </head> não encontrado ou repetido')
    html = html.replace('</head>', '<script id="nx-dg">\n' + js + '</script></head>', 1)

    # dentro do bloco principal do site: as funções pesadas medem o próprio tempo (só com o diagnóstico ligado)
    anchor = 'function R(){const e=ut.view,t=ut.id,n=500,a=280;'
    if html.count(anchor) != 1:
        raise SystemExit('diag: ponto de inserção inválido')
    i = html.index(anchor)
    start = html.rfind('<script>{', 0, i)
    if start < 0:
        raise SystemExit('diag: começo do bloco principal não encontrado')
    names = [n for n in NAMES if len(re.findall(r'(?<![\w$.])function ' + re.escape(n) + r'\(', html)) == 1
             and not re.search(r'async function ' + re.escape(n) + r'\(', html)]
    # (cada nome no seu try: uma função que não esteja neste escopo não derruba as outras; nomes locais com $ para não
    # baterem com as funções de uma letra do site)
    wrap = (MARK + 'function nxDgWrap(){const $d=self.NXDG;if(!$d)return;const $t=$d.fn,$w=(n,f)=>function(){const t0=performance.now();'
            'try{return f.apply(this,arguments)}finally{const d=performance.now()-t0,o=$t[n]||($t[n]=[0,0,0]);o[0]++;o[1]+=d;d>o[2]&&(o[2]=d);'
            'd>24&&$d.slow&&$d.slow(n,d)}};' + ''.join(f'try{{{n}=$w("{n}",{n})}}catch(e){{}}' for n in names) + '}\n'
            'self.nxDgView=()=>ut.view+":"+(ut.id||"");\n')
    html = html[:i] + wrap + html[i:]
    j = start + len('<script>{')
    return html[:j] + 'nxDgWrap();' + html[j:]

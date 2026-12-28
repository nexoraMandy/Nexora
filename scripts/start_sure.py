"""O começo não se perde (28/12/2026, o dono, no Safari do telefone: "a página não aparece, não aparece o som. Tem que reiniciar o site inteiro").

O START aparece antes de o código do site chegar. O toque dado nessa hora se perdia, a página que abre sozinha em 7 s desistia se o código demorasse mais que isso, e um código que
não chegava deixava a tela preta com um START que não fazia nada. Explicação e código em start_sure.js; no deploy, o slim.mjs avisa quando o arquivo grande falha (onerror).
Chave 'inicio_firme' em features.py (precisa da intro_beta).
"""
from pathlib import Path

from intro_beta import AUTO

CSS = '#nxstw{position:fixed;left:16px;right:16px;bottom:calc(18px + env(safe-area-inset-bottom));z-index:99999;text-align:center;font:400 12px/1.4 monospace;color:#8d99c4;pointer-events:none}html.nxst-w #cti .nxck{letter-spacing:.34em;padding-left:.34em;animation-duration:1.2s}'


def _one(s, a, b, who):
    if s.count(a) != 1:
        raise SystemExit(f'start_sure: trecho não encontrado/ambíguo ({who})')
    return s.replace(a, b)


def apply(s):
    here = Path(__file__).parent
    js = (here / 'start_sure.js').read_text(encoding='utf-8')
    guard = (here / 'sound_guard.js').read_text(encoding='utf-8')  # o som nunca congela a página
    box = (here / 'blackbox.js').read_text(encoding='utf-8')  # ?diag=2: diz onde a página travou
    s = _one(s, '<meta charset="utf-8">', f'<meta charset="utf-8"><script id="nx-box">\n{box}</script><script id="nx-sg">\n{guard}</script><script id="nx-start">\n{js}</script><style>{CSS}</style>', 'começo da página')
    s = _one(s, 'X("#cti").addEventListener("click",Y)', 'self.nxMain=1,self.nxOpen=K,X("#cti").addEventListener("click",Y)', 'START')
    s = _one(s, AUTO + '', '', 'abrir sozinho')
    # o som aberto dentro do toque é o que o site usa
    a = '  try { c = new AC({latencyHint: "playback"}); } catch (e) { c = new AC(); }\n'
    if a in s:
        s = _one(s, a, '  try { c = self.NXST && NXST.take() || new AC({latencyHint: "playback"}); } catch (e) { c = new AC(); }\n', 'som')
    return _one(s, '</body>', '<script>NXST.ready()</script></body>', 'fim da página')

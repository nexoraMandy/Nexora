"""O gráfico de preço na ficha do token (26/12/2026, ideia 5 escolhida pelo dono): MAPA | PREÇO em cima do desenho, com o que as carteiras do mapa
compraram e venderam nele. 27/12/2026: 1 DIA | 1 SEMANA | 1 MÊS | TUDO (chave `grafico_periodos`). Os candles vêm da GeckoTerminal pelo `api/chart.js`. Chave `grafico_preco` (precisa da `carteiras_v3`)."""
from token_logo import js_source, css_source

MARK = '/*nx-px*/'


def apply(html: str, periods: bool = True) -> str:
    if MARK in html:
        return html

    def once(old, new, count=1):
        nonlocal html
        n = html.count(old)
        if n != count:
            raise SystemExit(f'price_chart: ponto de inserção inválido ({n}x): {old[:90]}')
        html = html.replace(old, new)

    once('</head>', '<style id="nxpx-css">' + css_source('price_chart.css') + '</style></head>')
    at = 'function R(){const e=ut.view,t=ut.id,n=500,a=280;'
    js = js_source('price_chart.js')
    if not periods:                                   # chave `grafico_periodos` desligada: a vida inteira, sem os botões
        assert js.count('const NXPXR = 1,') == 1
        js = js.replace('const NXPXR = 1,', 'const NXPXR = 0,')
    once(at, js + '\n' + at)
    # o cabeçalho do mapa é escrito a cada troca de vista: a chave MAPA | PREÇO acompanha
    once('function W(){const e=ut.view,t=X("#crumb")', 'function W(){nxPxSync();const e=ut.view,t=X("#crumb")')
    if 'function nxCvOff() { return !Je' in html:      # com o preço por cima, o mapa não é desenhado
        once('function nxCvOff() { return !Je', 'function nxCvOff() { return nxPxOn() || !Je')
    once('nxV3RenderFeed();\n  if (ut.view === "tokens" &&', 'nxV3RenderFeed();\n  nxPxOn() && (nxPxLoad(), nxPxLater());\n  if (ut.view === "tokens" &&')
    # a língua chega depois da primeira montagem: as palavras da chave MAPA | PREÇO são escritas de novo
    once('side.innerHTML = q(); nxResearchSections(); } catch {}\n})', 'side.innerHTML = q(); nxResearchSections(); nxPxSync(); } catch {}\n})')
    return html

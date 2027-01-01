"""A tese do token aberto (26/12/2026, pedido do dono): TESE, DEV, CALLS e RED FLAG ao lado de MAPA e PREÇO. Desde 29/12/2026 as três primeiras existem em todo token
(o que não foi escrito à mão sai do robô: token_story.js, radar/stories.py) e RED FLAG só no que tem uma.

Os textos ficam em data/nexora_theses.json ([inglês, português] em cada campo), escritos por nós a partir do site e dos posts de cada projeto. O build confere
o arquivo, grava assets/th.<hash>.json (baixado só quando alguém abre uma dessas abas) e põe na página apenas quais abas cada token tem.
Chave `tese_token` (precisa da `grafico_preco`). Token novo: um item no arquivo + build. Regras: ver "A TESE DO TOKEN" no CLAUDE.md.
"""
import glob
import hashlib
import json
import os
import re

from token_logo import js_source, css_source

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'data', 'nexora_theses.json')
MARK = '/*nx-th*/'
# nada disto entra num texto: nem recomendação, nem promessa, nem o método da nota (Fase V)
BAD = re.compile(r'\b(buy now|to the moon|guaranteed|will go up|safe investment|compre agora|garantid[oa]|vai subir|investimento seguro|peso da nota|score weight)\b', re.I)


def check(d):
    def two(a, k, x, n=230):
        if not (isinstance(x, list) and len(x) == 2 and all(isinstance(s, str) and 1 < len(s) <= n for s in x)):
            raise SystemExit(f'token_thesis: {a} {k}: falta uma das línguas ou o texto passou de {n} letras')
        if any(BAD.search(s) for s in x):
            raise SystemExit(f'token_thesis: {a} {k}: palavra que não pode: {x}')

    def link(a, u):
        if not re.fullmatch(r'https://[^\s"<>]+', u or ''):
            raise SystemExit(f'token_thesis: {a}: link inválido {u!r}')
    for a, t in d['tokens'].items():
        if not re.fullmatch(r'0x[0-9a-f]{40}|[1-9A-HJ-NP-Za-km-z]{32,44}', a):
            raise SystemExit(f'token_thesis: endereço inválido {a}')
        link(a, t['site'])
        for k in ('kind', 'stage', 'line', 'is', 'why', 'must'):
            two(t['sym'], k, t[k])
        if not t['pro']:
            raise SystemExit(f'token_thesis: {t["sym"]}: sem nada em "o que já tem"')
        for p in t['pro']:
            two(t['sym'], 'pro', p)
        for c in t.get('con', []):
            two(t['sym'], 'con', c['t']); two(t['sym'], 'con', c['d'])
            assert c['src'] in ('site', 'dev', 'us') and c.get('al', 1) == 1 and re.fullmatch(r'[A-Z_]*', c.get('of', '')), t['sym']      # us = read by us on the blockchain or in the open data of the project
        for c in t.get('calls', []):
            two(t['sym'], 'call', c['say']); link(a, c['url'])
            # the wallet only enters when the person signed the text with it (Hookit); then the card says what it did afterwards
            if c.get('w') and not (re.fullmatch(r'0x[0-9a-f]{40}', c['w']) and (c.get('sold') or c.get('on'))):
                raise SystemExit(f'token_thesis: {t["sym"]}: call com carteira sem dizer se vendeu')
        if t.get('dev'):
            v = t['dev']
            two(t['sym'], 'dev', v['bio']); two(t['sym'], 'dev', v['role']); link(a, v['src'])
            [link(a, x[1]) for x in v['links']]; [link(a, p[2]) for p in v.get('posts', [])]
            [two(t['sym'], 'dev', w[1]) for w in v['work']]


def apply(html):
    if MARK in html:
        return html
    d = json.load(open(DATA, encoding='utf-8'))
    check(d)
    raw = json.dumps(d, ensure_ascii=False, separators=(',', ':')).encode()
    name = f'assets/th.{hashlib.sha256(raw).hexdigest()[:8]}.json'
    for old in glob.glob(os.path.join(ROOT, 'assets', 'th.*.json')):
        if not old.endswith(name[7:]):
            os.remove(old)
    open(os.path.join(ROOT, name), 'wb').write(raw)
    has = {a: 't' + ('d' if t.get('dev') else '') + ('c' if t.get('calls') else '') + ('r' if t.get('con') else '') for a, t in d['tokens'].items()}

    def once(old, new):
        nonlocal html
        if html.count(old) != 1:
            raise SystemExit(f'token_thesis: ponto de inserção inválido ({html.count(old)}x): {old[:90]}')
        html = html.replace(old, new)

    once('</head>', '<style id="nxth-css">' + css_source('token_thesis.css') + '</style></head>')
    at = 'function R(){const e=ut.view,t=ut.id,n=500,a=280;'
    once(at, js_source('token_story.js') + '\n' + js_source('token_thesis.js') + '\nconst NXTHS = ' + json.dumps({'f': '/' + name, 'has': has, 'al': {a: c for a, t in d['tokens'].items() if (c := [x for x in t.get('con') or [] if x.get('al')])}}, ensure_ascii=False, separators=(',', ':')) + ';\n' + at)
    once('b && nxPxShow(b.dataset.px === "1"); });', 'b && nxThShow(b.dataset.px); });')
    once('if (!tok) return;\nconst h = `<button type="button" data-px="0"', 'if (!tok) return nxThHide(f);\nconst h = `<button type="button" data-px="0"')
    once('L.seg.innerHTML !== h && (L.seg.innerHTML = h);\n', 'nxThSync(f, h);\n')
    once('return nxPxOn() || !Je', 'return nxPxOn() || nxThOn() || !Je') if 'return nxPxOn() || !Je' in html else None
    # no celular, com mais de uma aba nova, a chave ocupa a linha inteira: o valor desce e o desenho começa mais embaixo
    once('Y0 = (slim ? 150 : 146) + (', 'Y0 = (slim ? 150 : 146) + (innerWidth <= 860 && nxThHas(t).length > 1 ? 28 : 0) + (')
    once('nxPxOn() && (nxPxLoad(), nxPxLater());\n', 'nxPxOn() && (nxPxLoad(), nxPxLater());\nnxThOn() ? nxThDraw() : ut.view === "token" && nxPxSync();\n')
    return html

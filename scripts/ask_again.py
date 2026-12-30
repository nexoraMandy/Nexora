"""O que o servidor recusa é pedido de novo (30/12/2026, o dono: "quando eu vou abrir a main de files, não aparece animação").

A proteção contra robôs da Vercel recusa, por sorteio, cerca de 1 em cada 7 arquivos de uma visita normal (403). Cada arquivo era pedido uma vez só: a fonte do título recusada = sem a entrada rápida;
o filme = sem filme; o primeiro clipe da Mandy = ela parada a visita inteira. Explicação e código em ask_again.js.
Chave 'pede_de_novo' em features.py. Fica antes de todos os outros códigos da página (depois só da caixa-preta).
"""
from pathlib import Path


def apply(s):
    js = (Path(__file__).parent / 'ask_again.js').read_text(encoding='utf-8')
    a = '<script id="nx-start">' if '<script id="nx-start">' in s else '<meta charset="utf-8">'
    if s.count(a) != 1:
        raise SystemExit(f'ask_again: trecho não encontrado/ambíguo ({a})')
    tag = f'<script id="nx-ag">\n{js}</script>'
    return s.replace(a, tag + a if a.startswith('<script') else a + tag)

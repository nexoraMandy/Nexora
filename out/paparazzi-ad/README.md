# O anúncio no Paparazzi (01/01/2027)

Pedido do dono: a pasta com tudo o que o formulário de anúncio do paparazzi.fun pede, tudo em inglês.

- `NEXORA-Square-1x1.jpg` (1200×1200, lateral e outdoors da cidade), `NEXORA-Banner-14x1.jpg` (2800×200, topo) e `FORM.txt` (os textos). `How-It-Looks.png` é só uma prévia montada por cima de um print do site.
- **Regras do site:** até 1 MB por imagem; o selo SPONSORED cobre o canto de cima à direita; no banner, o que importa fica no centro.
- **Regras nossas:** a frase da imagem é uma pergunta e a do formulário completa ela; nada de "free scan" (a fila do scan é PREMIUM) nem promessa de ganho.
- **Refazer:** `python3 prep.py && NODE_PATH=$(npm root -g) node render.js && python3 finish.py` (~10 s).

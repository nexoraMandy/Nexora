# O cenário e o filtro da série da Mandy (29/12/2026)

Pedido do dono, depois do vídeo "The Story of Every Token": "algo como uma influencer, mas preciso de filtros para disfarçar o 3d cru (como o files) mas mantendo as cores vivas e bonitas, me dê ideias para um cenário de fundo padrão, quero criar uma identidade para gerar mais vídeos assim, vídeos da Mandy mostrando bons projetos e boas wallets".

**Estado: ideias, esperando ele escolher.** Em `pronto/`: `1-cenarios.jpg`, `2-filtros.jpg`, `3-cor-por-rede.jpg`, `4-episodio.jpg` e `NEXORA-Cenarios-Teste.mp4` (6 s em movimento, com a voz dela).

- **Cenários** (`sets.py`, Blender com luz de verdade): 1 O QUARTO, 2 A VITRINE, 3 O TERRAÇO, 4 O ESTÚDIO DE COR (a cor é a da rede).
- **Filtros** (`look.py`): A FILME VIVO, B CELULAR, C PÔSTER. O neon foi feito e descartado: apagava o letreiro.
- **Por que ela parecia 3D cru:** luz chapada e igual dos dois lados, borda recortada e pele lisa. O filtro põe a luz do cenário nela (rosto, cabelo, pano), deixa o fundo vazar na borda, faz a faixa prateada refletir as cores do lugar, devolve o grão da pele e só então passa pelo filme (brilho, halo, curva por cor, grão).
- **Recomendação dada a ele:** cenário 1 com o filtro A, e o C só nas capas. A estante do quarto ganha uma bolha a cada episódio de projeto.
- Os tokens nos cenários são só enfeite do teste, não uma lista de aprovados.

## Refazer
```
uv venv -p 3.13 V && uv pip install -p V/bin/python bpy pillow opencv-python-headless OpenEXR scipy
for k in room shelf roof; do V/bin/python sets.py $k WORK/full/$k.exr .75 64; done            # ~10 min cada, com 1 núcleo (TH=)
for k in ink base robinhood; do V/bin/python sets.py color WORK/full/$k.exr .75 64 $k; done
V/bin/python bubble.py ROUTER.webp WORK/bub.png        # uma bolha para a mão dela
V/bin/python sheets.py WORK                             # WORK/her = os recortes de out/mandy-presents/film.py; WORK/bc400.ttf e bc600.ttf = as fontes de lá
V/bin/python motion.py WORK i n                         # o teste em movimento, em n partes
```
O cenário é renderizado uma vez e serve para todos os vídeos: num episódio novo só ela muda (~1,3 s por quadro com o filtro).

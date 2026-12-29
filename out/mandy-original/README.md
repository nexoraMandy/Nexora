# A MANDY ORIGINAL, viva: 5 segundos sem filtro e sem a roupa de detetive (29/12/2026)

O dono: "Como fica uma animação da Mandy em 5 segundos sem filtro e sem a roupa de detetive? A Mandy original".

`NEXORA-Mandy-Original.mp4`: 5 s, 1080×1350, 60 quadros por segundo, sem som. Ela olha para o lado, percebe você, vira, sorri de canto, pisca um olho com a leve abaixada de cabeça (o trejeito dela) e abre o sorriso. Moletom azul, faixa prateada, mãos no bolso, luz clara de estúdio. **Fora do site.**

## O que ela é
Não é o modelo 3D do MANDY FILES: é a **foto oficial** dela (`b07` do terminal, `assets/mt`), animada com o mesmo rosto que atua nos filmes (`out/mandy-3d`, branch `claude/magical-sagan-w0eefp`). O preto e dourado, o batom vermelho, a frieza do repouso e o sobretudo são camadas postas depois; aqui nenhuma entra.

| Passo | O que faz | Arquivo |
|---|---|---|
| 1 | A foto quatro vezes maior, sem batom e sem tirar cor; os olhos no lugar que o motor espera | `prep.py`, `marks.py` |
| 2 | A atuação, quadro a quadro (cabeça, olhos, pálpebras, sorriso, piscada) | `act.py` |
| 3 | O rosto de cada quadro, com os lábios e as sobrancelhas dela | `nface.py` |
| 4 | O corpo: respiração, ombros que viram depois da cabeça, pontas do cabelo e cordões que chegam atrasados, a luz que corre na faixa prateada, a trama do moletom, os fios do cabelo, o fundo e a câmera que chega perto | `film.py` |

## Refazer
1. O kit: `git archive origin/claude/magical-sagan-w0eefp out/mandy-3d | tar -x -C KIT`; `PART=face bash KIT/out/mandy-3d/setup.sh PASTA` (~3 GB) e `pip install openvino --no-deps --target PASTA/ov`.
2. `source PASTA/env.sh; export NXV_WORK=TRABALHO SITE=<este repositório> KIT3=KIT/out/mandy-3d`. O `marks.py` grava os olhos desta foto no `marks.json` **do kit**: usar uma cópia só para isto.
3. `prep.py up 0..3 4` (quatro partes, 75 s), `prep.py join`, `prep.py src`, `marks.py`.
4. `TH=1 python3 nface.py gen 0..3 4` (~8 min; cada parte usa 3 GB: com as quatro rodando, mais nada junto, senão falta memória; se uma cair, rodar de novo continua de onde parou). Prova: `gen 0 1 15` faz um quadro em cada quinze; `nface.py lab SAIDA.jpg 'dict(smile=1.)' …` mostra expressões soltas.
5. `film.py still SAIDA.jpg 0 1.3 3.0` (olhar), `film.py part 0..3 4` (as quatro juntas, ~3 min) e `film.py join SAIDA.mp4 4`.

## O que ensinou
- Fio de cabelo desenhado seguindo a direção lida na foto ampliada vira veio de madeira: a direção é a da queda do cabelo, e o movimento dentro do cabelo é lido bem liso.
- O capuz do rosto animado anda uns pontos em relação ao da foto, e a borda saía dupla: a parte de fora do capuz é sempre a da foto (`FIX`).
- O contorno claro em volta do cabelo é o fundo da foto dentro dele: a cor da borda vem de dentro.

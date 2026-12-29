# MY ROOM: o cenário padrão da série da Mandy e o estúdio que muda de cor (29/12/2026)

O dono, depois de ver os quatro cenários e os três filtros (`../mandy-set`): "a identidade do site é aquele minimalismo branco e azul, faça o quarto com isso… mantenha o estúdio pois ficou legal ele mudando de cor, mas deixe mais com a cara dos motion apple… o melhor filtro foi o primeiro… um cenário padrão e clean como um story com a id do site, e o estúdio uma ideia de cores mudando para coisas que precisarem, como red flag, cores de redes, ou menções a Mandy Files, faz um vídeo de 20 segundos apresentando isso".

`pronto/NEXORA-My-Room.mp4`: 20 s, 1080×1920 (em pé, como um story), 60 quadros por segundo, inglês, com a voz dela e legendas. **Fora do site.** O arquivo daqui é a cópia leve; o inteiro foi mandado no chat e se refaz com `join.sh`.

**2ª versão (29/12, à tarde).** O dono, da primeira: "a lista no meio… tava com a iluminação bugada… Na segunda parte ficou estranho, ela ficou apontando e o rosto dela ficou mexendo com o corpo parado… nesse modo a Mandy sempre tenha que ficar mais pra frente… um close bem fechado". A listra do moletom foi tecida de novo como um cetim liso (`SATIN`), a luz vai soltando o corpo de cima para baixo, todas as cenas são de perto (`CAM`), o corpo acompanha a cabeça (`LEAN`) e a mão aberta saiu do quadro: a bolha e o cartão flutuam ao lado do rosto.

## ESCOLHIDO PELO DONO: vale para todo vídeo da série
- **Sempre em close:** rosto grande, pouco corpo, nada de braço apontando.
- **Cenário padrão = O QUARTO**, branco e azul: parede branca, o letreiro NEXORA em azul, prateleira com luz azul, janela no fim da tarde, o mapa na tela. Na estante só há bolhas de vidro: **token nenhum fica de enfeite** (dois que estavam lá caíram para os rejeitados no mesmo dia). O token só entra no episódio dele.
- **O ESTÚDIO** entra quando algo pede uma cor: roxo = Ink, azul = Base, verde = Robinhood, vermelho = red flag, dourado com luz de persiana = MANDY FILES. As luzes do quarto apagam, o anel se desenha, a cor se espalha pela parede e o nome sobe atrás dela.
- **Filtro = FILME VIVO** (o A). A luz da cena cai nela, o fundo vaza na borda, grão de filme, brilho; pele e azul do moletom continuam vivos.

| Segundo | O que acontece | Foto dela |
|---|---|---|
| 0 | Só o letreiro aceso; as luzes do quarto acendem. "Welcome to my room." | `b07` |
| 2 | "Projects." uma bolha ao lado do rosto; "Wallets." a bolha vira um cartão. "Everything I find, I show you here." | `b12` |
| 6,5 | "And when something matters..." As luzes apagam; o anel se desenha. "the lights change." | `b07` |
| 9,5 | "Purple for Ink. Blue for Base. Green for Robinhood." uma cor por segundo, com tokens de cada rede em bolhas | `b07` |
| 12,5 | "Red flag: the dev sold." | `b05` |
| 14,5 | MANDY FILES: braços cruzados, luz de persiana. "Follow the money." | `b04` |
| 17 | De volta ao quarto. "Come back anytime. I'll leave the light on." A piscada, as luzes apagam e o letreiro fica aceso | `b07` |

Bordões: "Red flag: the dev sold." e "Follow the money." As outras falas foram gravadas para este vídeo (`say.py`, 78 créditos).

**Verdade na tela:** os nove tokens das bolhas estavam aprovados na lista ao vivo em 29/12, 15:50 UTC; são exemplo de cada rede, não recomendação. A carteira do cartão está ativa no mapa da NEXORA (nenhum número dela aparece, e nada convida a copiar). Refazendo o vídeo noutro dia, conferir as listas de novo.

## Um episódio novo
O cenário já está pronto (`modelo/*.blend`, para abrir no Blender; `room.py`): só ela e o que está na mão mudam. Texto novo → `say.py`; atuação → `act.py`; o que aparece → `stage.py` (`front`, `scene`).

## Refazer
1. Ela: como em `../mandy-presents/README.md`, com `ACT=out/mandy-room` em todos os passos (as fotos são `b07`, `b12`, `b05` e `b04`; `b04` = `PIC=b04 X0=330 X1=950`). `lips.py` confere a boca.
2. O cenário, uma lâmpada por imagem (a luz soma): `V/bin/python room.py NOME WORK/full/NOME.exr .6 64` para `room-day room-dayb room-sign room-neon room-neonb st-key st-ring` (~5 a 8 min cada com um núcleo; `V` = o ambiente do `../mandy-set/README.md`).
3. As bolhas e o cartão: `bubbles.py WORK/img WORK/fonts ROUTER ARC MNTA EQUI KELD HYDRA PRISM STAX OMEGA glassb card` (fontes em ttf: `bc400`, `bc600`, `bc700`, `lime`).
4. `words.py` (legendas), `stage.py WORK still FOLHA.jpg 0 2.7 9.7`, `stage.py WORK part 0..3 4`.
5. `mix.py PASTA BANDA.mp3 .34` (a estação DEEP HOUSE do rádio do site a 120 batidas; no MANDY FILES entra a banda de lá), `join.sh WORK mix.wav VIDEO.mp4`.

120 batidas por minuto: uma batida = 0,5 s = 30 quadros, e toda lâmpada, cor e corte cai numa.

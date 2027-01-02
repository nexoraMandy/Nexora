# YOU DIDN'T SEE THAT: o teaser de mistério da Solana (02/01/2027)

O dono: "Faz um teaser de mistério da Mandy mexendo no computador e a câmera mostra de leve $SOLANA com o token da Solana e etc". E, no meio: "A detetive não a outra" → perguntado qual, ele respondeu **"A de moletom azul"**: é a Mandy original, no quarto da série dela (letreiro NEXORA aceso, luzes apagadas), nunca a detetive.

`NEXORA-You-Didnt-See-That.mp4`: 20,5 s, em pé (1008×1792, 30 quadros por segundo, o formato que o X aceita), inglês, com a voz dela e legenda. O arquivo daqui é a cópia leve; o inteiro foi mandado no chat. **Fora do site.**

| Segundo | O que se vê | O que se ouve |
|---|---|---|
| 0 | O notebook dela no escuro; as mãos digitam `$` e `S` | duas teclas |
| 2,5 | Ela, de perto, com o rosto aceso só pela tela | "Let's find something interesting." |
| 5,5 | A câmera sai de trás do ombro dela: ROBINHOOD, BASE, INK e, na quarta linha, `$SOLANA`; a logo aparece ao lado | "Here's what I found." |
| 8,5 | Só os olhos: as três barras da Solana acendem nas duas íris | um vidro tocado, a harpa |
| 10,25 | A moeda da Solana gira na mesa, cada vez mais devagar | a borda que passa |
| 12,75 | A mão dela tapa a moeda; a luz verde e roxa escapa pelos dedos | tudo para |
| 13,25 | Ela percebe que estamos olhando | "You didn't see that." e a piscada |
| 16,5 | Ela fecha o notebook; a luz que sobra na fresta é verde e roxa e encolhe até virar um cursor | o único acorde maior |
| 18,75 | `NEXORA▮` | uma nota por letra |

## O que o vídeo promete, e o que não
- É só um mistério: **nenhuma data, nenhum "soon", nada de compra.** O site ainda não lê a Solana (no `CLAUDE.md`, "Solana fica para depois"). Postar é avisar que ela vem: só postar se ele quiser assumir isso.
- O ticker de verdade da Solana é `$SOL`; na tela está `$SOLANA` porque foi o que ele pediu. Na legenda do post vale `$SOL` e `@solana`.
- A logo é a oficial (os traços estão em `sign.js`), usada como se usa a de qualquer rede; nada no vídeo diz que há parceria.

Bordões: "Here's what I found." e "Let's find something interesting.". Fala nova: só "You didn't see that." (`say.py`, quatro tentativas, ficou a mais lenta).

## Como é feito
- **Ela** é o motor da série da Mandy original (branch `claude/brave-wozniak-lb3za0`: `out/mandy-series`, `out/mandy-presents`, `out/mandy-room`, `out/mandy-set`), com a foto `b07`. `act.py` = a atuação e a câmera; `scene.py` = a luz da tela no rosto, a logo nas íris (`eyes`, `mirror`), a legenda e o nome no fim.
- **A mesa** é 3D (o motor de `../mandy-3d`, servido em pé pelo `rec.js`): `laptop.js` = o notebook com as 78 teclas, a tela, as mãos sem luva com as unhas azuis e a manga do moletom; `sign.js` = a logo e a moeda; `film.js` = as cenas. Serve para outros vídeos dela no computador.
- **O quarto ao fundo** da mesa é a mesma imagem do quarto da série, fora de foco (`night.jpg`).

## Refazer
1. A pasta de trabalho: `bash ../mandy-kit/setup.sh` (modelos do rosto e instrumentos). A série: `git archive origin/claude/brave-wozniak-lb3za0 out/mandy-series out/mandy-presents out/mandy-room out/mandy-set out/mandy-3d | tar x -C PASTA`. `SERIES` = `PASTA/out/mandy-series`, `KIT3` = `PASTA/out/mandy-3d`, `ACT` = esta pasta, `NXV_VO` = uma pasta com `find.mp3` e `found.mp3` (`assets/vo/en/9b9db65d.bt1.mp3` e `9af218b9.bt1.mp3`) e `see.mp3` (`vo/see4.mp3`). Em `mandy-presents/phones.json` faltavam LET'S, INTERESTING e HERE'S.
2. Ela: `prep.py`, `marks.py`, `move.py` (`find` e `see` com `happy:.5,neutral:.5`, e `silence 16 neutral 4`), `faces.py gen i 3 2`, `mend.py`, `film.py part` e `film.py track`, todos com `PIC=b07 EVEN=1`.
3. O quarto: `room.py` para `room-day`, `room-sign` e `room-neon`; `night.py WORK NXV_WORK/night.jpg` junta os três com a luz do dia quase apagada.
4. A mesa: `NXV_WORK=… node rec.js preview 1.2,7.4` para olhar, `node rec.js part 0..3 4` para gravar (~10 min).
5. `python3 scene.py eyes WORK`, `common.py ESTA_PASTA WORK part i n`.
6. `python3 music.py`, `python3 mix.py WORK`, `bash SERIES/join30.sh WORK NOME.mp4`, `python3 ../../scripts/pack_video.py NOME.mp4`.

120 batidas por minuto: todo corte, tecla e pancada cai numa batida, na metade ou num quarto dela. Como são 30 quadros por segundo, um quarto de batida não dá um número inteiro de quadros: esses cortes andam um sessenta avos (`766/60`, `796/60`).

# THE STORY OF EVERY TOKEN: a Mandy original apresenta o site (29/12/2026)

O dono, depois de ver `out/mandy-original`: "Experimente fazer um vídeo com esse modelo 3d apresentando algo do site".

`NEXORA-The-Story-of-Every-Token.mp4`: 27,5 s, 1080×1350, 60 quadros por segundo, inglês, com a voz dela e legendas. Ela mostra a novidade mais recente do site, as abas THESIS, DEV, CALLS e RED FLAG de cada token, com um token de exemplo ($ROUTER). **Fora do site.**

| Segundo | O que acontece | Foto dela |
|---|---|---|
| 0 | "Every token on the map has a story." As bolhas do mapa em volta dela | `b07`, mãos no bolso |
| 2,2 | "Tap one, and I'll tell it to you." O mapa de verdade na palma da mão; o toque no $ROUTER tira a bolha de dentro dele | `b12`, mão aberta |
| 4,5 | "Here's what I found." A bolha vira o cartão da tese: o que é, a aposta, o que falta | `b12` |
| 9,9 | "Let me check this dev's wallet." O que a carteira fez, linha por linha, no tempo da fala | `b12` |
| 15,8 | "Who's shilling it... and who already sold." O carimbo SOLD AFTERWARDS cai no "sold" | `b12` |
| 18,7 | "And if there's a red flag, it's right here." Dedo levantado, o estúdio fica vermelho | `b05` |
| 21,5 | "Every token. Always up to date." A piscada com a leve abaixada de cabeça, as etiquetas com há quanto tempo cada coisa foi lida (as mesmas palavras dos cartões) e o fecho | `b07` |

Bordões: "Here's what I found." e "Let me check this dev's wallet." (gravações do site). As outras falas foram gravadas para este vídeo (`say.py`, ~130 créditos com duas tomadas de cada).

## O que é verdade na tela
O mapa e os cartões são capturas do site publicado em 29/12/2026, sem uma palavra mudada (`cap.js`, `assets.py`). Só o que se mexe é nosso: as linhas do DEV aparecem no tempo da fala e o carimbo cai. O fecho diz que o $ROUTER é um exemplo, não uma recomendação. Para outro token, trocar o endereço no `cap.js` e conferir se ele tem as quatro abas cheias.

## Ela
Não é um modelo 3D: são **três fotos oficiais** dela (`assets/mt`), com o rosto que atua nos filmes (`out/mandy-3d`, branch `claude/magical-sagan-w0eefp`) e sem nada da detetive. O que é novo em relação a `out/mandy-original`:
- **fala**, com a boca, a sobrancelha e a cabeça tiradas da gravação (`act.py`: cada fala, cada olhar, cada sorriso com o seu segundo);
- **a mão se mexe no punho**: ela é recortada da foto e gira por baixo da manga (`ARM`, `HAND` e `FORE` no `film.py`);
- a luz azul que algumas fotos têm no cabelo vira o cinza que seria (`prep.py src`); outra foto = `PIC`, `X0`, `X1` e, no `film.py`, onde ficam os cordões, o punho e o cotovelo.

## Refazer
1. Kit e modelos: passos 1 e 2 do `../mandy-original/README.md`. Uma pasta de trabalho (`NXV_WORK`) **e uma cópia do kit para cada foto** (o `marks.py` grava os olhos da foto no `marks.json` do kit). `NXV_VO` = uma pasta com os mp3 de `vo/` mais `found.mp3` e `check.mp3` (`assets/vo/en/9af218b9.bt1.mp3` e `0e5ae4b8.bt1.mp3`); `NXV_OUT` = onde saem os quadros. A pasta `move/` (a atuação da voz) pode ser uma só, com um link em cada pasta de trabalho.
2. Por foto (`PIC=b07`; `PIC=b12 X0=180 X1=940`; `PIC=b05 X0=180 X1=940`): `prep.py up 0..3 4`, `prep.py join`, `prep.py src`, `marks.py`.
3. A voz vira atuação: `python3 KIT/move.py found "happy:.5,neutral:.5" 4` para cada fala (`flag1` com `neutral:.6,contempt:.4`) e `move.py silence 16 neutral 4` (~40 s cada).
4. `TH=1 python3 faces.py gen i n` (~45 rostos por minuto com quatro ao mesmo tempo, 3 GB cada: mais nada pesado junto; continua de onde parou). Prova antes: `gen 0 1 24` faz um em cada 24.
   Depois, `python3 lips.py` em cada foto: os lábios têm de fechar em M, B e P (`seal=1` no `act.py`; sem ele, quatro das oito ficavam entreabertas). Para refazer só alguns quadros: `LIST=arquivo faces.py gen 0 1` (linhas "tomada quadro"), que grava em `again/`.
5. `python3 film.py one 5` uma vez por foto, depois `film.py part i n` e `film.py track`.
6. `python3 words.py`; `node rec.js still FOLHA.jpg 1 5.7 17.7` (olhar; `HAVE=1` usa o quadro pronto mais perto), `node rec.js part 0..3 4`.
7. Som: `mix.py` (o começo do arquivo diz como tirar a música e os efeitos do site). `bash join.sh` junta tudo.

A música é a estação CITY POP do rádio do site a 109 batidas por minuto: uma batida = 0,55 s = 33 quadros, e todo corte e todo cartão cai numa.

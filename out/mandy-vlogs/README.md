# Os dois vlogs-convite da Mandy: MOVING DAY (Altcoinist) e DON'T MISS IT (FOMO) (01/01/2027)

O dono: "Faz um vídeo da Mandy vlog chamando a galera pro altcoinist e um chamando a galera pro fomo". **Fora do site.** Em inglês, em pé (1008×1792, 30 quadros por segundo, o que o X aceita), com a voz dela, música e legendas. Os `.mp4` daqui são as cópias leves; as inteiras foram mandadas no chat e se refazem como está embaixo.
O formato é o do COFFEE FIRST (branch `claude/relaxed-carson-quqjz7`): a Mandy do moletom azul com o celular na mão, bem perto, num lugar de verdade, e a hora na tela.

## MOVING DAY, 22,8 s
**A ideia:** ela está de mudança para o Telegram de quem assiste. A última imagem é o quarto novo vazio, com a luz acesa.

| Segundo | O que acontece |
|---|---|
| 0,0–2,4 | 9:12 AM, o quarto cheio de caixas. "I'm moving into your Telegram." |
| 2,4–6,0 | Na van: **wait, moving WHERE?** "Open Altcoinist on Telegram." Etiqueta de mudança: NEW ADDRESS |
| 6,0–9,0 | Sala escura. ALTCOINIST e NEXORA acendem no neon, depois o abajur. 8:47 PM. "Welcome to my room." |
| 9,0–13,2 | "And then… you get the signal." "It says how sure I am." |
| 13,2–18,0 | "Everybody calls the top. Nobody calls back." O papel do outro perde a cor: *no reply since*. "I do. Red flag: the dev sold." |
| 18,0–22,8 | "Come back anytime. I'll leave the light on." Piscada, ela apaga o abajur e sai; o letreiro fica. De fora do quadro, na hora em que o vídeo recomeça: "Back already?" |

## DON'T MISS IT, 24 s
**A ideia:** um foguete sobe atrás dela e, quando o celular vira, só sobrou fumaça. No segundo ela já sabe para onde olhar, e ele escreve a marca do FOMO no céu.

| Segundo | O que acontece |
|---|---|
| 0,0–2,0 | Terraço, 11:58 PM. "Hey you, don't miss the next one!" e o foguete já está subindo |
| 2,0–5,0 | O céu só com fumaça: TOO LATE. "He was already gone." |
| 5,0–12,0 | **missed WHAT?** "My signals go out on FOMO. Want to see how my calls did? Wins and losses, it's all on FOMO." |
| 12,0–17,0 | 3:12 AM, as janelas da cidade se apagam uma a uma, menos algumas. "Everybody but me, you, and a few wallets. Here's what I found." |
| 17,0–19,0 | "Follow me on FOMO…" O assobio de novo; desta vez ela vira antes |
| 19,0–22,0 | O foguete abre e vira o símbolo do FOMO. "…and see every result." |
| 22,0–24,0 | "Let's find something interesting." Piscada |

## O que está escrito, e de onde vem
- **Altcoinist** (altcoinist.com e a página de perguntas, lidos em 01/01/2027): aberto a todos; "a Scan marks that you found a token and records its market cap at that moment"; a tese leva o grau de convicção; o histórico mostra também as ideias que erraram.
- **Os cartões de sinal são exemplos e dizem isso na tela.** Nenhum token é citado e nada promete que vai subir. Os dois vídeos dizem "not financial advice"; o do Altcoinist diz também que o link é de indicação.
- **O link não aparece na tela:** "the link is in this post". O do Altcoinist é o do botão de compra do site (`BOTS`, em `scripts/trade.py`).
- **FOMO:** o vídeo mostra só `@nexora_pons`. Os termos deles pedem autorização por escrito para usar nome e logo em material ligado a indicação: não pôr link de indicação junto deste vídeo sem ela.

## A voz
**Nenhuma fala nova** (0 crédito): são pedaços de gravações que já existiam, cortados nos silêncios delas. Bordões: no Altcoinist, "Red flag: the dev sold." e "Back already?"; no FOMO, "Here's what I found." e "Let's find something interesting.".

## O que é novo aqui (serve para outro vlog)
- **`vlog.py`**: o que era do COFFEE FIRST e agora é de todos: a mão, o celular jogado de lado, a lente, os lugares em camadas, ela na frente deles, os papéis, a etiqueta e a hora.
- **Uma luz por imagem** (`places.py`): cada lâmpada do lugar é uma imagem à parte, e a cena soma. Por isso o neon pisca, o abajur apaga e as janelas da cidade somem sem refazer nada no Blender.
- **O foguete** (`fomo/scene.py`): rastro, bola, fumaça e o símbolo escrito com 620 faíscas; a luz dele cai no rosto dela e no terraço.
- **O fim que emenda no começo:** a última fala é dita com ela já fora do quadro, para o vídeo em laço.

## Refazer
O motor da série está no branch `claude/brave-wozniak-lb3za0` (`out/mandy-presents`, `mandy-series`, `mandy-room`, `mandy-set`) e o `coffee-first` (`places.py`, `film.patch`) no `claude/relaxed-carson-quqjz7`; os rostos vêm de `out/mandy-3d` e `out/mandy-kit/setup.sh`. Copie essas pastas e esta para o mesmo lugar, fora do repositório, e aplique o `film.patch` no `mandy-presents/film.py`. Palavras novas: `phones.py learn`; FOMO e ALTCOINIST foram escritas à mão no `phones.json` (`F OW1 M OW0`, `AA1 L T K OY2 N IH0 S T`).
`ACT=` a pasta do filme (`moving` ou `fomo`), `NXV_WORK` e `NXV_OUT=` uma pasta de trabalho, `PIC=b07`, `EVEN=1`, `KIT3`, `NXV_VO`, `SERIES`, `PLACES`, `LOGOS=scripts/promo/logo`, `LOGOS2=scripts/brand`.
1. **Os lugares:** `places.py PARTE SAÍDA.exr` (quinze; a lista está no começo do arquivo). ~25 min.
2. **Ela:** `move.py`, `words.py`, `keys.py 4 > KEYS`, `KEYS=… faces.py gen i 4`, `mend.py base | part i 4 | judge`, `film.py one 1` sozinho, depois `film.py track | part i 4`. ~420 e ~370 rostos, ~20 min.
3. **O filme:** `common.py $ACT $NXV_WORK still FOLHA.jpg 0.6 4.2 …` para olhar, `part i 4` para gravar; `mix.py FILME TRABALHO PASTA_DA_MÚSICA`; `join30.sh`; `python3 scripts/pack_video.py NOME.mp4`.
`mend.py base` só depois de todos os rostos do filme: ele preenche os que faltam, e o `faces.py` passaria por cima deles.

`vo/` guarda as gravações dos dois filmes que não estão no site (as outras estão em `assets/vo/en/`). **Cuidado:** o `move.py` marca as letras do `uido` ("I do.") um quarto de segundo atrasadas; use o `vo/uido.letters.json` daqui. Para achar outro caso assim, compare onde o som começa com onde a primeira letra foi marcada, e ouça o filme pronto com um reconhecedor de fala.

## Legendas para postar
MOVING DAY:
```
I moved.

New address: Altcoinist, the app inside Telegram. That's where my signals go.

Every one says how sure I am. Hits and misses stay on the record.

I left the light on for you:
https://t.me/altcoinist_trenchbot?start=ref-u_8a4c1106844a0b3116bb

Referral link. Not financial advice.

$NEXORA
0xe3dc40f3951b4a4079ec689e6e59e57be2707fd6
```
DON'T MISS IT:
```
You know that feeling when you turn around and the rocket is already gone?

Follow me on FOMO: @nexora_pons

Every call I make, wins and losses.

Not financial advice.

$NEXORA
0xe3dc40f3951b4a4079ec689e6e59e57be2707fd6
```

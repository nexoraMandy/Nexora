# DOES ANYBODY ELSE HEAR JAZZ? A Mandy com bumpers (29/12/2026)

O dono, depois do `../mandy-room`: "a parte que ela cruza o braço ficou bem interessante, porque foi um corte seco. A gente podia fazer aquela coisa que a MTV fazia… MTV Adult Swim, que eram uns cortes secos, rápido, com a musiquinha rápida. Jazz. Ela tá lá conversando, alguma coisa humorística, pá, corta pra aquela tela. Uma musiquinha de 1 segundo… Uma frase engraçada, com outro tom, e volta pro normal. Algo bem maluco mesmo… com 20 segundos… Acho que chama bumper".

`pronto/NEXORA-Hear-Jazz.mp4`: 20 s, 1080×1920, 60 quadros por segundo, inglês, com a voz dela e legendas. **Fora do site.** O arquivo daqui é a cópia leve; o inteiro foi mandado no chat.

| Segundo | Onde | O que acontece |
|---|---|---|
| 0 | quarto | "Welcome to my room." |
| 1,5 | MANDY FILES | jazz. "Back already?" |
| 3 | quarto | "This dev is in it for the long term!" E o sorriso fica |
| 5,5 | MANDY FILES | jazz. "Nineteen seconds." (o tempo de um caso de verdade, o 002) |
| 7 | quarto | o mesmo sorriso, duas piscadas. "Great community, though!" |
| 9 | tela preta | jazz. *it's four people.* … *three of them are the dev.* |
| 11,5 | quarto | uma música longe. Ela olha para o lado: "Does anybody else hear... jazz?" |
| 14 | MANDY FILES, só os olhos | "No." |
| 15 | os dois | "Here's what I found.": o mundo troca a cada palavra |
| 16,5 | escuro | três fotos do saxofone, sozinho e satisfeito. *a saxophone.* |
| 18 | quarto | ele está do lado dela, de óculos escuros. Os dois se olham |
| 19 | tela preta | *we also check tokens.* / *nexora* |

Bordões: "Back already?" e "Here's what I found." (gravações do site, no tom delas). As outras falas foram gravadas para este vídeo (`say.py`).

## As duas correções do dono, que agora valem para toda a série
- **Sempre em close** (`CAM` no `act.py`): na foto o corpo não se mexe, então aparece pouco dele; e `LEAN = 1` faz o corpo inteiro acompanhar a cabeça, um pouco atrasado.
- **A listra prateada** (`SATIN = 1`, no `../mandy-presents/film.py`): na foto ela era uma folha cheia de manchas, e a luz estourava nela. Agora é um cetim liso, com um brilho largo e macio, e a luz da cena vai se apagando do peito para baixo.

## Regras do bumper
Corte seco, sempre na batida (0,5 s = 30 quadros); nunca fusão. A música do quarto para no mesmo quadro e volta no mesmo compasso, como se tivesse continuado. No MANDY FILES ela fala mais baixo e mais perto; as palavras saem sem caixa, uma por uma. Na tela preta ninguém fala: só se lê e se ouve o jazz.

## Refazer
1. Ela: como em `../mandy-presents/README.md`, com `ACT=out/mandy-bumper` (fotos `b07` e `b04`; ~900 rostos, 25 min com quatro ao mesmo tempo e mais nada pesado junto). `NXV_VO` = os mp3 de `vo/` mais `room1` (`../mandy-room/vo`), `backal` (`assets/vo/en/9b9db65d.bt1.mp3`) e `found` (`assets/vo/en/9af218b9.bt1.mp3`).
2. O saxofone: `V/bin/python sax.py bell|keys|whole WORK/sax/NOME.exr .6 40` e `sax.py room WORK/sax/room.png .7 48` (~1 min cada; `V` = o ambiente do `../mandy-set/README.md`). O modelo inteiro está em `modelo/sax.blend`.
3. O cenário é o do `../mandy-room` (`WORK/full`). Legendas: `ACT=… python3 ../mandy-room/words.py`. Imagens: `stage.py WORK still FOLHA.jpg 1 2.5 10.5`, `stage.py WORK part 0..3 4`.
4. O jazz: `jazz.py PASTA` (o começo do arquivo diz de onde vêm os instrumentos). O som: `mix.py PASTA`. Juntar: `../mandy-room/join.sh WORK PASTA/mix.wav VIDEO.mp4`.

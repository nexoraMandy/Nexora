# STRINGS ATTACHED: o filme do caso 013 do MANDY FILES (27/12/2026)

76 s, inglês, 1920×1080, 30 quadros por segundo, 120 BPM. Filme em 3D no estilo de THE MUSIC BOX, com o modelo novo da Mandy. A história, cena por cena, está em `ROTEIRO.md`; de onde vem cada peça
da Mandy (rosto, mãos, roupa, luz), em `KIT.md`, que é o README do MANDY KIT. **O caso está aberto e fora do site:** o vídeo só deve ser postado depois que o dono publicar a página.

## O que é novo aqui
| Peça | Arquivo |
|---|---|
| Os robôs de lata: 80 com placa de número, olhos que acendem, boca de grade, dança na batida | `robots.js`, falas em `robots.json` |
| O teatro: cortina, palco, plateia vazia, cofre, varanda, fios, as nove placas | `house.js` |
| As vozes dos robôs, feitas no computador (espeak-ng + vocoder), sem gastar ElevenLabs | `tinvoice.py` |
| A marcha das marionetes, em Ré menor, composta para o filme com instrumentos gravados | `score.py` |
| Os ruídos (fio, lata, passos em bloco, cortina) | `fx.js` |
| As cenas | `film_head.js` + `film_tail.js` + `film_scenes.js` → `film.js` (`bash build.sh`) |

As falas da Mandy são gravações que já existiam no site (`acting.py`, tabela `VO`). Bordões usados: "Follow the money." e "Names can be faked. Addresses can't.".

## Refazer
1. `bash setup.sh PASTA` e `source PASTA/env.sh` (modelos, instrumentos e three.js).
2. Rosto: `bash faces.sh` (as cinco tomadas de `acting.py`). Vozes dos robôs: `python3 tinvoice.py`.
3. Ver um instante: `N=4 bash prev.sh 2.5,10` → `$NXV_WORK/prev/`. Textos que se tocam ou saem da tela: `node textcheck.js $PWD 76`.
4. Som: `python3 score.py`, `node fx.js`, `python3 mix.py`.
5. Imagem: `SC=.6667 FPS=30 bash queue.sh 4` (32 pedaços, 4 de cada vez, ~45 min sem placa de vídeo) e `node rec.js join`. `SC=1 FPS=60` = resolução cheia, umas 6 vezes mais demorado.

## Regras deste filme
- Endereço não é pessoa: a figura da varanda não tem rosto nem nome, e o filme não diz de quem é nenhuma carteira.
- Suspeita aparece como suspeita, com essa palavra na tela.
- Números só os de `data/research/strings-2026-12-26.json`, que diferem um pouco do dossiê de onde o caso nasceu (ver `scripts/radar/case_strings.py`).

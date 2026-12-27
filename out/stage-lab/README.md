# O chão da Mandy: três cenários em 3D (27/12/2026)

O dono: "sem lancar nada no site quero aprimorar o fundo, a mandy esta sem sombra e parece estar flutuando, o que podemos fazer pra deixar o design mais bonito? (sem alterar nada no principal)".

## Por que ela flutua no site de hoje
1. A sombra é uma oval fixa em x=258 do palco (`bgstage.py`), entre os dois tênis: nenhum pé encosta nela, e é igual em todas as poses.
2. `@keyframes breathe{50%{transform:translateY(-4px)}}` levanta o corpo inteiro, com os pés, a cada 4,4 s (só na foto parada; com o vídeo da pose ligado essa animação sai).
3. O laço do mouse move `#mandy .m-p` para um lado (+10) e o fundo `#P1` para o outro (-14); os anéis (`#nxstg`) ficam parados.
4. Contorno cinza em volta (dois `drop-shadow` de 1 e 2 px) e a mesma luz da cabeça aos pés.
5. A linha do horizonte corta as pernas, o cone de luz tem borda dura e a mão some atrás do painel do mapa.

## Os cenários (Blender, Cycles)
`stage` PALCO (1), `studio` ESTÚDIO (2), `city` CIDADE À NOITE (3). A Mandy é a foto do site com volume e com cada pé na profundidade certa (tirada da altura de cada sola na foto); a lente não a vê, só a sombra e o reflexo dela.
Câmera a 5,7 m e 1 m de altura: é a que a foto dela pede. A imagem do cenário é presa à figura (janela em pixels da foto de 732x1100), então acompanha qualquer tamanho de tela.

## A sombra
Com a luz na frente, a sombra caía atrás dela e quase não se via. A luz que desenha a sombra (`key`) fica **atrás e à esquerda**, então o corpo dela aparece no chão, à frente e à direita. O `contact` (`dev.py`) põe o escuro onde cada sola encosta.
O chão é uma imagem à parte (`-f.exr`, janela 820 a 1700), posta sobre a primeira: para mudar a luz da sombra não é preciso refazer o resto.

## Refazer
Numa pasta de trabalho com estes arquivos: `pip install bpy numpy scipy opencv-python-headless OpenEXR` num ambiente `v/`; os primeiros quadros das poses em `f/<pose>.png` (ffmpeg, `assets/mandy/<pose>-full.*.avc.mp4`) e `prep.py`.
- Olhar rápido: `python stage.py stage present r/x.exr -450 1150 -950 1450 .22 24` (~5 s) e `dev.py`.
- Final: `full.sh stage present`, depois `final.sh "stage:1 studio:2 city:3"` (com `python3 -m http.server 8765` na raiz do repositório) e `pics.py`: as telas da página de comparação (`page/`).
- `lab.js` põe o cenário na página real só no navegador do teste; não muda o `index.html`.

## O escolhido: o PALCO (27/12/2026, o dono: "Quero o 1, Palco")
No site (chave `palco_3d`): `scripts/stage3d.*`. As imagens saem daqui, em ~6 min com 4 núcleos (`g/` = pasta dos `.exr`; `f/` = as poses sem fundo):
1. `python stage.py stage - g/D.exr -620 1250 -900 1700 .70 40` (o cenário) e `... - g/W.exr -900 4600 -1500 2400 .20 40` (o fundo largo).
2. Para cada pose: `python stage.py stage POSE g/POSE.exr -200 1250 940 1340 .70 40` (o pedaço do chão com a sombra dela). Poses: wave, present, count, point, arms_crossed, finger_up, invite, idle.
3. `python pack.py g` → `assets/stage/` e `data/stage3d.json`; depois o build do site.
A luz que só desenha a sombra não acende o ar (`air=False`), e o facho de luz só existe no ar (`lit=False`): assim um não atrapalha o outro.
Pose nova: sola do pé da frente em y=1083 na foto de 732x1100, como as outras.

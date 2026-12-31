# MANDY 3D: a detetive do MANDY FILES, melhorada etapa por etapa

A partir de 27/12/2026 este é o modelo de referência da Mandy em 3D. Nada daqui está no site: a página MANDY FILES continua com os clipes de antes até o dono aprovar a troca.

## Decisões do dono (27/12/2026)
- "A Mandy 3d é só o do files, as outras são pré renderizadas."
- "A Mandy de terno é feia quero a do sobretudo."
- Pele só em claro e escuro: "combina com a fotografia e identidade, além de disfarçar imperfeições". Nada de cor na pele.
- "Quero manter o aspecto mais frio e ameaçador da Mandy files."
- "Não altere nada no site, vamos trabalhar aqui com calma e no longo prazo."
- "Importante que a boca fique sincronizada, lembrando que a cada animação gerada novas animações vão sendo adicionadas e geradas, auto aprimoramento."
- "Veja se as animações tem os mesmos trejeitos da Mandy antiga, como a piscada, que vinha junto de um leve sorriso de canto de boca e a leve abaixada de cabeça."
- 28/12/2026: "A Mandy ficou muito branca, deixe o tom de pele dela igual a da antiga." E: "Ela está sem pescoço, corrija isso." Depois de ver o primeiro tamanho: "O pescoço parece estar muito grande."

## Etapas
| Nº | O que é | Situação |
|---|---|---|
| 1 | Rosto fiel ao oficial, com a frieza na expressão | feita na bancada; depois de ver o rosto e as três animações, o dono respondeu "Continue para a etapa 2" |
| 2 | Luz vermelha com sombra (o risco no nariz) | feita na bancada; à pergunta se a luz estava aprovada e se a etapa 3 podia começar, o dono respondeu "Faz a etapa 3 então" |
| 3 | Pele: relevo fino, poros, passagem da luz (sem cor) | feita na bancada; à pergunta se a pele estava aprovada e se a etapa 4 podia começar, o dono respondeu "Pode começar" |
| 4 | Sobretudo legível no escuro, continuando preto; o buraco entre a gola e as costas | feita na bancada; à pergunta se o sobretudo estava aprovado e se a etapa 5 podia começar, o dono respondeu "Comece a próxima" |
| 5 | Olhos com profundidade e brilho, mantendo o olhar frio | aprovada pelo dono em 27/12/2026: "Continue trabalhando aos poucos fazendo todo o processo" (vale para as etapas seguintes, uma de cada vez, só na bancada) |
| 6 | Cabelo em mechas, franja da foto oficial, nuca fechada | feita na bancada |
| 7 | Luvas de couro, mãos com carne e braços de verdade em todos os gestos | feita na bancada |
| 8 | A sala da detetive, espelhada nela | feita na bancada |
| 9 | As expressões e o tecido que se move | **feita na bancada** (28/12): seis atuações novas, dobras na pele, e o casaco e a gola que se mexem com ela |
| 10 | Regravar os 37 clipes da página com ela, mais 4 novos | feita, em `site/pronto/`; no site de testes desde 28/12 ("Pode colocar no site de testes"), no `main` só quando ele mandar |
| 10b | A pele no tom da Mandy antiga, e um pescoço | feita em 28/12, a pedido do dono; vale para a bancada, os clipes da página e os pôsteres |
| 11 | Pôsteres com luz calculada | feita na bancada (28/12), em `poster/`; **fora do site** |
| 12 | A boca: lábios firmes, dentes de verdade, mandíbula que flui | feita na bancada (29/12), para os próximos filmes, a pedido do dono: "O modelo ficou muito bom mas a boca dela ficou levemente bugado, comece a aprimorar ela pros próximos vídeos" |
| 12 | O queixo, e o queixo que desce com a fala | feita em 28/12, a pedido do dono ("O queixo dela está muito feio"); no site de testes |
| 13 | As três aberturas do MANDY FILES com ela, com luz e sombras novas | feita em 28/12, a pedido do dono ("aprimore ao máximo as sombras e etc"); no site de testes |

## Etapa 1: o que mudou
| O quê | Antes | Agora | Arquivo |
|---|---|---|---|
| Foto de base | `b05`, a pose mais brava das 18 do terminal | `b16`, séria e reta, com os olhos no mesmo encaixe (chapéu, cabelo e casaco continuam servindo) | `base.py` → `marks.json` |
| Proporção em 3D | O relevo empurrava o rosto para a lente e deformava de perto | O ponto que o relevo traz para a frente é recolhido na mesma medida: de frente, valem as proporções da foto em qualquer distância | `lens()` no `mandy.js` |
| Sobrancelha | Dois blocos chapados, refeitos a cada quadro | Os pelos da foto, tirados uma vez só e levados pelos pontos do rosto; pontas que afinam | `hairs()` no `face.py`, `lashes` no `mandy.js` |
| Cílios | Compridos e iguais, de boneca | Mais curtos e desiguais | `mandy.js` |
| Boca | Batom além do canto, vinco escuro, boca aberta cinza por dentro | O vermelho acaba onde o lábio acaba, escuro atrás dos dentes | `tuck()`, `corner()`, `gloss()` no `face.py` |
| Fala | Metade das palavras saía de boca fechada | As letras mandam: a boca abre em cada vogal, fecha em M, B e P, encosta os dentes no S, fecha entre as frases e quando a fala acaba | `mouth()`, `spoken()`, `SHUT` no `perform.py` |
| Piscadela | — | No fim do teste, com a harpa dos filmes (gravação de verdade, domínio público) | `wink` em `SHOTS`, `wink.py` |
| Repouso | Neutro | **Frio**: sobrancelha baixa, pálpebra pesada, boca firme, queixo para baixo. Vale em toda tomada; `cold=0…1` em `SHOTS` diminui | `COLD` no `perform.py` |
| Roupa | O modelo nascia de trench, camisa e gravata | Nasce sem nada disso; `wear(M, 'overcoat')` | `mandy.js`, `wardrobe.js` |

**Distância até o rosto oficial** (`measure.py`, 203 pontos, rosto neutro, câmera de rosto):

| Medida | Antes | Agora |
|---|---|---|
| Nariz, comprimento | +13,9% | +2,3% |
| Nariz, largura | +0,1% | −2,0% |
| Boca, largura | −4,1% | −1,6% |
| Boca, altura no rosto | +9,1% | +2,3% |
| Lábios, espessura | −5,3% | −1,1% |
| Olhos, abertura | +7,8% | +0,6% |
| Sobrancelha até o olho | −15,3% | −3,2% |
| Queixo | +2,2% | +1,7% |

Antes e depois: `ref/etapa-1.jpg`. Em movimento: `ref/etapa-1-movimento.mp4` (16,8 s: `x1` com uma fala que já existia e a piscada com harpa, `scan` e `brow`).

**Correção da auditoria:** ela dizia que o nariz 3D era uns 15% mais largo. Medido direito, a largura já estava certa; o errado era o comprimento (14%), herdado da foto `b05`.

**O que ainda se vê, e é de outra etapa:** o risco vermelho no nariz (2), o corte reto do cabelo junto ao rosto e a franja sem as frestas da foto oficial (6), a gola e o pescoço (4).

O pelo da sobrancelha não treme: diferença entre quadros seguidos, já sem o movimento, em níveis de 255 (refeita a cada quadro: 3,3; presa ao rosto: 1,9; a pele parada dá 1,0).

## Etapa 2: a luz vermelha
**A causa:** só o abajur tinha sombra. As duas luzes laterais (a vermelha e a dourada) atravessavam a cabeça, o cabelo e o chapéu: pintavam o lado do nariz, o pescoço e a parte de dentro da gola do lado errado.

| O quê | Agora | Arquivo |
|---|---|---|
| Sombra | Cada luz lateral tem o seu mapa de sombra. Quem a para é só a Mandy (`BODY`): rosto, cabelo onde ele está pendurado naquele quadro, chapéu, pescoço, gola, braços. Parede de cenário não conta, senão ela ficaria no escuro | `sides()`, `stopR`, `stopS` no `gfx.js`; `fall` no `mandy.js` |
| Lugar da luz | Atrás do ombro, não mais ao lado: desenha o contorno (cabelo, ponta da aba, ombro) e não toca no rosto. É o `red()` do `gfx.js`, **o padrão para todo filme novo**. Mais perto do lado do que −0,5 em z ela volta a pegar no nariz, com sombra e tudo | `red()` no `gfx.js` |
| Força | 2,5 vezes a de antes, porque agora só cai na borda | `red()` |
| Fios do cabelo | A luz forte mostrou uma trama pontilhada na borda: fios mais finos que um pixel, metade claros e metade escuros. Agora, quanto mais fino que o pixel, mais igual aos vizinhos ele fica | `vf` no `mandy.js` |
| Serrilhado, na imagem toda | A suavização das bordas usava o pixel da imagem final e não o que é desenhado: com `SC=.5` perdia metade do efeito | `jx`, `jy` no `gfx.js` |

**Medido** (`red.py`, nove poses; pele com vermelho em cima): antes, de 29,6% a 33,0%; agora, 0,0% em todas, com o contorno no lugar. O teste reprova acima de 1% e também se o contorno sumir (os dois testados). As medidas do rosto da etapa 1 continuam as mesmas (a maior distância é 2,9%).

No filme (504 quadros) também não aparece vermelho no rosto, e a cintilação da borda vermelha do cabelo caiu de 0,093 para 0,054 do brilho dela.

Antes e depois: `ref/etapa-2.jpg`. Em movimento: `ref/etapa-2-movimento.mp4` (as três animações da etapa 1; a luz de antes aparece no primeiro segundo e meio).

**Visto do ponto da luz** (`eye` na bancada: o que se vê dali é o que ela acende), apareceram dois defeitos das costas, que nenhuma câmera de frente mostra: uma fresta vertical no cabelo de trás (etapa 6) e um buraco de borda serrilhada entre a gola e as costas do casaco (fechado na etapa 4). A fresta do cabelo ainda precisa ser corrigida antes de uma cena por trás dela com a cabeça à vista.

## Etapa 3: a pele
**O que havia de errado:** de perto, nenhum poro; uns quadradinhos ao lado do nariz; e uma sujeira granulada nas bochechas. Só o primeiro era falta de detalhe. Os quadradinhos vinham de ler o relevo na imagem comprimida, ponto a ponto. A sujeira nem era da pele: era a sombra de canto do motor (`pAO`), feita com poucas amostras.

| O quê | Agora | Arquivo |
|---|---|---|
| Relevo | Um mapa feito em tamanho de verdade (13,5 cm de bochecha a bochecha): 20 mil poros que nunca caem perto demais um do outro, a trama fina entre eles, e ondulações leves que quebram o brilho. Mais grossa no nariz e ao lado dele, fina embaixo dos olhos, quase nada nas pálpebras | `skin.py map` |
| Presos no rosto | Para cada quadro, uma grade diz onde cada ponto da imagem fica no rosto em repouso. Sem isso os poros ficariam parados enquanto a cabeça gira por baixo deles. Usa só pontos que são pele: com as pálpebras e as pupilas, uma piscada puxava a bochecha junto | `skin.py grid` → `skin.bin` |
| Luz e sombra | A luz passa um pouco por baixo da pele: sai da sombra devagar, sem linha. O poro pega menos luz do que pegaria numa pedra | `FLESH` em `spot()`, `gfx.js` |
| Brilho | Dois: um largo e fraco, e um estreito que os poros quebram | `spot()` |
| Quadradinhos | A forma é lida um pouco mais larga e o ruído da imagem é tirado, sem mexer nas bordas | `mandy.js` |
| Sombra de canto, na cena toda | As amostras são repartidas em blocos de quatro por quatro pontos e juntadas depois, só onde a profundidade é a mesma: acabou o chuvisco | `pOcc`, `pAO` no `gfx.js` |
| Pescoço | A mesma pele, tirada da bochecha | `neck` no `mandy.js` |

**Regular:** `M.U.skK.value` = (fundura do relevo, claro e escuro, brilho, quanto a luz dá a volta); o padrão é (.9, .22, 1.15, .42). Mais que isso, os poros viram pintinhas e a bochecha vira gesso (testado). Um kit sem `skin.json` desenha a pele lisa de antes.

**Medido** (`skinlook.py`, a mesma pose desenhada em dois momentos, sem o grão de filme):

| | Antes | Agora |
|---|---|---|
| Chuvisco na pele, em níveis de 255 | 4,1 a 5,3 | 0,5 |
| Cor: quanto a pele foge de uma escala só, do claro ao escuro | 1,4 a 1,6 | 1,0 a 1,6 |
| Vermelho na pele (`red.py`, nove poses) | 0% | 0% |
| Maior distância para o rosto oficial (`measure.py`) | 2,9% | 2,3% |
| Quanto a pele escorrega por baixo dos poros (`skin.py slip`) | — | num giro em que ela anda 157 milésimos da largura do rosto, 16 |

No filme pronto, com a cabeça se movendo 45 pontos da tela entre dois instantes, o detalhe fino acompanha o rosto (correlação 0,44, com o grão de filme por cima) e não a tela (−0,03).

Antes e depois: `ref/etapa-3.jpg` (de perto, o nariz ampliado, e com a luz quase apagada, que na foto foi clareada para ver). Em movimento: `ref/etapa-3-movimento.mp4` (as três animações de sempre, mais de perto; a pele de antes aparece no primeiro segundo; na última, o abajur é levado de um lado ao outro do rosto).

**O que ainda se vê, e é de outra etapa:** o corte reto do cabelo junto à bochecha e a franja (6); o brilho dos olhos foi feito na etapa 5.

## Etapa 4: o sobretudo
**O que havia de errado**, visto com o casaco bem iluminado: a gola não encostava em nada (o pano simulado subia até ela, mas o corte feito depois arrancava um pedaço; o buraco dava a volta dos ombros às costas e aparecia também de lado); duas fileiras de botões num casaco que não transpassava; a lapela dobrava sobre si mesma no recorte da ponta, o que deixava dois cortes soltos; e um pano liso, sem trama, costura nem dobra.

| O quê | Agora | Arquivo |
|---|---|---|
| Gola | Costurada na lapela e, dali, sobre o ombro e em volta do pescoço. A linha da costura assenta no pano ponto por ponto | `turned()`, `overcoat_front()` no `wardrobe.py` |
| Frente | Transpassada: o lado direito dela passa por cima do esquerdo e desce até a barra, com as duas fileiras de botões | `overcoat_front()` |
| Lapela | De ponta, traçada em três partes para o pano nunca cair duas vezes no mesmo lugar | `revere()` |
| Bordas | Duas camadas de pano viradas, redondas, com a costura a meio centímetro da beira | `slab()` |
| Cortes no pano | Em linha lisa, pelo meio dos triângulos; antes, por pontos, ficavam serrilhados | `scissors()` |
| Dobras | Doze linhas desenhadas: da cava para o peito, o que os botões puxam, a torção da manga, as meias-luas acima do cotovelo, as costas. Nenhum lado é igual ao outro | `FOLDS`, `crease()` |
| Molde | Dois da frente, dois das costas e as mangas, cada peça estendida na mesa sem esticar (nove pontos em dez dentro de 8% do tamanho): a trama corre no sentido de cada peça e para na costura | `flat()`, `rigid()`, `pieces()` |
| Lã | Espinha de peixe em faixas de um centímetro. De frente é preta; vista de raspão, a ponta das fibras pega a luz, e é isso que desenha as bordas e as dobras | `CLOTH`, `melton()` no `wardrobe.js`; `#ifdef CLOTH` no `gfx.js` |
| Contorno | Dourado de um lado e vermelho do outro, a regra de luz da detetive, agora também no pano | `shade()` no `gfx.js` |
| Gola alta | Malha canelada de pontos de verdade, sem a barriga no meio | `ribbed()` no `wardrobe.js`, `roll()` |

A luz da bancada é a mesma de antes: nada foi clareado para o casaco aparecer.

**Medido** (`coatlook.py`, luz de sempre, sem o grão de filme; de perto = câmera de busto, de longe = até os botões, onde quase todo o pano está fora do abajur):

| | Antes | Agora |
|---|---|---|
| Continua preto: o meio do pano, de 0 a 255 | 14 e 13 | 21 e 17 |
| Quanto do contorno dá para ver contra o fundo | 68% e 44% | 82% e 69% |
| Quanto do pano tem algo para ver (borda, dobra, costura) | 9% e 8% | 30% e 17% |
| Pontos da malha aparecendo por trás, em sete ângulos | 35 a 81 mil em cada | 9 num ângulo, 0 nos outros seis |
| Cintilação do pano em movimento (os mesmos trinta quadros do filme) | 1,16 | 1,16 |

As medidas das etapas anteriores continuam: vermelho na pele 0% nas nove poses, rosto a até 2,2% do oficial, pele com chuvisco 0,5.

Antes e depois: `ref/etapa-4.jpg` (em cima, a luz de sempre; nas outras duas linhas, uma luz forte só para conferir o corte e as costas). Em movimento: `ref/etapa-4-movimento.mp4` (as três animações da etapa 1, com o casaco antigo nos dois primeiros segundos; na segunda, a câmera dá a volta inteira em torno dela).

**O que ainda se vê, e é de outra etapa:** as pontas do cabelo encostadas na gola, como um pente (6), e o pescoço à vista entre o cabelo e a gola quando se olha por trás (6).

## Etapa 5: os olhos
**O que havia de errado:** o brilho era uma mancha pintada na foto, que ficava no mesmo lugar com a luz em qualquer posição; a íris era plana, com riscos retos como raios de bicicleta, e esses riscos estavam um sétimo de íris fora do lugar; o branco tinha o tom da pele, sem sombra; e a íris descia junto com a pálpebra quando ela semicerrava os olhos.

| O quê | Agora | Arquivo |
|---|---|---|
| Onde está a íris | Achada em cada quadro: um círculo do tamanho dela é assentado onde a borda (escuro dentro, claro fora) é mais forte, só onde as pálpebras deixam ver | `ring()` no `globe.py` → `iris.json` |
| O olhar | Um só para os dois olhos: cada quadro vale pelo quanto mostra da íris, e o olhar atravessa a piscada. A íris fica parada e a pálpebra passa por cima | `settle()` no `globe.py` |
| O globo | Uma bola entre as pálpebras, um pouco cinza, mais escura para os cantos e embaixo da pálpebra, com a sombra desigual dos cílios | `eyeball()` no `eye.js` |
| A córnea e a íris | A íris fica atrás de uma cúpula de água: a luz entra, dobra, e se junta do lado oposto ao da lâmpada; de lado, a íris corre por trás da borda | `eyeball()` |
| Os fios da íris | Nunca retos: abrem em volta de furos pequenos, com uma coroa a um sexto do caminho e a borda escura | `thread()`, `crown()` |
| O brilho | O reflexo da lâmpada de verdade, uma janela com persiana. Segue a luz e o olhar. Se fosse sumir debaixo da pálpebra, desce um pouco, como faria um fotógrafo com uma luz pequena | `pane()` |
| A lágrima | Uma linha fina de água na pálpebra de baixo, mais clara onde vira a lâmpada para nós | `eyeball()` |
| Em volta | O canto do nariz e a linha dos cílios de baixo mais escuros | `socket()` |
| Cílios | Mais finos, em feixes desiguais, abrindo para fora; antes, os de cima eram uma cerca e os de baixo, uma linha pontilhada | `lashes` no `mandy.js` |

**Cor:** castanho escuro e frio, como na oficial. A primeira versão saiu vermelha (o filme empurra os tons quentes para o vermelho): a cor da íris é `ic`, quase cinza de propósito. Nada de vermelho no olho.

**Medido** (`eyelook.py`):

| | Antes | Agora |
|---|---|---|
| A íris vai junto com a pálpebra (1 = colada nela) | 0,62 a 0,93 | nunca (de −0,57 a 0,08; em 28/12 a conta passou a descontar para onde ela olha, e nas nove tomadas o maior é 0,46) |
| Diferença entre os olhares dos dois olhos, em íris | 0,055 a 0,092 | 0,014 a 0,024 |
| O branco embaixo da pálpebra, perto do meio dele (1 = sem sombra) | 0,40 a 0,54, mas era só a borda do contorno pintado | 0,53 a 0,68, sombra que se desfaz |
| O brilho atravessa a íris quando a lâmpada muda de lado, em íris | não segue (de −0,24 a −0,06: anda pouco, e para o lado errado) | 0,49 a 0,65 |

As medidas das etapas anteriores continuam: nenhum vermelho na pele nas nove poses, chuvisco 0,49 e 0,50, cor da pele 1,4. No rosto, a única que andou foi a abertura dos olhos, de −0,1% para algo entre −3,1% e −3,4% (o grão muda um pouco a conta de um desenho para o outro): a forma é a mesma, quem mede é que conta a sombra da pálpebra como pálpebra (sem a sombra dá −1,4%). Uma sombra bem mais fraca quase não mudava essa conta, e o olhar perdia a ameaça.

Antes e depois: `ref/etapa-5.jpg`. Em movimento: `ref/etapa-5-movimento.mp4` (as três animações da etapa 1, com os olhos antigos nos primeiros dois segundos e meio; na última, a lâmpada passa de um lado ao outro e o brilho vai junto).

## Etapa 6: o cabelo
**O que havia de errado**, ao lado da imagem oficial: um capacete liso, com uma faixa de brilho que parava de repente; junto ao rosto, uma linha reta de recorte; a franja era uma faixa só, e a oficial tem quatro mechas com frestas de testa; por trás, uma fresta preta de cima a baixo, com pedaços do pescoço e do rosto à vista. E o cabelo estava centrado 0,2 à esquerda do rosto: tampava o canto do olho direito dela.

| O quê | Agora | Arquivo |
|---|---|---|
| Os fios | Um arquivo só para o cabelo. Perto de 28 mil fios em mechas redondas, cada uma com comprimento e caimento próprios, em duas camadas: a de cima cobre as emendas da de baixo | `hair()` no `hair.js` |
| O corte | O chanel da oficial: abre devagar até o maxilar e vira para dentro. Largura em cada altura em `KY`; a borda junto ao rosto, da têmpora à ponta que aponta para o queixo, em `EY` | `hair.js` |
| A borda do rosto | Fios soltos que acompanham a borda, e uns cinco de cada lado que fogem. Nunca mais uma linha | `hair.js` |
| A franja | As mechas da foto oficial, com as mesmas frestas (`FR`), cortadas retas, em tufos | `hair.js` |
| A testa | Debaixo da franja há testa, não o resto da franja da foto. A sobrancelha erguida passa por cima dela sem ser cortada | `mandy.js`, no desenho do rosto |
| A sombra da franja | Deixa a luz passar pelas frestas e anda com a lâmpada | `gap()` no `mandy.js` |
| O brilho | Preto de verdade: quase sem cor, um brilho largo na metade de cima, mecha por mecha, e dentro dele o reflexo fino de alguns fios | `hr()` no `hair.js` |
| Sem pontilhado | Fio mais fino que um pixel usa a luz da mecha, não a dele | `vf` no `hair.js` |
| A nuca | O cabelo dá a volta inteira, o pescoço é fechado atrás e fica na sombra | `hair.js`; `neck` no `mandy.js` |
| De perfil | O rosto é um relevo feito para ser visto de frente. Passando de uns 55° ele escurece aos poucos e sobra a silhueta | última linha do rosto no `mandy.js` |

O balanço é o mesmo de antes (a corrente de pesos do `hang()`), agora por mecha: os fios de uma mecha andam juntos.

**Medido** (`hairlook.py`):

| | Antes | Agora |
|---|---|---|
| Luz que cai de um pixel para o outro na borda do rosto (nos piores lugares) | 0,50, um corte | 0,10 |
| Luz do cabelo na altura do meio, de 255 | 2, um vazio preto | 22, com as mechas à vista |
| Tom do cabelo sob a luz da mesa, de 255 | 4 | 7, continua preto |
| Frestas de testa na franja | 0 | 4 |
| Pontos de pele vistos por trás | 2.702 | nenhum (os 30 que sobram são o contorno dourado do cabelo) |

As medidas das etapas anteriores continuam: nenhum vermelho na pele nas nove poses, chuvisco 0,48 e 0,50, cor 1,5, os olhos passam. No rosto, só mudou a distância da sobrancelha ao olho (−2,8% → −6,8%): a sobrancelha é a mesma, mas antes a franja escondia o alto dela e o medidor chutava.

Antes e depois: `ref/etapa-6.jpg`. Em movimento: `ref/etapa-6-movimento.mp4` (o cabelo antigo nos primeiros dois segundos e meio; no fim, a câmera dá a volta na cabeça).

**O que ainda se vê, e é de outra etapa:** a pele do pescoço entre o maxilar e a gola, lisa demais (9).

## Etapa 7: as luvas, os braços e as mãos
**O que havia de errado:** dedos lisos e redondos como salsichas, com uma linha de luz de ponta a ponta; saíam do dorso em leque, sem nó nem pele entre eles; um anel no pulso, onde a luva acabava antes da hora; ao dobrar, a junta afundava. E ela não tinha braço: cada gesto era uma mão numa manga solta, que entrava no quadro sem ligação com o ombro, enquanto a manga do casaco continuava pendurada, reta.

| O quê | Agora | Arquivo |
|---|---|---|
| A forma | O mesmo esqueleto, carne nova: polpa em cada dedo, os quatro nós, a pele entre os dedos, a almofada do polegar e a da borda da mão, as linhas da palma; a luva só acaba dentro da manga | `hand.py` → `hand.bin` |
| A dobra | A distância até o osso é mantida: junta dobrada não afunda, e o couro franze do lado de dentro só quando ela dobra | `hands.js` (`FOLD`) |
| O couro | Um brilho largo que segue a forma e outro estreito, só onde o couro está esticado; costura nos três riscos do dorso e na borda dos dedos. Caramelo escuro, como no site: preta, a mão sumia no casaco | `LEATHER` no `hands.js`, `HIDE` no `gfx.js` |
| O braço | Do ombro à mão, em todo gesto: dois ossos de comprimento fixo, o cotovelo do lado para onde o gesto pede, o pulso até onde um pulso vai. Se o gesto pedir mais, quem cede é a mão | `arm.js` |
| A manga | A mesma lã, refeita em cada quadro: as dobras abrem em leque a partir do lado de dentro do cotovelo; punho virado, com pesponto e dois botões de chifre | `arm.js`, `limb` no `wardrobe.js` |
| A troca | Com a mão ainda fora do quadro, o braço pende igual à manga do casaco: não dá para ver em que quadro uma toma o lugar da outra | `follow()` no `arm.js`, `sleeves()` no `wardrobe.js` |
| Os gestos | Os 14 do site (apontar para os dois lados, moeda, gola, queixo, estalo, não com o dedo, palmas, café, relógio, foto, cochicho, chapéu…) e os três daqui (dois dedos na aba, silêncio, lupa) | `office.js`, `gestures.js` |

**Medido** (`handlook.py`, em cada trigésimo de segundo de cada um dos 17 gestos):

| | Agora | Limite |
|---|---|---|
| Dedos vistos na mão aberta, de frente, de costas e meio de lado | 5, 5 e 5 | 5 |
| Comprimento dos dois ossos do braço | sempre 1,00 do certo (na primeira versão chegava a esticar 44%) | de 0,97 a 1,06 |
| Pulso, no gesto que mais dobra | 49° | 62° |
| O maior passo do cotovelo de um quadro para o outro | 1,3 (3,8 cm) | 1,5 |

Antes não havia braço para medir.

Antes e depois: `ref/etapa-7.jpg`. Em movimento: `ref/etapa-7-movimento.mp4` (na primeira tomada, a mão antiga vira a nova no meio do "não" com o dedo; depois, dois dedos na aba junto com a piscada, a gola e a mão no queixo com a sobrancelha erguida).

**O que ainda se vê:** no cochicho a mão cobre um olho; baixar um pouco quando os clipes do site forem refeitos (10).

## Etapa 8: a sala que ela espelha
**O que havia de errado:** ela estava num estúdio vazio. Tudo o que brilha (lábios, olhos, couro, latão, vidro, louça, botões) devolvia um clarão qualquer, igual em toda parte, e o brilho dos lábios era o da foto, pintado: não se mexia quando a lâmpada mudava de lado. Atrás dela, só preto.

| O quê | Agora | Arquivo |
|---|---|---|
| A sala | O escritório dela feito só de luz: a janela com persiana na direção do abajur, o letreiro vermelho na da luz vermelha, a porta de vidro na da luz dourada, a mesa com papéis, a pasta vermelha e a luminária, parede de tijolo, arquivos com puxador de latão, o quadro com fios vermelhos, as listras da persiana na parede. Muda a luz da cena, a sala muda junto | `room.js` |
| O espelho | A sala é fotografada em volta dela e guardada em vários níveis de foco; cada material espelha no foco da sua aspereza: o vidro mostra as lâminas da persiana, o couro só um clarão da janela | `mirror()`, `roomAt()` no `gfx.js` |
| O que ela mesma tampa | O chapéu e o corpo tiram da frente a parte da sala que ficaria atrás deles, e o rosto iluminado também é espelhado | `her()` no `gfx.js` |
| Os lábios | Um volume molhado: a forma é lida de onde cada lábio termina, o brilho pintado da foto saiu e no lugar entram a janela e os papéis da mesa | `raw_`, `msk`, `ins`, `lN` no `mandy.js` |
| Os olhos | A sala no molhado do olho, apagada pela sombra da pálpebra, nunca vermelha | `eye.js` |
| Latão, vidro, louça | Latão polido de verdade, um vidro por cima do relógio, a xícara com a janela | `office.js` |
| A pele | Recebe só o claro e o escuro da sala, nenhuma cor (regra do dono) | `pale()` no `gfx.js` |
| Atrás dela | A sala aparece fora de foco quando o plano pede (`bg` no teste e na bancada) | `pRoom` no `gfx.js` |

**Medido** (`roomlook.py`; `RM=0` julga o clarão de antes):

| | Antes | Agora |
|---|---|---|
| O brilho dos lábios anda quando a lâmpada muda de lado (do canto direito dela, 0, ao esquerdo, 1) | 0,35 → 0,37, não segue | 0,38 → 0,65 |
| No relógio visto de perto, quanto da imagem a janela acende | 0% | 16%, e menos da metade disso (47%) fica no lugar quando a lâmpada muda de lado |
| Vermelho na pele | 0,0% | 0,0% |

Os juízes das outras etapas (rosto, vermelho, pele, casaco, olhos, cabelo) foram repetidos com a sala ligada e passam.

Antes e depois: `ref/etapa-8.jpg`. Em movimento: `ref/etapa-8-movimento.mp4` (o estúdio vazio vira a sala enquanto ela fala; depois o relógio no meio do olhar em volta, e a lâmpada passa de um lado ao outro do rosto).

**O que ainda se vê:** a sala é uma só e as mãos não aparecem espelhadas nos lábios nem no relógio.

## Etapa 9: as expressões e o tecido que se move
**O que havia de errado:** ela só tinha três atuações, e o sobretudo era uma peça rígida: respirava inteiro, como um bloco, e o rosto virava dentro de uma gola parada. O gerador do rosto ainda deixava um risco vertical duro ao lado da boca quando ela sorria de canto.

| O quê | Agora | Arquivo |
|---|---|---|
| Seis expressões | `under`, `no`, `hah`, `sneer`, `caught` e `think`, sem fala, cada uma a partir do jeito da Mandy antiga, mais fria. Duram tempos inteiros da música (76 por minuto) | `acting.py` |
| As dobras da pele | Só duas, limpas: entre as sobrancelhas e do nariz ao canto da boca. Cada uma aparece na medida em que a expressão a puxa, lida nos pontos do rosto quadro a quadro. Só claro e escuro | `folds()` no `skin.py` → `skin.json`; `fold()` no `mandy.js` |
| O risco ao lado da boca | A área retocada na ponta dos lábios era cortada pequena demais; alargada, a dobra do sorriso termina suave | `paint()`, `corner()` no `face.py` |
| A gola alta e o pescoço | Torcem com o rosto, mais em cima que embaixo; as nervuras ficam enviesadas | `drape.js` |
| A gola do casaco | Presa na costura, solta na borda: vem alguns quadros depois do rosto e balança até parar | `swing()` no `drape.js` |
| O peito e a barra | O peito abre na respiração; a barra chega depois dos ombros; o pano faz pregas quando o corpo vira | `drape.js` |
| O ombro | Sobe com o braço que sobe, com pregas saindo da axila. A cabeça da manga entra por baixo do braço, como numa manga costurada (antes sobrava uma ponta cortada para fora) | `drape.js` |
| O fio | A trama fica onde foi tecida: o pano se mexe e o desenho da lã vai junto, não escorrega | `rp` no `wardrobe.js` |

**Medido** (`clothlook.js`, todos os quadros das tomadas, em milímetros de verdade; `DR=0` julga o casaco rígido, e reprova):

| O quê | Casaco rígido | Agora, nas nove tomadas |
|---|---|---|
| Quanto a gola alta gira com a cabeça, em cima | 0% | 65% a 112% (44% na `brow`, em que ela vira só 3°) |
| A gola do casaco chega depois do rosto | não chega | 3 a 12 quadros (de 60 por segundo) depois, conforme o gesto |
| Maior salto do pano entre dois quadros | — | 1,2 mm (a mais agitada, `no`; as outras até 0,8) |
| Costura que abre | — | até 2,5 mm (o limite é 4, menos que a espessura da lã dobrada) |
| Braço que sobe | o ombro fica parado | o ombro sobe 16 mm, e o casaco acompanha 82% disso |

As seis atuações novas passaram no teste da boca (`sync.py`: fechada o tempo todo, menos no riso e no espanto) e no dos olhos (`eyelook.py takes`). Numa delas, `caught`, os dois olhos se aproximam por um instante quando se arregalam (7% da íris; o limite é 6%): não aparece no filme, mas fica anotado.

As medidas das etapas anteriores foram refeitas e continuam: nenhum vermelho na pele nas nove poses, chuvisco 0,47 e 0,49, cor 1,7, olhos, cabelo, casaco, mãos e reflexos passam. O rosto ficou como estava desde a etapa 6.

Antes e depois: `ref/etapa-9.jpg`. Em movimento: `ref/etapa-9-movimento.mp4` (no olhar em volta, o casaco rígido vira o que se move; depois, as seis expressões, com o "não" com o dedo e o estalo dos dedos).

**Uma ideia que não serviu:** tirar as linhas da própria foto, escurecendo o que já era escuro. Sujava a pele inteira e a envelhecia.

## Etapa 10: os clipes da página, com ela (em `site/`, fora do site)
**Nada disto está no site.** Tudo sai numa pasta à parte; pôr na página é outro passo, só quando o dono mandar.

| O quê | Como | Arquivo |
|---|---|---|
| Os 37 clipes | Os mesmos roteiros da Mandy de hoje, com os mesmos tempos, então os trejeitos são os que o dono conhece. `colder()` só desconta a frieza que o rosto novo já tem parado: sem isso ela semicerrava os olhos duas vezes | `site/acting.py` |
| Quatro atuações novas | `scan` (olhos semicerrados, observa ao redor), `brow` (uma sobrancelha, analisando), `sneer` e `caught` | `site/acting.py` |
| A cena | A luz dos filmes, com o casaco preto e a sala refletida; sem chuva no chapéu, porque ela está dentro de casa | `site/loops.js` |
| O pescoço | O rosto da página vem de uma foto mais aberta, que trazia o pescoço junto, por cima da gola alta. Agora ela é cortada na linha do queixo, como a dos filmes | `rg` no `mandy.js` |
| O cochicho | A mão desceu: cobria um olho | `whisper` no `office.js` |
| O estalo dos dedos | A piscada vinha junto com o estalo, e ela parecia de olhos fechados; agora vem antes | `site/acting.py` |
| **A boca que fala** | Seguia só o volume da voz, e com os lábios firmes do rosto novo metade das letras ficava de boca fechada. Agora as letras mandam, como nos filmes: aberta em cada vogal, fechada em M, B e P | `site/lips.py` |
| **Português** | O reconhecedor de letras agora existe nas duas línguas (o "o" do fim de palavra é dito "u", o "m" de "bem" não fecha a boca, o "u" de "que" não é dito) | `align.py` |

**A boca contra cada letra das 100 gravações da página** (`site/lips.py judge`): 

| | Como era | Agora |
|---|---|---|
| Inglês (50 gravações) | 68% das letras certas; 10 falas com mais de um erro em cinco | 96%; nenhuma |
| Português (50 gravações) | 77%; 12 falas | 96%; nenhuma |

**O que ainda apareceu na gravação, e ficou resolvido:**

| O quê | O que era | Como ficou |
|---|---|---|
| Batom em cima dos dentes | O programa fechava o brilho antigo do lábio procurando vermelho em volta; no rosto da página, que é menor na imagem, ele procurava longe demais e pintava os dentes. Nos filmes acontecia um pouco, no "ó" | `msk` no `mandy.js` mede a distância pelo tamanho do rosto. O lábio fechado também ficou mais liso |
| Refazer sem gravar tudo | Só a região da boca foi desenhada de novo nos 4.872 quadros e posta no lugar (40 min em vez de 2 h). Comparado com o quadro inteiro refeito: igual, só a diferença da compressão | `loop.js CLIPE lips`, `site/mouthbox.py`, `site/lipfix.py` |
| Boca que tremia | O lugar da boca era procurado no quadro pronto, pequeno e escuro. Agora vem dos pontos do rosto de origem, quatro vezes mais fino | `points` no `site/lips.py` |
| Casaco cinza | Sobre a parede marrom da página a lã lia como cinza (brilho 25 contra 8,5 da de hoje) | `cloth` no `site/noir.py`: 11, preto de novo, contado pelas bordas dourada e vermelha |
| **Boca escondida no meio da fala** (achado ao regravar, em 28/12) | A página esconde a boca que fala quando há algo na frente dela. Quem decidia isso comparava as duas bocas, e um sorriso ou um giro de cabeça passava por mão: ela falava de lábios fechados por 1,4 s no `talk1`, 2,3 no `talk5` e 3,6 no `talk6`. Os 96% das letras não mostravam isso, porque mediam a boca planejada, e não a vista | Só seis gestos escondem a boca (`COVER`: chapéu, palmas, café, cochicho, mão no queixo e silêncio), do instante em que a mão chega ao que ela sai; nos outros 34 ela está sempre lá. `lips.py judge` agora reprova se ela sumir em qualquer outro, e `site/live.js` olha isso na página, com ela falando |

**Peso dos 41 clipes:** 3,0 MB em AV1, 4,3 MB em H.264 e 2,9 MB em WebM (o teste do site aceita até 6 e 9,5). Vista na página de verdade só nesta máquina: `site/preview.js` abre o MANDY FILES do repositório trocando as Mandys na hora, sem mexer em nenhum arquivo do site.

**Para pôr no site, quando o dono mandar:** copiar `site/pronto/*` (menos os dois `.json`) para `assets/noir/` e apagar os clipes antigos; os dois `.json` para `data/`; pôr `scan`, `brow`, `sneer` e `caught` nas listas do `nxMnKey` (`scripts/mandy_files_act.js`), que hoje só conhece os 37; trocar as peças da abertura em que a Mandy vira a da mesa (`o-*`, `out/mandy-intro/`), senão a de hoje aparece um instante na chegada; build e testes.

## Etapa 10b: a pele no tom da antiga, e o pescoço (28/12/2026)
| O quê | O que era | Como ficou | Arquivo |
|---|---|---|---|
| A cor da pele | A luz do abajur chegava quase estourada e a pele era forçada a um cinza claro: rosto liso e branco. No meio do rosto, luz 213 contra 177 da antiga, e bem menos dourada | Uma escala só, do escuro ao claro, tirada dos clipes da antiga: marrom na sombra, dourada na luz, marfim só onde o abajur bate de cheio. Continua sendo claro e escuro, sem cor de bochecha e sem o vermelho no nariz | `flesh()` no `gfx.js` (`skA`: 1, ou 0 para a pele de antes) |
| O pescoço | A gola rolê ia até o queixo: sobrava 1 cm | O corpo desceu 0,6 cm (`DROP`), a gola foi dobrada mais baixa e mais justa (`ROLL`, `TIGHT`) e o pescoço afinou (`BODY.neck`): aparecem de 2 a 3 cm, na sombra do queixo e com o lado oposto ao abajur escuro, para o rosto continuar mandando. A 1ª versão, com 4 cm e mais larga, parecia um tubo, e o dono achou grande | `DROP` e `neck` no `mandy.js`, `short()` no `wardrobe.js` |
| O maxilar | A foto do rosto trazia junto uma faixa de pele por baixo do queixo, que a gola escondia | O rosto termina onde o relevo dele dá o degrau para o pescoço, em qualquer pose | `JAW` no `mandy.js` |

**Medir:** `python3 skintone.py PASTA_DOS_CLIPES` compara com os clipes da antiga, nos mesmos gestos, luz por luz. Reprova se uma cor sai mais de 10 pontos (de 255) ou se a luz do meio do rosto sai mais de 15. Os clipes pálidos reprovam em 8 das 9 luzes.

**Os 41 clipes foram regravados com a pele, o pescoço e a boca certos** (28/12; ~3 h em quatro mãos). Neles, a cor ficou a no máximo 9 pontos da antiga nas nove luzes, e a luz do meio do rosto em 182 contra 177.

Antes e depois: `ref/etapa-10-pele-e-pescoco.jpg`.

## Etapa 11: os pôsteres, com a luz calculada (em `poster/`, fora do site)
O motor dos filmes desenha a sombra por aproximação. Aqui a mesma Mandy, na mesma pose, vai para um programa que segue a luz da lâmpada até a lente (Cycles, do Blender, sem placa de vídeo): sombra de verdade embaixo da aba, luz que entra um pouco na pele, cada fio de cabelo um fio, fumaça que acende só onde a lâmpada passa.

| Passo | O que faz | Arquivo |
|---|---|---|
| 1 | Tira a figura do motor, já na pose: cada ponto passa pelo próprio desenho dele (o relevo do rosto, o cabelo, os cílios) e é lido de volta; junto vão a cor, a trama e o brilho, **sem luz nenhuma**. Nada é modelado de novo, por isso é a mesma Mandy | `poster/dump.js`, `dump-run.js` (~2 min) |
| 2 | Monta a cena: o abajur (com persiana de verdade, se pedida), a luz vermelha e a dourada, a janela que só aparece no que é molhado, a parede e a fumaça. No fim desenha a máscara da pele, com o cabelo na frente | `poster/pathlight.py` |
| 3 | O acabamento dos filmes: clarão, as duas escalas de cor, o tom da pele e um grão fino. `fix` tira uma lasca do desenho | `poster/finish.py` |
| 4 | As palavras, com as fontes da página | `poster/title.js` |

**Os três, em `ref/` (com título) e limpos em `poster/pronto/`:**

| Arquivo | Tamanho | O que é |
|---|---|---|
| `mandy-files-1-persiana.jpg` | 1600 × 2000 | Ela encara, com a luz da persiana no chapéu e no rosto. "Names can be faked. Addresses can't." |
| `mandy-files-2-silencio.jpg` | 1600 × 2000 | O dedo da luva nos lábios. "Follow the money." |
| `mandy-files-3-capa.jpg` | 2400 × 1260 | Deitada, para link e capa: ela à direita, o título à esquerda, nada escrito nos 18% de baixo à esquerda (ali o X põe o título da página) |

**O que ensinou:** a sombra da aba num olho só, com o outro aceso, é a imagem mais ameaçadora dela; com o abajur mais alto os dois olhos somem. A fumaça não pode receber a luz vermelha (vira um borrão). Filme inteiro assim não compensa: cada quadro leva de 4 a 7 minutos.

## Etapa 12: a boca (29/12/2026)
O dono, do THE FASTEST HAND: "O modelo ficou muito bom mas a boca dela ficou levemente bugado, comece a aprimorar ela pros próximos vídeos". Duas bocas desenhadas do zero (lábios e dentes em 3D) foram **recusadas**: "O agora ficou pior e a boca tá muito grande tá ruim" e "Ficou muito estranho essa, volta pra antiga e aprimora ela apenas".

**REGRA: a boca é a do filme, com o desenho e o tamanho dela. Só se conserta o que está errado; nunca se redesenha nem se encolhe.** O código das duas recusadas saiu (está no histórico do git, `mouth.js`).

O que estava errado, olhado quadro a quadro, e o que mudou:

| Defeito | O que era | Como ficou | Arquivo |
|---|---|---|---|
| Os dentes | O modelo da imagem inventava outros a cada quadro: uma fileira, duas, tortos, buracos pretos em lugares diferentes | Um jogo só, sempre o mesmo: o melhor que ele já fez (quadro 133 da `f1` do filme), guardado em `teeth.png` como fica no crânio. A fileira de cima não anda em relação ao nariz; a de baixo desce com a mandíbula e quase some atrás do lábio; no S, T, D e N ela sobe | `mend.py` |
| O rosnado | Em todo S e E o lábio de cima subia até a gengiva e a boca esticava para os lados | Metade disso | `perform.py` (no `play`, logo depois da fala) |
| O brilho | Picotado: o grão da imagem era outro a cada quadro, e havia dois brilhos somados, um pintado e um calculado pela sala | As pregas do lábio são uma imagem só (`lips.png`) que se move com ele; o brilho é só o da sala, e não cai mais na fenda escura entre os lábios (com a boca fechada ela faiscava) | `mend.py`, `mandy.js` |
| O tremor | A linha do lábio era lida em cada quadro sozinho | Lida de todos os quadros juntos, e a imagem é movida essas frações de milímetro; um B que dura dois quadros continua fechando | `mouth.py`, `mend.py` |
| O movimento | A mandíbula ia até o fim do curso em toda vogal: boca de boneco | `flow()`: uma vogal se apoia na outra; só M, B e P fecham | `perform.py` |

**Medir:** `NXV_WORK=… BENCH=PASTA python3 mouthlook.py [tomada …]` (a sincronia continua com o `sync.py`):

| Medida (a mesma fala, "Low lights, slow bass…") | No filme | Agora |
|---|---|---|
| Quanto os dentes mudam de um quadro para o outro | 15% (na outra fala, 20%) | 2% |
| Quanto o brilho do lábio muda de um quadro para o outro | 7% | 0,5% |
| Quanto do dente aparece, no máximo | 6,5 mm | 4,7 mm |
| Abertura máxima | 13,2 mm | 8,3 mm |
| Quanto a boca anda por segundo de fala | 48 mm | 25 mm |

**O tamanho é o do filme:** a boca ocupa 56 a 63% do rosto que se vê (no filme, 51 a 67%).

**Para um filme novo:** nada a mais. `face.tex(…, play=P(k), t0=SHOTS[k]['a'])` já conserta a boca de toda tomada (as do filme THE FASTEST HAND e as daqui já chamam assim); sem o `play`, sai a boca de antes. `ODD=1 bash talkfaces.sh TOMADA…` faz tudo de uma vez para as tomadas do `acting.py` daqui, ~2 min cada. `flow=0` numa tomada volta o movimento antigo.

**Bancada da boca:** `talk.html` (a luz do filme, sem legenda): `PAGE=talk.html Q='k=m1&v=mouth' node ../fastest-hand/rec.js preview 1.0167,1.45 4`; `v=face` e `v=bust` afastam a câmera.

**O que ensinou:** quando ele gosta do modelo e reclama de um detalhe, o conserto é no detalhe, e o que se mostra é o quadro do filme ao lado do mesmo quadro consertado. Dente que muda de lugar faz a boca inteira parecer errada, mesmo com a sincronia certa. Mancha branca pintada no lábio abre um buraco na máscara do vermelho, e o brilho calculado se parte em volta dela.

**Ainda não:** o site usa a folha de bocas da etapa 10 (`site/lips.py`), feita com a boca de antes; o filme THE FASTEST HAND não foi regravado.

Os mesmos quadros, no filme e agora: `ref/etapa-12-boca.jpg`.

## Biblioteca de animações (cresce a cada uma)
Regra do dono: cada animação feita entra aqui e ajuda a próxima. Nova animação = uma entrada em `SHOTS` (`acting.py`) + uma linha nesta tabela, com o que ela ensinou; o que melhorou nela é aplicado também nas anteriores.

| Nome | O que ela faz | Som | Boca | O que ensinou |
|---|---|---|---|---|
| `x1` (7 s) | Ergue a aba, encara, diz "Names can be faked. Addresses can't.", olha de lado, volta e pisca um olho, como no `wink` do site: a cabeça sobe um nada, abaixa de leve, e o olho fecha na volta, com o canto da boca já erguido | Voz + harpa (`wink.py`) | OK | A boca tem de seguir as letras da gravação, não só o volume da voz: o volume deixava metade das palavras de boca fechada. Na piscada a cabeça abaixa, mas o olho só fecha quando ela já está voltando, senão a aba esconde o gesto. Os cílios são refeitos junto com as poses (`acting.py poses` já faz, e `test-rec.js` não filma com cílios velhos): uma vez ficaram soltos do olho |
| `scan` (5,4 s) | Semicerra os olhos e observa ao redor: um lado, o outro, e volta para você (de `look_l`, `look_r` e `idle2` do site) | — | Sem fala | Os olhos vão antes e a cabeça chega ~0,5 s depois; juntos, pareceria um boneco virando |
| `brow` (4,4 s) | Uma sobrancelha sobe, o queixo recua, os olhos passam por você e voltam: ela está pesando o que ouviu | — | Sem fala | O modelo só erguia as duas sobrancelhas, e as duas sumiam atrás da franja: `arch()` no `face.py` ergue só a do lado da luz, e os pelos vão junto |
| `under` (4,3 s) | A aba desce e cobre os olhos; ela olha por baixo dela, sem piscar, e só então o canto da boca sobe (de `hat`) | — | Sem fala | O olhar só mete medo se a cabeça continuar baixa quando os olhos sobem. Sem piscar: uma piscada ali desfaz tudo |
| `no` (3,6 s) | "Não" com a cabeça: pequeno, devagar, sem tirar os olhos de você; termina numa sobrancelha (de `no`; com `wag`, o dedo) | — | Sem fala | Os olhos têm de compensar o giro inteiro, senão parece que ela se distraiu |
| `hah` (3,9 s) | Uma risada de um sopro só, pelo nariz; os olhos não riem (de `laugh`) | — | Sem fala | O riso fica no canto da boca e em dois acenos curtos da cabeça; a boca mal abre |
| `sneer` (3,9 s) | Algo cheira mal: o nariz franze, um lado do lábio sobe, os olhos descem por você e voltam | — | Sem fala | O modelo entende "mostrar os dentes" ao erguer o lábio: só ficou bom com os lábios apertados |
| `caught` (3,9 s) | Por um instante tudo se abre; depois as pálpebras descem e o canto da boca sobe: te peguei (de `wow`) | — | Sem fala | Espanto de verdade a deixava assustada. Pela metade, e curto, vira cálculo |
| `think` (4,7 s) | Os olhos sobem para o lado, os lábios se fecham na ideia, e pronto: ela juntou as duas pontas (de `think`; com `snap`, os dedos) | — | Sem fala | O olhar para cima abre as pálpebras junto: o juiz dos olhos confundia isso com a íris presa na pálpebra, e agora desconta o olhar pedido |
| As nove do filme THE FASTEST HAND (`../fastest-hand/acting.py`) | `f1` ergue a cabeça quando a lâmpada pega, fala e pisca um olho; `f4`, `f6`, `f8` perguntam quase sem se mexer; `f12` só ergue uma sobrancelha; `f13` a lupa; `f14` fala com quem assiste; `f15` bem perto, sem piscar; `f18` "Case closed." e dois dedos na aba | Vozes do filme | OK | Os lábios em repouso do molde novo deixam um fio entre eles, e M, B e P saíam entreabertos: com `seal` no roteiro, ela aperta os lábios nessas letras, e o `sync.py` passou a aprovar. Interrogando, menos é mais: um aceno por frase, sem piscar |
| As dez do filme THE DOUBLE (`../the-double/acting.py`) | `f1` olha o salão de pálpebras baixas e acha você na palavra "when"; `f3` diz o bordão e ouve alguém repetir: os olhos correm antes da cabeça; `f4` diz sério, sem nenhum sorriso; `f5` conta o próprio erro sem desviar os olhos e, no fim, chega perto e fala baixo; `f6` passa os olhos de espelho em espelho; `f7` diz que não sabe quem é; `f8` pisca um olho com os fogos no rosto; `d3`, `d4`, `d5` são **a sósia**: a mesma Mandy virada, que nunca tira os olhos de você | Voz | OK, as nove com fala | **"Happy":** duas letras iguais (PP) são um som só, o segundo; a primeira fechava a boca em cima do "A" (`spoken`, no `perform.py`). **"Somebody":** o E do "some" não é dito (`mute`). O U de "move" é pequeno de verdade: não é defeito. **Duas Mandys no mesmo quadro:** a segunda é desenhada antes e guardada como luz, não como imagem pronta (`doubles.js`); ela convence porque fala meio tempo depois e o laço do chapéu está do outro lado. Num espelho, metade do tamanho basta |
| As seis do filme FOURTEEN FILES (`../fourteen-files/acting.py`) | `g1` lê o vidro embaixo, sobe os olhos e acha você; olha de novo para ele em "look what happened" e volta no "Let me show you"; `g2` ergue o rosto pelos fios até arregalar os olhos, e aí os aperta; `g3` passa os olhos por tudo o que está na mesa antes de olhar para você; `g4` os fogos, você, e dois dedos na aba; `g5` lê "nothing under that name" na tela, e o "Yet" é para você, com a piscada; `g6` é **um laço sem fala, de cabeça baixa, olhando a mesa**, para ela aparecer atrás de qualquer cena | Voz (menos `g6`) | OK. O `sync.py` acusa o silêncio depois de duas frases: numa a próxima começa 0,2 s depois, na outra a cena corta 0,1 s depois da última palavra | **Mandy ao fundo quase de graça:** 144 quadros dela desenhados uma vez como luz (`watch.js`), tocados de ida e volta numa placa atrás da mesa; cada quadro do filme custa 4 a 14 s, e não 35. Lendo uma tela, o olho desce antes da cabeça e volta antes da fala |
| `m1` (3,9 s) e `m2` (3,1 s) | As duas falas de prova da boca, no enquadramento dos filmes: "Low lights, slow bass, nothing to worry about." e "You don't have to run.", com a mesma atuação do `f1` e do `f14` | Voz | OK | Toda fala de um filme novo é posta ao lado destas duas. A mandíbula que flui deixa a pessoa olhar para os olhos dela, e não para a boca |
| Os 17 gestos (`gestures.js`, `office.js`) | Os do site e os três dos filmes, por cima de qualquer tomada: `of=wag@1.9,tie@8.6` no teste | — | Fechada | O braço nasce na pose da manga pendurada, senão o ombro dá um salto no quadro em que ele aparece. O gesto que passava do alcance do pulso só foi achado medindo os 17 quadro a quadro |

**Trejeitos da Mandy antiga:** o roteiro dos 37 clipes do site (cabeça, olhos, rosto, cada um com a sua hora) está no `acting.py` de `out/mandy-site/` (branch `claude/stoic-ramanujan-l9nbma`). Animação refeita aqui parte de lá, descontando a frieza que o rosto novo já tem no repouso (`COLD`: a cabeça já está 2,5° mais baixa).

**Toda fala passa pelo `python3 sync.py` antes de seguir.** Ele lê os rostos já desenhados e confere, letra por letra: aberta em cada vogal, fechada em M, B e P, parada antes e depois da fala, e **fechada sempre que ela não diz nada**, também nas animações sem fala. Reprova quando a voz sai 0,15 s do lugar (testado para os dois lados) quando a boca não abre e quando os lábios se separam sem fala (foi assim que pegou a boca entreaberta depois da piscada). Serve para qualquer fala nova em inglês. **Em português também** (28/12): `align.py` ouve as letras das duas línguas, e a boca da página passa pelo mesmo teste (`site/lips.py judge`).

## Refazer (tudo sem placa de vídeo)
1. `PART=face bash setup.sh PASTA; PART=js bash setup.sh PASTA; source PASTA/env.sh` (~3 GB).
2. Sobretudo: `uv venv -p 3.13 v; uv pip install -p v bpy numpy scipy scikit-image; for p in overcoat overcoat_front roll pack; do v/bin/python wardrobe.py $p; done` (~1 min 30; o molde e a costura, sem o pano cair de novo, `overcoat_front` e `pack`: 8 s).
3. `python3 base.py` (a foto ampliada, o relevo, `marks.json`).
4. **Bancada, imagem parada:** `python3 bench.py rest cold` e `node shots.js SAIDA '{"k":"cold","v":"face"}'`. `k` = expressão (`KEYS` no `bench.py`), `v` = câmera e `l` = luz (`bench.js`; `red` e `side` acendem uma luz só; `eye` olha do ponto da luz). ~10 s por imagem.
   **A pele:** `python3 skin.py map` uma vez (~10 s, precisa da pose `rest`). As grades saem junto com as poses, sozinhas; à mão, `BENCH=PASTA python3 skin.py grid`.
5. **Medir:** `node shots.js SAIDA '{"k":"rest","v":"face","l":"flat","sp":0,"n":"flat"}'` e `python3 measure.py SAIDA/flat.jpg`.
   **Medir o vermelho na pele:** as fotos `POSE_flat` e `POSE_red` de cada pose (o comando está no `red.py`; ~35 s para nove poses, com `SC=.4 N=3`) e `python3 red.py SAIDA cold k_left …`.
   **Medir a pele:** as fotos `POSE_a` e `POSE_b` de cada pose (o comando está no `skinlook.py`) e `python3 skinlook.py SAIDA cold m_scan …`. Reprova com chuvisco acima de 0,6 ou cor acima de 4,5 (o tom da antiga tem mais cor do escuro ao claro que a pele pálida de antes, que era medida contra 2,5).
   **Medir o tom da pele:** `python3 skintone.py [PASTA]` (na hora; contra os clipes da Mandy antiga). Nas fotos de medir (`sp` 0) a bancada usa a pele sem o tom (`sk` 1 liga).
   **Medir o casaco:** `python3 coatlook.py SAIDA draw` (~1 min: desenha as onze fotos e julga). Reprova se o pano deixa de ser preto, se o contorno ou o miolo somem, ou se aparece malha por trás. Na bancada, `to` e `fov` apontam a câmera para qualquer lugar e `only` pinta uma peça só.
   **Medir os olhos:** `python3 eyelook.py SAIDA draw` (~40 s: o brilho, o branco e a cor) e `python3 eyelook.py takes` (na hora: a íris contra as pálpebras em cada tomada). A íris é achada sozinha no fim do `faces.sh` e do `bench.py`; à mão, `python3 globe.py` (segundos). Na bancada, `near` põe uma câmera de filme em qualquer ponto e `lp` muda a lâmpada de lugar.
   **Medir o cabelo:** `python3 hairlook.py SAIDA draw` (~30 s). Reprova se deixa de ser preto, se as mechas somem, se a borda do rosto vira um corte, se aparece pele por trás ou se a franja fecha. No teste de movimento, `turn=TOMADA&th=6.8&ty=-.55` faz a câmera dar a volta na cabeça.
   **Medir os reflexos:** `python3 roomlook.py SAIDA draw` (~40 s). Reprova se o brilho dos lábios ou a janela no relógio não seguem a lâmpada, ou se continuam com ela apagada. Na bancada, `rm` diz quanto da sala ela espelha (0 = o clarão de antes), `ball` põe uma bola de cromo para ver a sala inteira, `bg` e `rb` mostram a sala atrás dela e o quanto está fora de foco; no teste, `rm`, `bg=scan,brow` e `bk`.
   **Os clipes da página:** com `NXV_WORK` numa pasta só deles e `SITE_OV` numa pasta dentro dela, `python3 site/acting.py takes`, `gen CLIPE… i 4` (quatro mãos), `tex`, `poses`; `OVER=$SITE_OV node site/loop.js CLIPE x 40` (uma prova) e `node site/loop.js CLIPE 0/1 3` (o clipe inteiro, ~1,5 h os 42 em quatro mãos); `python3 site/noir.py` (os arquivos; `KEEP=1` continua de onde parou), `python3 site/lips.py hear, shapes, track, write, judge` (a boca; o `track` leva 2 min), `OUT=PASTA node site/live.js pc 1440 900 mvforce` (ela falando na página, só nesta máquina: a boca aparece? ~30 s) e `python3 site/reel.py SAIDA.mp4 brim coin …` (hoje e nova, lado a lado).
   **Medir o tecido:** `node clothlook.js` (~25 s, sem desenhar nada; `DR=0` julga o casaco rígido). Reprova se a gola não acompanha a cabeça, se o pano salta, se uma costura abre ou se o ombro não sobe com o braço. Na bancada, `dr` 0 prende o pano, `dk` diz quanto ele se mexe e `wk` 0 tira as dobras do rosto.
   **Medir as mãos:** `python3 handlook.py SAIDA draw` (~40 s). Reprova se faltar dedo, se um osso esticar, se o pulso dobrar além do que dobra ou se o cotovelo saltar. Na bancada, `hand` mostra uma mão sozinha (`rot`, `kind`, `nude`) e `of` com `u_` para um gesto num instante.
6. **Bancada, movimento:** `STEP=2 bash faces.sh` (a tomada `x1` do `acting.py`, ~5 min; não rodar outra coisa de rosto junto, a memória não dá), `python3 sync.py` e `FULL=1 FPS=30 SC=.5 node test-rec.js ord=x1 0 7 teste.mp4 6` (6 amostras: com 3 o cabelo cintila; em pedaços de ~40 quadros, 4 por vez, ~16 min para os 16,8 s) (ou `ord=scan`, `ord=brow`). De perto: `ord=x1&h=4.4&y=-.55` (altura e meio da imagem); `sweep=brow` leva o abajur de um lado ao outro do rosto; `turn=scan` dá a volta em torno dela, com as luzes dos lados indo junto (ali a luz vermelha passa na frente do rosto: `rs: 0` no `lights()` tira o vermelho só da pele; usar em qualquer cena em que a câmera dá a volta). O som da piscadela: `python3 wink.py "PASTA/band/sgossner/vcsl/Chordophones/Composite Chordophones/Concert Harp" piscadela.wav`.

7. **Pôster:** `pip install --target PASTA bpy opencv-python-headless` (Blender 5, Python 3.13) e `PYTHONPATH=PASTA`; `SIZE=2000x2500 node poster/dump-run.js SAIDA '{"k":"cold","near":[14.6,-0.1,-1.0],"n":"p1"}'` (`near`: distância, lado, altura; `of` e `u_`: um gesto num instante); `python3 poster/pathlight.py SAIDA/p1.json SAIDA/A.npy '{"w":1600,"h":2000,"spp":80,"lamp":[-9,4.4,12.5],"slat":0.95,"soft":0.25,"haze":0.009,"wall":13,"red":1.3}'` (provas: `w` 720 e `spp` 28, ~45 s); `python3 poster/finish.py SAIDA/A.npy SAIDA/A.png 1.12 .8`; `node poster/title.js SAIDA/A.png SAIDA/A.jpg poster`.

8. **O queixo (etapa 12).** `jaw.py [tomada …]` (~20 s para todas; roda com as poses) escreve em `jaw.bin` a linha do maxilar de cada quadro: 32 pontos, de uma têmpora à outra, tirados dos 203 pontos do rosto, sem o tremor deles, e afinados em direção ao queixo (`SLIM`), em torno da linha do queixo à raiz do nariz. O lado que está virado para trás afina menos: ali a linha é o contorno da bochecha, não o maxilar.
   No `mandy.js`, `inside()` diz quão dentro do rosto cada ponto está; a pele acaba na linha e vira para a sombra ao chegar nela. `JF` = largura da virada, quanto o lado escurece, a sombra embaixo do lábio (`jf=` no endereço para provar). **Aprendido:** `pow()` de número negativo no shader some calado; nunca elevar uma distância com sinal.
   **Só o queixo nos clipes já gravados:** `python3 site/jawbox.py` (onde está a metade de baixo do rosto), `node site/loop.js NOME jaw 4` (desenha só essa janela, ~4 s por quadro) e `python3 site/jawfix.py` (assenta no clipe; guarda o quadro de antes em `.oldjaw`). Depois `site/noir.py`, `site/lips.py track` e `write`, `site/install.py PASTA/noir` e o build.
   **Na página,** `lips.py write` mede quanto o queixo desce com cada uma das 90 formas (`drops`), e o `mandy_files_lips.js` puxa a borda de baixo do rosto do clipe esse tanto, com o pescoço cedendo embaixo.
9. **As cenas da abertura (etapa 13), em `opening/`.** `acting.py` (as duas atuações, `open` e `match`), `shots.js` e `shot.js` (`node opening/shot.js open 0/4 8 'n=8'`; `FROM=`, `TO=`, `BIG=`). A luz tem tamanho de verdade: `area.js` reparte as amostras de cada quadro por uma lâmpada redonda, uma luz baixa com sombra própria e o ar em volta, então a sombra é nítida perto de quem a faz e se abre longe.
   A chama do fósforo é uma luz pequena e alta que perde força com a distância (`fall`), treme, e aparece como chama nos olhos (`wick` no `eye.js`). O filme é montado em `../mandy-intro/`.

Regra de trabalho: uma mudança por vez, sempre com a mesma câmera, pose e luz, e o antes e o depois lado a lado. Cenários, robôs e música dos filmes continuam em `../strings-attached/`; para um filme novo, juntar as cenas de lá com esta Mandy.

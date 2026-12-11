# MODELOS DE REFERÊNCIA (15/11): 18 TikToks avaliados pelo Code a pedido do usuário
Arquivos: extrair\_trabalho\refs16\rNN.mp4, info em rNN.info.json, folha (32 quadros) em folha_rNN.jpg.
r05 (ZSpbx95WX) NÃO baixou: post com restrição de idade, precisa de login (cookies).
Os nomes de script abaixo são PROVISÓRIOS; o usuário define o nome final (como fez com PADRÃO, DESENHO e CARTOONS).

## RESUMO (atualizado com as 3 levas: 45 links, 43 baixados; r05 e r23 pedem login; r31 e r32 são o MESMO vídeo)
MAPAS (8 famílias, 30 vídeos):
- M1 coroplético / regiões / lista de países: r01 r29 r36 r42
- M2 rotas e distâncias: r06
- M3 mapa-notícia: r09 r10 r11 r12 r33 r39
- M4 mapa histórico com mascotes: r02 r07 r24 r26 r28
- M5 GPS de bairro (satélite de rua): r19 r20 r21
- M6 globo documentário / relevo: r25 r30 r31 r35 r38 r43
- M7 comparação de tamanho: r37 r44
- M8 mapa 3D cinematográfico "E se X virasse país": r34 r41 (r41 = 2,2 mi de views, o maior de todos)
DESENHO (4 famílias, 14 vídeos):
- D1 cenário hipotético flat: r03 r04
- D2 bonecos 3D: r08 r45 (r45 = 1,5 mi)
- D3 "E se..." dia a dia flat: r13 r14 r15 r16 r17 r18 r27 r40
- CARTOONS (ilustração IA): ref2 r22 (mesmo canal soberania.viva). JÁ É SCRIPT: cartoons.py. Piloto no PDA.
Prioridade do Code: D3 e M3 (mais vídeos, fórmula fixa, nosso nicho), M5 (pedido do usuário p/ RJ e facções) e M8 (maior audiência).

---------------------------------------------------------------------------------------------------
## MAPAS

### M1: MAPA ELEITORAL COROPLÉTICO (r01 descobrindoomundo31, 1,2 mi views, 64 s): "Mapa do 2º turno"
Como é feito: mapa de satélite real do Brasil (textura tipo Blue Marble) com os estados pintados de vermelho/azul conforme o vencedor.
A câmera é UMA tomada contínua, sem cortes, que dá zoom e pan por região conforme a narração (Nordeste, Centro-Oeste, MG).
O estado citado ganha contorno amarelo brilhante; estrela amarela marca o destaque (Piauí); o percentual aparece grande no meio do estado.
Card com foto do candidato e o % (Lula 51,79% x Flávio 48,21%). Legenda pequena centralizada (2 a 3 palavras) e marca d'água do canal.
Script de como fazer (provisório mapa_eleitoral): Remotion + d3-geo (já temos no MapaViagem) com GeoJSON dos estados do IBGE e textura de satélite de fundo.
Entrada = JSON {estado: cor, %} + transcrição whisper; cada estado citado na fala gera um keyframe de câmera (zoom no bbox do estado) + contorno + número.
Fotos de candidato saem do banco (_fotos) em card com nome. Fraco: legenda pequena demais e só 1 tipo de cena (cansa).

### M2: MAPA SATÉLITE COM ROTAS E DISTÂNCIAS (r06 rotageografica, 213 mil, 65 s): "Cidade mais perto de outras capitais"
Como é feito: satélite do Norte; pino com "??" na cidade misteriosa; linhas finas amarelas da cidade até cada capital, com rótulo "1.155 km" que cresce junto da linha.
Zoom real em imagem de satélite (vê a mata e a cidade); emojis de reação (😳 🤨); a bandeira do estado preenche o contorno.
Fecha com drone real da capital (Belém), luz vazada (light leak) na transição e CTA "Segue a Rota Geográfica".
Script de como fazer (provisório mapa_rota): MapaViagem + camada de "linhas com distância" (geoDistance do d3 dá o km real) + pinos + emoji PNG.
Tile de satélite em zoom alto (Esri World Imagery) para o mergulho na cidade; b-roll de drone do banco no final. Fraco: legenda minúscula e ritmo lento.

### M3: MAPA-NOTÍCIA ANIMADO (r09 r10 r11 r12 anima.mapas8, 0,5 a 1,7 mi, 60 s exatos): Flávio fugiu, terras raras, avião de Maduro, terremoto
Como é feito: globo/satélite com câmera voando sem parar (sem corte seco; tudo é movimento de câmera).
Os países são preenchidos com a BANDEIRA tremulando (EUA, Brasil, China, Venezuela) e o estado-alvo fica vermelho com brilho.
Personagem real recortado dentro de um CÍRCULO ou OCTÓGONO com faixa amarela do nome ("DONALD TRUMP", "FLÁVIO BOLSONARO").
Ícones 3D: avião que percorre a rota pontilhada, caixa "TERRAS RARAS", maço de dinheiro "130 MILHÕES lavagem de dinheiro", escudo da PF, passaporte, ✔ verde e ✘ vermelho.
Pinos com rótulo amarelo (Washington, Flórida, Porto Rico), números gigantes verdes (30%, 100%), ondas concêntricas de terremoto, sirene "ALERTA".
Gancho = pergunta em texto enorme branco ("POR QUE ELE FUGIU?", "O QUE ESSE AVIÃO VEIO FAZER DENTRO DO BRASIL?"). Não tem legenda corrida, só palavra-chave.
Script de como fazer (provisório mapa_noticia): é o MapaViagem evoluído. Faltam: (1) textura de bandeira com ondulação dentro do país (SVG pattern + displacement),
(2) cutout de pessoa em octógono com nome (rembg já usamos; foto do banco), (3) biblioteca de ícones (avião, caixa, dinheiro, PF, passaporte, ✔/✘, sirene),
(4) rota pontilhada com objeto andando, (5) ondas concêntricas. Plano por cena: {t, lugar, zoom, bandeira, pessoa, icone, texto}, montado da transcrição.
Serve direto para o nosso áudio de terceiros de notícia política. Fraco: cortes de câmera às vezes muito rápidos e ícone sem legenda.

### M4: MAPA HISTÓRICO COM MASCOTES (r02 historianaooficial 528 mil, 62 s; r07 tabuleiro_da_historia 316 mil, 129 s)
Como é feito: satélite + contornos dos estados preenchidos com a bandeira (Goiás, Piauí). O estado vira MASCOTE com rosto (triângulo de Minas bravo/feliz).
Personagens chibi (vaqueiros, Major Fidié, Dom João VI) em PNG sobre o mapa; ano no canto superior esquerdo em dourado itálico (1748, 1816, 1952, 2022).
Cards de documento (alvará, "Protesto de Goiás"), ranking em caixa escura (1. Belo Horizonte 2. Uberlândia), foto antiga em moldura.
O r07 troca o mapa por um TABULEIRO ilustrado (sertão com trincheira, sol gigante, tropas andando) para a batalha.
Legenda de 2 palavras em Impact branco com 1 palavra amarela. Ritmo ~2 s por troca de elemento.
Script de como fazer (provisório mapa_historia): MapaViagem + mascotes/personagens gerados no CARTOONS (FLUX, fundo removido com rembg) colados no mapa,
com etiqueta de ano e cards de documento em Remotion. Tema para nós: história política (golpe de 64, Constituição, eleições antigas).

### M5: MAPA GPS / SATÉLITE DE BAIRRO (r19 r20 r21 mundocarioca, 39 a 295 mil): Penha, Santíssimo, Bangu. USUÁRIO: "excelente para modelos meus"
Como é feito: satélite real em zoom de rua (tipo Google), escurecido; bairro com contorno NEON (amarelo/ciano/rosa) e preenchimento translúcido;
etiquetas coloridas com o nome; pino vermelho em ponto (igreja, mercado); rua destacada em laranja; cantos de mira (HUD), escala "500 m",
coordenadas lat/lon embaixo à esquerda e crédito do satélite à direita. Mapa vetorial escuro (azul-marinho) com o bairro em amarelo para mostrar a cidade toda.
Entre os mapas: cartões pretos/dourados com números gigantes ("43,0°C", "+246 CRIANÇAS", "1673"), calendário, ficha "CADASTRO DE RUAS", recorte de jornal,
foto real com crédito CC, esquema de linha de trem, confronto "1894 x 1895". Legenda Impact com 1 palavra amarela. CTA "SEGUE O MUNDO CARIOCA".
DÁ PRA CODAR (prova feita: extrair\_trabalho\refs16\prova_gps_penha.jpg): tiles Esri World Imagery + limites de bairro do OpenStreetMap (Overpass, admin_level 10)
+ projeção Web Mercator + brilho neon + HUD com escala e coordenadas calculadas. Falta: juntar os trechos do contorno num anel só (a prova saiu com triângulos),
zoom animado (mosaico em 2 ou 3 níveis), etiqueta/pino/rua animados e os cartões de número. Provisório: mapa_gps. Serve pra qualquer cidade/bairro/endereço do Brasil.

---------------------------------------------------------------------------------------------------
## DESENHO

### D1: CENÁRIO HIPOTÉTICO FLAT (r03 268 s e r04 285 s acontecimentosnewssm, 1,0 e 1,7 mi views): "E se o Bolsonaro tivesse sido reeleito / E se o Flávio fosse presidente"
Como é feito: desenho vetorial chapado (flat). O presidente é um boneco simples com faixa presidencial, sempre o mesmo. Fundo verde com raios (sunburst).
Selo vermelho fixo "CENÁRIO HIPOTÉTICO" no canto superior direito e calendário do ANO no canto superior esquerdo (2023, 2024 … 2030), que avança com a história.
Cada promessa do plano de governo vira uma cena: plenário em semicírculo de bolinhas que vão pintando de azul, gráfico de barras, documento "APROVADA",
carteira com dinheiro, porto, padaria, floresta, celular com extrato. Números grandes amarelos ("+R$ 53 BI", "2025").
Fecha com celular mostrando enquete ("O QUE MUDAR PRIMEIRO? ECONOMIA / SEGURANÇA / MEIO AMBIENTE"). Legenda branca com 1 palavra amarela.
Vídeo LONGO (4 a 5 min) e mesmo assim passou de 1 mi: o formato "e se" segura a pessoa.
Script de como fazer: é o nosso DESENHO (Desenho.tsx) + 3 peças novas: selo fixo, calendário de ano e plenário que pinta. O roteiro sai do plano de governo.

### D2: SIMULAÇÃO 3D COM PLACAR (r08 simulacao3d, 282 mil, 111 s): "Jones criticou o ajuste do Lula"
Como é feito: bonecos 3D de brinquedo (low-poly/argila) de Lula, Jones Manoel, Lindbergh, Janones. Cenário 3D simples (Brasília ao fundo).
PLACAR fixo no topo "ESQUERDA RADICAL 3 x 3 GOVERNO" e cada argumento é um round com título em tarja preta ("ESQUERDA 1: A PROMESSA", "GOVERNO 2: A CONTA VAI PRA CIMA").
Fundo muda de cor conforme o lado (vermelho = esquerda, azul/verde = governo). Legenda palavra por palavra com destaque amarelo.
Fecha "QUEM TÁ CERTO? COMENTA". Formato de debate; gera muito comentário.
Script de como fazer (provisório placar): imagens dos bonecos 3D geradas no FLUX ("3D clay toy figure of …") + placar e tarjas em Remotion,
com câmera lenta sobre a imagem (Ken Burns). O placar sobe quando a narração muda de lado.

### D3: "E SE…" DIA A DIA (eu.tutty: r13 188 mil, r14 569 mil, r15 154 mil, r16 806 mil, r17 1,2 mi, r18 132 mil; 68 a 84 s)
Temas: gin de 10 reais para cada brasileiro, Sul vira país, Nordeste vira país, EUA invadem o Brasil, presidente vira ditador, Brasil com 2 presidentes.
Como é feito: desenho vetorial flat estilo cartilha (bonecos de cabeça redonda, olhos grandes). Fórmula FIXA:
1) gancho "SE O SUL…" com mapa e a região saltando do Brasil com bandeira nova;
2) "DIA 1, DIA 2 … DIA 7" em pílula verde + pontinhos de progresso no canto superior esquerdo;
3) cada dia = 1 consequência curta com fundo sunburst colorido (verde, azul, vermelho, roxo), número grande (R$ 100 em grade de moedas, "54 MILHÕES"),
   comparação lado a lado (Novo país x Chile, Austrália) e carimbo vermelho ("PERDEU A NEVE!", "VIAGEM INTERNACIONAL", "CRIME!");
4) "SURPRESA!" com caixa de presente; 5) moral "SEPARADOS mais fracos / JUNTOS muito mais forte";
6) pergunta final "DO QUE O BRASIL SENTIRIA FALTA?" com ícones + botão "SEGUINDO" com mãozinha + "SEGUE PRA VER PARTE 2".
Legenda de 3 palavras no MEIO da tela, Impact branco com 1 palavra amarela ou vermelha. Troca de cena a cada 3 a 5 s, sem efeito pesado.
Script de como fazer (provisório e_se): extensão do DESENHO (Desenho.tsx já tem bonecos, carimbo, legenda Impact e mapa).
Faltam: pílula de DIA + progresso, fundo sunburst, grade de moedas/pessoas, região do mapa que se separa com bandeira nova, caixa SURPRESA, cartela PARTE 2.
O plano é uma lista de "dias" (texto, número, carimbo, cena) que o Code escreve da transcrição. É o modelo mais fácil de produzir em lote.

---------------------------------------------------------------------------------------------------
## OBSERVAÇÕES
- Todos usam narração própria do canal. Para nós (regra: só áudio de terceiros, do jeito que vem), o formato vale com áudio de terceiros do mesmo tipo.
- Os que passam de 1 mi: r01, r03, r04, r09, r11, r12, r17 (mapa-notícia, "e se", hipotético). Os de curiosidade geográfica pura ficam em 150 a 550 mil.
- Defeitos comuns que NÃO devemos copiar: legenda minúscula (r01, r06), quadro vazio, glitch exagerado (ref2).

---------------------------------------------------------------------------------------------------
## FAMÍLIAS NOVAS (2ª e 3ª levas de links, 15/11)

### M6: GLOBO DOCUMENTÁRIO / RELEVO (r25 r31 issovirouhistoria 42 a 95 mil; r30 r35 r43 chartmaps 32 a 286 mil; r38 atlassecretobr 189 mil)
Como é feito: globo 3D de satélite sobre fundo azul-escuro, câmera orbitando devagar e mergulhando no país. Países pintados de cor chapada (r25, r31) ou com a bandeira (r30).
Ano grande em fonte fina ("1942", "1953"), ícones 3D pequenos (barris de petróleo, navios, soldados, lingotes), rede de rios desenhada (r31), setas de vento em ciano (r43),
card de foto histórica com nome (Vargas, r30), floresta 3D sobre a Amazônia (r43), relevo 3D com régua de altitude e avião (r38).
Legenda de 3 a 4 palavras em caixa escura embaixo, com as palavras ainda não ditas em cinza (r30 r35 r43) ou 1 palavra amarela (r25 r31).
Script de como fazer (provisório globo): Remotion + d3-geo geoOrthographic (já usamos no IntroGlobo) com textura de satélite, países do GeoJSON pintados,
ícones PNG, linha de rota e ano. Relevo 3D de verdade pede three.js; dá pra começar sem ele. Tema nosso: geopolítica (EUA, China, Rússia, guerra).

### M7: COMPARAÇÃO DE TAMANHO (r37 arquivooculto 73 mil, 49 s; r44 zoomnomaps 124 mil, 40 s)
Como é feito: o contorno do Brasil (verde) é ARRASTADO sobre outros países/continentes no satélite para comparar o tamanho (r37);
ou os países viram mascotes com rostinho e vão ENCAIXANDO dentro do Brasil, com contador no topo ("27 PAÍSES", "54") e selo ("CABE FÁCIL ✓", "SOBRA METADE!") (r44).
Script de como fazer (provisório cabe): d3-geo permite reprojetar o contorno de um país em outro lugar mantendo a área real (rotação da projeção),
contador animado e selos em Remotion. Vídeo curto (40 a 50 s): para nós teria de passar de 61 s.

### M8: MAPA 3D CINEMATOGRÁFICO "E SE X VIRASSE PAÍS" (r34 RJ 160 mil, 112 s; r41 SP 2,2 MILHÕES, 126 s; corpoem3d)
Como é feito: render 3D realista (tipo Blender). O estado aparece em relevo extrudado e iluminado sobre o mapa do Brasil; cenas 3D de objetos
(aduana na Dutra com fila de caminhões, pedágio do porto, navio de contêiner, usina de Angra, plataforma de embarque, balança RJ x Grécia, contrato de dívida, mapa antigo em mesa).
Tipografia elegante serifada: rótulo pequeno em caixa-alta + NÚMERO grande no topo ("16.055.174", "US$ 129 bi", "R$ 871 bi/ano", "# 23").
Legenda serifada itálica pequena embaixo. Fecha com pergunta ("O Brasil aguentaria sem São Paulo, ou São Paulo aguentaria sem o Brasil?").
Script de como fazer (provisório e_se_pais): cenas 3D geradas no FLUX ("cinematic 3D render of a customs checkpoint on a highway…") com câmera lenta por cima,
estado extrudado em three.js dentro do Remotion (@remotion/three + ExtrudeGeometry do GeoJSON) ou imagem FLUX do relevo, e os números por cima em fonte serifada.
É o formato de maior audiência da lista. O roteiro é uma lista de números (população, PIB, imposto, energia) do estado.

### Encaixe dos demais links novos nas famílias já descritas
- CARTOONS: r22 (soberania.viva2, deportados, 50 mil). Mesmo canal e mesma receita da ref2.
- M1: r29 (ENEM nota mil por região, números dentro de cada estado), r36 (África por regiões em cor chapada com nomes gigantes),
  r42 (mapa flat minimalista, países em verde/amarelo/vermelho e etiquetas de papel rasgado: "5 anos de residência").
- M3: r33 (B-2 no Ceará: mapa claro com seta de rota, avião 3D visto de cima sobre a plantação, tela de radar),
  r39 (Tsar Bomba: URSS em vermelho + apresentador mascote espartano fixo embaixo).
- M4: r24 (Uruguai já foi do Brasil), r26 (Amapá x França, com placar "1 x 0"), r28 (Ilha da Trindade em mapa de papel antigo com letra manuscrita).
- D2: r45 (apagão dia 17/11, boneco 3D de cabeça redonda em cenários 3D, 1,5 mi de views).
- D3: r27 (guerra EUA x China, DIA 1 a DIA 8), r40 (e se as temperaturas das regiões mudassem, flat sem contador de dia).

## ÍNDICE rNN -> link (vt.tiktok.com/<código>/) -> família
r01 ZSpbxkYXR M1 | r02 ZSpbxHvXW M4 | r03 ZSpbxAbHa D1 | r04 ZSpbxfwV1 D1 | r05 ZSpbx95WX NÃO BAIXOU (login) | r06 ZSpbxCk4X M2 | r07 ZSpbxv4Ds M4 | r08 ZSpbQ1HoW D2
r09 ZSpbxGLHL M3 | r10 ZSpbQRRQv M3 | r11 ZSpbxn5Jn M3 | r12 ZSpbxWLmG M3 | r13 ZSpbQJ2uL D3 | r14 ZSpbxWVn5 D3 | r15 ZSpbxsfvA D3 | r16 ZSpbxK89v D3
r17 ZSpbQfGU2 D3 | r18 ZSpbQUfvq D3 | r19 ZSpbQre5K M5 | r20 ZSpbQU67c M5 | r21 ZSpbQxG19 M5 | r22 ZSpbCBy4A CARTOONS | r23 ZSpbC8cGC NÃO BAIXOU (login)
r24 ZSpbCFmFU M4 | r25 ZSpbCLnj8 M6 | r26 ZSpbCNhe2 M4 | r27 ZSpbCpFus D3 | r28 ZSpbCc2tX M4 | r29 ZSpbCTV6Y M1 | r30 ZSpbCCVJ8 M6 | r31 ZSpbC7Eer M6
r32 ZSpbXJfb5 M6 (igual ao r31) | r33 ZSpbXAarL M3 | r34 ZSpbXeCaT M8 | r35 ZSpbXfNYD M6 | r36 ZSpbX7676 M1 | r37 ZSpbXPuPp M7 | r38 ZSpbXVvD3 M6
r39 ZSpbXXVx4 M3 | r40 ZSpbXGQfx D3 | r41 ZSpbX7j6q M8 | r42 ZSpbXn8oh M1 | r43 ZSpbXCSV8 M6 | r44 ZSpbXb6rE M7 | r45 ZSpbXu88M D2
ref2 ZSpbuEm2X CARTOONS (piloto feito) | vaquinha ZSpqyhVVD DESENHO (piloto feito)
Tiras de 10 quadros de r22 a r45: extrair\_trabalho\refs16\pagina_1.jpg a pagina_4.jpg.

### M9: MAPA-HISTORIA "POR QUE X" (r46 coordinateslost, 288 mil views, 20 mil likes, 63 s; link do usuario 15/11): "Por que todas as capitais do Nordeste estao no litoral, menos o Piaui?"
Como e feito: abre em satelite (Blue Marble) do Nordeste, regiao azul e o estado em vermelho, contorno ciano brilhante nas capitais do litoral; ZOOM continuo para o estado e TROCA para mapa de relevo bege (fundo cinza-verde acima) com o estado vermelho + sigla grande "PI".
Camadas por fala: anos grandes em cima (1758, 1850, 1851, 1852, data 16-08-1852), predio-icone + rotulo (Oeiras, Parnaiba, Teresina), SETAS creme de expansao, rio ciano brilhante com BARQUINHOS animados e setas amarelas de fluxo, pino azul com pulso, linha tracejada entre capital velha e nova, medalhao redondo com retrato (J. A. Saraiva). Cena final azul "blueprint" com grade: bonequinhos de palito construindo, planta amarela e foto da cidade.
Legenda: 2 palavras, pequena, centro-baixo. Cortes por assunto, camera sempre em movimento.
Como fazer (provisorio mapa_historia): MapaViagem/ESe (Remotion + d3-geo + br_estados.json) + basemap satelite e relevo; rotas/rios em GeoJSON animados; icones (predio, barco, pino) e medalhao com foto do banco; cena blueprint com bonecos do Desenho.tsx. Entrada = plano JSON (ano, lugar, camera, camadas) escrito a mao ou pela API (Opus) a partir da transcricao.

### M10: "E SE..." MAPA ALTERNATIVO DE GUERRA/INVASAO (r47-r56, todos @mapaalternativo, 60 s, 64 mil a 1 MILHAO de views; os MELHORES "E se" segundo o usuario, 15/11)
Links no LINKS_REFERENCIA.txt (r49 e r50 sao o mesmo "Trump toma a Amazonia"; r51/r52 tambem repetidos). Temas: Trump invade o Brasil (616 mil), EUA em colapso, Trump toma a Amazonia (1 mi), Argentina conquista a America do Sul, Brasil em colapso, EUA invadem o Brasil, Brasil x Mexico trocam de lugar, Paraguai ataca todos.
Como e feito (folha r49): mapa fisico (relevo + oceano azul) em pe, camera EM MOVIMENTO por America/continentes; paises preenchidos com a BANDEIRA (EUA, Brasil, Argentina); territorio conquistado vira VERMELHO (mancha que se espalha); soldadinhos em bolinha com a bandeira do invasor (pares/grupos) que andam pelo mapa; cartao-retrato recortado hexagonal com tarja amarela "DONALD TRUMP"/"LULA"; ilustracoes IA (indigenas guerreiros) aparecem na reacao; Amazonia como textura de floresta; cortes por fase da "guerra" ate o desfecho. Sem legenda grande; narracao e o motor (formato E SE + simulacao).
Como fazer: junta o E SE (e_se.py/ESe.tsx, mapa por estado) com mapa-mundi fisico + bandeiras recortadas por pais (GeoJSON) + sprites de soldado + mancha vermelha animada (mascara que cresce) + cartoes de personagem do banco (cutout) ; entrada = plano JSON por fase (pais, bandeira, avanço, camera). Candidato a MODELO PRIORITARIO junto com D3.

## >>> REFERENCIA MAXIMA DO USUARIO (15/11): canal @felipe.dantasf (TikTok) - "quando eu tiver meus brutos quero meus videos IGUAIS a esse canal" <<<
Baixados 4 (extrair\_trabalho\refs_felipe\f01-f04 + folha_fNN.jpg + LINKS_FELIPE.txt; 125-178 s, 19 mil a 343 mil views). Perfil nao lista por yt-dlp: pegar links pelo Chrome (a[href*="/video/"]).
Estilo (folha f02 "CEO da Nvidia"): apresentador em plano proximo (camisa preta, fundo gamer) alternado com B-ROLL/FOTO/PRINT de noticia; tarja vermelha com NOME na pessoa ("Jensen Huang", "Felipe Dantas"); fundos de texto elegante serifado ("verdade sombria") com particulas; "buraco de fechadura" e vinheta forte vermelha/ciano de suspense; prints de jornal (NBC, CNBC, CNN, Nvidia Newsroom) com TRECHO AMARELO destacado, em mesa de madeira; cards de foto com data/fonte ("DESDE 1985 / CNN 08/11/2026"); recortes picture-in-picture; color grading forte (vermelho/ciano/P&B) por clima; texto-pergunta no fim. Duracao 2-3 min.
OBS: algumas escolhas (P&B, vinheta forte) conflitam com as regras de hoje do usuario para o nosso canal; confirmar com ele quais copiar quando chegarem os brutos. Plano: analisar mais videos dele + montar a skill "bruto -> video" (corte de silencio, legenda, B-roll por trecho, tarjas, prints) a partir dos brutos do usuario.

## 15/11 noite: DOIS MODELOS DE MAPA DISTINTOS (usuario corrigiu)
- MODELO GPS (M5): satelite que PERCORRE os lugares falados (camera voa, contorno neon, etiqueta). Script: ferramentas\mapa_gps.py. Ref: mundocarioca r19-r21. Usado em facções/seguranca publica (mapa de faccoes do usuario vai por cima).
- MODELO MAPA (fotos + selos): satelite + CARTOES DE FOTO real do lugar (pin, titulo, icone) ligados ao ponto por linha, contorno colorido do municipio/estado, selos de numero (habitantes, km, altitude), rotulos coloridos no topo, rio desenhado, bandeira do estado, intro 'SUBINDO A SERRA...', final com todos os cartoes. Ref: @fatoscomfativa (extrair\_trabalho\refs3\mapa.mp4 + folha_mapa_ref.jpg; audio Espirito Santo). Script: AINDA NAO EXISTE (montar_mapas.py/MapaViagem = base); o piloto 'mapa_espirito_santo' do PDA foi feito no GPS por engano.

## 16/11 (usuario: 'mais um modelo pra copiar') r60 e r61 — analisados (folhas: extrair\_trabalho\modelo_criativo_r60.jpg / _r61.jpg; videos em extrair\_trabalho\refs16\r60_61\)
- r60 'LINHA DO TEMPO' (104 s, quase sem cortes): fundo escuro fixo; capa = titulo amarelo grande ('LULA APROVOU AJUSTE FISCAL') + foto-cartao + selo '18 DIAS DEPOIS'; pergunta-gancho ('ADIVINHA QUEM TA GRITANDO...?' com ???);
  regua vertical 'A LINHA DO TEMPO: 6 DATAS' com ?/??; cada DATA (06/10, debate, 25/10, 12/11, 13/11, 2028) entra como cartao com foto/print, carimbos ('APAGADO', 'GANHOU'), numeros grandes (2,5% -> 2%, R$ 15,8 BI), bomba;
  'O OUTRO LADO'; fim = ENQUETE 'NECESSARIO x HIPOCRISIA' + 'Comenta:' + '+ SEGUIR O PERFIL'. Legenda 1 palavra embaixo. Tudo grafico (sem take de video) = barato de scriptar (Remotion).
- r61 'RANKING / DADOS' (159 s, 0 cortes: tudo animacao): fundo = foto do Congresso desfocada escura; cartoes de deputado com foto + faixa 'NOTA 10 - 1o LUGAR'; titulo 'RANKING DOS POLITICOS';
  criterios em lista (voto, gasto, presenca, privilegios); tabela com linhas destacadas (amarelo/vermelho), posicao gigante ('559o'), barras horizontais comparando partidos, 'PREMIO E HOLOFOTE'; fim = 'SEGUE' vermelho.
- Proximo: scriptar os 2 como modelos Remotion (linha_tempo.py / ranking.py) usando o roteiro do audio; usuario ainda nao pediu prototipo.

## CURTINHOS - 2 ESTILOS DE REFERENCIA (usuario 18/11 ~18h: "dois estilos curtinhos que podem dar certo, salva como modelo")
Conta de origem: @evxcode4. Servem p/ os curtinhos das pre-monetizadas (20-35 s).
- CURTINHO-A (36 s): https://vt.tiktok.com/ZSpvVUDtk/ ("Kim Kataguiri foi o UNICO deputado a votar contra o projeto que prote...")
- CURTINHO-B (45 s): https://vt.tiktok.com/ZSpvVaNL5/ ("Por que a esquerda votou CONTRA aumentar a pena de furto e roubo?")
Status: so link + titulo/duracao salvos; ainda NAO analisados quadro a quadro nem baixados (nao ha script do estilo). Proximo passo do Frente: baixar, extrair ritmo/estrutura/legenda e criar script de curtinho; informar nota de dificuldade ao usuario. B passa de 35 s (limite do curtinho).

## >>> MODELO CAMPEAO ATUAL (usuario 18/11 noite): PILOTO FLAVIO real336 = NOTA 10, "melhor video ja feito" <<<
Reproduzir ESTE padrao: montar_personagem.py real336 flavio com ANT_H=trump e CAPA_TITULO="ELES FORAM AVISADOS|E AGORA?" (intro_padrao HOOK_H: 0-2 s foto dedo do principal em cima + foto horizontal dedo do adversario embaixo com fogos + vinheta + titulo; 2-4 s cutout gigante; depois segue) + finaliza.py (DEDO=0) + audio de terceiros sem trilha. Modelo = personagem principal + adversario (nao depende de alta sincronia). Melhorias permitidas (usuario): efeitos, trilha sonora, efeitos sonoros de transicao, efeitos nos videos (Codex sugere, Frente aplica).

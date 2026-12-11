# MODELO JANELA — real418 (22/11) = "O MELHOR VIDEO FEITO ATE AGORA" (aprovado pelo usuario)

Arquivos:
- video: `modelos\modelo_JANELA_real418_MELHOR.mp4` (e PDA `JANELA_NIKOLAS_real418.mp4`)
- script congelado (copia exata do usado): `PASSAGEM_DA_FAIXA\montar_janela_MODELO_real418_22-11.py`
- log e auditoria desta montagem: `PASSAGEM_DA_FAIXA\log_janela_418.txt` e `auditoria_real418_janela.txt`
- evolucao: backups `extrair\_trabalho\montar_janela_v2..v12_bak.py`; patches v6..v13 em `extrair\_trabalho\`

Comando usado (python = venv-whisper; 1 video por vez):
`MARCA="Joao Marcelo" CAPA_TITULO="PL QUER A CAMARA|CANDIDATO PROPRIO" ferramentas\.venv-whisper\Scripts\python.exe ferramentas\montar_janela.py 418 nikolas extrair\postar\v3_real418_janela.mp4`

Semente visual = `real418` + `Joao Marcelo`: outro video ou outra conta gera identidade visual diferente; nada se repete.

## 1) ENTRADA
- Audio ORIGINAL de terceiros ja extraido (`audios\real418_orig.mp3`, bruto 84-94 s, cortado em fim de frase para ~64,7 s) + transcricao por palavra com tempo (Whisper, `extrair\_audio\real418_orig.json`). Nunca TTS, nunca trilha propria.
- Depois de usar o audio, ele e os arquivos extraidos vao para `_lixo\2026-11-22_usados_extraidos` (ordem do usuario 22/11).
- Marca = so conta MONETIZADA (o script recusa outra, exit 6). Ja usadas: Gustavo Malaco, Joao Marcelo.
- Guardas: video aprovado nao se refaz (`extrair\_aprovados_janela.txt`: real414, 416, 418; REFAZER=1 so com ordem); lock de 1 video por vez (exit 5).

## 2) BANCO POR DEMANDA (antes de montar)
- O script le a transcricao, acha pessoas citadas >=2x com <6 takes e PARA (exit 3, grava `extrair\_demanda_atacado.txt`). Tambem para se um tema de b-roll citado tem <3 clipes em `broll\<tema>`.
- Neste video: demanda de `luis_felipe` (Luis Felipe de Orleans e Braganca) e b-roll `urna`.
- Como se atende: Chrome logado no Instagram, busca `explore/search/keyword/?q=<nome sem acento>` (acento devolve vazio), JS lista os ids, depois `extrair\_trabalho\baixa_pasta.sh <pasta> <ids>` (= `ig_busca.py baixar` PORVID=1 + `pos_download.py`: conferencia de rosto, peneira max 3 por fonte, troca 1x1 so em pasta que ja existia, MIN_FICAM para a pasta nunca encolher). B-roll: `ferramentas\alimenta_broll.py <tema> <ids>` (5 s do meio, 1080x1920, sem audio).
- Takes velhos/ruins vao para `_lixo\banco_limpeza_2026-11-22` com manifesto. Nada e apagado de vez.
- Aliases do script: felipe/orleans -> luis_felipe, ferreira -> nikolas, haten -> van_hattem.
- Sem banco e sem baixar: SEGUIR=1 completa pela ordem antagonistas > aliados > associados ao tema.

## 3) ESTRUTURA DO QUADRO (1080x1920)
- Fundo PNG gerado por PIL: gradiente saturado (paleta de 7, cores fortes; nada pastel, branco ou transparente) + padrao (diag, grade, pontos, aneis, chevron, raios) em tom opaco. Neste video: padrao diag, rotulo "ULTIMA HORA", acento rosa (255,30,130).
- Elementos: cabecalho (rotulo + data, sem sobrepor + chip vermelho AO VIVO, a cor de referencia), cantos, barra de progresso, chip (ENTENDA...), ticker "ULTIMAS NOTICIAS", "EM FOCO: nomes", equalizador, brilhos + 2 opcionais sorteados (estrelas, laterais...), pilulas #PALAVRA-CHAVE ao lado do chip. Textos sobre fundo escuro em branco; formas na cor de acento.
- Cartao de video 980x1380 (X=50, Y=170) com cantos arredondados de 64 px (mascara + alphamerge).
- Marca d'agua: circulo cheio na cor de acento + anel branco + iniciais + nome da conta, canto inferior ESQUERDO.

## 4) MIDIA E RATEIO (probabilistico pela transcricao)
- Segmentos de ~2 s (31-32 por video), takes sincronizados pelo nome falado (pessoa citada = take dela). Alvos: foto 8-22%, b-roll+animacao 8-22%, resto pessoas. Real neste video: pessoas 75% | foto 12% | animacao 9% | b-roll 3% | 1 cutout.
- Foto SEMPRE com efeito (zoom crescente + pan) e sempre em "cover" (nunca achatar). Take curto: estica (>=60% da duracao) ou congela o ultimo quadro (nunca loop/emenda).
- B-roll so quando a palavra falada casa com o tema e ha clipes.
- Animacao 2D de palavra-chave com 6 estilos (aneis, barras, radar, faixa, burst, grade), sem repetir no video; texto em faixa ou com sombra. Aqui: barras DISPUTA, burst BRAGANCA, grade MONARQUIA.
- Cutout: ate 3 candidatos por slot sorteados por nota ao quadrado (nota persistida em `extrair\_cutout_scores.json`: rosto detectado com YuNet, opacidade, area, nitidez; nada e rejeitado), alfa 100% opaco, com movimento (esq/dir, diagonal, cima/baixo). So 1 na timeline, alem do gigante da abertura (usuario achou cutout excessivo).
- MESCLA com o cutout: 4 tarjas nome/cargo deslizando (nome pelo prefixo do arquivo do take) e 2 polaroids flutuantes (foto em moldura na cor de acento, inclinada). O post-it foi elogiado.

## 5) TRANSICOES E MONTAGEM
- xfade de 0,3 s com tipos UNICOS na timeline toda (lista SAFE de 42 embaralhada pela semente; aqui 31 de 31 diferentes), em grupos de 8 (evita queda do ffmpeg); depois junta os grupos, ainda sem repetir.

## 6) CAMADA FINAL (passada unica)
- Capa NO 0 s ja pronta (titulo grande em 2 linhas na cor de acento + etiqueta + legenda), embaixo (y=1100, nao cobre rosto), some em 0,6 s; a fonte reduz ate caber (nunca cortada).
- Introducao depois do 0 s: punch-in suave (1,00 -> 1,11 -> 1,00 em 1,2 s) + cutout gigante cruzando a tela, com rosto.
- Setinha SOLIDA E GROSSA (330x250, contorno branco, estilo e cor sorteados; aqui "dupla" vermelha 255,45,55), balancando, entra 10 s antes do fim em y=1460 (altura chute; usuario ainda nao indicou a linha do "seguir").
- Legenda ASS variada por video: fonte, cor, contorno, caixa, tamanho, margem, agrupamento (aqui Segoe UI 58, verde, grupos de 3).
- Audio: loudnorm -16, apad ate a duracao; sem trilha. Duracao = a do audio (aqui 64,7 s; unica falha da auditoria, meta 62-64 s).

## 7) AUDITORIA AUTOMATICA (impressa no fim; arquivo `extrair\_trabalho\auditoria_<nome>_janela.txt`)
Capa <=0,8 s | introducao | transicoes unicas | cutouts <=4 | cutout gigante com rosto | setinha nos ultimos 10 s | marca a esquerda | elementos >=9 | duracao 62-64 s. O script tambem imprime os REQUISITOS no inicio e o RATEIO REAL no fim.

## 8) REGRAS DE CONDUTA DO USUARIO QUE VALEM
Um video por vez; aprovado segue para o proximo audio; banco so por demanda; letreiro de terceiros nao e falha; nada apagado de vez (so `_lixo`); nao postar nem ligar celular sem ordem; respostas curtas; erro = avisar e registrar a correcao.

## 9) PENDENCIAS DO MODELO
Linha do "seguir" para ARROW_Y; duracao >64 s quando o audio original e longo (cortar antes, em fim de frase, <=64 s); chip URGENTE cortado, se aparecer.

- (22/11) REQUISITO: ao montar, MARCA = uma das 14 contas com template (janela_contas.json). Ver TEMPLATES_POR_CONTA_22-11.md.

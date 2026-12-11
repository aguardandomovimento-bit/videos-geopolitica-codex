# RECEITAS DOS MODELOS DE PRODUCAO (indice do VAPOR, 17/11/2026) - um script/receita por modelo
Objetivo (usuario): se o Claude, o Codex ou qualquer sessao sair do ar e outra entrar, o modo de producao continua so lendo isto. O Vapor MANTEM este indice, CRIA o script que faltar e MELHORA os existentes conforme as licoes (`ferramentas\vapor_folha.py licoes`). Python do projeto: ferramentas\.venv-whisper\Scripts\python.exe (modelos de imagem IA: ferramentas\.venv-imagem). Todo video termina no FLUXO DA FOLHA (HIERARQUIA_DO_FLUXO.md, nivel 3): folha + resumo ao usuario, sem remontar sozinho.

| Modelo | Script / comando | Entrada | Saida | Estado |
|---|---|---|---|---|
| 1 PADRAO (personagem unico, capa+intro split+cutout gigante+antagonista 30%) | montar_personagem.py realN pessoa -> finaliza.py (hook_fx automatico) ; lote: lote_padrao.py (lista em ferramentas\lote_atual.txt) | audios\realN.mp3 + extrair\_audio\realN.json (Estica) + bancos (Aviaozinho) | extrair\postar\v3_realN.mp4 | VALIDADO; erros recorrentes: P&B, tela escura, card de noticia, cena repetida |
| 1b PADRAO audio de terceiros curto | curtinho_terceiros.py N pessoa "A\|B" [fim_s] [antag] (+setinha.py); redub_terceiros.py N K pessoa (audio novo sobre base pronta) | audio do banco | extrair\postar\curtinho_realN.mp4 | ok |
| 2 DESENHO 2D (bonecos palito com rosto real, baloes, objetos, 4 temas) | desenho2d.py plano.json saida.mp4 ; versao cadeiras: desenho_cadeiras.py <audio> <nome> [VAR 1-8] ; antigo: desenho.py | plano.json escrito a partir da transcricao | mp4 | ok; variar cenario/acoes (nao so cadeiras) |
| 3 CARTOONS (imagens IA locais FLUX/OpenVINO) | .venv-imagem\Scripts\python.exe ferramentas\cartoons.py <audio> <nome> (plano em extrair\_trabalho\cartoons\<nome>_plano.json; DIN=0 volta ao antigo) | audio + plano | extrair\_trabalho\cartoons\<nome>.mp4 | ok; dinamismo em todo o video; banco de imagens guardadas = 0 |
| 4 MAPA GPS (satelite percorrendo lugares; estilo r67) | .venv-imagem\Scripts\python.exe ferramentas\mapa_gps.py <audio> <nome> ["Cidade"] (SO_PLANO=1; GPS_ESTILO=antigo) | audio | extrair\_trabalho\mapa_gps\<nome>.mp4 | ok; camada de FACCOES do RJ aguarda o mapa do usuario |
| 5 E SE / MAPA ALTERNATIVO (guerra/invasao, mapa de satelite com manchas) | e_se.py <audio> <nome> (desenho flat DIA 1..7) ; e_se_mapa.py (mapa alternativo; AINDA NAO TESTADO) | plano json em extrair\_trabalho\e_se\ | mp4 | prototipo pendente |
| 6 LINHA DO TEMPO com fotos (r60) | linha_tempo.py plano.json saida.mp4 | plano | mp4 | testado |
| 7 DOCUMENTARIO / ranking-dados (r61) | documentario.py plano.json saida.mp4 | plano | mp4 | testado |
| 8 3D com bonecos (r66) | SEM SCRIPT | - | - | A CRIAR (Vapor) |
| 9 MAPA cartoes de foto + selos (@fatoscomfativa) | SEM SCRIPT (refs3\mapa.mp4, folha_mapa_ref.jpg) | - | - | A CRIAR (Vapor) |
| 10 EDICAO DE BRUTO do usuario (@felipe.dantasf, motion graphics, legenda por palavra, zoom, mapas) | SEM SCRIPT ('bruto -> reel') | video bruto do usuario | reel editado | A CRIAR (Vapor); P&B/vinheta forte conflitam com as regras |

## Como o Vapor cria/melhora um script de modelo
1. Estudar a referencia (extrair\_trabalho\refs16\LINKS_REFERENCIA.txt, MODELOS_REFERENCIA_15-11.md, ref_para_video.py lista|audio|feito) e o que ja existe.
2. Escrever o script com docstring de uso (como acima) e registrar a linha nesta tabela.
3. A cada video, ler `vapor_folha.py licoes <modelo>` ANTES de montar e corrigir o SCRIPT (a regra vai NO script, nao so no texto).
4. Todo modelo: video >= 62 s (audio de terceiros curto = completar com CTA falado), voz e imagem terminam juntos, sem P&B/flash/espelho/tela escura, sem numeros/fonte/palavra sensivel na narracao, nada de imagem ou camera parada.

## PRINCIPIO ANTI-SLOP (usuario 17/11): melhorar os scripts COM CALMA, a cada video, sem pressa nem refazer tudo de uma vez
- Cada video de um modelo = chance de melhorar o SCRIPT daquele modelo (Vapor, Codex ou Claude sugere; implementa-se NO script). Assim qualquer IA que entre depois sabe fazer o trabalho (plano de contingencia), talvez com qualidade menor, mas sabe.
- SEM VARIACAO = SLOP (conteudo repetitivo de baixo valor, que o TikTok nao paga bem). Exemplo do que NAO fazer: o modelo CARTOONS saiu como fotos de cartoon ESTATICAS, mesmas transicoes, mesmo zoom em todos os takes; o GPS e o mapa idem. Erro de padronizar um efeito para o video todo.
- O QUE FAZER (aumenta retencao e RPM): movimento em TODO takes; mudanca de cenario; o cartoon FAZENDO ACAO (jogando algo, andando, reagindo, entrando em cena); transicoes e efeitos DIFERENTES entre cortes (nunca o mesmo em sequencia); camera que muda; elementos que entram na palavra falada; variar estilo/tema/layout de um video para outro. Cada licao nova vira item no script do modelo.
- Meta: o video deixar de PARECER repetitivo e passar a parecer conteudo de ALTA QUALIDADE (RPM alto).

## >>> REGRA DO HOOK / INTRODUCAO (usuario 17/11 noite, apos folhas 382/372/376) - DONO: CONTENCAO (confere) + VAPOR (monta); MATUTO gera as midias <<<
- NOMES: nao dizer 'Codex'; usar os nomes da hierarquia (MATUTO, FRENTE, VAPOR, CONTENCAO...).
- ERRO VISTO (Matuto, real382/372/376): intro com foto que NAO preenche a metade de baixo do split e SEM video chamativo em cima. Hook fraco. Nao remontar esses 3 (usuario aprovou o erro como licao); corrigir o SCRIPT (intro_padrao.py/hook_fx.py).
- RECEITA DO HOOK: (1) B-ROLL de pano de fundo no comeco; (2) SOBREPOSTO um VIDEO 9:16 curto e chamativo do PERSONAGEM PRINCIPAL (Lula/Moraes/Trump...) chorando, atras das grades, dedo do meio, apontando pra camera, gargalhada; (3) EMBAIXO foto/video do personagem ou adversario em cena forte (dedo do meio, chorando, gargalhada), PREENCHENDO TODA a metade inferior (cover, sem faixa vazia); (4) efeito de FOGOS DE ARTIFICIO; (5) depois, CUTOUT GIGANTE atravessando a tela ('vai viralizar'); mais capinha roxa/tag/animacao de intro.
- QUEM GERA O VIDEO/IMAGEM: o MATUTO via GPT/ChatGPT (dentro da infraestrutura dele): pedido padrao 'video 9:16 de <pessoa> <acao>, rosto fiel as fotos, sem texto/marca' -> banco_novo\_dedo\<pessoa>\ (rosto conferido por rosto_id.py).
- CONTENCAO confere SEMPRE no hook: video chamativo em cima? metade de baixo toda preenchida? fogos/cutout gigante presentes? Se nao: FLAG vermelha (nao trava), vira licao.

## MODELO FUTURO: "ONDE VOCE VAI NASCER DESSA VEZ?" (usuario 17/11 noite; bombando/viralizando; fazer no futuro)
Referencias guardadas no banco de audios via vapo.py (fonte em modelos\audios_novos\real99xx.mp4, transcricao em extrair\_audio\): real9978 (120 s, 1o link) e real9979..9987 (Coreia do Norte, Somalia, Afeganistao, Rep. Dominicana, Tristao da Cunha, Havai, India, Cabo Verde, Japao; 98-170 s). Formato: pergunta 'Onde voce vai nascer dessa vez?' + sorteio de um pais/cidade + comentario sobre chance/qualidade de vida. NAO montar ainda: so quando o usuario mandar; criar script proprio (ex.: nascer.py) a partir dessas referencias (ver o video-fonte para estilo/ritmo/mapa).
- CORRECAO (usuario 17/11): real9978..9987 NAO sao so referencia: serao TRANSFORMADOS EM VIDEOS depois (cada um vira um video do modelo 'Onde voce vai nascer dessa vez?'). NAO apagar/gari/limpar esses audios nem os fontes (modelos\audios_novos\real99xx.mp4). Cuidado: sao 98-170 s (longos): decidir com o usuario como cortar (~64 s) ou fazer curtos/partes.

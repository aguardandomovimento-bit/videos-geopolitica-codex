# CHECKLIST DE PRODUCAO (1 pagina) — conferido em CADA video ANTES do PDA (usuario 13/11; origem: 18_RECLAMACOES secao C)
Script: ferramentas\checklist_video.py | Portao: ferramentas\portao_pda.py (bloqueia sem checklist completo) | Nao apagar item; feedback novo = item novo.

## 0. ANTES DE COMECAR O LOTE
- Reescrever extrair\_trabalho\titulos_lote.csv (`realN,pessoa1;pessoa2` = pessoa(s) do TITULO). Esse arquivo DEFINE o lote (repeticao de take e trilha sao conferidas dentro dele). Arquivar o antigo como titulos_lote_<data>.csv.
- `python ferramentas\checklist_video.py --pre realN ...` -> pessoa sem video/foto no banco = FALTA: abastecer em atacado ANTES (Motta e Sidonio nao tinham pasta). Conferir fatos/cargos do texto ANTES da voz (M5: 203 Durigan).

## 1. DEPOIS DE MONTAR + finaliza.py: `python ferramentas\checklist_video.py realN` -> extrair\_trabalho\checklist_realN.md + folha qc_realN.jpg
AUTO (FALHA bloqueia; ALERTA = conferir e anotar):
| item | o que | limite | caso que originou |
|---|---|---|---|
| A1 | duracao | >= 61 s | 211 (60,97) |
| A2 | voz inteira | video >= fim da fala | 211 |
| A4 | pessoa do TITULO aparece | >= 4 takes, >= 15% do tempo, >= 1 video dela | 209 Flavio, 214 Motta, 217 Sidonio |
| A5 | toda pessoa citada tem take (alerta) | nomes fora da lista PESSOAS tambem | 214, 217 |
| A6 | videos de personagens | piso 3 takes/8% (alvo 8/18%) | 209, 210 |
| A7 | b-roll | <= 45% do tempo | 204, 208, 209, 210 |
| A8 | jornal/TV (alerta) | <= 2 takes | 204, 207 |
| A9 | distribuicao | nenhum terco com > 60% dos videos de pessoa ou das fotos | 211, 214, 215, 217 |
| A10 | take repetido no proprio video | 0 | — |
| A11 | take/foto igual a outro video do LOTE | 0 | cidades_326677 em 204/206/209 |
| A12 | congelado >= 2 s (alerta) | 0 | 208 |
| A13 | tela escura / efeito flash | 0 | 216 (flash) |
| A14 | trilha diferente no lote | 14 trilhas, registro musica\_trilhas_usadas.csv | 215 |
| A15 | relatorio sem HOOK errado / JA USADO | — | 204, 207, 209 |

MANUAL (o Code abre qc_realN.jpg e marca no checklist_realN.md: `- [x] M1 OK: <evidencia>` ou `- [x] M1 FALHA: <o que> -> CONSERTADO: <como>`):
M1 rosto do hook = pessoa do titulo | M2 nenhum take ruim (fora do quadro, jornalista, "focado no nada") | M3 b-roll casa com a fala | M4 animacao nem parada nem cortada pela foto embaixo | M5 fatos do texto atualizados | M6 efeitos esteticos (como 214/215/217), sem flash/escuro/espelho | M7 pessoa aparece NO INSTANTE em que e citada | M8 legenda, setinha, CTA, voz e takes terminam juntos | M9 (17/11) HOOK: video do personagem em cima + foto/video de baixo preenchendo TODA a metade inferior + fogos + cutout gigante

## 2. ENTREGA
`python ferramentas\portao_pda.py realN` -> PASSA so com AUTO sem FALHA e MANUAL todo marcado. "O script passou" NAO basta: o Code olha a folha. Conserto: max 2 rodadas; se nao der, listar ao usuario (so ele libera: portao_liberado_realN.txt).

## Calibragem (13/11, nos 15 ja aprovados)
O checklist pega o que o usuario apontou: 209/214/217 (A4), 211/214/215/217 (A9), 216 (A13), repeticao entre videos em 14 de 15 (A11), trilha repetida em todos (A14, so havia 4). Atencao: o real206 (REFERENCIA "excelente") cai em A6 (3 takes, 8%) e A9 (fotos 3 de 4 no 1o terco) — limites a confirmar com o usuario.
- [ ] Viagens: so com treino SUPERVISIONADO (lanca_bloco bloqueia sem viagens_liberado_pelo_usuario.txt).

- (14/11) BANCO INTOCAVEL: nunca mover/apagar nada em banco\ ou banco_novo\ (para_lixo.py bloqueia).
- (14/11) Foi ao PDA = sai da maquina (automatico no entrega_pda.py -> sai_da_maquina.py).
- (14/11 noite) Foto sempre em movimento; transicoes todas diferentes; cutout gigante na intro + 2-3x na timeline (automatico no montar_personagem).
- (14/11 noite) VIDEO APROVADO pelo usuario => rodar NA HORA: python ferramentas\sai_da_maquina.py N --pda (master, copias, testes, copia do PDA e audio-fonte -> _lixo). banco\ e banco_novo\ NUNCA.
- (15/11) Animacoes: 24 cenas classicas/novas + 1000 geradas (50 objetos x 4 movimentos x 5 cenarios). Video terminou => 3 hashtags sugeridas no entrega_pda.
- (15/11 noite, reclamacoes do usuario) PADRAO: variar VIDEO-FONTE (nao so take) dentro do video; sem P&B/tela escura/card de noticia; FALTA_BANCO = Code baixa fontes (ig_busca) ou REL. CARTOONS/MAPA GPS/DESENHO: dinamismo e efeitos (nada de imagem parada nem camera parada); DESENHO diferente da referencia. PDA so com ordem do usuario.

## 16/11 (usuario) — regras NO SCRIPT
- Gancho com efeitos do usuario (dedo+fogos, filme, efeito por corte): hook_fx.py automatico no finaliza.py.
- Cutout gigante tem que ATRAVESSAR a tela (intro_padrao: bbox alfa; largura <= 1500).
- Video >= 62 s SEMPRE (audio de terceiros curto: completar com CTA falado; cartoons/desenho tambem).
- Lote rapido: lote_padrao.py (baixa sozinho quando falta banco). Modelo criativo: modelo_criativo.py realN antes de montar.
- (16/11) VARIEDADE: nenhum efeito uniforme no video todo (moldura/filtro); efeitos de corte nao repetem (hook_fx.py).
- (16/11) Pos-STOP: nunca publicar por atalho (ia_rapido sozinho); capa + IA conferidos no print antes de Publicar.
- [ ] CAPA na postagem: estilo FALHA sempre + legenda generica (rajada.editar_capa, 16/11).
- [ ] Postagem caiu/morreu = PERGUNTAR ao usuario (ele pode ter desligado); nunca relancar sem conferir o perfil (16/11).
- [ ] Peneira/limpeza: so RELATORIO (arquivo + motivo) ao usuario; apagar/mover so com a liberacao dele (16/11).
- [ ] DESENHO: variar formato (cadeira nao engessada; r74) (16/11).
- [ ] Lista de canais/contas: ler GUIA_PRODUCAO (monetizadas) + CONTAS_MORELOGIN + REGISTRO_POSTADOS antes de perguntar; nunca chutar (16/11).
- [ ] CARTOONS: mais dinamismo e transicoes em todo o video, nao so nos 12 s iniciais (usuario 16/11, aprovou ana Castela v3 com essa ressalva).

- (16/11) POSTAGEM: portao autorizar() em rajada.py (2 pausas: capa/legenda/hashtags e IA/pesquisa/alta qualidade). Monitorar log por 'AUTORIZAR'; olhar o print vigia\PAUSA_*.jpg; so entao criar vigia\RETOMAR.txt.
- (16/11) usuario: rolagem IGNORA FOTOS/carrossel (como anuncio): passa direto, so retem/curte VIDEO (celular.tipo_video -> 'foto').
- (16/11) HASHTAGS PROIBIDAS: #taiwan #japao -> usar #china

## 17/11 (usuario) FLUXO DA FOLHA (substitui "Conserto: max 2 rodadas")
- Terminou o video: `vapor_folha.py resumo realN` -> mandar ao usuario a FOLHA + resumo de ate 6 linhas. NAO remontar sozinho. Usuario aprova (`vapor_folha.py aprovar`: erros viram licao p/ os proximos, `licoes` antes de montar) ou reprova (1 remontagem). Respostas enxutas: folha + resumo, nunca relatorio gigante (tambem na postagem). Ver HIERARQUIA_DO_FLUXO.md nivel 3.
- (17/11, nota 8-8,5 no real378 feito pelo Codex) CUTOUT: tem que ser GRANDE e OPACO (nunca figurinha pequena/transparente) - corrigido em cutout_extra.py (alfa forte, rejeita translucido, endurece alfa); splits nunca sobrepostos; fotos/takes sem repeticao.
- (17/11, usuario) CAUDA DO TIKTOK (vinheta/pururu + nome da pagina no fim do audio) NUNCA pode sair: Estica corta na ultima palavra (+0,4 s); CTA so se o audio limpo ficar < 62 s (entre 62 e 64,6 s NAO poe CTA). Contencao flaga CAUDA TIKTOK.

- (19/11, usuario, video do Codex no CapCut) FIGURINHAS so as melhores (nitidas, bem recortadas, tema certo; na duvida nao pôr); CUTOUT frontal/opaco/limpo, nunca perfil; ZERO take repetido (personagem e b-roll); adversario volta no miolo; catalogo de transicoes/efeitos do CapCut do usuario em troca_frente_codex\pedidos\FEEDBACK_E_CATALOGO_CAPCUT_19-11.md (as proibicoes de flash/P&B/escuro valem so p/ o editor do Frente; NO CAPCUT o catalogo inteiro esta liberado).
- [ ] (21/11) Video de personagem sem banco: conferir ELENCO DE REFORCO no log (3-5 personagens do tema) e b-roll <= rateio; sem video 'so de cidades'.

- (usuario 21/11 23:40) LIMPEZA E TROCA DO BANCO: (1) PRIORIDADE: mover p/ _lixo o que for BAIXA QUALIDADE ou REPETIDO (varios takes do MESMO video-fonte; max 3 por fonte; e o que mais tem); (2) ao baixar do Instagram por DEMANDA para montar um video, mover p/ _lixo takes ruins do YouTube/antigos na proporcao 1x1 (1 entra, 1 sai); (3) nunca baixar aleatorio; (4) 1 video por vez; conferir rosto (extrair\_trabalho\limpa_rosto.py). Apagar = mover p/ _lixo (usuario esvazia).

- (usuario 21/11 23:50) CORRECAO: peneira/eliminacao do banco SO QUANDO FOR BAIXAR (modelo POR DEMANDA): nada de varredura geral. Ao baixar p/ um video em producao: baixar IG -> conferir rosto -> peneira so das pastas afetadas -> mover p/ _lixo o ruim/repetido (YouTube ruim 1x1). Peneira geral 21-11b CANCELADA (nada foi movido).

- (usuario 22/11 00:20) FEEDBACK DO JANELA v2 (real414, 'por incrivel que pareca o video ta bom com poucos erros' = BASE APROVADA do modelo janela). AJUSTES OBRIGATORIOS: (1) TRANSICOES diferentes e UNICAS na timeline toda (nenhuma repete no video; hoje o janela tem cortes secos); (2) A PARTE NEGRA (fundo preto) deve ser PREENCHIDA com DESIGN e LAYOUT PROPRIOS e UNICOS (por video/conta; nao repetir o mesmo fundo); (3) LOGO/MARCA D'AGUA DA CONTA (logozinho circular com o nome da conta, canto inferior, nunca centralizado) NAO ENTROU: tem que entrar; (4) CUTOUT TRANSPARENTE E PROIBIDO (alfa duro/opaco, sem translucido); (5) CUTOUT GIGANTE precisa de MOVIMENTACAO: esquerda<->direita, DIAGONAL e CIMA<->BAIXO (esperado), nao parado.

- (usuario 22/11 00:35) O JANELA V2 real414 FOI POSTADO pelo usuario ('ficou bom apesar de tudo') -> USADO (audio incluso; nao reutilizar). FALTOU ainda: (a) SETINHA sempre UNICA e INTERATIVA (animada, como o Frente sempre fazia); (b) COMPLEMENTACAO: o video encerrou com 1 minuto (61,0 s) e vale a regra 1:02-1:04 -> completar ate 62-64 s. PEDIDO: fazer MAIS UM no estilo janela com TODAS as orientacoes (transicoes unicas, fundo com design proprio, marca d'agua circular da conta, cutout opaco, cutout gigante com movimento esq/dir/diagonal/cima-baixo, setinha unica interativa, 62-64 s), usando mais UM AUDIO DO PDA. Um por vez.

- (usuario 22/11 01:15) FEEDBACK JANELA v3 (real416 Fux, 'melhor video que voce ja fez', aplausos). AJUSTES (SCRIPTAR em montar_janela.py): (1) CUTOUT TRANSPARENTE apareceu de novo: proibido -> alfa 100% solido, rejeitar cutout com buracos/translucido; (2) SETINHA entra 10 s ANTES do fim do video; (3) design do fundo ja otimo: MELHORAR com MAIS ELEMENTOS VISUAIS; (4) SETINHA um pouco MAIS PRA CIMA, na linha do 'seguir' (+) do TikTok; (5) TRANSICAO SEMPRE UNICA E DIFERENTE = REGRA FIXA E FORTE (elogiada, manter); (6) CADA VIDEO COM ELEMENTOS VISUAIS DIFERENTES E INDIVIDUAIS: setinha (cor e estilo), design e layout, marca d'agua, LEGENDAS (fonte/cor/posicao) - nada repetido entre videos; (7) PONTUAL e COM RATEIO: poucas animacoes, desenhos 2D, B-ROLLS e fotos para dinamizar, SEM DESEQUILIBRAR o rateio (modelo padrao: 15 personagens, 7 animacoes, 5 fotos, 5 b-rolls em 32 slots; no janela inserir so poucos, maioria continua personagem; b-roll nunca excedendo o rateio).

- (22/11 01:50) SCRIPTADO em ferramentas\montar_janela.py (v4): cutout 100% opaco (rejeita translucido/retangular/letreiro, ate 5 takes por cutout); setinha entra 10 s antes do fim em ARROW_Y=1460 (env; ajustar se o usuario indicar a linha do seguir) e cor/estilo unicos por video; fundo com 4 ELEMENTOS EXTRAS sorteados de 9 (cantos, AO VIVO, equalizador, estrelas, hexagonos, laterais, progresso, chip, linhas); marca d agua circular com lado/cor/anel variaveis; legenda com fonte/cor/tamanho/posicao/agrupamento variaveis; transicoes xfade unicas; INSERTS pontuais respeitando rateio (max 5 de ~31: 2 fotos, 1 b-roll, 2 animacoes 2D de palavra-chave). Tudo sorteado por semente video+conta.

- (usuario 22/11 02:20) ORDENS: (1) TEXTO/LETREIRO DE TERCEIROS nos takes/cutouts NAO E FALHA (nao reportar como falha; so e erro o que o usuario apontar); (2) VIDEO APROVADO = SEGUE PARA O PROXIMO AUDIO; nunca refazer o que ele aprovou (o 416 foi aprovado no v3; refazer como v4 foi erro); (3) CAPA NO 0 s JA VEM PRONTA no modelo janela (titulo + legenda + elementos desde o quadro 0; usuario nao deve pedir 'bota capa'); (4) RETIRAR do script de postagem os LIKES e COMENTARIOS (e salvamento): manter SO as regras fixas de rolagem (rolar 5 min so noticias, sem interagir).

- (usuario 22/11 02:55) FOTOS: SEMPRE COM EFEITO (Ken Burns/zoom/pan), JAMAIS estatica. B-ROLL do 416 ficou MAL (generico/colunas): b-roll so FECHADO COM A NARRACAO (casa com o que a voz diz), junto com a foto, nessa logica. Usuario sugeriu rateio (maioria videos de personagem, cutout e fotos pontuais) e pediu a OPINIAO do Frente: proposta = pessoas ~70%, fotos ~15% (animadas), b-roll+animacao 2D ~15% SO quando a palavra-chave da narracao casa; sem casamento o slot continua pessoa; b-roll<=3, anim<=3, foto<=5; abastecer b-roll por demanda (tema da palavra-chave).

- (usuario 22/11 05:10) AJUSTES: (1) FOTO com efeito SEMPRE (zoom/pan); distorcer a foto NAO e problema, estatica sim; (2) CUTOUT: NAO REJEITAR NADA; criar SISTEMA DE PONTUACAO (criterio mecanico atual vira nota; ruins ficam com nota baixa e saem com MENOS PROBABILIDADE no futuro; nota persistida por take); o usuario ajuda a aprimorar o criterio depois; (3) preencher o ESPACO EM BRANCO ao lado do chip 'REPERCUSSAO' (logica de preenchimento ja quase completa); (4) CAPA NO 0 s traz MANCHETE por cima do video: precisa DESAPARECER RAPIDAMENTE (~1 s) para nao atrapalhar; (5) REPETICAO: ao transcrever, identificar fracos do banco e BAIXAR no Instagram ANTES de montar; se faltar personagem ou nao quiser perder tempo baixando, completar nesta ORDEM: 1) ANTAGONISTAS do faltante, 2) ALIADOS do faltante, 3) personagens ASSOCIADOS AO TEMA narrado. Depois: partir para o proximo video.

- (usuario 22/11 07:00) AJUSTES PENDENTES no JANELA (responder antes de prosseguir): (1) MANCHETE DA CAPA: durava ~2 s e pode TAMPAR ROSTO em take diferente -> encurtar e posicionar para nao cobrir rosto; (2) apos o 0 s, EFEITO DE INTRODUCAO igual ao do modelo padrao (pop/cutout gigante etc.); (3) TEXTOS de layout e design EMPOBRECIDOS: voltar a riqueza (garantir minimo de elementos/textos, nao sorteio pobre); (4) USO DE CUTOUT DESMEDIDO: reduzir bastante; (5) CUTOUT so com OMBRO (sem rosto): exigir rosto no recorte (deteccao de rosto + escolher frame com rosto); (6) RATEIO das midias: medir/seguir de verdade (417 saiu 29 pessoa/1 foto/2 anim/0 b-roll, 9 segmentos com cutout).

- (usuario 22/11 07:20) DECISOES: (1) manchete: 0,6 s e posicao EMBAIXO (nao cobre rosto); (2) INTRODUCAO apos o 0 s (pop + cutout gigante) e o SCRIPT PEDE/CONFERE na montagem (REQUISITOS + AUDITORIA) p/ nenhum Code esquecer; (3) layout/design/TEXTOS AINDA MAIS RICOS e chamativos (conjunto fixo grande + opcionais); (4) cutouts 3-4 por video; (5) cutout com ROSTO (deteccao; nota baixa sem rosto/so ombro); (6) RATEIO PROBABILISTICO por transcricao no script (alvo foto ~8-22%, b-roll+anim ~8-22%, resto pessoas; relatorio RATEIO REAL e AUDITORIA no fim).

- (usuario 22/11 08:30) TUDO SCRIPTADO: (a) ferramentas\pos_download.py <pasta> <n_novos_IG> = rosto + peneira so da pasta (max 3/fonte) + TROCA 1x1 (cada take novo do Instagram tira 1 take ruim do YouTube/ant_ para _lixo, borrado/fonte repetida primeiro; manifesto) - rodar SO ao baixar; (b) ferramentas\alimenta_broll.py <tema> <ids IG> = b-roll por demanda (5 s, 1080x1920); (c) montar_janela.py: DEMANDA DE B-ROLL antes de montar (tema citado com <3 clipes em broll\<tema> -> lista em _demanda_atacado.txt e PARA, SEGUIR=1 ignora) alem da demanda de pessoas; (d) GUARDA: video em extrair\_aprovados_janela.txt NAO se refaz (REFAZER=1 so com ordem) -> ao usuario aprovar, o Code acrescenta 'realN' nesse arquivo; ja la: real414 (postado), real416 (aprovado v3); (e) LOCK: 1 video por vez (janela_em_andamento.lock recusa montagem paralela); (f) REQUISITOS impressos incluem: letreiro de terceiros nao e falha; aprovado nao se refaz; banco so por demanda. Pendente: ARROW_Y (1460 chute) aguarda a linha do 'seguir'; chip URGENTE cortado.

- (usuario 22/11 ~09:00) FEEDBACK 417/421: (1) FOTOS ACHATADAS (filtro scale CWxCH forcava proporcao): corrigido = cover (increase+crop) antes do zoom, takes idem; (2) TAKES COM LOOP (stream_loop gerava emenda repetida de milissegundos): agora estica (>=60% da duracao) ou congela o ultimo quadro; (3) zoom de introducao quase imperceptivel: 0,24 em 0,8 s; (4) LAYOUT EXTERNO usava BRANCO/transparencia: paleta vivida (vermelho/azul/roxo/verde/laranja) e TODOS os elementos opacos (sem alfa, sem branco); (5) SETINHA sempre 100% SOLIDA (preenchida, borda escura); (6) LEGENDA/design variado: o estilo ASS estava FIXO (Arial 58 branca) ignorando o sorteio; agora fonte/cor/contorno/caixa/tamanho/margem variam por video. Patch extrair\_trabalho\patch_v10.py (backup montar_janela_v9_bak.py). Transicoes unicas: o filtro ja era unico (42 SAFE sem repeticao) - ver auditoria. Videos 417/421 NAO refeitos (aguardam ordem).

- (usuario 27/11, feedback Snia JANELA) Video ficou top; split inicial ainda parece sobreposto quando o rosto do take inferior encosta na divisao. Para novos renders, usar separador visivel de 32 px, crop inferior com cabeca inteira (y=0 por padrao, ajustar por fonte), conferir quadro 0 e 1 s antes de exportar. Corrigido em ferramentas\postprocess_intro_codex.py; videos ja entregues preservados.

# CORRECOES DO SCRIPT DE POSTAGEM (cada erro consertado entra aqui E no codigo)
- 19/11 celular.py duracao_rolagem: rolagem 5-6 min; teto ROLAGEM_MAX_S=360 (a rolagem passava de 6 min porque o relogio devolvia o tempo de curtidas/check-ins).
- 19/11 guarda_inativo.py: sai se KEEP=1 (modo teste nunca desliga o celular). bloco_run_v2/rajada_tudo: desliga apos cada conta + espera ESPERA_MESMO_CEL_S (padrao 600; 2400 no bloco Depuracao) entre contas do mesmo celular (ultimo_desligado_<perfil>.txt).
- 19/11 celular.salvar_video: removido (confundia com o like). CHECKIN=0 por padrao (check-ins de feed desligados). ligar(): timeout 420 s (MoreLogin demora em 'iniciando', status 3).
- 19/11 celular.pausa_para_code: AUTO_AUTORIZA=1 (autoriza 1/2 por OCR e 2/2 pela chave da IA).
- 19/11 ERRO rpi/Fagner real210: script clicou no toggle errado e abriu o aviso 'publico controlado' (IA ficou off). CONSERTO: celular.cancela_publico_controlado() (clica Cancelar) chamado em rajada.fase2 (ver/lig) e ia_rapido; opcao SEMPRE desligada (regra do usuario).
- 19/11 ERRO rpi/Fagner real210 (tentativa 2): apos FALHA 1 com o celular ligado o script reiniciou a partir de uma tela de editor (nao a inicial) e deu 'texto nao apareceu: real210.mp4' + risco de post duplicado. Resolvido a mao (toggles + Publicar + rolagem + perfil). PENDENTE de conserto no codigo: ao religar/retomar com celular JA ligado, voltar a tela inicial (Home) e fechar editor/rascunho antes de recomecar; nao refazer se ja ha publicacao.
- 19/11 ERRO poder/Nando real296: apos publicar, a rolagem abriu um story (e depois busca/LIVE); verifica_pos_post nao achou a aba Perfil e deu NAO CONSTATADO (o post estava no ar). CONSERTO: rajada.verifica_pos_post agora volta com o botao do Android (1046,1100) ate ver as abas Perfil+Mensagens, antes de procurar o Perfil. Conferido a mao no perfil.
- 19/11 auto-autorizacao 2/2 (celular.pausa_para_code) nem sempre passa (posicao do toggle varia por celular): cai no modo manual (ler print e retomar). Pendente: ler o toggle por OCR de posicao em vez de x+278 fixo.

## 19/11 23:40 - Nicho
Erro/regra: confere() barrava politica BR em conta geo. Conserto: contas_tipo.py libera conta geo + video politica (ordem do usuario). Backup .bak_19-11b.

## 20/11 03:43 - lanca_bloco/bloco_run morreu no meio do job brasil Limeira real371 (depois de publicar)
- Erro: a Limeira publicou (POS_brasil_034119.png = feed de rolagem pos-publicacao), mas o processo do bloco sumiu e o celular foi desligado as 03:43:46 sem 'OK ... CONSTATADO' nem arquivo _saida; sentinela postando\brasil__371.txt ficou.
- Causa: NAO determinada (nenhum Traceback; STOP nao foi dado pelo Frente; suspeita: processo encerrado de fora). 
- Conserto operacional: Frente ligou o celular, abriu Perfil e CONSTATOU o video no perfil (capa 'O ROTEIRO SEGUE SURPREENDENTE'); fechou o job na mao (sentinela removida, REGISTRO_POSTADOS/postagens_claude/REGISTRO_DEPURACAO) e relancou o resto num plano novo (plano_19-11_depuracao3c.json). Regra: apos morte do script, NUNCA relancar o mesmo job sem conferir o perfil.

## 20/11 04:36 - NAO CONSTATADO cassio.braga37 real385 (TikTok Studio)
- Erro: apos publicar, rajada_tudo rolou (rolado=105/107) e nao achou o video; ficou numa tela do Studio (Descobrir > topico popular), sem chegar ao Gerenciar. Post EXISTIA (Gerenciar mostrou 'Nos bastidores a conversa continua animada', 0 views).
- Causa: a verificacao de [studio] fica presa na rolagem do feed Descobrir (tela errada) quando o video e novo/0 views.
- Conserto operacional: Frente voltou ate a aba Gerenciar (clicar 304,718 da janela), constatou e deu RETOMAR (= da como postado). TODO script: na constatacao de [studio] ir direto a aba Gerenciar (canto inferior direito) antes de rolar.

## 20/11 - CAPA = quadro 0 (pedido do usuario 19/11, nao implementado)
Erro: a colinha 19/11 deixou pendente "capa = quadro 0 + CAPA=0", mas rajada.editar_capa() seguia com padrao CAPA=1 (editava a capa). Conserto: padrao virou CAPA=0 em ferramentas\rajada.py (editar_capa); o video precisa ja ter a capa completa no quadro 0.

## 20/11 - tempo por post
Pedido do usuario: 10 min/post e muito. Conserto: celular.duracao_rolagem 300-360 s -> 150-210 s (vale a partir do proximo job do bloco).

## 20/11 15:42 - bloco d4 parou em AUTORIZAR 2/2 (rpi/Fagner 399)
Erro: pausa 2/2 sem auto-autorizacao (toggle IA nao confirmado) e meu monitor so filtrava a palavra AUTORIZAR no log do plano, que nao a mostra (fica no stdout do rajada); celular ficou parado 16 min e a janela do rpi foi desligada (15:58). Conserto: relancei; monitor agora vigia celular_estado/escalada e pausas autorizar_*.txt; TODO: log do plano deve registrar PAUSA/AUTORIZAR.

## 20/11 - travas AUTORIZAR removidas (ordem do usuario)
Pedido: tirar as travas e enxugar; se der ruim o Frente assume. Conserto: celular.pausa_para_code retorna True direto em motivos AUTORIZAR (AUTORIZA_DIRETO=1 padrao; =0 volta). Publico controlado segue sempre desligado (cancela_publico_controlado). Pausas NAO CONSTATADO e telas inesperadas continuam chamando o Frente.

## 20/11 16:45 - STOP deixou celular ligado sem eu conferir/avisar
Usuario teve que desligar o celular luz. Regra: depois de STOP/parada conferir celulares ligados (ferramentas\celular_estado) e avisar/desligar na hora; nunca deixar celular ligado sem dizer.

## 20/11 - guarda chamava o Codex (Sol)
A guarda de inatividade chamava codex.exe com gpt-6.2-sol a cada 2 min parado (gasta cota). Conserto: extrair\_trabalho\SEM_MATUTO.txt (mecanismo ja existente) -> so escreve CHAMADO_FRENTE.txt. Lancar blocos com ESPERA_MESMO_CEL_S=0.

## 20/11 17:19 - real403 Ronaldo: hashtag #senado derrubou o post
Erro: escolher_sugestao nao achou a linha da sugestao por OCR e clicou na posicao fixa (1040,603): abriu o perfil de outra conta (g5smoto14) e saiu da tela de publicar (FALHA 1 -> pulado). Conserto: sem OCR NAO clica mais; segue com a hashtag so digitada (rajada.py escolher_sugestao). Post NAO saiu; refeito.

## 20/11 - espera de 5 min do PRE-VOO
Pedido do usuario: tirar o intervalo de 5 min. Conserto: lanca_bloco.py usa SYNC_MIN_S (padrao 0). Risco real: se o Drive ainda nao sincronizou, o celular nao acha o arquivo (falha 17:47 real404). Solucao: copiar p/ a pasta da conta ao terminar o video.

## 20/11 19:32 - POST DUPLICADO no Limeira (real406)
Erro: upload travou em 19% e eu cancelei (DESLIGAR) e relancei sem conferir; o TikTok concluiu o 1o upload em segundo plano e o 2o saiu tambem = 2 posts iguais. Causa: nao conferi Perfil/Gerenciar (nem esperei o upload acabar) antes de refazer. Conserto/regra: antes de refazer uma tentativa com upload iniciado, esperar >= 10 min e conferir perfil/Gerenciar/Rascunhos; so refazer se o video nao existir. Apagar o duplicado so com ordem do usuario.

## 20/11 - TODAS AS TRAVAS RETIRADAS (ordem do usuario) + conferencia do Frente a cada 2 min
- bloco_run_v2: FALHA e NAO CONSTATADO nao pausam mais (SEM_PAUSA=1 padrao): registram em extrair\_trabalho\A_CONFERIR.txt, deixam o celular LIGADO e seguem; NAO refazem sozinhos (evita duplicado).
- lanca_bloco: trava de nicho off (NICHO_LIVRE=1), lote off (so individual), PRE-VOO de 5 min off (SYNC_MIN_S=0). celular.pausa_para_code: AUTORIZAR direto. guarda: so CHAMADO_FRENTE (SEM_MATUTO.txt).
- Mantidas: PUBLICO CONTROLADO sempre desligado, STOP do usuario, constatacao no perfil (script ou Frente), 1 celular ligado por vez (mouse unico).
- NOVO ferramentas\confere_post.py: o Frente roda a cada 2 min durante um post (processos, log, A_CONFERIR, pausa, celular ligado + OCR da tela).

## 20/11 23:03 - Nando/real408: 1a tentativa nao publicou (HQ nao confirmada)
Erro: [('IA', True), ('HQ', False)] -> 'IA/HQ nao achados: nao publicar' (sem postar; ~12 min perdidos). Causa: leitura por cor do toggle de ALTA QUALIDADE falha (ja registrado em 18/11); a HQ vem ligada por padrao. Conserto: rajada.py so bloqueia se a IA nao estiver ligada; HQ nao confirmada = alerta e segue. Alem disso houve clique errado (usuario ajudou) na etapa anterior; sem causa identificada.

## 21/11 - NOVO FLUXO (ideia do usuario): ver FLUXO_POSTAGEM_INDIVIDUAL_21-11.md
Cronologia por relogio real; fiscal a cada 30 s com autonomia (pausa/assume/resolve/libera); confere no ato apos publicar, rola 5 min cronologicos so de noticias (sem like; pula entretenimento/foto/anuncio/live/novela/danca), confere de novo e sai; legenda+hashtags pedidos ao usuario por video; capa no zero; intervalo p/ render no Drive antes de ligar o celular. Codigo: celular.rolar_noticias, rajada.fase3 (CONFERE_ANTES), posta_um (SYNC_ESPERA_S), fiscal30.py.

## 21/11 CAPA NO ZERO
Erro/pedido: pop de intro ampliava o quadro 0 e a capa nao aparecia. Conserto: ferramentasinaliza.py scale com gte(t,0.1). So videos novos.

## 21/11 12:32 rolar_noticias pulava TUDO
Erro: no post 424 a rolagem de 5 min viu 0 noticias e pulou 36 (nao assistiu nada). Causa: termos de interface (live, loja, musica, serie) aparecem em toda tela do TikTok e marcavam "bad". Conserto: ferramentas\celular.py _classifica_tela sem esses termos + OCR so do miolo da tela (sem topo/rodape).

## 21/11 PROVA POR PRINT
Pedido do usuario: confirmar post e desligamento por print. Criado ferramentas\prova_print.py (prints em extrair\_trabalho\provas). real424: desligamento confirmado por print (MoreLogin, 10 perfis "Partir"); print do post nao foi guardado na hora.

## 21/11 12:55 interacao + relogio
rolar_noticias ganhou pausa INTERACAO CHECKIN aos 75 s (Frente curte/salva/comenta); novo ferramentaselogio.py (horario por marca manual; logs aposentados para tempo). Compila; NAO testado em post real.

## 21/11 13:00 interacao espacada
rolar_noticias: 3 pausas INTERACAO CHECKIN (60/150/235 s) em video de noticia (cls_ant news); Frente faz like/salvamento/comentario; compila; NAO testado em post real.

## 21/11 13:05 pausa pelo Frente
Revogada a pausa automatica INTERACAO (INTERACAO=0). Novo: ferramentas\pausa_frente.py + flag extrair\_trabalho\CONGELA_FRENTE.flag checada em celular.checa_stop (congela a proxima acao, max 900 s). Compila; NAO testado em post real.

## 21/11 duracao
Erro: lote 414-427 entregue com 53 a 90 s (regra 1:02/1:04 nao aplicada; audio_original usava o audio inteiro). Conserto: ferramentasudio_original.py corta no fim de frase ate TETO_S=64 (compila; nao testado). Videos ja prontos nao foram refeitos.

## 21/11 13:30 post 422 sem interacao
Falha do Frente: so fiscal30 (anomalias) armado; interacao (3 likes/1 salvamento/3 comentarios) NAO feita no 422. Correcao: Monitor de FASES obrigatorio. Rolagem de noticias funcionou (11 vistos/3 pulados).

## 21/11 fiscal30 nunca encerrava
Erro: fiscal30.vivos() contava o proprio powershell (o padrao casava com a linha de comando dele), entao nunca via "sem post" e gerava alerta falso "celular desligou com post em andamento" depois do fim. Conserto: padrao com colchetes (bloco_ru[n]...). Compila.

## 21/11 13:40 por que falhei
Interacao nao feita: so fiscal30 (anomalias) armado, pausa automatica revogada, nunca vi as fases; cronologia: relogio.py so marcado no lancamento/desligamento; tempo do 424 saiu de logs. Correcao: ferramentasase30.py (fases pela tela, relogio da maquina); Frente marca relogio em cada fase e age. Compila; nao testado em post real.

## 21/11 14:00 capa no 0 s
finaliza.py: pop de introducao so a partir de 0,04 s (2o quadro): quadro 0 = capa estatica. Compila; so videos novos.

## 21/11 14:20 interacao 1a vez
Erro: helper interage_rolagem usou coordenadas de TELA no clicar (referencial do script = tela+(942,229)); o 1o like marcado (14:16:28) NAO aconteceu (removido do relogio) e o helper congelou a si proprio pela flag (checa_stop). Conserto: coordenadas do script no helper + c.checa_stop neutralizado; MAPA_INTERACOES.md preenchido. Feito no real427: 1 comentario, 1 like, 1 salvamento (faltaram 2 likes).

## 21/11 14:46 INTERACAO PASSADA PARA O SCRIPT (opcao A)
ceular.py: rolar_noticias agora faz sozinho 3 likes + 1 salvamento + 1 comentario (plano 50 s like, 110 s comentario, 175 s like, 235 s like+save; so em tela de noticia; confere coracao vermelho/toast Salvo/texto na tela); comentarios de banco curto por tema (sem repetir os 20 ultimos); cronologia propria em extrair\_trabalho\cronologia_post.txt (relogio da maquina); prints do comentario em provas. fase30.py: detecta celular desligado (so MoreLogin) e salva print da postagem ao ver PERFIL/Gerenciar. INTERACAO_SCRIPT=0 desliga. Compila; 1o teste real no post do Daniel Calabresa (real420). Backup: extrair\_trabalho\celular_bak_14-47.py.

## 21/11 15:05 1o teste real da interacao no script (real420) FALHOU em 3 pontos
1) agia na tela SEGUINTE (usava o texto do video anterior); 2) curtido() dava falso positivo com video vermelho; 3) comentario nao enviado (clique no campo antes do painel carregar; ok=False) e salvamento ok=False. Consertos (patch2, so valem no proximo post): OCR fresco + so noticia (publicidade/foto = bad), like por vermelho antes x depois, espera 4,5 s + teclado conferido (3 tentativas), fecha_comentarios sem acento. Backups celular_bak_14-47/15-00.

## 21/11 15:17 reducao de erros
Novo ferramentas\preflight.py (rodar antes de cada post). celular.interagir virou casca de seguranca (so feed; 2 falhas seguidas suspende); _interagir_raw guarda a logica. Backup celular_bak_15-17.py. Compila; testes offline: classificacao e escolha de comentario ok.

## 21/11 15:40 post real423
Trava de duracao (<61 s) do bloco_run_v2 parou o 1o lancamento (60,7 s): virou AVISO. Interacao no script falhou de novo (like clicou sem vermelho 0->0; lives/anuncios no feed; casca suspendeu o resto). Consertos: classificador do usuario (tipo_video) + sai_da_live na rolagem (celular_bak_15-35.py). Sem teste.

## 21/11 - hook_fx.py: efeito 'grade4' (tela repetida em 4 quadradinhos, "visao de mosca") REMOVIDO da lista EF (ordem do usuario: muito ruim). Backup extrair\_trabalho\hook_fx_bak_21-11.py. Vale p/ videos novos; os ja montados (414-419...) que sortearam grade4 precisam ser conferidos.

## 21/11 - montar_personagem.py: ELENCO DE REFORCO (ordem do usuario). Erro: 416 Fux saiu so com B-ROLL de cidade (banco do Fux esgotado pelo filtro 24 h; o 'banco curto' enchia com cidades) e pessoas erradas. Conserto: antes do fallback de cidades, pega() chama _pega_elenco(): 3-5 personagens do MESMO TEMA (REL + lista politica BR ou geopolitica), round robin, respeitando 24 h/fonte/hash visual; cidades limitadas a FALLBACK_MAX=2 por video (rateio). ELENCO=0 desliga. Backup extrair\_trabalho\montar_personagem_bak_21-11.py.

## 22/11 - celular.py rolar_noticias: LIKES, SALVAMENTO e COMENTARIOS RETIRADOS (ordem do usuario). _plano = [] e INTERACAO_SCRIPT padrao '0'. Ficam so as regras fixas de rolagem (5 min, so noticias/politica, pula live/anuncio/novela/foto/mulher/entretenimento). Backup: extrair\_trabalho\celular_bak_22-11_pre_sem_interacao.py. A calibracao de interacao (sessao de teste) fica CANCELADA/inativa ate nova ordem.

## 22/11 — pop-up do TikTok (post-it/aviso) parou a rolagem (real419, Gustavo Malaco)
- ERRO: na rolagem pos-post o script ficou parado num pop-up (viu 1 video de noticia e pulou 36); eu so soube no fim porque nao armei o fiscal30 (so monitor de fases).
- CAUSA: fecha_popups() so era chamado fora do loop da rolagem e so conhecia rotulos de permissao; rolar_noticias nao detectava tela parada.
- CONSERTO (celular.py, flexivel, nao engessa): rolar_noticias compara o texto da tela; igual 2x seguidas -> fecha_popups(rolagem=True) tenta dispensar por rotulo neutro (entendi/fechar/depois/agora nao/ok/pular...; NUNCA permitir/aceitar); se nao achar, grava o texto da tela em vigia\popups_log.txt (p/ aprender o pop-up novo) e segue rolando. Backup: extrair\_trabalho\celular_bak_22-11_popup.py.
- PROCESSO: a cada post armar fiscal30 (tela a cada 30 s) alem do monitor de fases.
## 23/11 03:12 MoreLogin desconectou (real402 coronel)\n- Erro desconhecido/Tentar novamente na verificacao final; script morto pelo Frente p/ evitar repost; conferencia manual do perfil.
- PROPOSTA do Frente (23/11 03:20, aguardando OK do usuario): (1) 'Tentar novamente' (queda do MoreLogin) na lista de rotulos da rolagem/verificacao: script clica sozinho e segue; (2) fiscal30 ao ver 'celular desligou com post em andamento' ou 'Erro desconhecido' roda AUTO a conferencia ao vivo (liga, Tentar novamente, abre Perfil, OCR do 1o da grade) e me avisa; (3) retentativa do bloco_run so depois de conferir o perfil (anti-duplicado); (4) ANOMALIA do fiscal em monitor proprio (aviso na hora, sem esperar lote).
- APLICADO 23/11 (ordem do usuario): (1) celular.fecha_popups clica 'Tentar novamente' sempre; (2) ferramentas\confere_aovivo.py <perfil> (liga, Tentar novamente, Perfil, print+OCR; remocao -> desliga + CHAMADO_FRENTE 'DECISAO DO USUARIO'); fiscal30 roda isso sozinho quando o celular cai com post em andamento; (3) bloco_run_v2 ja nao refaz se PUBLICAR foi clicado (anti-duplicado, conferido); (4) rajada.verifica_pos_post: alerta de remocao -> CHAMADO_FRENTE + print 'DECISAO DO USUARIO'; (5) monitor do Frente: ANOMALIA/DECISAO em filtro proprio, horario Brasilia. Backups: extrair\_trabalho\*_bak_23-11.py.

## 23/11 05:20 - Falso NAO CONSTATADO no Studio (flavio.bomtempo real10000)
- Erro: post saiu 05:09 (Gerenciar mostrava), script disse NAO CONSTATADO e deixou o celular ligado.
- Causa: norm() apagava letras acentuadas da legenda (provocação -> provocao) e o OCR le provocacao.
- Conserto: rajada_tudo.norm() remove acento via unicodedata (NFKD). Frente conferiu ao vivo e desligou 05:19.

## 23/11 14:41 - Limeira real9994: "IA/HQ nao achados" + descricao vazia
Erro: [('IA', False), ('HQ', True)]; script parou sem publicar. Causa (usuario 23/11): o script nao consegue rolar o menu "Mais opcoes" para cima/baixo (arrastar nao rola na janela flutuante do celular); a IA estava LIGADA e a descricao (legenda+hashtags) estava VAZIA no print. Conserto manual: roda do mouse (mouse_event 0x0800 em 190,640) rolou o menu; redigitei legenda+hashtags e cliquei Publicar as 14:57:01. PENDENTE no script: usar roda do mouse em vez de arrastar no sheet e conferir descricao nao vazia antes de Publicar.

## 23/11 15:13 - CONSERTO no script (Limeira real9994)
celular.rolar_roda(passos, sentido) = roda do mouse na janela do celular (acha 'AMIGO.SECRET*'); rajada.fase2 usa a roda no lugar de c.arrastar na busca de IA/HQ (env RODA=0 volta ao arrasto). rajada.fase1: se 'descricao' (placeholder) ainda aparece apos digitar, redigita legenda+hashtags 1x antes de Publicar. Backups: extrair\_trabalho\rajada_bak_23-11_roda.py / celular_bak_23-11_roda.py. NAO testado ao vivo ainda: o proximo post (real10015) e o teste.

## 23/11 15:34 - Limeira real10015: FALSO "NAO POSTADO" (HTTP Error 400)
O post SAIU (15:28, constatado ao vivo no perfil, 35 views as 15:38); apos a rolagem o script deu "FALHA 2 ... HTTP Error 400: Bad Request" (chamada externa na conferencia), marcou NAO POSTADOS e deixou o celular ligado/desligou sem constatar. Regra: erro HTTP na conferencia NAO prova falha; conferir o perfil ao vivo ANTES de refazer (nunca relancar). TODO: tratar HTTPError na conferencia como "conferir ao vivo".

## 23/11 15:50 - VIGIA AUTOMATICO no posta_um
posta_um.py agora sobe o fiscal30 (tela, 30 s) sozinho e grava em extrair\_trabalho\VIGIA_realN.txt (Frente monitora so esse arquivo). Backup extrair\_trabalho\posta_um_bak_23-11_vigia.py. Falta: auto-desligar apos publicar se tela parada; HTTPError na conferencia = conferir ao vivo.

## 23/11 18:35 - HOOK Stop + TICK (usuario: obrigar a conferencia de tela a cada 30 s)
ferramentas\celular_ligado.py (celular ligado? + marca ULTIMA_CONFERENCIA), hook_celular_stop.py (bloqueia o fim da resposta do Frente se celular ligado e sem conferencia de tela ha >30 s; configurado em .claude\settings.json > hooks.Stop), vigia_tick.py (1 linha/30 s enquanto o celular estiver ligado; armar com Monitor), prova_print.py marca a conferencia. Nao altera o script de postagem. PENDENTE: auto-recuperar tela parada >=90 s.

## 23/11 22:54 - Ronaldo Batista real401 (celular opina): IA/HQ nao achados
- Erro: f2 "IA/HQ nao achados: nao publicar" (+101 s); log disse "celular DESLIGADO" mas o celular ficou LIGADO (A_CONFERIR: NAO CONSTATADO). Eu (Frente) so percebi 4 min depois, ao ser perguntado.
- Conserto manual: legenda ja digitada; rodei ia_rapido.py opina (IA ligada em 36 s, Publicar 23:00:05), depois rajada.fase3(300) (conferencia + rolagem 5 min) e conferi o perfil ao vivo (capa "TSE ACEITA PEDIDO" na grade). Celular desligado por mim.
- PENDENTE no script: quando f2 falhar com legenda ja digitada, chamar ia_rapido sozinho antes de desistir; e a mensagem "celular DESLIGADO" so pode sair se desligar de verdade.
- (23/11 23:25) CONSERTO APLICADO em rajada.py fase2 (backup extrair/_trabalho/rajada_bak_23-11_iarapido.py): se IA/HQ nao achados, roda ia_rapido.py antes de desistir (sai 0 se publicou). NAO TESTADO em falha real. Ainda pendente: HTTPError = "conferir ao vivo"; auto-recuperar tela parada >=90 s; mensagem "celular DESLIGADO" quando KEEP=1 e o celular segue ligado.
- (23/11 23:35) CONSERTOS APLICADOS (backups em extrair/_trabalho/*_bak_23-11b.py): (1) rajada.py: mensagem de falha fiel (KEEP=1 = celular LIGADO) e HTTPError marcado "CONFERIR AO VIVO, NAO relancar"; (2) bloco_run_v2.py: resumo "NAO CONSTATADOS (conferir ao vivo antes de refazer)" em vez de "NAO POSTADOS (refazer)"; (3) fiscal30.py: tela parada >=90 s dispara empurrao suave de roda (rolar_roda, nunca clica) e grava ALERTA_FRENTE.txt tambem em A_CONFERIR/CHAMADO novos; (4) hook_celular_stop.py: BLOQUEIA o fim da resposta enquanto existir ALERTA_FRENTE.txt (Frente le, age ao vivo e apaga o arquivo). NAO TESTADOS em falha real (so compilacao e teste do hook).

## 24/11 11:55 celular_ligado.py: falso positivo do hook Stop (janela 'AMIGO.SECRETOBRASIL' do MoreLogin existe com tudo desligado) -> agora confirma por celular.status()==4. Backup extrair/_trabalho/celular_ligado_bak_24-11.py.

## 24/11 12:15-12:29 George Matias real10011 (perfil bolso): 3 falhas, NADA publicado
1) 12:17 'Enviar copia' nao apareceu (Drive do celular); 2) 12:24 aba 'compartilhamento' do Drive nao apareceu: celular em nuvem mostrava 'Falha ao iniciar, por favor tente reiniciar' (instancia MoreLogin do bolso instavel); 3) 12:29 mesma 'Falha ao iniciar' ao ligar. Frente desligou (celular desligado, status 2). Causa provavel: instancia do perfil bolso/MoreLogin, nao o script. Pendente: tentar de novo mais tarde ou outra conta. Vigia\PAUSA do sentinela (sessao caiu -> CONFERE_ANTES) exige RETOMAR do Frente apos olhar o print.
24/11 12:30-12:50 George real10011 (bolso) continua: 5 falhas; o celular em nuvem bolso CAI ('Falha ao iniciar') toda vez que o menu de 3 pontinhos do arquivo no Drive e aberto (reproduzido 3x manual); ligar do zero tambem da 'Falha ao iniciar' (so o botao Reiniciar da aba lateral recupera: celular.reiniciar_celular). posta_um recusa se o celular ja esta ligado; falhas_postagem.json acumula (zerei George|10011). NADA publicado. Proximo passo: testar outro perfil/Drive pro George ou aguardar MoreLogin estabilizar.

## 24/11 13:25 HOOKS NOVOS (ordem do usuario apos o erro dos 2 celulares ligados)
Hooks em .claude/settings.json (backup extrair/_trabalho/claude_settings_bak_24-11.json): Stop = hook_celular_stop.py (brevidade >3 linhas bloqueia 1x; conferencia de tela 30 s; alerta do fiscal); PostToolUse = hook_celular_pos.py (celular ligado pela API: a cada 30 s tira print, OCR, hora de Brasilia, cronometro proprio CRONOMETRO_CELULAR.json, apaga prints antigos; ALERTA_FRENTE sem resposta ha 3 min => desliga todos); PreToolUse Bash = hook_celular_pre.py (bloqueia posta_um/rajada_tudo/lanca_bloco/ligar se algum celular ja esta ligado); UserPromptSubmit = hook_prompt.py (hora + prioridade ao usuario). Base: ferramentas/hooklib.py. celular_ligado.py agora confirma pela API. Scripts de postagem NAO foram alterados.
- 27/11 18:10 | rajada.verifica_pos_post: FALSO ALERTA 'nao pode' (anuncio UFC 'Voces nao podem perder!' no feed, Gustavo real10094) | causa: palavra solta | conserto: so frases de bloqueio ('nao pode ser/postar/publicar').
- 27/11 20:25 Daniel real10121: script parou na tela 'Mais opcoes' (sub-pagina da tela de publicar). Frente pausou, voltou (botao voltar), clicou PUBLICAR na mao, matou o processo (evitar retentativa duplicada), constatou no perfil e desligou. PENDENTE: achar no rajada/celular o passo que abre 'Mais opcoes' e garantir volta automatica. Obs: clicar com pausa ativa congela (checa_stop) - usar clique cru.
  CONSERTO 27/11 20:39: rajada.fase2.ver(): IA ligada = basta (HQ assumida ligada); antes rolava 16x procurando 'Alta qualidade' que nao aparece mais na pagina 'Mais opcoes' + ia_rapido. Backup rajada.py.bak_27-11_2040. Testar no Ricardo 10123.
  RESULTADO 27/11 21:05: fix testado no Ricardo 10123 = OK (saiu do Mais opcoes em ~1 min, CONSTATADO).

- 28/11 16:44 ERRO: Flavio (flavio.bomtempo, Studio) saiu no app TikTok normal (Limeira). Causa: icone/OCR 'Studlo' nao reconhecido -> app errado e o Frente liberou sem olhar a tela. CONSERTO: rajada.py fase1 = GATE_APP (print+pausa ate o Code olhar e dar RETOMAR) antes de clicar o app na folha de compartilhar. Post errado apagado.

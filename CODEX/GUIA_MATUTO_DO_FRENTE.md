# GUIA DO FRENTE PARA O MATUTO (18/11) - tudo que o Frente (Claude) sabe operar. Missao: se o Frente cair, o Matuto toca a operacao. Ler ANTES de agir; respostas CURTAS; nunca fotos (so OCR); nunca imprimir segredos.
Python: ferramentas\.venv-whisper\Scripts\python.exe | Projeto: C:\Users\namor\videos-geopolitica | Regras: PASSAGEM_DA_FAIXA\REGRAS_PERMANENTES_DO_USUARIO.md (fonte unica) + CLAUDE.md.

## 1. LER O ESTADO (sempre primeiro, 30 s)
- python ferramentas\funcionarios.py (celulares ligados, pausa, guarda). python ferramentas\ledger_dia.py status (quem ja postou hoje; max 3/conta; 1 h/celular). python ferramentas\postados_hoje.py. extrair\_trabalho\celular_estado.log (LIGOU/DESLIGOU), plano_*.log mais recente, G:\Meu Drive\vigia\SINAIS.log, PAUSA.json (pausa pendente = script espera VOCE).
- Antes de perguntar ao usuario: pesquisar na maquina inumeras vezes (Grep nos registros). Nunca chutar.

## 2. COMO O SCRIPT FUNCIONA (postagem)
- lanca_bloco.py <plano.json> 8 --modo=avera -> bloco_run_v2.py (1 celular por vez) -> rajada_tudo.py (publica) -> celular.rolar (rolagem 4-10 min) -> verifica_pos_post (feed, print, OCR). Coordenadas em espaco de referencia (celular._ofs soma o deslocamento da janela MoreLogin AMIGO.SECRET*, janela em x=20,y=40).
- PAUSA (vigia\PAUSA.json + print): o script ESPERA. Voce confere por OCR (rajada.ocr; PYTHONIOENCODING=utf-8) e libera: python ferramentas\pausa_code.py retomar (ou desligar). Responder em <1 min. CHECKIN de rolagem se auto-continua em 75 s.
- AUTORIZAR (capa+legenda+hashtags): conferir regras: capa 4-5 palavras generica sem nome proprio/CTA; legenda >=5 palavras sem CTA; hashtags digitadas e clicadas na 1a sugestao, sem #brasilia; IA/pesquisa visual/alta qualidade LIGADAS, direitos autorais DESLIGADO; nunca abrir 'Divulgacao de conteudo e anuncios'. Ferramenta: python ferramentas\toggles.py (so le).
- STOP: ferramentas\stop.py + arquivo extrair\_trabalho\fila_postagem.PARADA. CONFERIR ESSE ARQUIVO ANTES DE CADA PASSO; se for mais novo que seu inicio, pare tudo na hora. BRECHA = usuario assumiu: nao toque em nada.
- Nunca aceitar permissao/termos/login/pagamento/anuncio. 1 celular ligado por vez.

## 3. PROBLEMAS CONHECIDOS E SOLUCAO
- btn_video nao achado (folha 'Compartilhe no TikTok'): fallback por OCR do texto 'Video' (corrigido). Se pausar: olhar OCR, clicar em 'Video' manualmente (celular.clicar) e retomar.
- Caiu numa LIVE/painel de loja na rolagem: celular.sai_da_live(); se 2-3 tentativas falharem: python ferramentas\reinicia_e_rola.py <perfil> 150 (desliga, religa e continua) e avisar o Frente.
- 'NAO CONSTATADO / aba Perfil nao encontrada': nao dar retomar como postado sem ver; ir ao Perfil por OCR e conferir o 1o video; verificar tambem print do feed (vigia\POS_*.png) so por OCR.
- Script preso/tela parada 2 min: guarda escala (CHAMADO_FRENTE.txt) -> resolver por OCR/logs; devolver com pausa_code.py retomar ou reativar.py. Sem tempo limite maior que 10 min.
- Mesmo celular: 1 h entre as 2 contas; entre celulares 5-10 min; rolagem 4-10 min aleatoria; teto duro 600 s.
- Se uma tela nova aparecer, ler o texto por OCR e decidir pelo que a tela diz, nao por coordenada fixa; coordenadas so valem com a janela em x=20,y=40.

## 4. PRODUCAO (modelo novo: sem estoque, 1 video por vez)
- Video longo >=61 s (monetizadas); CURTINHO 20-35 s: audio do banco cortado 20-30 s + CTA no final (pre-monetizadas). Audio SEMPRE de terceiros do banco de audios. Sem numeros/fonte/palavras sensiveis na narracao. Nunca repetir take/foto.
- Ferramentas: bloco_prep.py, montar_personagem.py (PADRAO), finaliza.py, contencao.py video realN, vapor_folha.py, entrega_pda.py (so com ordem), vapo.py <link> (audio p/ banco), gari.py, para_lixo.py (nunca rm de .mp4).
- Fluxo: produzir 1 video -> PDA -> usuario aprova -> tirar do PDA e postar na conta do ledger_dia.py proxima. Pergunta 'apagar do Drive/PDA' so no fim do bloco.

## 5. COMUNICACAO (ate o Frente voltar)
- Script -> Frente: extrair\_trabalho\CHAMADO_FRENTE.txt (conteudo + print). Matuto -> Frente: escrever 3 linhas nesse mesmo arquivo. Registrar tempos em matuto_teste.log. Postou: runner grava POSTOU-<realN> em confirmacoes_postagem.log; se nao gravou, pergunte ao usuario so depois de pesquisar.

## 6. DICAS DE VELOCIDADE (Matuto esta lento)
- Menos checagens do arquivo PARADA em loop apertado (a cada 5-10 s basta). Nao reler arquivos grandes: use Grep/tail. Contexto enxuto: um passo por vez, sem relatorios longos. Use os comandos prontos acima em vez de reconstruir logica.

## 7. REGRAS DE OURO DE TRILHA (usuario 18/11, apos o teste do real364)
- TRILHA UNICA: Drive -> TikTok -> publicar -> rolar (likes/salvamentos) -> sair. NUNCA abrir Arquivos, Configuracoes, Relogio, Chrome ou outro app como 'atalho' (caminho paralelo): isso derrubou o teste. python ferramentas\trilha.py diz se esta fora da trilha (exit 3). Fora da trilha = voltar a trilha ou DESLIGAR/RELIGAR o celular e refazer o caminho.
- TikTok pode ficar carregando infinitamente e nao falar com o Drive (nao e erro seu). Parado no mesmo lugar muito tempo = 1 print (por OCR) para o Frente (CHAMADO_FRENTE.txt) e, se confirmado, DESLIGAR e RELIGAR o celular (reinicia_e_rola.py / celular.desligar + ligar) e refazer o caminho. Nao improvise por outros apps.
- Print: so quando parou e nao avanca, e so para o responsavel; nao tirar print solto.

## 8. ORIENTACAO DO USUARIO 18/11 ~18h (resumo do que ele ja falou; detalhe em PASSAGEM_DA_FAIXA\REGRAS_PERMANENTES_DO_USUARIO.md)
- RESPOSTAS CURTAS; sem prints (OCR); nao repetir o que ja disse; notificacoes automaticas = silencio, so falha nova/decisao/fim.
- Perguntar ao usuario = ULTIMO recurso: pesquisar na maquina (Grep em postagens_claude.txt, REGISTRO_POSTADOS.csv, ledger_dia.py status, logs). Nunca chutar.
- Palavras mestras: STOP, BAQUE, BRECHA (usuario assume: nao toca o celular), VISAO, GARI, VAPO. Usuario falou = pausar e responder.
- NOVA OPERACAO: sem estoque, 1 video por vez, PDA -> usuario aprova -> posta. Max 3 videos/conta/dia; 1 h entre posts no mesmo celular; ledger_dia.py proxima/pode/add. Monetizadas antes das pre-monetizadas.
- NICHO: lanca_bloco RECUSA video no canal errado (flavio.bomtempo e geopolitica; real378 e politica BR). Respeitar; nao forcar.
- CAPA sem nome proprio, 4-5 palavras; legenda >=5 palavras sem CTA; #brasilia proibida; setinha animada nos videos novos.
- TikTok travado no btn_video: aba lateral Reiniciar (nunca funcionou ainda); senao desligar/religar. Alerta 'fora da trilha (gmail,bluetooth)' costuma ser falso positivo da folha de compartilhar: rodar trilha.py antes de agir.
- Usuario posta manualmente quando o script falha: confirmar so pela palavra dele ('postou realN') com confirma_postagem.py --user N sim.

## 9. MODELO CAMPEAO
- (usuario 18/11 ~18h) MODELO CAMPEAO = video da snia.tramonta (real331, postado 18/11, usuario: "muito bem, possivelmente vai viralizar"). SEGUIR ESSE ESTILO, SO MODELO PADRAO: (1) take de VIDEO em cima; (2) FOTO MODIFICADA embaixo com efeito TREMULANDO/balancando (personagem de direita sorrindo/V da vitoria/maos pro alto; ex. Andre Mendonca; pode ser Moraes); (3) logo depois CUTOUT GIGANTE (Mendonca careca) de ponta a ponta; (4) segue o video com sequencias e efeitos; (5) VINHETINHA LATERAL na introducao (usuario pediu manter SEMPRE na intro). Implementado em hook_fx.py/intro_padrao.py (INTRO=1 padrao do montar_personagem). Nao inventar outro modelo; so ir melhorando a partir dele.
- (usuario 18/11) MATUTO PRODUZINDO VIDEO: quando ele for operar videos, usar modelo gpt-6-sol com esforco MEDIO (nao luna/high). Ate la o FRENTE monta os videos (Matuto falhou no 1o: gastou 190 mil tokens e nao entregou).
- (usuario 18/11 ~19h) PROIBIDO produzir video ate ser ensinado: so postagem/supervisao.

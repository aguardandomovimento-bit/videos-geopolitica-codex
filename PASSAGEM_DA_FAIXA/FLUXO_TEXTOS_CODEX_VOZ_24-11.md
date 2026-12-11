# FLUXO NOVO: VIDEOS A PARTIR DE TEXTO (usuario 24/11 14:08) - REGISTRO
Ideia do usuario: criar videos a partir de TEXTOS, nao so de audios extraidos.
1. O USUARIO da o ESCOPO (ex. hipotetico: "Texto emocionante de Bolsonaro emocionado no hospital!").
2. O FRENTE escreve o texto e ACIONA O CODEX (CapCut) enviando o texto.
3. O CODEX pega UM take qualquer do banco (so p/ iniciar o projeto), cola o texto, aplica a VOZ que o usuario selecionar (voz do CapCut) e SALVA o projeto.
4. O CODEX devolve ao Frente o video desse take + texto com a voz.
5. O FRENTE EXTRAI O AUDIO desse video e o usa no video do modelo janela (ja pronto: takes do banco, layout, etc.), INSERE A LEGENDA e fecha. Missao concluida.
## Notas
- Isso REVOGA/ajusta a regra de 19/11 "narracao sintetizada (TTS) banida": agora o TTS vem pelo CapCut (voz escolhida pelo usuario) por ORDEM NOVA dele; a voz_edge.py antiga continua banida.
- A transcricao (palavras com tempo) do audio gerado entra no montar_janela como audio_orig (Whisper), igual aos audios extraidos.
- Pendente: o usuario escolher a VOZ; testar com 1 texto; definir pasta de troca Frente<->Codex (CODEX\ ou troca_frente_codex\CANAL.md); cuidado com a cota do Codex (usa pouco: so projeto de voz).
- (24/11 19:20) Voz escolhida: ADAM. 1o escopo (Narudo, usuario posta manual; entregar na pasta contas\pereira): "Texto de geopolitica especulando possivel vinda de Trump ao Brasil para resgatar Bolsonaro, com CTA e gancho". Texto escrito em troca_frente_codex\pedidos\TEXTO_NARUDO_trump_resgate_24-11.txt e pedido registrado no CANAL.md. Proximo: receber mp4 do Codex, extrair audio, montar janela (marca Narudo) e copiar p/ G:\Meu Drive\contas\pereira.
- (24/11 19:25) FILA DE VIDEOS NOVOS (usuario): Fagner Zema (audio real10023, TikTok do Davi), Nando Nobre (audio novo da pasta Audios quando chegar), Narudo (texto Trump, voz Adam via Codex). Fazer um por vez apos o post do 416; apagar da pasta Audios cada audio usado.
- (24/11 19:33) Usuario: o video postado no Gustavo Malaco (397 ou 417, ele disse 'aquele') nao era pra postar; fazer MAIS UM video novo para Gustavo Malaco (marca Gustavo Malaco) na fila, depois de Fagner/Nando/Narudo.
- (24/11 19:39) FILA TOTAL DE VIDEOS NOVOS (usuario): Fagner, Nando, Gustavo Malaco, Narudo (texto Trump/Adam, via Codex), Cassio e Ronaldo (celular opina), Limeira Francisco e flavio.bomtempo (celular limeira/brasil), George Matias, Joao Marcelo = 10 videos; 'voando' = rapido. Audios: so real10023 e real411 disponiveis; aguardar os 49 da pasta Audios.
- (24/11 19:58) PESQUISA PEDIDA (depois dos videos): PC de mesa p/ producao em paralelo (R$ 6-8 mil), precos de placa de video, e se da p/ comprar bom PC pelo Mercado Livre (usados/novos, cuidados). Usuario so quer levantamento.
- (usuario 27/11 00:52) DEPOIS dos videos do banco de audios: Frente escreve TEXTOS p/ os nichos mais carentes (ex.: geopolitica) -> USUARIO APROVA -> Codex LOCAL (CapCut) aplica voz Adam/Bill/Dave + TRILHA do banco CapCut volume 15-20; legenda: Frente decide (padrao: Frente poe no montar_janela) -> Frente extrai audio e monta. Ordem da noite escolhida pelo Frente: limpeza maquina/PDA -> videos dos 30 audios novos -> banco (filtros + troca 1x1 IG/YouTube/TikTok/Wikimedia/FB) -> textos.
- (usuario 27/11 00:56) DETALHE DO CODEX: escolhe 1 midia aleatoria (take de ~2 s) so p/ abrir o projeto, insere o TEXTO com a voz escolhida (Adam/Bill/Dave) + trilha CapCut vol 15-20 e, se o Frente quiser, a LEGENDA customizada do CapCut; exporta/baixa o video, manda ao Frente e parte pro proximo. Frente extrai o audio e monta no janela.

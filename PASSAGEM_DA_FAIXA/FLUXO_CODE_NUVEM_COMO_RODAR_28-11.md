# FLUXO DO CODE NUVEM (claude.ai/code) - COMO RODAR E RETOMAR (registrado 28/11 15:40; usuario: "o code nuvem esta indo muito bem")
Objetivo: um Code em NUVEM produz os videos (modelo JANELA de alta qualidade) em paralelo, sem usar a CPU do PC; o usuario controla a sessao pelo CELULAR (app Claude / claude.ai/code) e o Frente (local) abastece e traz o resultado ao PDA.

## 1. Pecas (o que existe)
- Repo GitHub PRIVADO: github.com/manuspaciencia-code/videos-nuvem (conta manuspaciencia-code; Claude GitHub App instalado com acesso a todos os repos). Main tem o pacote-modelo: TAREFA.md, regras (.md), janela_contas.json, montar_janela.py, REFERENCIA_real402_aprovado.mp4, modelo_perfeito/ (NUVEM_TESTE_real10129.mp4, montar_nuvem.py, layout_nuvem.py, anim_nuvem.py, FONTES_MIDIAS.md, MODELO_PERFEITO.md).
- Sessao nuvem (Sonnet 5.5 medio, modo Automatico): claude.ai/code/session_01MB1Ytpv3hmTsi4ZEp3KT7L ("Video teste do audio real10129"), ambiente "videos-nuvem" (rede com hosts liberados: Commons, Agencia Brasil, Camara, Senado, YouTube(bloqueia download sem login), archive.org (hosts .ca bloqueados; usar curl), Flickr, Hugging Face p/ Whisper). Branch de trabalho da sessao: claude/nifty-albattani-xcwnjs; saidas em saida/ (saida/lote1/V01_..mp4 + RELATORIO_LOTE1.md); script do lote: producao/produzir.py (um video por conta a partir de config; Whisper p/ transcrever).
- Melhor video de IA = NUVEM real10129 (ver MELHOR_VIDEO_NUVEM_real10129_27-11.md). Para ALTA QUALIDADE: mandar a nuvem partir de modelo_perfeito/ e do video 01 do lote1.

## 2. Como CRIAR/RETOMAR do zero (se a sessao sumir)
1. Chrome (Edge do usuario logado em claude.ai e github.com; mcp claude-in-chrome): abrir claude.ai/code > Nova sessao > ambiente videos-nuvem > repositorio manuspaciencia-code/videos-nuvem (main). Modelo Sonnet 5.5 medio. (Se pedir 'Entre novamente para verificar seu dispositivo': SO O USUARIO faz o login; o Frente nao digita senha.)
2. Prompt inicial = conteudo de TAREFA.md (ver repo main): 1 video por audio, 1080x1920, 30 fps, 62-64,8 s (min 61), audio cortado em FIM DE FRASE, modelo JANELA (capa no quadro 0 sem nome proprio; 0-2 s split; 2-4 s cutout gigante 100% solido; transicoes todas diferentes; legenda queimada; tarja nome+cargo; 1-2 polaroids; poucos b-rolls casados; maioria video de personagem; marca d'agua = conta de destino, canto inferior esquerdo; setinha solida y~975 nos ultimos 10 s). Midia: a nuvem BAIXA sozinha (max 3 takes por video-fonte; sem repetir take/foto entre videos do lote; sem P&B/espelho/flash). Nao postar. Commit em saida/ na branch da sessao.
3. Modo de permissao: usuario pode por 'Auto'/'Bypass' no seletor do app (a nuvem nao muda sozinha). Mudancas de ambiente (liberar hosts) o usuario aprova no app.
4. A nuvem NAO consegue falar com a sessao local: tudo passa pelo Frente/navegador ou pelo usuario.

## 3. Como ABASTECER com audios (feito 28/11)
- Extrair mp3 dos mp4 da pasta G:\Meu Drive\Áudios (ffmpeg -vn libmp3lame 128k; para commit/upload pode ser 64k mono). Nome: b1_audio_NN.mp3 (scratchpad do Frente ...\scratchpad\bloco1).
- Anexar em claude.ai/code pela Chrome: mcp file_upload no <input type=file> OCULTO da pagina (find 'file input'); LIMITE 5 ANEXOS POR MENSAGEM e ~10 MB por chamada; depois digitar o texto e Enter (ou botao enviar). Upload de varios arquivos pelo GitHub (/upload/main) FALHA no commit no navegador: nao usar.
- Regra de contas (ordem): Gustavo Malaco, Ronaldo Batista, Nando Nobre, Joao Marcelo, Luiz Monteiro, Daniel Calabresa, Ricardo Machado Gomes, cassio.braga37, George Matias, Limeira Francisco, flavio.bomtempo, snia.tramonta, Fagner Zema (1 conta por video). Audios 13 e 14 foram desviados ao CODEX (Fagner Zema e snia.tramonta).
- Responder decisoes da nuvem no chat (ela pergunta: fotos vs takes, corte de audio sem fim de frase). Decisao dada: foto com Ken Burns onde faltar video; audio sem fim de frase: cortar no fim de frase ACIMA do minimo (nao abaixo de 61 s); fontes: Internet Archive, Flickr, Pexels, Pixabay, Agencia Brasil, Senado, Camara.

## 4. Como TRAZER o video ao PDA
- A nuvem commita na branch claude/nifty-albattani-xcwnjs (saida/lote1/V0N_Conta_b1_audio_NN.mp4).
- No Chrome (tab com github.com logado), navegar para: https://github.com/manuspaciencia-code/videos-nuvem/raw/claude/nifty-albattani-xcwnjs/saida/lote1/<arquivo>.mp4?download= (dispara o download; cai em C:\Users\namor\Downloads). Conferir ffprobe (1080x1920, h264+aac, 61-64,8 s) e copiar para G:\Meu Drive\PDA\NUVEM_<CONTA>_b1_audio_NN.mp4. Video 01 (Gustavo Malaco, 61,7 s) ja entregue.
- Depois de POSTADO: copiar o longo p/ G:\Meu Drive\FACEBOOK_OPINA_PARA_POSTAR e mover o resto p/ _lixo (ferramentas\para_lixo.py; so registra em REGISTRO_POSTADOS.csv videos CONSTATADOS).

## 5. Controle pelo CELULAR do usuario
- App/site claude.ai/code no celular mostra a MESMA sessao (Remote Control / lista de sessoes: 'Bug de video no PDA', 'Passagem de bastao...'). O usuario conversa com a nuvem diretamente por la; cartoes de permissao aparecem no app e SO ELE aprova. O Frente local tambem le/escreve na sessao via Chrome (tabs claude.ai/code).

## 6. Licoes (28/11)
- Nuvem mais lenta: ~15 min de render por video; Commons limita ritmo; YouTube bloqueia sem login. Pedir 1 video por vez e commit a cada um.
- O Frente nao deve ficar parado: enquanto a nuvem produz, postar/abastecer Codex.
- Sessao so recebe 1 mensagem por vez; esperar 'terminou a resposta' ou enfileirar (Ctrl+Enter).
- Repo/branch podem mudar: conferir 'saida/' pela URL tree/<branch>/saida/lote1.

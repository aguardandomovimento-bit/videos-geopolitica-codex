# MELHOR VIDEO JA FEITO POR UM CODE: real415 (22/11) — GUIA PARA OS PROXIMOS CODES
Veredito do usuario (22/11): "o melhor de todos os videos que um code ja fez; nenhum erro grave; e nem inseriu o Remotion ainda". Substitui o real418 como MODELO (o 418 foi o 2o melhor; sua receita continua valida: MODELO_JANELA_REAL418_22-11.md).

## ONDE ESTA TUDO
- Video: `modelos\modelo_JANELA_real415_MELHOR_DE_TODOS.mp4` (tambem no PDA `JANELA_LULA_real415.mp4`, conta Nando Nobre, 63,0 s)
- Script congelado EXATO: `PASSAGEM_DA_FAIXA\montar_janela_MELHOR_real415_22-11.py` (o vivo e `ferramentas\montar_janela.py`; backups v2..v16 em `extrair\_trabalho\montar_janela_v*_bak.py`; patches `patch_v6..v17.py`)
- Log e auditoria da montagem: `PASSAGEM_DA_FAIXA\log_janela_415.txt`, `auditoria_real415_janela.txt`
- Templates das 14 contas: `ferramentas\gera_templates_contas.py` -> `ferramentas\janela_contas.json`; tabela em `TEMPLATES_POR_CONTA_22-11.md`; referencia visual `TEMPLATE_LAYOUT_GUSTAVO_MALACO_real419.png`
- Ferramentas de banco: `ferramentas\ig_busca.py`, `pos_download.py`, `alimenta_broll.py`, `extrair\_trabalho\baixa_pasta.sh` (copias em PASSAGEM_DA_FAIXA), `extrair\_trabalho\limpa_rosto.py`, `ferramentas\peneira_banco.py`
- Destino por conta: `DESTINO_VIDEOS_POR_CONTA.csv` + `ferramentas\baixa_do_pda.py`
- Receita detalhada de estrutura: `MODELO_JANELA_REAL418_22-11.md` (secoes 1-9). Este documento = o COMO FAZER e as LICOES.

## A RECEITA EM 12 PASSOS (1 video por vez, nunca em lote)
1. **Escolher o audio**: audio ORIGINAL de terceiros ja extraido, do PDA/banco de audios, ainda NAO usado (conferir `REGISTRO_POSTADOS.csv` e `_lixo\2026-11-22_usados_extraidos`). Nunca TTS, nunca trilha propria. Nada de audio com Saddam.
2. **Duracao 62-64 s**: `audios\realN.mp3` pode ter 65-95 s. Procurar no JSON do Whisper (`extrair\_audio\realN_orig.json`) um fim de frase/clausula entre 62 e 64 s e cortar com `ffmpeg -t <seg> -af afade=t=out:st=<seg-0.3>:d=0.3`; guardar o original em `_lixo\2026-11-22_audio_original_completo`. Ex.: 415 cortado em "ja bateu R$ 11 trilhoes" (62,95 s); 419 em "para que eles fossem votar" (64,95 s). 64,7 s ja foi aceito pelo usuario como "na media".
3. **Escolher a conta (a MARCA D'AGUA DEFINE O DESTINO do video)**: uma das 14 com template (`janela_contas.json`). O script mostra quantos videos pendentes cada conta tem e recusa a 4a (limite 3 posts/dia/conta; exit 7). NAO repetir a mesma conta em varios videos: distribuir (erro de 22/11: Gustavo Malaco ficou com 3). Casar nicho: geo = Limeira, Bomtempo, George, Joao Marcelo; politica = Ronaldo, Gustavo, Nando, Ricardo; personalidade = Luiz, Snia, Cassio, Fagner, Daniel (ver `ferramentas\contas_tipo.py`).
4. **Rodar a montagem**: `MARCA="<conta>" CAPA_TITULO="linha1|linha2" ferramentas\.venv-whisper\Scripts\python.exe ferramentas\montar_janela.py <N> <pessoa_principal> extrair\postar\v3_real<N>_janela.mp4` (redirecionar saida p/ arquivo de log; nunca pipe com head/tail).
5. **Se parar com exit 3 = DEMANDA** (pessoa citada >=2x com <6 takes, ou tema de b-roll com <3 clipes): baixar no Instagram ANTES de montar (passo "BANCO" abaixo). SEGUIR=1 so se nao der para baixar (completa com antagonistas > aliados > associados do tema). Falsos positivos (ex.: "idosos", "pessoas") podem ser ignorados com SEGUIR=1 depois de baixar o que importa.
6. **Exit 4** = video aprovado (nao refaz; REFAZER=1 so com ordem). **Exit 5** = ja ha montagem rodando (1 por vez). **Exit 6** = conta sem template. **Exit 7** = conta com 3 pendentes.
7. **Ler a AUDITORIA** (impressa no fim e em `extrair\_trabalho\auditoria_realN_janela.txt`): tudo OK. A unica falha tolerada e duracao ligeiramente fora de 62-64 s. Qualquer outra FALHOU = corrigir antes de entregar.
8. **OLHAR o video (voce, nunca enviar ao usuario)**: gerar folha de quadros (ffmpeg -ss t -frames:v 1, hstack) em 0,3 s / ~10 / 20 / 33 / 46 / 61 s e conferir: take inicial com ROSTO INTEIRO; rodape sem sobreposicao; cabecalho sem sobrepor AO VIVO; legenda legivel; seta na altura certa; b-roll casando com a fala.
9. **Entregar**: copiar para `G:\Meu Drive\PDA\JANELA_<PESSOA>_real<N>.mp4` (se substituir versao, mover a antiga para `_lixo\2026-11-22_refeitos_pda`).
10. **Limpar**: mover para `_lixo\2026-11-22_usados_extraidos` o audio (`audios\realN.mp3`, `realN_orig.mp3`) e a pasta de trabalho `extrair\_trabalho\janela_realN` (ordem do usuario: apagar o extraido depois de usar; apagar = mover p/ _lixo; o usuario esvazia).
11. **Registrar**: o script ja grava o destino em `DESTINO_VIDEOS_POR_CONTA.csv` (pendente). Anotar em REGRAS_PERMANENTES/ESTADO o que mudou.
12. **Aguardar aprovacao**. Aprovado = acrescentar `realN` em `extrair\_aprovados_janela.txt` e seguir para o PROXIMO audio (nunca refazer aprovado).

## BANCO POR DEMANDA (como se atende a exit 3)
- Chrome com Instagram logado (tab ja aberta; `mcp__claude-in-chrome`). Busca: `https://www.instagram.com/explore/search/keyword/?q=<nome SEM ACENTO>` (com acento ou muito longa volta VAZIA; se vier vazio tentar outra palavra; nao insistir muito — risco de bloqueio). JS da pagina (esperar 8 s, rolar 25x) devolve os ids `/p/` ou `/reel/`.
- Pessoa: `extrair\_trabalho\baixa_pasta.sh <pasta> <ids...>` = `ig_busca.py baixar` (1 take por fonte) + `pos_download.py` (conferencia de rosto -> pessoa errada vai p/ _lixo; peneira max 3 por fonte; troca 1x1 do YouTube ruim; MIN_FICAM impede a pasta de encolher; pasta nova nao troca). Criar `banco_novo\<pasta>` antes se nova e registrar ALIAS no montar_janela (ex.: felipe->luis_felipe).
- B-roll: `ferramentas\alimenta_broll.py <tema> <ids>` (5 s do meio, 1080x1920, sem audio) -> `broll\<tema>\`. Vocabulario fala->tema em `BM_ALL` (policia, prisao, urna, dinheiro, idosos, tribunal, congresso, mansao, multidao, mapas, cidades, bandeiras...). Tema novo = acrescentar palavras no BM_ALL.
- Nada se apaga de vez; ruins -> `_lixo\banco_limpeza_<data>` com manifesto. Banco so por demanda (nunca baixar aleatorio) — EXCETO quando o usuario mandar uma rodada (22/11 madrugada).

## O QUE O VIDEO TEM (e por que funcionou)
- Layout base unico (do real419, "design perfeito") com cores SATURADAS por conta (nada pastel/branco/transparente), elementos opacos, nada sobreposto.
- Take inicial conferido com prioridade (rosto inteiro; crop centrado no rosto com YuNet; troca automatica de take).
- Capa no 0 s com manchete que fica 0,6 s e sai deslizando para baixo; punch-in suave de zoom (1,00->1,11->1,00) + cutout gigante com rosto cruzando; so 1 cutout na timeline + 4 tarjas nome/cargo + 2 polaroids (foto em moldura inclinada flutuando).
- Rateio probabilistico pela transcricao (415: pessoas 74% | fotos 13% | animacao 6% | b-roll 6%); fotos SEMPRE com zoom/pan, "cover" sem achatar; take curto estica/congela (nunca loop); animacoes 2D em 6 estilos sem repetir; b-roll so quando a palavra casa.
- 30 transicoes xfade todas DIFERENTES (grupos de 8); legenda ASS no estilo da conta; seta GROSSA e SOLIDA 10 s antes do fim em y=975 (linha do "seguir" pelo mapeamento do TikTok); marca circular a esquerda; audio loudnorm sem trilha.

## LICOES (erros reais de 21-22/11 -> como o script ja evita)
1. Lote de 14 paralisou a maquina e tudo foi rejeitado -> 1 video por vez (lock exit 5).
2. Foto achatada (scale CWxCH sem manter proporcao) -> cover + crop; take curto em loop gerava emenda -> tpad/estica.
3. Elementos translucidos / branco / pastel -> tudo opaco e saturado; seta fina -> grossa e solida.
4. Legenda ASS estava com estilo fixo ignorando o sorteio -> estilo vem do template da conta.
5. Capa cortada (titulo grande) -> fonte reduz ate caber; manchete que sumia seca -> sai com animacao; zoom que "entrava mal" -> punch-in com seno.
6. Decoracao sobrepondo texto no rodape (brilho/hex/linhas/estrelas) -> posicoes seguras; data do cabecalho some se nao couber.
7. Take inicial recortado (rosto cortado na fonte) -> deteccao de rosto inteiro + auditoria dedicada.
8. Marca de conta nao monetizada -> so as 14 com template; a marca define o destino; nao concentrar numa conta.
9. Cutouts em excesso -> 1 + mescla com tarja/polaroid; "nao rejeitar cutout, so pontuar" (`extrair\_cutout_scores.json`).
10. Banco: nunca baixar aleatorio, 1x1, max 3 por fonte, conferir rosto; acento na busca do IG = vazio.
11. Respostas curtas; falou o usuario = pausar e responder; registrar NA HORA; nunca enviar prints (so 1 da postagem + 1 do desligamento quando houver postagem).
12. Aprovado nao se refaz; letreiro de terceiros nos takes nao e falha.

## POSTAGEM / PDA
- So postar/ligar celular/Drive com ORDEM EXPRESSA do usuario. A marca d'agua = conta de destino (`DESTINO_VIDEOS_POR_CONTA.csv`).
- Videos novos no PDA saem UM POR UM, conforme voce posta COM AUTORIZACAO do usuario: `python ferramentas\baixa_do_pda.py <realN> postado` (move p/ `_lixo\<data>_postados_pda`, marca o CSV). Videos antigos rejeitados no PDA (PILOTO_*/TESTE_*) ficam ate ordem.

## PENDENCIAS (oportunidades)
- **Remotion** (`animacoes\`, Remotion 4 instalado): ainda NAO integrado; proposta = contador de valor (dolar/prazo/pena), cartao de citacao, linha do tempo de data, como insercao pontual ligada a fala (o usuario quer "dinamizar ainda mais, sempre contextualizado com a narracao").
- Estender a auditoria de rosto inteiro para TODOS os takes; cortar audio automatico em fim de frase 62-64 s; automatizar `ig_busca` sem passos manuais; checar contagem de b-roll >= 3 por tema.

## ATUALIZACAO 22/11 noite (patch_v19: "todas as melhorias sugeridas")
- **Corte automatico do audio**: se >64,4 s o script corta no ultimo fim de frase entre 62,0 e 64,8 s (senao virgula; senao ultima palavra <=64,5 s), com fade de 0,3 s; original em `_lixo\2026-11-22_audio_original_completo` (SEM_CORTE=1 desliga). Nao precisa mais cortar na mao.
- **Auditoria de rosto em TODOS os takes de pessoa + sem take repetido**: o script troca por outro take da pessoa quando o rosto nao esta inteiro ou o take ja foi usado (imprime "auditoria de takes: trocados N | distintos M").
- **REMOTION integrado**: composicao `InsertDados` (animacoes\src\InsertDados.tsx, registrada em Root.tsx; copia em PASSAGEM_DA_FAIXA\remotion_InsertDados) = contador de valor animado (prefixo R$, numero, unidade, barra, seta, legenda da fala). `make_remotion()` em montar_janela.py acha o numero na janela da fala e renderiza com `animacoes\node_modules\.bin\remotion.cmd render src/index.ts InsertDados <saida> --props=<json>`; se falhar cai na animacao 2D. Rotulo = assunto citado antes do numero (DOLAR, DIVIDA, JUROS, PENA, PRAZO...). Proximas composicoes (nao feitas): cartao de citacao, linha do tempo de data, mini-mapa com pino, enquete.
- **B-roll `redes`** (tiktok, instagram, x, google, internet, celular...): vocabulario criado em BM_ALL, MAS a pasta `broll\redes` esta VAZIA (buscas no Instagram voltaram vazias em 22/11 ~14:40): baixar na madrugada (`alimenta_broll.py redes <ids>`), senao o script para pedindo demanda.
- Copia do montador desta versao: `PASSAGEM_DA_FAIXA\montar_janela_COM_REMOTION_22-11.py`.

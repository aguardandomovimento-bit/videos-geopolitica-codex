# Produção JANELA: acertos e fluxo de continuidade (27/11)

## Estado e referência

- O usuário disse que o último vídeo do lote de quatro ficou **top**. Referência visual: `G:\Meu Drive\PDA\SNIA_FLAVIO_TRUMP_JANELA_27-11.mp4`. Os demais vídeos desse lote foram entregues para avaliação; esta nota não os declara aprovados.
- Base de montagem: `PASSAGEM_DA_FAIXA\montar_janela_MELHOR_real402_22-11.py`, preservada. Configurações por vídeo entram em `ferramentas\montar_janela_codex_novo.py` por `JANELA_CFG`; evitar editar a base a cada tema.
- A identidade visual da conta vem de `ferramentas\janela_contas.json`. Não reutilizar o mesmo layout para contas distintas.
- O TikTok enviado é **fonte de áudio**. Nunca usar seus quadros como base da imagem final. Buscar takes de personagens e tema em `banco_novo`; quando faltar pessoa citada, preparar acervo temporário em `extrair\_trabalho`, com fonte identificada.

## O que funcionou no lote de quatro

1. Transcrever o áudio e marcar os trechos por pessoa antes de escolher mídia. O mapa `alvos` do `JANELA_CFG` fixa a pessoa de cada janela de aproximadamente 2 segundos **antes** de o script consumir os arquivos. Alterar o mapa depois da seleção deixou Rubio sem clipes no trecho correto; a correção preventiva resolveu.
2. Priorizar vídeos reais de pessoas (cerca de 75–80% das janelas). Fotos, animações e b-roll são complementos pontuais; limitar animações a duas. Usar arquivos e trechos diferentes, sem repetir o mesmo take.
3. Conferir rosto e contexto em uma folha interna dos candidatos. Não confiar apenas no nome do arquivo: uma fonte rotulada como Nunes Marques mostrava outra pessoa e foi excluída.
4. Preservar o projeto JANELA: fundo colorido e próprio da conta, manchete breve no quadro zero, tarjas e polaroides sem cobrir a face, legendas, aproximadamente 30 transições distintas, seta final e marca circular inferior.
5. Montar o split de 0–2 s e o cutout móvel de 2–4 s com `ferramentas\postprocess_intro_codex.py`. O usuário observou colisão visual no quadro inicial: a linha de 8 px e o crop inferior em y=350 cortavam a cabeça. O script agora usa separador de 32 px e crop inferior y=0 por padrão; `INTRO_BOTTOM_Y` permite ajustar por fonte. Conferir quadro 0 e 1 s de cada render **antes** de exportar o vídeo completo.
6. O MP4 final deve ter 1080×1920, 30 fps, áudio AAC e duração adequada à conta monetizada. Conferir com `ffprobe`, visualizar internamente a folha e comparar SHA-256 do arquivo local com o copiado ao PDA.

## Caminho rápido por vídeo

1. Escolher uma conta e um áudio ainda não usado. Copiar/transcrever apenas quando necessário; aproveitar o JSON já entregue pelo Frente.
2. Cortar cauda e encerrar em frase completa; se alterar a velocidade ou o início, ajustar timestamps das palavras no JSON. Tratar trechos sensíveis indicados pelo Frente antes de montar.
3. Criar um JSON pequeno `cfg_<real>.json` com `aliases`, `alvos` (índice de janela → personagem), `acervo` temporário e `exclude` para clipes visivelmente errados. A configuração evita reescrever o script.
4. Definir `MARCA`, `CAPA_TITULO`, `JANELA_CFG`, `SEGUIR=1` quando a falta pontual já foi avaliada, e `DESTINO_OK=1` apenas quando o destino já está autorizado pelo usuário. Rodar `ferramentas\montar_janela_codex_novo.py <real> <principal> <base.mp4>` **um vídeo por vez**.
5. Conferir o relatório de rateio e os trechos críticos. Renderizar primeiro os 4 s de abertura com `postprocess_intro_codex.py`; corrigir posição dos rostos e separação do split. Depois renderizar o MP4 integral.
6. Conferir duração, áudio, resolução, quadro inicial e trechos de personagens. Copiar ao PDA e comparar SHA-256. Escrever no `troca_frente_codex\CANAL.md`; **não postar**. Só o usuário aprova ou recusa.

## Tempo, tokens e máquina

- O lote de quatro mediu 12:08:55–12:49:54 BRT, 40min59s entre a primeira extração e o último arquivo no PDA. O maior retrabalho foi o acerto de fonte, a sincronização do roteiro visual e a correção da abertura.
- A sessão não fornece medição exata de tokens por vídeo. Para reduzir consumo: enviar ao editor somente transcrição, mapa de 31 janelas, caminhos dos takes e configuração curta; usar logs resumidos, folha interna e prévia de 4 s; abrir sessão nova com este registro quando o contexto crescer.
- Renderização FFmpeg disputa CPU e calor com postagem MoreLogin. Preparar transcrição, mídia e roteiro durante a postagem; renderizar sequencialmente quando a máquina ficar livre. Não fazer duas montagens simultâneas.
- Mover para `_lixo` por `ferramentas\para_lixo.py` somente os áudios usados autorizados. Preservar vídeos entregues, fontes e `banco_novo` até ordem específica.

## Lote seguinte recebido

- Frente entregou `real10131` → João Marcelo (Macron/agro), `real10132` → Ronaldo Batista (Flávio/Moraes), `real10133` → Nando Nobre (Lula/Jair), `real10130` → Daniel Calabresa (Janones). O usuário acrescentou `https://vt.tiktok.com/ZSsSa5584/` (Moraes/Pacheco/Messias), editado para Fagner Zema.
- **Concluído e entregue ao PDA, sem postagem:** `CODEX_FLAVIO_RONALDO_BATISTA_real10132.mp4`, `CODEX_LULA_JAIR_NANDO_NOBRE_real10133.mp4`, `CODEX_MACRON_AGRO_JOAO_MARCELO_real10131.mp4`, `CODEX_JANONES_DANIEL_CALABRESA_real10130.mp4`, `CODEX_MORAES_PACHECO_FAGNER_ZEMA_real52606.mp4`. A avaliação cabe exclusivamente ao usuário.

## Aprendizados novos deste lote

- **Forçar personagem depois dos inserts.** O mapa `alvos` fixou a intenção, mas a escolha automática esgotou clipes de Pacheco e Messias e substituiu alguns por Moraes. `force_files_final` em `JANELA_CFG`, aplicado depois de fotos/animações/b-roll, resolveu sem repetir arquivo.
- **Conferir texto embutido na mídia.** A folha em intervalos de 10 s encontrou Lula com letreiros sobre Janones/Flávio e Janones com manchetes alheias. A correção foi `exclude`, `force_files` e, quando bastou, um recorte temporário só do rosto. Não alterar o banco original.
- **Prévia curta antes do render integral.** Os 4 s revelaram cortes de testa, rosto inferior fora do split e imagens de gado longe do enquadramento. Ajustes `INTRO_TOP_Y`, `INTRO_BOTTOM_Y`, `INTRO_SINGLE_Y` e `INTRO_CUTOUT_H` ficaram por vídeo; a abertura aprovada em prévia foi usada no MP4 final.
- **Coordenação do notebook é parte do prazo.** Houve longas pausas enquanto o Frente postava. Audio, roteiro, acervo e prévias leves puderam ser preparados nesse intervalo; renderizações pesadas começaram após a janela de postagem. Para o próximo lote, combinar antes com o Frente uma janela exclusiva curta para todas as renderizações sequenciais.
- Os cinco áudios derivados foram movidos por `para_lixo.py` para `_lixo` após entrega; originais do Frente, transcrições e MP4s foram preservados.

## Ordem nova do usuario (28/11)
Nos proximos videos, o Codex nuvem pesquisa e baixa sozinho as midias de personagens e contexto. E proibido pedir midias ao Frente/Code. A fonte de referencia serve somente para extrair audio. O pedido de clipes de artistas ao Frente em 28/11 foi cancelado.

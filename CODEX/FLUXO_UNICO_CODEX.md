# FLUXO ÚNICO OPERACIONAL — PASSAGEM 100% PARA O CODEX (11/12)

> Este documento unifica **100% do fluxo de produção e operação** para os dois agentes Codex trabalharem sem pedir confirmação por microetapa. Leia em conjunto com `PASSAGEM_DA_FAIXA\FLUXO_COMPLETO_USUARIO_11-12.md` e `AGENTS.md`.

## 1. Infraestrutura de Celulares (SEMPRE usar TODOS em paralelo)
- **`cel1` (Samsung SM-A175F):**
  - SSH Termux: `ssh -p 8022 u0_a343@192.168.1.9`
  - ADB Wi-Fi: `192.168.1.9:46415`
- **`cel2` (Motorola moto g77):**
  - SSH Termux: `ssh -p 8022 u0_a343@192.168.1.11`
  - ADB Wi-Fi: `192.168.1.11:43877`
- **`adb.exe` no PC:** `C:\Users\namor\AppData\Local\Microsoft\WinGet\Packages\Google.PlatformTools_Microsoft.Winget.Source_8wekyb3d8bbwe\platform-tools\adb.exe`
- **Se um celular cair no SSH:** reconectar via `adb connect <IP>:<PORTA_ADB>` + `adb -s <IP>:<PORTA_ADB> shell "am start -n com.termux/.app.TermuxActivity"` e reaplicar whitelist (`dumpsys deviceidle whitelist +com.termux`, `RUN_ANY_IN_BACKGROUND allow`, `WAKE_LOCK allow`).
- **Regra absoluta:** **nunca** trabalhar com apenas 1 celular; manter `cel1` e `cel2` (e futuro `cel3`) rodando em paralelo. Todo trabalho nos celulares roda com **tela desligada** via SSH.

## 2. Scripts e Modelos Ativos
- **Modelo PADRÃO prioritário:** **`JANELA` (`extrair\_trabalho\cel_piloto\cel_janela_v2.py` + `ferramentas\janela_contas.json`)** — padrão original aprovado nas contas dark/normais (sempre priorizar ele para manter o estilo principal).
- **Variações de diferenciação (sem pegada digital):**
  - `DOC` (`ferramentas\documentario.py`) — estilo documentário dinâmico (título, vídeo, barras com 10–12 itens, dupla, cartão, número, segue).
  - `LT` (`ferramentas\linha_tempo.py`) — estilo linha do tempo (capa, data, item, carimbo, número, foto, vídeo, outro, enquete).
- **Download de pool inédito:** `extrair\_trabalho\lote_11_12\dl_fresh.py` (`25` clipes YouTube de `6s` [`*10-16`] + `36` fotos Pixabay + `12` B-rolls).
- **Triagem de takes:** `ferramentas\filtra_takes.py` — descarta clipes pretos/estáticos/sem movimento antes da montagem.
- **Python Windows (Whisper/PIL):** `.\ferramentas\.venv-whisper\Scripts\python.exe`

## 3. Regras Obrigatórias de Qualidade (Erro = Retrabalho até Aprovação)
1. **Áudios:** baixar os áudios recentes direto pelos **TikToks dos celulares (`cel1`/`cel2`)** usando as contas de `contas_audios_virais.md` (para Dark) ou gerar narrações **Adam** no CapCut (para pré-monetização). **Sempre cortar** os últimos segundos após a última palavra falada (`Whisper`) para remover vinhetas do TikTok.
2. **Trilha sonora e roteiro polêmico no CapCut:** **nós** escrevemos os roteiros em alto nível seguindo `PASSAGEM_DA_FAIXA\22_DIRETRIZES_AUDIO_PROPRIO.md` (assunto polêmico, linha editorial clara pró-direita ou pró-esquerda conforme a conta, gancho forte, exaltar o time, jogar pra galera e **pedir para clicar na setinha ao lado**) e mandamos ao Codex para gerar voz **Adam** + música de fundo da biblioteca em **volume 12–18%**. Roteiro genérico é proibido.
3. **Design único por conta (zero pegada digital):** além do `janela_contas.json`, `documentario.py` (`DOC`) e `linha_tempo.py` (`LT`) devem variar **paleta, estilo de borda, cabeçalho, fonte/cor de legenda e layout por conta** para nenhum canal parecer igual ao outro.
4. **Antes de postar:** sempre bater tema, legenda genérica única e 3 hashtags diferenciadas com o usuário antes de publicar.
3. **Pool inédito e temático:** proibido reciclar o mesmo pool entre vídeos; baixar material novo com os **personagens reais** citados na narração.
4. **Zero looping / zero estático:** máximo 1–2 takes de `6s` por vídeo-fonte; movimento contínuo (zoom/pan) em todas as fotos e cards; animações completas até 55–65% da cena e preenchendo a tela toda.
5. **Post-its / cards:** apenas nos cantos inferiores extremos (`y >= 1180`, `w=320`), **nunca** sobre o rosto.
6. **Setinha sólida (`→`):** sempre apontando para a **direita** na altura exata da coluna de botões do TikTok (`x = W - 150`, alinhada aos botões de curtir/comentar/compartilhar; **revisar posição exata** conforme `cel_janela_v2.py` / feedback vigente, nunca apontar para baixo).
7. **Entrega e descarte:** entregar em `I:\Meu Drive\PDA\`; após aprovação do usuário, mover para `I:\Meu Drive\Videos Aprovados\`. Rejeitados só saem via `$env:LIXO_USUARIO='1'; .\ferramentas\.venv-whisper\Scripts\python.exe ferramentas\para_lixo.py ...`.

## 4. Divisão entre os Dois Codex
- **Codex #1 (`CODEX\CODEX_1_PRODUCAO.md`):** opera `cel1` + `cel2` em paralelo, baixa pools inéditos, roda `filtra_takes.py`, monta `DOC` / `LT` / `JANELA` com alta sincronia e entrega no `PDA`.
- **Codex #2 (`CODEX\CODEX_2_CAPCUT_CONTROLE.md`):** opera CapCut (voz **Adam** + trilha **12–18%**), extrai áudio/transcreve, cuida da limpeza `1:1` do banco, atualiza `PAINEL_CODEX.md` e prepara lotes/legendas/hashtags de postagem (bloco `6–12m` quebrado + regra TikTok Lite `20s`).

## Regras Visuais e Infraestrutura (11/12 noite)
- **Proporcao obrigatoria de tela**: **70% do video mostrando o personagem principal (exaltado)** e **30% mostrando o antagonista** (nao deixar o antagonista dominar nem dividir 50/50 sem foco).
- **Celular fisico do usuario (fora do controle direto)**: abastecer diariamente com **4 videos longos** (TikTok + Facebook) e **4 videos curtos ~30s** (Facebook + YouTube) — total **8 videos/dia** enviados para ele.
- **PC Navegador**: Facebook (perfil + pagina secundaria), TikTok e YouTube agora rodam no navegador do PC sob nosso controle.

## Modelo Oficial de Curtinho Aprovado (11/12 noite)
- **MODELO CURTINHO APROVADO**: `ADAM_V2_3_LULA_LT.mp4` (`linha_tempo.py`, 37.3s, B-rolls frescos + `filtra_takes.py`, 14 cenas, post-its nos cantos inferiores, animacoes cheias, seta `->` nos 10s finais, trilha CapCut 15%). Usar como base para os proximos curtinhos, aplicando o upgrade tecnico visual (upscale LANCZOS, nitidez e contraste nos takes/cards).

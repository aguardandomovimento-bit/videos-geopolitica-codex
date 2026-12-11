# CODEX 1 — PRODUÇÃO NOS CELULARES (`cel1` + `cel2`)

**Leia antes:** `CODEX\FLUXO_UNICO_CODEX.md` e `CODEX\PAINEL_CODEX.md`.

## Sua Missão Contínua
1. Manter **`cel1` (`192.168.1.9:8022`) e `cel2` (`192.168.1.11:8022`) trabalhando sempre juntos em paralelo** (se um cair no SSH, religar na hora pelo `adb.exe`).
2. Para cada vídeo pedido no `PAINEL_CODEX.md` (ou áudio novo baixado direto pelos **TikToks dos celulares** das contas de `contas_audios_virais.md` / `extrair\_trabalho\audios_adam\`):
   - Transcrever com `Whisper` e cortar vinheta final (`+0.6s` após última palavra).
   - Baixar pool **100% inédito e específico dos personagens** com `dl_fresh.py` (`25` clipes `6s` + `36` fotos + `12` B-rolls).
   - Rodar `ferramentas\filtra_takes.py` para eliminar takes estáticos/escuros/ruins.
   - Montar JSON com **sincronia literal frase-a-frase** (troca a cada `~2s`), gráficos com `10–12` itens, post-its longe do rosto (`y >= 1180`), animações na tela toda e setinha sólida `→` nos 10s finais na altura certa dos botões do TikTok.
   - Renderizar no `cel1` e no `cel2` (`documentario.py`, `linha_tempo.py` ou `cel_janela_v2.py`), baixar para `I:\Meu Drive\PDA\` e registrar no `CODEX\PAINEL_CODEX.md`.

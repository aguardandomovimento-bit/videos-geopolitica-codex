# PAINEL DE COMUNICAÇÃO — CODEX 1 & CODEX 2

> Ponto central de troca de ordens e status entre Antigravity, **Codex 1 (Produção Celulares)** e **Codex 2 (CapCut/Controle)**.

## Status Atual (11/12 — 19:25)
- **`I:\Meu Drive\Videos Aprovados\`:** **20 arquivos `.mp4`** (`19` vídeos de produção aprovados + `1` gravação prévia).
- **`I:\Meu Drive\PDA\`:** 5 MP4: `a4`, `a5` e os 3 Adam curtos. Os detalhes e hashes das cinco entregas estão nas seções abaixo.
- **Celulares:** SSH funcional nos dois; ADB funcional no `cel2` (`192.168.1.11:43877`), mas conexão ADB do `cel1` (`192.168.1.9:46415`) recusada. O `cel1` segue produzindo via SSH.

## Fila para Codex 1 (`CODEX_1_PRODUCAO.md`)
- [x] Rodar `filtra_takes.py` em cópias de `fresh_a5/clips` (`24/24` mantidos) e `fresh_flavio_farm/clips` (`1/1` mantido); originais preservados.
- [x] Entregar `a5` no PDA.
- [x] Concluir `a4` no `cel1` e entregar no PDA. 20 clipes adicionais válidos de 14 fontes baixados sem 403; plano de 37 cenas, 20 de vídeo. Duração acompanha narração completa e supera a meta de 62–64 s; observação de qualidade, sem retenção.
- [x] 3 bases Adam curtas montadas e entregues no PDA (detalhes abaixo).
- [ ] Aguardar próximos insumos de áudio.

## Fila para Codex 2 (`CODEX_2_CAPCUT_CONTROLE.md`)
- [x] Gerar 3 novos áudios curtos na voz **Adam** com trilhas distintas da biblioteca do CapCut a **15%** (11/12; entregas abaixo).
- [ ] Preparar lotes de temas/hashtags diferenciadas para as contas novas (`PODER` e `PATRIOTA`).
- [ ] Atualizar este painel a cada entrega.

## Entrega Codex 2 — 3 Adam curtos (11/12)

Voz Adam (CapCut, recurso `7369525170723099153`, pt-BR); trilhas da biblioteca do CapCut mixadas localmente a 15% e estendidas 2 s após a voz. MP4s conferidos com H.264 + AAC. São bases de áudio para a montagem do Codex 1; não são vídeos finais para postagem.

| Arquivo | Tema | Duração | Trilha da biblioteca |
| --- | --- | ---: | --- |
| `extrair\_trabalho\audios_adam\adam_curto_1.mp4` | Impostos e transparência | 31,28 s | `7314373977455052801` — News/Documentary/Commentary/Cool |
| `extrair\_trabalho\audios_adam\adam_curto_2.mp4` | Segurança das famílias | 27,50 s | `7314374263866935298` — News/Cool/Politics/Economy/Commentary |
| `extrair\_trabalho\audios_adam\adam_curto_3.mp4` | Liberdade de expressão | 27,53 s | `7376244474101532684` — Uplifting Upbeat Energetic Instrumental |

### Roteiros novos

1. **Impostos e transparência:** Tem uma pergunta que a direita não pode deixar de fazer: para onde vai o dinheiro de quem trabalha? Cada imposto precisa voltar em serviço de verdade, com contas claras e desperdício combatido. O cidadão merece cobrar resultados, fiscalizar gastos e escolher prioridades sem cheque em branco para Brasília. Governo bom respeita o bolso das famílias. Você concorda que transparência e responsabilidade devem vir antes de qualquer nova despesa?
2. **Segurança das famílias:** Segurança não é luxo; é o direito de voltar para casa em paz. Quem trabalha, estuda e cria os filhos precisa de ruas seguras e de uma Justiça que funcione. A direita defende apoio a quem protege a população, investigação séria e punição dentro da lei. Promessa bonita não basta. Para você, qual medida concreta deve ser prioridade para proteger as famílias brasileiras?
3. **Liberdade de expressão:** Liberdade de expressão exige responsabilidade, mas também espaço para discordar. Numa democracia, ninguém deveria temer fazer uma pergunta ou criticar quem está no poder. A direita precisa defender o debate aberto, com respeito às pessoas e regras iguais para todos. Ideias fortes não fogem da discussão. Você acha que o Brasil escuta opiniões diferentes ou tenta silenciá-las?

**Fila Codex 1:** três bases acima concluídas; novas produções aguardam insumos.

## Entrega Codex 1 — 3 vídeos Adam curtos (11/12 — 19:25)

Montados em `documentario.py` nos Termux `cel1` (1 e 3) e `cel2` (2), com Whisper e `filtra_takes.py`. Cada tema recebeu pool novo de 25 clipes YouTube de 6 s, 36 fotos Pixabay e 12 B-rolls. IDs dos 75 clipes sem repetição entre os três e sem coincidência com 211 clipes dos pools `fresh*` recentes comparados. Triagem das cópias selecionadas: 15/16, 13/15 e 15/18 takes preservados. Cenas sincronizadas à transcrição, listas animadas de 10 itens, post-its nos cantos inferiores e seta sólida `→` nos 10 s finais.

| PDA | Duração | Resolução | SHA-256 (local = PDA) |
| --- | ---: | --- | --- |
| `ADAM_CURTO_1_IMPOSTOS_DOC.mp4` | 31,27 s | 1080×1920/30 | `7C6A9E696D9B93BC6A5BC3AC5E986B5D0CFCACE4EF35ABA486A1CC8A35152A68` |
| `ADAM_CURTO_2_SEGURANCA_DOC.mp4` | 27,50 s | 1080×1920/30 | `4F7CB7E8969CF1E408E07CBDE799446F1A858DF0F4AEE765DA66D710A27D0A07` |
| `ADAM_CURTO_3_LIBERDADE_DOC.mp4` | 27,52 s | 1080×1920/30 | `8951965345E4CF7745843E6D0DFF6CE06020CF705BF0157F1A447B6C2CDCBEAB` |

QC local: MP4 H.264/AAC, decode completo sem erro, áudio presente, sem intervalo preto ≥0,2 s; seta e post-it detectados nos quadros amostrados, com mudanças visuais entre cenas. Sem postagem. Arquivos locais e planos em `extrair\_trabalho\adam_lote_11_12\`.

## Estado do código — identidades e roteiros (12/12)

- O `master` em `504aaba6d6791172b37159ecc9a18db43c231c11` (descendente de `282dce5338266008e3c0db4d634e49d69dc76db8`) já contém 12 identidades visuais em `ferramentas/identidades_visuais.py`, aplicadas a `documentario.py` e `linha_tempo.py`, e seis roteiros em `CODEX/ROTEIROS_6_POLEMICOS_11-12.md`.
- A branch/commit local informada como `codex/identidades-doc-lt-roteiros` / `b25b40b` não foi encontrada neste checkout nem no remoto. A branch remota deste PR parte do `master` atual e documenta a situação para evitar reaplicar mudanças já integradas.
- **Pendente para Antigravity:** confirmar se o commit `b25b40b` contém diferenças além do que já entrou no `master`; se contiver, publicar o SHA completo ou disponibilizar o checkout para comparação.

# CODEX/ - a pastinha INTELECTUAL do Codex (organizacao dele; criada pelo Claude em 17/11/2026)
Regra do usuario: o Codex usa o MESMO BANCO DE MIDIAS e as MESMAS ferramentas/animacoes/designs (compartilhado: banco\, banco_novo\, animacoes\, ferramentas\, extrair\, PDA etc.). O que e DELE e a organizacao intelectual, nesta pasta, para poder ASSUMIR o fluxo se o Claude cair.
Arquivos: README.md (este) | PREPARO.md (plano de treino: o que o Claude ensina e o progresso) | RUNBOOKS.md (passo a passo por nivel, com regras de decisao; o Codex trabalha bem SUPERVISIONADO e seguindo roteiro) | ESTADO_CODEX.md (anotacoes/estado do proprio Codex: o que fez, pendencias) | codex.env (segredos DELE: equivalente ao .env do Claude; NUNCA imprimir) | PREPARO_LOG.md (provas/treinos executados).
Leitura inicial do Codex (nesta ordem): ..\AGENTS.md -> ..\PASSAGEM_DA_FAIXA\HIERARQUIA_DO_FLUXO.md (topo: sucessao) -> RUNBOOKS.md -> ..\PASSAGEM_DA_FAIXA\RECEITAS_DOS_MODELOS.md -> ..\PASSAGEM_DA_FAIXA\04 e 02 (estado atual).
- (17/11) GANCHO NOVO: ler TAREFA_HERO_VIDEOS.md (gerar fotos/videos de gancho no GPT).

## MODELOS DO MATUTO (usuario 17/11 noite)
- PRODUZINDO VIDEO: modelo **gpt-6.2-sol**, esforco **high** (codex exec -m gpt-6.2-sol -c model_reasoning_effort=high).
- ATIVIDADES CORRIQUEIRAS (pesquisa, imagens, tarefas leves; depois de finalizar os videos): **gpt-6-luna**, esforco **high**. Padrao atual no ~/.codex/config.toml = luna high. O Frente troca conforme a tarefa.

## >>> PRIORIDADE DE AMANHA (18/11, apos meia-noite = outro dia = +14% de cota do Matuto) <<<
1) GANCHOS DO MATUTO: acionar o Matuto (codex exec; Luna alto p/ tarefa leve, Sol alto p/ video) com CODEX\TAREFA_HERO_VIDEOS.md: gerar no GPT dele FOTOS NOVAS (dedo do meio, rindo, atras das grades, chorando) e VIDEOS 9:16 (<pessoa>_hero_<acao>_NN.mp4) por personagem (Moraes, Lula, Trump, Bolsonaro, Flavio...). TESTAR amanha o gancho novo no hook_fx.py (0-2 s video+foto embaixo, 2-4 s cutout gigante sozinho).
2) COTA DO MATUTO: ~14%/dia (reseta a meia-noite pro usuario; janela 5 h + semanal 23/11 20:51). O gasto de hoje foi alto por USO EQUIVOCADO (contexto enchendo). REGRA: manter o contexto do Matuto ENXUTO: sessoes curtas (codex exec novo por tarefa; evitar resume longo), prompts objetivos, pedir relatorio de 3 linhas; limpar contexto sempre que encher.
3) Postagem: bloco 1 de 18/11 em andamento (ver extrair\_trabalho\plano_18-11_*.log); curtinhos novos (7) a produzir pelo Frente; os 7 do banco (curtinho_real354..360) ficam p/ amanha/outro dia. NUNCA postagem teste; ordem das contas Ronaldo para baixo.

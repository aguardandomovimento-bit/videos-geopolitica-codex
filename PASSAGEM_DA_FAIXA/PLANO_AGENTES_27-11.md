# PLANO DE AGENTES (usuario 27/11 12:19) - um nivel da hierarquia por vez, Sonnet 5.5 medio
Contexto: rivais usam "agentes" (na pratica subagentes). Revoga em parte a regra de 17/11 "nao usar subagentes": agora TESTE CONTROLADO, 1 agente por vez.

## Como funciona (Claude Code)
- Cada agente = arquivo .claude/agents/<nome>.md (frontmatter: model sonnet, effort medium, ferramentas liberadas) + instrucoes curtas apontando o RUNBOOK do nivel (HIERARQUIA_DO_FLUXO.md).
- O Frente (Opus) dispara o agente com uma tarefa fechada; ele executa os scripts que ja existem e devolve relatorio de 3 linhas. Frente confere e fala com o usuario.
- Agente NUNCA: posta, liga celular, mexe no Drive/PDA, apaga video (so para_lixo/aplica_peneira), imprime segredo. Isso fica com o Frente.

## Ordem proposta (um por vez; so passa ao proximo depois de 3 tarefas boas)
1. AVIAOZINHO (banco): peneira_ruins + aplica_peneira + baixa IG/FB 1x1 com MIN_FICA; relatorio. Maior volume de trabalho mecanico, risco baixo (tudo reversivel em _lixo).
2. ESTICA (audios): confere_drive_audios + ingere + corte 62-64,8 s em fim de frase; relatorio.
3. VAPOR (montagem): fabrica 1 video por vez (montar_janela.py), destino por conta, 62-64 s; folha qc ao Frente.
4. CONTENCAO (revisao): auditoria/contencao.py do video pronto, flags sem travar.
5. GERENTE (postagem) = FICA COM O FRENTE (celular, dolares, legenda aprovada): agente so prepara a lista do bloco (video/conta/legenda/hashtag) para o usuario aprovar.

## Medida de sucesso
Tempo do Frente liberado; custo de tokens por tarefa; erros que o Frente precisou corrigir. Registrar em PASSAGEM_DA_FAIXA\AGENTES_LOG.md.

## (usuario 27/11 12:29) DECISAO
- 1 agente por NIVEL hierarquico (cada um so a funcao do seu nivel; nunca um agente para varias funcoes).
- NAO comecar agora: o teste entra quando estivermos PRODUZINDO os videos (madrugada/fabrica).
- Nunca mais de 1 agente ativo ao mesmo tempo.

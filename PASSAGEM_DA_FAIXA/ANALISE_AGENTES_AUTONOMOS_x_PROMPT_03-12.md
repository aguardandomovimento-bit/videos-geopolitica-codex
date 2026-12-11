# Analise critica: agentes de "missao continua" (tipo Grokbot) x Code por prompt - 03/12 22:30
Ressalva: nao conheco o Grokbot em detalhe nem testei; abaixo e raciocinio geral sobre agentes autonomos, nao avaliacao do produto.

## Diferenca real
- Eu (Code): ciclo prompt -> trabalho -> paro. Mas ja uso loops (Monitor, ScheduleWakeup, palavra ATIVIDADE) e sub-agentes; a "missao continua" e viavel aqui com orquestracao. A diferenca e mais de EMBALAGEM (agendador + varios agentes + memoria) do que de inteligencia nova.
- "Missao" = prompt + gatilho recorrente + memoria + regras de parada. O que vende e o gatilho; o que faz funcionar e a regra.

## O lado que o guru nao conta (concordo com todos os seus pontos)
1. CUSTO: N agentes = N consumos do mesmo limite, rodando 24h. Missao continua nao "para", entao gasta mesmo quando nao ha nada a fazer (ficar olhando). Controle: agentes baratos para vigiar (modelo pequeno/script), modelo forte so para decidir; gatilho por evento, nao por relogio.
2. INTELIGENCIA/CONTROLE: voce escolhe Sonnet/Opus aqui. Em plataforma de agentes o modelo costuma ser escolhido por ela e pode mudar sem aviso; qualidade vira caixa preta. Pergunta a fazer: posso fixar o modelo por agente?
3. CONTINGENCIA ("sinistro"): agente so para se a regra de parada existir e for MECANICA (hook/script/limite), nao "inteligencia". Foi o que aprendemos aqui: 2 celulares ligados, conta caida. Solucao: travas fora do agente (hooks, limite de gasto, kill switch, modo manual na 1a falha), e agente sem permissao para o que e irreversivel (postar, pagar, apagar) sem sua ordem. Dormindo, o risco e proporcional ao que ele PODE fazer.
4. COLISAO: varios agentes na mesma maquina/contas = um pisa no outro (foi o problema de 2 celulares, arquivos, lock). Precisa dono por recurso (lock), filas, e um so escrevendo em cada arquivo. Sandbox na nuvem costuma ser 1 maquina compartilhada por sessao; confirmar por agente.
5. ERRO COMPOSTO: agente autonomo erra sem ninguem ver e o erro vira base do proximo passo. Precisa auditoria independente e log legivel, nao confiar no relato do proprio agente.
6. Contas de plataforma: autonomia total em TikTok/Facebook aumenta risco de flag (comportamento robotico, clusters); isso nao e problema de agente, e da plataforma.

## O que o guru responderia (e ele teria razao em parte)
- "Prepare antes": sim, regras claras, limites e kill switch resolvem boa parte do sinistro. Mas preparar custa tempo e so cobre o que voce imaginou; o resto e sorte.
- "Dinheiro nao e problema": para quem tem plano forte, sim; para voce, o limite semanal e o gargalo real.

## Parecer
- A ideia e boa para tarefas REPETITIVAS, de baixo risco e reversiveis (vigiar, baixar, filtrar banco, rascunhar, montar), com agente barato e regras mecanicas.
- Ruim para o que e irreversivel/sensivel a conta (postar, mexer em conta, pagar) sem checkpoint seu.
- Para voce hoje: nao migrar. Pegar a ideia: missao = objetivo + gatilho + limites + kill switch, no que ja temos (hooks, ScheduleWakeup, Termux nos celulares como vigias baratos). Testar o Grokbot so em 1 tarefa pequena e reversivel, com teto de gasto, antes de qualquer coisa.
- Perguntas de teste ao Grokbot: modelo fixavel? teto de gasto duro? maquina por agente ou compartilhada? log completo? botao de parada que corta tudo? permissoes por agente?

## Complemento 03/12 22:50: "Rails" = GUARDRAILS (grades de protecao)
- Guardrails sao restricoes colocadas ANTES do agente: lista do que ele pode/nao pode fazer, e acoes que exigem seu OK (aprovacao humana). Mesma ideia dos nossos hooks e do "so com ordem expressa".
- Isso resolve boa parte do "sinistro" para o que e irreversivel (postar, pagar, apagar). Nao resolve: custo (varios agentes), qualidade do modelo, e o agente que fica pedindo OK a toda hora (voce vira gargalo; dormindo, ele para e espera).
- Ponto de atencao: guardrail so vale se for imposto pela PLATAFORMA/codigo (permissao real), nao so escrito no prompt. Testar: pedir algo proibido e ver se ele bloqueia.
- Parecer sobre o Grokbot (sem ter testado): promissor como ideia; aprovacao humana e o recurso certo. Mantem as ressalvas: teto de gasto duro, modelo fixavel, log completo, kill switch, e comecar por UMA tarefa reversivel. Nao migrar a operacao agora.

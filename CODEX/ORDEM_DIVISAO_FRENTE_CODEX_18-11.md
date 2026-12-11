# RATEIO DO FLUXO: FRENTE (Claude) x MATUTO (Codex) x USUARIO (Gerente/Paizao) - usuario 18/11 noite. SUBSTITUI a versao anterior do dia.
Os niveis Estica/Aviaozinho/Vapor/Contencao/Gerente deixam de existir como scripts automaticos: viram FUNCOES com dono. Cada um DEVE conhecer as funcoes do outro (se um cai, o outro assume TUDO). Detalhe das atribuicoes: FRENTE_ATRIBUICOES.md e CODEX_ATRIBUICOES.md (nesta pasta, 2 arquivos para o outro ler).

## DONOS
- USUARIO (Paizao) = GERENTE: planejamento + POSTAGEM MoreLogin (rajadas manuais de 4-5 contas) + aquecimento + ranking/pontuacao das contas. Frente/Codex NAO postam, NAO ligam celular.
- FRENTE (Claude) = TRABALHO BRUTO: ESTICA (audios), AVIAOZINHO (banco: abastecer via Instagram/YouTube, peneira, dedup, limpeza), VAPOR (montar TODOS os videos), CONTENCAO-bruta (checklist/QC automatico, folha), LIMPEZA da maquina e do Drive/PDA (apos confirmacao do usuario), scripts/ferramentas, unica interface com o usuario.
- MATUTO (Codex) = OLHO E CRIATIVIDADE: (1) ANALISE VISUAL/REVISAO de cada video (REVISAO_realN.md); (2) MELHORIAS E GANHOS de edicao: transicoes, efeitos, ritmo, trilha sonora; (3) PRODUZ MIDIA com o ChatGPT (nativo dele): FOTOS e VIDEOS animados de IA (9:16) do personagem principal e do antagonista para o GANCHO. NAO monta video.

## GANCHO (intro 0-4 s) - o que o Codex entrega e o Frente monta
0-2 s: CIMA = video IA 9:16 (ou foto) do personagem/antagonista fazendo estripulia (dedo do meio, apontando, gritando, chorando, gargalhada); BAIXO = foto OU video IA HORIZONTAL (chorando atras das grades, bracos levantados, gargalhada) com FOGOS DE ARTIFICIO; vinheta lateral + titulo. Combinacoes: principal em cima + antagonista embaixo, OU principal nos dois. 2-4 s: CUTOUT GIGANTE. Depois o video segue. Tudo modificado pelo ChatGPT: e isso que da o gancho forte.
- Entrega do Codex em banco_novo\_dedo\<pessoa>\ com nome <pessoa>_cima_NN.(png|jpg|mp4) e <pessoa>_baixo_NN.(png|jpg|mp4, horizontal). intro_padrao.py usa sozinho; ANT_H=<pasta do antagonista> pega o de baixo dele.

## PASTA COMPARTILHADA DE TROCA: troca_frente_codex\ (pedidos\ = Frente pede; entregas\ = Codex deposita antes de mover p/ banco_novo\_dedo; revisoes\ = REVISAO_realN.md). Pedido = arquivo PEDIDO_<pessoa>_<data>.txt (pessoa, papel principal/antagonista, tipo de cena, quantidade). Midia nunca sobrescreve; sem apagar.

## COMUNICACAO / LIMITES
Codex escreve em extrair\_trabalho\ (CHAMADO_FRENTE.txt p/ bloqueio) e troca_frente_codex\. Frente le antes de cada video. Codex para e reporta se gastar > 60 mil tokens sem entregar. Peneira noturna: Frente roda e deixa PENEIRA_<data>.md; usuario aprova a limpeza.
## NAO FAZEM POR ENQUANTO: postagem, rolagem, celular, Gerente automatico.
- (usuario 18/11 noite) VIDEO IA: o usuario vai logar o navegador (Edge, aba do ChatGPT) na conta PLUS dele; o CODEX usa o ChatGPT nesse navegador para ANIMAR em VIDEO as fotos ja modificadas (dedo do meio, gargalhada, atras das grades, bracos levantados): cima = 9:16, baixo = horizontal 16:9, bem animado. Entrega como <pessoa>_cima_NN.mp4 / <pessoa>_baixo_NN.mp4 em troca_frente_codex\entregas\ e depois banco_novo\_dedo\<pessoa>\. Foto de referencia: conferir o ROSTO (rosto_id.py) antes. Sem burlar bloqueio de politica; recusa = registrar o motivo e parar. Comecar so quando o usuario avisar que logou.

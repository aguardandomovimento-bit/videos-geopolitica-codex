# MAPA E REGISTRO DAS INTERACOES (like, salvamento, comentario) - usuario 21/11
Objetivo: mapear as regioes do app e registrar cada interacao feita pelo Frente na rolagem, para o usuario SCRIPTAR depois (like e comentario sao rapidos).
Meta atual por post: 3 likes + 1 salvamento + 1 comentario (depois 3 comentarios), espacados nos 5 min, em video de noticia. Frente pausa o script (pausa_frente.py pausar), faz, printa ao finalizar o comentario, SOLTA rapido.
## Mapa de coordenadas (janela do celular; preencher na 1a vez e conferir)
- REFERENCIAL: coordenadas do SCRIPT (celular.clicar) = posicao na tela + (942,229). Janela do celular na tela: (20,101)-(358,841), 338x740. NAO usar coordenadas de tela direto (clique cai fora).
- Botao LIKE (coracao): (1272,795)  [janela (310,465)]
- Botao COMENTARIOS (balao): (1272,845)  [janela (310,515)]
- Campo "Adicionar comentario" (painel aberto): (1092,1045)  [janela (130,715)]
- Botao ENVIAR comentario (seta vermelha, so aparece depois de digitar): (1264,837)  [janela (302,507)]
- Botao SALVAR (marcador): (1272,895)  [janela (310,565)]; confirma com toast 'Salvo'
- Fechar painel de comentarios (X): (1280,632)  [janela (318,302)]
- Digitar: celular.digitar(texto) funciona com o teclado aberto. Painel demora ~2 s para carregar. Verificacao: contador de comentarios sobe (36->37) e o comentario aparece no topo; like = coracao vermelho; salvar = toast 'Salvo'.
- Ao usar celular.clicar fora do script: c.checa_stop=lambda: None (senao a flag CONGELA_FRENTE congela o proprio helper).
## Registro por post (acrescentar linhas)
| data | hora Brasilia | conta | acao (like/salvou/comentou) | video (assunto) | texto do comentario | passos/observacoes | print |
|---|---|---|---|---|---|---|---|
| 21/11 | 14:19:13 | Fagner Zema | comentou | CNN Brasil Prime Time (local isolado, bombeiros) | Situação delicada, torcendo para que todos fiquem bem. | painel aberto 14:18:44, digitou, enviou; 37 comentarios | provas/comentario_enviado_real427.png |
| 21/11 | 14:19:24 | Fagner Zema | curtiu + salvou | mesmo video CNN | - | coracao vermelho 2.118; toast Salvo | provas/save_real427.png |

- (usuario 22/11 02:20) ORDENS: (1) TEXTO/LETREIRO DE TERCEIROS nos takes/cutouts NAO E FALHA (nao reportar como falha; so e erro o que o usuario apontar); (2) VIDEO APROVADO = SEGUE PARA O PROXIMO AUDIO; nunca refazer o que ele aprovou (o 416 foi aprovado no v3; refazer como v4 foi erro); (3) CAPA NO 0 s JA VEM PRONTA no modelo janela (titulo + legenda + elementos desde o quadro 0; usuario nao deve pedir 'bota capa'); (4) RETIRAR do script de postagem os LIKES e COMENTARIOS (e salvamento): manter SO as regras fixas de rolagem (rolar 5 min so noticias, sem interagir).

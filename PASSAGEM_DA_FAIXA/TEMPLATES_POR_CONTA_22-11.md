# TEMPLATE + ESTILO UNICO POR CONTA (usuario 22/11) - 13 monetizadas + Narudo = 14

Ordem do usuario (22/11): o layout/design do real419 'esta perfeito': SALVAR como template e so trocar cores e outros elementos para tornar UNICO o modelo de cada conta; gravar template e estilo para cada uma das 14 contas; registrar e scriptar.
Referencia visual: `PASSAGEM_DA_FAIXA\TEMPLATE_LAYOUT_GUSTAVO_MALACO_real419.png` (= template da conta Gustavo Malaco).
Script: `ferramentas\gera_templates_contas.py` (dados + gera) -> `ferramentas\janela_contas.json` (copia em PASSAGEM_DA_FAIXA\janela_contas_22-11.json). `montar_janela.py` le o JSON pela MARCA; marca fora da lista = recusa (exit 6, MARCA_LIVRE=1 so com ordem). Copia do montador desta versao: `PASSAGEM_DA_FAIXA\montar_janela_COM_TEMPLATES_22-11.py` (patch_v16).

## O que e FIXO por conta (identidade) e o que VARIA por video
- FIXO por conta: paleta (fundo c1->c2 + acento), padrao do fundo, fonte/tamanho/caixa/grupo da legenda, estilo da setinha, marca d'agua (circulo na cor de acento), layout base (cabecalho, AO VIVO, cantos, progresso, chip, ticker, data, EM FOCO, equalizador, brilho nas margens, pilulas #PALAVRA).
- VARIA por video (semente video+conta): rotulo (entre os 3 da conta), 2 dos 3 opcionais (estrelas/hexagonos/laterais), texto do chip, cor da legenda e da setinha (entre as 2 da conta), animacoes 2D (6 estilos), transicoes unicas, takes, tarjas, polaroids, cutout.
- (decisao do Frente, ajustavel) assim cada CONTA tem cara propria e consistente, e cada VIDEO ainda tem detalhes diferentes. Se o usuario quiser tudo fixo ou tudo variavel, mudar so o JSON/script.

## Tabela das 14 contas

| Conta | Padrao | Fundo c1 -> c2 | Acento | Rotulos | Legenda (fonte, tam, grupo, caixa) | Setinha |
|---|---|---|---|---|---|---|
| Gustavo Malaco | raios | (110, 10, 10) -> (210, 40, 30) | (0, 160, 255) | EM FOCO, URGENTE, ALERTA | Segoe UI 58, grupo 4, caixa | chevron |
| Joao Marcelo | diag | (20, 10, 60) -> (60, 20, 140) | (255, 30, 130) | ÚLTIMA HORA, PLANTÃO, ASSUNTO DO DIA | Trebuchet MS 56, grupo 3, contorno | bloco |
| Ronaldo Batista | grade | (10, 20, 90) -> (30, 70, 210) | (255, 190, 0) | BASTIDORES, EM FOCO, ANÁLISE | Verdana 50, grupo 3, caixa | dupla |
| cassio.braga37 | diag | (0, 70, 40) -> (0, 150, 80) | (255, 120, 0) | PLANTÃO, ALERTA, DIRETO DE BRASÍLIA | Tahoma 56, grupo 2, contorno | chevron |
| George Matias | aneis | (60, 0, 110) -> (130, 30, 200) | (255, 140, 0) | ÚLTIMA HORA, ALERTA, EM FOCO | Georgia 56, grupo 3, caixa | bloco |
| Francisco Limeira | chevron | (0, 50, 120) -> (0, 120, 220) | (255, 30, 90) | DIRETO DE BRASÍLIA, BASTIDORES, ASSUNTO DO DIA | Calibri 66, grupo 4, contorno | dupla |
| flavio.bomtempo | pontos | (15, 15, 40) -> (40, 40, 130) | (255, 45, 55) | PLANTÃO, URGENTE, ANÁLISE | Arial 58, grupo 3, caixa | chevron |
| Luiz Monteiro | grade | (120, 40, 0) -> (230, 100, 0) | (0, 170, 255) | EM FOCO, BASTIDORES, ALERTA | Segoe UI 58, grupo 3, contorno | bloco |
| snia.tramonta | pontos | (90, 0, 40) -> (190, 10, 90) | (255, 170, 0) | ASSUNTO DO DIA, EM FOCO, PLANTÃO | Georgia 56, grupo 2, caixa | dupla |
| Daniel Calabresa | raios | (0, 60, 30) -> (20, 140, 60) | (255, 40, 60) | URGENTE, ÚLTIMA HORA, ALERTA | Trebuchet MS 56, grupo 3, contorno | chevron |
| Nando Nobre | aneis | (0, 30, 110) -> (0, 90, 230) | (255, 60, 0) | PLANTÃO, DIRETO DE BRASÍLIA, EM FOCO | Verdana 50, grupo 4, caixa | bloco |
| Ricardo Machado Gomes | chevron | (25, 25, 30) -> (80, 80, 100) | (255, 40, 40) | ANÁLISE, BASTIDORES, ALERTA | Tahoma 56, grupo 3, contorno | dupla |
| Fagner Zema | diag | (0, 70, 80) -> (0, 150, 160) | (255, 90, 0) | EM FOCO, ÚLTIMA HORA, ASSUNTO DO DIA | Calibri 66, grupo 3, caixa | chevron |
| Narudo | grade | (40, 0, 70) -> (110, 0, 160) | (255, 200, 0) | BASTIDORES, PLANTÃO, EM FOCO | Arial 58, grupo 2, contorno | bloco |

## Como usar
`MARCA="<conta>" CAPA_TITULO="l1|l2" ferramentas\.venv-whisper\Scripts\python.exe ferramentas\montar_janela.py <N> <pessoa> <saida>` (nomes validos: ver tabela; Narudo = celular fisico, pasta contas\pereira). Para mudar o estilo de uma conta: editar o dicionario C em gera_templates_contas.py e rodar o gerador.
Testado: Ronaldo Batista no audio 419 (mesmo layout, azul/amarelo, padrao grade, setinha dupla) - OK; auditoria com take inicial OK.

r"""(usuario 22/11) TEMPLATE + ESTILO UNICO POR CONTA (13 monetizadas + Narudo = 14). Layout BASE = o do real419 (aprovado: "design perfeito"): cabecalho, AO VIVO, cantos, progresso, chip, ticker, data, EM FOCO, equalizador, brilho nas margens, pilulas #PALAVRA, marca circular.
Cada conta tem: paleta (fundo c1->c2 + acento), padrao de fundo, rotulos, legenda (fonte/cor/contorno/caixa/tamanho/grupo), setinha (estilo/cores), 2 de 3 opcionais.
O montar_janela.py LE `ferramentas\janela_contas.json` pela MARCA (nome da conta). Por video continua variando (semente video+conta): rotulo (entre os 3 da conta), 2 opcionais, texto do chip, cor da legenda e da seta (entre as 2 da conta), animacoes 2D, transicoes, takes.
Rodar de novo para regenerar o JSON (deterministico). Editar os dados abaixo para mudar o estilo de uma conta.
uso: python ferramentas\gera_templates_contas.py"""
import json, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# nome da conta: (c1, c2, acento, padrao, [rotulos], (fonte, tamanho), [(cor legenda, contorno)], grupo, caixa(1 contorno/3 caixa), seta_estilo, [cores seta], [opcionais])
ASS = {'amarelo': ('&H0000F0FF', '&H00000000'), 'branco': ('&H00FFFFFF', '&H00000000'), 'ciano': ('&H00FFE600', '&H00402000'), 'verde': ('&H0050FF50', '&H00002800'), 'laranja': ('&H004090FF', '&H00000000'), 'rosa': ('&H00FF80FF', '&H00300030'), 'vermelho': ('&H005050FF', '&H00000000')}
C = {
 'Gustavo Malaco':        ((110, 10, 10), (210, 40, 30), (0, 160, 255), 'raios',   ['EM FOCO', 'URGENTE', 'ALERTA'],          ('Segoe UI', 58),      ['verde', 'amarelo'],   4, 3, 'chevron', [(255, 45, 55), (255, 140, 0)],  ['_hex', '_lateral', '_estrelas']),   # = layout do real419 (referencia aprovada)
 'Joao Marcelo':         ((20, 10, 60), (60, 20, 140), (255, 30, 130), 'diag',    ['ÚLTIMA HORA', 'PLANTÃO', 'ASSUNTO DO DIA'], ('Trebuchet MS', 56), ['amarelo', 'branco'],  3, 1, 'bloco',   [(255, 30, 130), (0, 190, 90)],   ['_estrelas', '_lateral', '_hex']),
 'Ronaldo Batista':      ((10, 20, 90), (30, 70, 210), (255, 190, 0), 'grade',    ['BASTIDORES', 'EM FOCO', 'ANÁLISE'],      ('Verdana', 50),       ['branco', 'amarelo'],  3, 3, 'dupla',   [(255, 190, 0), (255, 45, 55)],   ['_hex', '_estrelas', '_lateral']),
 'cassio.braga37':       ((0, 70, 40), (0, 150, 80), (255, 120, 0), 'diag',       ['PLANTÃO', 'ALERTA', 'DIRETO DE BRASÍLIA'], ('Tahoma', 56),       ['laranja', 'branco'],  2, 1, 'chevron', [(255, 120, 0), (255, 45, 55)],  ['_lateral', '_estrelas', '_hex']),
 'George Matias':        ((60, 0, 110), (130, 30, 200), (255, 140, 0), 'aneis',   ['ÚLTIMA HORA', 'ALERTA', 'EM FOCO'],      ('Georgia', 56),       ['amarelo', 'rosa'],    3, 3, 'bloco',   [(255, 140, 0), (0, 190, 90)],    ['_estrelas', '_hex', '_lateral']),
 'Francisco Limeira':    ((0, 50, 120), (0, 120, 220), (255, 30, 90), 'chevron',  ['DIRETO DE BRASÍLIA', 'BASTIDORES', 'ASSUNTO DO DIA'], ('Calibri', 66), ['branco', 'ciano'],    4, 1, 'dupla',   [(255, 30, 90), (255, 190, 0)],   ['_lateral', '_hex', '_estrelas']),
 'flavio.bomtempo':      ((15, 15, 40), (40, 40, 130), (255, 45, 55), 'pontos',   ['PLANTÃO', 'URGENTE', 'ANÁLISE'],         ('Arial', 58),         ['branco', 'vermelho'], 3, 3, 'chevron', [(255, 45, 55), (0, 150, 255)],   ['_hex', '_lateral', '_estrelas']),
 'Luiz Monteiro':        ((120, 40, 0), (230, 100, 0), (0, 170, 255), 'grade',    ['EM FOCO', 'BASTIDORES', 'ALERTA'],       ('Segoe UI', 58),      ['branco', 'ciano'],    3, 1, 'bloco',   [(0, 170, 255), (170, 70, 255)],  ['_estrelas', '_lateral', '_hex']),
 'snia.tramonta':        ((90, 0, 40), (190, 10, 90), (255, 170, 0), 'pontos',    ['ASSUNTO DO DIA', 'EM FOCO', 'PLANTÃO'],  ('Georgia', 56),       ['amarelo', 'branco'],  2, 3, 'dupla',   [(255, 170, 0), (0, 190, 90)],    ['_lateral', '_hex', '_estrelas']),
 'Daniel Calabresa':     ((0, 60, 30), (20, 140, 60), (255, 40, 60), 'raios',     ['URGENTE', 'ÚLTIMA HORA', 'ALERTA'],      ('Trebuchet MS', 56),  ['branco', 'amarelo'],  3, 1, 'chevron', [(255, 40, 60), (255, 190, 0)],   ['_hex', '_estrelas', '_lateral']),
 'Nando Nobre':          ((0, 30, 110), (0, 90, 230), (255, 60, 0), 'aneis',      ['PLANTÃO', 'DIRETO DE BRASÍLIA', 'EM FOCO'], ('Verdana', 50),     ['amarelo', 'laranja'], 4, 3, 'bloco',   [(255, 60, 0), (0, 190, 90)],     ['_estrelas', '_lateral', '_hex']),
 'Ricardo Machado Gomes': ((25, 25, 30), (80, 80, 100), (255, 40, 40), 'chevron', ['ANÁLISE', 'BASTIDORES', 'ALERTA'],       ('Tahoma', 56),        ['branco', 'vermelho'], 3, 1, 'dupla',   [(255, 40, 40), (255, 190, 0)],   ['_lateral', '_estrelas', '_hex']),
 'Fagner Zema':          ((0, 70, 80), (0, 150, 160), (255, 90, 0), 'diag',       ['EM FOCO', 'ÚLTIMA HORA', 'ASSUNTO DO DIA'], ('Calibri', 66),     ['amarelo', 'branco'],  3, 3, 'chevron', [(255, 90, 0), (255, 30, 130)],   ['_hex', '_lateral', '_estrelas']),
 'Narudo':               ((40, 0, 70), (110, 0, 160), (255, 200, 0), 'grade',     ['BASTIDORES', 'PLANTÃO', 'EM FOCO'],      ('Arial', 58),         ['amarelo', 'ciano'],   2, 1, 'bloco',   [(255, 200, 0), (0, 190, 90)],    ['_estrelas', '_hex', '_lateral']),
}
out = {}
for nome, (c1, c2, ac, pad, rot, fonte, legs, grp, bs, seta, scores, opc) in C.items():
    out[nome] = {'pal': [list(c1), list(c2), list(ac)], 'padrao': pad, 'rotulos': rot, 'leg': {'fonte': fonte[0], 'sz': fonte[1], 'cores': [list(ASS[x]) for x in legs], 'grupo': grp, 'caixa': bs}, 'seta': {'estilo': seta, 'cores': [list(x) for x in scores]}, 'opc': opc}
assert len({tuple(v['pal'][0] + v['pal'][2]) for v in out.values()}) == len(out), 'paletas repetidas'
json.dump(out, open(os.path.join(R, 'ferramentas', 'janela_contas.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(out), 'contas ->', 'ferramentas\\janela_contas.json')

r"""ESTADO DOS TOGGLES do TikTok/Studio por cor (usuario 18/11: o Matuto nao tinha como ver IA/pesquisa/alta qualidade/direitos por OCR e foi parar em 'Disclosure and ads settings').
Le a tela 'Mais opcoes'/'Configuracoes avancadas' e imprime LIGADO/DESLIGADO por rotulo. SO LE: nunca clica. uso: python ferramentas\toggles.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rajada, celular as c
ROT = {'IA (conteudo gerado por IA)': ('geradoporia', 'conteudogerado', 'aigenerated'), 'ALTA QUALIDADE': ('altaqualidade', 'carregamentosdealta', 'highquality'), 'PESQUISA VISUAL': ('pesquisavisual', 'visualsearch'), 'DIREITOS AUTORAIS (deve estar DESLIGADO)': ('direitosautorais', 'copyright')}
it = rajada.ocr()
for nome, chaves in ROT.items():
    ach = next(((t, x, y) for t, x, y in it if any(k in rajada._n(t) for k in chaves)), None)
    if not ach: print(f'{nome}: rotulo nao visivel na tela (role/abra Mais opcoes)'); continue
    _, x, y = ach; ons = [c.toggle_ligado(1262, yy) for yy in [y + d for d in (0, -3, 3, -6, 6, -9, 9, -12, 12, -18, -24)]]
    print(f'{nome}: {"LIGADO" if any(ons) else "DESLIGADO"} (y={y}; leituras {ons})')
print('NUNCA abrir "Divulgacao de conteudo e anuncios" / "Disclosure and ads settings" / "Ad authorization" / "Promotional link".')

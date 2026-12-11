r"""TESTE SEM CELULAR (18/11): roda o OCR/achar em PRINTS JA GUARDADOS (extrair\_trabalho\capa_*.png etc.) p/ validar a logica sem ligar nada. uso: python ferramentas\teste_sem_celular.py"""
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rajada, celular as c
from PIL import Image
T = r'C:\Users\namor\videos-geopolitica\extrair\_trabalho'
casos = {'capa_1.png': ['Salvar'], 'capa_4.png': ['Publicar'], 'capa_falha.png': ['Falha']}   # edite: print -> textos que DEVEM ser achados
# fuzzy sintetico: OCR leu errado
sint = [('Iniclo', 1, 1), ('Compartilhado', 2, 2), ('oined', 3, 3)]
ok = rajada.achar('Inicio', sint) == (1, 1) and rajada.achar('Compartilhar', sint) is not None and rajada.achar('Drive', [('Dr1ve', 1, 1)]) is not None and rajada.achar('Salvar', [('Perfil', 1, 1)]) is None
print('fuzzy sintetico:', 'OK' if ok else 'FALHOU')
for f, textos in casos.items():
    p = os.path.join(T, f)
    if not os.path.exists(p): print(f, 'sem print'); continue
    r, _ = c._OCR[0](np.asarray(Image.open(p).convert('RGB')))
    it = [(t, int(b[0][0]) + 962, int(b[0][1]) + 330) for b, t, s in (r or [])]
    for t in textos: print(f, t, 'ACHADO' if rajada.achar(t, it) else 'NAO achado')

r"""Gera N roteiros variados em roteiros\fila\ (tipo política), todos com 64s (2 x clipes + fotos + b-roll = 64).
uso: python ferramentas\gera_fila.py [N=20] [prefixo=lote3]   (apaga os roteiros antigos da fila com o mesmo prefixo ou lote2_*)"""
import os, sys, glob, random
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
N = int(sys.argv[1]) if len(sys.argv) > 1 else 20
PREF = sys.argv[2] if len(sys.argv) > 2 else 'lote3'
R = random.Random(2026)
for f in glob.glob('roteiros/fila/lote2_*.txt') + glob.glob(f'roteiros/fila/{PREF}_*.txt'):
    os.remove(f)
CHARS = ['lula', 'flavio', 'bolsonaro', 'moraes', 'mendonca']
COMPOS = [(26, 2, 10), (26, 2, 10), (26, 2, 10), (25, 4, 10), (24, 4, 12), (26, 4, 8), (24, 6, 10), (27, 2, 8), (25, 2, 12)]
TEMAS = [
    {'cidades': 5, 'multidao': 2, 'congresso': 1, 'tribunal': 1, 'bandeiras': 1},
    {'cidades': 5, 'mapas': 2, 'congresso': 1, 'tribunal': 1, 'bandeiras': 1},
    {'cidades': 6, 'multidao': 2, 'tribunal': 1, 'bandeiras': 1},
    {'cidades': 5, 'mapas': 3, 'multidao': 1, 'bandeiras': 1},
    {'cidades': 4, 'multidao': 2, 'mapas': 2, 'congresso': 1, 'bandeiras': 1},
]


def ajusta(t, n):
    t = dict(t)
    t['cidades'] = max(0, t.get('cidades', 0) + n - sum(t.values()))
    return t


for k in range(1, N + 1):
    c, f, b = R.choice(COMPOS)
    ini = CHARS[(k - 1) % len(CHARS)]
    pesos = [R.uniform(0.7, 1.4) for _ in CHARS]
    tot = sum(pesos)
    cont = [max(3, round(c * p / tot)) for p in pesos]
    while sum(cont) != c:  # acerta o total sem estourar a mistura
        i = R.randrange(len(CHARS))
        if sum(cont) > c and cont[i] > 3:
            cont[i] -= 1
        elif sum(cont) < c:
            cont[i] += 1
    pers = dict(zip(CHARS, cont))
    if R.random() < 0.25:  # trump raramente: 1 take
        m = max(pers, key=pers.get)
        pers[m] -= 1
        pers['trump'] = 1
    ordem = [ini] + [p for p in pers if p != ini]
    temas = ajusta(R.choice(TEMAS), b)
    txt = (f'tipo: politica\ninicio: {ini}\npersonagens: ' + ', '.join(f'{p}={pers[p]}' for p in ordem) + f'\nfotos: {f}\n'
           f'broll: {b} (temas: ' + ', '.join(f'{t}={n}' for t, n in temas.items() if n) + ')\n')
    assert 2 * sum(pers.values()) + f + b == 64
    open(f'roteiros/fila/{PREF}_{k:02d}.txt', 'w', encoding='utf-8').write(txt)
print(N, 'roteiros em roteiros\\fila\\')

r"""(Opus 14/11) Varre os videos do lote (titulos_lote.csv): take/foto do personagem que NAO bate com o rosto (rosto_id < LIM) ou esta na lista negra (banco_novo\_takes_ruins.txt).
Imprime 'realN:pessoa' de cada video com problema (entrada direta do refaz_lote.py). Detalhe em extrair\_trabalho\lote42\varre_rosto.txt"""
import sys, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); sys.path.insert(0, 'ferramentas')
from rosto_id import score, LIM
ru = tuple(l.split('#')[0].strip() for l in open('banco_novo/_takes_ruins.txt', encoding='utf-8') if l.split('#')[0].strip()) if os.path.exists('banco_novo/_takes_ruins.txt') else ()
out = []; det = []
for l in open('extrair/_trabalho/titulos_lote.csv', encoding='utf-8'):
    if ',' not in l: continue
    n, p = l.strip().split(',')[:2]; ruins = []
    try: L = open(f'extrair/_trabalho/{n}_log.txt', encoding='utf-8').read().splitlines()
    except Exception: continue
    for ln in L:
        m = re.match(r'[\d.]+-[\d.]+ (\S+) (\S+)', ln)
        if not m or m.group(1) != p: continue
        for b in m.group(2).split('+'):
            f = f'banco_novo/_fotos/{p}/_raw/{b}' if b.lower().endswith(('.jpg', '.png')) else f'banco_novo/{p}/{b}'
            if not os.path.exists(f): continue
            s = score(p, f)
            if (ru and b.startswith(ru)) or (s is not None and s < LIM): ruins.append(f'{b}({s})')
    if ruins: out.append(f'{n}:{p}'); det.append(f'{n} {p} {len(ruins)} ' + ' '.join(ruins))
open('extrair/_trabalho/lote42/varre_rosto.txt', 'w', encoding='utf-8').write('\n'.join(det) + '\n')
print(' '.join(out))

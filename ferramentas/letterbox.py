"""Lista os clipes com faixas pretas embutidas (letterbox) para regerar no banco. Salva extrair/_letterbox.txt"""
import os, sys, csv
from multiprocessing import Pool
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT); sys.path.insert(0, os.path.join(ROOT, 'ferramentas'))
from recorte import conteudo, probe


def f(c):
    p = c.split('_')[0]
    src = f'clipes_originais/{p}/{c}.mp4'
    d, w, h = probe(src)
    x, y, cw, ch = conteudo(src, w, h, d)
    return c, (x, y, cw, ch) != (0, 0, w, h), (w, h, x, y, cw, ch)


if __name__ == '__main__':
    cl = sorted(r['clipe'].replace('.mp4', '') for r in csv.DictReader(open('clipes_info.csv', encoding='utf-8')) if not r['problema'])
    with Pool(8) as pool:
        res = pool.map(f, cl)
    lb = [(c, g) for c, t, g in res if t]
    open('extrair/_letterbox.txt', 'w').write('\n'.join(c for c, _ in lb))
    print(len(lb), 'clipes com faixas:', lb[:8])

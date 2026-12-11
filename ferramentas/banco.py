import os, sys, csv, random, subprocess
from multiprocessing import Pool
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, os.path.join(ROOT, 'ferramentas'))
from cortes import perfil_de, CORTES, zoom_range
from recorte import probe, regiao, acha_rosto, caixa, filtro, THREADS

TAKE = 2.8        # 2s do slot + folga para a transição / ajuste ao ritmo; a montagem corta no tamanho certo
POR_CLIPE = 8
MIN_TAKES = 4     # se faltar rosto, completa com recorte central até este mínimo


def processa(clipe):
    p = clipe.split('_')[0]
    src = f'clipes_originais/{p}/{clipe}.mp4'
    os.makedirs(f'banco/{p}', exist_ok=True)
    R = random.Random('banco2-' + clipe)
    dur, w, h = probe(src)
    reg = regiao(clipe, w, h, src, dur)
    import glob
    for old in glob.glob(f'banco/{p}/{clipe}_t*.mp4'):
        os.remove(old)
    span = (dur - 1.0) - 1.0   # sem o 1º e o último segundo
    K = min(POR_CLIPE, int(span // TAKE))
    if K < 1:
        return []
    S = span / K
    achados, semrosto = [], []
    for i in range(K):  # um trecho por faixa: espalha os takes por toda a duração do clipe
        a = 1.0 + i * S
        ok = False
        for tent in range(3):
            ini = round(R.uniform(a, a + S - TAKE), 2)
            f = acha_rosto(src, ini + TAKE / 2 - 0.5, reg)
            if f:
                achados.append((ini, f)); ok = True
                break
        if not ok:
            semrosto.append((ini, None))
    sel = achados + semrosto[:max(0, MIN_TAKES - len(achados))]
    sel.sort(key=lambda x: x[0])
    out = []
    for k, (ini, f) in enumerate(sel, 1):
        z = round(R.uniform(*zoom_range(clipe)), 2)
        cx = caixa(reg, f, z)
        fn = f'banco/{p}/{clipe}_t{k}.mp4'
        r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-threads', THREADS, '-ss', f'{ini}', '-t', f'{TAKE}', '-i', src, '-vf', filtro(cx) + ',format=yuv420p',
                            '-threads', THREADS, '-an', '-r', '30', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', fn],
                           capture_output=True, text=True)
        if r.returncode:
            print('ERRO', fn, r.stderr[-300:]); continue
        out.append([f'{clipe}_t{k}', clipe, p, ini, perfil_de(clipe), 'corte' if clipe_cortado(clipe) else '', 1 if f else 0, z])
    return out


def clipe_cortado(c):
    return perfil_de(c) in CORTES


if __name__ == '__main__':
    import csv as _c
    clipes = sorted(r['clipe'].replace('.mp4', '') for r in _c.DictReader(open('clipes_info.csv', encoding='utf-8')) if not r['problema'])
    parcial = len(sys.argv) > 1
    if parcial:
        clipes = [c for c in clipes if any(c.startswith(a) for a in sys.argv[1:])]
    with Pool(2) as pool:  # poucos processos para esquentar menos o notebook
        res = pool.map(processa, clipes, chunksize=1)
    rows = [r for x in res for r in x]
    cab = ['take', 'clipe', 'personagem', 'inicio_s', 'perfil', 'corte_logo', 'rosto', 'zoom']
    if parcial and os.path.exists('banco/banco.csv'):  # mescla com o que já existe
        velho = [r for r in list(_c.reader(open('banco/banco.csv', encoding='utf-8')))[1:] if r[1] not in set(clipes)]
        rows = velho + rows
    with open('banco/banco.csv', 'w', newline='', encoding='utf-8') as f:
        w = _c.writer(f)
        w.writerow(cab)
        w.writerows(rows)
    from collections import Counter
    print(Counter(r[2] for r in rows), 'sem rosto:', sum(1 for r in rows if r[6] == 0), 'sem takes:', [c for c, x in zip(clipes, res) if not x])

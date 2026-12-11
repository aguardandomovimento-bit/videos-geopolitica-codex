r"""Pontuação de "gancho" de cada take do banco (para escolher os dois takes da abertura em tela dividida).
Positivo: movimento (diferença entre quadros), rosto grande no quadro (close-up), contraste, saturação, nitidez.
Penaliza: texto/tarjas queimados e cenas escuras.
Saída: banco\ganchos.csv (take, pontuação e as métricas) e banco\ganchos_contato_<personagem>.jpg (os 40 melhores de cada personagem, com o nome embaixo).
uso: python ferramentas\ganchos.py [personagem ...]    (sem argumento: todos)"""
import os, sys, csv, glob
from multiprocessing import Pool
import cv2, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, os.path.join(ROOT, 'ferramentas'))
cv2.setNumThreads(1)
W, H = 270, 480
_casc = None


def casc():
    global _casc
    if _casc is None:
        _casc = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    return _casc


def texto_tarja(g):
    """(texto, tarja) em 0..1 num quadro cinza W x H."""
    ed = cv2.Canny(g, 80, 160)
    cl = cv2.dilate(ed, cv2.getStructuringElement(cv2.MORPH_RECT, (15, 1)))
    cl = cv2.morphologyEx(cl, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (15, 5)))
    cs, _ = cv2.findContours(cl, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    area = 0
    for c in cs:
        x, y, w, h = cv2.boundingRect(c)
        if w >= 40 and 6 <= h <= 40 and w / h >= 2.5 and ed[y:y + h, x:x + w].mean() / 255 >= 0.08:
            area += w * h
    texto = min(1.0, area / (0.06 * W * H))
    # tarja: faixa horizontal lisa (desvio baixo) com borda nítida, no topo (25%) ou na base (35%)
    sd = g.std(axis=1)
    mu = g.mean(axis=1)
    tarja, i = 0.0, 0
    while i < H:
        if sd[i] < 5:
            j = i
            while j < H and sd[j] < 5:
                j += 1
            L = j - i
            if L >= 0.06 * H and (i < 0.25 * H or j > 0.65 * H):
                a = mu[max(0, i - 4)] if i > 3 else None
                b = mu[min(H - 1, j + 3)] if j < H - 3 else None
                viz = [abs(mu[i:j].mean() - v) for v in (a, b) if v is not None]
                if viz and max(viz) > 20:
                    tarja = max(tarja, min(1.0, L / (0.15 * H)))
            i = j
        else:
            i += 1
    return float(texto), float(tarja)


def mede(arq):
    cap = cv2.VideoCapture(arq)
    amostras, k = [], 0
    while k < 60:  # primeiros 2s
        ok, fr = cap.read()
        if not ok:
            break
        if k % 3 == 0:
            amostras.append(cv2.resize(fr, (W, H), interpolation=cv2.INTER_AREA))
        k += 1
    cap.release()
    if len(amostras) < 4:
        return None
    gs = [cv2.cvtColor(a, cv2.COLOR_BGR2GRAY) for a in amostras]
    mov = float(np.mean([np.abs(gs[i + 1].astype(np.int16) - gs[i].astype(np.int16)).mean() for i in range(len(gs) - 1)]))
    mid = len(gs) // 2
    fs = casc().detectMultiScale(gs[mid], 1.1, 5, minSize=(24, 24))
    rosto = max((f[3] for f in fs), default=0) / H
    contr = float(np.mean([g.std() for g in gs[::3]]))
    hsv = cv2.cvtColor(amostras[mid], cv2.COLOR_BGR2HSV)
    sat = float(hsv[..., 1].mean())
    nit = float(cv2.Laplacian(gs[mid], cv2.CV_64F).var())
    claro = float(np.mean([g.mean() for g in gs[::3]]))
    texto, tarja = texto_tarja(gs[mid])
    return mov, float(rosto), contr, sat, nit, claro, texto, tarja


def calcula(arq):
    return os.path.splitext(os.path.basename(arq))[0], mede(arq)


if __name__ == '__main__':
    pers = sys.argv[1:] or [os.path.basename(d) for d in sorted(glob.glob('banco/*')) if os.path.isdir(d)]
    arqs = [f for p in pers for f in sorted(glob.glob(f'banco/{p}/*.mp4'))]
    with Pool(4) as pool:
        res = pool.map(calcula, arqs, chunksize=8)
    res = [(n, m) for n, m in res if m]
    mov = np.array([m[0] for _, m in res])
    p95 = np.percentile(mov, 95)
    linhas = []
    for n, (mv, ro, ct, sa, ni, cl, tx, ta) in res:
        mv_n = min(1.0, mv / p95)
        ro_n = min(1.0, ro / 0.30)                       # rosto ocupando 30% da altura = close-up máximo
        ct_n = min(1.0, ct / 64)
        sa_n = min(1.0, sa / 110)
        ni_n = min(1.0, np.log1p(ni) / np.log1p(500))
        es_n = min(1.0, max(0.0, (70 - cl) / 70))        # cena escura
        sc = 0.30 * mv_n + 0.30 * ro_n + 0.15 * ct_n + 0.10 * sa_n + 0.15 * ni_n - 0.50 * tx - 0.30 * ta - 0.40 * es_n
        linhas.append([n, round(sc, 4), round(mv_n, 3), round(ro_n, 3), round(ct_n, 3), round(sa_n, 3), round(ni_n, 3), round(tx, 3), round(ta, 3), round(es_n, 3)])
    cab = ['take', 'pontuacao', 'movimento', 'rosto', 'contraste', 'saturacao', 'nitidez', 'texto', 'tarja', 'escuro']
    antigo = []
    if len(sys.argv) > 1 and os.path.exists('banco/ganchos.csv'):
        antigo = [r for r in list(csv.reader(open('banco/ganchos.csv', encoding='utf-8')))[1:] if r[0].split('_')[0] not in pers]
    with open('banco/ganchos.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(cab)
        w.writerows(antigo + sorted(linhas, key=lambda r: -r[1]))
    from contatos import folha
    todas = {r[0]: float(r[1]) for r in list(csv.reader(open('banco/ganchos.csv', encoding='utf-8')))[1:]}
    for p in pers:
        top = sorted(((n, s) for n, s in todas.items() if n.split('_')[0] == p), key=lambda x: -x[1])[:40]
        folha([(f'banco/{p}/{n}.mp4', f'{n} {s:.2f}', 1.0) for n, s in top], f'banco/ganchos_contato_{p}.jpg', 8, 216, 384, 0.4)
        print(p, len(top), 'no contato; melhor', top[0] if top else None, flush=True)
    print(len(linhas), 'takes pontuados')

import os, sys, re, csv, glob, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from recorte import THREADS
import cv2, numpy as np
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def frame(f, t):
    o = subprocess.run(['ffmpeg', '-v', 'error', '-threads', THREADS, '-ss', f'{t:.2f}', '-i', f, '-frames:v', '1', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
    if not o:
        return None if t == 0 else frame(f, 0)
    return cv2.imdecode(np.frombuffer(o, np.uint8), 1)


def dur(f):
    o = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout
    return float(o.strip() or 0)


def folha(itens, saida, cols, cw, ch, fonte=0.45):
    # itens: [(arquivo, rotulo, tempo_ou_None)]
    cells = []
    for f, rot, t in itens:
        im = frame(f, t if t is not None else dur(f) / 2)
        c = np.zeros((ch + 44, cw, 3), np.uint8)
        if im is not None:
            h, w = im.shape[:2]
            sc = min(cw / w, ch / h)
            im = cv2.resize(im, (int(w * sc), int(h * sc)))
            c[:im.shape[0], :im.shape[1]] = im
        # rotulo quebrado em 2 linhas
        n = cw // 8
        for k, linha in enumerate([rot[:n], rot[n:2 * n]]):
            cv2.putText(c, linha, (3, ch + 16 + 18 * k), cv2.FONT_HERSHEY_SIMPLEX, fonte, (255, 255, 255), 1, cv2.LINE_AA)
        cells.append(c)
    while len(cells) % cols:
        cells.append(np.zeros_like(cells[0]))
    rows = [np.hstack(cells[i:i + cols]) for i in range(0, len(cells), cols)]
    cv2.imwrite(saida, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88])


if __name__ == '__main__':
    modo = sys.argv[1]
    if modo == 'banco':
        # folha do banco de um personagem, com o nome de cada take: banco/contato_<personagem>_pN.jpg (144 takes por página)
        pers = sys.argv[2]
        fs = sorted(glob.glob(f'banco/{pers}/*.mp4'), key=lambda f: (f.rsplit('_t', 1)[0], int(f.rsplit('_t', 1)[1][:-4])))
        for k in range(0, len(fs), 144):
            pg = fs[k:k + 144]
            folha([(f, os.path.basename(f)[:-4], 1.4) for f in pg], f'banco/contato_{pers}_p{k // 144 + 1}.jpg', 12, 120, 213, 0.32)
        print(len(fs), 'takes,', (len(fs) + 143) // 144, 'paginas')
    elif modo == 'broll':
        desc = set()
        if os.path.exists('broll/descartados.txt'):
            desc = {os.path.basename(l.split('#')[0].strip()) for l in open('broll/descartados.txt', encoding='utf-8') if l.split('#')[0].strip()}
        fs = [f for f in sorted(glob.glob('broll/*/*.mp4')) if os.path.basename(f) not in desc]
        folha([(f, os.path.basename(f), None) for f in fs], 'broll/contato.jpg', 8, 216, 384)
        print(len(fs), 'videos no contato (descartados fora)')
    else:
        perfis = {}
        for r in list(csv.reader(open('clipes_originais/nomes_originais.csv', encoding='utf-8')))[1:]:
            m = re.match(r'(.*?)_(\d{8})_', r[1])
            perfis.setdefault(m.group(1) if m else r[1].split('_')[0], []).append(r[0])
        itens = []
        for p in sorted(perfis):
            c = perfis[p][0]
            itens.append((f'clipes_originais/{c.split("_")[0]}/{c}', f'{p} ({len(perfis[p])})', 3.0))
        print(len(perfis), 'perfis')
        folha(itens, 'extrair/perfis_contato.jpg', 8, 216, 384)

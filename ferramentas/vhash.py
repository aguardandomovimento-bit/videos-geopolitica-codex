r"""(usuario 14/11 tarde, 352: 'lula repetido isso sim') HASH VISUAL de take/foto: takes cortados do MESMO video-fonte (lula_137, lula_033...) tem nomes diferentes mas
a mesma cena. parecido(a, b) = mesma cena (dHash 16x16 do quadro do meio, regiao central). Cache: extrair\_vhash_cache.json.
uso: from vhash import parecido, h;  python ferramentas\vhash.py a.mp4 b.mp4 (mostra a distancia)"""
import os, json, subprocess, io
import numpy as np
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); CF = os.path.join(R, 'extrair', '_vhash_cache.json')
try: _C = json.load(open(CF, encoding='utf-8'))
except Exception: _C = {}
_suj = [0]
def _quadro(f):
    if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp')): return Image.open(f)
    try: d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip() or 1)
    except Exception: d = 1
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{d / 2:.2f}', '-i', f, '-frames:v', '1', '-vf', 'scale=270:480', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True)
    return Image.open(io.BytesIO(r.stdout)) if r.stdout else None
def h(f):
    k = os.path.basename(f)
    if k in _C: return int(_C[k], 16)
    im = _quadro(f)
    if im is None: return None
    im = im.convert('L'); w, hh = im.size; im = im.crop((int(w * 0.1), int(hh * 0.15), int(w * 0.9), int(hh * 0.75))).resize((17, 16))   # centro (sem legenda/tarja)
    a = np.asarray(im, dtype=np.int16); bits = (a[:, 1:] > a[:, :-1]).flatten(); v = int(''.join('1' if b else '0' for b in bits), 2)
    _C[k] = format(v, 'x'); _suj[0] += 1
    if _suj[0] % 20 == 0: salva()
    return v
def dist(a, b):
    ha, hb = h(a), h(b)
    return 256 if ha is None or hb is None else bin(ha ^ hb).count('1')
def parecido(a, b, lim=int(os.environ.get('VHASH_LIM', '100'))):   # calibrado no 352: mesma cena 57-99 (split das 8s escapou com 90), cenas diferentes >= 96 (excluir a mais e barato: banco grande)
    return dist(a, b) <= lim
def salva():
    try: json.dump(_C, open(CF, 'w', encoding='utf-8'))
    except Exception: pass
if __name__ == '__main__':
    import sys
    fs = sys.argv[1:]
    for i in range(len(fs)):
        for j in range(i + 1, len(fs)): print(os.path.basename(fs[i]), os.path.basename(fs[j]), dist(fs[i], fs[j]))
    salva()

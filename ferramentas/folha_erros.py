r"""(usuario 14/11 tarde) FOLHA + ERROS: 'quando puxar a folha tem que conferir se existe repeticoes' e 'me manda a folha sempre com os erros que voce identificou'.
Gera extrair\_trabalho\folha_realN.jpg (quadro a cada 2 s, com tempo) e lista ERROS automaticos:
  - REPETICAO VISUAL no proprio video: quadros quase iguais (dHash) em trechos NAO vizinhos (mesmo take/foto voltando)
  - REPETICAO NO LOG: mesmo arquivo usado 2x (realN_log.txt)
  - REPETICAO 24 H: arquivo do video usado por outro video nas ultimas 24 h (usados24)
  - DURACAO < 61 s; TELA PRETA/congelada > 1,5 s
uso (venv-whisper): python ferramentas\folha_erros.py realN"""
import os, sys, re, json, subprocess
import numpy as np
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); sys.path.insert(0, 'ferramentas')
from PIL import Image, ImageDraw, ImageFont
nome = sys.argv[1]; V = f'extrair/postar/v3_{nome}.mp4'
D = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', V], capture_output=True, text=True).stdout.strip())
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', V, '-vf', 'fps=4,scale=72:128,format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, 128, 72).astype(np.int16); T = np.arange(len(fr)) / 4.0
def dh(a):   # dHash 16x8 (regiao central, ignora legenda/faixas: 25%-55% da altura e 70%-95%)
    b = np.concatenate([a[16:70], a[90:120]]); im = np.array(Image.fromarray(b.astype(np.uint8)).resize((17, 16)), dtype=np.int16); return (im[:, 1:] > im[:, :-1]).flatten()
H = [dh(f) for f in fr]; erros = []
seg = [0]   # segmentos = cortes (mudanca grande entre quadros seguidos)
for i in range(1, len(H)):
    if np.count_nonzero(H[i] != H[i - 1]) > 70: seg.append(i)
seg.append(len(H)); rep = set()
for a in range(len(seg) - 1):
    for b in range(a + 2, len(seg) - 1):
        ia = (seg[a] + seg[a + 1]) // 2; ib = (seg[b] + seg[b + 1]) // 2
        if seg[a + 1] - seg[a] < 3 or seg[b + 1] - seg[b] < 3: continue
        if np.count_nonzero(H[ia] != H[ib]) < 28 and np.abs(fr[ia] - fr[ib]).mean() < 14: rep.add((round(T[ia], 1), round(T[ib], 1)))
for x, y in sorted(rep)[:8]: erros.append(f'REPETICAO VISUAL: {x:.1f}s igual a {y:.1f}s')
pr = 0
for i in range(1, len(fr)):
    pr = pr + 1 if np.abs(fr[i] - fr[i - 1]).mean() < 0.6 else 0
    if pr == 6: erros.append(f'QUADRO CONGELADO/PRETO ~{T[i] - 1.5:.1f}s (>1,5 s parado)')
if D < 61: erros.append(f'DURACAO {D:.1f}s < 61 s')
# (usuario 14/11 noite, 351) CHROMA VERDE e PRETO E BRANCO -> erro + o arquivo-fonte vai para extrair\takes_quebrados.txt (montador pula) => remontar conserta
rgb = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', V, '-vf', 'fps=4,scale=36:64', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'], capture_output=True).stdout, np.uint8).reshape(-1, 64, 36, 3).astype(np.int16)
cen = rgb[:, 14:50, 4:32]   # centro (sem legenda/tarja)
verde = (((cen[..., 1] > 140) & (cen[..., 0] < 110) & (cen[..., 2] < 110)).mean(axis=(1, 2)) > 0.30) | (((rgb[..., 1] > 150) & (rgb[..., 0] < 80) & (rgb[..., 2] < 80)).mean(axis=(1, 2)) > 0.18)   # (311) verde chapado em parte da tela tambem
cinza = (cen.max(axis=3) - cen.min(axis=3)).mean(axis=(1, 2)) < 10
def _faixas(m):
    out, i = [], 0
    while i < len(m):
        if m[i]:
            j = i
            while j < len(m) and m[j]: j += 1
            if j - i >= 4: out.append((i / 4.0, j / 4.0))
            i = j
        else: i += 1
    return out
_log = []
if os.path.exists(f'extrair/_trabalho/{nome}_log.txt'):
    for l in open(f'extrair/_trabalho/{nome}_log.txt', encoding='utf-8', errors='ignore').read().splitlines()[1:]:
        m = re.match(r'([\d.]+)-([\d.]+)\s+\S+\s+(\S+)', l)
        if m: _log.append((float(m.group(1)), float(m.group(2)), m.group(3)))
def _fonte(a, b):
    c = (a + b) / 2; return [f for s, e, x in _log if s <= c < e for f in x.split('+') if re.search(r'\.(mp4|jpg|jpeg|png)$', f)]
_ruins = []
for tipo, m in (('CHROMA VERDE', verde), ('PRETO E BRANCO', cinza)):
    for a, b in _faixas(m):
        fs = _fonte(a, b); _ruins += fs; erros.append(f'{tipo} {a:.1f}-{b:.1f}s ' + ('-> ' + ', '.join(fs) if fs else '(animacao/sem fonte no log)'))
topo = rgb[:, 6:30, 2:34]   # (14/11 noite, 311) CARD DE NOTICIA de outro assunto (print branco de jornal no topo do reel: Vorcaro, estupro coletivo...)
card = ((topo.min(axis=3) > 200).mean(axis=(1, 2)) > 0.35)
for a, b in _faixas(card):
    fs = [f for f in _fonte(a, b) if not f.startswith('animacao')]
    if fs: _ruins += fs; erros.append(f'CARD DE NOTICIA (print branco de jornal) {a:.1f}-{b:.1f}s -> ' + ', '.join(fs))
escuro = cen.mean(axis=(1, 2, 3)) < 30   # (usuario 14/11 noite, 351: take final quase preto)
for a, b in _faixas(escuro):
    fs = _fonte(a, b); _ruins += fs; erros.append(f'TELA ESCURA {a:.1f}-{b:.1f}s ' + ('-> ' + ', '.join(fs) if fs else '(animacao/sem fonte no log)'))
# (usuario 14/11 noite) SPLIT SEMPRE AVALIADO (vem geralmente zoado): cada metade (cima/baixo) de cada INSERCAO SPLIT -> escura, P&B, chroma, borrada/barras borradas, metade vazia
_spl = [(s, e, x) for s, e, x in _log if '+' in x]
for s, e, x in _spl:
    r_ = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{(s + e) / 2:.2f}', '-i', V, '-frames:v', '1', '-vf', 'scale=180:320', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'], capture_output=True).stdout
    if len(r_) != 180 * 320 * 3: continue
    im = np.frombuffer(r_, np.uint8).reshape(320, 180, 3).astype(np.int16); partes = x.split('+')
    for lado, (a0, a1), arq in (('CIMA', (10, 150), partes[0]), ('BAIXO', (170, 310), partes[-1])):
        h_ = im[a0:a1, 10:170]; g = h_.mean(axis=2); lap = np.abs(g[2:, 1:-1] + g[:-2, 1:-1] + g[1:-1, 2:] + g[1:-1, :-2] - 4 * g[1:-1, 1:-1]).mean()
        prob = []
        if g.mean() < 30: prob.append('escura')
        if (h_.max(axis=2) - h_.min(axis=2)).mean() < 10: prob.append('preto e branco')
        if ((h_[..., 1] > 140) & (h_[..., 0] < 110) & (h_[..., 2] < 110)).mean() > 0.30: prob.append('chroma verde')
        if lap < 2.2: prob.append('borrada/vazia')
        if prob: erros.append(f'SPLIT {s:.1f}s {lado} ruim ({", ".join(prob)}) -> {arq}'); _ruins.append(arq)
    if len(partes) == 2 and re.sub(r'_\d{3,4}\.mp4$', '', partes[0]) == re.sub(r'_\d{3,4}\.mp4$', '', partes[1]): erros.append(f'SPLIT {s:.1f}s cima e baixo da MESMA FONTE ({partes[0]})')
_fn = {}   # MESMA FONTE: cortes do mesmo video-fonte (nome_ID_0001, nome_ID_0003) no mesmo video (351: reel da Erika Hilton 3x)
for s, e, x in _log:
    for f in x.split('+'):
        m = re.match(r'(.+)_\d{3,4}\.mp4$', f)
        if m: _fn.setdefault(m.group(1), []).append((s, f))
for k, v in _fn.items():
    if len(v) > 1: erros.append(f'MESMA FONTE {len(v)}x: ' + ', '.join(f'{s:.0f}s' for s, _ in v) + f' ({k[:40]})')
try:
    if json.loads(open(f'extrair/_trabalho/{nome}_log.txt', encoding='utf-8').readline()).get('figurinha_s'): erros.append('FIGURINHA GIGANTE no video (usuario proibiu figurinhas)')
except Exception: pass
if _ruins:
    QF = 'extrair/takes_quebrados.txt'; ja = set(l.split('#')[0].strip() for l in open(QF, encoding='utf-8')) if os.path.exists(QF) else set()
    with open(QF, 'a', encoding='utf-8') as q:
        for f in dict.fromkeys(_ruins):
            if f not in ja: q.write(f'{f}  # folha_erros {nome}: chroma/P&B\n')
lf = f'extrair/_trabalho/{nome}_log.txt'
if os.path.exists(lf):
    arqs = re.findall(r'[\w\-.]+?\.(?:mp4|jpg|jpeg|png)', open(lf, encoding='utf-8', errors='ignore').read().split('\n', 1)[-1])
    vist = {}
    for a in arqs: vist[a] = vist.get(a, 0) + 1
    for a, c in vist.items():
        if c > 1 and not a.startswith(('animacao', 'v3_')): erros.append(f'REPETICAO NO LOG: {a} usado {c}x')
    try:   # (usuario 14/11, 352 'lula repetido'): takes de nomes diferentes mas MESMA CENA (mesmo video-fonte) -> hash visual
        import glob as _g, vhash as _vh; pes = json.loads(open(lf, encoding='utf-8').read().split('\n', 1)[0]).get('pessoa', '')
        cam = [p for a in dict.fromkeys(arqs) for p in _g.glob(f'banco_novo/{pes}/{a}') + _g.glob(f'banco_novo/_fotos/{pes}/_raw/{a}')]
        pares = [(os.path.basename(x), os.path.basename(y)) for i, x in enumerate(cam) for y in cam[i + 1:] if _vh.parecido(x, y)]; _vh.salva()
        if pares: erros.append(f'MESMA CENA REPETIDA ({len(pares)} pares): ' + ', '.join(f'{x}={y}' for x, y in pares[:5]))
    except Exception as e: print('aviso vhash:', e)
    try:
        from usados24 import bloqueados; b24 = bloqueados(nome); r24 = sorted(set(a for a in arqs if a in b24 and a not in ('mapa.mp4', 'base.mp4', 'fig.mp4')))
        if r24: erros.append(f'REPETICAO 24 H: {len(r24)} arquivo(s) tambem em outro video: ' + ', '.join(r24[:4]))
    except Exception: pass
# folha: 1 quadro a cada 2 s com o tempo
n = int(D // 2) + 1; cols = 8; rows = (n + cols - 1) // cols; tw, th = 180, 320
sheet = Image.new('RGB', (cols * tw, rows * th), 'black'); dr = ImageDraw.Draw(sheet)
try: fo = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 22)
except Exception: fo = None
for k in range(n):
    t = min(k * 2.0, D - 0.1); r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', V, '-frames:v', '1', '-vf', f'scale={tw}:{th}', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True)
    if not r.stdout: continue
    import io; im = Image.open(io.BytesIO(r.stdout)).convert('RGB'); x, y = (k % cols) * tw, (k // cols) * th; sheet.paste(im, (x, y))
    dr.rectangle([x, y, x + 62, y + 26], fill='black'); dr.text((x + 4, y + 2), f'{t:.0f}s', fill='yellow', font=fo)
out = f'extrair/_trabalho/folha_{nome}.jpg'; sheet.save(out, quality=85)
json.dump(erros, open(f'extrair/_trabalho/folha_{nome}_erros.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('FOLHA', out); print('ERROS:', len(erros)); [print(' -', e) for e in erros]

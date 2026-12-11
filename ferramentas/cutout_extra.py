r"""(usuario 14/11 noite, apos o 351 'melhor video'): CUTOUT GIGANTE ATRAVESSANDO a tela mais 2-3 vezes ao longo da timeline (alem da intro).
Recorta (rembg) fotos com 1 rosto conferido (personagem; 1 delas do ANTAGONISTA se houver) e passa por cima do video (sem legenda), de ponta a ponta,
alternando o sentido (dir->esq / esq->dir), com balanco de 'andando'. Fotos nunca repetem (24 h, takes_quebrados, _cutouts_usados).
uso (venv-whisper): python ferramentas\cutout_extra.py <base_in.mp4> <pessoa> <base_out.mp4> <nome> [tintro=7.1] [n=3]   (ANTAG=<pasta> opcional)"""
import os, sys, glob, random, subprocess
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); sys.path.insert(0, 'ferramentas')
vin, pessoa, vout, nome = sys.argv[1:5]; TI = float(sys.argv[5]) if len(sys.argv) > 5 else 7.1; N = int(sys.argv[6]) if len(sys.argv) > 6 else 3
from usados24 import bloqueados, registra
from rembg import remove, new_session
from PIL import Image
import cv2, numpy as np
try: from rosto_id import score as _sc, LIM as _L
except Exception: _sc = None
U24 = bloqueados(nome); rng = random.Random(nome)
RU = (open('extrair/takes_quebrados.txt', encoding='utf-8').read() if os.path.exists('extrair/takes_quebrados.txt') else '')
UF = 'banco_novo/_cutouts_usados.txt'; usd = set(open(UF, encoding='utf-8').read().split('\n')) if os.path.exists(UF) else set()
W = os.path.join('extrair', '_trabalho', 'cutx_' + nome); os.makedirs(W, exist_ok=True)
D = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', vin], capture_output=True, text=True).stdout.strip())
sess = new_session('u2netp'); det = None; AQUI = set(); EXCL = set(os.environ.get('CUTX_EXCL', '').split(','))   # foto do cutout da intro deste video
def um_rosto(im):
    global det
    a = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
    det = cv2.FaceDetectorYN.create(os.path.join('ferramentas', 'ia', 'yunet.onnx'), '', (a.shape[1], a.shape[0]), 0.6)
    _, fa = det.detect(a)
    if fa is None or not len(fa): return False
    ar = sorted([x[2] * x[3] for x in fa], reverse=True); return not (len(ar) > 1 and ar[1] > ar[0] * 0.12)
def cutout(p, k, relax=False):   # relax: banco curto -> aceita foto ja usada em cutout de OUTRO video (nunca a do proprio video)
    fs = [f for f in glob.glob(f'banco_novo/_fotos/{p}/_raw/*.jpg') if os.path.basename(f) not in RU and os.path.basename(f) not in EXCL and f.replace(chr(92), '/') not in AQUI and (relax or (os.path.basename(f) not in U24 and f.replace(chr(92), '/') not in usd))]
    rng.shuffle(fs)
    for f in fs[:40]:
        try: im = Image.open(f).convert('RGB')
        except Exception: continue
        if min(im.size) < 500: continue
        if _sc:
            try:
                s_ = _sc(p, f)
                if s_ is None or s_ < _L: continue
            except Exception: continue
        try:
            if not um_rosto(im): continue
        except Exception: pass
        o = remove(im, session=sess)
        # (usuario 17/11, nota 8,5 do real378: 'cutout pequeno e TRANSPARENTE, como figurinha') bbox pelo alfa FORTE (>128), rejeita recorte translucido/pequeno e ENDURECE o alfa
        _a = np.asarray(o)[:, :, 3]; _f = _a > 128
        if _f.sum() < 0.12 * _a.size or np.median(_a[_f]) < 235: continue
        _ys, _xs = np.where(_f); bb = (int(_xs.min()), int(_ys.min()), int(_xs.max()) + 1, int(_ys.max()) + 1)
        if (bb[2] - bb[0]) < (bb[3] - bb[1]) * 0.22 or (bb[3] - bb[1]) < im.size[1] * 0.5: continue
        _n = np.asarray(o).copy(); _n[:, :, 3] = np.clip((_n[:, :, 3].astype(int) - 48) * 255 // 152, 0, 255).astype(np.uint8); o = Image.fromarray(_n, 'RGBA')
        o = o.crop(bb); o = o.resize((max(2, int(o.size[0] * 1500 / o.size[1])), 1500)); o.thumbnail((2400, 1500))
        out = os.path.join(W, f'c{k}.png'); o.save(out); usd.add(f.replace(chr(92), '/')); AQUI.add(f.replace(chr(92), '/'))
        open(UF, 'a', encoding='utf-8').write(f.replace(chr(92), '/') + '\n'); return out, os.path.basename(f)
    return None, None
ANTAG = os.environ.get('ANTAG', '')
quem = [pessoa] * N
if ANTAG and ANTAG not in ('0', pessoa) and N >= 2: quem[N // 2] = ANTAG   # 1 das passagens = antagonista (capa ja mostra os dois)
cuts = []
for k, p in enumerate(quem):
    c, f = cutout(p, k)
    if not c and p != pessoa: c, f = cutout(pessoa, k)
    if not c: c, f = cutout(pessoa, k, relax=True)
    if c: cuts.append((c, f))
if not cuts: sys.exit('SEM CUTOUT EXTRA livre de ' + pessoa)
LA = 1.9; ini, fim = TI + 4, D - 6   # depois da intro, antes do fim (CTA)
ts = [ini + (fim - ini) * (i + 0.5) / len(cuts) for i in range(len(cuts))]
# (usuario 14/11 noite) EFEITO ESPECIAL 1x por video (CUTX_ESP=0 desliga): numa das passagens entra um 2o cutout -> DUPLA (os dois se cruzam, um de cada lado)
# ou SUCESSIVA (o 2o vem logo atras, mesmo sentido). 2o = antagonista se houver foto, senao outra foto do personagem.
ESP = None
if os.environ.get('CUTX_ESP', '1') == '1' and cuts:
    _p2 = ANTAG if ANTAG and ANTAG not in ('0', pessoa) else pessoa
    c2, f2 = cutout(_p2, 90)
    if not c2: c2, f2 = cutout(pessoa, 90, relax=True)
    if c2: ESP = (len(cuts) // 2, c2, f2, 'dupla')   # (usuario) SEMPRE CRUZAMENTO: um vem da direita e o outro da esquerda ao mesmo tempo
inp = ['-i', vin]; fc = []; cur = '0:v'; ni = 1
def _passa(img, t0, sentido, tag):
    global cur, ni
    cw = Image.open(img).size[0]; inp.extend(['-loop', '1', '-i', img])
    x = f"1080-(1080+{cw})*(t-{t0:.2f})/{LA}" if sentido == 0 else f"-{cw}+(1080+{cw})*(t-{t0:.2f})/{LA}"
    fc.append(f"[{ni}:v]format=rgba[k{tag}];[{cur}][k{tag}]overlay=x='{x}':y='1920-h+60+16*abs(sin(t*9))':eval=frame:enable='between(t,{t0:.2f},{t0 + LA:.2f})'[o{tag}]"); cur = f'o{tag}'; ni += 1
for i, ((c, f), t0) in enumerate(zip(cuts, ts)):
    _passa(c, t0, i % 2, str(i))
    if ESP and ESP[0] == i:
        _passa(ESP[1], t0 if ESP[3] == 'dupla' else t0 + 0.55, (1 - i % 2) if ESP[3] == 'dupla' else i % 2, f'e{i}')
r = subprocess.run(['ffmpeg', '-y', '-v', 'error', *inp, '-filter_complex', ';'.join(fc) + f';[{cur}]format=yuv420p[o]', '-map', '[o]', '-t', f'{D:.3f}', '-an', '-c:v', 'libx264', '-crf', '16', '-preset', 'veryfast', vout], capture_output=True, text=True)
if r.returncode: sys.exit('ffmpeg: ' + r.stderr[-400:])
try: registra(nome, [f for _, f in cuts], 'cutout_extra')
except Exception: pass
print('CUTOUT EXTRA OK', len(cuts), 'passagens em', ', '.join(f'{t:.1f}s' for t in ts), '|', ', '.join(f for _, f in cuts), '| ESPECIAL:', f'{ESP[3]} em {ts[ESP[0]]:.1f}s ({ESP[2]})' if ESP else 'nao')

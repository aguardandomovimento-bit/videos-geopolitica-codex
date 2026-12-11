r"""(usuario 27/11 02:36 "precisa apagar takes ruins, pode procurar que vai achar") PENEIRA 2 - filtros NOVOS que a peneira_banco nao tinha:
SEM_ROSTO (nenhum rosto em 4 quadros), ROSTO_MINUSCULO (maior rosto < 0,5% do quadro em todos), TELA_EM_TELA (bordas/letterbox: area util < 55%),
BAIXA_RES (lado menor < 360 px), MULTIDAO (>= 4 rostos na maioria dos quadros, pessoa diluida).
Gera CSV no formato do aplica_peneira (pasta;arquivo;motivo;detalhe). MIN_FICA (padrao 15): nunca deixa a pasta abaixo disso (tira os piores primeiro).
uso (venv-whisper): python ferramentas\peneira_ruins.py pasta1 [pasta2 ...]  -> extrair\_trabalho\peneira\PENEIRA2_<data>.csv ; depois aplica_peneira.py <csv>"""
import os, sys, glob, time, subprocess, numpy as np, cv2
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
DET = os.path.join(R, 'ferramentas', 'ia', 'yunet.onnx'); MIN = int(os.environ.get('MIN_FICA', '15'))
OUT = 'extrair/_trabalho/peneira'; os.makedirs(OUT, exist_ok=True); CSV = f"{OUT}/PENEIRA2_{time.strftime('%Y-%m-%d_%H%M')}.csv"
def quadros(f, n=4):
    try: d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True, timeout=20).stdout.strip() or 0)
    except Exception: d = 0
    qs = []
    for i in range(n):
        t = d * (i + 1) / (n + 1)
        r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', f, '-frames:v', '1', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True, timeout=30)
        if r.stdout:
            im = cv2.imdecode(np.frombuffer(r.stdout, np.uint8), cv2.IMREAD_COLOR)
            if im is not None: qs.append(im)
    return qs
def util(im):
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32); h, w = g.shape
    rs, cs = g.std(axis=1) < 6, g.std(axis=0) < 6
    top = next((i for i in range(h) if not rs[i]), h); bot = next((i for i in range(h) if not rs[h - 1 - i]), h)
    lef = next((i for i in range(w) if not cs[i]), w); rig = next((i for i in range(w) if not cs[w - 1 - i]), w)
    return max(0, h - top - bot) * max(0, w - lef - rig) / (h * w)
linhas = ['pasta;arquivo;motivo;detalhe']
for p in sys.argv[1:]:
    fs = sorted(glob.glob(f'banco_novo/{p}/*.mp4')); ruins = []
    for f in fs:
        qs = quadros(f)
        if not qs: continue
        h, w = qs[0].shape[:2]; det = cv2.FaceDetectorYN.create(DET, '', (w, h), 0.6)
        areas, nros = [], []
        for q in qs:
            det.setInputSize((q.shape[1], q.shape[0])); _, fa = det.detect(q)
            fa = [] if fa is None else fa
            nros.append(len(fa)); areas.append(max((x[2] * x[3] for x in fa), default=0) / (q.shape[0] * q.shape[1]))
        u = float(np.median([util(q) for q in qs])); mot = None; nota = 0
        if max(areas) == 0: mot, nota = 'SEM_ROSTO', 5
        elif max(areas) < 0.005: mot, nota = 'ROSTO_MINUSCULO', 4
        elif u < 0.55: mot, nota = 'TELA_EM_TELA', 3
        elif min(w, h) < 360: mot, nota = 'BAIXA_RES', 2
        elif sum(n >= 4 for n in nros) > len(nros) / 2: mot, nota = 'MULTIDAO', 1
        if mot: ruins.append((nota, os.path.basename(f), mot, f'rosto_max={max(areas):.4f} util={u:.2f} res={w}x{h} rostos={nros}'))
    ruins.sort(reverse=True); cabe = max(0, len(fs) - MIN)
    for r in ruins[:cabe]: linhas.append(f'{p};{r[1]};{r[2]};{r[3]}')
    print(f'{p}: {len(fs)} takes, ruins {len(ruins)}, sai {min(cabe, len(ruins))}', flush=True)
open(CSV, 'w', encoding='utf-8').write('\n'.join(linhas) + '\n'); print('CSV', CSV)

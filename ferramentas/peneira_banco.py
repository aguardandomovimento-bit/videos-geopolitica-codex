r"""(usuario 16/11) PENEIRA DO GRANDE BANCO = SO RELATORIO. NADA e apagado/movido: o usuario le o relatorio (arquivo + MOTIVO) e decide.
Motivos: DUPLICATA (mesma cena de outro take mantido; vhash), PRETO_E_BRANCO, ESCURA, CURTA (<1,2 s), CORROMPIDO (sem video/duracao), BORRADA (nitidez baixa; PENEIRA_NITIDEZ=25), FONTE_EXCESSO (> MAXF takes do mesmo video-fonte).
Mantem por grupo: clipe do usuario (_up-) > banco antigo (ant_) > maior arquivo.
uso (venv-whisper): python ferramentas\peneira_banco.py [pasta ...]   (sem pasta = todas as pastas de banco_novo sem '_')
saida: extrair\_trabalho\peneira\PENEIRA_<data>.csv (pasta;arquivo;motivo;detalhe) + RESUMO_<data>.txt"""
import os, sys, glob, re, time, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vhash
import cv2
ROSTO = os.environ.get('PENEIRA_ROSTO', '0') == '1'
if ROSTO: from enquadra import rosto as rosto_f
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
LIM = int(os.environ.get('PENEIRA_LIM', '40')); MAXF = int(os.environ.get('PENEIRA_MAXF', '6'))
PCT = int(os.environ.get('PENEIRA_PCT', '20'))
NIT = float(os.environ.get('PENEIRA_NITIDEZ', '25'))   # (17/11 Aviaozinho) variancia do Laplaciano < NIT = BORRADA (calibrado: ~3% pior do banco)
OUT = 'extrair/_trabalho/peneira'; os.makedirs(OUT, exist_ok=True); D = time.strftime('%Y-%m-%d')
_T = os.environ.get('PENEIRA_TAG', ''); CSV = f'{OUT}/PENEIRA_{D}{_T}.csv'; RES = f'{OUT}/RESUMO_{D}{_T}.txt'
pastas = sys.argv[1:] or sorted(os.path.basename(p.rstrip('/\\')) for p in glob.glob('banco_novo/*/') if not os.path.basename(p.rstrip('/\\')).startswith('_'))
def dur(f):
    try: return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True, timeout=20).stdout or 0)
    except Exception: return 0.0
def cor(f, d):
    """mesmo criterio da folha_erros: canal max-min < 10 = P&B; brilho < 30 = escura (2 de 3 quadros)."""
    pb = es = 0
    for fr in (0.25, 0.5, 0.75):
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{d * fr:.2f}', '-i', f, '-frames:v', '1', '-vf', 'scale=96:170', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        if len(raw) < 96 * 170 * 3: continue
        a = np.frombuffer(raw[:96 * 170 * 3], np.uint8).reshape(170, 96, 3).astype(int)
        pb += (a.max(axis=2) - a.min(axis=2)).mean() < 10; es += a.mean() < 30
    return pb >= 2, es >= 2
def nitidez(f, d):
    """(17/11) nitidez = melhor variancia do Laplaciano em 2 quadros (360x640 cinza). Baixa = borrado/sem foco."""
    vs = []
    for fr in (0.3, 0.6):
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{d * fr:.2f}', '-i', f, '-frames:v', '1', '-vf', 'scale=360:640', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
        if len(raw) < 360 * 640: continue
        vs.append(cv2.Laplacian(np.frombuffer(raw[:360 * 640], np.uint8).reshape(640, 360), cv2.CV_64F).var())
    return max(vs) if vs else None
def fonte(f):
    b = re.sub(r'^(ant_|_up-)', '', os.path.basename(f)); b = re.sub(r'_\d+\.mp4$', '', b)
    return b
def qual(f):
    b = os.path.basename(f); return (0 if '_up-' in b else 1 if b.startswith('ant_') else 2, -os.path.getsize(f), b)
linhas = []; resumo = []
for p in pastas:
    fs = sorted(f for f in glob.glob(f'banco_novo/{p}/*.mp4') if '_zi' not in f)
    if not fs: continue
    ruins = {}; hs = []
    for f in fs:
        d = dur(f)
        if d <= 0: ruins[f] = ('CORROMPIDO', 'sem duracao/video'); continue
        if d < 1.2: ruins[f] = ('CURTA', f'{d:.2f}s'); continue
        pb, es = cor(f, d)
        if pb: ruins[f] = ('PRETO_E_BRANCO', 'proibido pelo usuario'); continue
        if es: ruins[f] = ('ESCURA', 'brilho medio < 30'); continue
        nt = nitidez(f, d)
        if nt is not None and nt < NIT: ruins[f] = ('BORRADA', f'nitidez {nt:.1f} < {NIT:g}'); continue
        if ROSTO:   # (usuario 19/11) video sem rosto / rosto muito baixo (barriga, espelho) = mal enquadrado
            try:
                _w, _h, _cx, _cy = rosto_f(f)
                if _cx is None: ruins[f] = ('SEM_ROSTO', 'nenhum rosto em 3 quadros'); continue
                if _cy / _h > 0.72: ruins[f] = ('MAL_ENQUADRADO', f'rosto muito baixo (y={_cy / _h:.2f})'); continue
            except Exception: pass
        v = vhash.h(f)
        if v is not None: hs.append((f, v))
    vhash.salva()
    mant = []
    for f, v in sorted(hs, key=lambda x: qual(x[0])):
        hit = next(((m, bin(v ^ mv).count('1')) for m, mv in mant if bin(v ^ mv).count('1') <= LIM), None)
        if hit: ruins[f] = ('DUPLICATA', f'mesma cena de {os.path.basename(hit[0])} (dist {hit[1]})')
        else: mant.append((f, v))
    porf = {}
    for f, _ in mant: porf.setdefault(fonte(f), []).append(f)
    for fo, lst in porf.items():
        if len(lst) > MAXF:   # (usuario 19/11) FONTE_EXCESSO: mantem so PCT% (padrao 20) dos takes do mesmo video-fonte, escolhidos por SEQUENCIA MATEMATICA (passo aureo) ao longo do video
            lst2 = sorted(lst, key=lambda x: (qual(x)[0] != 0, os.path.basename(x))); n = len(lst2); k = max(2, -(-n * PCT // 100)); keep = set(); g = 0.6180339887
            for i in range(k):
                j = int(((i * g) % 1.0) * n); 
                while j in keep: j = (j + 1) % n
                keep.add(j)
            for j, f in enumerate(lst2):
                if j not in keep: ruins[f] = ('FONTE_EXCESSO', f'{n} takes do mesmo video-fonte {fo} (mantem {k} = {PCT}%)')
    for f, (m, det) in sorted(ruins.items()): linhas.append(f'{p};{os.path.basename(f)};{m};{det}')
    cont = {}
    for m, _ in ruins.values(): cont[m] = cont.get(m, 0) + 1
    resumo.append(f'{p}: {len(fs)} takes -> sugere tirar {len(ruins)} ' + ' '.join(f'{k}={v}' for k, v in sorted(cont.items())) + f' | ficam {len(fs) - len(ruins)}')
    print(resumo[-1], flush=True)
    open(CSV, 'w', encoding='utf-8').write('pasta;arquivo;motivo;detalhe\n' + '\n'.join(linhas) + '\n')
tot = len(linhas)
open(RES, 'w', encoding='utf-8').write(f'PENEIRA {D} (SO RELATORIO; nada apagado). Sugestoes: {tot}. Detalhe por arquivo: {CSV}\n' + '\n'.join(resumo) + '\n')
print('PENEIRA FIM', tot, 'sugestoes ->', RES)

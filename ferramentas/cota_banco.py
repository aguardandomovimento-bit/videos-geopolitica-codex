r"""(19/11, ORDEM do usuario: banco pente fino 70-80%) 2a passada: por pasta de banco_novo, MANTEM so os melhores takes (nitidez + resolucao) ate COTA% (padrao 30, minimo MINK=25) e lista o resto como COTA_EXCESSO.
So relatorio (CSV pasta;arquivo;motivo;detalhe); aplicar com aplica_peneira.py (move p/ _lixo, reversivel). Roda em baixa prioridade.
uso: python ferramentas\cota_banco.py [pasta ...]  (env COTA=30 MINK=25)"""
import os, sys, glob, math, time, subprocess, csv, numpy as np, cv2
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
COTA = float(os.environ.get('COTA', '30')) / 100; MINK = int(os.environ.get('MINK', '25'))
OUT = 'extrair/_trabalho/peneira'; os.makedirs(OUT, exist_ok=True)
CSV = f"{OUT}/COTA_{time.strftime('%Y-%m-%d')}.csv"
pastas = sys.argv[1:] or sorted(b for b in (os.path.basename(os.path.normpath(p)) for p in glob.glob('banco_novo/*/')) if not b.startswith('_'))
def score(f):
    try: d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True, timeout=20).stdout or 0)
    except Exception: return -1
    vs = []
    for fr in (0.3, 0.6):
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{d*fr:.2f}', '-i', f, '-frames:v', '1', '-vf', 'scale=360:640', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
        if len(raw) >= 360 * 640: vs.append(cv2.Laplacian(np.frombuffer(raw[:360*640], np.uint8).reshape(640, 360), cv2.CV_64F).var())
    return (max(vs) if vs else 0) + math.log1p(os.path.getsize(f) / max(d, 1)) * 5
w = csv.writer(open(CSV, 'w', encoding='utf-8', newline=''), delimiter=';'); w.writerow(['pasta', 'arquivo', 'motivo', 'detalhe'])
for p in pastas:
    fs = [f for f in glob.glob(f'banco_novo/{p}/*.mp4')]
    if len(fs) <= MINK: continue
    k = max(MINK, math.ceil(len(fs) * COTA))
    sc = sorted(((score(f), f) for f in fs), reverse=True)
    for s, f in sc[k:]: w.writerow([p, os.path.basename(f), 'COTA_EXCESSO', f'ranking {sc.index((s, f)) + 1}/{len(fs)} (mantem {k})'])
    print(p, len(fs), '->', k, flush=True)

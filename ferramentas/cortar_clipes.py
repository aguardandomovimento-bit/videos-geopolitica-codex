r"""(usuario 16/11) CORTA OS CLIPES ORIGINAIS que ainda NAO viraram take, em poucos takes bons por clipe (max MAXT, espacados), p/ banco_novo/<pasta>/<pasta>_cl-<fonte>_NN.mp4.
Nao mexe em clipes_originais (so le) e nao apaga nada. Pula clipe cujo id (numero longo do reel) ja aparece em algum take de banco_novo.
Cada corte: 2-3 s, comeca numa mudanca de cena (ffmpeg scene) ou, sem cena, em pontos espacados; recusa P&B/escuro/sem movimento. Depois rode peneira_banco.py (relatorio).
uso (venv-whisper): python ferramentas\cortar_clipes.py [pasta ...] [--max 4] [--teste]   (--teste = so conta, nao corta)"""
import os, sys, re, glob, subprocess, numpy as np
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
a = sys.argv[1:]; MAXT = int(a[a.index('--max') + 1]) if '--max' in a else 4
if '--max' in a: del a[a.index('--max'):a.index('--max') + 2]
TESTE = '--teste' in a; pastas = [x for x in a if not x.startswith('--')] or sorted(os.listdir('clipes_originais'))
MAPA = {'multidão': 'multidao'}
LOG = 'extrair/_trabalho/cortar_clipes_16-11.csv'; os.makedirs(os.path.dirname(LOG), exist_ok=True)
def run(c): return subprocess.run(c, capture_output=True, text=True, errors='replace')
def dur(f):
    try: return float(run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]).stdout or 0)
    except Exception: return 0.0
def ident(f):
    m = re.findall(r'\d{12,}', os.path.basename(f)); return m[-1] if m else os.path.splitext(os.path.basename(f))[0]
def cenas(f):
    o = run(['ffmpeg', '-v', 'info', '-i', f, '-vf', "select='gt(scene,0.35)',showinfo", '-an', '-f', 'null', '-']).stderr
    return [float(x) for x in re.findall(r'pts_time:([\d.]+)', o)]
def bom(f, t):
    """quadro em t: colorido, nao escuro, com algum detalhe."""
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', f, '-frames:v', '1', '-vf', 'scale=96:170', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    if len(raw) < 96 * 170 * 3: return False
    im = np.frombuffer(raw[:96 * 170 * 3], np.uint8).reshape(170, 96, 3).astype(int)
    return (im.max(axis=2) - im.min(axis=2)).mean() >= 10 and im.mean() >= 30 and im.std() >= 18
usados = ' '.join(os.listdir(f'banco_novo/{p}') if os.path.isdir(f'banco_novo/{p}') else [] for p in []) if False else None
tot_c = tot_t = 0
for p in pastas:
    src = f'clipes_originais/{p}'
    if not os.path.isdir(src): continue
    dst_p = MAPA.get(p, p); dst = f'banco_novo/{dst_p}'; os.makedirs(dst, exist_ok=True)
    ja = ' '.join(os.listdir(dst))
    for f in sorted(glob.glob(src + '/*.mp4')):
        i = ident(f)
        if i in ja: continue
        d = dur(f)
        if d < 4: continue
        pts = [t for t in cenas(f) if 0.5 < t < d - 3.2]; esc = []
        for t in pts:
            if all(abs(t - e) > max(4, d / (MAXT + 1)) for e in esc) and bom(f, t + 0.8): esc.append(t)
            if len(esc) >= MAXT: break
        k = 1
        while len(esc) < min(MAXT, 2) and k <= MAXT + 2:   # sem cena detectada: pontos espacados
            t = d * k / (MAXT + 2); k += 1
            if all(abs(t - e) > 3 for e in esc) and t < d - 3.2 and bom(f, t + 0.8): esc.append(t)
        tot_c += 1
        for n, t in enumerate(sorted(esc), 1):
            nome = f'{dst_p}_cl-{re.sub(r"[^A-Za-z0-9]", "", os.path.splitext(os.path.basename(f))[0])[:28]}_{i[-6:]}_{n:02d}.mp4'; out = f'{dst}/{nome}'
            tot_t += 1
            if TESTE or os.path.exists(out): continue
            run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.2f}', '-i', f, '-t', '2.6', '-an', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', out])
            open(LOG, 'a', encoding='utf-8').write(f'{p};{os.path.basename(f)};{t:.2f};{nome}\n')
    print(f'{p}: clipes novos {tot_c} takes {tot_t}', flush=True)
print('CORTAR FIM', 'TESTE (nada cortado)' if TESTE else 'cortados', tot_t, 'takes de', tot_c, 'clipes')

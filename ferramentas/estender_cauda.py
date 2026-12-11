r"""Completa o FIM do video com takes em MOVIMENTO (nunca congela quadro) ate o alvo (padrao 64,4 s). Usa takes de banco\geopolitica e banco\mapas ainda nao usados, com zoom lento.
uso: python ferramentas\estender_cauda.py <nome> [alvo_s]   (altera extrair\_trabalho\<nome>.mp4; guarda extrair\_trabalho\<nome>_sem_cauda.mp4). Rodar ANTES do polir.py."""
import os, sys, random, glob, subprocess, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
sys.path.insert(0, 'ferramentas')
from recorte import THREADS
nome = sys.argv[1]; alvo = float(sys.argv[2]) if len(sys.argv) > 2 else 64.4
base = os.path.join('extrair', '_trabalho', nome + '.mp4')
bak = os.path.join('extrair', '_trabalho', nome + '_sem_cauda.mp4')
if not os.path.exists(bak): shutil.copy(base, bak)
shutil.copy(bak, base)
dur = lambda f: float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip())
dv = dur(base); falta = alvo - dv
if falta <= 0.05: print('nada a fazer', dv); sys.exit(0)
USADOS = os.path.join('extrair', 'usados_novo.txt')
usados = set(open(USADOS, encoding='utf-8').read().split('\n')) if os.path.exists(USADOS) else set()
pool = [f for p in ('geopolitica', 'mapas') for f in glob.glob(os.path.join('banco', p, '*.mp4')) if '_fx' not in f and os.path.basename(f)[:-4] not in usados]
random.seed(nome); random.shuffle(pool)
W = os.path.join('extrair', '_trabalho', 'cauda_' + nome); os.makedirs(W, exist_ok=True)
n = max(2, int(falta / 1.3 + 0.999)); seg = (falta + 0.15 * n) / n; segs = []
for i in range(n):
    f = pool[i]; out = os.path.join(W, f'c{i}.mp4'); z = random.choice(['1+0.14*t/{d}', '1.14-0.14*t/{d}']).format(d=seg)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-threads', THREADS, '-ss', '0.2', '-t', f'{seg:.2f}', '-i', f, '-vf',
                    f"scale=w='1080*({z})':h=-2:eval=frame,crop=1080:1920,fps=30,format=yuv420p", '-an', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', out], check=True)
    segs.append(out); open(USADOS, 'a', encoding='utf-8').write(os.path.basename(f)[:-4] + '\n')
lst = os.path.join(W, 'lista.txt'); open(lst, 'w').write(''.join(f"file '{os.path.abspath(s).replace(chr(92), '/')}'\n" for s in [base if False else bak] + segs))
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-threads', THREADS, '-f', 'concat', '-safe', '0', '-i', lst, '-an', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', base], check=True)
print('OK', nome, round(dv, 1), '->', round(dur(base), 1), 'cauda com', n, 'takes em movimento')

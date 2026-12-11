r"""(15/11) Traz os clipes EDITADOS A MAO pelo usuario (clipes_originais/<pessoa>) para o banco SEM mover/alterar nada:
hardlink em banco_novo/_entrada/up_<pessoa>/up_<arquivo> + recortar_pessoa (takes de 2 s) -> banco_novo/<pessoa>/<pessoa>_up-<arquivo>_NNNN.mp4 (marca: "_up-" no nome).
O montador (UP_PCT, padrao 25%) usa 20-30% de takes up_ em todo video.
uso (venv-whisper): python ferramentas/importa_originais.py <pessoa> [--max N]
Identidade = a PASTA que o usuario criou (ele avisou que algumas estao misturadas: conferir os quadros depois)."""
import os, sys, glob, subprocess, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
a = sys.argv[1:]; p = a[0]; mx = a[a.index('--max') + 1] if '--max' in a else '60'
src = sorted(f for f in glob.glob(f'clipes_originais/{p}/*.*') if f.lower().endswith(('.mp4', '.mov', '.webm')))
D = f'banco_novo/_entrada/up_{p}'; os.makedirs(D, exist_ok=True); L = []
for f in src:
    d = os.path.join(D, 'up_' + os.path.basename(f))
    if not os.path.exists(d):
        try: os.link(f, d)
        except OSError: shutil.copy2(f, d)
    L.append(d)
print(p, len(L), 'clipes do usuario', flush=True)
py = os.path.join(ROOT, 'ferramentas', '.venv-whisper', 'Scripts', 'python.exe')
if L: subprocess.run([py, 'ferramentas/recortar_pessoa.py', p] + L + ['--max', mx], env={**os.environ, 'PORVID': '3', 'DEDUP': '1', 'PYTHONIOENCODING': 'utf-8'})

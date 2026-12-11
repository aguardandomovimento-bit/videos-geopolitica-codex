import os, sys, subprocess, ast, shutil
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PY = os.path.join('ferramentas', '.venv-whisper', 'Scripts', 'python.exe')
nome, ini, foto, comp, seed = sys.argv[1:6]
env = {**os.environ, 'PYTHONIOENCODING': 'utf-8', 'ESTILO': 'novo', 'FX': '1', 'MODELO_FX': '1', 'MINSLOT': '1.5', 'TMAX': '0.30', 'FMAX': '0', 'BMAX': '0.0', 'BROLL_PIXABAY': '0', 'TEXTO_LIMPO': '1', 'TEMAS_OK': 'brasil', 'SYNC_MIN': '70', 'SYNC_FLOOR': '0.85', 'WORKERS': '2', 'FOTOMODE': '1', 'NOVO_MIX': '1', 'COMP': comp}
for k in ('DIVIDIDA', 'SEMFX30'): env.pop(k, None)
r = subprocess.run([PY, 'ferramentas/montar_sync.py', nome, ini, foto, seed], capture_output=True, text=True, env=env)
src = f'extrair/postar/{nome}_v2.mp4'
if os.path.exists(src):
    rel = ast.literal_eval(r.stdout.strip().splitlines()[-1]) if r.stdout.strip() else {}
    shutil.move(src, f'producao_09-11/{nome}_s{seed}.mp4'); print(nome, seed, rel.get('dur'), 'sync30', rel.get('sync30'), 'sync', rel.get('sync'), rel.get('notas'), flush=True)
else: print(nome, seed, 'FALHOU', (r.stdout + r.stderr)[-600:], flush=True)

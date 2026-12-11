import os, sys, subprocess, glob, random, ast, shutil
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PY = os.path.join('ferramentas', '.venv-whisper', 'Scripts', 'python.exe')
n = int(sys.argv[1]); ini = sys.argv[2]; comp = sys.argv[3]; nome = f'real{n}'
fts = sorted(glob.glob(f'banco_novo/_dedo/{ini}/*.png')); foto = random.Random(n).choice(fts) if fts else 'banco_novo/_dedo/emoji_dedo.png'
env = {**os.environ, 'PYTHONIOENCODING': 'utf-8', 'ESTILO': 'novo', 'FX': '1', 'MODELO_FX': '1', 'MINSLOT': '1.5', 'TMAX': '0.30', 'FMAX': '8', 'BMAX': '0.35', 'SYNC_MIN': '70', 'SYNC_FLOOR': '0.85', 'WORKERS': '2', 'FOTOMODE': '1', 'NOVO_MIX': '1', 'TEXTO_LIMPO': '1', 'NOREG': '1', 'COMP': comp, 'MUSICA': f'musica/trilha_{1 + n % 4}.mp3'}
r = subprocess.run([PY, 'ferramentas/montar_sync.py', nome, ini, foto, '5'], capture_output=True, text=True, env=env)
src = f'extrair/postar/{nome}_v2.mp4'
ls_ = [l for l in r.stdout.strip().splitlines() if l.startswith('{')]
if os.path.exists(src) and ls_:
    rel = ast.literal_eval(ls_[-1]); shutil.move(src, f'extrair/_trabalho/m4_{nome}.mp4'); shutil.copy(f'extrair/_trabalho/{nome}_log.txt', f'extrair/_trabalho/m4_{nome}_log.txt')
    print(nome, 'dur', rel['dur'], 'sync30', rel['sync30'], 'sync', rel['sync'], 'tempo', rel['tempo_por_assunto'], flush=True)
else: print(nome, 'FALHOU', (r.stdout + r.stderr)[-300:].replace('\n', ' '), flush=True)

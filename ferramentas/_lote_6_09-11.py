import os, sys, subprocess, json, shutil, ast
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
PY = os.path.join('ferramentas', '.venv-whisper', 'Scripts', 'python.exe')
base = {**os.environ, 'PYTHONIOENCODING': 'utf-8', 'ESTILO': 'novo', 'FX': '1', 'SEMFX30': '1', 'MINSLOT': '1.3', 'TMAX': '0.30', 'FMAX': '5', 'BMAX': '0.28', 'SYNC_MIN': '70', 'SYNC_FLOOR': '0.85', 'WORKERS': '3', 'FOTOMODE': '1', 'NOVO_MIX': '1', 'DIVIDIDA': '1'}
V = [('noticia_esq_bolsa', 'lula', 'lula,dilma'), ('noticia_dir_obras', 'tarcisio', 'tarcisio,nunes'), ('esperanca_esq_lula', 'lula', 'lula,dilma'),
     ('esperanca_dir_fe', 'bolsonaro', 'bolsonaro,michele,flavio,tarcisio,eduardo'), ('curiosidade_esq_lula', 'lula', 'lula'), ('curiosidade_dir_michelle', 'michele', 'michele')]
os.makedirs('producao_09-11', exist_ok=True)
for nome, ini, comp in V:
    best = None
    for seed in (31, 32, 33):
        r = subprocess.run([PY, 'ferramentas/montar_sync.py', nome, ini, '-', str(seed)], capture_output=True, text=True, env={**base, 'COMP': comp})
        src = f'extrair/postar/{nome}_v2.mp4'
        if os.path.exists(src):
            rel = ast.literal_eval(r.stdout.strip().splitlines()[-1]) if r.stdout.strip() else {}
            sc = (rel.get('sync30', 0), rel.get('sync', 0))
            print(nome, seed, 'sync30', sc[0], 'sync', sc[1], 'dur', rel.get('dur'), flush=True)
            if best is None or sc > best[0]:
                best = (sc, seed, rel); shutil.copy(src, f'producao_09-11/{nome}.mp4')
            if sc[0] >= 80 and sc[1] >= 75: break
        else:
            print(nome, seed, 'FALHOU', (r.stdout + r.stderr)[-200:], flush=True)
    if best: json.dump(best[2], open(f'producao_09-11/{nome}.json', 'w'), ensure_ascii=False)
    for f in (f'extrair/postar/{nome}_v2.mp4',):
        if os.path.exists(f): os.remove(f)
print('FIM', flush=True)

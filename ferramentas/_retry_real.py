import os, sys, subprocess, glob, random, json, re, shutil
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PY = os.path.join('ferramentas', '.venv-whisper', 'Scripts', 'python.exe')
n = int(sys.argv[1]); nome = f'real{n}'
plano = {p['n']: p for p in json.load(open('extrair/_trabalho/plano_prep.json', encoding='utf-8'))}
words = json.load(open(f'extrair/_audio/{nome}_orig.json', encoding='utf-8'))['words']
ms = open('ferramentas/montar_sync.py', encoding='utf-8-sig').read()
PES = eval(re.search(r'PESSOAS = (\[.*?\])\nTEMAS', ms, re.S).group(1).replace('\n', ' '))
import unicodedata
def norm(s): return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode())
txt = ' '.join(norm(w['w']) + ' ' for w in words[:60])
cands = [p for rx, p in PES if re.search(rx, txt)] or ['trump']
for seed in sys.argv[2:]:
    for ini in cands[:2]:
        fts = sorted(glob.glob(f'banco_novo/_dedo/{ini}/*.png')); foto = random.Random(n).choice(fts) if fts else '-'
        env = {**os.environ, 'PYTHONIOENCODING': 'utf-8', 'ESTILO': 'novo', 'FX': '1', 'MODELO_FX': '1', 'MINSLOT': '1.5', 'TMAX': '0.30', 'FMAX': '6', 'BMAX': '0.30', 'SYNC_MIN': '70', 'SYNC_FLOOR': '0.85', 'WORKERS': '2', 'FOTOMODE': '1', 'NOVO_MIX': '1', 'TEXTO_LIMPO': '1', 'MUSICA': f'musica/trilha_{1 + n % 4}.mp3'}
        r = subprocess.run([PY, 'ferramentas/montar_sync.py', nome, ini, foto, seed], capture_output=True, text=True, env=env)
        src = f'extrair/postar/{nome}_v2.mp4'
        print(nome, ini, seed, 'OK' if os.path.exists(src) else 'FALHOU ' + (r.stdout + r.stderr)[-120:].replace('\n', ' '), flush=True)
        if os.path.exists(src): os.replace(src, f'extrair/postar/v3_{nome}.mp4'); sys.exit(0)

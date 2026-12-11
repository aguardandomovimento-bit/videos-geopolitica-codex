r"""Lote v4 (07/11 noite): para cada realN (62..90): voz do CTA (ElevenLabs) -> completar_voz (corte numerico) -> montar_sync (0-30 s takes de ~2 s SEM efeitos; usuario aplica no CapCut) -> PDA.
uso (venv-whisper): python ferramentas\lote_v4.py [n_ini n_fim]. Retoma pulando o que ja tem extrair\postar\v3_realN.mp4. Log: extrair\_trabalho\lote_v6.log"""
import os, sys, re, json, subprocess, unicodedata, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
PY = os.path.join(ROOT, 'ferramentas', '.venv-whisper', 'Scripts', 'python.exe')
plano = {p['n']: p for p in json.load(open('extrair/_trabalho/plano_prep.json', encoding='utf-8'))}
ms = open('ferramentas/montar_sync.py', encoding='utf-8-sig').read()
PES = eval(re.search(r'PESSOAS = (\[.*?\])\nTEMAS', ms, re.S).group(1).replace('\n', ' '))
def norm(s): return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode())
VOZES = ['pt-BR-AntonioNeural', 'pt-BR-FranciscaNeural', 'piper-cadu', 'piper-faber', 'piper-jeff']
import glob, random
LOG = open('extrair/_trabalho/lote_v6.log', 'a', encoding='utf-8')
def log(m): print(m, flush=True); LOG.write(time.strftime('%H:%M:%S ') + m + '\n'); LOG.flush()
a, b = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (62, 90)
env0 = {**os.environ, 'PYTHONIOENCODING': 'utf-8'}
for n in range(a, b + 1):
    nome = f'real{n}'
    if os.path.exists(f'extrair/postar/v3_{nome}.mp4'): log(nome + ' ja pronto'); continue
    p = plano[n]; t0 = time.time()
    try:
        words = json.load(open(f'extrair/_audio/{nome}_orig.json', encoding='utf-8'))['words']
        if not os.path.exists(f'audios/{nome}_cta.mp3'):
            open(f'textos/{nome}_cta.txt', 'w', encoding='utf-8').write(p['cta'])
            r = subprocess.run([PY, 'ferramentas/voz_edge.py', nome + '_cta', VOZES[n % len(VOZES)]], capture_output=True, text=True, env=env0)
            if r.returncode: raise RuntimeError('voz: ' + (r.stdout + r.stderr)[-200:])
        if True:
            r = subprocess.run([PY, 'ferramentas/completar_voz.py', nome, str(p['corte'])], capture_output=True, text=True, env=env0)
            if r.returncode: raise RuntimeError('completar: ' + (r.stdout + r.stderr)[-200:])
        txt = ' '.join(norm(w['w']) + ' ' for w in words[:60])
        ini = 'trump'
        for rx, pessoa in PES:
            if re.search(rx, txt): ini = pessoa; break
        env = {**env0, 'ESTILO': 'novo', 'FX': '1', 'MODELO_FX': '1', 'MINSLOT': '1.5', 'TMAX': '0.30', 'FMAX': '5', 'BMAX': '0.28', 'SYNC_MIN': '70', 'SYNC_FLOOR': '0.85', 'WORKERS': '2', 'FOTOMODE': '1', 'NOVO_MIX': '1', 'TEXTO_LIMPO': '1', 'MUSICA': f'musica/trilha_{1 + n % 4}.mp3'}
        env.pop('SEMFX30', None)
        fts = sorted(glob.glob(f'banco_novo/_dedo/{ini}/*.png')); foto = random.Random(n).choice(fts) if fts else '-'
        env.pop('COMP', None)
        r = subprocess.run([PY, 'ferramentas/montar_sync.py', nome, ini, foto], capture_output=True, text=True, env=env)
        open(f'extrair/_trabalho/run_{nome}.txt', 'w', encoding='utf-8').write(r.stdout + r.stderr)
        src = f'extrair/postar/{nome}_v2.mp4'
        if r.returncode or not os.path.exists(src): raise RuntimeError('montar: ' + (r.stdout + r.stderr)[-250:])
        os.replace(src, f'extrair/postar/v3_{nome}.mp4')
        import shutil; os.makedirs('refinamento', exist_ok=True); shutil.copy(f'extrair/postar/v3_{nome}.mp4', os.path.join('refinamento', f'v3_{nome}.mp4'))
        d = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'extrair/postar/v3_{nome}.mp4'], capture_output=True, text=True).stdout.strip()
        log(f'{nome} OK ini={ini} dur={d}s ({time.time()-t0:.0f}s)')
    except Exception as e:
        log(f'{nome} ERRO {e}')
